"""R4c.2b.1 real envelope-to-journal correspondence, still test-only.

No lifecycle invocation, terminal checker, actual capability or publication.
Protected latest head and independent operator approval are explicit premises.
"""
from dataclasses import replace
import hashlib
import json
import sqlite3

import pytest

import oi10_r3d5_installed_probe as probe
import test_oi10_r3e2_envelope_admission as admission
import test_oi10_r4b_envelope_route_assessment as route_tests
import test_oi10_r4c2a_sqlite_journal as pilot
from audit_engine.semantic_audit.evolution import envelope_lifecycle as life
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode
from audit_engine.semantic_audit.integration import envelope_route_assessment as route
from audit_engine.semantic_audit.orchestration.models import AuditBudget, ExecutionMode, VerificationObjective
from audit_engine.semantic_audit.verification import VerificationService
from unittest.mock import patch


ANCHORS = ("route_request_sha256", "assessment_sha256", "lifecycle_request_sha256")
ROUTE_FIELDS = frozenset(("route","enabled","account_id","revision","budget","remaining_cost",
                          "remaining_runs","policy","objective","registry","profiles"))
SCHEMA = "r4c2b1-envelope-approval-binding/v1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(x):
    return type(x) is str and len(x)==64 and all(c in "0123456789abcdef" for c in x)


def lifecycle_inputs(args):
    return {k:v for k,v in args.items() if k not in ROUTE_FIELDS}


def binding_from_assessment(args, assessment, expected):
    """Pure commitment reconstruction, not authority to execute."""
    value=assessment.to_dict()
    pilot.need(value["route"]=="ENVELOPE_GUARDED" and
               value["disposition"]=="policy_feasible_guarded" and value["reason"] is None,
               "route_not_guarded_feasible")
    pilot.need(all(value[f] is False and getattr(assessment,f) is False for f in route.FLAGS)
               and value["reserved_cost"]==value["reserved_runs"]==0
               and value["approval_retained"] is value["budget_account_verified"] is False
               and value["legacy_fallback_permitted"] is False, "route_authority")
    request=json.loads(assessment.request_bytes)
    prepared=value["preparation"]
    lifecycle=life.build_lifecycle_request(**lifecycle_inputs(args))
    lifecycle_value=json.loads(lifecycle)
    pilot.need(sha(assessment.request_bytes)==expected["route_request_sha256"]
               and sha(assessment.assessment_bytes)==expected["assessment_sha256"]
               and sha(lifecycle)==expected["lifecycle_request_sha256"],"binding_anchor")
    for key in ("preparation_request_sha256","preparation_sha256","preparation_request"):
        pilot.need(request[key]==lifecycle_value[key],"lifecycle_preparation")
    pilot.need(value["budget_view"]==request["budget_view"]
               and value["hypothetical_runs"]==1
               and type(value["hypothetical_cost"]) is int and value["hypothetical_cost"]>0
               and value["hypothetical_cost"]==request["profile"]["cost_units"],
               "route_charge")
    rows=prepared["responsibilities"]
    unresolved=prepared["unresolved_artifact_ids"]
    pilot.need(value["unresolved_artifact_ids"]==unresolved
               and [r["artifact_id"] for r in rows]==unresolved
               and all(r["responsibility_discharged"] is False for r in rows),
               "historical_responsibilities")
    return pilot.wire(dict(
        schema=SCHEMA, **expected,
        preparation_request_sha256=request["preparation_request_sha256"],
        preparation_sha256=request["preparation_sha256"],
        budget_view=request["budget_view"], cost=value["hypothetical_cost"], runs=1,
        policy_sha256=sha(pilot.wire(request["orchestration_policy"])),
        profile_sha256=sha(pilot.wire(request["profile"])),
        objective_sha256=sha(pilot.wire(request["historical_objective"])),
        descriptor_sha256=sha(pilot.wire(request["runtime_descriptor"])),
        responsibilities_sha256=sha(pilot.wire({"rows":rows,"unresolved":unresolved})),
        unresolved_artifact_ids=unresolved,
        **{f:False for f in route.FLAGS}))


def proposed_binding(args):
    """Fixture-side operator proposal; neither this nor a digest issues approval."""
    assessment,_=route_tests.assess(args)
    expected=dict(route_request_sha256=assessment.request_sha256,
                  assessment_sha256=assessment.assessment_sha256,
                  lifecycle_request_sha256=sha(life.build_lifecycle_request(**lifecycle_inputs(args))))
    return binding_from_assessment(args,assessment,expected)


def checked_binding(args, raw_binding):
    expected_value=pilot.unwire(raw_binding)
    expected={k:expected_value.get(k) for k in ANCHORS}
    pilot.need(all(digest(x) for x in expected.values()),"binding_anchor_shape")
    # Independent anchors come from retained authenticated approval, not a
    # replacement digest supplied by the claimant.
    assessment=route.assess_envelope_route(
        expected_route_request_sha256=expected["route_request_sha256"],**args)
    actual=binding_from_assessment(args,assessment,expected)
    pilot.need(actual==raw_binding,"binding_exact")
    return pilot.unwire(actual)


def check_account(journal, state, approval, binding, *, start):
    view=binding["budget_view"]
    budget=view["budget"]
    pilot.need(view["account_id"]==state["account_id"]==journal.c.account_id
               and budget["total_cost_units"]==state["initial_cost"]
               and budget["max_verifier_runs"]==state["initial_runs"]
               and budget["allowed_execution_modes"]==[ExecutionMode.IN_PROCESS_READ_ONLY.value]
               and approval["revision"]==view["revision"]
               and approval["epoch"]==state["epoch"]
               and approval["cost"]==binding["cost"] and binding["runs"]==1,
               "account_binding")
    if not start:
        pilot.need((view["revision"],view["remaining_cost"],view["remaining_runs"])==
                   (state["revision"],state["cost"],state["runs"]),"account_snapshot")
    # For START, the original committed budget view remains the historical
    # approval premise. The journal separately verifies the claimed fence,
    # phase, current epoch and expiry; unrelated debit cannot invalidate it.


def admitted_transition(journal, kind, args, raw, signature, *, expected_head,
                        owner=None, fence=None):
    """Anchored non-executing adapter. No access control claim for raw pilot API."""
    pilot.need(kind in ("approve","reserve","start") and digest(expected_head),
               "checkpoint_required")
    approval=pilot.approval_value(journal.c,raw,signature)
    state=journal.read(expected_head=expected_head)
    binding=checked_binding(args,bytes.fromhex(approval["binding"]))
    check_account(journal,state,approval,binding,start=kind=="start")
    if kind=="approve":
        fields=dict(raw=raw.hex(),signature=signature)
    else:
        pilot.need(pilot.ident(owner),"owner_shape")
        fields=dict(operation=approval["operation"],raw=raw.hex(),owner=owner)
        if kind=="start":
            fields["fence"]=fence
    # Same head is checked INSIDE BEGIN IMMEDIATE. Checking it only before
    # reconstruction would leave a check/commit race. No external head
    # advancement protocol is implied by returning the new state.
    return journal._transaction(kind,expected_head=expected_head,**fields)


def setup(tmp_path, *pos, **kw):
    c,j=pilot.new(tmp_path)
    args,prepared=route_tests.setup(tmp_path,*pos,**kw)
    args.update(account_id=c.account_id,revision=0,budget=AuditBudget(2,2),
                remaining_cost=2,remaining_runs=2)
    return j,args,prepared


def issue(j,args,operation="op-a",approval_id="approval-a",**overrides):
    binding=proposed_binding(args)
    fields=dict(operation=operation,approval_id=approval_id,revision=args["revision"],
                epoch=j.read()["epoch"],cost=json.loads(binding)["cost"],binding=binding)
    fields.update(overrides)
    return pilot.signed(j.c,**fields)


def change(j,kind,args,raw,sig,head,**kw):
    with admission.no_execution(), patch.object(life,"execute_envelope_lifecycle",
            side_effect=AssertionError("unexpected lifecycle call")) as inv:
        out=admitted_transition(j,kind,args,raw,sig,expected_head=head,**kw)
        assert inv.call_count==0
    return out


@pytest.mark.parametrize("mode",probe.MODES)
@pytest.mark.parametrize("backend",probe.BACKENDS)
@pytest.mark.parametrize("case",probe.CASES)
@pytest.mark.parametrize("selection",tuple(ReplaySelectionMode))
def test_actual_matrix(mode,backend,case,selection,tmp_path,record_testsuite_property):
    j,args,prepared=setup(tmp_path,mode,backend,case,selection)
    assessment,value=route_tests.assess(args)
    before=j.read()
    reason=(case if case in ("source_absent","target_absent") else
            "successor_"+case if case in ("incomplete","no_match") else
            "exact_selection_absent" if mode=="ordered" and selection is ReplaySelectionMode.EXACT_IDS
            else None)
    assert value["reason"]==reason
    assert value["preparation"]==prepared.to_dict()
    if reason is not None:
        # Even an operator signature over genuine blocked assessment anchors
        # must not elevate the assessment to a reservation.
        fake=pilot.wire(dict(route_request_sha256=assessment.request_sha256,
                             assessment_sha256=assessment.assessment_sha256,
                             lifecycle_request_sha256="0"*64))
        raw,sig=pilot.signed(j.c,binding=fake)
        with pytest.raises(pilot.JournalError,match="route_not_guarded_feasible"):
            change(j,"approve",args,raw,sig,before["head"])
        assert j.read()==before
        result=dict(reason=reason,phase="refused",balances=pilot.balances(before),events=before["sequence"])
    else:
        raw,sig=issue(j,args)
        a=change(j,"approve",args,raw,sig,before["head"])
        assert pilot.balances(a)==(2,2,0)
        r=change(j,"reserve",args,raw,sig,a["head"],owner="worker-a")
        s=change(j,"start",args,raw,sig,r["head"],owner="worker-a",fence=1)
        assert pilot.balances(r)==pilot.balances(s)==(1,1,1)
        assert s["operations"]["op-a"]["phase"]=="started" and s["sequence"]==4
        assert pilot.Journal(j.c).read(expected_head=s["head"])==s
        b=json.loads(bytes.fromhex(s["operations"]["op-a"]["binding"]))
        assert b["unresolved_artifact_ids"]==prepared.to_dict()["unresolved_artifact_ids"]
        assert all(b[f] is False for f in route.FLAGS)
        assert not s["execution_authorized"] and not s["publication_authorized"]
        result=dict(reason=None,phase="started",balances=pilot.balances(s),events=s["sequence"],
                    binding_sha256=sha(bytes.fromhex(s["operations"]["op-a"]["binding"])),
                    unresolved=b["unresolved_artifact_ids"],head=s["head"])
    record_testsuite_property("oi10_r4c2b1_"+"_".join((mode,backend,case,selection.value)),
                             json.dumps(dict(result,operational_calls=0),sort_keys=True))


@pytest.mark.parametrize("field",["route_request_sha256","assessment_sha256",
    "lifecycle_request_sha256","responsibilities_sha256","cost","epoch"])
def test_signed_wrong_commitment(field,tmp_path):
    j,args,_=setup(tmp_path)
    b=json.loads(proposed_binding(args))
    overrides={}
    if field=="epoch":
        overrides["epoch"]=1
    elif field=="cost":
        overrides["cost"]=2
    else:
        b[field]="0"*64
        overrides["binding"]=pilot.wire(b)
    raw,sig=issue(j,args,**overrides)
    s=j.read()
    with pytest.raises((pilot.JournalError,route.EnvelopeRouteError)):
        change(j,"approve",args,raw,sig,s["head"])
    assert j.read()==s


@pytest.mark.parametrize("kind",["disabled","fallback","objective","budget"])
def test_policy_change_after_approval(kind,tmp_path):
    j,args,_=setup(tmp_path)
    raw,sig=issue(j,args)
    s=change(j,"approve",args,raw,sig,j.read()["head"])
    altered=dict(args)
    if kind=="disabled":
        altered["enabled"]=False
    elif kind=="fallback":
        altered["policy"]=replace(args["policy"],fallback_on_error=True)
        assert altered["policy"].version==args["policy"].version
    elif kind=="objective":
        altered["objective"]=VerificationObjective.create(obligation_id=args["obligation"].obligation_id,
            minimum_evidence_state=args["objective"].minimum_evidence_state,
            excluded_verifier_ids=["observation-contract"])
    else:
        altered["remaining_cost"]=1
    with pytest.raises(route.EnvelopeRouteError,match="route_request_digest"):
        change(j,"reserve",altered,raw,sig,s["head"],owner="worker-a")
    assert j.read()==s


@pytest.mark.parametrize("kind",["review","analysis"])
def test_non_guarded(kind,tmp_path):
    j,args,_=setup(tmp_path,population="analysis" if kind=="analysis" else "full")
    if kind=="review":
        args["route"]="ENVELOPE_REVIEW"
    assessment,value=route_tests.assess(args)
    assert value["disposition"]==("policy_feasible_review" if kind=="review" else "analysis_only")
    fake=pilot.wire(dict(route_request_sha256=assessment.request_sha256,
                        assessment_sha256=assessment.assessment_sha256,lifecycle_request_sha256="0"*64))
    raw,sig=pilot.signed(j.c,binding=fake)
    s=j.read()
    with pytest.raises(pilot.JournalError,match="route_not_guarded_feasible"):
        change(j,"approve",args,raw,sig,s["head"])
    assert j.read()==s


@pytest.mark.parametrize("field",["account_id","total_cost","remaining_cost","revision"])
def test_caller_budget_not_ledger(field,tmp_path):
    j,args,_=setup(tmp_path)
    if field=="account_id":
        args["account_id"]="other-account"
    elif field=="total_cost":
        args["budget"]=AuditBudget(3,2)
    elif field=="remaining_cost":
        args["remaining_cost"]=1
    else:
        args["revision"]=1
    raw,sig=issue(j,args)
    s=j.read()
    with pytest.raises(pilot.JournalError,match="account_binding|account_snapshot"):
        change(j,"approve",args,raw,sig,s["head"])
    assert j.read()==s


def test_checkpoint_required(tmp_path):
    j,args,_=setup(tmp_path)
    raw,sig=issue(j,args)
    s=j.read()
    for head in (None,"",False,"z"*64):
        with pytest.raises(pilot.JournalError,match="checkpoint_required"):
            change(j,"approve",args,raw,sig,head)
        assert j.read()==s


def test_valid_prefix_refused_at_mutation(tmp_path):
    j,args,_=setup(tmp_path)
    raw,sig=issue(j,args)
    a=change(j,"approve",args,raw,sig,j.read()["head"])
    r=change(j,"reserve",args,raw,sig,a["head"],owner="worker-a")
    with sqlite3.connect(j.c.path) as db:
        db.execute("DELETE FROM events WHERE seq=3")
    assert j.read()==a  # unanchored read accepts a valid old prefix
    with pytest.raises(pilot.JournalError,match="checkpoint_mismatch"):
        change(j,"reserve",args,raw,sig,r["head"],owner="worker-b")
    assert j.read()==a


def test_checkpoint_race_inside_transaction(tmp_path,monkeypatch):
    j,args,_=setup(tmp_path)
    raw,sig=issue(j,args)
    a=change(j,"approve",args,raw,sig,j.read()["head"])
    other=pilot.Journal(j.c)
    original=j._transaction
    def race(kind=None,expected_head=None,**fields):
        if kind=="reserve":
            other.rotate(0)
        return original(kind,expected_head=expected_head,**fields)
    monkeypatch.setattr(j,"_transaction",race)
    with pytest.raises(pilot.JournalError,match="checkpoint_mismatch"):
        change(j,"reserve",args,raw,sig,a["head"],owner="worker-a")
    s=other.read()
    assert s["epoch"]==1 and s["sequence"]==3 and pilot.balances(s)==(2,2,0)


def test_second_claim_stale_snapshot(tmp_path):
    j,args,_=setup(tmp_path)
    raw,sig=issue(j,args)
    b,bs=issue(j,args,operation="op-b",approval_id="approval-b")
    a=change(j,"approve",args,raw,sig,j.read()["head"])
    a=change(j,"approve",args,b,bs,a["head"])
    s=change(j,"reserve",args,raw,sig,a["head"],owner="worker-a")
    with pytest.raises(pilot.JournalError,match="account_snapshot"):
        change(j,"reserve",args,b,bs,s["head"],owner="worker-b")
    assert j.read()==s and pilot.balances(s)==(1,1,1)


def test_fence_survives_unrelated_debit(tmp_path):
    j,args,_=setup(tmp_path)
    raw,sig=issue(j,args)
    a=change(j,"approve",args,raw,sig,j.read()["head"])
    r=change(j,"reserve",args,raw,sig,a["head"],owner="worker-a")
    next_args=dict(args,revision=1,remaining_cost=1,remaining_runs=1)
    b,bs=issue(j,next_args,operation="op-b",approval_id="approval-b")
    a2=change(j,"approve",next_args,b,bs,r["head"])
    r2=change(j,"reserve",next_args,b,bs,a2["head"],owner="worker-b")
    s=change(j,"start",args,raw,sig,r2["head"],owner="worker-a",fence=1)
    assert pilot.balances(s)==(0,0,2)
    assert s["operations"]["op-a"]["phase"]=="started"
    assert s["operations"]["op-b"]["phase"]=="reserved"
    with pytest.raises(pilot.JournalError,match="start_fence"):
        change(j,"start",args,raw,sig,s["head"],owner="worker-a",fence=1)
    assert j.read()==s
