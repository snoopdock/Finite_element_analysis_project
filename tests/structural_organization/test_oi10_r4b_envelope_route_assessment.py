"""R4b: actual archive route assessment; no reservation or operational calls."""
from dataclasses import replace, FrozenInstanceError
import ast
import json
from pathlib import Path
from unittest.mock import patch

import pytest

import oi10_r3d5_installed_probe as probe
import test_oi10_r3e2_envelope_admission as admission_tests
import test_oi10_r3e4_envelope_lifecycle as prior
from audit_engine.semantic_audit.integration import envelope_route_assessment as route
from audit_engine.semantic_audit.evolution import envelope_lifecycle as life
from audit_engine.semantic_audit.evolution import envelope_preparation as prep
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode
from audit_engine.semantic_audit.orchestration.models import (
    AuditBudget, ExecutionMode, VerificationObjective, VerificationMethod,
)
from audit_engine.semantic_audit.orchestration.policy import OrchestrationPolicy
from audit_engine.semantic_audit.orchestration.profiles import builtin_profile_catalog, VerifierProfileCatalog
from audit_engine.semantic_audit.verification import ObservationContractVerifier, VerifierRegistry
from audit_engine.semantic_audit.graph.analysis.models import VerificationStatus
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2

ROOT = Path(__file__).resolve().parents[2]


def setup(tmp_path, mode="canonical", backend="reference", case="order",
          selection=ReplaySelectionMode.EXACT_IDS, population="full"):
    inputs, prepared, _ = prior.setup(tmp_path, mode, backend, case, selection, population)
    old = inputs["obligation"]
    registry = VerifierRegistry()
    registry.register(ObservationContractVerifier())
    args = dict(inputs, route="ENVELOPE_GUARDED", enabled=True,
                account_id="fixture-account", revision=2, budget=AuditBudget(3,2),
                remaining_cost=2, remaining_runs=1,
                policy=OrchestrationPolicy(max_route_length=1, fallback_on_inconclusive=False),
                objective=None if old is None else VerificationObjective.create(
                    obligation_id=old.obligation_id,minimum_evidence_state=VerificationStatus.VALIDATED),
                registry=registry,profiles=builtin_profile_catalog())
    return args,prepared


def assess(args):
    raw = route.build_route_request(**args)
    with admission_tests.no_execution(), patch.object(life,"execute_envelope_lifecycle",
            side_effect=AssertionError("unexpected lifecycle")) as invoke, \
            patch.object(prep,"prepare_envelope_dispatch",wraps=prep.prepare_envelope_dispatch) as prepare:
        result = route.assess_envelope_route(expected_route_request_sha256=probe.sha(raw),**args)
        assert invoke.call_count == 0
        assert prepare.call_count == (0 if args["route"]=="LEGACY_ONLY" else 1)
    value = result.to_dict()
    assert result.request_bytes == raw and result.request_sha256 == probe.sha(raw)
    assert result.assessment_sha256 == probe.sha(v2._wire(value))
    assert all(getattr(result,f) is False and value[f] is False and json.loads(raw)[f] is False for f in route.FLAGS)
    assert value["reserved_cost"] == value["reserved_runs"] == 0
    assert value["approval_retained"] is value["budget_account_verified"] is value["legacy_fallback_permitted"] is False
    assert not hasattr(result,"execute")
    with pytest.raises(FrozenInstanceError):
        result.execution_authorized = True
    assert route.build_route_request(**args) == raw
    return result,value


def check(args,prepared,reason,disposition):
    result,value = assess(args)
    assert value["preparation"] == prepared.to_dict()
    assert value["unresolved_artifact_ids"] == prepared.to_dict()["unresolved_artifact_ids"]
    assert value["reason"] == reason and value["disposition"] == disposition
    assert value["hypothetical_runs"] == int(disposition.startswith("policy_feasible"))
    assert value["hypothetical_cost"] == value["hypothetical_runs"]
    assert value["budget_view"]["remaining_cost"] == args["remaining_cost"]
    assert value["budget_view"]["remaining_runs"] == args["remaining_runs"]
    return result,value


def emit(record,key,result,value):
    record("oi10_r4b_"+key,json.dumps({"request_sha256":result.request_sha256,
        "assessment_sha256":result.assessment_sha256,"record":value,"operational_calls":0},sort_keys=True))


@pytest.mark.parametrize("mode",probe.MODES)
@pytest.mark.parametrize("backend",probe.BACKENDS)
@pytest.mark.parametrize("case",probe.CASES)
@pytest.mark.parametrize("selection",tuple(ReplaySelectionMode))
def test_matrix(mode,backend,case,selection,tmp_path,record_testsuite_property):
    args,prepared=setup(tmp_path,mode,backend,case,selection)
    reason = (case if case in ("source_absent","target_absent") else
              "successor_"+case if case in ("incomplete","no_match") else
              "exact_selection_absent" if mode=="ordered" and selection is ReplaySelectionMode.EXACT_IDS else None)
    assert prepared.to_dict()["block_reason"] == reason
    result,value=check(args,prepared,reason,"blocked" if reason else "policy_feasible_guarded")
    assert len(value["unresolved_artifact_ids"]) == 3
    assert all(row["validity_floor"]==("recheck_required" if case=="order" else "stale")
        and not row["responsibility_discharged"] for row in value["preparation"]["responsibilities"])
    emit(record_testsuite_property,"_".join((mode,backend,case,selection.value)),result,value)


@pytest.mark.parametrize("kind,reason",[
    ("disabled","route_disabled"),("registry_missing","runtime_verifier_missing"),
    ("descriptor_version","runtime_descriptor_mismatch"),("profile_missing","runtime_profile_missing"),
    ("profile_version","runtime_profile_version"),("excluded","objective_verifier_excluded"),
    ("allow_other","objective_verifier_excluded"),("fallback","route_fallback_policy"),
    ("fallback_error","route_fallback_policy"),("route_length","route_fallback_policy"),
    ("method","route_method"),("mode","route_execution_mode"),("profile_mode","route_execution_mode"),
    ("side_effect","route_side_effect_policy"),("profile_side_effect","route_side_effect_policy"),
    ("nondeterministic","route_determinism_policy"),("ceiling","route_evidence_ceiling"),
    ("runs","route_run_budget"),("cost","route_cost_budget"),("cost_profile","route_cost_budget"),
])
def test_policy_blockers(kind,reason,tmp_path,record_testsuite_property):
    args,prepared=setup(tmp_path)
    policy=args["policy"]
    profile=args["profiles"].get("observation-contract")
    if kind=="disabled":
        args["enabled"]=False
    elif kind=="registry_missing":
        args["registry"]=VerifierRegistry()
    elif kind=="descriptor_version":
        verifier=ObservationContractVerifier()
        verifier.descriptor=replace(verifier.descriptor,version="different")
        args["registry"]=VerifierRegistry()
        args["registry"].register(verifier)
    elif kind=="profile_missing":
        args["profiles"]=VerifierProfileCatalog()
    elif kind in ("profile_version","profile_mode","profile_side_effect","nondeterministic","ceiling","cost_profile"):
        p=replace(profile,**{
            "profile_version":{"verifier_version":"different"},
            "profile_mode":{"execution_mode":ExecutionMode.CONTROLLED_EXTERNAL},
            "profile_side_effect":{"side_effect_free":False},
            "nondeterministic":{"deterministic":False},
            "ceiling":{"maximum_evidence_state":VerificationStatus.CORROBORATED},
            "cost_profile":{"cost_units":3},
        }[kind])
        args["profiles"]=VerifierProfileCatalog()
        args["profiles"].register(p)
    elif kind in ("excluded","allow_other"):
        args["objective"]=VerificationObjective.create(obligation_id=args["obligation"].obligation_id,
            minimum_evidence_state=VerificationStatus.VALIDATED,
            **({"excluded_verifier_ids":["observation-contract"]} if kind=="excluded" else
               {"allowed_verifier_ids":["other"]}))
    elif kind in ("fallback","fallback_error","route_length","method","side_effect"):
        args["policy"]=replace(policy,**{
            "fallback":{"fallback_on_inconclusive":True},"fallback_error":{"fallback_on_error":True},
            "route_length":{"max_route_length":2},"method":{"allowed_methods":(VerificationMethod.SOLVER,)},
            "side_effect":{"require_side_effect_free":False},
        }[kind])
    elif kind=="mode":
        args["budget"]=AuditBudget(3,2,(ExecutionMode.CONTROLLED_EXTERNAL,))
    elif kind=="runs":
        args["remaining_runs"]=0
    else:
        assert kind=="cost"
        args["remaining_cost"]=0
    result,value=check(args,prepared,reason,"blocked")
    emit(record_testsuite_property,"policy_"+kind,result,value)


@pytest.mark.parametrize("population",("analysis","receipt"))
def test_population(population,tmp_path,record_testsuite_property):
    args,prepared=setup(tmp_path,population=population)
    args["route"]="ENVELOPE_REVIEW"
    if population=="analysis":
        args.update(remaining_cost=0,remaining_runs=0)
    result,value=check(args,prepared,None,"analysis_only" if population=="analysis" else "policy_feasible_review")
    assert len(value["unresolved_artifact_ids"])==(1 if population=="analysis" else 2)
    emit(record_testsuite_property,population,result,value)


def test_legacy_only(record_testsuite_property):
    args=dict(route="LEGACY_ONLY",enabled=False,**{k:None for k in (
        "account_id","revision","budget","remaining_cost","remaining_runs","policy","objective","registry","profiles",
        "expected_preparation_request_sha256","expected_preparation_sha256")})
    result,value=assess(args)
    assert value["disposition"]=="legacy_only_not_dispatched"
    assert value["preparation"] is value["unresolved_artifact_ids"] is None
    emit(record_testsuite_property,"legacy_only",result,value)


@pytest.mark.parametrize("kind,reason",[
    ("unknown","route_mode"),("mixed_legacy","route_legacy_mixed"),
    ("invalid_enabled","route_configuration"),("negative_credit","route_budget_shape"),
    ("excess_credit","route_budget_shape"),("foreign_objective","route_objective_binding"),
    ("fake_objective","route_objective_identity"),("missing_anchor","route_request_anchor"),
    ("changed_policy","route_request_digest"),("changed_account","route_request_digest"),
    ("changed_profile","route_request_digest"),("changed_scope","route_request_invalid"),
    ("unsupported_backend","route_unsupported_scope"),("multiple_chain","route_request_invalid"),
    ("wrong_preparation","route_preparation_digest"),
])
def test_refusals(kind,reason,tmp_path,record_testsuite_property):
    args,_=setup(tmp_path)
    anchor=probe.sha(route.build_route_request(**args))
    if kind=="unknown":
        args["route"]="AUTO"
    elif kind=="mixed_legacy":
        args["route"]="LEGACY_ONLY"
    elif kind=="invalid_enabled":
        args["enabled"]=1
    elif kind=="negative_credit":
        args["remaining_cost"]=-1
    elif kind=="excess_credit":
        args["remaining_runs"]=3
    elif kind=="foreign_objective":
        args["objective"]=replace(args["objective"],obligation_id="foreign")
    elif kind=="fake_objective":
        args["objective"]=replace(args["objective"],objective_id="foreign")
    elif kind=="missing_anchor":
        anchor=None
    elif kind=="changed_policy":
        args["policy"]=replace(args["policy"],fallback_on_error=True)
    elif kind=="changed_account":
        args["revision"]+=1
    elif kind=="changed_profile":
        p=args["profiles"].get("observation-contract")
        args["profiles"]=VerifierProfileCatalog()
        args["profiles"].register(replace(p,cost_units=2))
    elif kind=="changed_scope":
        args["successor_graph"]=args["predecessor_graph"]
    elif kind=="unsupported_backend":
        args["backend"]="snap"
    elif kind=="multiple_chain":
        args["artifacts"]=[*args["artifacts"],args["artifacts"][0]]
    else:
        args["expected_preparation_sha256"]="0"*64
        anchor=probe.sha(route.build_route_request(**args))
    with admission_tests.no_execution(),patch.object(life,"execute_envelope_lifecycle",
            side_effect=AssertionError("unexpected lifecycle")) as invoke:
        with pytest.raises(route.EnvelopeRouteError,match="^"+reason+"$"):
            route.assess_envelope_route(expected_route_request_sha256=anchor,**args)
        assert invoke.call_count==0
    record_testsuite_property("oi10_r4b_refusal_"+kind,json.dumps({"reason":reason,"operational_calls":0}))


def test_mutation(tmp_path,record_testsuite_property):
    args,_=setup(tmp_path)
    anchor=probe.sha(route.build_route_request(**args))
    real=prep.prepare_envelope_dispatch
    def changed(**kwargs):
        result=real(**kwargs)
        args["profiles"].get("observation-contract").metadata["changed"]=True
        return result
    with admission_tests.no_execution(),patch.object(prep,"prepare_envelope_dispatch",side_effect=changed):
        with pytest.raises(route.EnvelopeRouteError,match="^route_input_changed$"):
            route.assess_envelope_route(expected_route_request_sha256=anchor,**args)
    record_testsuite_property("oi10_r4b_mutation",json.dumps({"reason":"route_input_changed","operational_calls":0}))


def test_structure():
    tree=ast.parse((ROOT/"audit_engine/semantic_audit/integration/envelope_route_assessment.py").read_bytes())
    calls={n.func.id if isinstance(n.func,ast.Name) else n.func.attr for n in ast.walk(tree)
           if isinstance(n,ast.Call) and isinstance(n.func,(ast.Name,ast.Attribute))}
    assert {"prepare_envelope_dispatch","build_preparation_request","evidence_rank","get"}<=calls
    assert not calls & {"execute","execute_envelope_lifecycle","execute_chain","replay_analysis","replay_envelope",
       "rebase_verification_obligation","capture_analysis","verify","evaluate","create_verified",
       "append_artifact","append_record","store_archive","resolve","compatible","reserve"}
