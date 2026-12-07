"""Explicit v1 historical binding admission; no reconstruction by abduction.

The producer commit and selected blobs identify the one qualified
interpretation scope. Independent approval of a joint binding is an external
premise, not something a hash or this module can authenticate.
"""
from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.queries.models import GraphQuery
from . import intent_replay as replay

BINDING_SCHEMA = "semantic_legacy_intent_binding/v1"
LINK_SCHEMA = "semantic_legacy_replay_link/v2"
PRODUCER = "b2b038257fb299c4ab0b162896cc6df6624e80d0"
PRODUCER_BLOBS = MappingProxyType({
    "audit_engine/semantic_audit/graph/analysis/path.py": "66baeaa9a651c99ccf106de4dd67caef2a364d6a",
    "audit_engine/semantic_audit/graph/analysis/structural.py": "f056140e633d6df41e6fa2f10d18e588e2d3f93f",
    "audit_engine/semantic_audit/graph/analysis/dependency.py": "516f0dc2eaaea40b46573d2df74554a40811df87",
    "audit_engine/semantic_audit/graph/analysis/helpers.py": "303bf586465d173cbce01104303d396c64bcb57a",
    "audit_engine/semantic_audit/graph/analysis/engine.py": "ffd87a826eb67fe40f6a9a25d2b501410bc38511",
    "audit_engine/semantic_audit/graph/analysis/results.py": "ddbfebe12ef4519afb25f17559ef6432862ccddc",
    "audit_engine/semantic_audit/graph/analysis/serialization.py": "7c260855ce25be31faa6d24498a47e9a24181ccd",
})
_KEYS = {"schema", "producer", "producer_blobs", "result_sha256",
         "snapshot_sha256", "context_sha256", "request_sha256"}
Status = replay.CaptureReplayStatus
_require = replay._require


@dataclass(frozen=True)
class LegacyBinding:
    """Canonical v1 result, optional exact available normalized request and binding.

    Snapshot/context are supplied separately as authoritative predecessor objects.
    No synthesized v2 predecessor receipt or attempt identity.
    """
    result_bytes: bytes
    binding_bytes: bytes
    original_request_bytes: bytes | None = None


@dataclass(frozen=True, init=False)
class LegacyAdmissionPolicy:
    approved_binding_digests: frozenset[str]

    def __init__(self, approved_binding_digests):
        _require(not isinstance(approved_binding_digests, (str, bytes)), "allowlist_shape")
        values = frozenset(approved_binding_digests)
        _require(all(replay._digest_text(v) for v in values), "allowlist_digest")
        object.__setattr__(self, "approved_binding_digests", values)


@dataclass(frozen=True)
class LegacyReplayLink:
    status: Status
    binding_sha256: str
    reason: str
    recovery_mode: str | None = None
    legacy_analysis_id: str | None = None
    historical_result_sha256: str | None = None
    effective_intent_sha256: str | None = None
    capture: v2.AnalysisCapture | None = None

    @property
    def succeeded(self):
        return type(self.status) is Status and self.status in (
            Status.REPLAYED, Status.SOURCE_ABSENT, Status.TARGET_ABSENT)

    def to_dict(self):
        return {"schema": LINK_SCHEMA, "status": self.status.value,
                "binding_sha256": self.binding_sha256, "reason": self.reason,
                "recovery_mode": self.recovery_mode,
                "legacy_analysis_id": self.legacy_analysis_id,
                "historical_result_sha256": self.historical_result_sha256,
                "effective_intent_sha256": self.effective_intent_sha256,
                "successor_receipt_sha256": self.capture.receipt_sha256 if self.capture else None,
                "succeeded": self.succeeded, "publication_authorized": False,
                "producer_authenticated": False, "incremental_coverage_established": False}


class _Unsupported(ValueError):
    pass


class _Ambiguous(ValueError):
    pass


def _recover(policy, binding, anchor, graph, context):
    _require(type(policy) is LegacyAdmissionPolicy and replay._digest_text(anchor) and
             anchor in policy.approved_binding_digests, "unapproved_binding")
    _require(type(binding) is LegacyBinding and type(binding.binding_bytes) is bytes and
             type(binding.result_bytes) is bytes and
             (binding.original_request_bytes is None or type(binding.original_request_bytes) is bytes),
             "binding_type")
    b = replay._read(binding.binding_bytes, v2.LIMIT)
    _require(v2.sha256(binding.binding_bytes) == anchor, "binding_digest")
    _require(set(b) == _KEYS and b["schema"] == BINDING_SCHEMA, "binding_schema")
    if b["producer"] != PRODUCER or b["producer_blobs"] != dict(PRODUCER_BLOBS):
        raise _Unsupported("producer_scope")
    _require(v2.sha256(binding.result_bytes) == b["result_sha256"], "result_binding")
    original = binding.original_request_bytes
    _require(b["request_sha256"] == (None if original is None else v2.sha256(original)), "request_binding")
    _require(type(context) is v2.SemanticContext and context.schema_version == "semantic_context/v1",
             "context_scope")
    snapshot_raw = v2._wire(graph.to_dict())
    ctx = context.to_dict()
    _require(b["snapshot_sha256"] == v2.sha256(snapshot_raw), "snapshot_binding")
    _require(b["context_sha256"] == v2.sha256(v2._wire(ctx)), "context_binding")
    r = replay._read(binding.result_bytes, replay.RESULT_LIMIT)
    _require(set(r) == replay._RESULT_KEYS and r["schema_version"] == "semantic_graph_analysis/v1",
             "result_schema")
    _require(r["graph_fingerprint"] == replay.graph_fingerprint(graph), "result_snapshot")
    _require(v2._wire(r["semantic_context"]) == v2._wire(ctx) and
             r["semantic_context_fingerprint"] == context.fingerprint, "result_context")
    kind = r["analysis_type"]
    if type(kind) is not str or kind not in v2.KINDS:
        raise _Unsupported("unsupported_operation")
    _require(type(r["status"]) is str and r["status"] in replay._STATUSES, "analysis_status")
    _require(all(type(r[k]) is list for k in ("discovered_entities", "observations", "evidence")) and
             type(r["verification_summary"]) is dict, "result_payload")
    metadata = r["metadata"]
    _require(type(metadata) is dict, "result_payload")
    if (metadata.get("computation_backend") != "python_reference_traversal" or
            metadata.get("backend_parity_status") != "reference_implementation" or
            "backend_analysis_execution" in metadata):
        raise _Unsupported("historical_backend_scope")
    _require(v2._text(r["query_id"]) and type(r["source_entities"]) is list and
             len(r["source_entities"]) == 1 and v2._text(r["source_entities"][0]), "result_scope")
    p = r["parameters"]
    keys = {"relation_types", "direction", "max_depth"}
    if kind == "path":
        keys.add("target_entity")
    allowed = keys if kind == "structural" else keys | {"max_visited_nodes", "max_traversal_steps"}
    _require(type(p) is dict and keys <= set(p) <= allowed, "parameter_scope")
    _require(type(p["relation_types"]) is list and
             all(v2._text(x) for x in p["relation_types"]), "legacy_selector_domain")
    _require(p["max_depth"] is None or v2._int(p["max_depth"], 0), "legacy_depth_domain")
    _require(kind != "structural" or type(p["max_depth"]) is int and p["max_depth"] == 1,
             "legacy_structural_depth")
    _require(type(p["direction"]) is str and p["direction"] in ("outgoing","incoming","both"),
             "legacy_direction")
    if kind == "path":
        _require(v2._text(p["target_entity"]), "legacy_target")
    for cap in ("max_visited_nodes", "max_traversal_steps"):
        if cap in p:
            _require(v2._int(p[cap], 1), "legacy_cap")
    alias = replay.make_analysis_id(analysis_type=replay.AnalysisType(kind), query_id=r["query_id"],
                                    graph_fingerprint=r["graph_fingerprint"], parameters=p,
                                    semantic_context=context)
    _require(r["analysis_id"] == alias, "legacy_alias")
    _require(graph.has_node(r["source_entities"][0]) and
             (kind != "path" or graph.has_node(p["target_entity"])), "predecessor_entities")

    if original is not None:
        request = replay._read(original, v2.LIMIT)
        plan = v2._effective(request)
        _require(request["query_id"] == r["query_id"] and plan.operation == kind and
                 [plan.source] == r["source_entities"], "request_result_scope")
        _require(v2._wire(plan.legacy_parameters()) == v2._wire(p), "request_result_parameters")
        query = GraphQuery(request["query_id"], request["query_type"],
                           request["source_entities"], request["constraints"])
        _require(v2._wire(query.to_dict()) == original, "normalized_request")
        # Canonicalize through the production reader, preserving exact input in
        # the historical binding and using explicit effective options for execution.
        envelope = v2.seal_intent(query)
        query, restored = v2.read_intent(envelope, v2.sha256(envelope))
        _require(restored == plan, "intent_roundtrip")
        return query, plan, r, "bound_original"

    # Validate that the historical projection is within the qualified domain.
    # An empty selector is used only as a projection witness, never as an
    # inferred original. No observation or positive match can resolve it.
    c = dict(p)
    if kind == "structural":
        del c["max_depth"]
    elif c["max_depth"] is None:
        c["max_depth"] = "unbounded"
    query = GraphQuery(r["query_id"], kind, r["source_entities"], c)
    envelope = v2.seal_intent(query)
    query, plan = v2.read_intent(envelope, v2.sha256(envelope))
    _require(v2._wire(plan.legacy_parameters()) == v2._wire(p), "legacy_parameter_roundtrip")
    if kind in ("structural","path") and not p["relation_types"]:
        raise _Ambiguous("ambiguous_intent")
    return query, plan, r, "effective_only"


def replay_legacy(policy, binding, expected_binding_sha256, *, predecessor_graph, predecessor_context,
                  successor_graph, successor_context, backend="reference"):
    """One explicit historical recovery and replay; never auto-admit successor.

    Binding SHA is not a v2 receipt SHA. The link preserves the historical
    artifact's identity without fabricating a historical execution attempt.
    """
    try:
        query, plan, r, mode = _recover(policy, binding, expected_binding_sha256,
                                        predecessor_graph, predecessor_context)
    except _Unsupported as exc:
        return LegacyReplayLink(Status.UNSUPPORTED, expected_binding_sha256, str(exc))
    except _Ambiguous as exc:
        return LegacyReplayLink(Status.AMBIGUOUS_INTENT, expected_binding_sha256, str(exc))
    except (replay.CaptureAdmissionError, v2.IntentCaptureError) as exc:
        return LegacyReplayLink(Status.INVALID_PROVENANCE, expected_binding_sha256, str(exc))
    out = replay._replay_admitted(query, plan, expected_binding_sha256, r["status"], None,
                                  successor_graph, successor_context, backend)
    return LegacyReplayLink(out.status, expected_binding_sha256, out.reason, mode,
                            r["analysis_id"], v2.sha256(binding.result_bytes), plan.intent_sha256,
                            out.capture)
