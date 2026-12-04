"""F2e.1: characterize legacy graph identity, not a normative portable codec.

These controls deliberately record existing equivalences and refusal boundaries.
A changed outcome requires contract/reader review, not automatic defect closure.
"""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

import pytest

from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis.identity import (
    deterministic_id, edge_payload, edge_fingerprint, graph_fingerprint,
)
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.evolution.snapshots import GraphSnapshot, NodeSnapshot
from tools.scan_f1_compatibility import git, scan

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "audit_engine.semantic_audit.graph.analysis"
IDENTITY = PREFIX + ".identity"
SYMBOLS = ("deterministic_id", "edge_payload", "edge_fingerprint", "graph_fingerprint")
ANCHORS = {IDENTITY, PREFIX}
IDENTITY_PATH = IDENTITY.replace(".", "/") + ".py"
SOURCE_HASHES = {
    IDENTITY_PATH: "6f6e9c5599ecf0cd1523c3b2eebe645d924fbac8",
    PREFIX.replace(".", "/") + "/context.py": "5dc0f205aa77ebc51808a3d1be49e1ba9f4a779b",
    PREFIX.replace(".", "/") + "/observations.py": "9081a6ab6ae7a09bb86be16b597bbd8bf63821fb",
    PREFIX.replace(".", "/") + "/evidence.py": "0f3ad4ed9a9ea29af99c6e71bfa1a36f5bba0ee2",
    PREFIX.replace(".", "/") + "/traversal.py": "76b32561681fbc2d65ede06e3d9a3fab984bda7c",
    "audit_engine/semantic_audit/evolution/snapshots.py": "aba4fa4576d0b75a364e0a0d48508cdd08194abc",
    "audit_engine/semantic_audit/evolution/_freeze.py": "9a4d62eca0f81cb75d287008da83e50317903b30",
}
EDGE_WIRE = '{"attributes":{"n":1},"metadata":{"m":"x"},"relation":"R","source":"a","target":"é"}'
NODE_A = '{"attributes":{},"id":"a","metadata":{},"type":"T"}'
NODE_B = '{"attributes":{},"id":"é","metadata":{},"type":"T"}'


def literal_id(namespace, wire, width):
    """Independent literal-preimage oracle; does not call any JSON encoder."""
    return namespace + ":" + hashlib.sha256(wire.encode("utf-8")).hexdigest()[:width]


def fixture_graph():
    return SemanticGraph(
        nodes=[SemanticNode("é", "T"), SemanticNode("a", "T")],
        edges=[SemanticEdge("a", "é", "R", {"n": 1}, {"m": "x"})],
    )


def test_identity_census_and_pinned_source_anchors(record_testsuite_property):
    token = re.compile(r"\b(?:" + "|".join(SYMBOLS) + r")\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./]analysis[./]identity", re.ASCII)
    report = scan(ROOT, symbols=SYMBOLS, anchors=ANCHORS, token=token,
                  dotted=dotted, all_regular=True, schema="ae46/f2e1-identity-census/v1")
    rows = {r["path"]: r for r in report["rows"]}
    assert report["commit"] == git(ROOT, "rev-parse", "HEAD").decode().strip()
    assert len(rows) == report["entry_count"] == 2544
    assert all(r["status"] in {"scanned", "excluded_opaque_format"} for r in rows.values())
    assert sum(r["status"] == "excluded_opaque_format" for r in rows.values()) == 13
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative")
                   for r in rows.values())
    for path, digest in SOURCE_HASHES.items():
        assert rows[path]["blob"] == digest and rows[path]["ast_status"] == "parsed"
    assert {d["name"] for d in rows[IDENTITY_PATH]["symbol_definitions"]} == set(SYMBOLS)
    direct = {p: sorted({i["symbol"] for i in r.get("target_imports", [])
                         if i["module"] in ANCHORS})
              for p, r in rows.items()}
    direct = {p: names for p, names in direct.items() if names}
    expected = {
        PREFIX.replace(".", "/") + "/__init__.py": {"edge_fingerprint", "graph_fingerprint"},
        PREFIX.replace(".", "/") + "/context.py": {"deterministic_id"},
        PREFIX.replace(".", "/") + "/observations.py": {"deterministic_id"},
        PREFIX.replace(".", "/") + "/evidence.py": {"edge_fingerprint"},
        PREFIX.replace(".", "/") + "/traversal.py": {"graph_fingerprint"},
        PREFIX.replace(".", "/") + "/helpers.py": {"deterministic_id"},
        PREFIX.replace(".", "/") + "/engine.py": {"graph_fingerprint"},
        "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": {"edge_fingerprint", "graph_fingerprint"},
        "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": {"graph_fingerprint"},
        "audit_engine/semantic_audit/evolution/snapshots.py": {"deterministic_id", "edge_fingerprint", "graph_fingerprint"},
        "audit_engine/semantic_audit/evolution/delta.py": {"deterministic_id"},
        "audit_engine/semantic_audit/evolution/topology.py": {"deterministic_id"},
    }
    for path, symbols in expected.items():
        assert symbols <= set(direct[path]), path
    candidates = []
    for path, row in sorted(rows.items()):
        if (row.get("symbol_lines") or row.get("dotted_lines") or row.get("target_imports")
                or row.get("raw_ascii_signals", {}).get("symbol_lines")
                or row.get("raw_ascii_signals", {}).get("dotted_lines")):
            candidates.append({k: row[k] for k in ("path", "blob", "status", "symbol_lines",
                "dotted_lines", "raw_ascii_signals", "target_imports", "symbol_definitions",
                "dynamic_calls") if k in row})
    record_testsuite_property("f2e1_identity_census", json.dumps({
        "commit": report["commit"], "tree": report["tree"], "entries": len(rows),
        "statuses": report["statuses"], "direct_anchor_imports": direct,
        "candidates": candidates, "possible_python_dependents": report["possible_python_dependents"],
        "interpretation": "conservative screening, not resolved call graph or external closure",
    }, sort_keys=True, ensure_ascii=True))


def test_literal_graph_and_edge_preimages_and_permutation():
    graph = fixture_graph()
    edge = graph.edges[0]
    assert edge_fingerprint(edge) == literal_id("edge", EDGE_WIRE, 24)
    wire = '{"edges":[' + EDGE_WIRE + '],"nodes":[' + NODE_A + ',' + NODE_B + ']}'
    assert graph_fingerprint(graph) == literal_id("graph", wire, 32)
    before = deepcopy(graph.to_dict())
    graph_fingerprint(graph)
    assert graph.to_dict() == before
    graph.nodes.reverse()
    assert graph_fingerprint(graph) == literal_id("graph", wire, 32)
    other = SemanticEdge("a", "é", "R", {"n": 2}, {"m": "x"})
    graph.edges.append(other)
    expanded = graph_fingerprint(graph)
    graph.edges.reverse()
    assert graph_fingerprint(graph) == expanded
    assert expanded != literal_id("graph", wire, 32)


def test_content_identity_is_distinct_from_occurrence_identity():
    graph = fixture_graph()
    graph.edges.append(deepcopy(graph.edges[0]))
    edge_id = literal_id("edge", EDGE_WIRE, 24)
    assert [edge_fingerprint(e) for e in graph.edges] == [edge_id, edge_id]
    wire = '{"edges":[' + EDGE_WIRE + ',' + EDGE_WIRE + '],"nodes":[' + NODE_A + ',' + NODE_B + ']}'
    assert graph_fingerprint(graph) == literal_id("graph", wire, 32)
    snapshot = GraphSnapshot.capture(graph)
    assert snapshot.graph_fingerprint == literal_id("graph", wire, 32)
    expected = {literal_id("edge-occurrence",
                '{"edge_fingerprint":"' + edge_id + '","occurrence_index":' + str(i) + '}', 28)
                for i in range(2)}
    assert set(snapshot.edge_map()) == expected
    assert {e.occurrence_index for e in snapshot.edges} == {0, 1}
    assert {e.edge_fingerprint for e in snapshot.edges} == {edge_id}
    graph.edges.pop()
    assert graph_fingerprint(graph) != snapshot.graph_fingerprint


def test_edge_payload_legacy_aliases_not_immutable_witness():
    edge = fixture_graph().edges[0]
    payload = edge_payload(edge)
    assert payload["attributes"] is edge.attributes
    assert payload["metadata"] is edge.metadata
    before = edge_fingerprint(edge)
    payload["metadata"]["m"] = "changed"
    assert edge.metadata["m"] == "changed"
    assert edge_fingerprint(edge) != before


@pytest.mark.parametrize("value,wire", [
    (float("nan"), '{"v":NaN}'),
    (float("inf"), '{"v":Infinity}'),
    (-float("inf"), '{"v":-Infinity}'),
])
def test_legacy_nonfinite_hash_preimage_is_not_strict_json(value, wire):
    assert deterministic_id("legacy", {"v": value}) == literal_id("legacy", wire, 20)
    def reject_constant(token):
        raise ValueError(token)
    with pytest.raises(ValueError):
        json.loads(wire, parse_constant=reject_constant)


def test_legacy_python_object_distinctions_can_share_preimage():
    assert {1: "x"} != {"1": "x"}
    expected = literal_id("legacy", '{"1":"x"}', 20)
    assert deterministic_id("legacy", {1: "x"}) == deterministic_id("legacy", {"1": "x"}) == expected
    assert [1, 2] != (1, 2)
    assert deterministic_id("legacy", [1, 2]) == deterministic_id("legacy", (1, 2))
    # This is an encoding equivalence, not a discovered SHA-256 collision.
    assert deterministic_id("legacy", {"v": "é"}) != deterministic_id("legacy", {"v": "e\u0301"})


def test_legacy_mixed_keys_and_unencodable_values_refuse():
    with pytest.raises(TypeError):
        deterministic_id("legacy", {1: "x", "1": "y"})
    with pytest.raises(TypeError):
        deterministic_id("legacy", {"v": {1, 2}})
    with pytest.raises(UnicodeEncodeError):
        deterministic_id("legacy", "\ud800")


def test_snapshot_freeze_coerces_keys_before_projection():
    node = SemanticNode("a", "T", {1: "first", "1": "second"})
    snapshot = NodeSnapshot.from_node(node)
    assert len(node.attributes) == 2
    assert snapshot.to_dict()["attributes"] == {"1": "second"}
    # A full graph with the mixed keys cannot be fingerprinted by current codec.
    # Do not infer a successfully published GraphSnapshot from this local record.
    with pytest.raises(TypeError):
        graph_fingerprint(SemanticGraph(nodes=[node]))


def test_legacy_width_and_context_are_separate_identity_dimensions():
    wire = '{"v":1}'
    assert deterministic_id("x", {"v": 1}) == literal_id("x", wire, 20)
    assert deterministic_id("x", {"v": 1}, 0) == "x:"
    assert deterministic_id("x", {"v": 1}, 100) == literal_id("x", wire, 64)
    assert deterministic_id("y", {"v": 1}).split(":", 1)[1] == deterministic_id("x", {"v": 1}).split(":", 1)[1]
    first = SemanticContext()
    second = SemanticContext(relationship_vocabulary_version="different/v1")
    assert first.fingerprint != second.fingerprint
    graph = fixture_graph()
    one = GraphSnapshot.capture(graph, semantic_context=first)
    two = GraphSnapshot.capture(graph, semantic_context=second)
    assert one.graph_fingerprint == two.graph_fingerprint
    assert one.snapshot_id != two.snapshot_id
