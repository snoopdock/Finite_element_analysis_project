"""R4c.2a: isolated SQLite journal experiment; not an execution API.

Fixture keys and symbolic binding bytes are not deployment credentials or
qualified envelope admission. No real verifier, terminal checker or publishing.
"""
from contextlib import closing
from dataclasses import dataclass, replace
import hashlib
import hmac
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
from time import time_ns

import pytest


MAX_EVENTS = 512
MAX_BODY = 262144
MAX_BINDING = 32768
MAX_CREDIT = 2**31 - 1
ZERO = "0"*64
PENDING = ("reserved", "started")


class JournalError(RuntimeError):
    pass


def need(ok, reason):
    if not ok:
        raise JournalError(reason)


def wire(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def unwire(raw):
    need(type(raw) is bytes and 0 < len(raw) <= MAX_BODY, "body_size")
    value = json.loads(raw)
    need(type(value) is dict and wire(value) == raw, "noncanonical_body")
    return value


def ident(x):
    return (type(x) is str and 0 < len(x) <= 128 and x.isascii()
            and all(c.isalnum() or c in "._-" for c in x))


def integer(x, low=0, high=MAX_CREDIT):
    return type(x) is int and low <= x <= high


def hexbytes(x, limit):
    need(type(x) is str and 0 < len(x) <= 2*limit and len(x)%2 == 0, "hex_shape")
    raw = bytes.fromhex(x)
    need(raw.hex() == x, "hex_shape")
    return raw


def mac(key, domain, body):
    return hmac.new(key, domain+body, hashlib.sha256).hexdigest()


@dataclass(frozen=True)
class Config:
    path: Path
    store_id: str
    account_id: str
    operator_key: bytes
    journal_key: bytes


def config_check(c):
    need(type(c) is Config and type(c.path) is type(Path())
         and ident(c.store_id) and ident(c.account_id)
         and all(type(k) is bytes and len(k) == 32 for k in (c.operator_key,c.journal_key))
         and c.operator_key != c.journal_key, "configuration")


def approval_bytes(c, *, operation, approval_id, revision, epoch, cost, expires_ns, binding):
    """Pure proposal construction; this does not issue approval."""
    config_check(c)
    need(type(binding) is bytes and 0 < len(binding) <= MAX_BINDING, "binding_shape")
    return wire(dict(schema="r4c2a-approval/v1", store_id=c.store_id, account_id=c.account_id,
                     operation=operation, approval_id=approval_id, revision=revision,
                     epoch=epoch, cost=cost, expires_ns=expires_ns, binding=binding.hex()))


def approval_value(c, raw, signature):
    a = unwire(raw)
    need(set(a) == {"schema","store_id","account_id","operation","approval_id","revision",
                    "epoch","cost","expires_ns","binding"}, "approval_shape")
    need(a["schema"]=="r4c2a-approval/v1" and a["store_id"]==c.store_id
         and a["account_id"]==c.account_id, "approval_account")
    need(ident(a["operation"]) and ident(a["approval_id"])
         and integer(a["revision"]) and integer(a["epoch"]) and integer(a["cost"],1)
         and integer(a["expires_ns"],1,2**63-1), "approval_shape")
    hexbytes(a["binding"],MAX_BINDING)
    need(type(signature) is str and hmac.compare_digest(
         signature,mac(c.operator_key,b"r4c2a-operator/v1\0",raw)), "operator_signature")
    return a


def conservation(s):
    reservations = [o for o in s["operations"].values() if o["fence"]]
    need(s["cost"] == s["initial_cost"]-sum(o["cost"] for o in reservations)
         and s["runs"] == s["initial_runs"]-len(reservations)
         and min(s["cost"],s["runs"]) >= 0
         and s["revision"] == len(reservations)
         and sorted(o["fence"] for o in reservations)==list(range(1,s["revision"]+1)),
         "credit_conservation")


def apply(c, s, e):
    """Reconstruct durable state by applying the same declared event contract."""
    k, now = e["kind"],e["at"]
    need(integer(now,1,2**63-1), "clock_shape")
    if s is None:
        need(k=="genesis" and e["store_id"]==c.store_id and e["account_id"]==c.account_id
             and integer(e["cost"]) and integer(e["runs"]), "genesis_identity")
        return dict(store_id=c.store_id,account_id=c.account_id,
                    initial_cost=e["cost"],initial_runs=e["runs"],cost=e["cost"],
                    runs=e["runs"],revision=0,epoch=0,last_at=now,operations={},
                    execution_authorized=False,publication_authorized=False)
    need(now>=s["last_at"], "clock_rollback")
    ops=s["operations"]
    if k=="approve":
        raw=hexbytes(e["raw"],MAX_BODY//2)
        a=approval_value(c,raw,e["signature"])
        need(a["operation"] not in ops and a["approval_id"] not in
             {o["approval_id"] for o in ops.values()}, "duplicate_approval")
        need((a["revision"],a["epoch"])==(s["revision"],s["epoch"]), "stale_approval")
        need(now<a["expires_ns"], "approval_expired")
        ops[a["operation"]]=dict(a,raw=e["raw"],signature=e["signature"],
                                 phase="approved",owner=None,fence=0)
    elif k in ("reserve","start"):
        need(e["operation"] in ops, "approval_missing")
        o=ops[e["operation"]]
        need(e["raw"]==o["raw"], "approval_mismatch")
        need(ident(e["owner"]), "owner_shape")
        need(now<o["expires_ns"], "approval_expired")
        need(o["epoch"]==s["epoch"], "stale_epoch")
        if k=="reserve":
            need(o["phase"]=="approved", "already_disposed")
            need(o["revision"]==s["revision"], "stale_revision")
            need(s["cost"]>=o["cost"] and s["runs"]>=1, "credit_exhausted")
            s["cost"]-=o["cost"]
            s["runs"]-=1
            s["revision"]+=1
            o.update(phase="reserved",owner=e["owner"],fence=s["revision"])
        else:
            need(o["phase"]=="reserved" and e["owner"]==o["owner"]
                 and integer(e["fence"],1) and e["fence"]==o["fence"], "start_fence")
            o["phase"]="started"
    elif k in ("revoke","expire"):
        need(e["operation"] in ops, "approval_missing")
        o=ops[e["operation"]]
        need(o["phase"] in ("approved",*PENDING), "already_disposed")
        if k=="expire":
            need(now>=o["expires_ns"], "not_expired")
        o["phase"]=("revoked" if k=="revoke" else "expired") if o["phase"]=="approved" else (
                   "abandoned" if o["phase"]=="reserved" else "uncertain")
    elif k=="rotate":
        need(integer(e["expected_epoch"]) and e["expected_epoch"]==s["epoch"]
             and s["epoch"]<MAX_CREDIT,"stale_epoch")
        s["epoch"]+=1
        for o in ops.values():
            if o["phase"] in PENDING:
                o["phase"]="abandoned" if o["phase"]=="reserved" else "uncertain"
    elif k=="recover":
        for o in ops.values():
            if o["phase"] in PENDING:
                o["phase"]="uncertain"
    else:
        raise JournalError("event_kind")
    s["last_at"]=now
    conservation(s)
    return s


class Journal:
    """Test-only protected-writer candidate, with a sealed append-only event log.

    Keys/path/identity must be configured outside an untrusted request.
    A valid prefix can be rolled back unless an independent head is retained.
    """
    def __init__(self,c):
        config_check(c)
        self.c=c

    def _connect(self):
        # mode=rw is mandatory: never recreate an absent authority store.
        try:
            db=sqlite3.connect(self.c.path.resolve().as_uri()+"?mode=rw",
                               uri=True,isolation_level=None,timeout=2)
            try:
                db.execute("PRAGMA synchronous=EXTRA")
                need(db.execute("PRAGMA synchronous").fetchone()==(3,)
                     and db.execute("PRAGMA journal_mode").fetchone()==("delete",),
                     "journal_configuration")
                return db
            except BaseException:
                db.close()
                raise
        except sqlite3.Error as exc:
            raise JournalError("storage_uncertain") from exc

    def _seal(self, seq, previous, body):
        return mac(self.c.journal_key,b"r4c2a-journal/v1\0",
                   seq.to_bytes(8,"big")+bytes.fromhex(previous)+body)

    def _append(self,db,seq,previous,body):
        need(seq<=MAX_EVENTS and len(body)<=MAX_BODY, "journal_bound")
        seal=self._seal(seq,previous,body)
        db.execute("INSERT INTO events(seq,body,seal) VALUES(?,?,?)",(seq,body,seal))
        return seal

    @classmethod
    def provision(cls,c,cost,runs):
        j=cls(c)
        need(integer(cost) and integer(runs),"initial_credit")
        try:
            fd=os.open(c.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            os.close(fd)
        except OSError as exc:
            raise JournalError("provision_refused") from exc
        # A partial provision is not deleted or silently recreated.
        try:
            with closing(j._connect()) as db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE events(seq INTEGER PRIMARY KEY,body BLOB NOT NULL,seal TEXT NOT NULL)")
                e=dict(kind="genesis",at=time_ns(),store_id=c.store_id,account_id=c.account_id,
                       cost=cost,runs=runs)
                apply(c,None,e)
                j._append(db,1,ZERO,wire(e))
                db.execute("COMMIT")
        except sqlite3.Error as exc:
            raise JournalError("storage_uncertain") from exc
        return j

    def _apply(self,s,e):
        return apply(self.c,s,e)

    def _load(self,db):
        count, largest=db.execute("SELECT COUNT(*),MAX(length(body)) FROM events").fetchone()
        need(integer(count,1,MAX_EVENTS) and integer(largest,1,MAX_BODY), "journal_bound")
        s,previous=None,ZERO
        for seq,body,seal in db.execute("SELECT seq,body,seal FROM events ORDER BY seq"):
            need(type(seq) is int and seq==(1 if s is None else s["sequence"]+1), "journal_sequence")
            need(type(body) is bytes and type(seal) is str
                 and hmac.compare_digest(seal,self._seal(seq,previous,body)),"journal_seal")
            s=self._apply(s,unwire(body))
            s["sequence"]=seq
            previous=seal
            s["head"]=previous
        s["head"]=previous
        return s

    def _transaction(self,kind=None,expected_head=None,**fields):
        try:
            with closing(self._connect()) as db:
                db.execute("BEGIN IMMEDIATE")
                try:
                    s=self._load(db)
                    if expected_head is not None:
                        need(s["head"]==expected_head,"checkpoint_mismatch")
                    if kind is not None and not (kind=="recover" and not any(
                            o["phase"] in PENDING for o in s["operations"].values())):
                        e=dict(kind=kind,at=time_ns(),**fields)
                        self._apply(s,e)
                        s["sequence"]+=1
                        s["head"]=self._append(db,s["sequence"],s["head"],wire(e))
                    db.execute("COMMIT")
                    return s
                except BaseException:
                    if db.in_transaction:
                        db.execute("ROLLBACK")
                    raise
        except JournalError:
            raise
        except (sqlite3.Error,ValueError,TypeError,KeyError,OverflowError,UnicodeError) as exc:
            raise JournalError("storage_uncertain") from exc

    def read(self,expected_head=None):
        return self._transaction(expected_head=expected_head)

    def retain_approval(self,raw,signature):
        need(type(raw) is bytes and 0<len(raw)<=MAX_BODY//2,"approval_shape")
        return self._transaction("approve",raw=raw.hex(),signature=signature)

    def reserve(self,operation,raw,owner):
        need(ident(operation) and ident(owner) and type(raw) is bytes
             and 0<len(raw)<=MAX_BODY//2,"claim_shape")
        return self._transaction("reserve",operation=operation,raw=raw.hex(),owner=owner)

    def mark_started(self,operation,raw,owner,fence):
        need(ident(operation) and ident(owner) and type(raw) is bytes
             and 0<len(raw)<=MAX_BODY//2,"claim_shape")
        return self._transaction("start",operation=operation,raw=raw.hex(),owner=owner,fence=fence)

    def revoke(self,operation):
        return self._transaction("revoke",operation=operation)

    def expire(self,operation):
        return self._transaction("expire",operation=operation)

    def rotate(self,expected_epoch):
        return self._transaction("rotate",expected_epoch=expected_epoch)

    def recover_pending(self):
        # Explicit protected supervisor operation; assumes old workers quiesced.
        return self._transaction("recover")


# Fixed public TEST credentials only. Never deploy or use as real credentials.
OPERATOR=b"O"*32
JOURNAL=b"J"*32


def config(path):
    return Config(path,"pilot-store","pilot-account",OPERATOR,JOURNAL)


def signed(c, operation="op-a", approval_id="approval-a", revision=0, epoch=0,
           cost=1, expires_ns=None, binding=b"symbolic-exact-route-and-responsibilities"):
    raw=approval_bytes(c,operation=operation,approval_id=approval_id,revision=revision,
                       epoch=epoch,cost=cost,expires_ns=time_ns()+10**12 if expires_ns is None
                       else expires_ns,binding=binding)
    sig=hmac.new(OPERATOR,b"r4c2a-operator/v1\0"+raw,hashlib.sha256).hexdigest()
    return raw,sig


def new(tmp_path,cost=2,runs=2):
    c=config(tmp_path/"journal.sqlite")
    return c,Journal.provision(c,cost,runs)


def retain(j,**kwargs):
    raw,sig=signed(j.c,**kwargs)
    j.retain_approval(raw,sig)
    return raw


def balances(s):
    return s["cost"],s["runs"],s["revision"]


def test_persist_and_reopen(tmp_path,record_testsuite_property):
    c,j=new(tmp_path)
    raw=retain(j)
    reserved=j.reserve("op-a",raw,"worker-a")
    assert balances(reserved)==(1,1,1)
    assert reserved["operations"]["op-a"]["fence"]==1
    assert not reserved["execution_authorized"] and not reserved["publication_authorized"]
    fresh=Journal(c)
    assert fresh.read(expected_head=reserved["head"])==reserved
    started=fresh.mark_started("op-a",raw,"worker-a",1)
    assert started["operations"]["op-a"]["phase"]=="started"
    assert started["operations"]["op-a"]["raw"]==raw.hex()
    assert balances(started)==(1,1,1)
    assert Journal(c).read()==started
    with sqlite3.connect(c.path) as db:
        rows=db.execute("SELECT seq,body,seal FROM events ORDER BY seq").fetchall()
    assert len(rows)==4
    previous=bytes(32)
    for seq,body,seal in rows:
        expected=hmac.new(JOURNAL,b"r4c2a-journal/v1\0"+seq.to_bytes(8,"big")
                          +previous+body,hashlib.sha256).hexdigest()
        assert seal==expected
        previous=bytes.fromhex(seal)
    record_testsuite_property("oi10_r4c2a_reopen",json.dumps({
        "rows":len(rows),"cost":started["cost"],"runs":started["runs"],
        "phase":"started","head":started["head"],"sqlite":sqlite3.sqlite_version},sort_keys=True))


def test_duplicate_and_revision(tmp_path):
    c,j=new(tmp_path)
    a=retain(j)
    b=retain(j,operation="op-b",approval_id="approval-b")
    s=j.reserve("op-a",a,"worker-a")
    for op,raw,owner,reason in (("op-a",a,"worker-b","already_disposed"),
                                ("op-b",b,"worker-b","stale_revision")):
        with pytest.raises(JournalError,match=reason):
            j.reserve(op,raw,owner)
        assert Journal(c).read()==s
    with pytest.raises(JournalError,match="duplicate_approval"):
        raw,sig=signed(c,operation="op-b",approval_id="approval-c",revision=1)
        j.retain_approval(raw,sig)


def test_missing_and_mismatched(tmp_path):
    c,j=new(tmp_path)
    raw,_=signed(c)
    with pytest.raises(JournalError,match="approval_missing"):
        j.reserve("op-a",raw,"worker-a")
    a=retain(j)
    different,_=signed(c,binding=b"different")
    before=j.read()
    with pytest.raises(JournalError,match="approval_mismatch"):
        j.reserve("op-a",different,"worker-a")
    assert j.read()==before
    j.reserve("op-a",a,"worker-a")
    before=j.read()
    for owner,fence in (("worker-b",1),("worker-a",2),("worker-a",True)):
        with pytest.raises(JournalError,match="start_fence"):
            j.mark_started("op-a",a,owner,fence)
        assert j.read()==before


def test_revocation_and_rotation(tmp_path):
    _,j=new(tmp_path)
    a=retain(j)
    b=retain(j,operation="op-b",approval_id="approval-b")
    j.reserve("op-a",a,"worker-a")
    s=j.rotate(0)
    assert s["epoch"]==1 and s["operations"]["op-a"]["phase"]=="abandoned"
    assert balances(s)==(1,1,1)
    with pytest.raises(JournalError,match="stale_epoch"):
        j.reserve("op-b",b,"worker-b")
    with pytest.raises(JournalError,match="stale_epoch"):
        j.mark_started("op-a",a,"worker-a",1)
    s=j.revoke("op-b")
    assert s["operations"]["op-b"]["phase"]=="revoked"
    assert balances(s)==(1,1,1)


def test_expiry_and_clock_rollback(tmp_path,monkeypatch):
    _,j=new(tmp_path)
    t=j.read()["last_at"]+100
    monkeypatch.setattr(sys.modules[__name__],"time_ns",lambda:t)
    a=retain(j,expires_ns=t+10)
    j.reserve("op-a",a,"worker-a")
    monkeypatch.setattr(sys.modules[__name__],"time_ns",lambda:t+10)
    with pytest.raises(JournalError,match="approval_expired"):
        j.mark_started("op-a",a,"worker-a",1)
    s=j.expire("op-a")
    assert s["operations"]["op-a"]["phase"]=="abandoned"
    assert balances(s)==(1,1,1)
    monkeypatch.setattr(sys.modules[__name__],"time_ns",lambda:t)
    with pytest.raises(JournalError,match="clock_rollback"):
        j.rotate(0)
    assert j.read()==s


def test_operator_and_store_keys(tmp_path):
    c,j=new(tmp_path)
    raw,sig=signed(c)
    before=j.read()
    with pytest.raises(JournalError,match="operator_signature"):
        j.retain_approval(raw,"0"*64)
    with pytest.raises(JournalError,match="genesis_identity"):
        Journal(replace(c,store_id="other-store")).read()
    with pytest.raises(JournalError,match="journal_seal"):
        Journal(replace(c,journal_key=b"K"*32)).read()
    with pytest.raises(JournalError,match="storage_uncertain"):
        Journal(config(tmp_path/"missing.sqlite")).read()
    assert not (tmp_path/"missing.sqlite").exists()
    with pytest.raises(JournalError,match="provision_refused"):
        Journal.provision(c,2,2)
    assert j.read()==before


def test_signed_context_and_payload(tmp_path):
    c,j=new(tmp_path)
    raw,sig=signed(c)
    a=json.loads(raw)
    a["cost"]=2
    with pytest.raises(JournalError,match="operator_signature"):
        j.retain_approval(wire(a),sig)
    wrong,signature=signed(replace(c,account_id="other-account"))
    with pytest.raises(JournalError,match="approval_account"):
        j.retain_approval(wrong,signature)
    raw,signature=signed(c,revision=1)
    with pytest.raises(JournalError,match="stale_approval"):
        j.retain_approval(raw,signature)
    assert j.read()["operations"]=={}


def test_tamper(tmp_path):
    c,j=new(tmp_path)
    retain(j)
    with sqlite3.connect(c.path) as db:
        body=db.execute("SELECT body FROM events WHERE seq=2").fetchone()[0]
        db.execute("UPDATE events SET body=? WHERE seq=2",(body+b" ",))
    with pytest.raises(JournalError,match="journal_seal"):
        Journal(c).read()


def test_prefix_rollback_requires_external_anchor(tmp_path):
    c,j=new(tmp_path)
    raw=retain(j)
    prior=j.read()
    head=j.reserve("op-a",raw,"worker-a")["head"]
    with sqlite3.connect(c.path) as db:
        db.execute("DELETE FROM events WHERE seq=3")
    # A valid old prefix is cryptographically valid. Only an external
    # latest-head anchor distinguishes it from the genuine earlier state.
    assert Journal(c).read()==prior
    with pytest.raises(JournalError,match="checkpoint_mismatch"):
        Journal(c).read(expected_head=head)


@pytest.mark.parametrize("cost,runs,charge",[(0,1,1),(1,0,1),(1,1,2)])
def test_credit_exhaustion(tmp_path,cost,runs,charge):
    _,j=new(tmp_path,cost,runs)
    raw=retain(j,cost=charge)
    before=j.read()
    with pytest.raises(JournalError,match="credit_exhausted"):
        j.reserve("op-a",raw,"worker-a")
    assert j.read()==before


def test_started_recovery_is_absorbing(tmp_path):
    c,j=new(tmp_path)
    a=retain(j)
    j.reserve("op-a",a,"worker-a")
    j.mark_started("op-a",a,"worker-a",1)
    s=Journal(c).recover_pending()
    assert s["operations"]["op-a"]["phase"]=="uncertain"
    assert balances(s)==(1,1,1)
    assert Journal(c).recover_pending()==s
    with pytest.raises(JournalError,match="already_disposed"):
        j.reserve("op-a",a,"worker-a")
    with pytest.raises(JournalError,match="start_fence"):
        j.mark_started("op-a",a,"worker-a",1)


WORKER=r"""
import os,sys,time
from pathlib import Path
from test_oi10_r4c2a_sqlite_journal import Journal,JournalError,config
path,raw,owner,mode,gate=sys.argv[1:]
j=Journal(config(Path(path)))
raw=bytes.fromhex(raw)
if mode=="race":
    g=Path(gate)
    g.with_name(g.name+"."+owner).write_text("ready")
    deadline=time.monotonic()+10
    while not g.exists():
        if time.monotonic()>deadline:
            raise RuntimeError("gate timeout")
        time.sleep(0.01)
if mode in ("before","after_insert"):
    original=j._append
    def interrupted(*args):
        if mode=="after_insert":
            original(*args)
        os._exit(73)
    j._append=interrupted
try:
    s=j.reserve("op-a",raw,owner)
except JournalError as exc:
    print("refused:"+str(exc),flush=True)
else:
    if mode=="after_commit":
        os._exit(73)
    print("reserved:"+str(s["operations"]["op-a"]["fence"]),flush=True)
"""


def child(c,raw,owner,mode,gate="-"):
    env=dict(os.environ)
    env["PYTHONPATH"]=str(Path(__file__).resolve().parent)+os.pathsep+env.get("PYTHONPATH","")
    return subprocess.Popen([sys.executable,"-c",WORKER,str(c.path),raw.hex(),owner,
                             mode,str(gate)],env=env,text=True,stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)


def test_competing_processes(tmp_path,record_testsuite_property):
    c,j=new(tmp_path)
    raw=retain(j)
    gate=tmp_path/"gate"
    owners=("worker-a","worker-b")
    children=[child(c,raw,o,"race",gate) for o in owners]
    try:
        until=time.monotonic()+10
        while not all(gate.with_name(gate.name+"."+o).exists() for o in owners):
            assert time.monotonic()<until and all(p.poll() is None for p in children)
            time.sleep(0.01)
        gate.write_text("go")
        answers=[]
        for p in children:
            out,err=p.communicate(timeout=15)
            assert p.returncode==0,err
            answers.append(out.strip())
    finally:
        for p in children:
            if p.poll() is None:
                p.kill()
                p.communicate(timeout=5)
    assert sorted(answers)==["refused:already_disposed","reserved:1"]
    s=Journal(c).read()
    assert balances(s)==(1,1,1) and s["sequence"]==3
    assert s["operations"]["op-a"]["owner"]==owners[answers.index("reserved:1")]
    record_testsuite_property("oi10_r4c2a_process_race",json.dumps(
        {"answers":answers,"balances":balances(s),"owner":s["operations"]["op-a"]["owner"]}))


@pytest.mark.parametrize("cut",["before","after_insert","after_commit"])
def test_crash_and_durable_readback(tmp_path,cut,record_testsuite_property):
    c,j=new(tmp_path)
    raw=retain(j)
    prior=j.read()
    p=child(c,raw,"worker-a",cut)
    try:
        out,err=p.communicate(timeout=15)
        assert p.returncode==73,(out,err)
    finally:
        if p.poll() is None:
            p.kill()
            p.communicate(timeout=5)
    s=Journal(c).read()
    if cut=="after_commit":
        assert balances(s)==(1,1,1) and s["operations"]["op-a"]["phase"]=="reserved"
        s=Journal(c).recover_pending()
        assert s["operations"]["op-a"]["phase"]=="uncertain"
        assert balances(s)==(1,1,1)
        with pytest.raises(JournalError,match="already_disposed"):
            Journal(c).reserve("op-a",raw,"worker-b")
    else:
        assert s==prior
    assert Journal(c).recover_pending()==s
    record_testsuite_property("oi10_r4c2a_crash_"+cut,json.dumps(
        {"exit":73,"balances":balances(s),"phase":s["operations"]["op-a"]["phase"],
         "sequence":s["sequence"]}))


def test_sql_error_after_insert_rolls_back(tmp_path,monkeypatch):
    c,j=new(tmp_path)
    raw=retain(j)
    prior=j.read()
    original=j._append
    def interrupted(*args):
        original(*args)
        raise sqlite3.OperationalError("fixture injected write failure")
    monkeypatch.setattr(j,"_append",interrupted)
    with pytest.raises(JournalError,match="storage_uncertain"):
        j.reserve("op-a",raw,"worker-a")
    assert Journal(c).read()==prior


def test_busy_fails_closed(tmp_path):
    c,j=new(tmp_path)
    raw=retain(j)
    prior=j.read()
    with closing(sqlite3.connect(c.path,isolation_level=None)) as other:
        other.execute("BEGIN IMMEDIATE")
        with pytest.raises(JournalError,match="storage_uncertain"):
            j.reserve("op-a",raw,"worker-a")
        other.execute("ROLLBACK")
    assert Journal(c).read()==prior


def test_nonexecuting_boundary(tmp_path):
    c,j=new(tmp_path)
    raw=retain(j)
    j.reserve("op-a",raw,"worker-a")
    s=j.mark_started("op-a",raw,"worker-a",1)
    assert not s["execution_authorized"] and not s["publication_authorized"]
    assert not any(hasattr(j,name) for name in ("invoke","execute","complete","publish","refund"))
    assert set(s["operations"]["op-a"]) >= {"raw","signature","binding","phase","owner","fence"}
