"""Opt-in ordered execution capture; correspondence is not authority."""
from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import version, PackageNotFoundError
import json
import platform
import re

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from . import intent_capture as v2

SCHEMA = "semantic_ordered_capture/v1"
BINDING_SCHEMA = "semantic_declared_execution/v1"
GRAPH_SCHEMA = "semantic_ordered_graph/v1"
PRODUCER_CONTRACT = "ordered-legacy-computation/v1"
GRAPH_LIMIT = 4 * 1024 * 1024
ENVELOPE_LIMIT = 4 * 1024 * 1024 + 3 * v2.LIMIT
BACKENDS = ("reference", "networkx")


class OrderedBindingError(ValueError):
    """Refused correspondence, never a computational absence result."""


def require(ok, reason):
    if not ok:
        raise OrderedBindingError(reason)


def _values(value, depth, budget):
    budget[0] -= 1
    require(budget[0] >= 0 and depth <= 32, "graph_value_limit")
    t = type(value)
    if value is None or t in (str, bool):
        return
    if t is int:
        require(-(1 << 63) <= value < (1 << 63), "graph_integer")
        return
    if t is list:
        for item in value:
            _values(item, depth + 1, budget)
        return
    if t is dict:
        for key, item in value.items():
            require(type(key) is str, "graph_key")
            _values(item, depth + 1, budget)
        return
    raise OrderedBindingError("graph_value_type")


def _text(value):
    return type(value) is str and bool(value.strip())


def ordered_graph_bytes(graph):
    require(type(graph) is SemanticGraph and type(graph.nodes) is list and
            type(graph.edges) is list, "graph_type")
    require(len(graph.nodes) + len(graph.edges) <= 100000, "graph_record_limit")
    nodes = set()
    for node in graph.nodes:
        require(type(node) is SemanticNode and _text(node.node_id) and
                _text(node.entity_type) and type(node.attributes) is dict and
                type(node.metadata) is dict, "node_record")
        require(node.node_id not in nodes, "duplicate_node")
        nodes.add(node.node_id)
    for edge in graph.edges:
        require(type(edge) is SemanticEdge and _text(edge.source_id) and
                _text(edge.target_id) and _text(edge.relation_type) and
                type(edge.attributes) is dict and type(edge.metadata) is dict, "edge_record")
        require(edge.source_id in nodes and edge.target_id in nodes, "edge_endpoint")
    payload = graph.to_dict()
    _values(payload, 0, [100000])
    raw = v2._wire({"schema": GRAPH_SCHEMA, "graph": payload})
    require(len(raw) <= GRAPH_LIMIT, "graph_wire_size")
    return raw


def _configuration(backend, producer_revision):
    require(type(backend) is str and backend in BACKENDS, "backend_scope")
    require(type(producer_revision) is str and
            re.fullmatch(r"[0-9a-f]{40}", producer_revision) is not None, "producer_revision")
    try:
        library = version("networkx") if backend == "networkx" else None
    except PackageNotFoundError as exc:
        raise OrderedBindingError("backend_distribution") from exc
    return {"backend": backend, "verify_backend_parity": True,
            "python": platform.python_version(), "networkx_distribution": library,
            "producer_revision": producer_revision, "producer_contract": PRODUCER_CONTRACT}


def _scope(graph, query, context, backend, producer_revision):
    config = _configuration(backend, producer_revision)
    require(type(context) is v2.SemanticContext and context.schema_version == "semantic_context/v1",
            "context_scope")
    try:
        intent = v2.seal_intent(query)
        rebuilt, plan = v2.read_intent(intent, v2.sha256(intent))
    except v2.IntentCaptureError as exc:
        raise OrderedBindingError("intent_scope:" + str(exc)) from exc
    raw_graph = ordered_graph_bytes(graph)
    context_bytes = v2._wire(context.to_dict())
    binding = {"schema": BINDING_SCHEMA, "ordered_graph_sha256": v2.sha256(raw_graph),
               "intent_envelope_sha256": v2.sha256(intent), "effective_intent_sha256": plan.intent_sha256,
               "context_sha256": v2.sha256(context_bytes), **config}
    return raw_graph, intent, context_bytes, rebuilt, plan, binding


def declared_binding(graph, query, *, semantic_context, backend, producer_revision):
    """Compute expected scope independently; not evidence of an execution."""
    return _scope(graph, query, semantic_context, backend, producer_revision)[-1]


@dataclass(frozen=True)
class _Guard:
    graph: SemanticGraph
    query: v2.GraphQuery
    context: v2.SemanticContext
    backend: str
    producer_revision: str
    graph_bytes: bytes
    intent_bytes: bytes
    context_bytes: bytes
    rebuilt_bytes: bytes
    effective_bytes: bytes
    binding_bytes: bytes

    def check(self, engine, rebuilt, plan):
        require(ordered_graph_bytes(self.graph) == self.graph_bytes and
                ordered_graph_bytes(engine.graph) == self.graph_bytes, "ordered_graph_changed")
        require(engine.graph is engine.traversal_engine.graph and
                engine._caller_graph is self.graph and engine.graph is not self.graph, "owned_graph_binding")
        analyzer = engine._analyzers.get(rebuilt.query_type)
        require(analyzer is not None and analyzer.graph is engine.graph, "owned_analyzer_binding")
        traversal = analyzer.traversal
        require(traversal is engine.traversal_engine or
                (type(traversal) is v2._CheckedWalk and traversal._traversal is engine.traversal_engine),
                "owned_traversal_binding")
        require(v2.seal_intent(self.query) == self.intent_bytes and
                v2._wire(rebuilt.to_dict()) == self.rebuilt_bytes and
                v2._wire(plan.to_dict()) == self.effective_bytes, "ordered_intent_changed")
        require(v2._wire(self.context.to_dict()) == self.context_bytes ==
                v2._wire(engine.semantic_context.to_dict()), "ordered_context_changed")
        require(engine.traversal_backend == self.backend and
                engine.traversal_engine.backend_name == v2._BACKEND_BINDINGS[self.backend][0],
                "ordered_backend_changed")
        if self.backend == "networkx":
            require(engine.traversal_engine.verify_parity is True, "ordered_parity_changed")
        current = declared_binding(self.graph, self.query, semantic_context=self.context,
                                   backend=self.backend, producer_revision=self.producer_revision)
        require(v2._wire(current) == self.binding_bytes, "declared_binding_changed")


def capture_ordered(graph, query, *, semantic_context, backend, producer_revision):
    """Execute through the shared private producer, with ordered guards.

    Does not accept an existing v2 capture. Synchronous, no publication.
    """
    g, intent, context, rebuilt, plan, binding = _scope(
        graph, query, semantic_context, backend, producer_revision)
    guard = _Guard(graph, query, semantic_context, backend, producer_revision,
                   g, intent, context, v2._wire(rebuilt.to_dict()), v2._wire(plan.to_dict()),
                   v2._wire(binding))
    try:
        capture = v2._capture_analysis(graph, query, semantic_context=semantic_context,
                                       backend=backend, ordered_guard=guard)
    except v2.IntentCaptureError as exc:
        raise OrderedBindingError("capture_refused:" + str(exc)) from exc
    require(capture.intent_bytes == intent, "capture_intent_binding")
    receipt = json.loads(capture.receipt_bytes)
    require(receipt["python"] == binding["python"] and receipt["backend"] == backend and
            receipt["intent_sha256"] == binding["effective_intent_sha256"] and
            receipt["context_sha256"] == binding["context_sha256"], "capture_scope")
    raw = v2._wire({"schema": SCHEMA, "binding": binding,
                    "binding_sha256": v2.sha256(guard.binding_bytes),
                    "capture": {"schema": "semantic_analysis_capture_bundle/v2",
                                "intent": json.loads(capture.intent_bytes),
                                "result": json.loads(capture.result_bytes),
                                "receipt": receipt},
                    "publication_authorized": False, "reuse_authorized": False,
                    "producer_authenticated": False})
    require(len(raw) <= ENVELOPE_LIMIT, "envelope_size")
    return raw
