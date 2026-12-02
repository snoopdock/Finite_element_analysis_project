"""F2a: branch-pinned static query/result/policy compatibility census."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess

from tools.scan_f1_compatibility import (
    candidate_closure, git, imports_from, scan, text_signals,
)

PREFIX = "audit_engine.semantic_audit.graph."
SYMBOLS = (
    "GraphQuery", "QueryType", "GraphQueryResult", "validate_query",
    "GraphQueryValidationError", "GraphAnalysisResult", "GraphAnalysisEngine",
    "SemanticGraphAnalysisService", "AnalysisArtifactSerializer",
    "EvidenceRecord", "VerificationStatus", "ImpactAnalyzer",
    "DependencyAnalyzer", "PathAnalyzer", "StructuralAnalyzer",
    "MAX_CHANGE_SOURCES",
)
ANCHORS = {
    PREFIX + suffix for suffix in (
        "queries", "queries.models", "queries.results", "queries.validation",
        "analysis", "analysis.engine", "analysis.results", "analysis.evidence",
        "analysis.serialization", "analysis.impact", "analysis.dependency",
        "analysis.path", "analysis.structural", "service",
    )
}
TOKEN = re.compile(r"\b(?:" + "|".join(map(re.escape, SYMBOLS)) + r")\b", re.ASCII)
DOTTED = re.compile(
    r"audit_engine[./]semantic_audit[./]graph[./](?:queries|analysis|service)"
    r"|graph_engine[./]queries|semantic_graph_analysis_schema\.json",
    re.ASCII,
)
EXTRA = {
    "projection_lines": re.compile(
        r"semantic_graph_analysis/v[12]|\bverification_summary\b|\bsemantic_context_fingerprint\b",
        re.ASCII,
    ),
    "policy_lines": re.compile(
        r"\b(?:changed_nodes|source_entities|relation_types|target_entity|MAX_CHANGE_SOURCES)\b",
        re.ASCII,
    ),
    "selector_lines": re.compile(
        r"test_(?:g3_models|query_validation|analysis_(?:engine_service|identity|serialization)"
        r"|dependency_analysis|path_analysis|e86_change_set_impact|ge03_impact_analysis)"
        r"\.py|GE-03\.yaml|impact_schema\.json|validate_semantic_graph_analysis\.py",
        re.ASCII,
    ),
}
OPTIONS = dict(symbols=SYMBOLS, anchors=ANCHORS, token=TOKEN, dotted=DOTTED,
               extra_signals=EXTRA, all_regular=True,
               schema="ae46/f2a-static-census/v1")


def signals(text):
    return text_signals(text, token=TOKEN, dotted=DOTTED, extra_signals=EXTRA)


def imports(text, path):
    return imports_from(text, path, symbols=SYMBOLS, anchors=ANCHORS)


def test_f2a_scanner_positive_negative_and_transitive_controls():
    fixture = {
        "audit_engine/semantic_audit/graph/queries/__init__.py":
            "from .models import GraphQuery as G\n",
        "audit_engine/semantic_audit/graph/queries/models.py": "class GraphQuery: pass\n",
        "facade.py": "from audit_engine.semantic_audit.graph.queries import G as Alias\n",
        "caller.py": "from facade import Alias\n",
        "star.py": "from audit_engine.semantic_audit.graph.queries import *\n",
        "unrelated.py": "class GraphQueryish: pass\n",
    }
    rows = [{"path": p, **signals(t), **imports(t, p)} for p, t in fixture.items()]
    assert rows[0]["target_imports"] == [{
        "line": 1, "module": PREFIX + "queries.models",
        "symbol": "GraphQuery", "alias": "G",
    }]
    assert rows[4]["target_imports"][0]["symbol"] == "*"
    assert candidate_closure(rows) == sorted(set(fixture) - {"unrelated.py"})
    assert not signals("GraphQueryish")["symbol_lines"]
    assert signals("semantic_graph_analysis/v1")["projection_lines"] == [1]
    assert signals("tests/semantic_graph/test_query_validation.py")["selector_lines"] == [1]
    assert signals("audit_engine/semantic_audit/graph/queries/models.py")["dotted_lines"] == [1]
    dynamic = 'importlib.import_module("audit_engine.semantic_audit.graph.queries")\ngetattr(x, "GraphQuery")\n'
    assert [r["line"] for r in imports(dynamic, "caller.py")["dynamic_calls"]] == [1, 2]
    assert imports("def broken(:", "invalid.py")["ast_status"] == "parse_error"
    assert imports("from .x import GraphQuery", "root.py")["unresolved_relative"] == [1]
    assert imports("def validate_query(): pass", "x.py")["symbol_definitions"] == [
        {"line": 1, "name": "validate_query"}
    ]


def test_f2a_scans_git_bytes_and_opaque_formats(tmp_path):
    git(tmp_path, "init", "-q")
    source = tmp_path / "source.py"
    source.write_text("class GraphQuery: pass\n", encoding="utf-8")
    (tmp_path / "extensionless").write_text("semantic_graph_analysis/v1\n", encoding="utf-8")
    (tmp_path / "opaque.bin").write_bytes(b"\x00GraphQuery\x00")
    git(tmp_path, "add", ".")
    git(tmp_path, "-c", "user.name=F2 fixture", "-c",
        "user.email=fixture@example.invalid", "commit", "-qm", "fixture")
    source.write_text("class Unrelated: pass\n", encoding="utf-8")
    report = scan(tmp_path, **OPTIONS)
    rows = {r["path"]: r for r in report["rows"]}
    assert report["entry_count"] == 3
    assert rows["source.py"]["symbol_lines"] == [1]
    assert rows["extensionless"]["projection_lines"] == [1]
    assert rows["opaque.bin"]["status"] == "excluded_opaque_format"
    assert rows["opaque.bin"]["raw_ascii_signals"]["symbol_lines"] == [1]
    assert report["commit"] == git(tmp_path, "rev-parse", "HEAD").decode().strip()


def test_f2a_pinned_repository_census(record_testsuite_property, capsys):
    root = Path(__file__).resolve().parents[2]
    report = scan(root, **OPTIONS)
    rows = {r["path"]: r for r in report["rows"]}
    payload = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    digest = hashlib.sha256(payload.encode("ascii")).hexdigest()
    record_testsuite_property("f2a_static_census", payload)
    record_testsuite_property("f2a_static_census_sha256", digest)
    summary = {
        "commit": report["commit"], "tree": report["tree"],
        "entry_count": report["entry_count"], "statuses": report["statuses"],
        "ast_statuses": report["ast_statuses"],
        "read_unique_blob_bytes": report["read_unique_blob_bytes"],
        "possible_python_dependents": len(report["possible_python_dependents"]),
        "query_result_symbol_paths": sorted(
            r["path"] for r in rows.values()
            if any(d["name"] == "GraphQueryResult" for d in r.get("symbol_definitions", []))
            or any(i["symbol"] == "GraphQueryResult" for i in r.get("target_imports", []))
        ),
        "non_scanned_paths": [r["path"] for r in rows.values() if r["status"] != "scanned"],
        "ast_error_paths": [r["path"] for r in rows.values() if r.get("ast_status") == "parse_error"],
        "unresolved_relative_paths": [r["path"] for r in rows.values() if r.get("unresolved_relative")],
        "sha256": digest,
    }
    with capsys.disabled():
        print("\nF2A_CENSUS_SUMMARY=" + json.dumps(summary, sort_keys=True, ensure_ascii=True), flush=True)
    manifest = git(root, "ls-tree", "-r", "--name-only", "-z", "--full-tree", report["commit"])
    expected = [p.decode("utf-8", "surrogateescape") for p in manifest.split(b"\0") if p]
    assert len(rows) == len(expected) == report["entry_count"] == sum(report["statuses"].values())
    assert sorted(rows) == sorted(expected)
    assert report["commit"] == git(root, "rev-parse", "HEAD").decode().strip()
    assert not any(r["status"] == "pending" for r in rows.values())
    # In this pinned tree all non-opaque regular blobs should decode and be read.
    unread = [r["path"] for r in rows.values() if r["status"] not in
              {"scanned", "excluded_opaque_format"}]
    assert unread == [], unread
    assert all(r["status"] == "scanned" for r in rows.values()
               if r["path"].endswith((".py", ".pyi")))
    expected_anchors = {
        "models.py": "1495b70f881f8c2251fbdf3d7b4399eb3b5aee22",
        "validation.py": "92ea62399c043552c0e9c525e98683361de52633",
        "__init__.py": "9dcc4f58713ee202a9bdcaa6ca9ea89a215b29a6",
    }
    path_prefix = "audit_engine/semantic_audit/graph/queries/"
    for name, oid in expected_anchors.items():
        row = rows[path_prefix + name]
        assert row["blob"] == oid and row["ast_status"] == "parsed"
    assert {"GraphQuery", "QueryType"} == {
        d["name"] for d in rows[path_prefix + "models.py"]["symbol_definitions"]}
    canonical = rows["graph_engine/queries/results.py"]
    assert canonical["blob"] == "1f8999a867e9cafa2e61477866f356462d99a1b3"
    assert canonical["ast_status"] == "parsed"
    assert {"GraphQueryResult"} == {d["name"] for d in canonical["symbol_definitions"]}
    legacy = rows[path_prefix + "results.py"]
    assert legacy["ast_status"] == "parsed" and legacy["symbol_definitions"] == []
    assert legacy["target_imports"] == [{"line": 3, "module": "graph_engine.queries.results",
                                          "symbol": "GraphQueryResult", "alias": None}]
    assert {"validate_query", "GraphQueryValidationError"} == {
        d["name"] for d in rows[path_prefix + "validation.py"]["symbol_definitions"]}
    assert {"GraphQuery", "QueryType", "GraphQueryResult", "validate_query",
            "GraphQueryValidationError"} <= {
        i["symbol"] for i in rows[path_prefix + "__init__.py"]["target_imports"]}
    assert rows["docs/schemas/semantic_graph_analysis_schema.json"]["projection_lines"]
    assert rows["validation/profiles/G3.0.5.yaml"]["selector_lines"]
    assert rows["audit_engine/semantic_audit/ae32b/evidence_tools.py"]["policy_lines"]
    assert rows["audit_engine/semantic_audit/evolution/impact.py"]["symbol_lines"]
    assert rows["tools/validate_semantic_graph_analysis.py"]["symbol_lines"]
    # A pass establishes scoped acquisition and scanner controls, not that
    # every candidate has been manually adjudicated or every call resolved.
