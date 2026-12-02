"""F2b.6 — cumulative, pre-extraction qualification.

This deliberately pins the pre-move tree. A future authorized relocation
must explicitly replace this gate with a reviewed post-move delta contract;
never weaken the pinned assertions merely to obtain a green run.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

import pytest
import yaml

from tools.scan_f1_compatibility import git, scan

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "0428295d5060e0c5d98094fa531eb930215d6ed6"
BASELINE_TREE = "0e47c5ce256d7c046882713c65a1906a97235a59"
LEGACY = "audit_engine/semantic_audit/graph/queries/results.py"
LEGACY_MODULE = "audit_engine.semantic_audit.graph.queries.results"
LEGACY_PACKAGE = "audit_engine.semantic_audit.graph.queries"
RESULT_BLOB = "1f8999a867e9cafa2e61477866f356462d99a1b3"
# Independently reconstructed from verified G3.0.11 census and its exact
# two-file acceptance diff. All rows except these exact intervention paths.
EXCLUDED = {
    "docs/audit-engine/AE-46-Operational-Improvement-Backlog.md",
    "docs/audit-engine/AE-46-Structural-Organization-Roadmap.md",
    "docs/audit-engine/AE-46-S1.20-F2b.6-Cumulative-Qualification-and-Extraction-Gate.md",
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py",
    "validation/profiles/G3.0.12.yaml",
}
EXPECTED_PROTECTED_COUNT = 2451
EXPECTED_PROTECTED_DIGEST = "240965f361bced3df4dda6b6cadda1d596c12c49783139f4048da6d2fe73f573"
EXTRA_CONSUMERS = ["tests/semantic_graph/test_dependency_analysis.py","tests/semantic_graph/test_path_analysis.py","tests/semantic_graph/test_e82_networkx_traversal_backend.py","tests/semantic_graph/test_e84_graph_impact_analysis.py","tests/semantic_audit/test_ae02_evolution.py","tests/semantic_audit/test_ae131_protected_contracts.py","tests/semantic_audit/test_ae13_many_to_many.py","tests/semantic_domain_verification/test_domain_rule_execution.py","tests/semantic_domain_verification/test_domain_verifiers.py","tests/semantic_verification/test_semantic_context.py"]
NEW_TEST = "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=True, separators=(",", ":"),
                                     sort_keys=True).encode("ascii")).hexdigest()


def tree_rows():
    raw = git(ROOT, "ls-tree", "-r", "-z", "--full-tree", "HEAD")
    rows = []
    for line in raw.split(b"\0"):
        if not line:
            continue
        header, path = line.split(b"\t", 1)
        mode, kind, oid = header.decode("ascii").split()
        assert kind == "blob" and mode in {"100644", "100755"}
        rows.append([path.decode("utf-8", "surrogateescape"), mode, oid])
    assert len({r[0] for r in rows}) == len(rows)
    return sorted(rows)


def protected(rows):
    return sorted(row for row in rows if row[0] not in EXCLUDED)


def check_protected(rows, count, expected):
    value = protected(rows)
    assert len(value) == count
    assert digest(value) == expected
    return value


def test_pre_extraction_tree_is_exactly_pinned(record_testsuite_property):
    rows = tree_rows()
    paths = {r[0] for r in rows}
    assert EXCLUDED <= paths
    value = check_protected(rows, EXPECTED_PROTECTED_COUNT, EXPECTED_PROTECTED_DIGEST)
    assert len(rows) == 2456
    assert not any(p.startswith("graph_engine/queries/") for p in paths)
    record_testsuite_property("f2b6_protected_tree", json.dumps({
        "baseline": BASELINE, "baseline_tree": BASELINE_TREE,
        "head": git(ROOT, "rev-parse", "HEAD").decode().strip(),
        "tree": git(ROOT, "rev-parse", "HEAD^{tree}").decode().strip(),
        "protected_count": len(value), "protected_digest": digest(value),
        "excluded": sorted(EXCLUDED), "entries": len(rows),
    }, sort_keys=True))


@pytest.mark.parametrize("change", ["blob", "mode", "path", "extra", "removed"])
def test_protected_manifest_negative_controls(change):
    rows = [["runtime/a.py", "100644", "a" * 40], ["runtime/b.py", "100644", "b" * 40]]
    expected = digest(rows)
    assert check_protected(rows, 2, expected) == rows
    # Deliberately changing a permitted intervention path does not change
    # this baseline; arbitrary files under docs/tests are NOT excluded.
    assert check_protected(rows + [[NEW_TEST, "100644", "c" * 40]], 2, expected) == rows
    changed = [r[:] for r in rows]
    if change == "blob":
        changed[0][2] = "d" * 40
    elif change == "mode":
        changed[0][1] = "100755"
    elif change == "path":
        changed[0][0] = "runtime/c.py"
    elif change == "extra":
        changed.append(["docs/unreviewed.md", "100644", "e" * 40])
    else:
        changed.pop()
    with pytest.raises(AssertionError):
        check_protected(changed, 2, expected)


def test_cumulative_profile_is_exact_ordered_superset():
    def profile(name):
        return yaml.safe_load(git(ROOT, "show", "HEAD:validation/profiles/" + name + ".yaml"))
    previous = profile("G3.0.11")
    current = profile("G3.0.12")
    assert previous["id"] == "G3.0.11" and current["id"] == "G3.0.12"
    assert len(previous["target_tests"]) == 39
    assert current["target_tests"] == previous["target_tests"] + EXTRA_CONSUMERS + [NEW_TEST]
    assert len(current["target_tests"]) == len(set(current["target_tests"])) == 50
    assert set(current["target_tests"]) <= {row[0] for row in tree_rows()}
    assert current["regression"] == previous["regression"] == {"enabled": False, "path": "tests/"}


def test_result_specific_static_census(record_testsuite_property):
    token = re.compile(r"\bGraphQueryResult\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./]graph[./]queries[./]results"
                        r"|graph_engine[./]queries[./]results", re.ASCII)
    report = scan(ROOT, symbols=("GraphQueryResult",),
                  anchors={LEGACY_PACKAGE, LEGACY_MODULE, "graph_engine.queries", "graph_engine.queries.results"},
                  token=token, dotted=dotted, all_regular=True,
                  schema="ae46/f2b6-result-specific-census/v1")
    rows = report["rows"]
    assert report["commit"] == git(ROOT, "rev-parse", "HEAD").decode().strip()
    assert len(rows) == 2456
    assert all(r["status"] in {"scanned", "excluded_opaque_format"} for r in rows)
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative") for r in rows)
    opaque = [r for r in rows if r["status"] != "scanned"]
    assert len(opaque) == 13
    definitions = [(r["path"], d["line"]) for r in rows for d in r.get("symbol_definitions", [])
                   if d["name"] == "GraphQueryResult"]
    assert definitions == [(LEGACY, 12)]
    assert next(r for r in rows if r["path"] == LEGACY)["blob"] == RESULT_BLOB
    imports = [(r["path"], i["module"], i["symbol"], i["alias"])
               for r in rows for i in r.get("target_imports", [])]
    # AST imports from actual Python code, not imports embedded in child
    # scripts or discovery strings. New test below uses strings deliberately.
    assert sorted(imports) == sorted([
        ("audit_engine/semantic_audit/graph/queries/__init__.py", LEGACY_MODULE, "GraphQueryResult", None),
        ("tests/structural_organization/test_f2b1_specification_conformance.py", LEGACY_PACKAGE, "GraphQueryResult", None),
        ("tests/structural_organization/test_f2b4_query_characterization.py", LEGACY_PACKAGE, "GraphQueryResult", None),
    ])
    hits = []
    for row in rows:
        if not (row.get("symbol_lines") or row.get("dotted_lines")
                or row.get("raw_ascii_signals", {}).get("symbol_lines")
                or row.get("raw_ascii_signals", {}).get("dotted_lines")):
            continue
        hits.append({k: row[k] for k in ("path", "blob", "status", "symbol_lines",
                                       "dotted_lines", "raw_ascii_signals", "target_imports",
                                       "dynamic_calls", "symbol_definitions") if k in row})
    # Explicitly retain all candidate rows for review; a new text/dynamic
    # signal is not proof of a runtime consumer, nor safe to discard.
    assert any(h["path"] == "audit_engine/semantic_audit/ae32a/audit.py" and h["symbol_lines"] for h in hits)
    assert any(h["path"] == "tests/structural_organization/test_f2b3_packaging_integrity.py" for h in hits)
    record_testsuite_property("f2b6_result_specific_census", json.dumps({
        "commit": report["commit"], "tree": report["tree"], "entries": report["entry_count"],
        "statuses": report["statuses"], "ast_statuses": report["ast_statuses"],
        "definitions": definitions, "imports": imports, "candidates": hits,
        "opaque_paths": [r["path"] for r in opaque],
        "possible_python_dependents": report["possible_python_dependents"],
        "interpretation": "static screening only; not resolved calls, binary or external closure",
    }, sort_keys=True))


# These child scripts deliberately use literal module names rather than
# importing the candidate in the test runner. Each is a fresh process.
PROBE = r"""
import importlib
import inspect
import json
from pathlib import Path
import pickle
import sys
from dataclasses import FrozenInstanceError, fields
root, mode = sys.argv[1:]
sys.path.insert(0, root)
legacy = "audit_engine.semantic_audit.graph.queries.results"
neutral = "graph_engine.queries.results"
if mode == "neutral-prototype":
    class NoAudit:
        def find_spec(self, fullname, path=None, target=None):
            if fullname.split(".")[0] in {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap", "core", "formal", "providers"}:
                raise AssertionError("forbidden import: " + fullname)
            return None
    sys.meta_path.insert(0, NoAudit())
    module = importlib.import_module(neutral)
    package = importlib.import_module("graph_engine.queries")
else:
    module = importlib.import_module(legacy)
    package = importlib.import_module("audit_engine.semantic_audit.graph.queries")
cls = module.GraphQueryResult
assert package.GraphQueryResult is cls
assert cls.__module__ == (neutral if mode == "neutral-prototype" else legacy)
assert [f.name for f in fields(cls)] == ["query_id", "entities", "relationships", "provenance"]
assert list(inspect.signature(cls).parameters) == ["query_id", "entities", "relationships", "provenance"]
empty = cls("q")
other = cls("q")
assert empty.to_dict() == {"query_id": "q", "entities": [], "relationships": [], "provenance": {}}
empty.provenance["x"] = 1
assert other.provenance == {}
payload = {"nested": ["one"]}
entities = [" a ", "a"]
instance = cls("é", entities, "XY", payload)
assert instance.entities is entities and instance.provenance is payload
projected = instance.to_dict()
assert projected == {"query_id": "é", "entities": [" a ", "a"], "relationships": ["X", "Y"], "provenance": {"nested": ["one"]}}
projected["entities"].append("other")
projected["provenance"]["top"] = True
assert entities == [" a ", "a"] and "top" not in payload
projected["provenance"]["nested"].append("two")
assert instance.provenance == {"nested": ["one", "two"]}
try:
    instance.query_id = "other"
except FrozenInstanceError:
    pass
else:
    raise AssertionError("field rebinding accepted")
for protocol in (0, 4, pickle.HIGHEST_PROTOCOL):
    restored = pickle.loads(pickle.dumps(instance, protocol=protocol))
    assert type(restored) is cls and restored == instance
# Trusted constant protocol-0 GLOBAL reference, not an arbitrary pickle.
global_ref = ("c" + cls.__module__ + "\nGraphQueryResult\n.").encode("ascii")
assert pickle.loads(global_ref) is cls
if mode == "neutral-prototype":
    assert not any(n.split(".")[0] in {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap", "core", "formal", "providers"} for n in sys.modules)
    assert Path(module.__file__).resolve().is_relative_to(Path(root).resolve())
else:
    assert "audit_engine.semantic_audit.graph.service" in sys.modules
print(json.dumps({"module": cls.__module__, "signature_fields": list(inspect.signature(cls).parameters),
                  "empty": other.to_dict(), "instance": instance.to_dict(),
                  "shallow_alias_preserved": True, "pickle_roundtrip": True}, sort_keys=True, ensure_ascii=True))
"""


def run_probe(root, mode, outside):
    call = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", PROBE, str(root), mode],
                          cwd=outside, capture_output=True, timeout=60, check=False)
    assert call.returncode == 0, call.stderr.decode("utf-8", "replace")
    return json.loads(call.stdout.decode("utf-8"))


def test_unmoved_candidate_and_detached_neutral_prototype(tmp_path, record_testsuite_property):
    # Copy the exact pinned leaf bytes only; this is a temporary proof of
    # source-level portability, NOT a repository package or installed wheel.
    source = git(ROOT, "show", "HEAD:" + LEGACY)
    oid = hashlib.sha1(b"blob " + str(len(source)).encode("ascii") + b"\0" + source).hexdigest()
    assert oid == RESULT_BLOB
    syntax = ast.parse(source)
    imports = {(n.module, n.level) for n in ast.walk(syntax) if isinstance(n, ast.ImportFrom)}
    assert imports == {("dataclasses", 0), ("typing", 0)}
    assert not any(isinstance(n, ast.Import) for n in ast.walk(syntax))
    prototype = tmp_path / "prototype"
    package = prototype / "graph_engine" / "queries"
    package.mkdir(parents=True)
    (prototype / "graph_engine" / "__init__.py").write_text("", encoding="utf-8")
    (package / "__init__.py").write_text("from .results import GraphQueryResult\n", encoding="utf-8")
    (package / "results.py").write_bytes(source)
    outside = tmp_path / "outside"
    outside.mkdir()
    baseline = run_probe(ROOT, "legacy-source", outside)
    candidate = run_probe(prototype, "neutral-prototype", outside)
    assert baseline.pop("module") == LEGACY_MODULE
    assert candidate.pop("module") == "graph_engine.queries.results"
    assert candidate == baseline
    record_testsuite_property("f2b6_detached_candidate_probe", json.dumps({
        "source_blob": oid, "source_sha256": hashlib.sha256(source).hexdigest(),
        "legacy_module": LEGACY_MODULE, "prototype_module": "graph_engine.queries.results",
        "equal_selected_behavior": candidate, "prototype_only": True,
        "old_reader_new_pickle_compatibility": "not established",
    }, sort_keys=True))
