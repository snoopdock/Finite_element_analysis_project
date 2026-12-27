"""Opt-in OI-09 versioned analysis capture. No legacy replay or authority.

The request is the available normalized GraphQuery representation, not the
caller's pre-constructor bytes. Digests bind bytes; they do not authenticate a
producer. This entry point owns a private, synchronous legacy engine and does
not publish to any caller's memory or change the default v1 facade.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import platform
from uuid import uuid4

from ..queries.models import GraphQuery
from .context import SemanticContext
from .engine import GraphAnalysisEngine
from .identity import graph_fingerprint
from .models import TraversalDirection

INTENT_SCHEMA = "semantic_analysis_intent/v2"
INSTANCE_SCHEMA = "semantic_analysis_instance/v2"
ATTEMPT_SCHEMA = "semantic_analysis_capture/v2"
NORMALIZATION = "restricted-legacy-effective/v1"
LIMIT = 65536
MAX_INTEGER = (1 << 63) - 1
MAX_RELATIONS = 1024
KINDS = ("structural", "dependency", "path")
DEFAULTS = {"structural": 1, "dependency": 1, "path": 10}
DEP = ("IMPORTS", "DEPENDS_ON")
# Public selection keys and stable computation identities are different domains.
# Literal mapping pinned to GraphAnalysisEngine's factory and actual metadata.
_BACKEND_BINDINGS = {
    "reference": ("python_reference_traversal", "reference_implementation"),
    "networkx": ("networkx", "verified_against_reference_per_query"),
    "graph-tool": ("graph-tool", "verified_against_reference_per_query"),
    "snap": ("snap", "verified_against_reference_per_query"),
}
_OPTIONAL_NATIVE_MODES = {
    "graph-tool": ("graph_tool_vertex_edge_iterators", "graph_tool.Graph"),
    "snap": ("snap_isolated_worker_tneanet_edge_ids", "snap.TNEANet (isolated CPython 3.9 worker)"),
}


def _backend_execution_allowed(backend):
    """Execution readiness, not evidence admission or production approval."""
    if type(backend) is not str or backend not in _BACKEND_BINDINGS:
        return False
    if backend == "graph-tool":
        from ..backend.optional_backend_support import backend_available
        return backend_available(backend)
    if backend == "snap":
        import os
        import shutil
        # The in-process SNAP adapter is not in this capture domain.
        return bool(os.environ.get("AE32C_SNAP_WORKER_IMAGE", "").strip()
                    and shutil.which("docker"))
    return True


def _check_optional_live(engine, backend):
    if backend not in _OPTIONAL_NATIVE_MODES:
        return
    from ..backend.adapter_traversal import NativeAdapterGraphTraversalEngine
    traversal = engine.traversal_engine
    _require(type(traversal) is NativeAdapterGraphTraversalEngine and
             traversal.verify_parity is True and traversal._uses_native_local_adjacency is True,
             "native_backend_binding")
    if backend == "graph-tool":
        from ..backend.graph_tool_adapter import GraphToolAdapter
        _require(type(traversal.adapter) is GraphToolAdapter, "native_backend_binding")
    else:
        from ..backend.snap_worker_adapter import SNAPWorkerAdapter
        _require(type(traversal.adapter) is SNAPWorkerAdapter and
                 traversal.adapter.is_isolated_worker is True, "native_backend_binding")


def _optional_native_evidence_valid(metadata, backend, status, fingerprint):
    """Pure structural receipt predicate; does not load a native library.

    An independently approved digest is still required by the reader. These
    fields establish declared correspondence, not producer authentication.
    A valid empty or zero-depth walk can have zero native adjacency accesses.
    """
    mode, projection = _OPTIONAL_NATIVE_MODES[backend]
    if type(metadata) is not dict:
        return False
    version = metadata.get("backend_library_version")
    counts = metadata.get("backend_analysis_execution")
    metrics = metadata.get("backend_native_query_metrics")
    keys = ("native_adjacency_lookups", "native_edge_occurrences_read")
    return (
        metadata.get("backend_library") == backend and
        type(version) is str and bool(version.strip()) and version != "unknown" and
        metadata.get("backend_projection_type") == projection and
        metadata.get("backend_projection_fingerprint") == fingerprint and
        metadata.get("backend_semantic_query_preservation") ==
            "native_projection_verified_against_canonical_semantic_graph" and
        metadata.get("backend_native_query_mode") == mode and
        type(counts) is dict and counts.get("schema_version") == "graph_analysis_execution/v1" and
        counts.get("scope") == "all_traversal_walks_in_analysis" and
        counts.get("analysis_status") == status and
        all(type(counts.get(k)) is int and counts[k] == n for k, n in (
            ("walks_attempted", 1), ("walks_succeeded", 1), ("parity_verified_walks", 1),
            ("walks_failed", 0), ("parity_failures", 0))) and
        type(metrics) is dict and set(metrics) == set(keys) and
        all(type(counts.get(k)) is int and counts[k] >= 0 and
            type(metrics[k]) is int and metrics[k] == counts[k] for k in keys)
    )


class IntentCaptureError(ValueError):
    """Refused capture or wire admission; never means target absence."""


def _require(condition, reason):
    if not condition:
        raise IntentCaptureError(reason)


def _wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _text(value):
    return type(value) is str and 0 < len(value) <= LIMIT and value.strip() == value


def _int(value, minimum):
    return type(value) is int and minimum <= value <= MAX_INTEGER


@dataclass(frozen=True)
class EffectiveIntent:
    operation: str
    source: str
    target: str | None
    direction: str
    selector: str
    ordered_relations: tuple[str, ...]
    depth: int | None
    visited: int | None
    steps: int | None

    def to_dict(self):
        return {"operation": self.operation, "source_entities": [self.source],
                "target": self.target, "direction": self.direction,
                "selector": self.selector, "ordered_relations": list(self.ordered_relations),
                "depth": {"kind": "UNBOUNDED"} if self.depth is None else
                         {"kind": "FINITE", "value": self.depth},
                "visited": self.visited, "steps": self.steps, "normalization": NORMALIZATION}

    @property
    def intent_sha256(self):
        return sha256(_wire({"schema": INTENT_SCHEMA, "effective": self.to_dict()}))

    def constraints(self):
        c = {"direction": self.direction,
             "relation_types": None if self.selector == "ALL" else list(self.ordered_relations)}
        if self.operation != "structural":
            c["max_depth"] = "unbounded" if self.depth is None else self.depth
            if self.visited is not None:
                c["max_visited_nodes"] = self.visited
            if self.steps is not None:
                c["max_traversal_steps"] = self.steps
        if self.operation == "path":
            c["target_entity"] = self.target
        return c

    def legacy_parameters(self):
        p = {"direction": self.direction, "relation_types": list(self.ordered_relations),
             "max_depth": self.depth}
        if self.operation == "path":
            p["target_entity"] = self.target
        if self.visited is not None:
            p["max_visited_nodes"] = self.visited
        if self.steps is not None:
            p["max_traversal_steps"] = self.steps
        return p


def _effective(request):
    """Strict restricted admission; legacy public coercion stays unchanged."""
    _require(type(request) is dict and set(request) ==
             {"query_id", "query_type", "source_entities", "constraints"}, "request_shape")
    kind = request["query_type"]
    _require(type(kind) is str and kind in KINDS, "unsupported_operation")
    _require(_text(request["query_id"]), "query_id")
    sources = request["source_entities"]
    _require(type(sources) is list and len(sources) == 1 and _text(sources[0]), "sources")
    c = request["constraints"]
    keys = {"relation_types", "direction"}
    if kind != "structural":
        keys |= {"max_depth", "max_visited_nodes", "max_traversal_steps"}
    if kind == "path":
        keys.add("target_entity")
    _require(type(c) is dict and set(c) <= keys, "constraint_scope")
    target = c.get("target_entity")
    _require(kind != "path" or _text(target), "target")
    direction = c.get("direction")
    direction = "outgoing" if direction is None else direction
    _require(type(direction) is str and direction in ("outgoing", "incoming", "both"), "direction")
    relations = c.get("relation_types")
    if relations is None:
        relations = list(DEP) if kind == "dependency" else None
    else:
        if type(relations) is str:
            relations = [relations]
        _require(type(relations) is list and len(relations) <= MAX_RELATIONS and
                 all(type(r) is str for r in relations), "relation_domain")
        _require(sum(map(len, relations)) <= LIMIT, "size_limit")
        relations = list(dict.fromkeys(r.strip() for r in relations if r.strip()))
    selector = "ALL" if relations is None else "ONLY" if relations else "NONE"
    depth = c.get("max_depth")
    if depth is None:
        depth = DEFAULTS[kind]
    _require(_int(depth, 0) or (type(depth) is str and depth == "unbounded"), "depth")
    if depth == "unbounded":
        depth = None
    caps = []
    for key in ("max_visited_nodes", "max_traversal_steps"):
        value = c.get(key)
        _require(value is None or _int(value, 1), key)
        caps.append(value)
    return EffectiveIntent(kind, sources[0], target, direction, selector,
                           tuple(relations or ()), depth, *caps)


def seal_intent(query):
    _require(type(query) is GraphQuery, "query_type")
    request = query.to_dict()
    plan = _effective(request)
    raw = _wire({"schema": INTENT_SCHEMA, "request": request, "effective": plan.to_dict()})
    _require(len(raw) <= LIMIT, "size_limit")
    return raw


def read_intent(raw, expected_sha256):
    """Decode canonical bytes against a separately supplied integrity anchor."""
    _require(type(raw) is bytes and len(raw) <= LIMIT, "size_limit")
    _require(type(expected_sha256) is str and sha256(raw) == expected_sha256, "digest")
    try:
        value = json.loads(raw)
    except (ValueError, RecursionError, UnicodeError) as exc:
        raise IntentCaptureError("invalid_json") from exc
    _require(type(value) is dict and set(value) == {"schema", "request", "effective"}, "envelope_shape")
    _require(value["schema"] == INTENT_SCHEMA, "schema")
    plan = _effective(value["request"])
    try:
        canonical = _wire(value)
    except (ValueError, TypeError, RecursionError) as exc:
        raise IntentCaptureError("invalid_json") from exc
    _require(canonical == raw, "noncanonical")
    _require(_wire(plan.to_dict()) == _wire(value["effective"]), "effective_mismatch")
    query = GraphQuery(value["request"]["query_id"], plan.operation, [plan.source], plan.constraints())
    _require(_effective(query.to_dict()) == plan, "roundtrip_mismatch")
    return query, plan


def _snapshot_sha(graph):
    # Same order-independence convention as the existing graph fingerprint,
    # but full digest, separate domain and no reliance on a truncated alias.
    value = graph.to_dict()
    for key in ("nodes", "edges"):
        value[key] = sorted(value[key], key=_wire)
    return sha256(_wire({"schema": "semantic_analysis_snapshot/v2", "graph": value}))


class _CheckedWalk:
    """Instance-local delegation, not a second traversal implementation.

    The existing analyzers expose a traversal member. Guard exactly one call
    before forwarding to the actual selected engine. No global method patch.
    """
    def __init__(self, traversal, plan, ordered_check=None):
        self._ordered_check = ordered_check
        self._traversal = traversal
        self._plan = plan
        self.observed = None

    def walk(self, start_node, *, direction=TraversalDirection.OUTGOING,
             relation_types=None, max_depth=1, max_visited_nodes=None, max_steps=None):
        p = self._plan
        _require(self.observed is None, "walk_count")
        expected_relations = None if p.selector == "ALL" else p.ordered_relations
        _require(type(start_node) is str and start_node == p.source and
                 type(direction) is TraversalDirection and direction.value == p.direction and
                 type(relation_types) is type(expected_relations) and relation_types == expected_relations and
                 all(type(a) is type(b) and a == b for a,b in
                     ((max_depth,p.depth),(max_visited_nodes,p.visited),(max_steps,p.steps))),
                 "walk_intent_mismatch")
        self.observed = {"source": start_node, "direction": direction.value,
                         "relation_types": None if relation_types is None else list(relation_types),
                         "max_depth": max_depth, "max_visited_nodes": max_visited_nodes,
                         "max_steps": max_steps}
        if self._ordered_check is not None:
            self._ordered_check()
        result = self._traversal.walk(start_node, direction=direction, relation_types=relation_types,
                                    max_depth=max_depth, max_visited_nodes=max_visited_nodes,
                                    max_steps=max_steps)
        if self._ordered_check is not None:
            self._ordered_check()
        return result


@dataclass(frozen=True)
class AnalysisCapture:
    """Detached immutable byte evidence, not an accepted lifecycle record."""
    intent_bytes: bytes
    result_bytes: bytes
    receipt_bytes: bytes

    @property
    def receipt_sha256(self):
        return sha256(self.receipt_bytes)


def capture_analysis(graph, query, *, semantic_context=None, backend="reference"):
    """Explicit opt-in capture. No caller-owned memory or durable publication.

    Explicit Reference, parity-enabled NetworkX, graph-tool and isolated SNAP
    worker execution only. Optional execution readiness is not approval.
    """
    return _capture_analysis(graph, query, semantic_context=semantic_context, backend=backend)


def _capture_analysis(graph, query, *, semantic_context=None, backend="reference", ordered_guard=None):
    """Shared private producer; the legacy entry point supplies no ordered guard."""
    _require(_backend_execution_allowed(backend), "backend_scope")
    expected_backend, expected_parity = _BACKEND_BINDINGS[backend]
    _require(semantic_context is None or type(semantic_context) is SemanticContext, "context_scope")
    intent = seal_intent(query)
    rebuilt, plan = read_intent(intent, sha256(intent))
    context = semantic_context if semantic_context is not None else SemanticContext()
    context_value = context.to_dict()
    _require(context_value["schema_version"] == "semantic_context/v1", "context_schema")
    snapshot = _snapshot_sha(graph)
    legacy_graph = graph_fingerprint(graph)
    attempt = uuid4().hex
    engine = GraphAnalysisEngine(graph, semantic_context=context, traversal_backend=backend,
                                 verify_backend_parity=True)
    try:
        _require(engine.traversal_backend == backend and
                 engine.traversal_engine.backend_name == expected_backend, "backend_binding")
        _check_optional_live(engine, backend)
        analyzer = engine._analyzers.get(rebuilt.query_type)
        _require(analyzer is not None and analyzer.traversal is engine.traversal_engine and
                 analyzer.graph is engine.graph, "analyzer_binding")
        ordered_check = None
        if ordered_guard is not None:
            ordered_check = lambda: ordered_guard.check(engine, rebuilt, plan)
            ordered_check()
        checked = _CheckedWalk(engine.traversal_engine, plan, ordered_check)
        analyzer.traversal = checked
        try:
            result = engine.execute(rebuilt)
        finally:
            analyzer.traversal = engine.traversal_engine
        if ordered_check is not None:
            ordered_check()
        _require(checked.observed is not None, "walk_count")
        _require(seal_intent(query) == intent, "request_changed")
        _require(_effective(rebuilt.to_dict()) == plan, "executed_request_changed")
        _require(_snapshot_sha(graph) == _snapshot_sha(engine.graph) == snapshot, "snapshot_changed")
        _require(result.graph_fingerprint == legacy_graph and
                 result.semantic_context.to_dict() == context_value and context.to_dict() == context_value and
                 result.query_id == rebuilt.query_id and result.analysis_type.value == plan.operation and
                 result.source_entities == (plan.source,) and
                 result.schema_version == "semantic_graph_analysis/v1" and
                 _wire(result.parameters) == _wire(plan.legacy_parameters()), "result_scope")
        _require(engine.traversal_backend == backend and
                 engine.traversal_engine.backend_name == expected_backend, "backend_binding")
        _require(result.metadata.get("computation_backend") == expected_backend, "backend_scope")
        _require(result.metadata.get("backend_parity_status") == expected_parity, "backend_parity")
        _check_optional_live(engine, backend)
        if backend in _OPTIONAL_NATIVE_MODES:
            _require(_optional_native_evidence_valid(result.metadata, backend,
                                                      result.status.value, legacy_graph), "native_evidence")
        # A private result must survive a detached read with exactly the same wire value.
        retained = engine.memory.get(result.analysis_id)
        result_raw = _wire(result.to_dict())
        _require(len(engine.memory) == 1 and type(retained) is type(result) and
                 retained is not result and _wire(retained.to_dict()) == result_raw,
                 "private_memory_scope")
        instance = sha256(_wire({"schema": INSTANCE_SCHEMA, "intent_sha256": plan.intent_sha256,
                                 "snapshot_sha256": snapshot, "context": context_value}))
        receipt = _wire({"schema": ATTEMPT_SCHEMA, "attempt_id": attempt,
                         "intent_envelope_sha256": sha256(intent), "intent_sha256": plan.intent_sha256,
                         "instance_sha256": instance, "snapshot_sha256": snapshot,
                         "context_sha256": sha256(_wire(context_value)), "legacy_analysis_id": result.analysis_id,
                         "legacy_graph_fingerprint": legacy_graph, "result_sha256": sha256(result_raw),
                         "backend": backend, "computation_backend": expected_backend,
                         "backend_parity_status": expected_parity, "python": platform.python_version(),
                         "observed_walk": checked.observed, "analysis_status": result.status.value,
                         "publication_authorized": False, "producer_authenticated": False})
        if ordered_check is not None:
            ordered_check()
        return AnalysisCapture(intent, result_raw, receipt)
    finally:
        # Private capture owns this engine for the entire attempt. Even a
        # failed postcondition must release any acquired traversal resources.
        engine.close()
