"""R3e.4 actual receipt/finding execution with non-destructive reconciliation."""
from contextlib import contextmanager, ExitStack
from dataclasses import replace
import ast
import json
from pathlib import Path
from unittest.mock import patch

import pytest

import oi10_r3d5_installed_probe as probe
import test_oi10_r3e2_envelope_admission as admission_tests
import test_oi10_r3e3_envelope_preparation as prior
from audit_engine.semantic_audit.evolution import envelope_lifecycle as life
from audit_engine.semantic_audit.evolution import envelope_preparation as prep
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2, ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis.models import VerificationStatus
from audit_engine.semantic_audit.verification import VerificationService, VerifierRegistry, ObservationContractVerifier
from audit_engine.semantic_audit.verification.models import VerificationAttempt, VerificationDecision
from audit_engine.semantic_audit.rules import RuleEvaluator
from audit_engine.semantic_audit.findings import FindingFactory

ROOT = Path(__file__).resolve().parents[2]


def setup(tmp_path, mode="canonical", backend="reference", case="order",
          selection=ReplaySelectionMode.EXACT_IDS, population="full"):
    args, admitted, successor = prior.setup(tmp_path, mode, backend, case, selection, population)
    request = prep.build_preparation_request(**args)
    prepared = prep.prepare_envelope_dispatch(expected_preparation_request_sha256=probe.sha(request), **args)
    inputs = dict(args, expected_preparation_request_sha256=prepared.request_sha256,
                  expected_preparation_sha256=prepared.preparation_sha256)
    return inputs, prepared, successor


def service_for(verifier=None):
    registry = VerifierRegistry()
    if verifier is not None:
        registry.register(verifier)
    return VerificationService(registry)


@contextmanager
def no_legacy():
    # Allow actual registered verification, evaluation and guarded finding
    # creation; prohibit all prior operational routes and publication.
    p = admission_tests
    targets = [
        (p.v2, "capture_analysis"), (p.ordered, "capture_ordered"),
        (p.canonical, "capture_canonical"), (p.envelope_replay, "replay_envelope"),
        (p.replay, "replay_analysis"), (p.replay, "rebase_verification_obligation"),
        (p.direct, "replay_analysis"), (p.direct, "rebase_verification_obligation"),
        (p.direct.IncrementalReverificationExecutor, "execute"),
        (p.intent_execution, "execute_chain"),
        (p.bridge, "prepare_reverification_orchestration"),
        (p.bridge, "run_budget_aware_reverification"),
        (p.AuditLongTermMemory, "append_artifact"), (p.AuditLongTermMemory, "append_record"),
        (p.envelope_archive, "store_archive"),
    ]
    with ExitStack() as stack:
        spies = [stack.enter_context(patch.object(owner, name, side_effect=AssertionError(name)))
                 for owner, name in targets]
        yield
        assert all(spy.call_count == 0 for spy in spies)


def invoke(inputs, service, verifier=None):
    raw = life.build_lifecycle_request(**inputs)
    before = [v2._wire(x.to_dict()) for x in inputs["artifacts"]]
    graphs = [ordered.ordered_graph_bytes(inputs[k]) for k in ("predecessor_graph", "successor_graph")]
    real_eval = RuleEvaluator.evaluate
    with no_legacy(), ExitStack() as stack:
        service_spy = stack.enter_context(patch.object(service, "verify", wraps=service.verify))
        eval_spy = stack.enter_context(patch.object(RuleEvaluator, "evaluate", autospec=True, side_effect=real_eval))
        finding_spy = stack.enter_context(patch.object(FindingFactory, "create_verified",
                                                       wraps=FindingFactory.create_verified))
        verifier_spy = (None if verifier is None else stack.enter_context(
            patch.object(verifier, "verify", wraps=verifier.verify)))
        result = life.execute_envelope_lifecycle(expected_lifecycle_request_sha256=probe.sha(raw),
                                                 verification_service=service, **inputs)
    value = result.to_dict()
    assert result.request_bytes == raw and result.request_sha256 == probe.sha(raw)
    assert result.evidence_sha256 == probe.sha(result.evidence_bytes)
    assert v2._wire(value) == result.evidence_bytes
    assert service_spy.call_count == value["verification_service_invocations"] <= 1
    if verifier_spy is not None:
        assert verifier_spy.call_count == service_spy.call_count
    if service_spy.call_count:
        candidate, analysis = service_spy.call_args.args
        graph = service_spy.call_args.kwargs["semantic_graph"]
        assert graph is not inputs["successor_graph"]
        assert candidate.to_dict() == value["preparation"]["candidate_obligation"]
        assert analysis.to_dict() == value["preparation"]["successor_result"]
        assert service_spy.call_args.kwargs["verifier_id"] == inputs["descriptor"].verifier_id
        assert value["working_graph_sha256"] == probe.sha(ordered.ordered_graph_bytes(graph))
    assert before == [v2._wire(x.to_dict()) for x in inputs["artifacts"]]
    assert graphs == [ordered.ordered_graph_bytes(inputs[k]) for k in ("predecessor_graph", "successor_graph")]
    return result, value, (service_spy.call_count, eval_spy.call_count, finding_spy.call_count)


def check_record(value, prepared):
    pv = prepared.to_dict()
    assert value["preparation"] == pv
    assert value["preparation_sha256"] == prepared.preparation_sha256
    assert value["unresolved_artifact_ids"] == pv["unresolved_artifact_ids"]
    assert value["historical_lifecycle_mutated"] is False
    assert all(value[f] is False for f in life.AUTHORITY_FLAGS)
    extra = {"local_execution_resolved", "local_execution_status", "local_execution_reason", "reconciliation"}
    rows = value["responsibilities"]
    assert [{k: v for k, v in row.items() if k not in extra} for row in rows] == pv["responsibilities"]
    assert all(row["responsibility_discharged"] is False for row in rows)
    assert value["unresolved_local_execution_ids"] == [r["artifact_id"] for r in rows if not r["local_execution_resolved"]]
    for name in ("receipt", "finding"):
        assert value[name + "_sha256"] == (None if value[name] is None else probe.sha(v2._wire(value[name])))


def emit(record, key, result, value, calls):
    record("oi10_r3e4_" + key, json.dumps({
        "request_sha256": result.request_sha256, "evidence_sha256": result.evidence_sha256,
        "record": value, "service_rule_protected_finding_calls": list(calls), "legacy_calls": 0,
    }, sort_keys=True))


@pytest.mark.parametrize("mode", probe.MODES)
@pytest.mark.parametrize("backend", probe.BACKENDS)
@pytest.mark.parametrize("case", probe.CASES)
@pytest.mark.parametrize("selection", tuple(ReplaySelectionMode))
def test_lifecycle_matrix(mode, backend, case, selection, tmp_path, record_testsuite_property):
    inputs, prepared, successor = setup(tmp_path, mode, backend, case, selection)
    verifier = ObservationContractVerifier()
    result, value, calls = invoke(inputs, service_for(verifier), verifier)
    check_record(value, prepared)
    eligible = case in ("order", "context") and not (
        mode == "ordered" and selection is ReplaySelectionMode.EXACT_IDS)
    if eligible:
        assert calls == (1, 2, 1)
        assert value["status"] == "locally_reconciled" and value["reason"] is None
        assert value["runtime_descriptor_verified"] is True
        assert value["receipt"]["decision"] == "confirmed"
        assert value["receipt"]["evidence_state"] == "validated"
        assert value["receipt"]["evidence_ids"] == [e.evidence_id for e in successor.evidence]
        assert value["receipt"]["obligation_id"] == value["preparation"]["candidate_obligation"]["obligation_id"]
        assert value["rule_evaluation"]["disposition"] == "triggered"
        assert value["finding"]["receipt_id"] == value["receipt"]["receipt_id"]
        assert value["finding"]["lifecycle_status"] == "open"
        assert not value["unresolved_local_execution_ids"]
    else:
        assert calls == (0, 0, 0)
        assert value["status"] == "blocked" and value["reason"] == prepared.to_dict()["block_reason"]
        assert value["receipt"] is value["rule_evaluation"] is value["finding"] is None
        assert value["runtime_descriptor_verified"] is False
        expected = 2 if case in ("order", "context") else 3
        assert len(value["unresolved_local_execution_ids"]) == expected
    assert len(value["unresolved_artifact_ids"]) == 3
    emit(record_testsuite_property, "_".join((mode, backend, case, selection.value)), result, value, calls)


@pytest.mark.parametrize("population", ("analysis", "receipt"))
def test_population(population, tmp_path, record_testsuite_property):
    inputs, prepared, _ = setup(tmp_path, population=population)
    verifier = ObservationContractVerifier()
    result, value, calls = invoke(inputs, service_for(verifier), verifier)
    check_record(value, prepared)
    assert calls == ((0, 0, 0) if population == "analysis" else (1, 0, 0))
    assert value["status"] == ("analysis_only" if population == "analysis" else "locally_reconciled")
    assert not value["unresolved_local_execution_ids"]
    assert value["finding"] is value["rule_evaluation"] is None
    emit(record_testsuite_property, population, result, value, calls)


@pytest.mark.parametrize("kind", ("missing", "version", "capability"))
def test_runtime_descriptor(kind, tmp_path, record_testsuite_property):
    inputs, prepared, _ = setup(tmp_path)
    verifier = None if kind == "missing" else ObservationContractVerifier()
    if kind == "version":
        verifier.descriptor = replace(verifier.descriptor, version="different")
    elif kind == "capability":
        verifier.descriptor = replace(verifier.descriptor, supported_obligation_types=("foreign",))
    result, value, calls = invoke(inputs, service_for(verifier), verifier)
    check_record(value, prepared)
    assert calls == (0, 0, 0)
    assert value["status"] == "blocked" and value["runtime_descriptor_verified"] is False
    assert value["reason"] == ("runtime_verifier_missing" if kind == "missing" else "runtime_descriptor_mismatch")
    assert len(value["unresolved_local_execution_ids"]) == 2
    emit(record_testsuite_property, "registry_" + kind, result, value, calls)


class ControlledVerifier(ObservationContractVerifier):
    """Injected verifier behaviors, not claims about production verifier results."""

    def __init__(self, kind):
        self.kind = kind

    def verify(self, obligation, context):
        if self.kind == "exception":
            raise RuntimeError("controlled failure")
        if self.kind == "interrupt":
            raise KeyboardInterrupt()
        if self.kind == "mutation":
            context.semantic_graph.edges.reverse()
        if self.kind in ("refuted", "inconclusive", "error", "partial"):
            decision, state = {
                "refuted": (VerificationDecision.REFUTED, VerificationStatus.VALIDATED),
                "inconclusive": (VerificationDecision.INCONCLUSIVE, VerificationStatus.INCONCLUSIVE),
                "error": (VerificationDecision.ERROR, VerificationStatus.INCONCLUSIVE),
                "partial": (VerificationDecision.CONFIRMED, VerificationStatus.VALIDATED),
            }[self.kind]
            return VerificationAttempt.create(
                obligation_id=obligation.obligation_id, verifier_id=self.descriptor.verifier_id,
                verifier_version=self.descriptor.version, decision=decision, evidence_state=state,
                evidence_ids=() if self.kind == "partial" else obligation.evidence_ids,
                error="controlled error" if self.kind == "error" else None,
            )
        attempt = super().verify(obligation, context)
        if self.kind == "identity":
            return replace(attempt, attempt_id="foreign")
        if self.kind == "descriptor_change":
            self.descriptor = replace(self.descriptor, version="changed")
        return attempt


@pytest.mark.parametrize("kind,status,reason,has_receipt,unresolved", [
    ("exception", "failed", "stage_failed", False, 2),
    ("interrupt", "interrupted", "interrupted", False, 2),
    ("inconclusive", "partial", "receipt_nonterminal", True, 2),
    ("error", "partial", "receipt_nonterminal", True, 2),
    ("partial", "partial", "receipt_nonterminal", True, 2),
    ("identity", "failed", "stage_failed", False, 2),
    ("descriptor_change", "failed", "scope_changed", False, 3),
    ("mutation", "failed", "scope_changed", False, 3),
    ("refuted", "locally_reconciled", None, True, 0),
])
def test_controlled_verifier(kind, status, reason, has_receipt, unresolved, tmp_path, record_testsuite_property):
    inputs, prepared, _ = setup(tmp_path)
    verifier = ControlledVerifier(kind)
    service = service_for(verifier)
    # Mutation intentionally changes the private working graph; the generic
    # invoke helper's post-call exact graph assertion would reject this fault.
    raw = life.build_lifecycle_request(**inputs)
    before = [ordered.ordered_graph_bytes(inputs[k]) for k in ("predecessor_graph", "successor_graph")]
    with no_legacy(), patch.object(service, "verify", wraps=service.verify) as call, \
         patch.object(verifier, "verify", wraps=verifier.verify) as actual, \
         patch.object(FindingFactory, "create_verified", side_effect=AssertionError("unexpected finding")) as factory:
        result = life.execute_envelope_lifecycle(expected_lifecycle_request_sha256=probe.sha(raw),
                                                 verification_service=service, **inputs)
        assert call.call_count == actual.call_count == 1 and factory.call_count == 0
    value = result.to_dict()
    check_record(value, prepared)
    assert value["status"] == status and value["reason"] == reason
    assert (value["receipt"] is not None) == has_receipt
    assert len(value["unresolved_local_execution_ids"]) == unresolved
    assert value["finding"] is None
    if kind == "refuted":
        assert value["receipt"]["decision"] == "refuted"
        assert value["rule_evaluation"]["disposition"] == "not_triggered"
        assert next(r for r in value["responsibilities"] if r["artifact_type"] == "finding")[
            "reconciliation"]["disposition"] == "finding_not_triggered"
    else:
        assert value["rule_evaluation"] is None
    assert before == [ordered.ordered_graph_bytes(inputs[k]) for k in ("predecessor_graph", "successor_graph")]
    emit(record_testsuite_property, "controlled_" + kind, result, value, (1, int(kind == "refuted"), 0))


@pytest.mark.parametrize("stage", ("rule", "finding"))
def test_downstream_failure_retains_receipt(stage, tmp_path, record_testsuite_property):
    inputs, prepared, _ = setup(tmp_path)
    verifier = ObservationContractVerifier()
    service = service_for(verifier)
    raw = life.build_lifecycle_request(**inputs)
    owner, method = (RuleEvaluator, "evaluate") if stage == "rule" else (FindingFactory, "create_verified")
    with no_legacy(), patch.object(owner, method, side_effect=RuntimeError("controlled downstream failure")) as fault:
        result = life.execute_envelope_lifecycle(expected_lifecycle_request_sha256=probe.sha(raw),
                                                 verification_service=service, **inputs)
        assert fault.call_count == 1
    value = result.to_dict()
    check_record(value, prepared)
    assert value["status"] == "failed" and value["last_stage"] == stage
    assert value["reason"] == "stage_failed" and value["receipt"]["decision"] == "confirmed"
    assert (value["rule_evaluation"] is not None) == (stage == "finding")
    assert value["finding"] is None and len(value["unresolved_local_execution_ids"]) == 1
    emit(record_testsuite_property, "downstream_" + stage, result, value, (1, 1, int(stage == "finding")))


@pytest.mark.parametrize("kind,reason,reapprove", [
    ("missing", "lifecycle_request_anchor", False),
    ("wrong", "lifecycle_request_digest", False),
    ("changed_descriptor", "lifecycle_preparation_request", False),
    ("wrong_preparation", "lifecycle_preparation_digest", True),
    ("changed_scope", "lifecycle_request_invalid", False),
    ("forged_record", "lifecycle_request_invalid", False),
    ("wrong_service", "lifecycle_service_type", False),
])
def test_refusals(kind, reason, reapprove, tmp_path, record_testsuite_property):
    inputs, prepared, _ = setup(tmp_path)
    service = service_for(ObservationContractVerifier())
    anchor = probe.sha(life.build_lifecycle_request(**inputs))
    if kind == "missing":
        anchor = None
    elif kind == "wrong":
        anchor = "0"*64
    elif kind == "changed_descriptor":
        inputs["descriptor"] = replace(inputs["descriptor"], version="different")
    elif kind == "wrong_preparation":
        inputs["expected_preparation_sha256"] = "0"*64
    elif kind == "changed_scope":
        inputs["successor_graph"] = inputs["predecessor_graph"]
    elif kind == "forged_record":
        inputs["prepared_record"] = prep.EnvelopePreparationRecord(prepared.request_bytes, prepared.preparation_bytes)
    if reapprove:
        anchor = probe.sha(life.build_lifecycle_request(**inputs))
    with admission_tests.no_execution():
        with pytest.raises(life.EnvelopeLifecycleError, match="^" + reason + "$"):
            life.execute_envelope_lifecycle(expected_lifecycle_request_sha256=anchor,
                verification_service=object() if kind == "wrong_service" else service, **inputs)
    record_testsuite_property("oi10_r3e4_refusal_" + kind, json.dumps({
        "reason": reason, "reapproved_proposal": reapprove, "operational_calls": 0}))


def test_repeated_invocations_not_receipt_identity(tmp_path, record_testsuite_property):
    inputs, prepared, _ = setup(tmp_path)
    verifier = ObservationContractVerifier()
    service = service_for(verifier)
    a, av, ac = invoke(inputs, service, verifier)
    b, bv, bc = invoke(inputs, service, verifier)
    check_record(av, prepared)
    check_record(bv, prepared)
    assert ac == bc == (1, 2, 1)
    assert av["invocation_id"] != bv["invocation_id"] and a.evidence_sha256 != b.evidence_sha256
    assert a.request_sha256 == b.request_sha256
    assert {k: v for k, v in av.items() if k != "invocation_id"} == {k: v for k, v in bv.items() if k != "invocation_id"}
    assert av["receipt"]["receipt_id"] == bv["receipt"]["receipt_id"]
    record_testsuite_property("oi10_r3e4_repeated", json.dumps({
        "a": a.evidence_sha256, "b": b.evidence_sha256,
        "invocation_ids": [av["invocation_id"], bv["invocation_id"]],
        "same_deterministic_receipt": True, "actual_verifier_invocations": 2}))


def test_structure():
    tree = ast.parse((ROOT / "audit_engine/semantic_audit/evolution/envelope_lifecycle.py").read_bytes())
    calls = {n.func.id if isinstance(n.func, ast.Name) else n.func.attr
             for n in ast.walk(tree) if isinstance(n, ast.Call) and
             isinstance(n.func, (ast.Name, ast.Attribute))}
    assert {"prepare_envelope_dispatch", "_successor", "_select", "verify", "evaluate",
            "create_verified", "validate_receipt_identity", "reconcile_finding"} <= calls
    assert not calls & {"execute", "execute_chain", "replay_analysis", "replay_envelope",
                        "rebase_verification_obligation", "capture_analysis", "append_artifact",
                        "append_record", "store_archive", "resolve", "compatible"}
