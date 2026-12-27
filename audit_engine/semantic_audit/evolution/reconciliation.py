"""Non-destructive reconciliation of replayed audit artifacts."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping

from audit_engine.semantic_audit.findings.models import AuditFinding
from audit_engine.semantic_audit.graph.analysis.results import GraphAnalysisResult
from audit_engine.semantic_audit.rules.models import RuleDisposition
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt


RECONCILIATION_SCHEMA_VERSION = "semantic_artifact_reconciliation/v1"


class ReconciliationDisposition(str, Enum):
    ANALYSIS_EQUIVALENT = "analysis_equivalent"
    ANALYSIS_CHANGED = "analysis_changed"
    RECEIPT_EQUIVALENT = "receipt_equivalent"
    RECEIPT_EVIDENCE_CHANGED = "receipt_evidence_changed"
    RECEIPT_DECISION_CHANGED = "receipt_decision_changed"
    FINDING_PERSISTS = "finding_persists"
    FINDING_NOT_TRIGGERED = "finding_not_triggered"
    FINDING_INELIGIBLE = "finding_ineligible"
    TARGET_NO_LONGER_PRESENT = "target_no_longer_present"
    PREREQUISITE_BLOCKED = "prerequisite_blocked"
    EXECUTION_FAILED = "execution_failed"


@dataclass(frozen=True)
class ArtifactReconciliation:
    artifact_type: str
    predecessor_artifact_id: str
    disposition: ReconciliationDisposition
    successor_artifact_id: str | None = None
    details: Mapping[str, Any] = field(default_factory=dict)
    schema_version: str = RECONCILIATION_SCHEMA_VERSION

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "artifact_type": self.artifact_type,
            "predecessor_artifact_id": self.predecessor_artifact_id,
            "successor_artifact_id": self.successor_artifact_id,
            "disposition": self.disposition.value,
            "details": dict(self.details),
        }


def _analysis_projection(result: GraphAnalysisResult) -> dict[str, Any]:
    return {
        "analysis_type": result.analysis_type.value,
        "status": result.status.value,
        "algorithm": result.algorithm,
        "source_entities": list(result.source_entities),
        "discovered_entities": list(result.discovered_entities),
        "observations": [
            {
                "subject_id": item.subject_id,
                "predicate": item.predicate,
                "object_id": item.object_id,
                "evidence_ids": list(item.evidence_ids),
                "depth": item.depth,
            }
            for item in result.observations
        ],
        "evidence": [
            {
                "evidence_id": item.evidence_id,
                "subject_id": item.subject_id,
                "predicate": item.predicate,
                "object_id": item.object_id,
                "verification_status": item.verification_status.value,
                "provenance": dict(item.provenance),
            }
            for item in result.evidence
        ],
        "parameters": dict(result.parameters),
    }


def reconcile_analysis(predecessor: GraphAnalysisResult, successor: GraphAnalysisResult) -> ArtifactReconciliation:
    equivalent = _analysis_projection(predecessor) == _analysis_projection(successor)
    return ArtifactReconciliation(
        artifact_type="analysis",
        predecessor_artifact_id=predecessor.analysis_id,
        successor_artifact_id=successor.analysis_id,
        disposition=(
            ReconciliationDisposition.ANALYSIS_EQUIVALENT
            if equivalent
            else ReconciliationDisposition.ANALYSIS_CHANGED
        ),
        details={
            "predecessor_graph_fingerprint": predecessor.graph_fingerprint,
            "successor_graph_fingerprint": successor.graph_fingerprint,
            "semantic_projection_equivalent": equivalent,
        },
    )


def reconcile_receipt(predecessor: VerificationReceipt, successor: VerificationReceipt) -> ArtifactReconciliation:
    if predecessor.decision is not successor.decision:
        disposition = ReconciliationDisposition.RECEIPT_DECISION_CHANGED
    else:
        evidence_equivalent = (
            predecessor.evidence_state is successor.evidence_state
            and predecessor.evidence_ids == successor.evidence_ids
            and predecessor.verifier_id == successor.verifier_id
            and predecessor.verifier_version == successor.verifier_version
            and dict(predecessor.details) == dict(successor.details)
            and predecessor.error == successor.error
        )
        disposition = (
            ReconciliationDisposition.RECEIPT_EQUIVALENT
            if evidence_equivalent
            else ReconciliationDisposition.RECEIPT_EVIDENCE_CHANGED
        )
    return ArtifactReconciliation(
        artifact_type="verification_receipt",
        predecessor_artifact_id=predecessor.receipt_id,
        successor_artifact_id=successor.receipt_id,
        disposition=disposition,
        details={
            "predecessor_decision": predecessor.decision.value,
            "successor_decision": successor.decision.value,
            "predecessor_evidence_state": predecessor.evidence_state.value,
            "successor_evidence_state": successor.evidence_state.value,
        },
    )


def reconcile_finding(
    predecessor: AuditFinding,
    *,
    disposition: RuleDisposition,
    successor: AuditFinding | None,
) -> ArtifactReconciliation:
    if disposition is RuleDisposition.TRIGGERED:
        if successor is None:
            raise ValueError("Triggered reconciliation requires a successor finding.")
        value = ReconciliationDisposition.FINDING_PERSISTS
    elif disposition is RuleDisposition.NOT_TRIGGERED:
        value = ReconciliationDisposition.FINDING_NOT_TRIGGERED
    else:
        value = ReconciliationDisposition.FINDING_INELIGIBLE
    return ArtifactReconciliation(
        artifact_type="finding",
        predecessor_artifact_id=predecessor.finding_id,
        successor_artifact_id=successor.finding_id if successor else None,
        disposition=value,
        details={
            "historical_lifecycle_status": predecessor.lifecycle_status.value,
            "lifecycle_mutated": False,
        },
    )


def target_absent_reconciliation(artifact_type: str, artifact_id: str, reason: str) -> ArtifactReconciliation:
    return ArtifactReconciliation(
        artifact_type=artifact_type,
        predecessor_artifact_id=artifact_id,
        disposition=ReconciliationDisposition.TARGET_NO_LONGER_PRESENT,
        details={"reason": reason, "lifecycle_mutated": False},
    )


def blocked_reconciliation(artifact_type: str, artifact_id: str, reason: str) -> ArtifactReconciliation:
    return ArtifactReconciliation(
        artifact_type=artifact_type,
        predecessor_artifact_id=artifact_id,
        disposition=ReconciliationDisposition.PREREQUISITE_BLOCKED,
        details={"reason": reason},
    )


def failed_reconciliation(artifact_type: str, artifact_id: str, reason: str) -> ArtifactReconciliation:
    return ArtifactReconciliation(
        artifact_type=artifact_type,
        predecessor_artifact_id=artifact_id,
        disposition=ReconciliationDisposition.EXECUTION_FAILED,
        details={"reason": reason},
    )


class OrderedAnalysisSession:
    """Opt-in, single-request reconciliation for a serial, trusted caller.

    Capture the original query before its parameters are normalized. Supply
    the current semantic context on every call. Keep one private result and
    never import a legacy result, publish a receipt or dispatch a replay task.
    The caller must own the graph during resolve and keep the runtime fixed.
    """

    def __init__(self, query, *, traversal_backend="reference"):
        import json
        from threading import Lock
        from audit_engine.semantic_audit.graph.analysis.intent_capture import seal_intent
        from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType

        if type(traversal_backend) is not str or traversal_backend not in ("reference", "networkx", "scipy"):
            raise ValueError("Unsupported analysis backend")
        if type(query) is not GraphQuery or type(query.query_type) is not QueryType:
            raise ValueError("An original GraphQuery is required")
        if query.query_type is QueryType.IMPACT:
            # The legacy replay catalog has no IMPACT operation. Admit only
            # the qualified single-source default and run the public service.
            if len(query.source_entities) != 1 or query.constraints:
                raise ValueError("IMPACT requires one source and default constraints")
            request = query.to_dict()
        else:
            request = json.loads(seal_intent(query))["request"]
        self._request = json.dumps(request, allow_nan=False, sort_keys=True).encode()
        self._backend = traversal_backend
        self._entry = None
        self._lock = Lock()

    def resolve(self, graph, *, semantic_context):
        """Return (detached analysis, action). Failure leaves the prior entry intact."""
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("Analysis session already in use")
        try:
            return self._resolve(graph, semantic_context)
        finally:
            self._lock.release()

    def _resolve(self, graph, context):
        import json
        from copy import deepcopy
        from graph_engine.model.versioned_snapshot import encode_working_graph, decode_graph
        from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
        from audit_engine.semantic_audit.graph.queries import GraphQuery
        from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService

        if type(context) is not SemanticContext:
            raise ValueError("Explicit semantic context required")
        fields = context.to_dict()
        if any(v is not None and type(v) is not str for v in fields.values()):
            raise ValueError("Unsupported semantic context value")
        snapshot = encode_working_graph(graph)
        key = (snapshot, tuple(sorted(fields.items())), self._request, self._backend)
        if self._entry is not None and self._entry[0] == key:
            return deepcopy(self._entry[1]), "retain"

        query = GraphQuery(**json.loads(self._request))
        service = SemanticGraphAnalysisService(
            decode_graph(snapshot), semantic_context=SemanticContext(**fields),
            traversal_backend=self._backend, verify_backend_parity=True,
        )
        try:
            result = service.analyze(query)
        finally:
            service.engine.close()
        exported = deepcopy(result)
        if encode_working_graph(graph) != snapshot or context.to_dict() != fields:
            raise ValueError("Analysis input changed during computation")
        self._entry = (key, result)
        return exported, "refresh"
