"""F1 pre-extraction characterization. No proposed Graph Engine imports yet."""
import dataclasses
import hashlib
import importlib
import json
import pickle
import subprocess
import sys
from pathlib import Path

import pytest

from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge, SemanticGraph, SemanticNode,
)
from audit_engine.semantic_audit.graph.analysis import TraversalDirection as PublicDirection
from audit_engine.semantic_audit.graph.analysis.identity import edge_fingerprint, graph_fingerprint
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection, VerificationStatus


def tiny_graph():
    graph = SemanticGraph()
    a = SemanticNode("a", "NovelType", {"nested": [1]}, {"origin": "fixture"})
    b = SemanticNode("b", "OtherType")
    isolated = SemanticNode("i", "Isolated")
    for node in (a, b, isolated):
        graph.add_node(node)
    e1 = SemanticEdge("a", "b", "CUSTOM", {"weight": 2}, {"line": 1})
    e2 = SemanticEdge("a", "b", "CUSTOM", {"weight": 2}, {"line": 1})
    e3 = SemanticEdge("a", "b", "CUSTOM", {"weight": 2}, {"line": 2})
    loop = SemanticEdge("a", "a", "LOOP")
    for edge in (e1, e2, e3, loop):
        graph.add_edge(edge)
    return graph


def expected_payload():
    return {
        "nodes": [
            {"id": "a", "type": "NovelType", "attributes": {"nested": [1]}, "metadata": {"origin": "fixture"}},
            {"id": "b", "type": "OtherType", "attributes": {}, "metadata": {}},
            {"id": "i", "type": "Isolated", "attributes": {}, "metadata": {}},
        ],
        "edges": [
            {"source": "a", "target": "b", "relation": "CUSTOM", "attributes": {"weight": 2}, "metadata": {"line": 1}},
            {"source": "a", "target": "b", "relation": "CUSTOM", "attributes": {"weight": 2}, "metadata": {"line": 1}},
            {"source": "a", "target": "b", "relation": "CUSTOM", "attributes": {"weight": 2}, "metadata": {"line": 2}},
            {"source": "a", "target": "a", "relation": "LOOP", "attributes": {}, "metadata": {}},
        ],
    }


def test_f1_model_shape_and_legacy_lookup(record_testsuite_property):
    module = importlib.import_module("audit_engine.semantic_audit.core.semantic_graph")
    for cls, fields in [
        (SemanticNode, ("node_id", "entity_type", "attributes", "metadata")),
        (SemanticEdge, ("source_id", "target_id", "relation_type", "attributes", "metadata")),
        (SemanticGraph, ("nodes", "edges")),
    ]:
        assert getattr(module, cls.__name__) is cls
        assert dataclasses.is_dataclass(cls)
        assert tuple(field.name for field in dataclasses.fields(cls)) == fields
    record_testsuite_property("f1_baseline_defining_modules", json.dumps({
        cls.__name__: cls.__module__ for cls in
        (SemanticNode, SemanticEdge, SemanticGraph, TraversalDirection)
    }, sort_keys=True))


def test_f1_directed_multigraph_payload_and_lookup():
    graph = tiny_graph()
    assert graph.to_dict() == expected_payload()
    assert graph.get_node("a") is graph.nodes[0]
    assert graph.has_node("i") is True
    assert graph.get_node("missing") is None
    assert graph.has_node("missing") is False
    assert graph.edges[0] == graph.edges[1]
    assert graph.edges[0] is not graph.edges[1]
    assert len(graph.edges) == 4
    assert graph.edges[-1].source_id == graph.edges[-1].target_id == "a"


@pytest.mark.parametrize("node,message", [
    (SemanticNode("", "T"), "SemanticNode.node_id must be a non-empty string."),
    (SemanticNode(" ", "T"), "SemanticNode.node_id must be a non-empty string."),
    (SemanticNode(1, "T"), "SemanticNode.node_id must be a non-empty string."),
    (SemanticNode("z", ""), "SemanticNode.entity_type must be a non-empty string."),
    (SemanticNode("a", "Other"), "Duplicate semantic node_id: 'a'"),
])
def test_f1_rejected_node_is_not_inserted(node, message):
    graph = tiny_graph()
    with pytest.raises(ValueError) as error:
        graph.add_node(node)
    assert str(error.value) == message
    assert graph.to_dict() == expected_payload()


@pytest.mark.parametrize("edge,message", [
    (SemanticEdge("", "b", "R"), "SemanticEdge.source_id must be a non-empty string."),
    (SemanticEdge("a", " ", "R"), "SemanticEdge.target_id must be a non-empty string."),
    (SemanticEdge("a", "b", ""), "SemanticEdge.relation_type must be a non-empty string."),
    (SemanticEdge("missing", "b", "R"), "SemanticEdge references node(s) not present in the graph: 'missing'"),
    (SemanticEdge("x", "y", "R"), "SemanticEdge references node(s) not present in the graph: 'x', 'y'"),
])
def test_f1_rejected_edge_is_not_inserted(edge, message):
    graph = tiny_graph()
    with pytest.raises(ValueError) as error:
        graph.add_edge(edge)
    assert str(error.value) == message
    assert graph.to_dict() == expected_payload()


def test_f1_constructor_and_aliasing_are_characterized_not_endorsed():
    # Current constructor and direct lists bypass add-method checks. This is
    # historical behavior; stronger admission belongs to a separate change.
    n = SemanticNode("a", "T")
    nodes = [n, n]
    edges = [SemanticEdge("missing", "a", "R")]
    graph = SemanticGraph(nodes, edges)
    assert graph.nodes is nodes and graph.edges is edges
    assert len(graph.nodes) == 2 and graph.edges[0].source_id == "missing"
    graph.nodes.append(SemanticNode("b", "T"))
    assert nodes[-1].node_id == "b"
    other = SemanticGraph()
    assert other.nodes == [] and other.edges == []
    a, b = SemanticNode("x", "T"), SemanticNode("y", "T")
    assert a.attributes is not b.attributes and a.metadata is not b.metadata


def test_f1_payload_outer_records_detached_nested_mappings_aliased():
    graph = tiny_graph()
    payload = graph.to_dict()
    assert payload["nodes"] is not graph.nodes
    assert payload["nodes"][0]["attributes"] is graph.nodes[0].attributes
    assert payload["nodes"][0]["metadata"] is graph.nodes[0].metadata
    assert payload["edges"][0]["attributes"] is graph.edges[0].attributes
    assert payload["edges"][0]["metadata"] is graph.edges[0].metadata
    payload["nodes"][0]["id"] = "outer-only"
    assert graph.nodes[0].node_id == "a"
    payload["nodes"][0]["attributes"]["nested"].append(9)
    assert graph.nodes[0].attributes["nested"] == [1, 9]


def test_f1_fingerprint_against_independent_literal_wire_oracle():
    graph = tiny_graph()
    # Independently enumerated wire order, not graph_fingerprint/to_dict.
    payload = expected_payload()
    payload["edges"] = [payload["edges"][3], *payload["edges"][:3]]
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    expected = "graph:" + hashlib.sha256(canonical).hexdigest()[:32]
    assert graph_fingerprint(graph) == expected
    assert graph_fingerprint(SemanticGraph(list(reversed(graph.nodes)), list(reversed(graph.edges)))) == expected
    assert graph_fingerprint(SemanticGraph(graph.nodes, graph.edges[1:])) != expected
    assert edge_fingerprint(graph.edges[0]) == edge_fingerprint(graph.edges[1])
    assert edge_fingerprint(graph.edges[0]) != edge_fingerprint(graph.edges[2])


def test_f1_direction_and_audit_enum_stability():
    assert PublicDirection is TraversalDirection
    assert [(x.name, x.value) for x in TraversalDirection] == [
        ("OUTGOING", "outgoing"), ("INCOMING", "incoming"), ("BOTH", "both"),
    ]
    assert TraversalDirection("both") is TraversalDirection.BOTH
    assert json.dumps(TraversalDirection.INCOMING) == '"incoming"'
    with pytest.raises(ValueError):
        TraversalDirection("unknown")
    assert [x.value for x in VerificationStatus] == [
        "proposed", "observed", "corroborated", "validated", "rejected", "inconclusive", "stale",
    ]


def test_f1_trusted_legacy_pickle_global_lookup_only():
    # Fixed trusted constants, not repository-supplied serialized objects.
    assert pickle.loads(b"caudit_engine.semantic_audit.core.semantic_graph\nSemanticGraph\n.") is SemanticGraph
    assert pickle.loads(b"caudit_engine.semantic_audit.core.semantic_graph\nSemanticNode\n.") is SemanticNode
    assert pickle.loads(b"caudit_engine.semantic_audit.core.semantic_graph\nSemanticEdge\n.") is SemanticEdge
    assert pickle.loads(b"caudit_engine.semantic_audit.graph.analysis.models\nTraversalDirection\n.") is TraversalDirection
    graph = tiny_graph()
    assert pickle.loads(pickle.dumps(graph, protocol=4)) == graph
    assert pickle.loads(pickle.dumps(TraversalDirection.BOTH, protocol=4)) is TraversalDirection.BOTH


def test_f1_legacy_model_cold_import_does_not_load_optional_graph_backends():
    root = Path(__file__).resolve().parents[2]
    script = (
        "import sys; from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph; "
        "assert not ({'networkx','scipy','igraph','graph_tool','snap'} & set(sys.modules))"
    )
    subprocess.run([sys.executable, "-c", script], cwd=root, check=True, timeout=30)
