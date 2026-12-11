"""Independent checkpoint intent experiment, not a deployment authority.

Two actual SQLite files; assume the checkpoint file is protected from
rollback and unauthorized writes independently of the journal. No auto-abort.
"""
from contextlib import closing, contextmanager
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from time import time_ns

import pytest

import test_oi10_r4c2a_sqlite_journal as pilot
import test_oi10_r4c2b1_envelope_journal_admission as bound
import test_oi10_r4c2b2_terminal_evidence as terminal

need=pilot.need


class Checkpoint:
    def __init__(self,path,journal):
        self.path=path
        self.journal=journal
        need(path.resolve()!=journal.c.path.resolve()
             and not (path.exists() and journal.c.path.exists()
                      and path.samefile(journal.c.path)),"checkpoint_separation")

    @contextmanager
    def _db(self):
        try:
            with closing(sqlite3.connect(self.path.resolve().as_uri()+"?mode=rw",
                    uri=True,isolation_level=None,timeout=2)) as db:
                db.execute("PRAGMA synchronous=EXTRA")
                need(db.execute("PRAGMA synchronous").fetchone()==(3,)
                     and db.execute("PRAGMA journal_mode").fetchone()==("delete",),
                     "checkpoint_configuration")
                db.execute("BEGIN IMMEDIATE")
                try:
                    yield db
                    db.execute("COMMIT")
                except BaseException:
                    if db.in_transaction:
                        db.execute("ROLLBACK")
                    raise
        except sqlite3.Error as exc:
            raise pilot.JournalError("checkpoint_storage") from exc

    @contextmanager
    def _journal(self):
        try:
            with closing(self.journal._connect()) as db:
                db.execute("BEGIN IMMEDIATE")
                try:
                    s=self.journal._load(db)
                    yield db,s
                    db.execute("COMMIT")
                except BaseException:
                    if db.in_transaction:
                        db.execute("ROLLBACK")
                    raise
        except sqlite3.Error as exc:
            raise pilot.JournalError("journal_storage") from exc

    @classmethod
    def provision(cls,path,journal,expected_head):
        """One-time trusted fixture enrollment, never automatic re-enrollment."""
        a=cls(path,journal)
        with a._journal() as (_,s):
            need(bound.digest(expected_head) and s["head"]==expected_head,
                 "enrollment_head")
            try:
                fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
                os.close(fd)
            except OSError as exc:
                raise pilot.JournalError("checkpoint_provision") from exc
            with a._db() as db:
                db.execute("CREATE TABLE anchor(id INTEGER PRIMARY KEY CHECK(id=1), "
                           "store TEXT NOT NULL, account TEXT NOT NULL, "
                           "seq INTEGER NOT NULL, head TEXT NOT NULL, "
                           "next_seq INTEGER, next_head TEXT)")
                db.execute("INSERT INTO anchor VALUES(1,?,?,?,?,NULL,NULL)",
                           (journal.c.store_id,journal.c.account_id,s["sequence"],s["head"]))
        return a

    def _row(self,db):
        rows=db.execute("SELECT id,store,account,seq,head,next_seq,next_head FROM anchor").fetchall()
        need(len(rows)==1,"checkpoint_shape")
        i,store,account,n,h,m,k=rows[0]
        need(i==1 and store==self.journal.c.store_id and account==self.journal.c.account_id,
             "checkpoint_identity")
        need(pilot.integer(n,1,pilot.MAX_EVENTS) and bound.digest(h)
             and ((m is None and k is None) or
                  (pilot.integer(m,1,pilot.MAX_EVENTS) and m==n+1
                   and bound.digest(k) and k!=h)),"checkpoint_shape")
        return (n,h,m,k)

    def anchor(self):
        with self._db() as db:
            return self._row(db)

    def _reconcile_locked(self,s,db):
        n,h,m,k=self._row(db)
        actual=(s["sequence"],s["head"])
        if m is None:
            need(actual==(n,h),"checkpoint_divergence")
        elif actual==(m,k):
            # Only the exact previously committed intent may advance the
            # protected head. Neither a longer log nor a signed arbitrary
            # successor is sufficient.
            db.execute("UPDATE anchor SET seq=?,head=?,next_seq=NULL,next_head=NULL WHERE id=1",(m,k))
        elif actual==(n,h):
            raise pilot.JournalError("checkpoint_in_doubt")
        else:
            raise pilot.JournalError("checkpoint_divergence")
        return s

    def recover(self):
        # Same lock order for all cooperative callers: journal then anchor.
        # Hold the journal writer lock during the entire anchor reconciliation.
        with self._journal() as (_,s):
            with self._db() as db:
                return self._reconcile_locked(s,db)

    def complete(self,statement,signature,evidence,*,expected_head,cut=None):
        """Terminal-only public pilot; proof checked BEFORE durable intent."""
        def event(_):
            return dict(kind="terminal",at=time_ns(),statement=statement.hex(),
                        signature=signature,evidence=evidence.hex())
        return self._commit_event(event,expected_head=expected_head,cut=cut)

    def _commit_event(self,make_event,*,expected_head,cut=None):
        """Private cooperative event seam; validate before exact successor intent."""
        need(bound.digest(expected_head),"checkpoint_required")
        with self._journal() as (db,s):
            with self._db() as adb:
                n,h,m,k=self._row(adb)
                need(m is None,"checkpoint_pending")
                need((n,h)==(s["sequence"],s["head"]),"checkpoint_divergence")
                need(h==expected_head,"checkpoint_mismatch")
                e=make_event(s)
                if e is None:
                    need(cut is None,"noop_cut")
                    return s
                self.journal._apply(s,e)
                body=pilot.wire(e)
                need(n+1<=pilot.MAX_EVENTS and len(body)<=pilot.MAX_BODY,"journal_bound")
                candidate=self.journal._seal(n+1,h,body)
                need(candidate!=h,"checkpoint_shape")
                if cut=="before_intent":
                    os._exit(73)
                adb.execute("UPDATE anchor SET next_seq=?,next_head=? WHERE id=1",(n+1,candidate))
            if cut=="after_intent":
                os._exit(73)
            actual=self.journal._append(db,n+1,h,body)
            need(actual==candidate,"checkpoint_candidate")
            if cut=="after_insert":
                os._exit(73)
        if cut=="after_journal_commit":
            os._exit(73)
        result=self.recover()
        need((result["sequence"],result["head"])==(n+1,candidate),"checkpoint_result_changed")
        if cut=="after_anchor_commit":
            os._exit(73)
        return result


def setup(tmp_path):
    j,args,p,s=terminal.started(tmp_path)
    raw,counts=terminal.observe(j,args,p,s)
    st,sig=terminal.checked_proof(j,s,raw,counts)
    a=Checkpoint.provision(tmp_path/"anchor.sqlite",j,s["head"])
    return a,j,s,st,sig,raw


def complete(a,s,st,sig,raw):
    return a.complete(st,sig,raw,expected_head=s["head"])


def test_normal_and_reopen(tmp_path,record_testsuite_property):
    a,j,s,st,sig,raw=setup(tmp_path)
    t=complete(a,s,st,sig,raw)
    assert t["operations"]["op-a"]["phase"]=="terminal_recorded"
    assert t["operations"]["op-a"]["terminal_evidence"]==raw.hex()
    assert pilot.balances(t)==(1,1,1)
    assert a.anchor()==(5,t["head"],None,None)
    assert Checkpoint(a.path,terminal.TerminalJournal(j.c)).recover()==t
    with pytest.raises(pilot.JournalError,match="checkpoint_mismatch"):
        complete(a,s,st,sig,raw)
    assert a.recover()==t
    record_testsuite_property("oi10_r4c2c1_normal",json.dumps(dict(
        sequence=t["sequence"],head=t["head"],phase="terminal_recorded",balances=pilot.balances(t))))


def test_invalid_proof_never_prepares(tmp_path):
    a,j,s,st,sig,raw=setup(tmp_path)
    anchor=a.anchor()
    with pytest.raises(pilot.JournalError,match="checker_signature"):
        complete(a,s,st,"0"*64,raw)
    assert a.anchor()==anchor and a.recover()==s


def test_settled_rollback(tmp_path):
    a,j,s,st,sig,raw=setup(tmp_path)
    t=complete(a,s,st,sig,raw)
    with sqlite3.connect(j.c.path) as db:
        db.execute("DELETE FROM events WHERE seq=5")
    assert j.read()==s
    with pytest.raises(pilot.JournalError,match="checkpoint_divergence"):
        a.recover()
    assert a.anchor()==(5,t["head"],None,None)


def test_missing_and_wrong_identity(tmp_path):
    a,j,s,st,sig,raw=setup(tmp_path)
    missing=tmp_path/"absent.sqlite"
    with pytest.raises(pilot.JournalError,match="checkpoint_storage"):
        Checkpoint(missing,j).recover()
    assert not missing.exists()
    with pytest.raises(pilot.JournalError,match="checkpoint_provision"):
        Checkpoint.provision(a.path,j,s["head"])
    with pytest.raises(pilot.JournalError,match="checkpoint_separation"):
        Checkpoint(j.c.path,j)
    with sqlite3.connect(a.path) as db:
        db.execute("UPDATE anchor SET store='foreign'")
    with pytest.raises(pilot.JournalError,match="checkpoint_identity"):
        a.recover()


WORKER=r"""
import json,sys
from pathlib import Path
from test_oi10_r4c2c1_checkpoint_intent import Checkpoint,pilot,terminal
path,anchor,payload,cut=sys.argv[1:]
x=json.loads(Path(payload).read_text())
j=terminal.TerminalJournal(pilot.config(Path(path)))
a=Checkpoint(Path(anchor),j)
try:
    s=a.complete(bytes.fromhex(x["statement"]),x["signature"],bytes.fromhex(x["evidence"]),
                 expected_head=x["head"],cut=cut)
except pilot.JournalError as exc:
    print("refused:"+str(exc),flush=True)
else:
    print("terminal:"+s["head"],flush=True)
"""


def child(a,j,s,st,sig,raw,cut,tmp_path):
    payload=tmp_path/"payload.json"
    payload.write_text(json.dumps(dict(statement=st.hex(),signature=sig,
                                      evidence=raw.hex(),head=s["head"])))
    env=dict(os.environ)
    env["PYTHONPATH"]=str(Path(__file__).resolve().parent)+os.pathsep+env.get("PYTHONPATH","")
    return subprocess.Popen([sys.executable,"-c",WORKER,str(j.c.path),str(a.path),
                             str(payload),cut],env=env,text=True,
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE)


def crash(a,j,s,st,sig,raw,cut,tmp_path):
    p=child(a,j,s,st,sig,raw,cut,tmp_path)
    try:
        out,err=p.communicate(timeout=20)
        assert p.returncode==73,(out,err)
    finally:
        if p.poll() is None:
            p.kill()
            p.communicate(timeout=5)


@pytest.mark.parametrize("cut",["before_intent","after_intent","after_insert",
                                "after_journal_commit","after_anchor_commit"])
def test_crash_reconciliation(cut,tmp_path,record_testsuite_property):
    a,j,s,st,sig,raw=setup(tmp_path)
    crash(a,j,s,st,sig,raw,cut,tmp_path)
    a=Checkpoint(a.path,terminal.TerminalJournal(j.c))
    observed=a.anchor()
    if cut in ("after_intent","after_insert"):
        assert observed[:2]==(4,s["head"]) and observed[2]==5
        assert j.read()==s
        with pytest.raises(pilot.JournalError,match="checkpoint_in_doubt"):
            a.recover()
        with pytest.raises(pilot.JournalError,match="checkpoint_pending"):
            complete(a,s,st,sig,raw)
        assert a.anchor()==observed
        outcome="frozen_in_doubt"
    elif cut=="before_intent":
        assert a.recover()==s and observed==(4,s["head"],None,None)
        outcome="unchanged"
    else:
        t=a.recover()
        assert t["operations"]["op-a"]["phase"]=="terminal_recorded"
        assert t["operations"]["op-a"]["terminal_evidence"]==raw.hex()
        assert a.anchor()==(5,t["head"],None,None)
        assert a.recover()==t
        outcome="settled"
    assert pilot.balances(j.read())==(1,1,1)
    record_testsuite_property("oi10_r4c2c1_cut_"+cut,json.dumps(dict(
        outcome=outcome,anchor_before=list(observed),anchor_after=list(a.anchor()),
        balances=pilot.balances(j.read()),exit=73)))


def test_pending_rollback_is_indistinguishable(tmp_path):
    a,j,s,st,sig,raw=setup(tmp_path)
    crash(a,j,s,st,sig,raw,"after_journal_commit",tmp_path)
    pending=a.anchor()
    assert pending[2]==5 and j.read()["sequence"]==5
    with sqlite3.connect(j.c.path) as db:
        db.execute("DELETE FROM events WHERE seq=5")
    assert j.read()==s
    with pytest.raises(pilot.JournalError,match="checkpoint_in_doubt"):
        a.recover()
    assert a.anchor()==pending


def test_unexpected_valid_successor(tmp_path):
    a,j,s,st,sig,raw=setup(tmp_path)
    crash(a,j,s,st,sig,raw,"after_intent",tmp_path)
    pending=a.anchor()
    other=j.rotate(0)  # bypassing the coordinator is a fault, not allowed use
    assert other["sequence"]==pending[2] and other["head"]!=pending[3]
    with pytest.raises(pilot.JournalError,match="checkpoint_divergence"):
        a.recover()
    assert a.anchor()==pending


def test_sql_error_after_intent(tmp_path,monkeypatch):
    a,j,s,st,sig,raw=setup(tmp_path)
    original=j._append
    def fail(*args):
        original(*args)
        raise sqlite3.OperationalError("injected SQL exception after insertion")
    monkeypatch.setattr(j,"_append",fail)
    with pytest.raises(pilot.JournalError,match="journal_storage"):
        complete(a,s,st,sig,raw)
    assert j.read()==s and a.anchor()[2]==5
    with pytest.raises(pilot.JournalError,match="checkpoint_in_doubt"):
        a.recover()


def test_competing_completion_processes(tmp_path,record_testsuite_property):
    a,j,s,st,sig,raw=setup(tmp_path)
    children=[child(a,j,s,st,sig,raw,"none",tmp_path) for _ in range(2)]
    results=[]
    try:
        for p in children:
            out,err=p.communicate(timeout=20)
            assert p.returncode==0,err
            results.append(out.strip())
    finally:
        for p in children:
            if p.poll() is None:
                p.kill()
                p.communicate(timeout=5)
    assert sum(x.startswith("terminal:") for x in results)==1
    assert sum(x in ("refused:checkpoint_pending","refused:checkpoint_mismatch") for x in results)==1
    t=a.recover()
    assert t["sequence"]==5 and a.anchor()==(5,t["head"],None,None)
    assert pilot.balances(t)==(1,1,1)
    record_testsuite_property("oi10_r4c2c1_race",json.dumps(dict(results=results,
                                  sequence=t["sequence"],balances=pilot.balances(t))))


def test_joint_rollback_outside_trust(tmp_path):
    a,j,s,st,sig,raw=setup(tmp_path)
    old_anchor=a.path.read_bytes()
    complete(a,s,st,sig,raw)
    with sqlite3.connect(j.c.path) as db:
        db.execute("DELETE FROM events WHERE seq=5")
    a.path.write_bytes(old_anchor)
    # This intentionally demonstrates the limit: a jointly rolled-back
    # authority and journal cannot detect their own missing history.
    assert a.recover()==s
