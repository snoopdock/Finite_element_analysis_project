"""Opt-in v2 capture admission and replay. No v1 fallback or promotion.

Trust in the caller's independent receipt allowlist is an explicit premise.
A digest, successful read, or replay is not producer authentication or proof
of graph truth, incremental coverage, or publication authority.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import json
import re

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis.helpers import make_analysis_id
from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
from audit_engine.semantic_audit.graph.analysis.models import AnalysisType

BUNDLE_SCHEMA = "semantic_analysis_capture_bundle/v2"
REPLAY_SCHEMA = "semantic_analysis_replay/v2"
RESULT_LIMIT = 4 * 1024 * 1024
BUNDLE_LIMIT = RESULT_LIMIT + 2 * v2.LIMIT + 1024
_RECEIPT_KEYS = frozenset({
    "schema", "attempt_id", "intent_envelope_sha256", "intent_sha256",
    "instance_sha256", "snapshot_sha256", "context_sha256", "legacy_analysis_id",
    "legacy_graph_fingerprint", "result_sha256", "backend", "computation_backend",
    "backend_parity_status", "python", "observed_walk", "analysis_status",
    "publication_authorized", "producer_authenticated",
})
_RESULT_KEYS = frozenset({
    "schema_version", "analysis_id", "query_id", "analysis_type", "status",
    "algorithm", "graph_fingerprint", "semantic_context", "semantic_context_fingerprint",
    "source_entities", "discovered_entities", "observations", "evidence",
    "verification_summary", "parameters", "metadata",
})
_STATUSES = frozenset({"completed", "no_match", "incomplete"})


class CaptureAdmissionError(ValueError):
    """Refused evidence admission, not a computational or absence result."""


def _require(ok, reason):
    if not ok:
        raise CaptureAdmissionError(reason)


def _digest_text(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _read(raw, limit):
    _require(type(raw) is bytes and len(raw) <= limit, "wire_size")
    try:
        value = json.loads(raw)
        canonical = v2._wire(value)
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise CaptureAdmissionError("wire_json") from exc
    _require(canonical == raw, "wire_noncanonical")
    _require(type(value) is dict, "wire_shape")
    return value


def encode_bundle(capture):
    """Frame exact canonical component bytes, without granting admission."""
    _require(type(capture) is v2.AnalysisCapture, "capture_type")
    raw = v2._wire({"schema": BUNDLE_SCHEMA,
                    "intent": _read(capture.intent_bytes, v2.LIMIT),
                    "result": _read(capture.result_bytes, RESULT_LIMIT),
                    "receipt": _read(capture.receipt_bytes, v2.LIMIT)})
    _require(len(raw) <= BUNDLE_LIMIT, "wire_size")
    return raw


def _decode_bundle(raw):
    value = _read(raw, BUNDLE_LIMIT)
    _require(set(value) == {"schema", "intent", "result", "receipt"} and
             value["schema"] == BUNDLE_SCHEMA, "bundle_schema")
    _require(all(type(value[k]) is dict for k in ("intent", "result", "receipt")), "bundle_shape")
    return v2.AnalysisCapture(*(v2._wire(value[k]) for k in ("intent", "result", "receipt")))


def _checked(capture, expected_receipt_sha256, graph, context):
    """Check correspondence, not correctness of arbitrary result evidence.

    Graph and context are caller-provided authoritative predecessor inputs.
    The supplied digest must come from independent admission policy.
    """
    _require(type(capture) is v2.AnalysisCapture, "capture_type")
    _require(type(context) is v2.SemanticContext, "context_scope")
    receipt = _read(capture.receipt_bytes, v2.LIMIT)
    _require(_digest_text(expected_receipt_sha256) and
             capture.receipt_sha256 == expected_receipt_sha256, "receipt_digest")
    _require(set(receipt) == _RECEIPT_KEYS and receipt["schema"] == v2.ATTEMPT_SCHEMA, "receipt_schema")
    _require(receipt["publication_authorized"] is False and receipt["producer_authenticated"] is False,
             "authority_claim")
    attempt = receipt["attempt_id"]
    _require(type(attempt) is str and
             re.fullmatch(r"[0-9a-f]{12}4[0-9a-f]{3}[89ab][0-9a-f]{15}", attempt) is not None,
             "attempt_identity")
    _require(type(receipt["python"]) is str and bool(receipt["python"].strip()), "runtime_identity")
    _require(type(capture.intent_bytes) is bytes and type(capture.result_bytes) is bytes, "capture_type")
    _require(v2.sha256(capture.intent_bytes) == receipt["intent_envelope_sha256"], "intent_binding")
    _require(v2.sha256(capture.result_bytes) == receipt["result_sha256"], "result_binding")
    try:
        query, plan = v2.read_intent(capture.intent_bytes, receipt["intent_envelope_sha256"])
    except v2.IntentCaptureError as exc:
        raise CaptureAdmissionError("intent_invalid:" + str(exc)) from exc
    result = _read(capture.result_bytes, RESULT_LIMIT)
    _require(set(result) == _RESULT_KEYS and result["schema_version"] == "semantic_graph_analysis/v1",
             "result_schema")
    _require(receipt["intent_sha256"] == plan.intent_sha256, "intent_identity")
    snapshot = v2._snapshot_sha(graph)
    legacy_snapshot = graph_fingerprint(graph)
    _require(receipt["snapshot_sha256"] == snapshot and
             receipt["legacy_graph_fingerprint"] == result["graph_fingerprint"] == legacy_snapshot,
             "snapshot_binding")
    context_value = context.to_dict()
    _require(context_value["schema_version"] == "semantic_context/v1" and
             v2._wire(result["semantic_context"]) == v2._wire(context_value) and
             receipt["context_sha256"] == v2.sha256(v2._wire(context_value)) and
             result["semantic_context_fingerprint"] == context.fingerprint, "context_binding")
    instance = v2.sha256(v2._wire({"schema": v2.INSTANCE_SCHEMA,
                                   "intent_sha256": plan.intent_sha256,
                                   "snapshot_sha256": snapshot, "context": context_value}))
    _require(receipt["instance_sha256"] == instance, "instance_identity")
    _require(result["query_id"] == query.query_id and result["analysis_type"] == plan.operation and
             result["source_entities"] == [plan.source] and
             v2._wire(result["parameters"]) == v2._wire(plan.legacy_parameters()), "result_scope")
    _require(graph.has_node(plan.source) and
             (plan.target is None or graph.has_node(plan.target)), "predecessor_entities")
    alias = make_analysis_id(analysis_type=AnalysisType(plan.operation), query_id=query.query_id,
                             graph_fingerprint=legacy_snapshot, parameters=plan.legacy_parameters(),
                             semantic_context=context)
    _require(receipt["legacy_analysis_id"] == result["analysis_id"] == alias, "legacy_alias")
    observed = {"source": plan.source, "direction": plan.direction,
                "relation_types": None if plan.selector == "ALL" else list(plan.ordered_relations),
                "max_depth": plan.depth, "max_visited_nodes": plan.visited, "max_steps": plan.steps}
    _require(v2._wire(receipt["observed_walk"]) == v2._wire(observed), "walk_binding")
    backend = receipt["backend"]
    _require(type(backend) is str and backend in v2._BACKEND_BINDINGS, "backend_scope")
    actual, parity = v2._BACKEND_BINDINGS[backend]
    metadata = result["metadata"]
    _require(type(metadata) is dict and receipt["computation_backend"] ==
             metadata.get("computation_backend") == actual and receipt["backend_parity_status"] ==
             metadata.get("backend_parity_status") == parity, "backend_binding")
    status = result["status"]
    _require(type(status) is str and status in _STATUSES and
             receipt["analysis_status"] == status, "analysis_status")
    _require(all(type(result[k]) is list for k in ("discovered_entities", "observations", "evidence")) and
             type(result["verification_summary"]) is dict, "result_payload")
    if backend == "networkx":
        counts = metadata.get("backend_analysis_execution")
        _require(type(counts) is dict and counts.get("schema_version") == "graph_analysis_execution/v1" and
                 counts.get("scope") == "all_traversal_walks_in_analysis" and
                 counts.get("analysis_status") == status and
                 all(type(counts.get(k)) is int and counts[k] == n for k,n in
                     (("walks_attempted",1),("walks_succeeded",1),("parity_verified_walks",1),
                      ("walks_failed",0),("parity_failures",0))) and
                 all(type(counts.get(k)) is int and counts[k] >= 0 for k in
                     ("native_adjacency_lookups","native_edge_occurrences_read")), "native_evidence")
    elif backend in v2._OPTIONAL_NATIVE_MODES:
        _require(v2._optional_native_evidence_valid(metadata, backend, status,
                                                    receipt["legacy_graph_fingerprint"]), "native_evidence")
    else:
        _require("backend_analysis_execution" not in metadata, "native_evidence")
    return query, plan, receipt


def read_bundle(raw, *, expected_receipt_sha256, predecessor_graph, predecessor_context):
    """Verify exact framed capture and scope against an external digest.

    No authenticity, replay admission, or authority follows from this alone.
    """
    capture = _decode_bundle(raw)
    _checked(capture, expected_receipt_sha256, predecessor_graph, predecessor_context)
    return capture


class CaptureCatalog:
    """Explicit, task-local allowlist and immutable captures keyed by receipt.

    Construction with a supplied digest set is a trust-policy premise, not
    authentication. No automatic registration of new captures or aliases.
    """
    def __init__(self, approved_receipt_digests):
        _require(not isinstance(approved_receipt_digests, (str, bytes)), "allowlist_shape")
        values = frozenset(approved_receipt_digests)
        _require(all(_digest_text(v) for v in values), "allowlist_digest")
        self._approved = values
        self._captures = {}
        self._attempts = {}
        self._aliases = {}

    def admit(self, raw, *, expected_receipt_sha256, predecessor_graph, predecessor_context):
        _require(_digest_text(expected_receipt_sha256) and
                 expected_receipt_sha256 in self._approved, "unapproved_receipt")
        capture = _decode_bundle(raw)
        _, _, receipt = _checked(capture, expected_receipt_sha256, predecessor_graph, predecessor_context)
        key = expected_receipt_sha256
        prior = self._captures.get(key)
        _require(prior is None or prior == capture, "receipt_collision")
        attempt = receipt["attempt_id"]
        _require(self._attempts.get(attempt, key) == key, "attempt_collision")
        self._captures[key] = capture
        self._attempts[attempt] = key
        self._aliases.setdefault(receipt["legacy_analysis_id"], set()).add(key)
        return key

    def get(self, receipt_sha256):
        return self._captures.get(receipt_sha256) if _digest_text(receipt_sha256) else None

    def receipts_for_legacy_alias(self, analysis_id):
        return tuple(sorted(self._aliases.get(analysis_id, ()))) if type(analysis_id) is str else ()

    def __len__(self):
        return len(self._captures)


class CaptureReplayStatus(str, Enum):
    REPLAYED = "replayed"
    SOURCE_ABSENT = "source_absent"
    TARGET_ABSENT = "target_absent"
    INVALID_PROVENANCE = "invalid_provenance"
    AMBIGUOUS_INTENT = "ambiguous_intent"
    UNSUPPORTED = "unsupported"
    INCOMPLETE = "incomplete"
    EXECUTION_FAILED = "execution_failed"


@dataclass(frozen=True)
class CaptureReplay:
    status: CaptureReplayStatus
    predecessor_receipt_sha256: str
    reason: str
    capture: v2.AnalysisCapture | None = None

    @property
    def succeeded(self):
        return self.status in (CaptureReplayStatus.REPLAYED, CaptureReplayStatus.SOURCE_ABSENT,
                               CaptureReplayStatus.TARGET_ABSENT)

    def to_dict(self):
        return {"schema": REPLAY_SCHEMA, "status": self.status.value,
                "predecessor_receipt_sha256": self.predecessor_receipt_sha256,
                "successor_receipt_sha256": self.capture.receipt_sha256 if self.capture else None,
                "reason": self.reason, "succeeded": self.succeeded,
                "publication_authorized": False, "incremental_coverage_established": False}


def replay_capture(catalog, predecessor_receipt_sha256, *, predecessor_graph, predecessor_context,
                   successor_graph, successor_context, backend="reference"):
    """Replay one explicitly admitted attempt, not an incremental plan.

    The new result is detached and not automatically admitted or persisted.
    A truncated incomplete attempt is retained as evidence, not success.
    Neither an unknown receipt nor invalid predecessor can become absence.
    """
    def finish(status, reason, capture=None):
        return CaptureReplay(status, predecessor_receipt_sha256, reason, capture)

    if type(catalog) is not CaptureCatalog:
        return finish(CaptureReplayStatus.INVALID_PROVENANCE, "catalog_scope")
    prior = catalog.get(predecessor_receipt_sha256)
    if prior is None:
        return finish(CaptureReplayStatus.INVALID_PROVENANCE, "unknown_receipt")
    try:
        query, plan, receipt = _checked(prior, predecessor_receipt_sha256,
                                         predecessor_graph, predecessor_context)
    except CaptureAdmissionError as exc:
        return finish(CaptureReplayStatus.INVALID_PROVENANCE, str(exc))
    return _replay_admitted(query, plan, predecessor_receipt_sha256,
                            receipt["analysis_status"], receipt["attempt_id"],
                            successor_graph, successor_context, backend)


def _replay_admitted(query, plan, predecessor_receipt_sha256, predecessor_status,
                     predecessor_attempt_id, successor_graph, successor_context, backend):
    """Shared computational continuation after caller-specific provenance admission.

    Legacy callers supply a binding digest, not a v2 attempt receipt, and
    translate the internal outcome into their separately versioned link.
    """
    def finish(status, reason, capture=None):
        return CaptureReplay(status, predecessor_receipt_sha256, reason, capture)

    if not v2._backend_execution_allowed(backend):
        return finish(CaptureReplayStatus.UNSUPPORTED, "backend_scope")
    if type(successor_context) is not v2.SemanticContext or successor_context.schema_version != "semantic_context/v1":
        return finish(CaptureReplayStatus.UNSUPPORTED, "context_scope")
    if predecessor_status == "incomplete":
        return finish(CaptureReplayStatus.INCOMPLETE, "predecessor_incomplete")
    if not successor_graph.has_node(plan.source):
        return finish(CaptureReplayStatus.SOURCE_ABSENT, "source_absent:" + plan.source)
    if plan.target is not None and not successor_graph.has_node(plan.target):
        return finish(CaptureReplayStatus.TARGET_ABSENT, "target_absent:" + plan.target)
    try:
        capture = v2.capture_analysis(successor_graph, query, semantic_context=successor_context, backend=backend)
        _, restored, successor = _checked(capture, capture.receipt_sha256, successor_graph, successor_context)
        _require(restored == plan and successor["intent_sha256"] == plan.intent_sha256 and
                 successor["attempt_id"] != predecessor_attempt_id, "successor_intent")
    except Exception as exc:
        # Computational or capture failures are evidence of failure, never absence.
        return finish(CaptureReplayStatus.EXECUTION_FAILED, type(exc).__name__ + ":" + str(exc))
    if successor["analysis_status"] == "incomplete":
        return finish(CaptureReplayStatus.INCOMPLETE, "successor_incomplete", capture)
    return finish(CaptureReplayStatus.REPLAYED, "effective_intent_replayed", capture)
