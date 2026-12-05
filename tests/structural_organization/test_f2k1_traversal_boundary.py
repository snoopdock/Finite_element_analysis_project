"""F2k.1: source-bound characterization of the actual shared walk.
These are finite observations, not an independent BFS proof or execution attestation.
"""
import ast
import hashlib
import importlib
import json
import pickle
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "audit_engine.semantic_audit.graph."
walk = importlib.import_module(PREFIX + "analysis.traversal")
model = importlib.import_module("graph_engine.model.semantic_graph")
queries = importlib.import_module(PREFIX + "queries")
service_module = importlib.import_module(PREFIX + "service")
nx_module = importlib.import_module(PREFIX + "backend.networkx_traversal")
adapter_module = importlib.import_module(PREFIX + "backend.adapter_traversal")

SOURCE_BLOBS = {
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "76b32561681fbc2d65ede06e3d9a3fab984bda7c",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "7abf3a93e397db94ec80ad1024cc28c38566d85a",
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "4d790feecd44f45d0b12141c02723b4bf030a75d",
    "graph_engine/contracts/selector_preparation.py": "b5235b6a841a3d42788f050227b282c88dc8a481",
    "graph_engine/contracts/traversal.py": "717b062a1f8153a558e86ab1f2378c26610a0bdd",
    "graph_engine/model/semantic_graph.py": "b174b838bec42b8a34f721afc0b52ee8824dd975",
}


def graph(edges):
    g = model.SemanticGraph()
    for node in ("a", "b", "c", "d"):
        g.add_node(model.SemanticNode(node, "module"))
    for source, target, relation in edges:
        g.add_edge(model.SemanticEdge(source, target, relation))
    return g


def emit(record, key, payload):
    record("f2k1_" + key, json.dumps(payload, sort_keys=True))


def steps(result):
    return [(s.source_id, s.target_id, s.traversed_from, s.traversed_to, s.depth)
            for s in result.steps]


def test_source_pins_and_shared_native_loop(record_testsuite_property):
    for path, digest in SOURCE_BLOBS.items():
        raw = (ROOT / path).read_bytes()
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == digest
        ast.parse(raw)
    for cls in (nx_module.NetworkXGraphTraversalEngine,
                adapter_module.NativeAdapterGraphTraversalEngine):
        assert cls.__bases__ == (walk.GraphTraversalEngine,)
        assert "_candidate_edges" in cls.__dict__ and "_build_adjacency" in cls.__dict__
        assert "walk" in cls.__dict__
    emit(record_testsuite_property, "source_blobs", SOURCE_BLOBS)


@pytest.mark.parametrize(("direction", "expected"), [
    ("outgoing", [("a", "a", "a", "a", 1), ("a", "b", "a", "b", 1)]),
    ("incoming", [("a", "a", "a", "a", 1), ("b", "a", "a", "b", 1)]),
    ("both", [("a", "a", "a", "a", 1), ("a", "b", "a", "b", 1),
              ("b", "a", "a", "b", 1)]),
])
def test_direction_occurrences_and_eligibility(direction, expected, record_testsuite_property):
    g = graph([("b", "a", "R"), ("a", "c", "X"), ("a", "b", "R"), ("a", "a", "R")])
    result = walk.GraphTraversalEngine(g).walk("a", direction=direction, relation_types=[" R "])
    assert steps(result) == expected
    assert result.visited_nodes == ("b",)
    assert result.examined_edges == len(expected) == len(result.evidence)
    assert result.hits[0].path == (result.steps[1],)
    assert not result.truncated
    emit(record_testsuite_property, "direction_" + direction, steps(result))


@pytest.mark.parametrize(("label", "options", "hits", "examined", "reason"), [
    ("depth_zero", {"max_depth": 0}, (), 0, None),
    ("step_prefix", {"max_steps": 1}, ("b",), 1, "max_traversal_steps"),
    ("step_exact", {"max_steps": 2}, ("b", "c"), 2, None),
    ("visited_start", {"max_visited_nodes": 1}, (), 1, "max_visited_nodes"),
    ("visited_prefix", {"max_visited_nodes": 2}, ("b",), 2, "max_visited_nodes"),
    ("visited_exact", {"max_visited_nodes": 3}, ("b", "c"), 2, None),
    ("empty_selector", {"relation_types": [], "max_steps": 1, "max_visited_nodes": 1},
     (), 0, None),
])
def test_exact_budget_boundaries(label, options, hits, examined, reason, record_testsuite_property):
    result = walk.GraphTraversalEngine(graph([("a", "c", "R"), ("a", "b", "R")])).walk("a", **options)
    assert result.visited_nodes == hits
    assert result.examined_edges == len(result.steps) == len(result.evidence) == examined
    assert result.truncated is (reason is not None)
    assert result.stop_reason == reason
    assert tuple(s.traversed_to for s in result.steps) == ("b", "c")[:examined]
    assert all(h.path == (result.steps[i],) for i, h in enumerate(result.hits))
    emit(record_testsuite_property, "budget_" + label,
         {"hits": hits, "steps": steps(result), "reason": reason})


def test_parallel_payload_identity_is_not_occurrence_identity(record_testsuite_property):
    g = graph([("a", "b", "R")] * 3)
    g.edges[2].attributes["variant"] = 1
    first = walk.GraphTraversalEngine(g).walk("a")
    g.edges.reverse()
    second = walk.GraphTraversalEngine(g).walk("a")
    assert first.graph_fingerprint == second.graph_fingerprint
    assert first.examined_edges == second.examined_edges == 3
    assert len(first.evidence) == len(second.evidence) == 2
    assert first.steps[0] == first.steps[1]
    assert first.steps[2] != first.steps[0]
    assert second.steps == first.steps[::-1]
    assert first.hits[0].path != second.hits[0].path
    assert first.evidence == second.evidence
    emit(record_testsuite_property, "parallel_tie",
         {"original": [s.to_dict() for s in first.steps],
          "reordered": [s.to_dict() for s in second.steps],
          "graph": first.graph_fingerprint})


def test_discovery_order_is_not_sorted_hit_order(record_testsuite_property):
    g = graph([("a", "c", "R"), ("a", "b", "R"), ("b", "d", "R"),
               ("c", "a", "R"), ("c", "d", "R")])
    result = walk.GraphTraversalEngine(g).walk("a", max_depth=None)
    assert result.visited_nodes == ("b", "c", "d")
    assert [s.traversed_from for s in result.steps] == ["a", "a", "b", "c", "c"]
    assert result.hits[-1].path == (result.steps[0], result.steps[2])
    # At equal depth, discovery can differ from presentation ordering.
    g = graph([("a", "b", "R"), ("a", "c", "R"), ("b", "d", "R"),
               ("c", "d", "R")])
    g.add_node(model.SemanticNode("e", "module"))
    g.edges[2].target_id = "e"
    result = walk.GraphTraversalEngine(g).walk("a", max_depth=2)
    assert [s.traversed_to for s in result.steps] == ["b", "c", "e", "d"]
    assert result.visited_nodes == ("b", "c", "d", "e")
    assert result.hits[2].path == (result.steps[1], result.steps[3])
    emit(record_testsuite_property, "discovery_vs_hits",
         {"steps": steps(result), "hits": result.visited_nodes})


def test_evidence_failure_precedes_visited_limit(monkeypatch, record_testsuite_property):
    class Marker(RuntimeError):
        pass
    seen = []
    def fail(cls, edge):
        seen.append((edge.source_id, edge.target_id))
        raise Marker("evidence failure")
    monkeypatch.setattr(walk.EvidenceRecord, "from_edge", classmethod(fail))
    engine = walk.GraphTraversalEngine(graph([("a", "b", "R")]))
    with pytest.raises(Marker, match="evidence failure"):
        engine.walk("a", max_visited_nodes=1)
    assert seen == [("a", "b")]
    emit(record_testsuite_property, "fault_precedence", seen)


def native(backend, g):
    if backend == "networkx":
        return nx_module.NetworkXGraphTraversalEngine(g)
    return adapter_module.NativeAdapterGraphTraversalEngine(g, backend)


@pytest.mark.parametrize("backend", ["networkx", "scipy"])
def test_native_retrieval_exceeds_examination(backend, monkeypatch, record_testsuite_property):
    engine = native(backend, graph([("a", "b", "R"), ("a", "c", "X"), ("a", "d", "R")]))
    actual = engine.adapter.iter_adjacent_edge_occurrences
    events = []
    def observe(node, direction):
        records = list(actual(node, direction))
        events.append((node, sorted(r.occurrence_id for r in records)))
        return records
    monkeypatch.setattr(engine.adapter, "iter_adjacent_edge_occurrences", observe)
    before = engine.native_execution_counter_snapshot()
    result = engine.walk("a", relation_types=["R"], max_steps=1)
    after = engine.native_execution_counter_snapshot()
    delta = {key: after[key] - before[key] for key in before}
    assert events == [("a", [0, 1, 2])]
    assert result.examined_edges == len(result.steps) == 1
    assert result.visited_nodes == ("b",)
    assert result.stop_reason == "max_traversal_steps"
    assert delta["native_adjacency_lookups"] == 1
    assert delta["native_edge_occurrences_read"] == 3
    assert delta["queries_attempted"] == delta["queries_succeeded"] == delta["parity_verified_queries"] == 1
    assert delta["queries_failed"] == delta["parity_failures"] == 0
    emit(record_testsuite_property, "native_" + backend, {"retrievals": events, "delta": delta, "steps": steps(result)})


@pytest.mark.parametrize("backend", ["networkx", "scipy"])
def test_native_duplicate_occurrence_refused_before_examination(backend, monkeypatch, record_testsuite_property):
    engine = native(backend, graph([("a", "b", "R")]))
    actual = engine.adapter.iter_adjacent_edge_occurrences
    seen = []
    def duplicate(node, direction):
        rows = list(actual(node, direction))
        seen.append(rows[0].occurrence_id)
        return rows + rows[:1]
    monkeypatch.setattr(engine.adapter, "iter_adjacent_edge_occurrences", duplicate)
    error = nx_module.BackendProjectionError if backend == "networkx" else adapter_module.NativeAdapterProjectionError
    before = engine.native_execution_counter_snapshot()
    with pytest.raises(error, match="occurrence.*duplicate"):
        engine.walk("a", relation_types=[])
    after = engine.native_execution_counter_snapshot()
    delta = {key: after[key] - before[key] for key in before}
    assert seen == [0]
    assert delta["queries_attempted"] == delta["queries_failed"] == 1
    assert delta["queries_succeeded"] == delta["parity_verified_queries"] == 0
    assert delta["native_edge_occurrences_read"] == 2
    emit(record_testsuite_property, "duplicate_" + backend, delta)


@pytest.mark.parametrize("kind", ["STRUCTURAL", "DEPENDENCY", "PATH", "IMPACT"])
def test_actual_service_analyzer_consumes_shared_walk(kind, monkeypatch, record_testsuite_property):
    service = service_module.SemanticGraphAnalysisService(
        graph([("a", "b", "IMPORTS"), ("b", "a", "IMPORTS")]))
    engine = service.engine.traversal_engine
    qtype = getattr(queries.QueryType, kind)
    assert service.engine._analyzers[qtype].traversal is engine
    actual = engine.walk
    calls = []
    def reached(*args, **kwargs):
        result = actual(*args, **kwargs)
        calls.append((args, kwargs, result))
        return result
    monkeypatch.setattr(engine, "walk", reached)
    constraints = {"target_entity": "b"} if kind == "PATH" else {}
    report = service.analyze(queries.GraphQuery("f2k1-" + kind, qtype, ("a",), constraints))
    assert len(calls) == (2 if kind == "IMPACT" else 1)
    assert all(r.start_node == "a" for _, _, r in calls)
    assert report.graph_fingerprint == calls[0][2].graph_fingerprint
    assert report.analysis_type.value == kind.lower()
    assert report.evidence
    if kind == "PATH":
        assert report.discovered_entities == ("b",)
        assert report.metadata["path_length"] == 1
    assert service.memory.get(report.analysis_id) == report
    emit(record_testsuite_property, "service_" + kind.lower(),
         {"walk_count": len(calls), "status": report.status.value,
          "steps": [steps(r) for _, _, r in calls]})


def test_legacy_traversal_result_pickle_and_step_projection(record_testsuite_property):
    result = walk.GraphTraversalEngine(graph([("a", "b", "R")])).walk("a")
    for protocol in (0, 4, pickle.HIGHEST_PROTOCOL):
        restored = pickle.loads(pickle.dumps(result, protocol=protocol))
        assert type(restored) is walk.TraversalResult and restored == result
        assert type(restored.steps[0]) is walk.TraversalStep
        assert type(restored.hits[0]) is walk.TraversalHit
    assert result.hits[0].to_dict()["path"] == [result.steps[0].to_dict()]
    emit(record_testsuite_property, "legacy_pickle", result.hits[0].to_dict())
