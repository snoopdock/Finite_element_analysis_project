"""Explicit canonical-computation capture; no default dispatch or reuse authority."""
from __future__ import annotations

from dataclasses import replace
import json

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from . import intent_capture as v2
from . import ordered_capture as ordered

SCHEMA = "semantic_canonical_capture/v1"
COMPUTATION_SCHEMA = "semantic_canonical_computation/v1"
NORMALIZATION = "full-record-ascii-json-order/v1"
BASE_CONTEXT = "semantic_graph_analysis_contract/v2"
CANONICAL_CONTEXT = "semantic_graph_analysis_contract/canonical-order/v1"
ENVELOPE_LIMIT = ordered.ENVELOPE_LIMIT + 2 * v2.LIMIT


def _normalized(raw):
    """Build fresh graph records from validated serialized input; no shared containers."""
    value = json.loads(raw)["graph"]
    nodes = sorted(value["nodes"], key=v2._wire)
    edges = sorted(value["edges"], key=v2._wire)
    graph = SemanticGraph(
        nodes=[SemanticNode(n["id"], n["type"], n["attributes"], n["metadata"]) for n in nodes],
        edges=[SemanticEdge(e["source"], e["target"], e["relation"],
                            e["attributes"], e["metadata"]) for e in edges],
    )
    expected = v2._wire({"schema": ordered.GRAPH_SCHEMA, "graph": {"nodes": nodes, "edges": edges}})
    ordered.require(ordered.ordered_graph_bytes(graph) == expected, "normalization_correspondence")
    return graph


def normalize_graph(graph):
    """Canonical representation within the R3c.4a restricted value domain.

    Sort full outer records by exact canonical JSON bytes. Nested array order
    and multiplicity remain significant. No physical occurrence identifier
    is inferred from source position or from identical record values.
    """
    return _normalized(ordered.ordered_graph_bytes(graph))


def canonical_context(context):
    """Explicit version boundary; arbitrary existing contracts are not replaced."""
    ordered.require(type(context) is v2.SemanticContext and
                    context.schema_version == "semantic_context/v1" and
                    context.analysis_contract_version == BASE_CONTEXT, "canonical_context_scope")
    return replace(context, analysis_contract_version=CANONICAL_CONTEXT)


def _scope(graph, query, context, backend, producer_revision):
    source = ordered.ordered_graph_bytes(graph)
    effective_context = canonical_context(context)
    source_binding = ordered.declared_binding(graph, query, semantic_context=context,
                                              backend=backend, producer_revision=producer_revision)
    ordered.require(source_binding["ordered_graph_sha256"] == v2.sha256(source),
                    "canonical_source_changed")
    normalized = _normalized(source)
    binding = ordered.declared_binding(normalized, query, semantic_context=effective_context,
                                      backend=backend, producer_revision=producer_revision)
    computation = {"schema": COMPUTATION_SCHEMA, "normalization": NORMALIZATION,
                   "binding": binding}
    return source, source_binding, normalized, effective_context, computation


def capture_canonical(graph, query, *, semantic_context, backend, producer_revision):
    """Fresh computation on a normalized graph; no acceptance of prior artifacts."""
    source, source_binding, normalized, effective_context, computation = _scope(
        graph, query, semantic_context, backend, producer_revision)
    nested = ordered.capture_ordered(normalized, query, semantic_context=effective_context,
                                     backend=backend, producer_revision=producer_revision)
    ordered.require(ordered.ordered_graph_bytes(graph) == source, "canonical_source_changed")
    current = ordered.declared_binding(graph, query, semantic_context=semantic_context,
                                      backend=backend, producer_revision=producer_revision)
    ordered.require(v2._wire(current) == v2._wire(source_binding), "canonical_source_scope_changed")
    value = json.loads(nested)
    ordered.require(v2._wire(value["binding"]) == v2._wire(computation["binding"]),
                    "canonical_nested_binding")
    raw = v2._wire({"schema": SCHEMA, "source_binding": source_binding,
                    "source_binding_sha256": v2.sha256(v2._wire(source_binding)),
                    "computation": computation,
                    "computation_sha256": v2.sha256(v2._wire(computation)),
                    "ordered_capture": value, "ordered_capture_sha256": v2.sha256(nested),
                    "publication_authorized": False, "reuse_authorized": False,
                    "producer_authenticated": False})
    ordered.require(len(raw) <= ENVELOPE_LIMIT, "canonical_envelope_size")
    return raw
