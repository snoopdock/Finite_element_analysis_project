"""Independent scanner controls and current F1b pinned-tree census.
Historical baseline evidence remains at the G3.0.1 tested revision.
"""
import json
from pathlib import Path
import subprocess

from tools.scan_f1_compatibility import (
    candidate_closure, compact_evidence, imports_from, scan, text_signals,
)


def test_f1_scanner_resolves_relative_candidates_and_transitive_alias():
    fixture = {
        "pkg/semantic_graph.py": "class SemanticGraph: pass\n",
        "pkg/wrapper.py": "from .semantic_graph import SemanticGraph as G\n",
        "app.py": "from pkg.wrapper import G as Alias\n",
        "unrelated.py": "x = 1\n",
    }
    rows = [{"path": p, **text_signals(t), **imports_from(t, p)} for p, t in fixture.items()]
    wrapper = rows[1]
    assert wrapper["target_imports"] == [
        {"line": 1, "module": "pkg.semantic_graph", "symbol": "SemanticGraph", "alias": "G"}
    ]
    assert candidate_closure(rows) == ["app.py", "pkg/semantic_graph.py", "pkg/wrapper.py"]


def test_f1_scanner_retains_dynamic_and_invalid_syntax_signals():
    text = 'import importlib\nx = importlib.import_module("audit_engine.semantic_audit.core.semantic_graph")\ny = getattr(x, "SemanticGraph")\n'
    result = imports_from(text, "consumer.py")
    assert result["ast_status"] == "parsed"
    assert [x["line"] for x in result["dynamic_calls"]] == [2, 3]
    assert text_signals(text)["dotted_lines"] == [2]
    assert text_signals(text)["symbol_lines"] == [3]
    assert imports_from("def broken(:", "invalid.py")["ast_status"] == "parse_error"
    assert imports_from("from .x import SemanticGraph", "root.py")["unresolved_relative"] == [1]


def test_f1_scanner_reads_pinned_objects_not_dirty_worktree(tmp_path):
    def git(*args):
        return subprocess.run(["git", "-C", str(tmp_path), *args], check=True,
                              capture_output=True, timeout=30).stdout
    git("init", "-q")
    p = tmp_path / "source.py"
    p.write_text("class SemanticGraph: pass\n", encoding="utf-8")
    (tmp_path / "opaque.bin").write_bytes(b"\0\x01")
    git("add", "source.py", "opaque.bin")
    git("-c", "user.name=F1 fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "-qm", "fixture")
    p.write_text("x = 0\n", encoding="utf-8")
    report = scan(tmp_path)
    rows = {r["path"]: r for r in report["rows"]}
    assert report["entry_count"] == 2
    assert rows["source.py"]["symbol_lines"] == [1]
    assert rows["opaque.bin"]["status"] == "excluded_unclassified_extension"
    assert report["possible_python_dependents"] == ["source.py"]
    assert report["commit"] == git("rev-parse", "HEAD").decode().strip()


def test_f1_pinned_repository_inventory(record_testsuite_property):
    root = Path(__file__).resolve().parents[2]
    report = scan(root)
    rows = {r["path"]: r for r in report["rows"]}
    # Publish even when the subsequent scoped completeness assertion fails.
    record_testsuite_property("f1_static_census", json.dumps(
        compact_evidence(report), sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ))
    assert len(rows) == report["entry_count"] == sum(report["statuses"].values())
    assert not any(r["status"] == "pending" for r in rows.values())
    legacy = "audit_engine/semantic_audit/core/semantic_graph.py"
    graph = "graph_engine/model/semantic_graph.py"
    models = "audit_engine/semantic_audit/graph/analysis/models.py"
    assert rows[graph]["blob"] == "b174b838bec42b8a34f721afc0b52ee8824dd975"
    direction = "graph_engine/contracts/traversal.py"
    expected = {"SemanticGraph", "SemanticNode", "SemanticEdge"}
    assert {x["name"] for x in rows[graph]["symbol_definitions"]} == expected
    assert rows[legacy]["symbol_definitions"] == []
    for name in expected:
        definitions = [(r["path"], x["line"]) for r in rows.values()
                       for x in r.get("symbol_definitions", []) if x["name"] == name]
        assert len(definitions) == 1 and definitions[0][0] == graph, definitions
    assert rows[models]["symbol_definitions"] == []
    definitions = [(r["path"], x["line"]) for r in rows.values()
                   for x in r.get("symbol_definitions", []) if x["name"] == "TraversalDirection"]
    assert len(definitions) == 1 and definitions[0][0] == direction, definitions
    assert {x["name"] for x in rows[direction]["symbol_definitions"]} == {"TraversalDirection"}
    assert any(x["module"] == "graph_engine.contracts.traversal"
               and x["symbol"] == "TraversalDirection" and x["alias"] is None
               for x in rows[models]["target_imports"])
    # All tracked regular Python source must be read; AST failures remain
    # separately recorded and require review (some fixtures may be malformed).
    unread = [r["path"] for r in rows.values()
              if r["path"].endswith((".py", ".pyi")) and r["status"] != "scanned"]
    assert unread == [], f"Python scan incomplete: {unread}"
    assert report["ast_statuses"].get("parsed", 0) > 0
    assert legacy in report["possible_python_dependents"]
    assert graph in report["possible_python_dependents"]
    assert models in report["possible_python_dependents"]
    assert direction in report["possible_python_dependents"]
