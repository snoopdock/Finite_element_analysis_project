"""R3e.5 detached installed lifecycle: separate proposal and invocation processes.

The parent harness validates and supplies fixture anchors. They are integrity
premises, not authentication or an external durable approval ledger.
"""
from contextlib import contextmanager, ExitStack
from dataclasses import replace
import itertools
import json
from pathlib import Path
import sys
from unittest.mock import patch

# -I excludes the script directory; admit only the explicitly copied test probe.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import oi10_r3d5_installed_probe as prior

from audit_engine.semantic_audit.evolution import envelope_admission as admission
from audit_engine.semantic_audit.evolution import envelope_preparation as prep
from audit_engine.semantic_audit.evolution import envelope_lifecycle as life
from audit_engine.semantic_audit.evolution import execution as direct, replay, intent_execution, AuditLongTermMemory
from audit_engine.semantic_audit.integration import reverification_orchestration as bridge
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2, ordered_capture as ordered, canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis.models import VerificationStatus
from audit_engine.semantic_audit.verification import VerificationService, VerifierRegistry, ObservationContractVerifier, VerificationObligation
from audit_engine.semantic_audit.verification.models import VerificationAttempt, VerificationDecision
from audit_engine.semantic_audit.rules import RuleEvaluator, SemanticAuditRule
from audit_engine.semantic_audit.findings import FindingFactory

SELECTIONS = tuple(replay.ReplaySelectionMode)
sha = prior.sha


@contextmanager
def no_legacy():
    targets = [
        (v2, "capture_analysis"), (ordered, "capture_ordered"), (canonical, "capture_canonical"),
        (prior.envelope_replay, "replay_envelope"),
        (replay, "replay_analysis"), (replay, "rebase_verification_obligation"),
        (direct, "replay_analysis"), (direct, "rebase_verification_obligation"),
        (direct.IncrementalReverificationExecutor, "execute"), (intent_execution, "execute_chain"),
        (bridge, "prepare_reverification_orchestration"), (bridge, "run_budget_aware_reverification"),
        (AuditLongTermMemory, "append_artifact"), (AuditLongTermMemory, "append_record"),
        (prior.envelope_archive, "store_archive"),
    ]
    with ExitStack() as stack:
        spies = [stack.enter_context(patch.object(owner, name, side_effect=AssertionError(name)))
                 for owner, name in targets]
        yield
        assert all(spy.call_count == 0 for spy in spies)


def service_for(verifier):
    registry = VerifierRegistry()
    if verifier is not None:
        registry.register(verifier)
    return VerificationService(registry)


def fixture_inputs(root, anchor, commit, selection):
    mode, backend, case = (anchor[k] for k in ("mode", "backend", "case"))
    scope = prior.fixture(mode, backend, case, commit)
    keys = {k: anchor[k] for k in ("expected_link_sha256", "expected_predecessor_sha256")}
    keys["expected_archive_sha256"] = anchor["archive_sha256"]
    stored = prior.envelope_archive.load_archive(root, **keys, **scope)
    assert sha(stored.raw) == anchor["archive_sha256"] and len(stored.raw) == anchor["size"]
    old, graph = prior.result_for(stored.transition.predecessor_raw, mode, prior.args_for(scope, "predecessor"))
    new = None if stored.transition.successor_raw is None else prior.result_for(
        stored.transition.successor_raw, mode, prior.args_for(scope, "successor"))[0]
    prior.check_walk(old, backend, prior.PREDECESSOR_WALK[case])
    prior.check_walk(new, backend, prior.SUCCESSOR_WALK[case])
    # Deterministic reconstruction of the fixture's historical chain is
    # outside the lifecycle trace. The approved request independently binds
    # all these bytes, so it cannot substitute a new historical population.
    population = prior.chain(old, graph)
    obs = old.observations[0]
    obligation = VerificationObligation.from_analysis_result(
        old, obligation_type="observation_contract", observation_ids=[obs.observation_id],
        evidence_ids=list(obs.evidence_ids), requested_verifier_ids=["observation-contract"],
        parameters={"subject_id": "a", "predicate": "IMPORTS", "object_id": "c"})
    rule = SemanticAuditRule(rule_id="installed.r3d5.fixture", version="1",
        obligation_type="observation_contract", title="Verified fixture observation",
        finding_message="The explicit fixture observation matched.")
    args = dict(artifacts=population, obligation=obligation, rule=rule, selection_mode=selection,
                archive_raw=stored.raw, **keys, **scope)
    return args, new


def propose(root, archive, commit, selection):
    with no_legacy():
        args, _ = fixture_inputs(root, archive, commit, selection)
        req = prior.envelope_planning.assess_envelope_requirements(
            target_analysis_id=args["artifacts"][0].analysis_id,
            **{k: v for k, v in args.items() if k not in ("obligation", "rule", "selection_mode")})
        args["expected_requirements_sha256"] = req.requirement_sha256
        with patch.object(VerificationService, "verify", side_effect=AssertionError("proposal verification")) as verify, \
             patch.object(RuleEvaluator, "evaluate", side_effect=AssertionError("proposal rule")) as evaluate, \
             patch.object(FindingFactory, "create_verified", side_effect=AssertionError("proposal finding")) as finding:
            admission_request = admission.build_admission_request(**args)
            admitted = admission.admit_envelope_request(expected_request_sha256=sha(admission_request), **args)
            successor = admitted.to_dict()["successor_descriptor"]
            preparation_inputs = dict(args, expected_admission_request_sha256=admitted.request_sha256,
                expected_admission_sha256=admitted.admission_sha256,
                expected_successor_envelope_sha256=None if successor is None else successor["envelope_sha256"],
                expected_successor_result_sha256=None if successor is None else successor["result_sha256"],
                descriptor=ObservationContractVerifier.descriptor)
            preparation_request = prep.build_preparation_request(**preparation_inputs)
            prepared = prep.prepare_envelope_dispatch(
                expected_preparation_request_sha256=sha(preparation_request), **preparation_inputs)
            lifecycle_request = life.build_lifecycle_request(
                expected_preparation_request_sha256=prepared.request_sha256,
                expected_preparation_sha256=prepared.preparation_sha256, **preparation_inputs)
            assert verify.call_count == evaluate.call_count == finding.call_count == 0
    return dict(archive=archive, selection=selection.value,
        requirements_sha256=req.requirement_sha256, admission_request_sha256=admitted.request_sha256,
        admission_sha256=admitted.admission_sha256, admission_request=json.loads(admission_request),
        admission=admitted.to_dict(), preparation_request_sha256=prepared.request_sha256,
        preparation_sha256=prepared.preparation_sha256, preparation_request=json.loads(preparation_request),
        preparation=prepared.to_dict(), lifecycle_request_sha256=sha(lifecycle_request),
        lifecycle_request=json.loads(lifecycle_request))


def bound_inputs(root, anchor, commit):
    args, new = fixture_inputs(root, anchor["archive"], commit, replay.ReplaySelectionMode(anchor["selection"]))
    args["expected_requirements_sha256"] = anchor["requirements_sha256"]
    declared = anchor["preparation_request"]
    inputs = dict(args, expected_admission_request_sha256=anchor["admission_request_sha256"],
                  expected_admission_sha256=anchor["admission_sha256"],
                  expected_successor_envelope_sha256=declared["successor_envelope_sha256"],
                  expected_successor_result_sha256=declared["successor_result_sha256"],
                  descriptor=ObservationContractVerifier.descriptor,
                  expected_preparation_request_sha256=anchor["preparation_request_sha256"],
                  expected_preparation_sha256=anchor["preparation_sha256"])
    assert life.build_lifecycle_request(**inputs) == v2._wire(anchor["lifecycle_request"])
    return inputs, new


def check_record(value, anchor):
    assert value["preparation"] == anchor["preparation"]
    assert value["preparation_sha256"] == anchor["preparation_sha256"]
    assert value["request_sha256"] == anchor["lifecycle_request_sha256"]
    assert all(value[f] is False for f in life.AUTHORITY_FLAGS)
    assert value["historical_lifecycle_mutated"] is False
    assert value["unresolved_artifact_ids"] == anchor["preparation"]["unresolved_artifact_ids"]
    rows = value["responsibilities"]
    extra = {"local_execution_resolved", "local_execution_status", "local_execution_reason", "reconciliation"}
    assert [{k: v for k, v in row.items() if k not in extra} for row in rows] == anchor["preparation"]["responsibilities"]
    assert all(not row["responsibility_discharged"] for row in rows)
    assert value["unresolved_local_execution_ids"] == [r["artifact_id"] for r in rows if not r["local_execution_resolved"]]
    for k in ("receipt", "finding"):
        assert value[k + "_sha256"] == (None if value[k] is None else sha(v2._wire(value[k])))


def invoke(inputs, anchor, verifier, fault=None):
    service = service_for(verifier)
    before = [v2._wire(x.to_dict()) for x in inputs["artifacts"]]
    graph_bytes = [ordered.ordered_graph_bytes(inputs[k]) for k in ("predecessor_graph", "successor_graph")]
    real_eval = RuleEvaluator.evaluate
    with ExitStack() as stack:
        calls = stack.enter_context(patch.object(service, "verify", wraps=service.verify))
        actual = None if verifier is None else stack.enter_context(patch.object(verifier, "verify", wraps=verifier.verify))
        rules = stack.enter_context(patch.object(RuleEvaluator, "evaluate", autospec=True,
            side_effect=RuntimeError("controlled rule failure") if fault=="rule" else real_eval))
        findings = stack.enter_context(patch.object(FindingFactory, "create_verified",
            side_effect=RuntimeError("controlled finding failure") if fault=="finding" else None,
            wraps=None if fault=="finding" else FindingFactory.create_verified))
        outcome = life.execute_envelope_lifecycle(
            expected_lifecycle_request_sha256=anchor["lifecycle_request_sha256"],
            verification_service=service, **inputs)
    value = outcome.to_dict()
    assert outcome.request_bytes == v2._wire(anchor["lifecycle_request"])
    assert outcome.evidence_sha256 == sha(v2._wire(value))
    assert calls.call_count == value["verification_service_invocations"] <= 1
    assert actual is None or actual.call_count == calls.call_count
    if calls.call_count:
        candidate, successor = calls.call_args.args
        assert calls.call_args.kwargs["verifier_id"] == inputs["descriptor"].verifier_id
        assert calls.call_args.kwargs["semantic_graph"] is not inputs["successor_graph"]
        assert candidate.to_dict() == anchor["preparation"]["candidate_obligation"]
        assert successor.to_dict() == anchor["preparation"]["successor_result"]
    assert before == [v2._wire(x.to_dict()) for x in inputs["artifacts"]]
    assert graph_bytes == [ordered.ordered_graph_bytes(inputs[k]) for k in ("predecessor_graph", "successor_graph")]
    check_record(value, anchor)
    return dict(evidence_sha256=outcome.evidence_sha256, record=value,
                calls=[calls.call_count, rules.call_count, findings.call_count])


def read_case(root, anchor, commit):
    with no_legacy():
        inputs, new = bound_inputs(root, anchor, commit)
        row = invoke(inputs, anchor, ObservationContractVerifier())
    a = anchor["archive"]
    eligible = a["case"] in ("order", "context") and not (
        a["mode"] == "ordered" and anchor["selection"] == replay.ReplaySelectionMode.EXACT_IDS.value)
    v = row["record"]
    if eligible:
        assert row["calls"] == [1, 2, 1]
        assert v["status"] == "locally_reconciled" and v["runtime_descriptor_verified"] is True
        assert v["receipt"]["decision"] == "confirmed" and v["receipt"]["evidence_state"] == "validated"
        assert v["receipt"]["evidence_ids"] == [e.evidence_id for e in new.evidence]
        assert v["rule_evaluation"]["disposition"] == "triggered"
        assert v["finding"]["receipt_id"] == v["receipt"]["receipt_id"] and v["finding"]["lifecycle_status"] == "open"
        assert not v["unresolved_local_execution_ids"]
    else:
        assert row["calls"] == [0, 0, 0] and v["status"] == "blocked"
        assert v["reason"] == anchor["preparation"]["block_reason"]
        assert v["receipt"] is v["finding"] is v["rule_evaluation"] is None
        assert len(v["unresolved_local_execution_ids"]) == (2 if a["case"] in ("order","context") else 3)
    assert len(v["unresolved_artifact_ids"]) == 3
    return dict(archive_sha256=a["archive_sha256"], mode=a["mode"], backend=a["backend"],
                case=a["case"], selection=anchor["selection"], **row)


class FaultVerifier(ObservationContractVerifier):
    def __init__(self, kind):
        self.kind = kind

    def verify(self, obligation, context):
        if self.kind == "exception":
            raise RuntimeError("controlled")
        if self.kind == "interrupt":
            raise KeyboardInterrupt()
        if self.kind == "mutation":
            context.semantic_graph.edges.reverse()
        if self.kind in ("partial", "inconclusive", "refuted", "error"):
            decision, state = {
                "partial": (VerificationDecision.CONFIRMED, VerificationStatus.VALIDATED),
                "inconclusive": (VerificationDecision.INCONCLUSIVE, VerificationStatus.INCONCLUSIVE),
                "refuted": (VerificationDecision.REFUTED, VerificationStatus.VALIDATED),
                "error": (VerificationDecision.ERROR, VerificationStatus.INCONCLUSIVE),
            }[self.kind]
            return VerificationAttempt.create(obligation_id=obligation.obligation_id,
                verifier_id=self.descriptor.verifier_id, verifier_version=self.descriptor.version,
                decision=decision, evidence_state=state,
                evidence_ids=() if self.kind=="partial" else obligation.evidence_ids,
                error="controlled" if self.kind=="error" else None)
        attempt = super().verify(obligation, context)
        if self.kind == "identity":
            return replace(attempt, attempt_id="foreign")
        if self.kind == "descriptor_change":
            self.descriptor = replace(self.descriptor, version="changed")
        return attempt


def controls(root, anchor, commit):
    rows = {}
    with no_legacy():
        inputs, _ = bound_inputs(root, anchor, commit)
        for kind, status, reason, unresolved in (
            ("missing", "blocked", "runtime_verifier_missing", 2),
            ("version", "blocked", "runtime_descriptor_mismatch", 2),
            ("capability", "blocked", "runtime_descriptor_mismatch", 2),
            ("exception", "failed", "stage_failed", 2),
            ("interrupt", "interrupted", "interrupted", 2),
            ("partial", "partial", "receipt_nonterminal", 2),
            ("inconclusive", "partial", "receipt_nonterminal", 2),
            ("error", "partial", "receipt_nonterminal", 2),
            ("refuted", "locally_reconciled", None, 0),
            ("identity", "failed", "stage_failed", 2),
            ("mutation", "failed", "scope_changed", 3),
            ("descriptor_change", "failed", "scope_changed", 3),
            ("rule", "failed", "stage_failed", 1),
            ("finding", "failed", "stage_failed", 1),
        ):
            verifier = None if kind=="missing" else FaultVerifier(kind)
            if kind=="version":
                verifier.descriptor = replace(verifier.descriptor, version="different")
            if kind=="capability":
                verifier.descriptor = replace(verifier.descriptor, supported_obligation_types=("foreign",))
            row = invoke(inputs, anchor, verifier, fault=kind)
            v = row["record"]
            assert (v["status"], v["reason"], len(v["unresolved_local_execution_ids"])) == (status, reason, unresolved)
            assert row["calls"][0] == (0 if kind in ("missing","version","capability") else 1)
            assert v["finding"] is None
            assert (v["receipt"] is not None) == (kind in ("partial","inconclusive","error","refuted","rule","finding"))
            if kind=="refuted":
                assert v["rule_evaluation"]["disposition"] == "not_triggered"
            rows[kind] = row
        for kind in ("wrong_request", "wrong_preparation"):
            service = service_for(ObservationContractVerifier())
            altered = dict(inputs)
            expected = "0"*64
            reason = "lifecycle_request_digest"
            if kind=="wrong_preparation":
                altered["expected_preparation_sha256"] = "0"*64
                expected = sha(life.build_lifecycle_request(**altered))
                reason = "lifecycle_preparation_digest"
            with patch.object(service,"verify",side_effect=AssertionError("unapproved call")) as verify:
                try:
                    life.execute_envelope_lifecycle(expected_lifecycle_request_sha256=expected,
                                                     verification_service=service, **altered)
                except life.EnvelopeLifecycleError as exc:
                    assert str(exc) == reason
                else:
                    raise AssertionError("unapproved lifecycle accepted")
                assert verify.call_count == 0
            rows[kind] = {"refusal":reason,"calls":[0,0,0]}
    return rows


def main():
    manifest, checkout, commit, phase, root, anchor_file = (
        Path(sys.argv[1]), Path(sys.argv[2]).resolve(), sys.argv[3], sys.argv[4], Path(sys.argv[5]), Path(sys.argv[6]))
    raw = anchor_file.read_bytes()
    anchors = json.loads(raw)
    if phase == "approve":
        assert len(anchors) == 24
        cases = [propose(root,a,commit,s) for a,s in itertools.product(anchors,SELECTIONS)]
        extra = {}
    else:
        assert phase == "read" and len(anchors) == 72
        cases = [read_case(root,a,commit) for a in anchors]
        sample = next(a for a in anchors if a["archive"]["mode"]=="canonical" and
            a["archive"]["backend"]=="reference" and a["archive"]["case"]=="order" and
            a["selection"]==replay.ReplaySelectionMode.EXACT_IDS.value)
        extra = {"controls": controls(root,sample,commit)}
    origin = prior.installed_origins(manifest,checkout,commit)
    for name in ("envelope_admission","envelope_preparation","envelope_lifecycle"):
        assert "audit_engine/semantic_audit/evolution/"+name+".py" in origin["verified_source"]
    print(json.dumps({**origin, "anchors_sha256":sha(raw), "cases":cases, **extra},sort_keys=True))


if __name__ == "__main__":
    main()
