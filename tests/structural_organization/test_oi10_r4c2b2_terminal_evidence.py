"""R4c.2b.2: fixture-observed lifecycle evidence and durable terminal records.

No production entry point. The fixture observer and checker keys are public
test material, not protected deployment credentials or invocation capabilities.
"""
from itertools import product
import hashlib
import hmac
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

import pytest

import oi10_r3d5_installed_probe as probe
import test_oi10_r3e4_envelope_lifecycle as prior
import test_oi10_r4c2a_sqlite_journal as pilot
import test_oi10_r4c2b1_envelope_journal_admission as bound
from audit_engine.semantic_audit.evolution import envelope_lifecycle as life
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode
from audit_engine.semantic_audit.graph.analysis.identity import deterministic_id
from audit_engine.semantic_audit.graph.analysis.models import VerificationStatus
from audit_engine.semantic_audit.verification import ObservationContractVerifier
from audit_engine.semantic_audit.verification.integrity import validate_receipt_identity
from audit_engine.semantic_audit.verification.models import VerificationDecision
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt

CHECKER = b"C"*32
DOMAIN = b"r4c2b2-fixture-checker/v1\0"
SCHEMA = "r4c2b2-terminal-statement/v1"
LOCAL_FIELDS = {"local_execution_resolved","local_execution_status",
                "local_execution_reason","reconciliation"}


def need(ok,reason):
    pilot.need(ok,reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def check_evidence(binding, raw, counts):
    """Independent, deliberately narrow confirmed/full-chain checker.

    Does not rerun the verifier or claim truth of an arbitrary rule. Checks
    the actual approved preparation, receipt identity, fixture rule/finding
    correspondence and exact original responsibilities.
    """
    v=pilot.unwire(raw)
    need(v["schema"]==life.RECORD_SCHEMA and v["policy"]==life.POLICY
         and v["request_sha256"]==binding["lifecycle_request_sha256"]
         and v["preparation_sha256"]==binding["preparation_sha256"]
         and v["preparation_request_sha256"]==binding["preparation_request_sha256"]
         and sha(pilot.wire(v["preparation"]))==binding["preparation_sha256"],
         "terminal_preparation")
    need(type(counts) is list and all(type(x) is int for x in counts)
         and counts==[1,2,1] and type(v["verification_service_invocations"]) is int
         and v["verification_service_invocations"]==1,
         "terminal_observation")
    need(v["status"]=="locally_reconciled" and v["reason"] is None
         and v["runtime_descriptor_verified"] is True and v["last_stage"]=="finding"
         and v["historical_lifecycle_mutated"] is False
         and all(v[f] is False and v["preparation"][f] is False for f in life.AUTHORITY_FLAGS)
         and type(v["invocation_id"]) is str and len(v["invocation_id"])==32
         and all(x in "0123456789abcdef" for x in v["invocation_id"]),
         "terminal_disposition")
    p=v["preparation"]
    rows=v["responsibilities"]
    originals=[{k:x for k,x in row.items() if k not in LOCAL_FIELDS} for row in rows]
    unresolved=p["unresolved_artifact_ids"]
    need(originals==p["responsibilities"] and len(originals)==3
         and [r["artifact_id"] for r in originals]==unresolved
         and v["unresolved_artifact_ids"]==unresolved==binding["unresolved_artifact_ids"]
         and sha(pilot.wire({"rows":originals,"unresolved":unresolved}))==binding["responsibilities_sha256"]
         and all(r["responsibility_discharged"] is False for r in originals)
         and all(r["local_execution_resolved"] is True and r["local_execution_reason"] is None for r in rows)
         and v["unresolved_local_execution_ids"]==[],
         "terminal_responsibilities")
    o=p["candidate_obligation"]
    need(sha(pilot.wire(o))==p["candidate_obligation_sha256"]==v["candidate_obligation_sha256"]
         and sha(pilot.wire(p["successor_result"]))==v["successor_result_sha256"],
         "terminal_candidate")
    r=v["receipt"]
    need(r is not None and r["schema_version"]=="semantic_verification_receipt/v1"
         and r["verifier_id"]=="observation-contract" and r["verifier_version"]=="1.0.0"
         and r["decision"]=="confirmed" and r["evidence_state"]=="validated" and r["error"] is None
         and all(r[k]==o[k] for k in ("obligation_id","source_analysis_id","graph_fingerprint",
                                      "semantic_context_fingerprint"))
         and len(r["evidence_ids"])==len(set(r["evidence_ids"]))
         and set(r["evidence_ids"])==set(o["evidence_ids"])
         and sha(pilot.wire(r))==v["receipt_sha256"],
         "terminal_receipt")
    typed=VerificationReceipt(**{**r,"decision":VerificationDecision(r["decision"]),
                                  "evidence_state":VerificationStatus(r["evidence_state"]),
                                  "evidence_ids":tuple(r["evidence_ids"])})
    validate_receipt_identity(typed)
    attempt={k:r[k] for k in ("obligation_id","verifier_id","verifier_version","decision",
                               "evidence_state","evidence_ids","details","error")}
    attempt["evidence_ids"]=sorted(attempt["evidence_ids"])
    need(deterministic_id("verification-attempt",attempt,length=24)==r["attempt_id"],
         "terminal_attempt_identity")
    ev=v["rule_evaluation"]
    f=v["finding"]
    need(ev is not None and f is not None and ev["disposition"]=="triggered"
         and (ev["rule_id"],ev["rule_version"])==("installed.r3d5.fixture","1")
         and all(ev[k]==r[k] for k in ("receipt_id","obligation_id"))
         and all(f[k]==ev[k] for k in ("receipt_id","obligation_id","rule_id","rule_version"))
         and f["schema_version"]=="semantic_audit_finding/v1" and f["lifecycle_status"]=="open"
         and f["evidence_ids"]==r["evidence_ids"]
         and all(f[k]==r[k] for k in ("graph_fingerprint","semantic_context_fingerprint"))
         and f["metadata"]["rule_evaluation_reason"]==ev["reason"]
         and sha(pilot.wire(f))==v["finding_sha256"],
         "terminal_finding")
    finding_payload={k:f[k] for k in ("rule_id","rule_version","receipt_id","obligation_id",
                                      "graph_fingerprint","semantic_context_fingerprint")}
    need(deterministic_id("finding",finding_payload,length=24)==f["finding_id"],
         "terminal_finding_identity")
    return v


def proof_for(c,s,raw,counts):
    o=s["operations"]["op-a"]
    statement=pilot.wire(dict(schema=SCHEMA,store_id=c.store_id,account_id=c.account_id,
        operation="op-a",approval_id=o["approval_id"],owner=o["owner"],fence=o["fence"],
        epoch=s["epoch"],start_head=s["head"],approval_sha256=sha(bytes.fromhex(o["raw"])),
        evidence_sha256=sha(raw),observed_counts=list(counts)))
    return statement,hmac.new(CHECKER,DOMAIN+statement,hashlib.sha256).hexdigest()


class TerminalJournal(pilot.Journal):
    """Extend the measured pilot's event application seam only."""
    def _apply(self,s,e):
        if e["kind"]!="terminal":
            return super()._apply(s,e)
        need(s is not None and set(e)=={"kind","at","statement","signature","evidence"},
             "terminal_event")
        now=e["at"]
        need(pilot.integer(now,1,2**63-1) and now>=s["last_at"],"clock_rollback")
        statement=pilot.hexbytes(e["statement"],8192)
        raw=pilot.hexbytes(e["evidence"],pilot.MAX_BODY//2)
        sig=e["signature"]
        need(type(sig) is str and hmac.compare_digest(sig,hmac.new(
            CHECKER,DOMAIN+statement,hashlib.sha256).hexdigest()),"checker_signature")
        v=pilot.unwire(statement)
        need(v["schema"]==SCHEMA and v["store_id"]==self.c.store_id
             and v["account_id"]==self.c.account_id and v["operation"] in s["operations"],
             "terminal_account")
        o=s["operations"][v["operation"]]
        need(o["phase"]=="started" and now<o["expires_ns"] and
             v["epoch"]==o["epoch"]==s["epoch"] and v["owner"]==o["owner"]
             and pilot.integer(v["fence"],1) and v["fence"]==o["fence"]
             and v["approval_id"]==o["approval_id"],"terminal_fence")
        need(v["start_head"]==s["head"],"terminal_start_head")
        need(v["approval_sha256"]==sha(bytes.fromhex(o["raw"])) and
             v["evidence_sha256"]==sha(raw),"terminal_digest")
        evidence=check_evidence(pilot.unwire(bytes.fromhex(o["binding"])),raw,v["observed_counts"])
        need(all(x.get("invocation_id")!=evidence["invocation_id"] for x in s["operations"].values()),
             "terminal_duplicate_invocation")
        o.update(phase="terminal_recorded",terminal_statement=e["statement"],
                 terminal_signature=sig,terminal_evidence=e["evidence"],
                 invocation_id=evidence["invocation_id"])
        s["last_at"]=now
        pilot.conservation(s)
        return s

    def complete(self, statement,signature,evidence,*,expected_head):
        need(bound.digest(expected_head),"checkpoint_required")
        return self._transaction("terminal",expected_head=expected_head,
            statement=statement.hex(),signature=signature,evidence=evidence.hex())


def started(tmp_path,*pos,**kw):
    j,args,p=bound.setup(tmp_path,*pos,**kw)
    j=TerminalJournal(j.c)
    raw,sig=bound.issue(j,args)
    a=bound.change(j,"approve",args,raw,sig,j.read()["head"])
    r=bound.change(j,"reserve",args,raw,sig,a["head"],owner="worker-a")
    s=bound.change(j,"start",args,raw,sig,r["head"],owner="worker-a",fence=1)
    return j,args,p,s


def observe(j,args,p,s,kind=None):
    """Explicit test harness invocation, NOT a reusable dispatcher."""
    assert j.read(expected_head=s["head"])==s
    verifier=ObservationContractVerifier() if kind is None else prior.ControlledVerifier(kind)
    # prior.invoke observes actual service, rule, finding and verifier calls,
    # guards original graph/artifacts, and forbids legacy/publication routes.
    result,v,counts=prior.invoke(bound.lifecycle_inputs(args),prior.service_for(verifier),verifier)
    prior.check_record(v,p)
    assert result.request_sha256==json.loads(bytes.fromhex(
        s["operations"]["op-a"]["binding"]))["lifecycle_request_sha256"]
    return result.evidence_bytes,list(counts)


def checked_proof(j,s,raw,counts):
    check_evidence(pilot.unwire(bytes.fromhex(s["operations"]["op-a"]["binding"])),raw,counts)
    return proof_for(j.c,s,raw,counts)


def finalize(j,s,raw,counts):
    st,sig=checked_proof(j,s,raw,counts)
    t=j.complete(st,sig,raw,expected_head=s["head"])
    assert pilot.balances(t)==(1,1,1) and t["sequence"]==5
    assert t["operations"]["op-a"]["phase"]=="terminal_recorded"
    assert t["operations"]["op-a"]["terminal_evidence"]==raw.hex()
    assert not t["execution_authorized"] and not t["publication_authorized"]
    assert TerminalJournal(j.c).read(expected_head=t["head"])==t
    assert TerminalJournal(j.c).recover_pending()==t
    with pytest.raises(pilot.JournalError,match="terminal_fence"):
        j.complete(st,sig,raw,expected_head=t["head"])
    assert j.read()==t
    return t


ELIGIBLE=[(mode,backend,case,selection) for mode,backend,case,selection in
          product(probe.MODES,probe.BACKENDS,("order","context"),tuple(ReplaySelectionMode))
          if not (mode=="ordered" and selection is ReplaySelectionMode.EXACT_IDS)]


@pytest.mark.parametrize("mode,backend,case,selection",ELIGIBLE)
def test_terminal_matrix(mode,backend,case,selection,tmp_path,record_testsuite_property):
    j,args,p,s=started(tmp_path,mode,backend,case,selection)
    raw,counts=observe(j,args,p,s)
    t=finalize(j,s,raw,counts)
    v=json.loads(raw)
    assert counts==[1,2,1]
    record_testsuite_property("oi10_r4c2b2_"+"_".join((mode,backend,case,selection.value)),
        json.dumps(dict(evidence_sha256=sha(raw),head=t["head"],phase="terminal_recorded",
                        invocation_id=v["invocation_id"],counts=counts,balances=pilot.balances(t),
                        unresolved=v["unresolved_artifact_ids"],events=t["sequence"]),sort_keys=True))


@pytest.mark.parametrize("field",["request","preparation","responsibility","receipt",
                                  "finding","authority","counts","signature"])
def test_corrupt_terminal(field,tmp_path):
    j,args,p,s=started(tmp_path)
    raw,counts=observe(j,args,p,s)
    v=json.loads(raw)
    if field=="request":
        v["request_sha256"]="0"*64
    elif field=="preparation":
        v["preparation"]["candidate_obligation"]["parameters"]={}
    elif field=="responsibility":
        v["responsibilities"][0]["responsibility_discharged"]=True
    elif field=="receipt":
        v["receipt"]["attempt_id"]="foreign"
        v["receipt_sha256"]=sha(pilot.wire(v["receipt"]))
    elif field=="finding":
        v["finding"]["finding_id"]="foreign"
        v["finding_sha256"]=sha(pilot.wire(v["finding"]))
    elif field=="authority":
        v["publication_authorized"]=True
    elif field=="counts":
        counts=[0,2,1]
    raw=pilot.wire(v)
    # Deliberately sign invalid bodies to test that the checker signature
    # alone cannot replace independent correspondence checks.
    st,sig=proof_for(j.c,s,raw,counts)
    if field=="signature":
        sig="0"*64
    with pytest.raises(pilot.JournalError):
        j.complete(st,sig,raw,expected_head=s["head"])
    assert j.read()==s


@pytest.mark.parametrize("kind",["exception","interrupt","inconclusive"])
def test_nonterminal_is_uncertain(kind,tmp_path):
    j,args,p,s=started(tmp_path)
    raw,counts=observe(j,args,p,s,kind)
    assert counts[0]==1
    assert json.loads(raw)["status"]=={"exception":"failed","interrupt":"interrupted",
                                      "inconclusive":"partial"}[kind]
    with pytest.raises(pilot.JournalError):
        checked_proof(j,s,raw,counts)
    t=j.recover_pending()
    assert t["operations"]["op-a"]["phase"]=="uncertain"
    assert pilot.balances(t)==(1,1,1)
    st,sig=proof_for(j.c,s,raw,counts)
    with pytest.raises(pilot.JournalError,match="terminal_fence"):
        j.complete(st,sig,raw,expected_head=t["head"])
    assert j.read()==t


@pytest.mark.parametrize("action",["revoke","rotate","recover"])
def test_late_valid_evidence(action,tmp_path):
    j,args,p,s=started(tmp_path)
    raw,counts=observe(j,args,p,s)
    st,sig=checked_proof(j,s,raw,counts)
    t={"revoke":lambda:j.revoke("op-a"),"rotate":lambda:j.rotate(0),
       "recover":j.recover_pending}[action]()
    assert t["operations"]["op-a"]["phase"]=="uncertain"
    with pytest.raises(pilot.JournalError,match="terminal_fence"):
        j.complete(st,sig,raw,expected_head=t["head"])
    assert j.read()==t and pilot.balances(t)==(1,1,1)


WORKER=r"""
import json,os,sys
from pathlib import Path
from test_oi10_r4c2b2_terminal_evidence import TerminalJournal,pilot
path,payload,cut=sys.argv[1:]
j=TerminalJournal(pilot.config(Path(path)))
x=json.loads(Path(payload).read_text())
if cut in ("before","after_insert"):
    original=j._append
    def interrupted(*args):
        if cut=="after_insert":
            original(*args)
        os._exit(73)
    j._append=interrupted
j.complete(bytes.fromhex(x["statement"]),x["signature"],bytes.fromhex(x["evidence"]),
           expected_head=x["head"])
if cut=="after_commit":
    os._exit(73)
raise RuntimeError("unreached crash cut")
"""


@pytest.mark.parametrize("cut",["before","after_insert","after_commit"])
def test_terminal_commit_crash(tmp_path,cut,record_testsuite_property):
    j,args,p,s=started(tmp_path)
    raw,counts=observe(j,args,p,s)
    st,sig=checked_proof(j,s,raw,counts)
    payload=tmp_path/"completion.json"
    payload.write_text(json.dumps(dict(statement=st.hex(),signature=sig,
                                      evidence=raw.hex(),head=s["head"])))
    env=dict(os.environ)
    env["PYTHONPATH"]=str(Path(__file__).resolve().parent)+os.pathsep+env.get("PYTHONPATH","")
    child=subprocess.run([sys.executable,"-c",WORKER,str(j.c.path),str(payload),cut],
                         env=env,capture_output=True,text=True,timeout=20)
    assert child.returncode==73,(child.stdout,child.stderr)
    fresh=TerminalJournal(j.c)
    t=fresh.read()  # diagnostic read, NOT trusted latest checkpoint recovery
    if cut=="after_commit":
        assert t["operations"]["op-a"]["phase"]=="terminal_recorded"
        assert t["operations"]["op-a"]["terminal_evidence"]==raw.hex()
        with pytest.raises(pilot.JournalError,match="checkpoint_mismatch"):
            fresh.read(expected_head=s["head"])
        assert fresh.recover_pending()==t
    else:
        assert t==s
        t=fresh.recover_pending()
        assert t["operations"]["op-a"]["phase"]=="uncertain"
    assert pilot.balances(t)==(1,1,1) and fresh.read()==t
    with pytest.raises(pilot.JournalError,match="terminal_fence"):
        fresh.complete(st,sig,raw,expected_head=t["head"])
    record_testsuite_property("oi10_r4c2b2_crash_"+cut,json.dumps(dict(
        exit=73,phase=t["operations"]["op-a"]["phase"],balances=pilot.balances(t),
        events=t["sequence"],observed_parent_counts=counts),sort_keys=True))


def test_raw_reader_and_tamper(tmp_path):
    j,args,p,s=started(tmp_path)
    raw,counts=observe(j,args,p,s)
    t=finalize(j,s,raw,counts)
    # Older reader must refuse unknown terminal event; do not silently
    # reinterpret it as an approved or pending operation.
    with pytest.raises(pilot.JournalError,match="event_kind"):
        pilot.Journal(j.c).read()
    with sqlite3.connect(j.c.path) as db:
        body=db.execute("SELECT body FROM events WHERE seq=5").fetchone()[0]
        db.execute("UPDATE events SET body=? WHERE seq=5",(body+b" ",))
    with pytest.raises(pilot.JournalError,match="journal_seal"):
        TerminalJournal(j.c).read(expected_head=t["head"])


def test_wrong_checkpoint_and_intervening_commit(tmp_path):
    j,args,p,s=started(tmp_path)
    raw,counts=observe(j,args,p,s)
    st,sig=checked_proof(j,s,raw,counts)
    with pytest.raises(pilot.JournalError,match="checkpoint_required"):
        j.complete(st,sig,raw,expected_head=None)
    with pytest.raises(pilot.JournalError,match="checkpoint_mismatch"):
        j.complete(st,sig,raw,expected_head="0"*64)
    # A legitimate unrelated retained approval advances the head; this
    # conservative pilot deliberately requires an unchanged start head.
    next_args=dict(args,revision=1,remaining_cost=1,remaining_runs=1)
    b,bs=bound.issue(j,next_args,operation="op-b",approval_id="approval-b")
    t=bound.change(j,"approve",next_args,b,bs,s["head"])
    with pytest.raises(pilot.JournalError,match="terminal_start_head"):
        j.complete(st,sig,raw,expected_head=t["head"])
    assert j.read()==t and pilot.balances(t)==(1,1,1)
