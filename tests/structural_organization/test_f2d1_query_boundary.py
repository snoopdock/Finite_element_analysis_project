"""F2d.1: investigate query consumers and actual admission/computation boundaries.

No new contract, runtime fix, or relocation. Legacy observations are not
normative endorsements. Compare literal finite expected calls to real walks.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path
import re

import pytest

from tools.scan_f1_compatibility import git, scan
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.queries import (
    GraphQuery, QueryType, GraphQueryValidationError, validate_query,
)
from audit_engine.semantic_audit.graph.analysis import GraphTraversalError, AnalysisStatus

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "audit_engine.semantic_audit.graph.queries"
SYMBOLS = ("GraphQuery", "QueryType", "GraphQueryValidationError", "validate_query")
EXPECTED_RUNTIME = set(["audit_engine/semantic_audit/ae01/pipeline.py","audit_engine/semantic_audit/ae09/investigate.py","audit_engine/semantic_audit/ae10/science.py","audit_engine/semantic_audit/ae11/numerics.py","audit_engine/semantic_audit/ae12/analyze.py","audit_engine/semantic_audit/ae32b/evidence_tools.py","audit_engine/semantic_audit/evolution/replay.py","audit_engine/semantic_audit/graph/analysis/dependency.py","audit_engine/semantic_audit/graph/analysis/engine.py","audit_engine/semantic_audit/graph/analysis/impact.py","audit_engine/semantic_audit/graph/analysis/path.py","audit_engine/semantic_audit/graph/analysis/structural.py","audit_engine/semantic_audit/graph/queries/__init__.py","audit_engine/semantic_audit/graph/queries/validation.py","audit_engine/semantic_audit/graph/service.py"])
EXPECTED_TOOLS = set(["tools/gb02_backend_traversal_smoke.py","tools/validate_semantic_adaptive_orchestration.py","tools/validate_semantic_audit_orchestration.py","tools/validate_semantic_domain_verification.py","tools/validate_semantic_external_solver.py","tools/validate_semantic_graph_analysis.py","tools/validate_semantic_graph_evolution.py","tools/validate_semantic_high_assurance_verification.py","tools/validate_semantic_incremental_reverification.py","tools/validate_semantic_proof_carrying_unsat.py","tools/validate_semantic_reverification_execution.py","tools/validate_semantic_reverification_orchestration_integration.py","tools/validate_semantic_solver_witness.py","tools/validate_semantic_verification.py"])
ANCHORS = {PREFIX, PREFIX + ".models", PREFIX + ".validation",
           "graph_engine.queries", "graph_engine.queries.models", "graph_engine.queries.validation"}


def test_query_intent_and_admission_consumer_census(record_testsuite_property):
    token = re.compile(r"\b(?:" + "|".join(SYMBOLS) + r")\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./]queries|graph_engine[./]queries", re.ASCII)
    report = scan(ROOT, symbols=SYMBOLS, anchors=ANCHORS, token=token, dotted=dotted,
                  all_regular=True, schema="ae46/f2d1-query-boundary-census/v1")
    rows = report["rows"]
    assert report["commit"] == git(ROOT, "rev-parse", "HEAD").decode().strip()
    assert len(rows) == 2528
    assert all(r["status"] in {"scanned", "excluded_opaque_format"} for r in rows)
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative") for r in rows)
    assert sum(r["status"] == "excluded_opaque_format" for r in rows) == 13
    direct = {r["path"]: r["target_imports"] for r in rows if r.get("target_imports")}
    assert {p for p in direct if not p.startswith("tests/")} == EXPECTED_RUNTIME | EXPECTED_TOOLS
    definitions = {(r["path"], d["name"]) for r in rows for d in r.get("symbol_definitions", [])
                   if not r["path"].startswith("tests/")}
    assert definitions == {
        (PREFIX.replace(".", "/") + "/models.py", "GraphQuery"),
        (PREFIX.replace(".", "/") + "/models.py", "QueryType"),
        (PREFIX.replace(".", "/") + "/validation.py", "GraphQueryValidationError"),
        (PREFIX.replace(".", "/") + "/validation.py", "validate_query"),
    }
    # Record every direct import and all text/dynamic/opaque candidate paths,
    # including embedded scripts and generated reports. No call-graph claim.
    candidates = [{k: r[k] for k in ("path", "blob", "status", "target_imports",
                                      "symbol_lines", "dotted_lines", "dynamic_calls",
                                      "raw_ascii_signals", "symbol_definitions") if k in r}
                  for r in rows if r.get("symbol_lines") or r.get("dotted_lines")
                  or r.get("target_imports") or r.get("raw_ascii_signals", {}).get("symbol_lines")
                  or r.get("raw_ascii_signals", {}).get("dotted_lines")]
    record_testsuite_property("f2d1_query_consumer_census", json.dumps({
        "commit": report["commit"], "tree": report["tree"], "entry_count": len(rows),
        "statuses": report["statuses"], "ast_statuses": report["ast_statuses"],
        "direct_imports": direct, "definitions": sorted(definitions),
        "candidates": candidates, "possible_python_dependents": report["possible_python_dependents"],
        "opaque_paths": [r["path"] for r in rows if r["status"] != "scanned"],
    }, sort_keys=True))


# An independent narrow AST screen of actual constructors, not a resolved
# dataflow analysis. Positional and keyword call forms are both supported.
def call_inventory(source):
    calls = []
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id != "GraphQuery":
            continue
        kw = {k.arg: k.value for k in node.keywords if k.arg is not None}
        kind = kw.get("query_type", node.args[1] if len(node.args) > 1 else None)
        constraints = kw.get("constraints", node.args[3] if len(node.args) > 3 else None)
        keys = (sorted(k.value for k in constraints.keys)
                if isinstance(constraints, ast.Dict) and all(isinstance(k, ast.Constant)
                                                              and isinstance(k.value, str) for k in constraints.keys)
                else None)
        calls.append({"line": node.lineno, "kind": ast.unparse(kind) if kind is not None else None,
                      "literal_constraint_keys": keys,
                      "constraints_expression": ast.unparse(constraints) if constraints is not None else None})
    return sorted(calls, key=lambda x: x["line"])


def test_constructor_inventory_controls():
    calls = call_inventory('GraphQuery("q", QueryType.PATH, ["a"], {"target_entity":"b"})\n'
                           'GraphQuery(query_id="q", query_type=kind, constraints=dynamic)\n'
                           'not_a_GraphQuery("q")\n'
                           'GraphQuery("q", kind, ["a"], {**dynamic})\n')
    assert [(c["kind"], c["literal_constraint_keys"]) for c in calls] == [
        ("QueryType.PATH", ["target_entity"]), ("kind", None), ("kind", None)]


def test_runtime_and_tool_constructor_inventory(record_testsuite_property):
    inventory = {p: call_inventory(git(ROOT, "show", "HEAD:" + p).decode("utf-8"))
                 for p in sorted(EXPECTED_RUNTIME | EXPECTED_TOOLS)}
    prefix = "audit_engine/semantic_audit/"
    for path in ("ae01/pipeline.py", "ae09/investigate.py", "ae12/analyze.py"):
        calls = inventory[prefix + path]
        assert len(calls) == 1 and calls[0]["kind"] == "QueryType.DEPENDENCY"
        assert calls[0]["literal_constraint_keys"] == ["max_depth", "relation_types"]
    for path in ("ae10/science.py", "ae11/numerics.py"):
        calls = inventory[prefix + path]
        assert len(calls) == 1 and calls[0]["kind"] == "QueryType.STRUCTURAL"
        assert calls[0]["literal_constraint_keys"] == ["direction", "relation_types"]
    calls = inventory[prefix + "ae32b/evidence_tools.py"]
    assert [c["kind"] for c in calls] == [
        "QueryType.DEPENDENCY", "QueryType.DEPENDENCY", "QueryType.DEPENDENCY",
        "QueryType.IMPACT", "QueryType.PATH", "QueryType.DEPENDENCY"]
    assert [c["literal_constraint_keys"] for c in calls if c["kind"] == "QueryType.IMPACT"] == [
        ["max_depth", "max_traversal_steps", "max_visited_nodes", "relation_types"]]
    replay = inventory[prefix + "evolution/replay.py"]
    assert len(replay) == 1 and replay[0]["kind"] == "query_type"
    assert replay[0]["constraints_expression"] == "dict(result.parameters)"
    assert replay[0]["literal_constraint_keys"] is None
    record_testsuite_property("f2d1_constructor_inventory", json.dumps(inventory, sort_keys=True))


def fixture():
    g = SemanticGraph()
    for node in ("a", "b", "c", "d"):
        g.add_node(SemanticNode(node, "Proposition"))
    for source, target, rel in (
        ("a", "b", "SUPPORTED_BY"), ("b", "c", "SUPPORTED_BY"), ("d", "a", "SUPPORTED_BY"),
    ):
        g.add_edge(SemanticEdge(source, target, rel))
    return g


def capture(service, monkeypatch):
    walker = service.engine.traversal_engine
    actual = walker.walk
    calls = []
    def spy(start, **kwargs):
        direction = kwargs.get("direction", "outgoing")
        relations = kwargs.get("relation_types")
        calls.append({
            "start": start, "direction": getattr(direction, "value", direction),
            "relations": list(relations) if relations is not None else None,
            "depth": kwargs.get("max_depth", 1),
            "visited": kwargs.get("max_visited_nodes"), "steps": kwargs.get("max_steps"),
        })
        return actual(start, **kwargs)
    monkeypatch.setattr(walker, "walk", spy)
    return calls


@pytest.mark.parametrize("kind,depth,visited,steps,target,expected", [
    ("structural", 1, None, None, None, ("b",)),
    ("dependency", 2, 8, 12, None, ("b", "c")),
    ("path", 2, 8, 12, "c", ("c",)),
])
def test_actual_walk_options_distinguish_intent_from_analyzer_policy(
    kind, depth, visited, steps, target, expected, monkeypatch, record_testsuite_property
):
    graph = fixture()
    service = SemanticGraphAnalysisService(graph)
    calls = capture(service, monkeypatch)
    constraints = {"direction": "outgoing", "relation_types": ["SUPPORTED_BY"],
                   "max_depth": 2, "max_visited_nodes": 8, "max_traversal_steps": 12,
                   "unknown_extension": "preserved-only-in-request"}
    if target is not None:
        constraints["target_entity"] = target
    query = GraphQuery("boundary", kind, ["a"], constraints)
    assert validate_query(query, graph) is None
    result = service.analyze(query)
    assert result.status is AnalysisStatus.COMPLETED and result.discovered_entities == expected
    assert calls == [{"start": "a", "direction": "outgoing", "relations": ["SUPPORTED_BY"],
                      "depth": depth, "visited": visited, "steps": steps}]
    assert query.constraints["unknown_extension"] == "preserved-only-in-request"
    assert "unknown_extension" not in result.parameters
    assert result.parameters["max_depth"] == depth
    assert result.parameters.get("max_visited_nodes") == visited
    assert result.parameters.get("max_traversal_steps") == steps
    record_testsuite_property("f2d1_walk_" + kind, json.dumps({
        "query": query.to_dict(), "walks": calls, "result_parameters": result.parameters,
        "status": result.status.value, "discoveries": list(result.discovered_entities),
    }, sort_keys=True))


def test_impact_policy_is_not_the_supplied_direction_or_ownership_filter(monkeypatch, record_testsuite_property):
    graph = fixture()
    service = SemanticGraphAnalysisService(graph)
    calls = capture(service, monkeypatch)
    q = GraphQuery("boundary", "impact", ["a"], {
        "direction": "outgoing", "relation_types": ["SUPPORTED_BY"], "max_depth": 2,
        "max_visited_nodes": 8, "max_traversal_steps": 12,
        "ownership_relation_types": ["SUPPORTED_BY"],
    })
    assert validate_query(q, graph) is None
    result = service.analyze(q)
    assert result.status is AnalysisStatus.COMPLETED and result.discovered_entities == ("d",)
    assert calls == [
        {"start": "a", "direction": "both",
         "relations": ["IMPLEMENTS", "IMPLEMENTED_BY", "DEFINES", "MEMBER_OF"],
         "depth": 1, "visited": 2, "steps": 3},
        {"start": "a", "direction": "incoming", "relations": ["SUPPORTED_BY"],
         "depth": 2, "visited": 8, "steps": 12},
    ]
    assert result.parameters["direction"] == "incoming"
    record_testsuite_property("f2d1_walk_impact", json.dumps({
        "query": q.to_dict(), "walks": calls, "result_parameters": result.parameters,
        "status": result.status.value, "discoveries": list(result.discovered_entities),
    }, sort_keys=True))


@pytest.mark.parametrize("kind,params,exception,match,walk_calls", [
    ("structural", {"direction": "sideways"}, ValueError, "Unsupported traversal direction", 0),
    ("dependency", {"max_depth": -1}, ValueError, "max_depth must be non-negative", 0),
    ("dependency", {"max_visited_nodes": True}, GraphTraversalError, "max_visited_nodes must be a positive integer", 1),
    ("path", {"target_entity": "b", "max_traversal_steps": 0}, GraphTraversalError,
     "max_steps must be a positive integer", 1),
    ("impact", {"max_depth": True}, ValueError, "max_depth must be an integer between 1 and 5", 0),
    ("impact", {"relation_types": []}, ValueError, "Impact analysis requires at least one relation type", 0),
])
def test_minimum_graph_validation_does_not_certify_analyzer_admission(
    kind, params, exception, match, walk_calls, monkeypatch
):
    graph = fixture()
    service = SemanticGraphAnalysisService(graph)
    calls = capture(service, monkeypatch)
    query = GraphQuery("invalid", kind, ["a"], params)
    assert validate_query(query, graph) is None
    with pytest.raises(exception, match=match) as caught:
        service.analyze(query)
    assert type(caught.value) is exception
    assert len(calls) == walk_calls and len(service.memory) == 0


def test_graph_relative_and_audit_policy_failures_precede_walk(monkeypatch):
    graph = SemanticGraph()
    sources = [f"n{i:02}" for i in range(26)]
    for node in sources:
        graph.add_node(SemanticNode(node, "Proposition"))
    service = SemanticGraphAnalysisService(graph)
    calls = capture(service, monkeypatch)
    for kind, ids, params, reason in (
        ("path", [sources[0]], {"target_entity": "missing"}, "PATH target is absent"),
        ("impact", sources + ["missing"], {}, "absent from the graph"),
        ("impact", sources, {}, "limited to 25 source entities"),
        ("impact", [sources[0]] * 2, {}, "must not contain duplicate"),
    ):
        q = GraphQuery("admission", kind, ids, params)
        assert q.source_entities == tuple(ids)  # representable is not admitted
        with pytest.raises(GraphQueryValidationError, match=reason):
            validate_query(q, graph)
        with pytest.raises(GraphQueryValidationError, match=reason):
            service.analyze(q)
    assert calls == [] and len(service.memory) == 0
