"""F2j.1: characterize the reached legacy SCC computation, not a second algorithm.

Trace only the exact existing method in a bounded test fixture. This is
in-process observation, not an independent execution attestation.
"""
from copy import deepcopy
import hashlib
import importlib
import json
import ast
from functools import lru_cache
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "audit_engine.semantic_audit.graph."
impact_module = importlib.import_module(PREFIX + "analysis.impact")
model = importlib.import_module("graph_engine.model.semantic_graph")
service_module = importlib.import_module(PREFIX + "service")
queries = importlib.import_module(PREFIX + "queries")
OLD_IMPACT_BLOB = "b75f2185d1f8776be644c8a6d84d54f166d80ef7"
CURRENT_IMPACT_BLOB = "9a82c241e4dbfa12cd0b06159079e65dbe15cda6"
LEAF_BLOB = "20cba3839d4555f589523febc86adc9eb715e609"
LEAF_PATH = "graph_engine/algorithms/strong_components.py"
CALLER_PATH = "audit_engine/semantic_audit/graph/analysis/impact.py"
IMPORT = "from graph_engine.algorithms.strong_components import strongly_connected_components\n\n"
CALL = "        components = strongly_connected_components(nodes, relevant)\n\n"


def blob_id(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


@lru_cache(maxsize=1)
def inverse_source():
    caller = (ROOT / CALLER_PATH).read_bytes()
    leaf = (ROOT / LEAF_PATH).read_bytes()
    assert blob_id(caller) == CURRENT_IMPACT_BLOB
    assert blob_id(leaf) == LEAF_BLOB
    start = leaf.index(b"    adjacency: dict[str, set[str]]")
    end = leaf.index(b"    return components\n", start)
    block = b"".join(b"    " + line if line.strip() else line
                     for line in leaf[start:end].splitlines(keepends=True))
    block = block.replace(b"for edge in edges:", b"for edge in relevant:", 1)
    assert caller.count(CALL.encode()) == caller.count(IMPORT.encode()) == 1
    original = caller.replace(IMPORT.encode(), b"", 1).replace(CALL.encode(), block, 1)
    assert blob_id(original) == OLD_IMPACT_BLOB
    return original


@lru_cache(maxsize=1)
def original_method():
    source = inverse_source()
    tree = ast.parse(source)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "ImpactAnalyzer")
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "_dependency_cycles")
    local = {}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "<f2j4-inverse>", "exec"),
         vars(impact_module), local)
    return local[fn.name]


PINS = {
    "audit_engine/semantic_audit/graph/analysis/impact.py": "9a82c241e4dbfa12cd0b06159079e65dbe15cda6",
    LEAF_PATH: LEAF_BLOB,
    "audit_engine/semantic_audit/graph/analysis/engine.py": "ffd87a826eb67fe40f6a9a25d2b501410bc38511",
    "audit_engine/semantic_audit/graph/service.py": "835eb3eaebe64135cc2bd3d9938598241e4e8b33",
    "tests/semantic_graph/test_e86_change_set_impact.py": "2b9a657a9bbd3d1f0719399a29c4a84ba2e4a83f",
    "audit_engine/semantic_audit/evolution/topology.py": "064e2aa656ed6ce907693c34eff3995e1bfcd2e4",
    "graph_engine/model/semantic_graph.py": "b174b838bec42b8a34f721afc0b52ee8824dd975",
}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True)


def emit(record_testsuite_property, label, value):
    record_testsuite_property("f2j1_" + label, json.dumps(
        value, ensure_ascii=True, sort_keys=True, allow_nan=False))


def test_source_and_literal_consumer_ledger(record_testsuite_property):
    import test_f2b6_cumulative_extraction_gate as inverse
    current_pins = dict(PINS)
    assert PINS[inverse.R4_2A_ENGINE_PATH] == inverse.R4_2A_HISTORICAL_ENGINE_BLOB
    # The intermediate R4.2a pin remains immutable; verify both inverses below.
    current_pins[inverse.R4_2A_ENGINE_PATH] = inverse.P6F4B_ENGINE_BLOB
    for path, oid in current_pins.items():
        raw = (ROOT / path).read_bytes()
        assert blob_id(raw) == oid
        assert git("rev-parse", "HEAD:" + path).strip() == oid
        if path == inverse.R4_2A_ENGINE_PATH:
            intermediate = inverse.p6f4b_inverse_engine(raw)
            assert blob_id(intermediate) == inverse.R4_2A_CURRENT_ENGINE_BLOB
            assert blob_id(inverse.r4_2a_inverse_engine(intermediate)) == PINS[path]
    # Screen committed Python text at the tested SHA, including tests and
    # tools. This is not resolution of dynamic calls or opaque consumers.
    output = git("grep", "-n", "-E",
                 "_dependency_cycles|MAX_CYCLE_NODES|MAX_CYCLE_SCAN_EDGES|CYCLE_RELATIONS|cycle_scan_edge_count|dependency_cycles",
                 "HEAD", "--", "*.py")
    ledger = {}
    for line in output.splitlines():
        treeish, path, number, _ = line.split(":", 3)
        assert treeish == "HEAD"
        ledger.setdefault(path, []).append(int(number))
    assert blob_id(inverse_source()) == OLD_IMPACT_BLOB
    assert 228 in ledger["audit_engine/semantic_audit/graph/analysis/impact.py"]
    assert "tests/semantic_graph/test_e86_change_set_impact.py" in ledger
    emit(record_testsuite_property, "source_ledger", {
        "commit": git("rev-parse", "HEAD").strip(), "pins": current_pins,
        "historical_pins": PINS, "engine_inverse_verified": True,
        "literal_python_signals": ledger,
        "scope": "tracked Python literal signals, not resolved call graph",
    })


def graph(nodes, edges):
    result = model.SemanticGraph()
    for name in nodes:
        result.add_node(model.SemanticNode(name, "PythonModule", {"path": name + ".py"}))
    for edge in edges:
        result.add_edge(model.SemanticEdge(*edge))
    return result


def observe(method, scope):
    # Capture locals on return, including acyclic singleton components that
    # the public cycle report omits. No second SCC implementation and no
    # mutation of the actual algorithm or its inputs.
    code = method.__func__.__code__
    captures = []

    def trace(frame, event, arg):
        if event == "call" and frame.f_code is code:
            frame.f_trace_lines = False
            return trace
        if frame.f_code is code and event == "return":
            local = frame.f_locals
            captures.append({
                "components": deepcopy(local.get("components")),
                "relevant_count": len(local["relevant"]) if "relevant" in local else None,
                "scanned_count": len(local["scanned_edges"]) if "scanned_edges" in local else None,
            })
        return None if frame.f_code is not code else trace

    previous = sys.gettrace()
    try:
        sys.settrace(trace)
        result = method(scope)
    finally:
        sys.settrace(previous)
    assert len(captures) == 1
    return result, captures[0]


def partition(capture):
    return sorted(tuple(c) for c in capture["components"] or [])


@pytest.mark.parametrize("name,nodes,edges,scope,expected,cycles,relevant", [
    ("empty", [], [], [], [], [], None),
    ("isolates", ["a", "b"], [], ["a", "b"], [("a",), ("b",)], [], 0),
    ("chain", ["a", "b", "c"], [("a", "b", "IMPORTS"), ("b", "c", "DEPENDS_ON")],
     ["a", "b", "c"], [("a",), ("b",), ("c",)], [], 2),
    ("bridged_components", ["a", "b", "c", "d", "e"],
     [("a", "b", "IMPORTS"), ("b", "a", "DEPENDS_ON"), ("b", "c", "IMPORTS"),
      ("c", "d", "IMPORTS"), ("d", "c", "IMPORTS")],
     ["a", "b", "c", "d", "e"], [("a", "b"), ("c", "d"), ("e",)],
     [("a", "b"), ("c", "d")], 5),
    ("self_loop", ["a", "b"], [("a", "a", "DEPENDS_ON")],
     ["a", "b"], [("a",), ("b",)], [("a",)], 1),
    ("induced_typed_scope", ["a", "b", "outside"],
     [("a", "b", "IMPORTS"), ("b", "a", "CALLS"),
      ("b", "outside", "IMPORTS"), ("outside", "a", "IMPORTS")],
     ["a", "b"], [("a",), ("b",)], [], 1),
])
def test_actual_partition_and_cycle_reporting(name, nodes, edges, scope, expected,
                                              cycles, relevant, record_testsuite_property):
    g = graph(nodes, edges)
    before = deepcopy(g.to_dict())
    analyzer = impact_module.ImpactAnalyzer(g)
    result, capture = observe(analyzer._dependency_cycles, set(scope))
    rows, status, evidence, observations, scanned = result
    assert status == "complete"
    assert partition(capture) == expected
    assert sorted(tuple(row["node_ids"]) for row in rows) == cycles
    assert capture["relevant_count"] == relevant
    assert scanned == (len(edges) if scope else 0)
    assert g.to_dict() == before
    assert all(row["interpretation"] == "observed_structural_dependency_cycle" for row in rows)
    if not cycles:
        assert evidence == observations == ()
    emit(record_testsuite_property, "partition_" + name, {
        **capture, "status": status, "scanned": scanned, "cycles": rows,
        "evidence_ids": [e.evidence_id for e in evidence],
    })


@pytest.mark.parametrize("name,scope,node_cap,edge_cap,status,scanned", [
    ("node_precedes_edge", {"a", "b"}, 1, 0, "incomplete_node_limit", 0),
    ("empty_precedes_edge", set(), 2, 0, "complete", 0),
    ("global_edge_cap", {"a", "b"}, 2, 2, "incomplete_edge_limit", 0),
    ("inclusive_caps", {"a", "b"}, 2, 3, "complete", 3),
])
def test_admission_precedes_scan(name, scope, node_cap, edge_cap, status, scanned,
                                monkeypatch, record_testsuite_property):
    g = graph(["a", "b", "x"], [
        ("a", "b", "IMPORTS"), ("x", "x", "CALLS"), ("b", "x", "IMPORTS")])
    analyzer = impact_module.ImpactAnalyzer(g)
    monkeypatch.setattr(analyzer, "MAX_CYCLE_NODES", node_cap)
    monkeypatch.setattr(analyzer, "MAX_CYCLE_SCAN_EDGES", edge_cap)
    original = impact_module.edge_fingerprint
    fingerprints = []

    def count(edge):
        fingerprints.append((edge.source_id, edge.target_id, edge.relation_type))
        return original(edge)

    monkeypatch.setattr(impact_module, "edge_fingerprint", count)
    result, capture = observe(analyzer._dependency_cycles, scope)
    assert result == ([], status, (), (), scanned)
    assert len(fingerprints) == scanned
    assert capture["scanned_count"] == (scanned if scanned else None)
    if not scanned:
        assert capture["components"] is None
    else:
        assert partition(capture) == [("a",), ("b",)]
        assert capture["relevant_count"] == 1
    emit(record_testsuite_property, "admission_" + name, {
        **capture, "status": status, "scan_count": scanned, "fingerprint_calls": fingerprints,
    })


def test_parallel_occurrences_and_legacy_evidence_identity(record_testsuite_property):
    g = graph(["a", "b", "x"], [
        ("a", "b", "IMPORTS", {"tag": 1}, {}),
        ("a", "b", "IMPORTS", {"tag": 1}, {}),
        ("a", "b", "IMPORTS", {"tag": 2}, {}),
        ("b", "a", "DEPENDS_ON"), ("x", "x", "CALLS"),
    ])
    result, capture = observe(impact_module.ImpactAnalyzer(g)._dependency_cycles, {"a", "b"})
    rows, status, evidence, observations, scanned = result
    assert status == "complete" and scanned == 5
    assert partition(capture) == [("a", "b")] and capture["relevant_count"] == 4
    ids = sorted(impact_module.edge_fingerprint(e) for e in g.edges[:4])
    assert len(ids) == 4 and len(set(ids)) == 3
    assert len(rows) == 1 and rows[0]["edge_count"] == 4
    assert rows[0]["evidence_ids"] == sorted(set(ids))
    assert [e.evidence_id for e in evidence] == sorted(set(ids))
    assert len(observations) == 3
    assert all(o.metadata == {"impact_role": "dependency_cycle", "cycle_node_ids": ["a", "b"]}
               for o in observations)
    payload = {"node_ids": ["a", "b"], "relations": ["DEPENDS_ON", "IMPORTS"],
               "edge_evidence_ids": ids}
    expected = "dependency-cycle:" + hashlib.sha256(json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:24]
    assert rows[0]["cycle_id"] == expected
    emit(record_testsuite_property, "parallel_identity", {
        "cycle": rows[0], "occurrence_count": len(ids), "evidence_count": len(evidence),
        "observation_count": len(observations), "ordered_preimage_ids": ids,
    })


def test_deterministic_partition_and_full_report_under_reordering(record_testsuite_property):
    nodes = ["a", "b", "c"]
    edges = [("a", "b", "IMPORTS"), ("b", "a", "IMPORTS"),
             ("a", "a", "DEPENDS_ON"), ("a", "b", "IMPORTS"), ("b", "c", "IMPORTS")]
    first, a = observe(impact_module.ImpactAnalyzer(graph(nodes, edges))._dependency_cycles, set(nodes))
    second, b = observe(impact_module.ImpactAnalyzer(graph(nodes[::-1], edges[::-1]))._dependency_cycles, set(nodes))
    assert a == b and first == second
    assert partition(a) == [("a", "b"), ("c",)]
    emit(record_testsuite_property, "reordering", {"partition": a, "cycles": first[0]})


@pytest.mark.parametrize("backend", ["reference", "networkx"])
def test_public_impact_reaches_canonical_scc(backend, monkeypatch, record_testsuite_property):
    g = graph(["a", "b"], [("a", "b", "IMPORTS"), ("b", "a", "DEPENDS_ON")])
    service = service_module.SemanticGraphAnalysisService(g, traversal_backend=backend)
    query = queries.GraphQuery("f2j1-public", queries.QueryType.IMPACT, ("a",),
                               {"max_depth": 3, "max_visited_nodes": 100, "max_traversal_steps": 200})
    analyzer = service.engine._analyzers[queries.QueryType.IMPACT]
    actual = analyzer._dependency_cycles
    seen = []

    def reached(scope):
        result, captured = observe(actual, scope)
        seen.append((set(scope), result, captured))
        return result

    monkeypatch.setattr(analyzer, "_dependency_cycles", reached)
    report = service.analyze(query)
    assert len(seen) == 1
    scope, result, captured = seen[0]
    assert scope == {"a", "b"}
    assert partition(captured) == [("a", "b")]
    assert report.metadata["dependency_cycles"] == result[0]
    assert report.metadata["cycle_analysis_status"] == "complete"
    assert report.metadata["cycle_scan_edge_count"] == 2
    assert {e.evidence_id for e in result[2]} <= {e.evidence_id for e in report.evidence}
    execution = report.metadata.get("backend_analysis_execution")
    if backend == "networkx":
        assert execution["native_adjacency_lookups"] > 0
        assert execution["canonical_cycle_scan"] == {
            "computation_backend": "python_canonical", "status": "complete", "edge_count": 2}
    else:
        assert execution is None
    emit(record_testsuite_property, "public_" + backend, {
        "scope": sorted(scope), "partition": captured, "cycle_rows": result[0],
        "execution": execution, "status": report.status.value,
    })


def test_iterative_deep_chain(record_testsuite_property):
    nodes = [f"n{i:04d}" for i in range(1101)]
    edges = [(a, b, "IMPORTS") for a, b in zip(nodes, nodes[1:])]
    result, captured = observe(
        impact_module.ImpactAnalyzer(graph(nodes, edges))._dependency_cycles, set(nodes))
    assert result == ([], "complete", (), (), 1100)
    assert partition(captured) == [(n,) for n in nodes]
    emit(record_testsuite_property, "deep_chain", {
        "nodes": len(nodes), "components": len(captured["components"]),
        "scanned": result[-1], "relevant": captured["relevant_count"],
        "recursion_limit": sys.getrecursionlimit(),
    })
