"""R3e.2 exact historical admission, without execution or legacy plan conversion."""
from contextlib import ExitStack, contextmanager
from dataclasses import FrozenInstanceError, replace
import ast
import json
from pathlib import Path
from unittest.mock import patch

import pytest

import oi10_r3d5_installed_probe as probe
import test_oi10_r3e1_consumer_boundary as prior
from audit_engine.semantic_audit.evolution import envelope_admission as admission
from audit_engine.semantic_audit.evolution import envelope_archive, envelope_planning, envelope_replay
from audit_engine.semantic_audit.evolution import execution as direct, intent_execution, replay
from audit_engine.semantic_audit.evolution import AuditLongTermMemory
from audit_engine.semantic_audit.integration import reverification_orchestration as bridge
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2, ordered_capture as ordered, canonical_capture as canonical
from audit_engine.semantic_audit.rules import RuleEvaluator
from audit_engine.semantic_audit.verification import VerificationService, VerificationObligation
from audit_engine.semantic_audit.findings import FindingFactory

ROOT = Path(__file__).resolve().parents[2]


def setup(tmp_path, mode="ordered", backend="reference", case="order"):
    scope, stored, old, new, population, service, requirements, args = prior.setup(tmp_path, mode, backend, case)
    cat = args["catalog"]
    return dict(
        artifacts=population, obligation=next(iter(cat.obligations.values())),
        rule=next(iter(cat.rules.values())), selection_mode=replay.ReplaySelectionMode.EXACT_IDS,
        archive_raw=stored.raw, expected_archive_sha256=stored.archive_sha256,
        expected_link_sha256=stored.transition.link_sha256,
        expected_predecessor_sha256=probe.sha(stored.transition.predecessor_raw),
        expected_requirements_sha256=requirements.requirement_sha256, **scope,
    ), requirements, new


def requirements_for(args):
    fields = {k: v for k, v in args.items() if k not in (
        "obligation", "rule", "selection_mode", "expected_requirements_sha256")}
    old = next(x for x in args["artifacts"] if type(x).__name__ == "GraphAnalysisResult")
    return envelope_planning.assess_envelope_requirements(target_analysis_id=old.analysis_id, **fields)


@contextmanager
def no_execution():
    # Real readers/planners stay live. Any operational route is a test failure,
    # including a caught exception subsequently translated into a refusal.
    targets = [
        (v2, "capture_analysis"), (ordered, "capture_ordered"),
        (canonical, "capture_canonical"), (envelope_replay, "replay_envelope"),
        (replay, "replay_analysis"), (replay, "rebase_verification_obligation"),
        (direct, "replay_analysis"), (direct, "rebase_verification_obligation"),
        (direct.IncrementalReverificationExecutor, "execute"),
        (intent_execution, "execute_chain"),
        (bridge, "prepare_reverification_orchestration"),
        (bridge, "run_budget_aware_reverification"),
        (VerificationService, "verify"), (RuleEvaluator, "evaluate"),
        (FindingFactory, "create_verified"), (FindingFactory, "create"),
        (AuditLongTermMemory, "append_artifact"), (AuditLongTermMemory, "append_record"),
        (envelope_archive, "store_archive"),
    ]
    with ExitStack() as stack:
        spies = [stack.enter_context(patch.object(owner, name, side_effect=AssertionError(name)))
                 for owner, name in targets]
        yield
        assert all(spy.call_count == 0 for spy in spies)


def emit(record, key, value):
    record("oi10_r3e2_" + key, json.dumps(value, sort_keys=True))


def approve(args):
    raw = admission.build_admission_request(**args)
    return raw, probe.sha(raw)  # Independent fixture premise, not real producer authentication.


def check(args, requirements):
    raw, anchor = approve(args)
    with no_execution(), \
         patch.object(admission, "read_archive", wraps=admission.read_archive) as reader, \
         patch.object(admission, "assess_envelope_requirements",
                      wraps=admission.assess_envelope_requirements) as planner:
        result = admission.admit_envelope_request(expected_request_sha256=anchor, **args)
        assert reader.call_count == planner.call_count == 1
        assert result == admission.admit_envelope_request(expected_request_sha256=anchor,
                     **dict(args, artifacts=list(reversed(args["artifacts"]))))
        assert reader.call_count == planner.call_count == 2
    assert type(result) is admission.EnvelopeAdmissionRecord
    assert result.request_bytes == raw and result.request_sha256 == anchor
    assert result.admission_sha256 == probe.sha(result.admission_bytes)
    value = result.to_dict()
    assert v2._wire(value) == result.admission_bytes
    assert value["disposition"] == "admitted_historical_correspondence"
    assert value["requirements_sha256"] == requirements.requirement_sha256
    assert value["requirements"] == requirements.to_dict()
    assert value["archive_sha256"] == args["expected_archive_sha256"]
    assert value["link_sha256"] == args["expected_link_sha256"]
    assert value["predecessor_sha256"] == args["expected_predecessor_sha256"]
    assert value["downstream_provenance"] == "unqualified"
    assert not hasattr(result, "reverification_plan")
    assert all(getattr(result, flag) is False and value[flag] is False and
               json.loads(raw)[flag] is False for flag in admission.AUTHORITY_FLAGS)
    with pytest.raises(FrozenInstanceError):
        result.execution_authorized = True
    copy = result.to_dict()
    copy["execution_authorized"] = True
    assert result.to_dict()["execution_authorized"] is False
    assert admission.build_admission_request(**args) == raw
    return result, value


@pytest.mark.parametrize("mode", probe.MODES)
@pytest.mark.parametrize("backend", probe.BACKENDS)
@pytest.mark.parametrize("case", probe.CASES)
def test_admit_real_archive_preserves_review(mode, backend, case, tmp_path, record_testsuite_property):
    args, req, new = setup(tmp_path, mode, backend, case)
    before = [v2._wire(x.to_dict()) for x in args["artifacts"]]
    result, value = check(args, req)
    expected_transition = case if case in ("source_absent", "target_absent", "incomplete") else "replayed"
    expected_status = None if case in ("source_absent", "target_absent") else (
        case if case in ("no_match", "incomplete") else "completed")
    assert value["transition_status"] == expected_transition
    assert value["successor_analysis_status"] == expected_status
    assert (value["successor_descriptor"] is None) == (new is None)
    if new is not None:
        assert value["successor_descriptor"]["result_sha256"] == probe.sha(v2._wire(new.to_dict()))
    assert all(r["validity_floor"] == ("recheck_required" if case == "order" else "stale")
               for r in value["requirements"]["requirements"])
    assert before == [v2._wire(x.to_dict()) for x in args["artifacts"]]
    assert len(value["requirements"]["requirements"]) == 3
    assert value["requirements"]["baseline"]["conservative"]["task_count"] == (0 if case == "order" else 3)
    emit(record_testsuite_property, "_".join((mode, backend, case)), {
        "admission_sha256": result.admission_sha256, "request_sha256": result.request_sha256,
        "record": value, "operational_calls": 0, "input_bytes_unchanged": True,
    })


@pytest.mark.parametrize("kind", ("analysis", "receipt", "semantic", "scope"))
def test_bounded_population_and_selection(kind, tmp_path, record_testsuite_property):
    args, _, _ = setup(tmp_path)
    if kind == "analysis":
        args.update(artifacts=args["artifacts"][:1], obligation=None, rule=None, selection_mode=None)
    elif kind == "receipt":
        args.update(artifacts=args["artifacts"][:2], rule=None)
    else:
        args["selection_mode"] = (replay.ReplaySelectionMode.OBSERVATION_SEMANTICS if kind == "semantic"
                                  else replay.ReplaySelectionMode.ANALYSIS_SCOPE)
    req = requirements_for(args)
    args["expected_requirements_sha256"] = req.requirement_sha256
    result, value = check(args, req)
    assert len(value["requirements"]["requirements"]) == {"analysis": 1, "receipt": 2, "semantic": 3, "scope": 3}[kind]
    assert json.loads(result.request_bytes)["selection_mode"] == (
        None if args["selection_mode"] is None else args["selection_mode"].value)
    emit(record_testsuite_property, "population_" + kind, {
        "request_sha256": result.request_sha256, "admission_sha256": result.admission_sha256,
        "record": value})


@pytest.mark.parametrize("case,reason", [
    ("request_missing", "admission_request_anchor"),
    ("request_wrong", "admission_request_digest"),
    ("archive_missing", "admission_archive_shape"),
    ("archive_digest", "admission_archive_digest"),
    ("link_missing", "admission_anchor_shape"),
    ("predecessor_missing", "admission_anchor_shape"),
    ("requirement_missing", "admission_anchor_shape"),
    ("selection_string", "admission_obligation_scope"),
    ("selection_changed", "admission_request_digest"),
    ("duplicate", "admission_population_shape"),
    ("missing_analysis", "admission_analysis_scope"),
    ("missing_receipt", "admission_chain_scope"),
    ("missing_obligation", "admission_obligation_scope"),
    ("foreign_obligation", "admission_obligation_binding"),
    ("foreign_finding", "admission_finding_binding"),
    ("rule_changed", "admission_request_digest"),
    ("population_truncated", "admission_request_digest"),
])
def test_refuse_unapproved_or_malformed_request(case, reason, tmp_path, record_testsuite_property):
    args, _, _ = setup(tmp_path)
    _, anchor = approve(args)
    if case == "request_missing":
        anchor = None
    elif case == "request_wrong":
        anchor = "0" * 64
    elif case == "archive_missing":
        args["archive_raw"] = None
    elif case == "archive_digest":
        args["archive_raw"] += b" "
    elif case in ("link_missing", "predecessor_missing", "requirement_missing"):
        args[{"link_missing": "expected_link_sha256", "predecessor_missing": "expected_predecessor_sha256",
              "requirement_missing": "expected_requirements_sha256"}[case]] = None
    elif case == "selection_string":
        args["selection_mode"] = "exact_ids"
    elif case == "selection_changed":
        args["selection_mode"] = replay.ReplaySelectionMode.OBSERVATION_SEMANTICS
    elif case == "duplicate":
        args["artifacts"] = [args["artifacts"][0], args["artifacts"][0]]
    elif case == "missing_analysis":
        args["artifacts"] = args["artifacts"][1:]
    elif case == "missing_receipt":
        args["artifacts"] = [args["artifacts"][0], args["artifacts"][2]]
    elif case == "missing_obligation":
        args["obligation"] = None
    elif case == "foreign_obligation":
        args["obligation"] = replace(args["obligation"], source_analysis_id="foreign")
    elif case == "foreign_finding":
        args["artifacts"][2] = replace(args["artifacts"][2], receipt_id="foreign")
    elif case == "rule_changed":
        args["rule"] = replace(args["rule"], metadata={"changed": True})
    elif case == "population_truncated":
        args.update(artifacts=args["artifacts"][:2], rule=None)
    with no_execution(), \
         patch.object(admission, "read_archive", wraps=admission.read_archive) as reader:
        with pytest.raises(admission.EnvelopeAdmissionError, match="^" + reason + "$"):
            admission.admit_envelope_request(expected_request_sha256=anchor, **args)
        assert reader.call_count == 0
    emit(record_testsuite_property, "pre_" + case, {"refusal": reason, "archive_reads": 0, "operational_calls": 0})


@pytest.mark.parametrize("case,reason", [
    ("link", "admission_correspondence_invalid"),
    ("predecessor", "admission_correspondence_invalid"),
    ("requirements", "admission_requirements_digest"),
    ("authority", "admission_correspondence_invalid"),
    ("scope", "admission_correspondence_invalid"),
    ("same_alias", "admission_historical_result"),
])
def test_rehashed_proposal_cannot_replace_independent_correspondence(case, reason, tmp_path, record_testsuite_property):
    args, _, new = setup(tmp_path)
    if case in ("link", "predecessor", "requirements"):
        key = {"link": "expected_link_sha256", "predecessor": "expected_predecessor_sha256",
               "requirements": "expected_requirements_sha256"}[case]
        args[key] = "0" * 64
    elif case == "authority":
        value = json.loads(args["archive_raw"])
        value["publication_authorized"] = True
        args["archive_raw"] = v2._wire(value)
        args["expected_archive_sha256"] = probe.sha(args["archive_raw"])
    elif case == "scope":
        args["successor_graph"] = args["predecessor_graph"]
    elif case == "same_alias":
        assert new.analysis_id == args["artifacts"][0].analysis_id
        assert v2._wire(new.to_dict()) != v2._wire(args["artifacts"][0].to_dict())
        args.update(artifacts=[new], obligation=None, selection_mode=None, rule=None)
        req = requirements_for(args)
        assert req.to_dict()["target_correspondence"] == "artifact_correspondence_refused"
        args["expected_requirements_sha256"] = req.requirement_sha256
    _, anchor = approve(args)
    with no_execution():
        with pytest.raises(admission.EnvelopeAdmissionError, match="^" + reason + "$"):
            admission.admit_envelope_request(expected_request_sha256=anchor, **args)
    emit(record_testsuite_property, "rehashed_" + case, {
        "refusal": reason, "proposal_digest_recomputed": True, "operational_calls": 0})


def test_persistent_rule_mutation_refused(tmp_path, record_testsuite_property):
    args, _, _ = setup(tmp_path)
    _, anchor = approve(args)
    real = admission.assess_envelope_requirements
    def changed(**kwargs):
        result = real(**kwargs)
        args["rule"].metadata["mutation"] = True
        return result
    with no_execution(), patch.object(admission, "assess_envelope_requirements", side_effect=changed):
        with pytest.raises(admission.EnvelopeAdmissionError, match="^admission_request_changed$"):
            admission.admit_envelope_request(expected_request_sha256=anchor, **args)
    emit(record_testsuite_property, "mutation", {"refusal": "admission_request_changed", "operational_calls": 0})


def test_non_executable_structure():
    tree = ast.parse((ROOT / "audit_engine/semantic_audit/evolution/envelope_admission.py").read_bytes())
    imports = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    imports += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert not any(any(t in n for t in ("intent_execution", "orchestration", "envelope_replay",
                                      "execution_memory", "memory_queries", "findings.factory", "rules.evaluator"))
                   for n in imports)
    calls = {n.func.id if isinstance(n.func, ast.Name) else n.func.attr
             for n in ast.walk(tree) if isinstance(n, ast.Call) and
             isinstance(n.func, (ast.Name, ast.Attribute))}
    assert {"read_archive", "assess_envelope_requirements", "validate_receipt_identity",
            "validate_obligation_binding", "build_admission_request"} <= calls
    assert not calls & {"execute", "execute_chain", "replay_analysis", "replay_envelope",
                        "rebase_verification_obligation", "capture_analysis", "verify", "evaluate",
                        "create_verified", "append_artifact", "append_record", "store_archive"}
