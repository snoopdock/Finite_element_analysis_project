"""Focused F1 residual compatibility evidence; never execute inspected files."""
from __future__ import annotations

import ast
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import tokenize

import pytest
import yaml

from tools.scan_f1_compatibility import git, scan

ROOT = Path(__file__).resolve().parents[2]
TARGET = re.compile(r"\b(?:SemanticGraph|SemanticNode|SemanticEdge|TraversalDirection)\b|audit_engine\.semantic_audit\.core\.semantic_graph")
QUALIFIED = re.compile(r"\b(?:__module__|__qualname__|pickle|cloudpickle|dill)\b")
DATA = re.compile(r"graph_engine(?:[/\\.]|\b)|impact_schema\.json|impact_profiles|GE-03\.yaml")
MODULE_CALLS = {"import_module", "__import__", "find_spec", "run_path", "run_module"}
ALL_CALLS = MODULE_CALLS | {"getattr", "setattr", "load", "loads"}
SELECTOR = re.compile(r"(?<![\w./-])(?:source/)?(?:tests|tools|validation/profiles|audit_engine|graph_engine)/[A-Za-z0-9_./*?+-]+")
MAX_BYTES = 128 * 1024 * 1024


def read_objects(root, rows):
    """Read exact pinned regular blob bytes, including prior opaque exclusions."""
    request = {r["blob"]: r["size"] for r in rows
               if r["kind"] == "blob" and r["mode"] in {"100644", "100755"}}
    assert all(isinstance(n, int) and n >= 0 for n in request.values())
    assert sum(request.values()) <= MAX_BYTES
    assert max(request.values(), default=0) <= 4 * 1024 * 1024
    response = git(root, "cat-file", "--batch",
                   data=b"".join(oid.encode("ascii") + b"\n" for oid in request))
    stream = io.BytesIO(response)
    objects = {}
    for oid, n in request.items():
        assert stream.readline().decode("ascii").split() == [oid, "blob", str(n)]
        raw = stream.read(n)
        assert len(raw) == n and stream.read(1) == b"\n"
        algorithm = {40: "sha1", 64: "sha256"}[len(oid)]
        assert hashlib.new(algorithm, f"blob {n}\0".encode("ascii") + raw).hexdigest() == oid
        objects[oid] = raw
    assert not stream.read(1)
    return objects


def lines_matching(text, pattern):
    return [i for i, line in enumerate(text.splitlines(), 1) if pattern.search(line)]


def dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = dotted(node.value)
        return base + "." + node.attr if base else "<computed>." + node.attr
    return ""


def dynamic_sites(text):
    rows = []
    for node in ast.walk(ast.parse(text)):
        if not isinstance(node, ast.Call):
            continue
        name = dotted(node.func)
        method = name.rsplit(".", 1)[-1]
        if method not in ALL_CALLS:
            continue
        # Preserve syntax, not arbitrary argument text or evaluated values.
        argument = node.args[0] if node.args else None
        literal = isinstance(argument, ast.Constant) and isinstance(argument.value, str)
        rows.append({"line": node.lineno, "call": name, "method": method,
                     "module_loading_signal": method in MODULE_CALLS,
                     "literal_string_first_arg": literal,
                     "target_literal": bool(literal and TARGET.search(argument.value)),
                     "data_path_literal": bool(literal and DATA.search(argument.value))})
    return sorted(rows, key=lambda r: (r["line"], r["call"]))


class UniqueBaseLoader(yaml.BaseLoader):
    """Keep 'on' as a string and reject duplicate keys; no custom constructors."""
    def construct_mapping(self, node, deep=False):
        result = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in result:
                raise ValueError("duplicate or non-scalar YAML key")
            result[key] = self.construct_object(value_node, deep=deep)
        return result


def workflow_summary(text):
    document = yaml.load(text, Loader=UniqueBaseLoader)
    if not isinstance(document, dict):
        raise ValueError("workflow is not a mapping")
    on = document.get("on", {})
    if isinstance(on, str):
        on = {on: ""}
    elif isinstance(on, list):
        on = dict.fromkeys(on, "")
    if not isinstance(on, dict):
        raise ValueError("unsupported event structure")
    triggers = {}
    for event, body in on.items():
        body = body if isinstance(body, dict) else {}
        triggers[event] = {k: body[k] for k in ("paths", "paths-ignore", "branches", "branches-ignore")
                           if k in body}
    jobs = {}
    for job, body in (document.get("jobs") or {}).items():
        if not isinstance(body, dict):
            raise ValueError("invalid job")
        checkouts = []
        selectors = set()
        for step in body.get("steps", []):
            if not isinstance(step, dict):
                raise ValueError("invalid step")
            action = step.get("uses", "")
            if isinstance(action, str) and action.startswith("actions/checkout@"):
                params = step.get("with") or {}
                checkouts.append({"action": action, "ref": params.get("ref", "<default>"),
                                  "path": params.get("path", "<default>"),
                                  "repository": params.get("repository", "<default>")})
            run = step.get("run", "")
            if isinstance(run, str):
                selectors.update(SELECTOR.findall(run))
        jobs[job] = {"checkouts": checkouts, "path_tokens": sorted(selectors),
                     "reusable_workflow": body.get("uses"),
                     "contains_matrix": "matrix" in (body.get("strategy") or {})}
    return {"triggers": triggers, "jobs": jobs,
            "expression_present": "$" + "{{" in text, "merge_key_present": "<<:" in text}


def test_f1_residual_syntax_controls():
    source = 'import importlib\nx=importlib.import_module("audit_engine.semantic_audit.core.semantic_graph")\ny=json.loads("[]")\nz=getattr(x,"SemanticGraph")\n'
    rows = dynamic_sites(source)
    assert [r["call"] for r in rows] == ["importlib.import_module", "json.loads", "getattr"]
    assert rows[0]["module_loading_signal"] and rows[0]["target_literal"]
    assert not rows[1]["module_loading_signal"]
    assert not rows[2]["module_loading_signal"]
    assert rows[2]["literal_string_first_arg"] is False
    assert lines_matching("x.__module__\nplain\npickle.loads(x)", QUALIFIED) == [1, 3]


def test_f1_workflow_summary_controls():
    workflow = """on:
  push:
    paths: ['graph_engine/**']
jobs:
  job:
    steps:
      - uses: actions/checkout@v4
        with:
          ref: exact
      - run: python -m pytest tests/graph/test_model.py
"""
    summary = workflow_summary(workflow)
    assert summary["triggers"]["push"]["paths"] == ["graph_engine/**"]
    assert summary["jobs"]["job"]["checkouts"][0]["ref"] == "exact"
    assert summary["jobs"]["job"]["path_tokens"] == ["tests/graph/test_model.py"]
    with pytest.raises(ValueError, match="duplicate"):
        workflow_summary("on: push\non: workflow_dispatch\njobs: {}\n")


def test_f1_residual_repository_evidence(record_testsuite_property):
    report = scan(ROOT)
    rows = report["rows"]
    objects = read_objects(ROOT, rows)
    candidate_paths = set(report["possible_python_dependents"])
    excluded, qualifications, data_paths, loaders, workflows, errors = [], [], [], [], [], []
    dynamic_counts = Counter()
    for row in rows:
        path = row["path"]
        if row["blob"] not in objects:
            excluded.append({"path": path, "blob": row["blob"], "disposition": "unread_nonregular"})
            continue
        raw = objects[row["blob"]]
        suffix = Path(path).suffix.lower()
        if suffix == ".pyc":
            # Never load, import, disassemble or unmarshal historical bytecode.
            matches = [token for token in ("SemanticGraph", "SemanticNode", "SemanticEdge",
                                           "TraversalDirection", "audit_engine.semantic_audit.core.semantic_graph",
                                           "graph_engine")
                       if token.encode("ascii") in raw]
            excluded.append({"path": path, "blob": row["blob"], "disposition": "opaque_bytecode_review_only",
                             "literal_byte_tokens": matches})
            continue
        try:
            if suffix in {".py", ".pyi"}:
                encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
                text = raw.decode(encoding)
            else:
                text = raw.decode("utf-8-sig")
            if "\0" in text:
                raise ValueError("NUL")
        except (UnicodeError, SyntaxError, LookupError, ValueError):
            if row["status"] != "scanned":
                excluded.append({"path": path, "blob": row["blob"], "disposition": "opaque_unresolved"})
            else:
                errors.append({"path": path, "type": "decode_error"})
            continue
        if row["status"] != "scanned":
            excluded.append({"path": path, "blob": row["blob"], "disposition": "text_signals_reviewed",
                             "symbol_lines": lines_matching(text, TARGET),
                             "qualified_lines": lines_matching(text, QUALIFIED),
                             "data_lines": lines_matching(text, DATA)})
        q = lines_matching(text, QUALIFIED)
        d = lines_matching(text, DATA)
        if q:
            qualifications.append({"path": path, "blob": row["blob"], "lines": q})
        if d:
            data_paths.append({"path": path, "blob": row["blob"], "lines": d})
        if suffix in {".py", ".pyi"}:
            try:
                sites = dynamic_sites(text)
            except (SyntaxError, ValueError, RecursionError):
                errors.append({"path": path, "type": "ast_parse_error"})
                continue
            for site in sites:
                dynamic_counts[site["call"]] += 1
            module_sites = [s for s in sites if s["module_loading_signal"]]
            if module_sites:
                loaders.append({"path": path, "blob": row["blob"],
                                "reverse_candidate": path in candidate_paths, "sites": module_sites})
        if path.startswith(".github/workflows/") and suffix in {".yaml", ".yml"}:
            try:
                summary = workflow_summary(text)
                workflows.append({"path": path, "blob": row["blob"],
                                  "archived": "/archive/" in path, **summary})
            except (ValueError, TypeError, AttributeError, yaml.YAMLError) as exc:
                errors.append({"path": path, "type": type(exc).__name__})
    evidence = {"schema": "ae46/f1-residual-census/v1", "commit": report["commit"],
                "tree": report["tree"], "previous_scanner_statuses": report["statuses"],
                "excluded_dispositions": excluded, "qualified_name_signals": qualifications,
                "graph_data_path_signals": data_paths, "module_loading_candidates": loaders,
                "dynamic_call_spelling_counts": dict(sorted(dynamic_counts.items())),
                "workflow_summaries": workflows, "errors": errors,
                "limitation": "Syntax and literal signals only; no GitHub expression/glob evaluation, runtime resolution or external consumer claim."}
    record_testsuite_property("f1_residual_census", json.dumps(evidence, sort_keys=True))
    assert errors == [], errors
    assert len(excluded) == sum(v for k, v in report["statuses"].items() if k != "scanned")
    assert len(workflows) == 54, "reconcile workflow census if changed"
    factory = "audit_engine/semantic_audit/graph/backend/backend_factory.py"
    assert any(r["path"] == factory for r in loaders)
    assert len([r for r in excluded if r["disposition"] == "opaque_bytecode_review_only"]) == 7
    by_path = {r["path"]: r for r in workflows}
    e85 = by_path[".github/workflows/e85-native-graph-backend-conformance.yml"]
    m74 = by_path[".github/workflows/m7_4_backend_task_acceptance.yml"]
    assert "audit_engine/semantic_audit/graph/backend/**" in e85["triggers"]["push"]["paths"]
    assert "audit_engine/semantic_audit/core/semantic_graph.py" in m74["triggers"]["push"]["paths"]
    for workflow in (e85, m74):
        filters = workflow["triggers"]["push"]["paths"]
        assert "graph_engine/**" in filters
        assert "audit_engine/semantic_audit/core/semantic_graph.py" in filters
    assert "audit_engine/semantic_audit/graph/analysis/models.py" in e85["triggers"]["push"]["paths"]
    assert "audit_engine/semantic_audit/graph/**" in m74["triggers"]["push"]["paths"]
