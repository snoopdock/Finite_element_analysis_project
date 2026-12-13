"""P7.1a: finite, non-executing Python construction candidate census.

A syntactic inventory is not a resolved call graph or a proof of ownership.
The source is the tracked Git object tree, not the working directory.
"""
import ast
import hashlib
import io
import json
from pathlib import Path
import tokenize

from tools.scan_f1_compatibility import git, imports_from, candidate_closure

ROOT = Path(__file__).resolve().parents[2]
SYMBOLS = ("SemanticGraph", "SemanticNode", "SemanticEdge")
DYNAMIC = {"getattr", "setattr", "__import__", "import_module", "eval", "exec",
           "run_path", "run_module", "loads", "load", "compile"}
FACTORY = {"copy", "deepcopy", "replace", "from_dict", "from_json", "deserialize",
           "build", "build_graph", "clone", "snapshot", "make_projection",
           "create_graph", "load_graph", "restore"}
MAX_TOTAL = 32 * 1024 * 1024
MAX_FILES = 3000
MAX_BLOB = 4 * 1024 * 1024


def spelling(expr):
    if isinstance(expr, ast.Name):
        return expr.id
    if isinstance(expr, ast.Attribute):
        prefix = spelling(expr.value)
        return prefix + "." + expr.attr if prefix else expr.attr
    return ""


def candidate_sites(text, path):
    """Scope-insensitive possible bindings; intentionally never claim resolution."""
    info = imports_from(text, path, symbols=SYMBOLS)
    if info["ast_status"] != "parsed":
        return {**info, "sites": [], "call_count": None, "unclassified_calls": None}
    tree = ast.parse(text, filename=path)
    aliases = set(SYMBOLS)
    transfers = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            aliases.update(a.asname or a.name for a in node.names if a.name in SYMBOLS)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if node.value is not None:
                transfers.extend((spelling(t), spelling(node.value)) for t in targets
                                 if isinstance(t, (ast.Name, ast.Attribute)))
    # Monotone, finite closure over syntactically present assignment targets.
    while True:
        extra = {t for t, s in transfers if s and
                 (s in aliases or s.rsplit(".", 1)[-1] in SYMBOLS)}
        if extra <= aliases:
            break
        aliases |= extra
    sites = []
    total = 0
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        total += 1
        name = spelling(node.func)
        tail = name.rsplit(".", 1)[-1]
        tags = []
        if name in aliases or tail in SYMBOLS:
            tags.append("constructor_spelling_or_alias")
        if tail in FACTORY:
            tags.append("factory_copy_or_reconstruction_candidate")
        if tail in DYNAMIC or not name:
            tags.append("dynamic_or_computed_callee")
        if tags:
            sites.append({"line": node.lineno, "column": node.col_offset,
                          "callee": name, "tags": tags})
    sites.sort(key=lambda x: (x["line"], x["column"], x["callee"], x["tags"]))
    return {**info, "sites": sites, "call_count": total,
            "unclassified_calls": total - len(sites), "aliases": sorted(aliases),
            "symbol_lines": [i for i, line in enumerate(text.splitlines(), 1)
                             if any(s in line for s in SYMBOLS)]}


def inventory(root):
    commit = git(root, "rev-parse", "HEAD").decode().strip()
    tree = git(root, "rev-parse", commit + "^{tree}").decode().strip()
    rows = []
    for item in git(root, "ls-tree", "-r", "-l", "-z", "--full-tree", commit).split(b"\0"):
        if not item:
            continue
        header, path = item.split(b"\t", 1)
        path = path.decode("utf-8", "surrogateescape")
        if not path.endswith((".py", ".pyi")):
            continue
        mode, kind, oid, size = header.decode("ascii").split()
        rows.append({"path": path, "mode": mode, "kind": kind, "blob": oid,
                     "size": int(size) if size != "-" else None})
    assert len(rows) <= MAX_FILES and len({x["path"] for x in rows}) == len(rows)
    assert all(x["kind"] == "blob" and x["mode"] in {"100644", "100755"}
               and x["size"] is not None and x["size"] <= MAX_BLOB for x in rows)
    requested = {x["blob"]: x["size"] for x in rows}
    assert sum(requested.values()) <= MAX_TOTAL
    stream = io.BytesIO(git(root, "cat-file", "--batch",
                            data=b"".join(x.encode("ascii") + b"\n" for x in requested)))
    objects = {}
    for oid, size in requested.items():
        assert stream.readline().decode("ascii").split() == [oid, "blob", str(size)]
        raw = stream.read(size)
        assert len(raw) == size and stream.read(1) == b"\n"
        assert hashlib.sha1(b"blob " + str(size).encode("ascii") + b"\0" + raw).hexdigest() == oid
        objects[oid] = raw
    assert not stream.read(1)
    for row in rows:
        raw = objects[row["blob"]]
        try:
            encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            row.update(candidate_sites(raw.decode(encoding), row["path"]))
        except (UnicodeError, SyntaxError, LookupError) as exc:
            row.update(ast_status="decode_error", ast_error=type(exc).__name__,
                       sites=[], call_count=None, unclassified_calls=None)
        prefix = row["path"].split("/")[0]
        row["scope"] = ("tests" if prefix == "tests" else
                        "tools_and_research" if prefix in {"tools", "scripts", "docs", "examples", "research"}
                        else "other_tracked_python")
    rows.sort(key=lambda r: r["path"])
    closure = candidate_closure(rows)
    return {"schema": "ae46/p7.1a/construction-candidates/v1", "commit": commit,
            "tree": tree, "python_files": len(rows), "unique_blob_bytes": sum(requested.values()),
            "possible_python_dependents": closure,
            "limitations": ["scope-insensitive aliases and possible false positives",
                            "reexports/import closure are candidates, not resolved calls",
                            "unclassified calls may contain graph constructors or factories",
                            "no dataflow, reflection, generated code or runtime ownership proof"],
            "rows": [{k: v for k, v in row.items() if k != "imports"} for row in rows]}


def test_candidate_syntax_and_alias_controls():
    source = """from pkg.model import SemanticGraph as G
import pkg.model as m
Alias = G
Other = Alias
a = Other()
b = m.SemanticEdge()
c = factory.build()
d = getattr(m, 'SemanticNode')()
e = unknown()
"""
    row = candidate_sites(source, "example.py")
    tagged = {(s["line"], s["callee"], tuple(s["tags"])) for s in row["sites"]}
    assert (5, "Other", ("constructor_spelling_or_alias",)) in tagged
    assert (6, "m.SemanticEdge", ("constructor_spelling_or_alias",)) in tagged
    assert (7, "factory.build", ("factory_copy_or_reconstruction_candidate",)) in tagged
    assert (8, "getattr", ("dynamic_or_computed_callee",)) in tagged
    assert (8, "", ("dynamic_or_computed_callee",)) in tagged
    assert row["call_count"] == 6 and row["unclassified_calls"] == 1
    assert candidate_sites("def broken(:", "bad.py")["ast_status"] == "parse_error"


def test_pinned_repository_construction_census(record_testsuite_property):
    report = inventory(ROOT)
    record_testsuite_property("oi10_p7_1a_construction_candidates", json.dumps(
        report, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    rows = {r["path"]: r for r in report["rows"]}
    assert len(rows) == report["python_files"] and report["commit"] == git(ROOT, "rev-parse", "HEAD").decode().strip()
    assert not [r["path"] for r in rows.values() if r["ast_status"] != "parsed"]
    assert rows["graph_engine/model/semantic_graph.py"]["blob"] == "b174b838bec42b8a34f721afc0b52ee8824dd975"
    builder = rows["audit_engine/semantic_audit/graph/builder.py"]
    assert any(s["callee"] == "SemanticGraph" for s in builder["sites"])
    assert any(s["callee"] == "SemanticEdge" for s in builder["sites"])
    assert all(r["call_count"] == len(r["sites"]) + r["unclassified_calls"] for r in rows.values())
