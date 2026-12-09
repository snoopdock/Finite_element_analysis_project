"""R3e.3: real archived successor preparation, exact policy and refusal controls."""
import ast
from dataclasses import FrozenInstanceError, replace
import json
from pathlib import Path
from unittest.mock import patch

import pytest

import oi10_r3d5_installed_probe as probe
import test_oi10_r3e2_envelope_admission as prior
from audit_engine.semantic_audit.evolution import envelope_preparation as prep
from audit_engine.semantic_audit.evolution import envelope_admission as admission
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.verification.models import VerificationContext
from audit_engine.semantic_audit.verification.verifier import VerifierDescriptor

ROOT = Path(__file__).resolve().parents[2]


def setup(tmp_path, mode="ordered", backend="reference", case="order",
          selection=ReplaySelectionMode.EXACT_IDS, population="full"):
    args, req, successor = prior.setup(tmp_path, mode, backend, case)
    if population == "analysis":
        args.update(artifacts=args["artifacts"][:1], obligation=None, rule=None, selection_mode=None)
    elif population == "receipt":
        args.update(artifacts=args["artifacts"][:2], rule=None, selection_mode=selection)
    else:
        args["selection_mode"] = selection
    req = prior.requirements_for(args)
    args["expected_requirements_sha256"] = req.requirement_sha256
    request = admission.build_admission_request(**args)
    admitted = admission.admit_envelope_request(expected_request_sha256=probe.sha(request), **args)
    value = admitted.to_dict()
    descriptor = None
    if args["obligation"] is not None:
        receipt = args["artifacts"][1]
        descriptor = VerifierDescriptor(receipt.verifier_id, receipt.verifier_version,
                                        (args["obligation"].obligation_type,))
    successor_descriptor = value["successor_descriptor"]
    inputs = dict(args, expected_admission_request_sha256=admitted.request_sha256,
                  expected_admission_sha256=admitted.admission_sha256,
                  expected_successor_envelope_sha256=None if successor_descriptor is None else successor_descriptor["envelope_sha256"],
                  expected_successor_result_sha256=None if successor_descriptor is None else successor_descriptor["result_sha256"],
                  descriptor=descriptor)
    return inputs, admitted, successor


def check(args, admitted, successor, expected_reason):
    request = prep.build_preparation_request(**args)
    anchor = probe.sha(request)
    with prior.no_execution(), \
         patch.object(prep, "admit_envelope_request", wraps=prep.admit_envelope_request) as admit, \
         patch.object(prep, "read_archive", wraps=prep.read_archive) as read, \
         patch.object(prep, "_materialize", wraps=prep._materialize) as materialize:
        result = prep.prepare_envelope_dispatch(expected_preparation_request_sha256=anchor, **args)
        assert admit.call_count == read.call_count == 1
        assert materialize.call_count == (0 if successor is None else 1)
        assert result == prep.prepare_envelope_dispatch(expected_preparation_request_sha256=anchor,
                       **dict(args, artifacts=list(reversed(args["artifacts"]))))
        assert admit.call_count == read.call_count == 2
    value = result.to_dict()
    assert result.request_bytes == request and result.request_sha256 == anchor
    assert result.preparation_sha256 == probe.sha(result.preparation_bytes)
    assert v2._wire(value) == result.preparation_bytes
    assert value["admission_sha256"] == admitted.admission_sha256
    assert value["requirements"] == admitted.to_dict()["requirements"]
    assert value["successor_descriptor"] == admitted.to_dict()["successor_descriptor"]
    assert value["successor_result"] == (None if successor is None else successor.to_dict())
    assert value["block_reason"] == expected_reason
    assert value["descriptor_runtime_verified"] is False
    assert value["downstream_provenance"] == "unqualified"
    assert all(getattr(result, f) is False and value[f] is False and json.loads(request)[f] is False
               for f in prep.AUTHORITY_FLAGS)
    assert not hasattr(result, "reverification_plan")
    assert not hasattr(result, "execute")
    with pytest.raises(FrozenInstanceError):
        result.execution_authorized = True
    copy = result.to_dict()
    copy["responsibilities"].clear()
    assert len(result.to_dict()["responsibilities"]) == len(args["artifacts"])
    rows = value["responsibilities"]
    assert [{k: v for k, v in row.items() if k not in (
        "preparation_status", "preparation_reason", "responsibility_discharged")} for row in rows] == value["requirements"]["requirements"]
    assert value["unresolved_artifact_ids"] == [r["artifact_id"] for r in rows]
    assert all(r["responsibility_discharged"] is False for r in rows)
    candidate = value["candidate_obligation"]
    if expected_reason is not None or args["obligation"] is None:
        assert candidate is None and value["candidate_obligation_sha256"] is None
        assert value["disposition"] == ("blocked" if expected_reason is not None else "analysis_materialized")
    else:
        assert value["disposition"] == "obligation_prepared"
        assert value["candidate_obligation_sha256"] == probe.sha(v2._wire(candidate))
        old = args["obligation"]
        assert candidate["source_analysis_id"] == successor.analysis_id
        assert candidate["graph_fingerprint"] == successor.graph_fingerprint
        assert candidate["semantic_context_fingerprint"] == successor.semantic_context.fingerprint
        assert candidate["requested_verifier_ids"] == list(old.requested_verifier_ids)
        assert candidate["parameters"] == dict(old.parameters)
        assert candidate["obligation_type"] == old.obligation_type
        assert candidate["observation_ids"] == [o.observation_id for o in successor.observations]
        assert candidate["evidence_ids"] == [e.evidence_id for e in successor.evidence]
    for row in rows:
        kind = row["artifact_type"]
        if kind == "analysis":
            assert row["preparation_status"] == (
                "successor_materialized" if successor is not None and successor.status.value == "completed" else "blocked")
        elif kind == "verification_receipt":
            assert row["preparation_status"] == ("obligation_prepared" if candidate is not None else "blocked")
        else:
            assert kind == "finding" and row["preparation_status"] == "blocked"
            assert row["preparation_reason"] == "fresh_receipt_and_rule_evaluation_required"
    return result, value


def emit(record, key, result, value):
    record("oi10_r3e3_" + key, json.dumps({
        "preparation_sha256": result.preparation_sha256, "request_sha256": result.request_sha256,
        "record": value, "operational_calls": 0}, sort_keys=True))


@pytest.mark.parametrize("mode", probe.MODES)
@pytest.mark.parametrize("backend", probe.BACKENDS)
@pytest.mark.parametrize("case", probe.CASES)
@pytest.mark.parametrize("selection", tuple(ReplaySelectionMode))
def test_real_preparation_matrix(mode, backend, case, selection, tmp_path, record_testsuite_property):
    args, admitted, successor = setup(tmp_path, mode, backend, case, selection)
    before = [v2._wire(x.to_dict()) for x in args["artifacts"]]
    if case in ("source_absent", "target_absent"):
        reason = case
    elif case in ("no_match", "incomplete"):
        reason = "successor_" + case
    elif selection is ReplaySelectionMode.EXACT_IDS and mode == "ordered":
        # Both order and context cases reverse the parallel occurrences. The
        # exact historical selected witness differs from the fresh one.
        assert args["artifacts"][0].evidence[0].provenance["edge_attributes"] == {"variant": 1}
        assert successor.evidence[0].provenance["edge_attributes"] == {"variant": 2}
        assert args["obligation"].evidence_ids != tuple(e.evidence_id for e in successor.evidence)
        reason = "exact_selection_absent"
    else:
        reason = None
    result, value = check(args, admitted, successor, reason)
    assert before == [v2._wire(x.to_dict()) for x in args["artifacts"]]
    assert len(value["responsibilities"]) == 3
    assert all(r["validity_floor"] == ("recheck_required" if case == "order" else "stale")
               for r in value["responsibilities"])
    emit(record_testsuite_property, "_".join((mode, backend, case, selection.value)), result, value)


@pytest.mark.parametrize("population", ("analysis", "receipt"))
def test_bounded_population(tmp_path, population, record_testsuite_property):
    args, admitted, successor = setup(tmp_path, "canonical", population=population)
    result, value = check(args, admitted, successor, None)
    assert len(value["responsibilities"]) == (1 if population == "analysis" else 2)
    emit(record_testsuite_property, population, result, value)


@pytest.mark.parametrize("case,reason", [
    ("foreign", "verifier_not_requested"),
    ("version", "historical_verifier_mismatch"),
    ("unsupported", "verifier_obligation_unsupported"),
])
def test_descriptor_blockers(case, reason, tmp_path, record_testsuite_property):
    args, admitted, successor = setup(tmp_path, "canonical")
    d = args["descriptor"]
    args["descriptor"] = replace(d, **{
        "foreign": {"verifier_id": "foreign"},
        "version": {"version": "different"},
        "unsupported": {"supported_obligation_types": ("foreign",)},
    }[case])
    result, value = check(args, admitted, successor, reason)
    emit(record_testsuite_property, "descriptor_" + case, result, value)


@pytest.mark.parametrize("case,reason,reapprove", [
    ("missing_request", "preparation_request_anchor", False),
    ("wrong_request", "preparation_request_digest", False),
    ("changed_descriptor", "preparation_request_digest", False),
    ("wrong_admission", "preparation_admission_digest", True),
    ("wrong_successor", "preparation_successor_anchor_mismatch", True),
    ("wrong_result", "preparation_successor_anchor_mismatch", True),
    ("missing_successor", "preparation_successor_anchor_mismatch", True),
    ("forged_admission", "preparation_request_invalid", False),
    ("changed_scope", "preparation_admission_request", False),
    ("changed_selection", "preparation_admission_request", False),
])
def test_refusals(case, reason, reapprove, tmp_path, record_testsuite_property):
    args, admitted, _ = setup(tmp_path)
    anchor = probe.sha(prep.build_preparation_request(**args))
    if case == "missing_request":
        anchor = None
    elif case == "wrong_request":
        anchor = "0"*64
    elif case == "changed_descriptor":
        args["descriptor"] = replace(args["descriptor"], version="different")
    elif case in ("wrong_admission", "wrong_successor", "wrong_result"):
        args[{"wrong_admission": "expected_admission_sha256",
              "wrong_successor": "expected_successor_envelope_sha256",
              "wrong_result": "expected_successor_result_sha256"}[case]] = "0"*64
    elif case == "missing_successor":
        args.update(expected_successor_envelope_sha256=None, expected_successor_result_sha256=None)
    elif case == "forged_admission":
        args["admitted_record"] = admission.EnvelopeAdmissionRecord(admitted.request_bytes, admitted.admission_bytes)
    elif case == "changed_scope":
        args["successor_graph"] = args["predecessor_graph"]
    elif case == "changed_selection":
        args["selection_mode"] = ReplaySelectionMode.OBSERVATION_SEMANTICS
    if reapprove:
        anchor = probe.sha(prep.build_preparation_request(**args))
    with prior.no_execution(), patch.object(prep, "_materialize", wraps=prep._materialize) as materialize:
        with pytest.raises(prep.EnvelopePreparationError, match="^" + reason + "$"):
            prep.prepare_envelope_dispatch(expected_preparation_request_sha256=anchor, **args)
        assert materialize.call_count == 0
    record_testsuite_property("oi10_r3e3_refusal_" + case, json.dumps({
        "reason": reason, "reapproved_proposal": reapprove, "materializations": 0, "operational_calls": 0}))


@pytest.mark.parametrize("case,reason", [
    ("multiple_observations", "semantic_selection_ambiguous"),
    ("multiple_witnesses", "semantic_selection_ambiguous"),
    ("duplicate_id", "successor_alias_collision"),
    ("missing_match", "semantic_selection_absent"),
    ("missing_evidence", "successor_evidence_absent"),
])
def test_selection_fault_predicate(case, reason, tmp_path, record_testsuite_property):
    # Explicitly injected local selection inputs, not claimed genuine archive
    # captures. Public preparation independently checks the exact raw result.
    args, _, successor = setup(tmp_path, "canonical", selection=ReplaySelectionMode.OBSERVATION_SEMANTICS)
    o = successor.observations[0]
    if case == "multiple_observations":
        successor = replace(successor, observations=(o, replace(o, observation_id="other")))
    elif case == "multiple_witnesses":
        successor = replace(successor, observations=(replace(o, evidence_ids=(*o.evidence_ids,"other")),))
    elif case == "duplicate_id":
        successor = replace(successor, observations=(o,o))
    elif case == "missing_match":
        successor = replace(successor, observations=())
    else:
        successor = replace(successor, evidence=())
    with prior.no_execution():
        candidate, actual = prep._select(args["artifacts"][0], successor, args["obligation"],
                                        args["selection_mode"], args["successor_graph"])
        assert candidate is None and actual == reason
    record_testsuite_property("oi10_r3e3_selection_fault_" + case, json.dumps({
        "reason": reason, "injected_not_archive": True, "operational_calls": 0}))


def test_persistent_mutation(tmp_path, record_testsuite_property):
    args, _, _ = setup(tmp_path, "canonical")
    anchor = probe.sha(prep.build_preparation_request(**args))
    real = prep._successor
    def changed(*a):
        result = real(*a)
        args["rule"].metadata["mutation"] = True
        return result
    with prior.no_execution(), patch.object(prep, "_successor", side_effect=changed):
        with pytest.raises(prep.EnvelopePreparationError, match="^preparation_admission_request$"):
            prep.prepare_envelope_dispatch(expected_preparation_request_sha256=anchor, **args)
    record_testsuite_property("oi10_r3e3_mutation", json.dumps({"refused": True, "operational_calls": 0}))


def test_structure():
    tree = ast.parse((ROOT / "audit_engine/semantic_audit/evolution/envelope_preparation.py").read_bytes())
    calls = {n.func.id if isinstance(n.func, ast.Name) else n.func.attr
             for n in ast.walk(tree) if isinstance(n, ast.Call) and
             isinstance(n.func, (ast.Name, ast.Attribute))}
    assert {"admit_envelope_request", "read_archive", "read_ordered", "read_canonical",
            "_materialize", "_select", "validate_obligation_binding"} <= calls
    assert not calls & {"execute", "execute_chain", "replay_analysis", "replay_envelope",
                        "rebase_verification_obligation", "capture_analysis", "verify", "evaluate",
                        "create_verified", "append_artifact", "append_record", "store_archive",
                        "resolve", "compatible"}
