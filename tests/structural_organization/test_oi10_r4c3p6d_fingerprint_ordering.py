"""P6d: exact legacy graph-fingerprint bytes, not a cached witness.

The independent eager oracle deliberately preserves the old total sort key.
Counts characterize JSON calls, not elapsed time or backend performance.
"""
from collections import Counter
import copy
import hashlib
import json
import random

import pytest

from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge, SemanticGraph, SemanticNode,
)
from audit_engine.semantic_audit.graph.analysis import identity
from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def legacy_wire(graph):
    payload = graph.to_dict()
    payload["nodes"] = sorted(payload["nodes"],
        key=lambda r: (r["id"], r["type"], wire(r)))
    payload["edges"] = sorted(payload["edges"],
        key=lambda r: (r["source"], r["target"], r["relation"], wire(r)))
    return wire(payload)


def expected_id(encoded):
    return "graph:" + hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:32]


def observe(graph, monkeypatch):
    expected = legacy_wire(graph)
    calls = []
    original = identity._canonical_json

    def counted(payload):
        encoded = original(payload)
        calls.append(("whole" if "nodes" in payload and "edges" in payload else "record", encoded))
        return encoded

    with monkeypatch.context() as mp:
        mp.setattr(identity, "_canonical_json", counted)
        actual = identity.graph_fingerprint(graph)
    assert actual == expected_id(expected)
    assert [encoded for kind, encoded in calls if kind == "whole"] == [expected]
    return sum(kind == "record" for kind, _ in calls), actual


@pytest.mark.parametrize("size", [0, 16, 64, 256])
def test_unique_primary_keys_do_not_encode_sort_records(size, monkeypatch,
                                                       record_testsuite_property):
    graph = SemanticGraph(
        nodes=[SemanticNode(str(i), "T", {"nested": ["é", i]}) for i in range(size)],
        edges=[SemanticEdge(str(i), str((i + 1) % size), r, {"i": i})
               for i in range(size) for r in ("A", "B")],
    )
    before = copy.deepcopy(graph.to_dict())
    calls, digest = observe(graph, monkeypatch)
    assert calls == 0
    assert graph.to_dict() == before
    record_testsuite_property("oi10_p6d_unique_" + str(size), json.dumps({
        "nodes": size, "edges": size * 2, "legacy_sort_record_encodings": size * 3,
        "actual_sort_record_encodings": calls, "whole_payload_encodings": 1,
        "exact_legacy_bytes": True, "fingerprint": digest,
    }, sort_keys=True))


@pytest.mark.parametrize("seed", [1, 7, 42, 2718])
def test_exact_tie_order_and_multiplicity(seed, monkeypatch, record_testsuite_property):
    # Raw construction deliberately covers duplicate identity records that
    # add_node would prohibit. The fingerprint's historic domain is wider.
    graph = SemanticGraph(
        nodes=[
            SemanticNode("é", "T", {"x": {"z": [1, -0.0], "a": True}}),
            SemanticNode("é", "T", {"x": {"z": [1, 0.0], "a": False}}),
            SemanticNode("é", "Other"), SemanticNode("a", "T"),
            SemanticNode("a", "T"), SemanticNode("z", "T"),
        ],
        edges=[
            SemanticEdge("é", "a", "R", {"value": "β"}, {"line": 2}),
            SemanticEdge("é", "a", "R", {"value": "α"}, {"line": 1}),
            SemanticEdge("é", "a", "R", {"value": "α"}, {"line": 1}),
            SemanticEdge("é", "a", "S"), SemanticEdge("a", "a", "R"),
            SemanticEdge("a", "z", "R", {"n": None}),
        ],
    )
    expected = expected_id(legacy_wire(graph))
    rnd = random.Random(seed)
    rnd.shuffle(graph.nodes)
    rnd.shuffle(graph.edges)
    before = copy.deepcopy(graph.to_dict())
    calls, digest = observe(graph, monkeypatch)
    n = Counter((r.node_id, r.entity_type) for r in graph.nodes)
    e = Counter((r.source_id, r.target_id, r.relation_type) for r in graph.edges)
    tied = sum(v for v in [*n.values(), *e.values()] if v > 1)
    assert calls == tied == 7
    assert digest == expected and graph.to_dict() == before
    record_testsuite_property("oi10_p6d_ties_" + str(seed), json.dumps({
        "tied_records": tied, "actual_sort_record_encodings": calls,
        "legacy_sort_record_encodings": 12, "exact_legacy_bytes": True,
        "fingerprint": digest,
    }, sort_keys=True))


def fixture():
    return SemanticGraph(
        nodes=[SemanticNode("a", "T", {"values": [1, {"key": "old"}]}),
               SemanticNode("b", "T")],
        edges=[SemanticEdge("a", "b", "R", metadata={"lines": [1, 2]})],
    )


@pytest.mark.parametrize("mutation", ["nested_node", "nested_edge", "replace_node", "endpoint"])
def test_mutations_are_observed_without_a_cache(mutation):
    g = fixture()
    before = identity.graph_fingerprint(g)
    assert before == expected_id(legacy_wire(g))
    if mutation == "nested_node":
        g.nodes[0].attributes["values"][1]["key"] = "new"
    elif mutation == "nested_edge":
        g.edges[0].metadata["lines"].append(3)
    elif mutation == "replace_node":
        g.nodes[0] = SemanticNode("a", "T", {"different": 1})
    else:
        g.edges[0].target_id = "a"
    after = identity.graph_fingerprint(g)
    assert after != before and after == expected_id(legacy_wire(g))


@pytest.mark.parametrize("backend", ["reference", "networkx"])
@pytest.mark.parametrize("target", ["caller", "owned"])
def test_analysis_guard_still_refuses_mutation(backend, target):
    graph = fixture()
    engine = GraphAnalysisEngine(graph, traversal_backend=backend)
    try:
        witness = graph if target == "caller" else engine.graph
        witness.nodes[0].attributes["values"][1]["key"] = "mutated"
        query = GraphQuery("p6d-refusal", QueryType.STRUCTURAL, ("a",),
                           {"direction": "outgoing", "max_depth": 1})
        expected = "canonical_graph_changed" if target == "caller" else "canonical_snapshot_changed"
        with pytest.raises(RuntimeError, match=expected + ":before_analysis"):
            engine.execute(query)
    finally:
        engine.close()


@pytest.mark.parametrize("invalid", ["set", "mixed_keys", "cycle"])
def test_unsupported_json_still_refused(invalid):
    graph = fixture()
    if invalid == "set":
        graph.nodes[0].attributes["bad"] = {1, 2}
    elif invalid == "mixed_keys":
        graph.nodes[0].attributes["bad"] = {1: "x", "2": "y"}
    else:
        graph.nodes[0].attributes["bad"] = graph.nodes[0].attributes
    with pytest.raises((TypeError, ValueError)) as old:
        legacy_wire(graph)
    with pytest.raises(type(old.value)):
        identity.graph_fingerprint(graph)


def test_nonstring_identity_uses_legacy_ordering(monkeypatch):
    # Deliberately malformed but JSON-serializable direct dataclass input.
    graph = SemanticGraph(nodes=[SemanticNode(2, "T"), SemanticNode(1, "T")])
    calls, _ = observe(graph, monkeypatch)
    assert calls == 2
