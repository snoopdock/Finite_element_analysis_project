"""Opt-in single-chain intent-aware execution using the existing scheduler.

This module does not replace the default v1 executor, establish incremental
coverage, persist evidence, or authorize lifecycle changes. An independently
approved exact chain request is a premise, not authentication.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
import json
from uuid import uuid4

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis.results import GraphAnalysisResult
from audit_engine.semantic_audit.graph.analysis.models import AnalysisType, AnalysisStatus, VerificationStatus
from audit_engine.semantic_audit.graph.analysis.evidence import EvidenceRecord
from audit_engine.semantic_audit.graph.analysis.observations import SemanticObservation
from audit_engine.semantic_audit.verification.models import VerificationContext, VerificationDecision
from audit_engine.semantic_audit.verification.integrity import validate_receipt_identity
from . import intent_replay as replay, legacy_intent as legacy
from .execution import (
    IncrementalReverificationExecutor, ReverificationReplayCatalog,
    ReverificationTaskExecution, TaskExecutionStatus, ArtifactReplacement,
)
from .reverification import ReverificationAction
from .reconciliation import reconcile_analysis, reconcile_receipt, target_absent_reconciliation
from .replay import ReplayStatus, ReplaySelectionMode, rebase_verification_obligation

REQUEST_SCHEMA = "semantic_intent_execution_request/v2"
EXECUTION_SCHEMA = "semantic_intent_execution_evidence/v2"
Status = replay.CaptureReplayStatus
_require = replay._require


@dataclass(frozen=True)
class CaptureSource:
    catalog: replay.CaptureCatalog
    receipt_sha256: str


@dataclass(frozen=True)
class LegacySource:
    policy: legacy.LegacyAdmissionPolicy
    binding: legacy.LegacyBinding
    binding_sha256: str


@dataclass(frozen=True)
class IntentExecutionEvidence:
    """Immutable detached evidence; not the v1 scheduler's publication API."""
    request_bytes: bytes
    evidence_bytes: bytes
    successor_capture: v2.AnalysisCapture | None

    @property
    def evidence_sha256(self):
        return v2.sha256(self.evidence_bytes)

    @property
    def succeeded(self):
        return json.loads(self.evidence_bytes)["succeeded"] is True


def _source_scope(source):
    if type(source) is CaptureSource:
        _require(type(source.catalog) is replay.CaptureCatalog and replay._digest_text(source.receipt_sha256),
                 "source_scope")
        return "capture", source.receipt_sha256
    _require(type(source) is LegacySource and type(source.policy) is legacy.LegacyAdmissionPolicy and
             type(source.binding) is legacy.LegacyBinding and replay._digest_text(source.binding_sha256),
             "source_scope")
    return "legacy", source.binding_sha256


def _chain(catalog, plan, graph, context):
    """Explicit one-analysis, optionally one receipt and one finding chain."""
    _require(type(catalog) is ReverificationReplayCatalog and len(catalog.analyses) == 1 and
             len(catalog.receipts) <= 1 and len(catalog.findings) <= len(catalog.receipts) and
             len(catalog.obligations) == len(catalog.receipts) == len(catalog.selection_modes) and
             len(catalog.rules) == len(catalog.findings), "chain_scope")
    old = next(iter(catalog.analyses.values()))
    _require(type(old) is GraphAnalysisResult and set(catalog.analyses) == {old.analysis_id} and
             old.graph_fingerprint == replay.graph_fingerprint(graph) and
             old.semantic_context == context, "historical_scope")
    expected = {old.analysis_id: ("analysis", ReverificationAction.RERUN_ANALYSIS, ())}
    obligation = receipt = finding = rule = mode = None
    if catalog.receipts:
        receipt = next(iter(catalog.receipts.values()))
        obligation = catalog.obligations.get(receipt.obligation_id)
        mode = catalog.selection_modes.get(receipt.obligation_id)
        _require(set(catalog.receipts) == {receipt.receipt_id} and
                 set(catalog.obligations) == set(catalog.selection_modes) == {receipt.obligation_id} and
                 receipt.source_analysis_id == old.analysis_id and obligation is not None, "obligation_scope")
        _require(type(mode) is ReplaySelectionMode, "selection_mode")
        try:
            VerificationContext(old, graph).validate_obligation_binding(obligation)
            validate_receipt_identity(receipt, obligation)
        except ValueError as exc:
            raise replay.CaptureAdmissionError("obligation_binding") from exc
        # The existing semantic reselection can broaden a subset or match
        # multiple signatures. Admit only complete, unambiguous single-witness
        # observation selection here; exact IDs and explicitly whole-analysis
        # selection are separate modes.
        if mode is ReplaySelectionMode.OBSERVATION_SEMANTICS:
            chosen = [o for o in old.observations if o.observation_id in obligation.observation_ids]
            _require(len(chosen) == 1 and len(chosen[0].evidence_ids) == 1 and
                     set(chosen[0].evidence_ids) == set(obligation.evidence_ids), "selection_scope")
        elif mode is ReplaySelectionMode.ANALYSIS_SCOPE:
            _require(set(obligation.observation_ids) == {o.observation_id for o in old.observations} and
                     set(obligation.evidence_ids) == {e.evidence_id for e in old.evidence}, "selection_scope")
        expected[receipt.receipt_id] = ("verification_receipt", ReverificationAction.REVERIFY_RECEIPT,
                                        (old.analysis_id,))
    if catalog.findings:
        finding = next(iter(catalog.findings.values()))
        key = (finding.rule_id, finding.rule_version)
        rule = catalog.rules.get(key)
        _require(set(catalog.findings) == {finding.finding_id} and set(catalog.rules) == {key} and
                 rule is not None and (rule.rule_id, rule.version) == key and
                 finding.receipt_id == receipt.receipt_id and finding.obligation_id == obligation.obligation_id and
                 finding.graph_fingerprint == old.graph_fingerprint and
                 finding.semantic_context_fingerprint == context.fingerprint and
                 set(finding.evidence_ids) <= set(receipt.evidence_ids) and
                 rule.obligation_type == obligation.obligation_type, "finding_binding")
        expected[finding.finding_id] = ("finding", ReverificationAction.REEVALUATE_FINDING,
                                        (receipt.receipt_id,))
    _require(len(expected) == 1 + len(catalog.receipts) + len(catalog.findings), "artifact_collision")
    tasks = plan.tasks
    _require(len(tasks) == len(expected) and len({t.task_id for t in tasks}) == len(tasks) and
             {t.artifact_id for t in tasks} == set(expected), "plan_scope")
    for t in tasks:
        artifact_type, action, prereqs = expected[t.artifact_id]
        _require(t.artifact_type == artifact_type and t.action is action and
                 t.prerequisite_artifact_ids == prereqs, "plan_prerequisites")
    return old, obligation, receipt, finding, rule, mode


def execution_request_bytes(*, source, catalog, evolution, assessment, before_graph, after_graph,
                            backend="reference"):
    """Build exact request bytes for independent approval, not approval itself."""
    route, anchor = _source_scope(source)
    before, after = evolution.before_snapshot, evolution.after_snapshot
    _require(before.graph_fingerprint == replay.graph_fingerprint(before_graph) and
             after.graph_fingerprint == replay.graph_fingerprint(after_graph), "snapshot_binding")
    plan = assessment.reverification_plan
    _require(plan.before_snapshot_id == before.snapshot_id and plan.after_snapshot_id == after.snapshot_id and
             assessment.impact_report.before_snapshot_id == before.snapshot_id and
             assessment.impact_report.after_snapshot_id == after.snapshot_id, "plan_binding")
    old, obligation, receipt, finding, rule, mode = _chain(catalog, plan, before_graph, before.semantic_context)
    return v2._wire({"schema": REQUEST_SCHEMA, "route": route, "source_sha256": anchor,
                    "before_snapshot_sha256": v2._snapshot_sha(before_graph),
                    "after_snapshot_sha256": v2._snapshot_sha(after_graph),
                    "before_context": before.semantic_context.to_dict(),
                    "after_context": after.semantic_context.to_dict(),
                    "plan": plan.to_dict(), "backend": backend,
                    "historical_analysis": old.to_dict(),
                    "historical_obligation": obligation.to_dict() if obligation else None,
                    "historical_receipt": receipt.to_dict() if receipt else None,
                    "historical_finding": finding.to_dict() if finding else None,
                    "historical_rule": rule.to_dict() if rule else None,
                    "selection_mode": mode.value if mode else None})


def _materialize(capture, graph, context):
    """Fresh, checked capture only; not a general v1 artifact reader.

    Reconstruct exact typed values for existing verification consumers, and
    require byte-for-byte reserialization before giving them the result.
    """
    _, plan, receipt = replay._checked(capture, capture.receipt_sha256, graph, context)
    value = json.loads(capture.result_bytes)
    observations = tuple(SemanticObservation(**{**o, "evidence_ids": tuple(o["evidence_ids"])})
                         for o in value["observations"])
    evidence = tuple(EvidenceRecord(**{**e, "verification_status": VerificationStatus(e["verification_status"])})
                     for e in value["evidence"])
    result = GraphAnalysisResult(
        analysis_id=value["analysis_id"], query_id=value["query_id"],
        analysis_type=AnalysisType(value["analysis_type"]), status=AnalysisStatus(value["status"]),
        algorithm=value["algorithm"], graph_fingerprint=value["graph_fingerprint"],
        source_entities=tuple(value["source_entities"]), discovered_entities=tuple(value["discovered_entities"]),
        observations=observations, evidence=evidence, parameters=value["parameters"],
        metadata=value["metadata"], semantic_context=context, schema_version=value["schema_version"])
    _require(v2._wire(result.to_dict()) == capture.result_bytes, "materialized_result")
    return result, plan, receipt


class _IntentExecutor(IncrementalReverificationExecutor):
    """Private adapter to the measured scheduler, not a second planner."""
    def __init__(self, service, source, before_graph, backend):
        super().__init__(service)
        self.source = source
        self.before_graph = before_graph
        self.backend = backend
        self.link = None
        self.capture = None

    def _execute_analysis(self, task, catalog, after_graph, evolution, successor_analyses, analyses, replacements):
        old = catalog.analyses[task.artifact_id]
        route, anchor = _source_scope(self.source)
        scope = dict(predecessor_graph=self.before_graph,
                     predecessor_context=evolution.before_snapshot.semantic_context,
                     successor_graph=after_graph, successor_context=evolution.after_snapshot.semantic_context,
                     backend=self.backend)
        expected_intent = None
        if route == "capture":
            prior = self.source.catalog.get(anchor)
            if prior is not None:
                _require(prior.result_bytes == v2._wire(old.to_dict()), "historical_result_binding")
                expected_intent = json.loads(prior.receipt_bytes)["intent_sha256"]
            out = replay.replay_capture(self.source.catalog, anchor, **scope)
            _require(type(out) is replay.CaptureReplay and out.predecessor_receipt_sha256 == anchor,
                     "replay_link_scope")
        else:
            _require(self.source.binding.result_bytes == v2._wire(old.to_dict()), "historical_result_binding")
            out = legacy.replay_legacy(self.source.policy, self.source.binding, anchor, **scope)
            _require(type(out) is legacy.LegacyReplayLink and out.binding_sha256 == anchor, "replay_link_scope")
            expected_intent = out.effective_intent_sha256
            if out.recovery_mode is not None:
                _require(out.legacy_analysis_id == old.analysis_id and
                         out.historical_result_sha256 == v2.sha256(self.source.binding.result_bytes),
                         "replay_link_scope")
        _require(type(out.status) is Status, "replay_status_type")
        status = out.status
        successor = None
        if status is Status.REPLAYED or (status is Status.INCOMPLETE and out.capture is not None):
            _require(type(out.capture) is v2.AnalysisCapture and replay._digest_text(expected_intent),
                     "successor_binding")
            successor, plan, receipt = _materialize(out.capture, after_graph, scope["successor_context"])
            _require(receipt["intent_sha256"] == expected_intent and successor.query_id == old.query_id and
                     successor.analysis_type is old.analysis_type and successor.source_entities == old.source_entities and
                     receipt["backend"] == self.backend, "successor_binding")
            _require((successor.status is AnalysisStatus.INCOMPLETE) == (status is Status.INCOMPLETE),
                     "successor_status")
        else:
            _require(out.capture is None, "unexpected_successor")
        if status is Status.SOURCE_ABSENT or status is Status.TARGET_ABSENT:
            source_id = old.source_entities[0]
            target = old.parameters.get("target_entity")
            _require((status is Status.SOURCE_ABSENT and not after_graph.has_node(source_id)) or
                     (status is Status.TARGET_ABSENT and old.analysis_type is AnalysisType.PATH and
                      after_graph.has_node(source_id) and not after_graph.has_node(target)), "absence_binding")
            self.link = out.to_dict()
            return ReverificationTaskExecution(
                task.task_id, "analysis", old.analysis_id, task.action, TaskExecutionStatus.NOT_APPLICABLE,
                None, out.reason, target_absent_reconciliation("analysis", old.analysis_id, out.reason))
        if status in (Status.INVALID_PROVENANCE, Status.UNSUPPORTED, Status.AMBIGUOUS_INTENT,
                      Status.INCOMPLETE, Status.EXECUTION_FAILED):
            self.link = out.to_dict()
            self.capture = out.capture
            raise replay.CaptureAdmissionError(status.value + ":" + out.reason)
        _require(status is Status.REPLAYED and successor is not None, "unknown_replay_status")
        reconciliation = reconcile_analysis(old, successor)
        reconciliation = replace(reconciliation, details={
            **reconciliation.details, "comparison_scope": "legacy_result_projection_only",
            "effective_intent_sha256": expected_intent, "successor_capture_sha256": out.capture.receipt_sha256})
        self.link = out.to_dict()
        self.capture = out.capture
        successor_analyses[old.analysis_id] = successor
        analyses.append(successor)
        replacements.append(ArtifactReplacement("analysis", old.analysis_id, successor.analysis_id))
        return ReverificationTaskExecution(
            task.task_id, "analysis", old.analysis_id, task.action, TaskExecutionStatus.COMPLETED,
            successor.analysis_id, "intent_replayed", reconciliation)

    def _execute_receipt(self, task, catalog, after_graph, evolution, task_status,
                         successor_analyses, successor_obligations, successor_receipts,
                         obligations, receipts, replacements):
        old_receipt = catalog.receipts[task.artifact_id]
        source_id = old_receipt.source_analysis_id
        upstream = task_status.get(source_id)
        _require(upstream is not None, "missing_analysis_prerequisite")
        if upstream.status is not TaskExecutionStatus.COMPLETED:
            # Measured scheduler's existing propagation of FAILED/BLOCKED or
            # genuine NOT_APPLICABLE; no old-analysis fallback is reachable.
            _require(upstream.status is TaskExecutionStatus.FAILED or
                     upstream.status is TaskExecutionStatus.BLOCKED or
                     upstream.status is TaskExecutionStatus.NOT_APPLICABLE, "upstream_status")
            return super()._execute_receipt(task, catalog, after_graph, evolution, task_status,
                                            successor_analyses, successor_obligations, successor_receipts,
                                            obligations, receipts, replacements)
        successor = successor_analyses.get(source_id)
        _require(successor is not None and self.capture is not None and
                 v2._wire(successor.to_dict()) == self.capture.result_bytes, "successor_binding")
        old_obligation = catalog.obligations[old_receipt.obligation_id]
        old_analysis = catalog.analyses[source_id]
        mode = catalog.selection_modes[old_obligation.obligation_id]
        _require(type(mode) is ReplaySelectionMode, "selection_mode")
        if mode is ReplaySelectionMode.OBSERVATION_SEMANTICS:
            old_observation = next(o for o in old_analysis.observations if o.observation_id in old_obligation.observation_ids)
            signature = (old_observation.subject_id, old_observation.predicate, old_observation.object_id)
            matches = [o for o in successor.observations if (o.subject_id,o.predicate,o.object_id) == signature]
            _require(len(matches) <= 1 and all(len(o.evidence_ids) == 1 for o in matches), "selection_ambiguous")
        rebased = rebase_verification_obligation(old_obligation, predecessor_analysis=old_analysis,
                                               successor_analysis=successor, selection_mode=mode)
        _require(type(rebased.status) is ReplayStatus and rebased.selection_mode is mode and
                 rebased.predecessor_obligation_id == old_obligation.obligation_id, "obligation_replay_scope")
        if rebased.status is ReplayStatus.TARGET_NO_LONGER_PRESENT:
            _require(rebased.obligation is None, "unexpected_obligation")
            reason = "selected_witness_absent:" + rebased.reason
            return ReverificationTaskExecution(
                task.task_id, "verification_receipt", old_receipt.receipt_id, task.action,
                TaskExecutionStatus.NOT_APPLICABLE, None, reason,
                target_absent_reconciliation("verification_receipt", old_receipt.receipt_id, reason))
        _require(rebased.status is ReplayStatus.REPLAYED and rebased.obligation is not None,
                 "unknown_obligation_status")
        obligation = rebased.obligation
        registered = self.verification_service.registry.get(old_receipt.verifier_id)
        _require(registered is not None and registered.descriptor.version == old_receipt.verifier_version,
                 "verifier_version")
        receipt = self.verification_service.verify(obligation, successor, verifier_id=old_receipt.verifier_id,
                                                   semantic_graph=after_graph)
        validate_receipt_identity(receipt, obligation)
        _require(receipt.verifier_id == old_receipt.verifier_id and receipt.verifier_version == old_receipt.verifier_version,
                 "verifier_version")
        _require(receipt.decision is not VerificationDecision.ERROR and
                 receipt.decision is not VerificationDecision.INCONCLUSIVE, "verification_incomplete")
        successor_obligations[old_obligation.obligation_id] = obligation
        successor_receipts[old_receipt.receipt_id] = receipt
        obligations.append(obligation)
        receipts.append(receipt)
        replacements.append(ArtifactReplacement("verification_receipt", old_receipt.receipt_id, receipt.receipt_id))
        return ReverificationTaskExecution(
            task.task_id, "verification_receipt", old_receipt.receipt_id, task.action,
            TaskExecutionStatus.COMPLETED, receipt.receipt_id, "intent_obligation_reverified",
            reconcile_receipt(old_receipt, receipt))


def execute_chain(*, source, catalog, evolution, assessment, before_graph, after_graph,
                  verification_service, expected_request_sha256, backend="reference"):
    """Execute only the explicitly approved chain via the existing scheduler.

    A task-local chain is not a completeness claim. Empty plans, multi-chain
    plans and partial plans are refused, not reported as vacuous success.
    """
    args = dict(source=source, catalog=catalog, evolution=evolution, assessment=assessment,
                before_graph=before_graph, after_graph=after_graph, backend=backend)
    request = execution_request_bytes(**args)
    _require(replay._digest_text(expected_request_sha256) and
             v2.sha256(request) == expected_request_sha256, "request_approval")
    executor = _IntentExecutor(verification_service, source, before_graph, backend)
    result = executor.execute(evolution=evolution, assessment=assessment, catalog=catalog, after_graph=after_graph)
    _require(execution_request_bytes(**args) == request, "execution_inputs_changed")
    _require(len(result.task_executions) == len(assessment.reverification_plan.tasks) and
             all(type(t.status) is TaskExecutionStatus for t in result.task_executions), "execution_scope")
    # The v1 scheduler projection and IDs are historical compatibility views,
    # not semantic or execution identities for the new receipt.
    if result.analyses:
        _require(len(result.analyses) == 1 and executor.capture is not None and
                 v2._wire(result.analyses[0].to_dict()) == executor.capture.result_bytes, "successor_binding")
    evidence = v2._wire({"schema": EXECUTION_SCHEMA, "attempt_id": uuid4().hex,
                        "request_sha256": expected_request_sha256, "succeeded": result.succeeded,
                        "replay_link": executor.link,
                        "successor_capture_sha256": executor.capture.receipt_sha256 if executor.capture else None,
                        "legacy_scheduler_projection": result.to_dict(),
                        "publication_authorized": False, "producer_authenticated": False,
                        "incremental_coverage_established": False})
    return IntentExecutionEvidence(request, evidence, executor.capture)
