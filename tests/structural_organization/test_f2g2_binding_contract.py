"""F2g.2 measured import ledger and legacy binding counterexamples."""
import hashlib
import json
from pathlib import Path
import re
from unittest.mock import patch

import test_f2g1_analyzer_binding as prior
from tools.scan_f1_compatibility import scan

ROOT = Path(__file__).resolve().parents[2]
PREFIX = "audit_engine.semantic_audit.graph"
SYMBOLS = ("GraphAnalysisEngine", "SemanticGraphAnalysisService",
           "StructuralAnalyzer", "DependencyAnalyzer", "PathAnalyzer",
           "ImpactAnalyzer", "UnsupportedGraphQueryError")
ANCHORS = {PREFIX, PREFIX + ".service", PREFIX + ".analysis",
           *(PREFIX + ".analysis." + n for n in
             ("engine", "structural", "dependency", "path", "impact"))}
BASELINE = "fe199c2a05e37cf2364f44fc040746fdf3d246e7"
RESTORE = {
    "tests/structural_organization/test_f2d1_query_boundary.py": "80df6436a24207be3a0f61055a9c5fad1efb88b5",
    "tests/structural_organization/test_f2f1_witness_boundary.py": "12df44ff97a36a3cdc75a14527cf6ec55c7f76cc",
}
old = prior.old


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,
        separators=(",", ":"), ensure_ascii=True).encode("ascii")).hexdigest()


def test_measured_analyzer_import_ledger_and_patch_candidate_census(record_testsuite_property):
    token = re.compile(r"\b(?:" + "|".join(SYMBOLS) + r")\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./](?:service|analysis(?:[./](?:engine|structural|dependency|path|impact))?)\b", re.ASCII)
    binding = re.compile(r"\b(?:_analyzers|_create_traversal_engine|_assert_snapshot_unchanged|_analysis_execution_metadata|native_execution_counter_snapshot)\b", re.ASCII)
    patch_signals = re.compile(r"\b(?:monkeypatch|patch|setattr|patch\.object)\b", re.ASCII)
    report = scan(ROOT, symbols=SYMBOLS, anchors=ANCHORS, token=token,
                  dotted=dotted, extra_signals={"binding_lines": binding,
                      "patch_lines": patch_signals}, all_regular=True,
                  schema="ae46/f2g2-binding-census/v1")
    rows = report["rows"]
    assert len(rows) == report["entry_count"] == 2567
    assert report["statuses"] == {"excluded_opaque_format": 13, "scanned": 2554}
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative")
                   for r in rows)
    measured = []
    candidates = []
    for row in rows:
        path = row["path"]
        imports = sorted({i["module"] for i in row.get("imports", [])
                          if i["module"].startswith(PREFIX + ".")
                          and i["module"].split(".")[-1] in SYMBOLS})
        if imports:
            measured.append([path, RESTORE.get(path, row["blob"]), imports])
        raw = row.get("raw_ascii_signals", {})
        if any(row.get(k) or raw.get(k) for k in
               ("symbol_lines", "dotted_lines", "target_imports", "binding_lines")):
            candidates.append({k: row[k] for k in (
                "path", "blob", "status", "symbol_lines", "dotted_lines",
                "binding_lines", "patch_lines", "dynamic_calls",
                "target_imports", "raw_ascii_signals") if k in row})
    assert len(measured) == 62
    assert digest(measured) == "9dca7d48842dfd15766069aa244650c07c7386ab5fd24f9145857ec153fb29c9"
    assert {root: sum(r[0].startswith(root+"/") for r in measured)
            for root in ("audit_engine", "tests", "tools")} == {
                "audit_engine": 12, "tests": 36, "tools": 14}
    record_testsuite_property("f2g2_measured_binding_imports", json.dumps({
        "measured_commit": BASELINE, "current_commit": report["commit"],
        "entries": measured, "digest": digest(measured)}, sort_keys=True))
    record_testsuite_property("f2g2_binding_candidates", json.dumps({
        "commit": report["commit"], "tree": report["tree"],
        "statuses": report["statuses"], "candidates": candidates,
        "interpretation": "screening candidates, not resolved callers or patches"},
        sort_keys=True))


def test_wrong_operation_with_same_graph_query_id_and_source():
    engine = prior.engine_module.GraphAnalysisEngine(prior.graph())
    request = prior.query()
    foreign = prior.engine_module.GraphAnalysisEngine(prior.graph()).execute(
        prior.query("dependency"))
    assert foreign.query_id == request.query_id
    assert foreign.source_entities == request.source_entities
    assert foreign.analysis_type.value != request.query_type.value
    with patch.object(engine._analyzers[request.query_type], "analyze", return_value=foreign):
        published = engine.execute(request)
    assert published.analysis_type.value == "dependency"
    assert ((detached := engine.memory.get(published.analysis_id)) is not published and detached == published)


def test_wrong_source_with_same_operation_query_id_and_graph():
    engine = prior.engine_module.GraphAnalysisEngine(prior.graph())
    request = prior.query()
    foreign = prior.engine_module.GraphAnalysisEngine(prior.graph()).execute(
        prior.query(source="b"))
    assert foreign.query_id == request.query_id
    assert foreign.analysis_type.value == request.query_type.value
    with patch.object(engine._analyzers[request.query_type], "analyze", return_value=foreign):
        published = engine.execute(request)
    assert published.source_entities == ("b",)
    assert published.discovered_entities == ("c",)
    assert ((detached := engine.memory.get(published.analysis_id)) is not published and detached == published)


def test_nested_query_constraint_alias_can_change_admitted_operation():
    relations = ["IMPORTS"]
    request = prior.query(relation_types=relations)
    engine = prior.engine_module.GraphAnalysisEngine(prior.graph())
    baseline = prior.engine_module.GraphAnalysisEngine(prior.graph()).execute(
        prior.query(relation_types=["IMPORTS"]))
    assert baseline.discovered_entities == ("b",)
    analyzer = engine._analyzers[request.query_type]
    real = analyzer.analyze
    assert request.constraints["relation_types"] is relations

    def change(q):
        q.constraints["relation_types"].clear()
        return real(q)

    with patch.object(analyzer, "analyze", side_effect=change):
        result = engine.execute(request)
    assert relations == []
    assert result.status.value == "no_match"
    assert result.discovered_entities == ()
    assert ((detached := engine.memory.get(result.analysis_id)) is not result and detached == result)


def test_impact_projection_uses_canonical_source_order_not_raw_order():
    engine = prior.engine_module.GraphAnalysisEngine(prior.graph())
    request = old.QUERIES.GraphQuery("multi-binding", "impact", ["b", "a"])
    result = engine.execute(request)
    other = prior.engine_module.GraphAnalysisEngine(prior.graph()).execute(
        old.QUERIES.GraphQuery("multi-binding", "impact", ["a", "b"]))
    assert request.source_entities == ("b", "a")
    assert result.source_entities == ("a", "b")
    assert result.to_dict() == other.to_dict()


def test_legacy_constructor_lookup_and_persistent_instance_patch():
    module = prior.engine_module
    with patch.object(module, "StructuralAnalyzer", wraps=module.StructuralAnalyzer) as factory:
        engine = module.GraphAnalysisEngine(prior.graph())
        factory.assert_called_once_with(engine.graph, traversal_engine=engine.traversal_engine)
        route = old.QUERIES.QueryType.STRUCTURAL
        instance = engine._analyzers[route]
        with patch.object(instance, "analyze", wraps=instance.analyze) as call:
            assert engine.execute(prior.query(name="one")).discovered_entities == ("b",)
            assert engine.execute(prior.query(name="two")).discovered_entities == ("b",)
        assert call.call_count == 2
        assert factory.call_count == 1
        assert engine._analyzers[route] is instance
