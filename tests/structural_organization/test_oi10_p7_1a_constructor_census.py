"""P7.1a: finite, non-executing Python construction candidate census.

A syntactic inventory is not a resolved call graph or a proof of ownership.
The source is the tracked Git object tree, not the working directory.
"""
import ast
import base64
import binascii
from collections import Counter, deque
import hashlib
import io
import json
from pathlib import Path
import tokenize
import zlib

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


# P7.1b: the primary labels below partition a bounded syntactic population.
# They are candidate mechanisms, never resolved mutations or effect guarantees.
MUTATION_GRAMMAR = {
    "reflective_or_protocol": (
        "setattr", "delattr", "__setattr__", "__delattr__", "__setitem__",
        "__delitem__", "setitem", "delitem", "__iadd__", "__isub__", "__imul__",
        "__itruediv__", "__ifloordiv__", "__imod__", "__ipow__", "__iand__",
        "__ior__", "__ixor__", "__ilshift__", "__irshift__", "__imatmul__",
        "iadd", "isub", "imul", "itruediv", "ifloordiv", "imod", "ipow",
        "iand", "ior", "ixor", "ilshift", "irshift", "imatmul"),
    "graph_method": (
        "add_node", "add_nodes_from", "add_edge", "add_edges_from", "add_weighted_edges_from",
        "remove_node", "remove_nodes_from", "remove_edge", "remove_edges_from",
        "clear_edges", "set_node_attributes", "set_edge_attributes", "add_vertex",
        "add_vertices", "delete_vertices", "delete_edges", "add_property",
        "new_vertex_property", "new_edge_property", "set_vertex_filter",
        "set_edge_filter", "AddNode", "AddEdge", "DelNode", "DelEdge",
        "AddDat", "SetDat", "AddIntAttrDatN", "AddIntAttrDatE",
        "AddStrAttrDatN", "AddStrAttrDatE", "AddFltAttrDatN", "AddFltAttrDatE",
        "setdiag", "eliminate_zeros", "sum_duplicates", "sort_indices"),
    "collection_method": (
        "append", "extend", "insert", "remove", "pop", "popitem", "clear",
        "update", "setdefault", "add", "discard", "difference_update",
        "intersection_update", "symmetric_difference_update", "sort", "reverse",
        "appendleft", "extendleft", "popleft", "rotate", "heapify", "heappush",
        "heappop", "heappushpop", "heapreplace", "shuffle", "put", "put_nowait",
        "resize", "fill", "sort_values", "drop", "dropna", "fillna", "rename",
        "set_index", "reset_index"),
    "state_or_resource_method": (
        "write", "writelines", "write_bytes", "write_text", "truncate", "flush",
        "close", "unlink", "rmdir", "mkdir", "makedirs", "rmtree", "rename",
        "replace", "move", "touch", "chmod", "chown", "link", "symlink",
        "commit", "rollback", "execute", "executemany", "executescript",
        "publish", "save", "store", "persist", "record", "register", "unregister",
        "install", "reset", "restore", "invalidate", "reconcile", "apply",
        "set", "delete", "remove", "consume", "reserve", "release", "acquire",
        "start", "stop", "terminate", "kill", "cancel", "send", "sendall",
        "patch", "patch_object", "undo"),
    "dynamic_lookup_or_execution": (
        "getattr", "__getattribute__", "__getattr__", "eval", "exec",
        "__import__", "import_module", "run_path", "run_module", "compile",
        "run", "Popen", "call", "check_call", "check_output")
}
# Where a spelling appears in two families its FIRST family is primary.
# Store/delete syntax is orthogonal to the callee grammar.
MUTATION_MAX_ROWS = 160000
MUTATION_MAX_EVIDENCE_BYTES = 16 * 1024 * 1024
MUTATION_FIELDS = ("line", "column", "end_line", "end_column", "kind",
                   "owner", "context", "target_shape", "callee", "ordinal")


def mutation_shape(node):
    """Bounded lexical shape; no literal values, no dynamic evaluation."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return ".".join((mutation_shape(node.value), node.attr))
    if isinstance(node, ast.Subscript):
        return mutation_shape(node.value) + "[]"
    if isinstance(node, ast.Call):
        return mutation_shape(node.func) + "()"
    return type(node).__name__


def mutation_sites(text, path):
    """Measure direct targets plus spelling/alias/computed call candidates.

    Every Call is either in exactly one primary call class or unclassified.
    Store/Del target nodes are separate occurrences (not statement counts).
    Lexical aliases are conservative, scope-insensitive and not resolved.
    """
    tree = ast.parse(text, filename=path)
    nodes = list(ast.walk(tree))
    parents = {child: node for node in nodes for child in ast.iter_child_nodes(node)}
    tails = {}
    for family, names in MUTATION_GRAMMAR.items():
        for name in names:
            tails.setdefault(name, family)
    aliases = set()
    transfers = []
    for node in nodes:
        if isinstance(node, ast.ImportFrom):
            aliases.update(a.asname for a in node.names if a.asname and a.name in tails)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)) and node.value is not None:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            source = spelling(node.value)
            if source:
                transfers.extend((spelling(t), source) for t in targets
                                 if isinstance(t, (ast.Name, ast.Attribute)))
    while True:
        extra = {target for target, source in transfers if target and
                 (source in aliases or source.rsplit(".", 1)[-1] in tails)}
        if extra <= aliases:
            break
        aliases |= extra

    def context(node):
        scopes = []
        statement = ""
        parent = parents.get(node)
        while parent is not None:
            if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                scopes.append(parent.name)
            elif isinstance(parent, ast.Lambda):
                scopes.append("<lambda>")
            if not statement and isinstance(parent, (ast.stmt, ast.comprehension)):
                statement = type(parent).__name__
            parent = parents.get(parent)
        return ".".join(reversed(scopes))[:200] or "<module>", statement or "<expression>"

    records = []
    counts = {}
    calls = unclassified = ordinary_name_stores = 0

    def emit(node, kind, target, callee=""):
        owner, statement = context(node)
        records.append((node.lineno, node.col_offset, node.end_lineno, node.end_col_offset,
                        kind, owner, statement, target[:200], callee[:200]))
        counts[kind] = counts.get(kind, 0) + 1

    for node in nodes:
        if isinstance(node, ast.Call):
            calls += 1
            callee = spelling(node.func)
            tail = callee.rsplit(".", 1)[-1]
            kind = tails.get(tail)
            if kind is not None:
                pass
            elif callee in aliases:
                kind = "possible_mutator_alias"
            elif not callee or (isinstance(node.func, ast.Attribute) and
                                not spelling(node.func.value)):
                kind = "computed_callee_or_receiver"
            else:
                unclassified += 1
                continue
            emit(node, kind, mutation_shape(node.func), callee)
        elif isinstance(node, (ast.Attribute, ast.Subscript, ast.Name)) and isinstance(node.ctx, (ast.Store, ast.Del)):
            parent = parents.get(node)
            shape = "attribute" if isinstance(node, ast.Attribute) else (
                "subscript" if isinstance(node, ast.Subscript) else "name")
            if isinstance(node.ctx, ast.Del):
                kind = shape + "_delete"
            elif isinstance(parent, ast.AugAssign):
                kind = shape + "_augassign"
            elif shape == "name":
                ordinary_name_stores += 1
                continue
            elif isinstance(parent, ast.AnnAssign) and parent.value is None:
                kind = shape + "_annotation_only"
            else:
                kind = shape + "_store"
            emit(node, kind, mutation_shape(node))
    # Equal lexical records retain multiplicity via ordinal, not set semantics.
    ordered = []
    previous = None
    ordinal = 0
    for rec in sorted(records):
        ordinal = ordinal + 1 if rec == previous else 0
        ordered.append([*rec, ordinal])
        previous = rec
    assert len(ordered) == sum(counts.values())
    assert calls == unclassified + sum(counts.get(k, 0) for k in (
        *MUTATION_GRAMMAR, "possible_mutator_alias", "computed_callee_or_receiver"))
    return {"call_count": calls, "unclassified_calls": unclassified,
            "ordinary_name_stores": ordinary_name_stores,
            "counts": counts, "sites": ordered}


def mutation_inventory(root):
    """Nonexecuting full tracked Python inventory, pinned to current HEAD."""
    commit = git(root, "rev-parse", "HEAD").decode().strip()
    tree = git(root, "rev-parse", commit + "^{tree}").decode().strip()
    rows = []
    for entry in git(root, "ls-tree", "-r", "-l", "-z", "--full-tree", commit).split(b"\0"):
        if not entry:
            continue
        header, path = entry.split(b"\t", 1)
        path = path.decode("utf-8", "surrogateescape")
        if not path.endswith((".py", ".pyi")):
            continue
        mode, kind, oid, size = header.decode("ascii").split()
        assert kind == "blob" and mode in {"100644", "100755"}
        length = int(size)
        assert 0 <= length <= MAX_BLOB
        prefix = path.split("/")[0]
        scope = ("tests" if prefix == "tests" else
                 "tools_and_research" if prefix in {"tools", "scripts", "docs", "examples", "research"}
                 else "other_tracked_python")
        rows.append({"path": path, "mode": mode, "blob": oid, "size": length, "scope": scope})
    assert len(rows) <= MAX_FILES and len({r["path"] for r in rows}) == len(rows)
    requested = {r["blob"]: r["size"] for r in rows}
    assert sum(requested.values()) <= MAX_TOTAL
    stream = io.BytesIO(git(root, "cat-file", "--batch",
                            data=b"".join(oid.encode("ascii") + b"\n" for oid in requested)))
    objects = {}
    for oid, length in requested.items():
        assert stream.readline().decode("ascii").split() == [oid, "blob", str(length)]
        raw = stream.read(length)
        assert len(raw) == length and stream.read(1) == b"\n"
        assert hashlib.sha1(b"blob " + str(length).encode("ascii") + b"\0" + raw).hexdigest() == oid
        objects[oid] = raw
    assert not stream.read(1)
    totals = {}
    scope_totals = {}
    count_so_far = 0
    for row in rows:
        raw = objects[row["blob"]]
        encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
        # Parse failure is a failing gate; never silently omit a source.
        result = mutation_sites(raw.decode(encoding), row["path"])
        row.update(result)
        count_so_far += len(row["sites"])
        assert count_so_far <= MUTATION_MAX_ROWS
        row["ast_status"] = "parsed"
        row["site_sha256"] = hashlib.sha256(json.dumps(
            row["sites"], ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest()
        by_scope = scope_totals.setdefault(row["scope"], {})
        for kind, count in row["counts"].items():
            totals[kind] = totals.get(kind, 0) + count
            by_scope[kind] = by_scope.get(kind, 0) + count
    rows.sort(key=lambda r: r["path"])
    count = sum(totals.values())
    assert count == count_so_far == sum(len(r["sites"]) for r in rows)
    # A compact commitment to the unabridged per-path ordered record arrays.
    ledger = [[r["path"], r["blob"], r["site_sha256"]] for r in rows]
    return {"schema": "ae46/p7.1b/mutation-candidates/v1", "commit": commit, "tree": tree,
            "python_files": len(rows), "unique_blob_bytes": sum(requested.values()),
            "grammar": MUTATION_GRAMMAR, "call_family_precedence": list(MUTATION_GRAMMAR),
            "fields": MUTATION_FIELDS, "total_sites": count,
            "call_count": sum(r["call_count"] for r in rows),
            "unclassified_calls": sum(r["unclassified_calls"] for r in rows),
            "ordinary_name_stores": sum(r["ordinary_name_stores"] for r in rows),
            "counts": totals, "scope_counts": scope_totals,
            "ledger_sha256": hashlib.sha256(json.dumps(ledger, ensure_ascii=True,
                 separators=(",", ":")).encode("ascii")).hexdigest(),
            "limitations": ["syntactic candidates, not receiver identity, effects or reach",
                "ordinary Name Store counted separately; imports and definitions are not Name Store",
                "computed/indexed/descriptor and native effects may be absent from grammar",
                "alias propagation is scope-insensitive; no interprocedural resolution or generated source",
                "all other calls remain unclassified; target lexical shapes truncated, exact blob and span retained"],
            "rows": rows}


def test_p7_1b_explicit_target_and_call_controls():
    source = """obj.field = value
obj.items[0] += 1
x += 2
del obj.field, obj.items[0], x
a, obj.attr = pair
for obj.key in items:
    pass
with ctx() as obj.resource:
    pass
obj.annotated: T
g.add_edge(a, b)
g.edges.append(e)
getattr(g, 'add_edge')(a, b)
unrelated()
"""
    r = mutation_sites(source, "control.py")
    assert r["counts"] == {"attribute_store": 4, "subscript_augassign": 1,
        "name_augassign": 1, "attribute_delete": 1, "subscript_delete": 1,
        "name_delete": 1, "attribute_annotation_only": 1, "graph_method": 1,
        "collection_method": 1, "computed_callee_or_receiver": 1,
        "dynamic_lookup_or_execution": 1}
    assert r["call_count"] == 6 and r["unclassified_calls"] == 2
    assert r["ordinary_name_stores"] == 1
    assert any(s[0] == 6 and s[6] == "For" for s in r["sites"])
    assert any(s[0] == 8 and s[6] == "With" for s in r["sites"])
    assert len([s for s in r["sites"] if s[0] == 13]) == 2


def test_p7_1b_alias_multiplicity_and_scope_control():
    source = """from operator import setitem as put_value
op = g.add_edge
alias = op
def inner():
    alias(a, b)
    put_value(data, k, v)
    g.nodes[0].append(x)
    handlers[k](x)
    g.remove(x)
    local = 1
    return alias(a, b)
alias = unrelated
alias(a, b)
"""
    r = mutation_sites(source, "alias.py")
    assert r["counts"] == {"possible_mutator_alias": 4, "collection_method": 2,
                           "computed_callee_or_receiver": 1}
    assert r["call_count"] == 7 and r["unclassified_calls"] == 0
    assert sum(s[4] == "possible_mutator_alias" and s[5] == "inner" for s in r["sites"]) == 3
    # Deliberately retain scope-insensitive alias after reassignment; not a resolved call.
    assert any(s[0] == 13 and s[4] == "possible_mutator_alias" for s in r["sites"])
    assert mutation_sites(source, "alias.py") == r
    try:
        mutation_sites("def broken(:", "invalid.py")
    except SyntaxError:
        pass
    else:
        raise AssertionError("parse failure must not be silently omitted")


def test_p7_1b_pinned_mutation_census(record_testsuite_property):
    original_record=record_testsuite_property
    captured={}
    def record_testsuite_property(name,value):
        if name.startswith("oi10_p7_1d_"):
            p36_capture(captured,name,value)
        original_record(name,value)
    report = mutation_inventory(ROOT)
    assert report["python_files"] == 1466
    assert report["commit"] == git(ROOT, "rev-parse", "HEAD").decode().strip()
    assert report["tree"] == git(ROOT, "rev-parse", "HEAD^{tree}").decode().strip()
    rows = {r["path"]: r for r in report["rows"]}
    assert len(rows) == report["python_files"]
    model = rows["graph_engine/model/semantic_graph.py"]
    assert model["blob"] == "b174b838bec42b8a34f721afc0b52ee8824dd975"
    assert model["counts"].get("collection_method", 0) > 0
    assert all(len(r["sites"]) == sum(r["counts"].values()) for r in rows.values())
    assert report["total_sites"] > 0
    encoded = json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(encoded.encode("ascii")) <= MUTATION_MAX_EVIDENCE_BYTES
    raw = encoded.encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    record_testsuite_property("oi10_p7_1b_mutation_candidates_transport",
        json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    triage = mutation_route_triage(report)
    assert triage["source_reviewed"] == 13
    assert triage["routed"] == report["total_sites"]
    assert triage["runtime_qualified"] == 0
    summary = json.dumps(triage, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(summary.encode("ascii")) <= TRIAGE_MAX_SUMMARY_BYTES
    record_testsuite_property("oi10_p7_1b_mutation_route_triage", summary)
    # Current census/triage above includes the new module. The exact historical
    # population below is a separately reconstructed evidence view.
    report = p732_historical_mutation(report)
    effects = verify_graph_effect_ledger(ROOT, report)
    record_testsuite_property("oi10_p7_1b_graph_effect_routes",
        json.dumps(effects, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    audit_effects = verify_audit_effect_ledger(ROOT, report)
    audit_summary = json.dumps(audit_effects, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(audit_summary.encode("ascii")) <= TRIAGE_MAX_SUMMARY_BYTES
    record_testsuite_property("oi10_p7_1b_audit_effect_routes", audit_summary)
    remaining_effects = verify_remaining_effect_ledgers(ROOT, report)
    remaining_summary = json.dumps(remaining_effects, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(remaining_summary.encode("ascii")) <= TRIAGE_MAX_SUMMARY_BYTES
    record_testsuite_property("oi10_p7_1b_remaining_effect_routes", remaining_summary)
    current_construction_rows=[]
    closure = verify_p7_1b_closure(ROOT, report, current_construction_rows=current_construction_rows)
    closure_summary = json.dumps(closure, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(closure_summary.encode("ascii")) <= TRIAGE_MAX_SUMMARY_BYTES
    record_testsuite_property("oi10_p7_1b_consolidated_closure", closure_summary)
    alias_summary, alias_transport, route_summary, route_transport, boundary_summary, boundary_transport, operation_dispositions, import_summary, import_transport, graph_summary, graph_transport, reach_summary, reach_transport, service_evidence, complete_summary, complete_shards, expanded_summary, expanded_transport, expanded_reach_summary, expanded_reach_transport, context_summary, context_shards, cycle_transport, tier_summary, tier_transports, sensitivity_summary, sensitivity_transport, joint_summary, joint_transport, caller_summary, owner_transport, caller_shards, path_summary, path_shards, binding_summary, binding_shards, receiver_summary, receiver_shards, factory_summary, factory_shards, parameter_summary, parameter_shards, instance_summary, instance_shards, inheritance_summary, inheritance_shards, closure_summary, closure_shards, all_class_summary, all_class_shards, receiver_candidate_summary, receiver_candidate_shards, field_summary, field_shards, origin_summary, origin_shards, ancestry_summary, ancestry_shards, base_summary, base_shards, reexport_summary, reexport_shards, assignment_summary, assignment_shards, nested_summary, nested_shards, residual_summary, residual_shards, external_summary, external_shards, original_summary, original_shards, reconcile_summary, reconcile_shards, provenance_summary, provenance_shards, ownership_summary, super_summary = verify_p7_1c_alias_population(ROOT, report)
    record_testsuite_property("oi10_p7_1d_35_super_call_summary", json.dumps(super_summary, sort_keys=True, separators=(",",":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_34_raw_owner_summary", json.dumps(ownership_summary, sort_keys=True, separators=(",",":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_33_provenance_summary", json.dumps(provenance_summary, sort_keys=True, separators=(",",":"), ensure_ascii=True))
    for i, shard in enumerate(provenance_shards):
        record_testsuite_property("oi10_p7_1d_33_provenance_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_32_reconciliation_summary", json.dumps(reconcile_summary, sort_keys=True, separators=(",",":"), ensure_ascii=True))
    for i, shard in enumerate(reconcile_shards):
        record_testsuite_property("oi10_p7_1d_32_reconciliation_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_31_original_summary", json.dumps(original_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(original_shards):
        record_testsuite_property("oi10_p7_1d_31_original_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_30_external_summary", json.dumps(external_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(external_shards):
        record_testsuite_property("oi10_p7_1d_30_external_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_29_residual_summary", json.dumps(residual_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(residual_shards):
        record_testsuite_property("oi10_p7_1d_29_residual_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_28_nested_summary", json.dumps(nested_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(nested_shards):
        record_testsuite_property("oi10_p7_1d_28_nested_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_27_assignment_summary", json.dumps(assignment_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(assignment_shards):
        record_testsuite_property("oi10_p7_1d_27_assignment_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_26_reexport_summary", json.dumps(reexport_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(reexport_shards):
        record_testsuite_property("oi10_p7_1d_26_reexport_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_25_base_summary", json.dumps(base_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(base_shards):
        record_testsuite_property("oi10_p7_1d_25_base_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_24_ancestry_summary", json.dumps(ancestry_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(ancestry_shards):
        record_testsuite_property("oi10_p7_1d_24_ancestry_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_23_origin_summary", json.dumps(origin_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(origin_shards):
        record_testsuite_property("oi10_p7_1d_23_origin_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_22_field_summary", json.dumps(field_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(field_shards):
        record_testsuite_property("oi10_p7_1d_22_field_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_21_receiver_candidate_summary", json.dumps(receiver_candidate_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(receiver_candidate_shards):
        record_testsuite_property("oi10_p7_1d_21_receiver_candidate_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_20_all_class_summary", json.dumps(all_class_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(all_class_shards):
        record_testsuite_property("oi10_p7_1d_20_all_class_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_19_closure_summary", json.dumps(closure_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(closure_shards):
        record_testsuite_property("oi10_p7_1d_19_closure_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_18_inheritance_summary", json.dumps(inheritance_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(inheritance_shards):
        record_testsuite_property("oi10_p7_1d_18_inheritance_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_17_instance_summary", json.dumps(instance_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(instance_shards):
        record_testsuite_property("oi10_p7_1d_17_instance_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_16_parameter_summary", json.dumps(parameter_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(parameter_shards):
        record_testsuite_property("oi10_p7_1d_16_parameter_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_15_factory_summary", json.dumps(factory_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(factory_shards):
        record_testsuite_property("oi10_p7_1d_15_factory_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_14_receiver_summary", json.dumps(receiver_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(receiver_shards):
        record_testsuite_property("oi10_p7_1d_14_receiver_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_13_binding_summary", json.dumps(binding_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(binding_shards):
        record_testsuite_property("oi10_p7_1d_13_binding_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_12_path_summary", json.dumps(path_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for i, shard in enumerate(path_shards):
        record_testsuite_property("oi10_p7_1d_12_path_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_11_caller_summary", json.dumps(caller_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_11_owner_transport", owner_transport)
    for i, shard in enumerate(caller_shards):
        record_testsuite_property("oi10_p7_1d_11_caller_transport_%02d" % i, shard)
    record_testsuite_property("oi10_p7_1d_10_joint_summary", json.dumps(joint_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_10_joint_transport", joint_transport)
    record_testsuite_property("oi10_p7_1d_9_sensitivity_summary", json.dumps(sensitivity_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_9_sensitivity_transport", sensitivity_transport)
    record_testsuite_property("oi10_p7_1d_8_context_graph_summary", json.dumps(tier_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_8_module_direct_transport", tier_transports[0])
    record_testsuite_property("oi10_p7_1d_8_no_function_transport", tier_transports[1])
    record_testsuite_property("oi10_p7_1d_7_expanded_reach_summary", json.dumps(expanded_reach_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_7_expanded_reach_transport", expanded_reach_transport)
    record_testsuite_property("oi10_p7_1d_7_context_summary", json.dumps(context_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for ordinal, shard in enumerate(context_shards):
        record_testsuite_property(f"oi10_p7_1d_7_context_transport_{ordinal:02d}", shard)
    record_testsuite_property("oi10_p7_1d_7_cycle_witness_transport", cycle_transport)
    record_testsuite_property("oi10_p7_1d_6_complete_summary", json.dumps(complete_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    for ordinal, shard in enumerate(complete_shards):
        record_testsuite_property(f"oi10_p7_1d_6_complete_transport_{ordinal:02d}", shard)
    record_testsuite_property("oi10_p7_1d_6_expanded_graph_summary", json.dumps(expanded_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_6_expanded_graph_transport", expanded_transport)
    record_testsuite_property("oi10_p7_1d_5_reach_summary", json.dumps(reach_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_5_reach_transport", reach_transport)
    record_testsuite_property("oi10_p7_1d_5_full_graph_service", json.dumps(service_evidence, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_4_file_graph_summary", json.dumps(graph_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_4_file_graph_transport", graph_transport)
    record_testsuite_property("oi10_p7_1d_3_import_consumer_summary", json.dumps(import_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_3_import_consumer_transport", import_transport)
    record_testsuite_property("oi10_p7_1d_2_operation_dispositions", json.dumps(operation_dispositions, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_1_boundary_summary", json.dumps(boundary_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1d_1_boundary_transport", boundary_transport)
    encoded_alias_summary = json.dumps(alias_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(encoded_alias_summary.encode("ascii")) <= TRIAGE_MAX_SUMMARY_BYTES
    record_testsuite_property("oi10_p7_1c_alias_ownership_summary", encoded_alias_summary)
    record_testsuite_property("oi10_p7_1c_alias_ownership_ledger_transport", alias_transport)
    encoded_route_summary = json.dumps(route_summary, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(encoded_route_summary.encode("ascii")) <= TRIAGE_MAX_SUMMARY_BYTES
    record_testsuite_property("oi10_p7_1c_2_ownership_route_summary", encoded_route_summary)
    record_testsuite_property("oi10_p7_1c_2_ownership_route_transport", route_transport)
    record_testsuite_property("oi10_p7_1c_3_candidate_scope", json.dumps({
        "schema": "ae46/p7.1c.3/candidate-scope/v1",
        "fields": ["path", "blob", "paired_slots", "probe_or_deferral", "slots_targeted"],
        "rows": P7_1C_3_SCOPE, "source_files": 21, "candidate_probe_files": 16,
        "slots_targeted": 17, "runtime_qualified_by_scope_record": 0,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    record_testsuite_property("oi10_p7_1c_4_candidate_scope", json.dumps({
        "schema": "ae46/p7.1c.4/candidate-scope/v1",
        "fields": ["path", "blob", "paired_slots", "prior_targeted_slots", "new_targeted_slots", "probe", "scope_or_deferral"],
        "rows": P7_1C_4_SCOPE, "source_files": 58, "paired_slots": 71,
        "new_probe_files": 9, "new_targeted_slots": 11,
        "cumulative_targeted_slots": 28, "runtime_qualified_by_scope_record": 0,
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
    f1_manifest=p71f1_load_manifest(ROOT)
    f1_result=p71f1_verify_source_join(
        current_construction_rows,report["rows"],
        json.loads(decode_mutation_transport(json.loads(alias_transport))),
        json.loads(decode_mutation_transport(json.loads(boundary_transport))),
        f1_manifest)
    f1_value=json.dumps(f1_result,sort_keys=True,separators=(",",":"),ensure_ascii=True)
    p71f2_verify_f1_receipt("oi10_p7_1f_1_source_reconciliation",f1_value,p71f2_load_manifest(ROOT))
    f3_manifest=p71f3_load_manifest(ROOT)
    p71f3_verify_receipt("oi10_p7_1f_1_source_reconciliation",f1_value,f3_manifest)
    original_record("oi10_p7_1f_1_source_reconciliation",f1_value)
    closure=p36_verify_cumulative(captured,p36_load_manifest(ROOT))
    d_value=json.dumps(closure,sort_keys=True,separators=(",",":"),ensure_ascii=True)
    p71f3_verify_receipt("oi10_p7_1d_36_closure_summary",d_value,f3_manifest)
    original_record("oi10_p7_1d_36_closure_summary",d_value)



def test_p7_1b_git_tree_not_workspace_control(tmp_path):
    git(tmp_path, "init", "-q", "--template=")
    git(tmp_path, "config", "user.name", "Synthetic census control")
    git(tmp_path, "config", "user.email", "synthetic@example.invalid")
    source = "obj.x = 1\ng.add_edge(a, b)\n"
    (tmp_path / "a.py").write_text(source, encoding="utf-8")
    (tmp_path / "b.py").write_text(source, encoding="utf-8")
    (tmp_path / "not_python.txt").write_text("obj.y = 2", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "-c", "commit.gpgsign=false", "commit", "-qm", "census fixture")
    (tmp_path / "a.py").write_text("obj.x = 2\nobj.y = 3\n", encoding="utf-8")
    report = mutation_inventory(tmp_path)
    assert report["python_files"] == 2 and report["total_sites"] == 4
    assert report["unique_blob_bytes"] == len(source.encode("utf-8"))
    assert report["counts"] == {"attribute_store": 2, "graph_method": 2}
    assert [r["path"] for r in report["rows"]] == ["a.py", "b.py"]
    assert report["rows"][0]["blob"] == report["rows"][1]["blob"]
    assert report == mutation_inventory(tmp_path)

# The inner v1 census is unchanged; transport is a separate, bounded envelope.
MUTATION_TRANSPORT_SCHEMA = "ae46/p7.1b/mutation-transport/v1"
MUTATION_MAX_BASE64_BYTES = 1024 * 1024


def encode_mutation_transport(raw):
    if type(raw) is not bytes or not 0 < len(raw) <= MUTATION_MAX_EVIDENCE_BYTES:
        raise ValueError("invalid census byte length")
    payload = base64.b64encode(zlib.compress(raw, 9)).decode("ascii")
    if len(payload) > MUTATION_MAX_BASE64_BYTES:
        raise ValueError("mutation transport exceeds encoded capacity")
    return {"schema": MUTATION_TRANSPORT_SCHEMA, "encoding": "zlib+base64",
            "raw_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "payload": payload}


def decode_mutation_transport(envelope):
    """Return exact bytes, or fail closed; never inflate without a bound."""
    if type(envelope) is not dict or set(envelope) != {
            "schema", "encoding", "raw_bytes", "sha256", "payload"}:
        raise ValueError("invalid transport fields")
    if envelope["schema"] != MUTATION_TRANSPORT_SCHEMA or envelope["encoding"] != "zlib+base64":
        raise ValueError("unsupported transport")
    length, digest, payload = envelope["raw_bytes"], envelope["sha256"], envelope["payload"]
    if type(length) is not int or not 0 < length <= MUTATION_MAX_EVIDENCE_BYTES:
        raise ValueError("invalid declared census byte length")
    if type(digest) is not str or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("invalid census digest")
    if type(payload) is not str or not 0 < len(payload) <= MUTATION_MAX_BASE64_BYTES:
        raise ValueError("invalid encoded census byte length")
    try:
        compressed = base64.b64decode(payload, validate=True)
        if base64.b64encode(compressed).decode("ascii") != payload:
            raise ValueError("noncanonical base64")
        inflater = zlib.decompressobj()
        raw = inflater.decompress(compressed, length + 1)
    except (ValueError, binascii.Error, zlib.error) as exc:
        raise ValueError("invalid compressed census") from exc
    if len(raw) != length or not inflater.eof or inflater.unconsumed_tail or inflater.unused_data:
        raise ValueError("incomplete, trailing or oversized compressed census")
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("census digest mismatch")
    return raw


def test_p7_1b_transport_exact_roundtrip():
    raw = b'{"a":[1,2],"b":"\\u00e9"}'
    envelope = encode_mutation_transport(raw)
    assert envelope == encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    assert envelope["raw_bytes"] == len(raw)
    assert envelope["sha256"] == hashlib.sha256(raw).hexdigest()


def test_p7_1b_transport_rejects_malformed_and_oversized():
    raw = b"x" * 4096
    envelope = encode_mutation_transport(raw)
    compressed = base64.b64decode(envelope["payload"])
    bad = (
        {**envelope, "raw_bytes": 1},  # expansion exceeds declared bound
        {**envelope, "raw_bytes": MUTATION_MAX_EVIDENCE_BYTES + 1},
        {**envelope, "raw_bytes": True},
        {**envelope, "sha256": "0" * 64},
        {**envelope, "payload": "!" * 4},
        {**envelope, "payload": "A" * (MUTATION_MAX_BASE64_BYTES + 1)},
        {**envelope, "payload": base64.b64encode(compressed[:-1]).decode("ascii")},
        {**envelope, "payload": base64.b64encode(compressed + b"x").decode("ascii")},
        {**envelope, "payload": base64.b64encode(compressed + compressed).decode("ascii")},
        {**envelope, "payload": base64.b64encode(b"not zlib").decode("ascii")},
        {**envelope, "schema": "unknown"},
        {**envelope, "encoding": "unknown"},
        {**envelope, "extra": 1},
    )
    for invalid in bad:
        try:
            decode_mutation_transport(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid census envelope accepted")
    for invalid in (b"", b"x" * (MUTATION_MAX_EVIDENCE_BYTES + 1),
                    hashlib.shake_256(b"transport capacity control").digest(MUTATION_MAX_BASE64_BYTES)):
        try:
            encode_mutation_transport(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid census size accepted")


# P7.1b next gate: exhaustive lexical routing, deliberately not effect resolution.
TRIAGE_SCHEMA = "ae46/p7.1b/route-triage/v1"
TRIAGE_MAX_SUMMARY_BYTES = 48 * 1024
TRIAGE_SOURCE_REVIEW = {
    ("graph_engine/model/semantic_graph.py", "b174b838bec42b8a34f721afc0b52ee8824dd975"): {
        122: ("collection_method", "self.nodes.append", "graph_record_retention"),
        168: ("collection_method", "missing_nodes.append", "local_diagnostic"),
        173: ("collection_method", "missing_nodes.append", "local_diagnostic"),
        178: ("computed_callee_or_receiver", "join", "nonmutating_string_join"),
        188: ("collection_method", "self.edges.append", "graph_record_retention"),
    },
    ("audit_engine/semantic_audit/graph/builder.py", "deea00b87f0e32bc851ff7122375936d40863f5d"): {
        17: ("attribute_store", "", "builder_instance_initialization"),
        28: ("graph_method", "self.graph.add_node", "graph_mutation_invocation"),
        49: ("graph_method", "self.graph.add_node", "graph_mutation_invocation"),
        84: ("graph_method", "self.graph.add_edge", "graph_mutation_invocation"),
        138: ("graph_method", "self.graph.add_node", "graph_mutation_invocation"),
        151: ("graph_method", "self.graph.add_edge", "graph_mutation_invocation"),
    },
    ("audit_engine/semantic_audit/graph/analysis/memory.py", "ae0977ccddbb861de731976eb3fe9f1589b68707"): {
        41: ("attribute_store", "", "registry_initialization"),
        50: ("subscript_store", "", "retained_result_insertion"),
    },
}


def triage_digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=True,
                          separators=(",", ":")).encode("ascii")).hexdigest()


def triage_component(path, scope):
    if scope == "tests":
        return "test_infrastructure"
    if scope == "tools_and_research":
        return "tools_and_research"
    if path.startswith("graph_engine/"):
        return "neutral_graph_engine"
    if path.startswith("audit_engine/semantic_audit/graph/backend/"):
        return "graph_backend_boundary"
    if path.startswith("audit_engine/semantic_audit/graph/analysis/"):
        return "graph_analysis"
    if path.startswith("audit_engine/semantic_audit/graph/"):
        return "audit_graph_integration"
    if path.startswith("audit_engine/"):
        return "other_audit_engine"
    return "other_tracked_python"


def triage_receiver(site):
    # A lexical receiver hint is not heap ownership or alias resolution.
    kind, shape = site[4], site[7]
    if kind == "possible_mutator_alias":
        return "alias_unresolved"
    if kind == "computed_callee_or_receiver":
        return "computed_unresolved"
    if kind == "dynamic_lookup_or_execution":
        return "dynamic_unresolved"
    if shape == "self" or shape.startswith(("self.", "self[]")):
        return "self_spelling"
    if shape == "cls" or shape.startswith(("cls.", "cls[]")):
        return "cls_spelling"
    if "." in shape or "[]" in shape:
        return "other_qualified_spelling"
    return "unqualified_or_other_spelling"


def mutation_route_triage(report):
    """Route every measured occurrence, preserving unresolved effects explicitly."""
    rows = report["rows"]
    assert len(rows) == report["python_files"]
    paths = [r["path"] for r in rows]
    assert paths == sorted(paths) and len(paths) == len(set(paths))
    ledger = []
    route_rows = []
    routes = Counter()
    roles = Counter()
    kinds = Counter()
    scopes = {}
    reviewed_keys = set()
    for row in rows:
        sites = row["sites"]
        assert row["ast_status"] == "parsed"
        assert all(len(site) == 10 for site in sites)
        assert len({tuple(site) for site in sites}) == len(sites)
        assert triage_digest(sites) == row["site_sha256"]
        row_counts = Counter(site[4] for site in sites)
        assert row_counts == row["counts"]
        kinds.update(row_counts)
        scopes.setdefault(row["scope"], Counter()).update(row_counts)
        assert row["call_count"] == row["unclassified_calls"] + sum(
            row_counts[k] for k in (*MUTATION_GRAMMAR, "possible_mutator_alias",
                                    "computed_callee_or_receiver"))
        ledger.append([row["path"], row["blob"], row["site_sha256"]])
        component = triage_component(row["path"], row["scope"])
        known = TRIAGE_SOURCE_REVIEW.get((row["path"], row["blob"]), {})
        labels = []
        for site in sites:
            kind = site[4]
            receiver = triage_receiver(site)
            role = "effect_unresolved"
            if site[0] in known:
                expected_kind, expected_callee, observed_role = known[site[0]]
                if (kind, site[8]) == (expected_kind, expected_callee):
                    key = (row["path"], row["blob"], site[0])
                    assert key not in reviewed_keys
                    reviewed_keys.add(key)
                    role = observed_role
            labels.append([component, kind, receiver, role])
            routes["|".join((component, kind, receiver))] += 1
            roles[role] += 1
        route_rows.append([row["path"], row["blob"], row["site_sha256"],
                           triage_digest(labels)])
    assert triage_digest(ledger) == report["ledger_sha256"]
    assert kinds == report["counts"]
    assert scopes == report["scope_counts"]
    total = sum(routes.values())
    assert total == sum(roles.values()) == report["total_sites"]
    assert sum(r["call_count"] for r in rows) == report["call_count"]
    assert sum(r["unclassified_calls"] for r in rows) == report["unclassified_calls"]
    assert sum(r["ordinary_name_stores"] for r in rows) == report["ordinary_name_stores"]
    unresolved = roles["effect_unresolved"]
    reviewed = len(reviewed_keys)
    assert reviewed + unresolved == total
    return {"schema": TRIAGE_SCHEMA, "commit": report["commit"], "tree": report["tree"],
            "census_ledger_sha256": report["ledger_sha256"],
            "route_label_ledger_sha256": triage_digest(route_rows),
            "routed": total, "source_reviewed": reviewed,
            "effect_unresolved": unresolved, "runtime_qualified": 0,
            "unclassified_calls_outside_population": report["unclassified_calls"],
            "ordinary_name_stores_outside_population": report["ordinary_name_stores"],
            "route_counts": dict(sorted(routes.items())),
            "role_counts": dict(sorted(roles.items())),
            "limitations": ["lexical routing only; no receiver or ownership resolution",
                "source-reviewed roles bound to exact path/blob/line/kind/callee",
                "all other effects remain unresolved; no runtime qualification"]}


def triage_fixture_report():
    result = mutation_sites("self.graph.add_edge(a, b)\nitems.append(x)\nx += 1\nunknown()\n", "tests/control.py")
    row = {**result, "path": "tests/control.py", "blob": "0" * 40,
           "scope": "tests", "ast_status": "parsed",
           "site_sha256": triage_digest(result["sites"])}
    return {"rows": [row], "python_files": 1, "commit": "1" * 40, "tree": "2" * 40,
            "ledger_sha256": triage_digest([[row["path"], row["blob"], row["site_sha256"]]]),
            "counts": result["counts"], "scope_counts": {"tests": result["counts"]},
            "total_sites": len(result["sites"]), "call_count": result["call_count"],
            "unclassified_calls": result["unclassified_calls"],
            "ordinary_name_stores": result["ordinary_name_stores"]}


def test_p7_1b_triage_conservation_and_repeatability():
    report = triage_fixture_report()
    triage = mutation_route_triage(report)
    assert triage == mutation_route_triage(report)
    assert triage["routed"] == triage["effect_unresolved"] == 3
    assert triage["source_reviewed"] == triage["runtime_qualified"] == 0
    assert triage["unclassified_calls_outside_population"] == 1
    assert triage["route_counts"] == {
        "test_infrastructure|graph_method|self_spelling": 1,
        "test_infrastructure|collection_method|other_qualified_spelling": 1,
        "test_infrastructure|name_augassign|unqualified_or_other_spelling": 1,
    }


def test_p7_1b_triage_rejects_population_tampering():
    valid = triage_fixture_report()
    row = valid["rows"][0]
    for invalid in (
        {**valid, "total_sites": 4},
        {**valid, "ledger_sha256": "0" * 64},
        {**valid, "rows": [{**row, "site_sha256": "0" * 64}]},
        {**valid, "rows": [{**row, "sites": row["sites"][:-1]}]},
        {**valid, "rows": [{**row, "counts": {"graph_method": 3}}]},
        {**valid, "unclassified_calls": 0},
    ):
        try:
            mutation_route_triage(invalid)
        except AssertionError:
            pass
        else:
            raise AssertionError("tampered mutation population accepted")

# Frozen graph-specific cohort. Source-visible routes are not runtime effects.
EFFECT_BASE = "dbf10f7ccc0c6ba366f1bfaea259665ff5309025"
EFFECT_BASE_LEDGER = "9cdcaf416e9ed322294acbcdbcc2aed4d05b9ce16f6c3a241980164d522c72b1"
EFFECT_LEDGER_PATH = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Graph-Effect-Routes-50027340657.json"
EFFECT_PREFIXES = ("graph_engine/", "audit_engine/semantic_audit/graph/")
EFFECT_NATIVE = {
    "graph_tool_adapter.py": ("native.", "node_props[][]", "edge_props[][]"),
    "igraph_adapter.py": ("native.",),
    "snap_adapter.py": ("native.",),
    "networkx_adapter.py": ("self.graph.",),
    "scipy_adapter.py": ("self.matrix.", "self.matrix_csc."),
}
EFFECT_METRICS = ("self._metrics", "self._adjacency_metrics", "self._transport_metrics",
                  "self._last_query_native_metrics")
EFFECT_RESOURCE = {"write", "writelines", "write_bytes", "write_text", "flush", "mkdir",
                   "unlink", "rmdir", "rename", "close", "terminate", "kill", "send",
                   "sendall", "commit", "rollback", "execute", "executemany", "executescript"}


def effect_route_rows(source, row):
    """Classify source-visible effect routes; unresolved is a valid disposition.

    No interprocedural, descriptor, native runtime, escape or authority proof.
    A fresh initializer is a lexical observation, not guaranteed exclusivity.
    """
    tree = ast.parse(source, filename=row["path"])
    nodes = list(ast.walk(tree))
    parents = {child: parent for parent in nodes for child in ast.iter_child_nodes(parent)}
    def owner(node):
        parent = parents.get(node)
        while parent is not None:
            if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                return parent
            parent = parents.get(parent)
        return tree
    def coords(node):
        return (node.lineno, node.col_offset, node.end_lineno, node.end_col_offset)
    by_span = {}
    bound = set()
    for node in nodes:
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bound.add(node.id)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bound.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            bound.update(a.asname or a.name.split(".")[0] for a in node.names)
        if isinstance(node, (ast.Call, ast.Name, ast.Attribute, ast.Subscript)):
            by_span.setdefault(coords(node), []).append(node)
    local_writes = {}
    for node in nodes:
        if isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            local_writes.setdefault((owner(node), node.id), []).append(node)
    # A unique prior direct initializer in the same function, not a dataflow proof.
    def initializer(node, name):
        scope = owner(node)
        if not isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return None
        if any(isinstance(n, (ast.Global, ast.Nonlocal)) and name in n.names
               for n in ast.walk(scope)):
            return None
        if any(isinstance(n, ast.arg) and n.arg == name for n in ast.walk(scope)):
            return None
        stores = local_writes.get((scope, name), ())
        if len(stores) != 1 or stores[0].lineno >= node.lineno:
            return None
        statement = parents.get(stores[0])
        if not isinstance(statement, (ast.Assign, ast.AnnAssign)):
            return None
        value = statement.value
        if isinstance(value, (ast.List, ast.Dict, ast.Set, ast.ListComp, ast.DictComp, ast.SetComp)):
            return statement.lineno
        if isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and (
                value.func.id in {"list", "dict", "set"} and value.func.id not in bound):
            return statement.lineno
        return None
    reviewed = TRIAGE_SOURCE_REVIEW.get((row["path"], row["blob"]), {})
    native = EFFECT_NATIVE.get(row["path"].rsplit("/", 1)[-1], ())
    labels = []
    for site in row["sites"]:
        kind, shape, callee = site[4], site[7], site[8]
        candidates = [n for n in by_span[tuple(site[:4])] if (
            isinstance(n, ast.Call) if kind in (*MUTATION_GRAMMAR, "possible_mutator_alias",
                "computed_callee_or_receiver") else isinstance(n, (ast.Name, ast.Attribute, ast.Subscript))
                and isinstance(n.ctx, (ast.Store, ast.Del)))]
        assert len(candidates) == 1, (row["path"], site, len(candidates))
        node = candidates[0]
        role, basis = "effect_unresolved", 0
        prior = reviewed.get(site[0])
        if prior is not None and (kind, callee) == prior[:2]:
            role, basis = prior[2], site[0]
        elif any(shape == p or shape.startswith((p + "[", p + ".")) for p in EFFECT_METRICS):
            role, basis = "instance_metric_state_route", site[0]
        elif native and ("backend/" in row["path"]) and (
                kind == "graph_method" or kind.startswith("subscript_") or kind == "collection_method") and (
                any(shape.startswith(p) for p in native)):
            role, basis = "native_projection_operation_route", site[0]
        elif isinstance(node, (ast.Attribute, ast.Subscript, ast.Name)):
            if kind.endswith("annotation_only"):
                role, basis = "annotation_only", site[0]
            elif isinstance(node, ast.Name):
                role, basis = "name_binding_operation", site[0]
            elif isinstance(node, ast.Attribute):
                role, basis = ("instance_attribute_binding" if shape.startswith("self.")
                               else "other_attribute_binding"), site[0]
            elif shape.startswith("self."):
                role, basis = "instance_indexed_state_route", site[0]
            else:
                root_name = shape.split("[", 1)[0].split(".", 1)[0]
                line = initializer(node, root_name)
                if line is not None:
                    role, basis = "locally_initialized_container_route", line
                else:
                    role, basis = "indexed_target_ownership_unresolved", site[0]
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "set" and "set" not in bound:
                role, basis = "builtin_container_construction_route", site[0]
            elif kind == "graph_method":
                role, basis = "graph_method_invocation_receiver_unresolved", site[0]
            elif kind == "collection_method":
                root_name = shape.split(".", 1)[0].split("[", 1)[0]
                line = initializer(node, root_name)
                if line is not None:
                    role, basis = "locally_initialized_container_route", line
                elif shape.startswith("self."):
                    role, basis = "instance_collection_invocation", site[0]
            elif kind == "state_or_resource_method" and callee.rsplit(".", 1)[-1] in EFFECT_RESOURCE:
                role, basis = "resource_or_execution_invocation_unresolved", site[0]
            elif kind == "dynamic_lookup_or_execution":
                role, basis = "reflection_or_dynamic_execution_unresolved", site[0]
            elif kind == "reflective_or_protocol":
                role, basis = "protocol_invocation_unresolved", site[0]
            elif kind == "computed_callee_or_receiver" and isinstance(node.func, ast.Attribute):
                receiver = node.func.value
                if isinstance(receiver, ast.Constant) and type(receiver.value) is str and node.func.attr == "join":
                    role, basis = "literal_string_join_route", site[0]
                elif shape.startswith(("str().", "hashlib.sha256().", "sha256().",
                                       "json.dumps().", "Path().resolve")):
                    role, basis = "value_or_path_computation_invocation", site[0]
        labels.append([role, basis])
    return labels


def verify_graph_effect_ledger(root, report):
    raw = git(root, "show", "HEAD:" + EFFECT_LEDGER_PATH)
    assert len(raw) <= 256 * 1024
    dossier = json.JSONDecoder().decode(raw.decode("ascii"))
    assert dossier["schema"] == "ae46/p7.1b/graph-effect-routes/v1"
    assert dossier["baseline_commit"] == EFFECT_BASE and dossier["baseline_ledger"] == EFFECT_BASE_LEDGER
    selected = [r for r in report["rows"] if r["sites"] and r["path"].startswith(EFFECT_PREFIXES)]
    assert len(selected) == len(dossier["rows"]) == 59
    counts = Counter()
    for row, frozen in zip(selected, dossier["rows"]):
        assert [row["path"], row["blob"], row["site_sha256"]] == frozen[:3]
        source = git(root, "cat-file", "blob", row["blob"])
        assert hashlib.sha1(b"blob " + str(len(source)).encode("ascii") + b"\0" + source).hexdigest() == row["blob"]
        encoding, _ = tokenize.detect_encoding(io.BytesIO(source).readline)
        labels = effect_route_rows(source.decode(encoding), row)
        assert labels == frozen[3] and len(labels) == len(row["sites"])
        counts.update(label[0] for label in labels)
    assert triage_digest(dossier["rows"]) == dossier["effect_ledger_sha256"]
    assert sum(counts.values()) == dossier["sites"] == 1138 and counts == dossier["counts"]
    return {"schema": dossier["schema"], "baseline_commit": EFFECT_BASE,
            "baseline_ledger": EFFECT_BASE_LEDGER, "effect_ledger_sha256": dossier["effect_ledger_sha256"],
            "artifact_sha256": hashlib.sha256(raw).hexdigest(), "files": len(selected),
            "sites": sum(counts.values()), "counts": dict(counts), "runtime_qualified": 0}


def test_p7_1b_effect_route_controls():
    source = "def f(self, external):\n    local = []\n    local.append(1)\n    external.append(2)\n    self.field = 3\n    external[0] = 4\n    set()\n"
    row = {**mutation_sites(source, "control.py"), "path": "control.py", "blob": "0" * 40}
    labels = effect_route_rows(source, row)
    assert labels == [["locally_initialized_container_route", 2], ["effect_unresolved", 0],
                      ["instance_attribute_binding", 5], ["indexed_target_ownership_unresolved", 6],
                      ["builtin_container_construction_route", 7]]
    shadowed = "def f(set):\n    set()\n"
    shadowed_row = {**mutation_sites(shadowed, "control.py"), "path": "control.py", "blob": "0" * 40}
    assert effect_route_rows(shadowed, shadowed_row) == [["effect_unresolved", 0]]


AUDIT_EFFECT_BASE = "a410b4146c9fa784fef3dbdd192b265babb8d254"
AUDIT_EFFECT_BASE_LEDGER = "6b94101766c95e09b2b10f8fe7bdd6aadf805584f14c238dd95650e84de6f233"
AUDIT_EFFECT_LEDGER_PATH = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Audit-Effect-Routes-50030716263.json"


def audit_effect_partition(rows):
    return [r for r in rows if r["sites"] and r["path"].startswith("audit_engine/")
            and not r["path"].startswith(EFFECT_PREFIXES)]


def audit_effect_responsibility(path):
    # Directory routing, not a claim that milestone folders are ideal boundaries.
    return "/".join(path.split("/")[:3 if path.startswith("audit_engine/semantic_audit/") else 2])


def replay_audit_effect_routes(selected, dossier, read_blob):
    assert len(selected) == len(dossier["rows"])
    assert len({r["path"] for r in selected}) == len(selected)
    counts, responsibilities = Counter(), {}
    for row, frozen in zip(selected, dossier["rows"]):
        assert len(frozen) == 4
        assert triage_digest(row["sites"]) == row["site_sha256"]
        assert [row["path"], row["blob"], row["site_sha256"]] == frozen[:3]
        source = read_blob(row["blob"])
        assert hashlib.sha1(b"blob " + str(len(source)).encode("ascii") + b"\0" + source).hexdigest() == row["blob"]
        encoding, _ = tokenize.detect_encoding(io.BytesIO(source).readline)
        labels = effect_route_rows(source.decode(encoding), row)
        assert labels == frozen[3] and len(labels) == len(row["sites"])
        roles = [label[0] for label in labels]
        counts.update(roles)
        responsibilities.setdefault(audit_effect_responsibility(row["path"]), Counter()).update(roles)
    assert triage_digest(dossier["rows"]) == dossier["effect_ledger_sha256"]
    assert sum(counts.values()) == dossier["sites"] and dict(counts) == dossier["counts"]
    assert {k: dict(v) for k, v in responsibilities.items()} == dossier["responsibility_counts"]
    return counts, responsibilities


def verify_audit_effect_ledger(root, report):
    raw = git(root, "show", "HEAD:" + AUDIT_EFFECT_LEDGER_PATH)
    assert len(raw) <= 512 * 1024
    dossier = json.JSONDecoder().decode(raw.decode("ascii"))
    assert dossier["schema"] == "ae46/p7.1b/audit-effect-routes/v1"
    assert dossier["baseline_commit"] == EFFECT_BASE and dossier["baseline_ledger"] == EFFECT_BASE_LEDGER
    assert dossier["predecessor_commit"] == AUDIT_EFFECT_BASE
    assert dossier["predecessor_ledger"] == AUDIT_EFFECT_BASE_LEDGER
    selected = audit_effect_partition(report["rows"])
    assert len(selected) == 235 and dossier["sites"] == 5974
    counts, responsibilities = replay_audit_effect_routes(
        selected, dossier, lambda blob: git(root, "cat-file", "blob", blob))
    assert len(responsibilities) == 49
    return {"schema": dossier["schema"], "baseline_commit": EFFECT_BASE,
            "baseline_ledger": EFFECT_BASE_LEDGER, "predecessor_commit": AUDIT_EFFECT_BASE,
            "predecessor_ledger": AUDIT_EFFECT_BASE_LEDGER,
            "effect_ledger_sha256": dossier["effect_ledger_sha256"],
            "artifact_sha256": hashlib.sha256(raw).hexdigest(), "files": len(selected),
            "sites": sum(counts.values()), "counts": dict(counts),
            "responsibility_totals": {k: sum(v.values()) for k, v in responsibilities.items()},
            "runtime_qualified": 0}


def test_p7_1b_audit_effect_partition_and_tamper_controls():
    source = b"def f(self, outside):\n    self.value = 1\n    outside[0] = 2\n"
    blob = hashlib.sha1(b"blob " + str(len(source)).encode("ascii") + b"\0" + source).hexdigest()
    path = "audit_engine/semantic_audit/verification/control.py"
    row = {**mutation_sites(source.decode("ascii"), path), "path": path, "blob": blob}
    row["site_sha256"] = triage_digest(row["sites"])
    assert audit_effect_partition([row, {**row, "path": "graph_engine/control.py"},
        {**row, "path": "audit_engine/semantic_audit/graph/control.py"},
        {**row, "path": "tests/control.py"}, {**row, "path": "audit_engine/empty.py", "sites": []}]) == [row]
    labels = [["instance_attribute_binding", 2], ["indexed_target_ownership_unresolved", 3]]
    rows = [[path, blob, row["site_sha256"], labels]]
    counts = {"instance_attribute_binding": 1, "indexed_target_ownership_unresolved": 1}
    dossier = {"rows": rows, "effect_ledger_sha256": triage_digest(rows), "sites": 2,
               "counts": counts, "responsibility_counts": {"audit_engine/semantic_audit/verification": counts}}
    replay_audit_effect_routes([row], dossier, lambda _: source)
    bad_rows = [[path, blob, row["site_sha256"], [["instance_attribute_binding", 2],
                                                ["instance_attribute_binding", 3]]]]
    for bad in ({**dossier, "rows": bad_rows, "effect_ledger_sha256": triage_digest(bad_rows)},
                {**dossier, "rows": []}, {**dossier, "sites": 3},
                {**dossier, "responsibility_counts": {}}):
        try:
            replay_audit_effect_routes([row], bad, lambda _: source)
        except AssertionError:
            continue
        raise AssertionError("altered audit-effect ledger accepted")


REMAINING_EFFECT_BASE = "14993fd21bfcde5c68e01d5310998ff1d956f64a"
REMAINING_EFFECT_BASE_LEDGER = "856113feb49130d9a31ece81f35575797328067aafbd866f6862ba97651d0deb"
REMAINING_EFFECT_STEM = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Remaining-Effect-Routes-50041205696-"
FROZEN_EFFECT_OVERRIDES = {
    "tests/structural_organization/test_f2b6_cumulative_extraction_gate.py": ("cc9c9face73689145bb6bec9a8d98a13bf4b029e", 343894),
    "tests/structural_organization/test_oi10_p7_1a_constructor_census.py": ("c68e76622ce41b7221c17cc750c6b4142c36b1e5", 38879),
}


def frozen_effect_rows(rows, overrides, read_blob):
    assert set(overrides) <= {r["path"] for r in rows}
    result = []
    for row in rows:
        path = row["path"]
        if path in overrides:
            oid, length = overrides[path]
            raw = read_blob(oid)
            assert len(raw) == length
            assert hashlib.sha1(b"blob " + str(length).encode("ascii") + b"\0" + raw).hexdigest() == oid
            encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            data = mutation_sites(raw.decode(encoding), path)
            row = {**row, **data, "blob": oid, "size": length,
                   "site_sha256": triage_digest(data["sites"])}
        result.append(row)
    return result


def remaining_effect_partitions(rows):
    selected = [r for r in rows if r["sites"] and
                not r["path"].startswith(("graph_engine/", "audit_engine/"))]
    tests = [r for r in selected if r["scope"] == "tests"]
    groups = {"other": [r for r in selected if r["scope"] == "other_tracked_python"],
              "tools": [r for r in selected if r["scope"] == "tools_and_research"],
              "tests-a": tests[:245], "tests-b": tests[245:]}
    all_paths = [r["path"] for group in groups.values() for r in group]
    assert len(all_paths) == len(set(all_paths)) == len(selected)
    assert set(all_paths) == {r["path"] for r in selected}
    return groups


def remaining_effect_objects(root, groups, historical):
    # Shallow checkouts may not carry the two pre-pilot packaging blobs.
    historical = {**historical, **{oid: raw for oid, raw in p733_historical_sources().values()}}
    requested = {r["blob"]: r["size"] for group in groups.values() for r in group
                 if r["blob"] not in historical}
    assert len(requested) <= MAX_FILES and sum(requested.values()) <= MAX_TOTAL
    assert all(0 <= length <= MAX_BLOB for length in requested.values())
    stream = io.BytesIO(git(root, "cat-file", "--batch",
                            data=b"".join(oid.encode("ascii") + b"\n" for oid in requested)))
    objects = dict(historical)
    for oid, length in requested.items():
        assert stream.readline().decode("ascii").split() == [oid, "blob", str(length)]
        raw = stream.read(length)
        assert len(raw) == length and stream.read(1) == b"\n"
        assert hashlib.sha1(b"blob " + str(length).encode("ascii") + b"\0" + raw).hexdigest() == oid
        objects[oid] = raw
    assert not stream.read(1)
    return objects


def verify_remaining_effect_ledgers(root, report):
    # Old exact sources for the two moving investigation files, not current
    # infrastructure coordinates. All other current rows must reproduce baseline.
    # A shallow checkout need not contain historical blobs. Carry two exact
    # compressed source byte strings in the bounded test shard; verify both
    # transport and original Git identities before use.
    test_raw = git(root, "show", "HEAD:" + REMAINING_EFFECT_STEM + "tests-b.json")
    assert len(test_raw) <= 512 * 1024
    test_dossier = json.JSONDecoder().decode(test_raw.decode("ascii"))
    transports = test_dossier["frozen_source_transport"]
    expected = dict(FROZEN_EFFECT_OVERRIDES.values())
    assert set(transports) == set(expected)
    historical = {}
    for oid, length in expected.items():
        assert transports[oid]["raw_bytes"] == length
        historical[oid] = decode_mutation_transport(transports[oid])
    frozen = frozen_effect_rows(report["rows"], FROZEN_EFFECT_OVERRIDES, historical.__getitem__)
    assert len(frozen) == len({r["path"] for r in frozen}) == 1465
    assert sum(len(r["sites"]) for r in frozen) == 25003
    assert triage_digest([[r["path"], r["blob"], r["site_sha256"]] for r in frozen]) == EFFECT_BASE_LEDGER
    groups = remaining_effect_partitions(frozen)
    assert {k: (len(v), sum(len(r["sites"]) for r in v)) for k, v in groups.items()} == {
        "other": (163, 2943), "tools": (235, 3372), "tests-a": (245, 5632), "tests-b": (244, 5944)}
    objects = remaining_effect_objects(root, groups, historical)
    summaries, counts = {}, Counter()
    for group, selected in groups.items():
        raw = test_raw if group == "tests-b" else git(root, "show", "HEAD:" + REMAINING_EFFECT_STEM + group + ".json")
        assert len(raw) <= 512 * 1024
        dossier = json.JSONDecoder().decode(raw.decode("ascii"))
        assert dossier["schema"] == "ae46/p7.1b/remaining-effect-routes/v1" and dossier["partition"] == group
        assert dossier["baseline_commit"] == EFFECT_BASE and dossier["baseline_ledger"] == EFFECT_BASE_LEDGER
        assert dossier["predecessor_commit"] == REMAINING_EFFECT_BASE
        assert dossier["predecessor_ledger"] == REMAINING_EFFECT_BASE_LEDGER
        roles, responsibilities = replay_audit_effect_routes(selected, dossier, objects.__getitem__)
        counts.update(roles)
        summaries[group] = {"files": len(selected), "sites": sum(roles.values()), "counts": dict(roles),
                            "responsibility_groups": len(responsibilities),
                            "ledger_sha256": dossier["effect_ledger_sha256"],
                            "artifact_sha256": hashlib.sha256(raw).hexdigest()}
    graph = [r for r in frozen if r["sites"] and r["path"].startswith(EFFECT_PREFIXES)]
    audit = audit_effect_partition(frozen)
    paths = [r["path"] for r in graph + audit] + [r["path"] for group in groups.values() for r in group]
    assert len(paths) == len(set(paths)) == 1181
    assert set(paths) == {r["path"] for r in frozen if r["sites"]}
    assert sum(counts.values()) == 17891
    assert sum(len(r["sites"]) for r in graph) == 1138 and sum(len(r["sites"]) for r in audit) == 5974
    return {"schema": "ae46/p7.1b/remaining-effect-summary/v1", "baseline_commit": EFFECT_BASE,
            "baseline_ledger": EFFECT_BASE_LEDGER, "predecessor_commit": REMAINING_EFFECT_BASE,
            "predecessor_ledger": REMAINING_EFFECT_BASE_LEDGER, "partitions": summaries,
            "remaining_cohort_sites": sum(counts.values()), "counts": dict(counts),
            "frozen_population_sites": 25003, "covered_frozen_paths": len(paths), "runtime_qualified": 0}


def test_p7_1b_frozen_effect_restore_and_partition_controls():
    old, new = b"obj.value = 1\n", b"obj.value = 1\nobj.other = 2\n"
    path = "tests/control.py"
    oid = hashlib.sha1(b"blob " + str(len(old)).encode("ascii") + b"\0" + old).hexdigest()
    new_oid = hashlib.sha1(b"blob " + str(len(new)).encode("ascii") + b"\0" + new).hexdigest()
    row = {**mutation_sites(new.decode("ascii"), path), "path": path, "scope": "tests",
           "blob": new_oid, "size": len(new)}
    row["site_sha256"] = triage_digest(row["sites"])
    restored = frozen_effect_rows([row], {path: (oid, len(old))}, lambda _: old)
    assert restored[0]["blob"] == oid and len(restored[0]["sites"]) == 1
    assert len(row["sites"]) == 2 and row["blob"] == new_oid
    groups = remaining_effect_partitions(restored)
    assert groups["tests-a"] == restored and not groups["tests-b"]
    for bad in ({path: (oid, len(new))}, {path: (new_oid, len(old))}, {"missing.py": (oid, len(old))}):
        try:
            frozen_effect_rows([row], bad, lambda _: old)
        except AssertionError:
            continue
        raise AssertionError("incorrect frozen object accepted")


CLOSURE_BASE = "b2a13824f934212bc5d7aadfaa867e523ec4cc40"
CLOSURE_LEDGER_PATH = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1b-Consolidated-Technical-Closure-50048390641.json"


def frozen_construction_rows(rows, historical):
    restored = []
    for row in rows:
        path = row["path"]
        if path in FROZEN_EFFECT_OVERRIDES:
            oid, length = FROZEN_EFFECT_OVERRIDES[path]
            raw = historical[oid]
            assert len(raw) == length
            assert hashlib.sha1(b"blob " + str(length).encode("ascii") + b"\0" + raw).hexdigest() == oid
            encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            data = candidate_sites(raw.decode(encoding), path)
            assert data["ast_status"] == "parsed"
            row = {**row, "blob": oid, "sites": data["sites"]}
        restored.append(row)
    return restored


def closure_crosswalk(construction, mutation, route_rows):
    """Coordinate relation on equal blobs, not resolved call or ownership identity."""
    constructs = {r["path"]: r for r in construction}
    mutations = {r["path"]: r for r in mutation}
    routes = {r[0]: r for r in route_rows}
    assert len(constructs) == len(construction) == len(mutations) == len(mutation)
    assert set(constructs) == set(mutations)
    assert len(routes) == len(route_rows)
    assert set(routes) == {r["path"] for r in mutation if r["sites"]}
    counts, scopes, cross, tags = Counter(), {}, {}, Counter()
    relation, construction_ledger = [], []
    for path in sorted(constructs):
        c, m = constructs[path], mutations[path]
        assert c["blob"] == m["blob"] and c["scope"] == m["scope"]
        assert c["ast_status"] == m["ast_status"] == "parsed"
        construction_ledger.append([path, c["blob"], [[s["line"], s["column"], s["callee"], s["tags"]]
                                                     for s in c["sites"]]])
        labels = routes[path][3] if path in routes else []
        if path in routes:
            assert routes[path][:3] == [path, m["blob"], m["site_sha256"]]
        assert len(labels) == len(m["sites"])
        by_coord, construction_coords = {}, Counter((s["line"], s["column"]) for s in c["sites"])
        for i, site in enumerate(m["sites"]):
            role = labels[i][0]
            counts[role] += 1
            scopes.setdefault(m["scope"], Counter())[role] += 1
            by_coord.setdefault(tuple(site[:2]), []).append(i)
        for i, site in enumerate(c["sites"]):
            coord = (site["line"], site["column"])
            matched = by_coord.get(coord, [])
            status = ("no_mutation_coordinate" if not matched else
                      "unique_coordinate_pair" if len(matched) == construction_coords[coord] == 1
                      else "ambiguous_coordinate")
            for tag in site["tags"]:
                tags[tag] += 1
                cross.setdefault(tag, Counter())[status] += 1
            relation.append([path, c["blob"], i, [site["line"], site["column"], site["callee"], site["tags"]],
                             status, [[j, labels[j][0]] for j in matched]])
    return {"construction_sha256": triage_digest(construction_ledger),
            "coordinate_relation_sha256": triage_digest(relation),
            "construction_sites": len(relation), "construction_tags": dict(tags),
            "coordinate_status_by_tag": {k: dict(v) for k, v in cross.items()},
            "coordinate_status": dict(Counter(r[4] for r in relation)),
            "mutation_sites": sum(counts.values()), "roles": dict(counts),
            "scope_roles": {k: dict(v) for k, v in scopes.items()},
            "candidate_paths": len(routes), "python_paths": len(mutations),
            "runtime_qualified": 0}


def verify_p7_1b_closure(root, mutation, *, current_construction_rows=None):
    # Reconstruct the frozen pair of source inventories in a shallow checkout.
    test_raw = git(root, "show", "HEAD:" + REMAINING_EFFECT_STEM + "tests-b.json")
    assert len(test_raw) <= 512 * 1024
    transports = json.JSONDecoder().decode(test_raw.decode("ascii"))["frozen_source_transport"]
    expected = dict(FROZEN_EFFECT_OVERRIDES.values())
    assert set(transports) == set(expected)
    historical = {}
    for oid, length in expected.items():
        assert transports[oid]["raw_bytes"] == length
        historical[oid] = decode_mutation_transport(transports[oid])
    frozen = frozen_effect_rows(mutation["rows"], FROZEN_EFFECT_OVERRIDES, historical.__getitem__)
    assert triage_digest([[r["path"], r["blob"], r["site_sha256"]] for r in frozen]) == EFFECT_BASE_LEDGER
    current_rows = p732_historical_construction(inventory(root)["rows"])
    if current_construction_rows is not None:
        current_construction_rows.extend(current_rows)
    construction = frozen_construction_rows(current_rows, historical)
    route_rows = []
    for ledger_path in (EFFECT_LEDGER_PATH, AUDIT_EFFECT_LEDGER_PATH,
                        *(REMAINING_EFFECT_STEM + p + ".json" for p in ("other", "tools", "tests-a", "tests-b"))):
        raw = git(root, "show", "HEAD:" + ledger_path)
        assert len(raw) <= 512 * 1024
        dossier = json.JSONDecoder().decode(raw.decode("ascii"))
        assert dossier["baseline_commit"] == EFFECT_BASE and dossier["baseline_ledger"] == EFFECT_BASE_LEDGER
        assert triage_digest(dossier["rows"]) == dossier["effect_ledger_sha256"]
        route_rows.extend(dossier["rows"])
    crosswalk = closure_crosswalk(construction, frozen, route_rows)
    raw = git(root, "show", "HEAD:" + CLOSURE_LEDGER_PATH)
    assert len(raw) <= TRIAGE_MAX_SUMMARY_BYTES
    expected = json.JSONDecoder().decode(raw.decode("ascii"))
    assert expected["schema"] == "ae46/p7.1b/consolidated-closure/v1"
    assert expected["accepted_commit"] == CLOSURE_BASE and expected["baseline_commit"] == EFFECT_BASE
    assert expected["baseline_ledger"] == EFFECT_BASE_LEDGER
    assert crosswalk == expected["crosswalk"]
    assert crosswalk["construction_sites"] == 4294 and crosswalk["mutation_sites"] == 25003
    return {"artifact_sha256": hashlib.sha256(raw).hexdigest(), **crosswalk}


def test_p7_1b_closure_coordinate_controls():
    # A nested call can share a start coordinate. A pair is not resolved identity.
    source = "x = getattr(obj, 'build')()\nobj.field = 1\nSemanticGraph()\n"
    path = "tests/control.py"
    c = {**candidate_sites(source, path), "path": path, "scope": "tests", "blob": "a" * 40}
    m = {**mutation_sites(source, path), "path": path, "scope": "tests", "blob": "a" * 40,
         "ast_status": "parsed"}
    m["site_sha256"] = triage_digest(m["sites"])
    labels = effect_route_rows(source, m)
    ledger = [[path, m["blob"], m["site_sha256"], labels]]
    result = closure_crosswalk([c], [m], ledger)
    assert result["construction_sites"] == 3 and result["mutation_sites"] == len(m["sites"])
    assert result["coordinate_status"]["ambiguous_coordinate"] == 2
    assert result["coordinate_status"]["no_mutation_coordinate"] == 1
    try:
        closure_crosswalk([c], [m], ledger + ledger)
    except AssertionError:
        pass
    else:
        raise AssertionError("duplicated path accepted")


# P7.1c: new syntactic denominator over the same frozen source bytes as P7.1b.
# Every selected AST node is one occurrence; its edges are separate hypotheses.
# The grammar deliberately includes ALL Call nodes, not just recognized spellings.
ALIAS_EDGE_LABELS = (
    "name_transfer_candidate", "retain_candidate", "unknown_transfer",
    "expose_candidate", "access_candidate", "argument_unknown",
    "receiver_unknown", "copy_outer_candidate", "copy_recursive_candidate",
    "serialize_candidate", "reconstruct_candidate", "native_projection_candidate",
    "call_result_unknown",
)
ALIAS_CALL_HINTS = {
    "copy": "copy_outer_candidate", "deepcopy": "copy_recursive_candidate",
    "to_dict": "serialize_candidate", "to_json": "serialize_candidate",
    "dumps": "serialize_candidate", "serialize": "serialize_candidate",
    "from_dict": "reconstruct_candidate", "from_json": "reconstruct_candidate",
    "loads": "reconstruct_candidate", "deserialize": "reconstruct_candidate",
    "snapshot": "copy_outer_candidate", "clone": "copy_outer_candidate",
    "make_projection": "native_projection_candidate",
    "to_networkx": "native_projection_candidate", "to_igraph": "native_projection_candidate",
}
ALIAS_MAX_LEDGER_TRANSPORT = 512 * 1024
ALIAS_MAX_OCCURRENCES = 1000000
ALIAS_MAX_EDGES = 3000000


def alias_span(node):
    if node is None:
        return None
    return [type(node).__name__, node.lineno, node.col_offset,
            node.end_lineno, node.end_col_offset]


def alias_sites(source, path, ownership=None):
    """Directed lexical relation: endpoints are AST spans, not heap objects.

    A call's return endpoint and a function's external reader are symbolic.
    Exact byte identity is supplied by the containing file ledger.
    """
    tree = ast.parse(source, filename=path)
    records = []
    contexts = {}
    calls = 0
    stack = [(tree, None)]
    while stack:
        node, owner = stack.pop()
        edges = []
        site = None
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr, ast.AugAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if node.value is not None:
                site = "assignment"
                for target in targets:
                    # AugAssign and destructuring may compute rather than transfer.
                    label = ("unknown_transfer" if isinstance(node, ast.AugAssign) else
                             "name_transfer_candidate" if isinstance(target, ast.Name) else
                             "retain_candidate" if isinstance(target, (ast.Attribute, ast.Subscript))
                             else "unknown_transfer")
                    edges.append([label, alias_span(node.value), alias_span(target)])
        elif isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)) and node.value is not None:
            site = "exposure"
            edges.append(["expose_candidate", alias_span(node.value), ["external_reader", owner]])
        elif isinstance(node, (ast.Attribute, ast.Subscript)):
            site = "access"
            # Store/Delete accesses do not prove a read or a write effect.
            edges.append(["access_candidate", alias_span(node.value), alias_span(node)])
        elif isinstance(node, ast.Call):
            calls += 1
            site = "call"
            call = alias_span(node)
            if isinstance(node.func, ast.Attribute):
                edges.append(["receiver_unknown", alias_span(node.func.value), call])
            for argument in node.args:
                edges.append(["argument_unknown", alias_span(argument), call])
            for keyword in node.keywords:
                edges.append(["argument_unknown", alias_span(keyword.value), call])
            tail = spelling(node.func).rsplit(".", 1)[-1]
            # Spelling is a hypothesis, including on shadowed/custom methods.
            edges.append([ALIAS_CALL_HINTS.get(tail, "call_result_unknown"), call, ["call_result", call]])
        elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
            site = "iteration"
            # comprehensions have no own span; use their iterable's span.
            edges.append(["unknown_transfer", alias_span(node.iter), alias_span(node.target)])
        elif isinstance(node, ast.withitem) and node.optional_vars is not None:
            site = "context_binding"
            edges.append(["unknown_transfer", alias_span(node.context_expr), alias_span(node.optional_vars)])
        if site is not None:
            origin = (node.iter if isinstance(node, ast.comprehension) else
                      node.context_expr if isinstance(node, ast.withitem) else node)
            records.append([alias_span(origin), owner, site, edges])
            if ownership is not None and site in {"assignment", "exposure"}:
                ordinal = len(records) - 1
                context = contexts.get(tuple(owner)) if owner else None
                found = ownership_route_records(node, context, ordinal, edges)
                assert [(r[1], r[2]) for r in found] == [(i, e[0]) for i, e in enumerate(edges) if e[0] in OWNERSHIP_DIRECTIONS]
                ownership.extend(found)
        child_owner = owner
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            child_owner = alias_span(node)
            if ownership is not None and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                contexts[tuple(child_owner)] = ownership_function_context(node, owner)
        stack.extend((child, child_owner) for child in reversed(list(ast.iter_child_nodes(node))))
    assert calls == sum(record[2] == "call" for record in records)
    assert all(record[3] for record in records)
    return records


def alias_ledger_row(path, blob, source, ownership=None):
    records = alias_sites(source, path, ownership)
    counts = Counter(edge[0] for record in records for edge in record[3])
    assert set(counts) <= set(ALIAS_EDGE_LABELS)
    return [path, blob, len(records), sum(counts.values()),
            sum(record[2] == "call" for record in records),
            [counts[label] for label in ALIAS_EDGE_LABELS], triage_digest(records)]


def verify_p7_1c_alias_population(root, mutation):
    # Reuse the already verified historical bytes; no git history depth assumption.
    raw = git(root, "show", "HEAD:" + REMAINING_EFFECT_STEM + "tests-b.json")
    assert len(raw) <= 512 * 1024
    transports = json.JSONDecoder().decode(raw.decode("ascii"))["frozen_source_transport"]
    expected = dict(FROZEN_EFFECT_OVERRIDES.values())
    assert set(transports) == set(expected)
    historical = {oid: decode_mutation_transport(transports[oid]) for oid in expected}
    frozen = frozen_effect_rows(mutation["rows"], FROZEN_EFFECT_OVERRIDES, historical.__getitem__)
    assert len(frozen) == len({row["path"] for row in frozen}) == 1465
    assert triage_digest([[row["path"], row["blob"], row["site_sha256"]] for row in frozen]) == EFFECT_BASE_LEDGER
    objects = remaining_effect_objects(root, {"all": frozen}, historical)
    ledger, components = [], {}
    route_ledger, route_components = [], {}
    boundary_rows, all_import_rows, import_context_rows, source_rows, binding_rows, receiver_rows, factory_rows, argument_scans, instance_scans, constructor_scans, inheritance_scans, class_catalogs, all_receiver_sites, extended_receiver_sites, field_event_scans, parameter_annotation_scans = [], [], [], [], [], [], [], [], [], [], [], [], [], [], [], []
    sample_counts = {
        "graph_engine/model/semantic_graph.py": [101, 148, 33],
        "audit_engine/semantic_audit/graph/builder.py": [61, 101, 19],
        "audit_engine/semantic_audit/graph/analysis/memory.py": [51, 70, 13],
        "audit_engine/semantic_audit/graph/analysis/intent_capture.py": [518, 844, 215],
        "graph_engine/queries/results.py": [19, 26, 7],
    }
    assert set(sample_counts) <= {row["path"] for row in frozen}
    for row in frozen:
        source = objects[row["blob"]]
        encoding, _ = tokenize.detect_encoding(io.BytesIO(source).readline)
        routes = []
        boundary_rows.append(p7_1d_boundary_row(row["path"], row["blob"], source.decode(encoding), row["call_count"], all_import_rows=all_import_rows, import_context_rows=import_context_rows, source_rows=source_rows, binding_rows=binding_rows, receiver_rows=receiver_rows, factory_rows=factory_rows, argument_scans=argument_scans, instance_scans=instance_scans, constructor_scans=constructor_scans, inheritance_scans=inheritance_scans, class_catalogs=class_catalogs, all_receiver_sites=all_receiver_sites, extended_receiver_sites=extended_receiver_sites, field_event_scans=field_event_scans, parameter_annotation_scans=parameter_annotation_scans))
        measured = alias_ledger_row(row["path"], row["blob"], source.decode(encoding), routes)
        route_row = ownership_route_ledger_row(row["path"], row["blob"], routes, measured)
        route_ledger.append(route_row)
        if row["path"] in sample_counts:
            assert measured[2:5] == sample_counts[row["path"]]
        assert measured[4] == row["call_count"]
        assert measured[3] == sum(measured[5])
        ledger.append(measured)
        component = triage_component(row["path"], row["scope"])
        route_group = route_components.setdefault(component, Counter())
        route_group.update({"files": 1, "nonzero_files": int(bool(route_row[2])),
                            "routes": route_row[2], "retained_slots": route_row[3],
                            "exposed_slots": route_row[4], "paired_slots": route_row[5]})
        route_group.update(route_row[6])
        group = components.setdefault(component, Counter())
        group["files"] += 1
        group["nonzero_files"] += bool(measured[2])
        group["occurrences"] += measured[2]
        group["edges"] += measured[3]
        group["calls"] += measured[4]
        group.update(dict(zip(ALIAS_EDGE_LABELS, measured[5])))
    assert len(ledger) == len({row[0] for row in ledger}) == 1465
    counts = Counter()
    for group in components.values():
        counts.update(group)
    assert counts["files"] == 1465
    assert counts["occurrences"] == sum(row[2] for row in ledger) <= ALIAS_MAX_OCCURRENCES
    assert counts["edges"] == sum(row[3] for row in ledger) <= ALIAS_MAX_EDGES
    assert counts["edges"] == sum(counts[label] for label in ALIAS_EDGE_LABELS)
    assert counts["calls"] == sum(row["call_count"] for row in frozen)
    summary = {"schema": "ae46/p7.1c/alias-ownership-census/v1",
               "baseline_commit": EFFECT_BASE, "baseline_mutation_ledger": EFFECT_BASE_LEDGER,
               "fields": ["path", "blob", "occurrences", "edges", "calls", "label_counts", "site_sha256"],
               "labels": ALIAS_EDGE_LABELS, "ledger_sha256": triage_digest(ledger),
               "totals": dict(counts), "components": {k: dict(v) for k, v in components.items()},
               "runtime_qualified": 0}
    envelope = encode_mutation_transport(json.dumps(ledger, ensure_ascii=True,
                                                   separators=(",", ":")).encode("ascii"))
    encoded = json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(encoded.encode("ascii")) <= ALIAS_MAX_LEDGER_TRANSPORT
    assert json.JSONDecoder().decode(decode_mutation_transport(envelope).decode("ascii")) == ledger
    assert summary["ledger_sha256"] == OWNERSHIP_ACCEPTED_LEDGER
    assert (counts["occurrences"], counts["edges"], counts["calls"]) == (318153, 533504, 115634)
    route_summary, route_encoded = ownership_population_summary(route_ledger, ledger, route_components)
    boundary_summary, boundary_transport = p7_1d_boundary_evidence(boundary_rows, frozen)
    operation_dispositions = p7_1d_2_call_dispositions(
        boundary_rows, lambda path, blob: objects[blob])
    import_summary, import_transport = p7_1d_3_import_evidence(boundary_rows)
    dispositions = json.loads(decode_mutation_transport(json.loads(import_transport)))
    graph_summary, graph_transport = p7_1d_4_graph_evidence([r[:2] for r in boundary_rows], dispositions)
    graph_payload = json.loads(decode_mutation_transport(json.loads(graph_transport)))
    reach_summary, reach_transport = p7_1d_5_reach_evidence(graph_payload)
    service_evidence = p7_1d_5_service_evidence(graph_payload["rows"])
    complete_summary, complete_shards, expanded_summary, expanded_transport = p7_1d_6_complete_evidence(
        boundary_rows, all_import_rows, dispositions, graph_payload)
    full = [row for shard in complete_shards for row in json.loads(decode_mutation_transport(json.loads(shard)))]
    expanded = json.loads(decode_mutation_transport(json.loads(expanded_transport)))
    expanded_reach_summary, expanded_reach_transport = p7_1d_7_expanded_reach(
        expanded, json.loads(decode_mutation_transport(json.loads(reach_transport))))
    context_summary, context_shards, cycle_transport = p7_1d_7_context_evidence(full, import_context_rows, expanded)
    expanded_reach_rows = json.loads(decode_mutation_transport(json.loads(expanded_reach_transport)))
    tier_summary, tier_transports = p7_1d_8_context_graph_evidence(full, import_context_rows, expanded, expanded_reach_rows)
    sensitivity_summary, sensitivity_transport = p7_1d_9_evidence(full, import_context_rows, expanded, expanded_reach_rows, json.loads(decode_mutation_transport(json.loads(tier_transports[1]))))
    joint_summary, joint_transport = p7_1d_10_evidence(expanded, json.loads(decode_mutation_transport(json.loads(sensitivity_transport))), expanded_reach_rows)
    sensitivity_payload = json.loads(decode_mutation_transport(json.loads(sensitivity_transport)))
    caller_summary, owner_transport, caller_shards = p7_1d_11_source_evidence(full, source_rows, sensitivity_payload)
    owner_payload = json.loads(decode_mutation_transport(json.loads(owner_transport)))
    path_summary, path_shards = p7_1d_12_source_routes(full, import_context_rows, owner_payload, [r for shard in caller_shards for r in json.loads(decode_mutation_transport(json.loads(shard)))], source_rows, sensitivity_payload)
    path_rows = [r for shard in path_shards for r in json.loads(decode_mutation_transport(json.loads(shard)))]
    binding_summary, binding_shards = p7_1d_13_evidence(path_rows, binding_rows, owner_payload)
    receiver_summary, receiver_shards = p7_1d_14_evidence(full, import_context_rows, owner_payload, path_rows, receiver_rows)
    receiver_ledger = [r for shard in receiver_shards for r in json.loads(decode_mutation_transport(json.loads(shard)))]
    factory_summary, factory_shards = p7_1d_15_evidence(full, import_context_rows, owner_payload, receiver_ledger, factory_rows)
    binding_ledger = [r for shard in binding_shards for r in json.loads(decode_mutation_transport(json.loads(shard)))]
    parameter_summary, parameter_shards = p7_1d_16_evidence(full, import_context_rows, owner_payload, binding_ledger, receiver_ledger, argument_scans)
    instance_summary, instance_shards = p7_1d_17_evidence(full, import_context_rows, binding_ledger, receiver_ledger, instance_scans, constructor_scans)
    inheritance_summary, inheritance_shards = p7_1d_18_evidence(full, import_context_rows, instance_scans, receiver_ledger, inheritance_scans)
    closure_summary, closure_shards = p7_1d_19_evidence(full, import_context_rows, inheritance_scans, class_catalogs)
    all_class_summary, all_class_shards = p7_1d_20_evidence(full, import_context_rows, inheritance_scans, class_catalogs, all_receiver_sites)
    receiver_candidate_summary, receiver_candidate_shards = p7_1d_21_evidence(class_catalogs, all_class_shards, extended_receiver_sites)
    field_summary, field_shards = p7_1d_22_evidence(class_catalogs, instance_scans, receiver_candidate_shards, field_event_scans)
    origin_summary, origin_shards = p7_1d_23_evidence(full, import_context_rows, class_catalogs, extended_receiver_sites, field_event_scans, parameter_annotation_scans, field_shards)
    ancestry_summary, ancestry_shards = p7_1d_24_evidence(full, import_context_rows, class_catalogs, extended_receiver_sites, field_event_scans, all_class_shards, origin_shards, objects)
    base_summary, base_shards = p7_1d_25_evidence(full, import_context_rows, class_catalogs, extended_receiver_sites, all_class_shards, origin_shards, ancestry_shards, objects)
    reexport_summary, reexport_shards = p7_1d_26_evidence(class_catalogs, extended_receiver_sites, all_class_shards, origin_shards, base_shards, objects)
    assignment_summary, assignment_shards = p7_1d_27_evidence(class_catalogs, extended_receiver_sites, all_class_shards, origin_shards, reexport_shards, objects)
    nested_summary, nested_shards = p7_1d_28_evidence(class_catalogs, all_class_shards, reexport_shards, assignment_shards, objects)
    residual_summary, residual_shards = p7_1d_29_evidence(class_catalogs, all_class_shards, nested_shards, objects)
    external_summary, external_shards = p7_1d_30_evidence(class_catalogs, residual_shards, objects)
    original_summary, original_shards = p7_1d_31_evidence(root, class_catalogs, residual_shards, objects)
    reconcile_summary, reconcile_shards = p7_1d_32_evidence(class_catalogs, all_class_shards, nested_shards, residual_shards, external_shards, original_shards, external_summary, original_summary)
    provenance_summary, provenance_shards = p7_1d_33_evidence(class_catalogs,reconcile_shards,original_summary)
    ownership_summary = p7_1d_34_evidence(provenance_summary,provenance_shards,original_summary)
    super_summary = p7_1d_35_evidence(root,class_catalogs,objects,ownership_summary,original_summary)
    return summary, encoded, route_summary, route_encoded, boundary_summary, boundary_transport, operation_dispositions, import_summary, import_transport, graph_summary, graph_transport, reach_summary, reach_transport, service_evidence, complete_summary, complete_shards, expanded_summary, expanded_transport, expanded_reach_summary, expanded_reach_transport, context_summary, context_shards, cycle_transport, tier_summary, tier_transports, sensitivity_summary, sensitivity_transport, joint_summary, joint_transport, caller_summary, owner_transport, caller_shards, path_summary, path_shards, binding_summary, binding_shards, receiver_summary, receiver_shards, factory_summary, factory_shards, parameter_summary, parameter_shards, instance_summary, instance_shards, inheritance_summary, inheritance_shards, closure_summary, closure_shards, all_class_summary, all_class_shards, receiver_candidate_summary, receiver_candidate_shards, field_summary, field_shards, origin_summary, origin_shards, ancestry_summary, ancestry_shards, base_summary, base_shards, reexport_summary, reexport_shards, assignment_summary, assignment_shards, nested_summary, nested_shards, residual_summary, residual_shards, external_summary, external_shards, original_summary, original_shards, reconcile_summary, reconcile_shards, provenance_summary, provenance_shards, ownership_summary, super_summary


def test_p7_1c_alias_direction_and_ambiguity_controls():
    source = """def f(self, caller, copy):
    self.value = caller
    reader = self.value
    a = copy(reader)
    b = deepcopy(reader)
    self.value[0] += 1
    other = reader.snapshot()
    return self.value
"""
    rows = alias_sites(source, "control.py")
    assert rows == alias_sites(source, "control.py")
    edges = [edge for row in rows for edge in row[3]]
    counts = Counter(edge[0] for edge in edges)
    assert counts["retain_candidate"] == 1
    assert counts["copy_outer_candidate"] == 2  # shadowed copy remains only a hint
    assert counts["copy_recursive_candidate"] == 1
    assert counts["unknown_transfer"] == counts["expose_candidate"] == 1
    assert counts["receiver_unknown"] == 1 and counts["argument_unknown"] == 2
    retain = next(edge for edge in edges if edge[0] == "retain_candidate")
    assert retain[1][:3] == ["Name", 2, 17] and retain[2][:3] == ["Attribute", 2, 4]
    measured = alias_ledger_row("control.py", "0" * 40, source)
    swapped = alias_ledger_row("control.py", "0" * 40, source.replace("self.value = caller", "caller = self.value"))
    assert measured[-1] != swapped[-1]
    assert alias_ledger_row("empty.py", "0" * 40, "# no nodes")[2:5] == [0, 0, 0]
    special = alias_sites("with acquire() as resource:\n    values = [x for x in resource]\n", "special.py")
    assert {row[2] for row in special} >= {"context_binding", "iteration", "assignment", "call"}

# P7.1c.2: classify all accepted retention/exposure edges, without changing
# the predecessor grammar or pretending lexical roots are heap identities.
OWNERSHIP_ACCEPTED_LEDGER = "ea71bad616832860a3caeb96f5bb89057b0dda6f59921565155efc2b4a076413"
OWNERSHIP_TRANSPORT_LIMIT = 320 * 1024
OWNERSHIP_ROUTE_STATES = ("paired_slot_candidate", "retention_only", "exposure_only", "no_slot")
OWNERSHIP_DIRECTIONS = ("retain_candidate", "expose_candidate")


def ownership_function_context(node, owner):
    # Immediate syntactic ClassDef parent and conventional receiver spelling
    # only; decorators, rebinding, dispatch and actual argument identity unknown.
    positional = node.args.posonlyargs + node.args.args
    params = {arg.arg for arg in positional + node.args.kwonlyargs}
    for arg in (node.args.vararg, node.args.kwarg):
        if arg is not None:
            params.add(arg.arg)
    receiver = (positional[0].arg if owner and owner[0] == "ClassDef" and
                positional and positional[0].arg in {"self", "cls"} else None)
    return (owner if receiver else None, receiver, params)


def ownership_slot(expr, context):
    """First lexical receiver attribute, not object identity or exact index."""
    if context is None or context[1] is None:
        return None
    depth, chain = 0, []
    while isinstance(expr, (ast.Attribute, ast.Subscript)):
        depth += 1
        chain.append(expr.attr if isinstance(expr, ast.Attribute) else None)
        expr = expr.value
    if not (chain and isinstance(expr, ast.Name) and expr.id == context[1] and chain[-1] is not None):
        return None
    return [context[0], context[1], chain[-1], depth]


def ownership_value_shape(expr, context):
    if isinstance(expr, ast.Name):
        return "parameter_name" if context and expr.id in context[2] else "name_unresolved"
    if isinstance(expr, ast.Constant):
        return "literal_value"
    if isinstance(expr, (ast.Dict, ast.List, ast.Set, ast.Tuple, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
        return "container_expression"
    if isinstance(expr, ast.Call):
        return "call_result"
    if isinstance(expr, (ast.Attribute, ast.Subscript)):
        return "access_expression"
    return "computed_expression"


def ownership_route_records(node, context, occurrence, edges):
    """Bind each selected route to an exact predecessor edge index."""
    result = []
    if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr, ast.AugAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        for i, (target, edge) in enumerate(zip(targets, edges)):
            if edge[0] != "retain_candidate":
                continue
            slot = ownership_slot(target, context)
            destination = ("receiver_root" if slot and slot[3] == 1 else
                           "receiver_nested" if slot else "external_or_unresolved_target")
            result.append([occurrence, i, edge[0], destination,
                           ownership_value_shape(node.value, context), slot])
    elif isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)):
        assert len(edges) == 1 and edges[0][0] == "expose_candidate"
        value = node.value
        slot = ownership_slot(value, context)
        if slot:
            route = "receiver_root" if slot[3] == 1 else "receiver_nested"
        elif isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute):
            slot = ownership_slot(value.func.value, context)
            route = "receiver_call_result_hint" if slot else "unresolved_exposure"
        else:
            route = "unresolved_exposure"
        result.append([occurrence, 0, edges[0][0], route,
                       ownership_value_shape(value, context), slot])
    return result


def ownership_route_ledger_row(path, blob, records, accepted):
    # Root matching is same file/class-span/receiver spelling/root label only.
    # No Cartesian expansion; conserve occurrence-edge identities explicitly.
    def key(record):
        slot = record[5]
        return (tuple(slot[0]), slot[1], slot[2]) if slot else None
    retained = {key(r) for r in records if r[2] == "retain_candidate" and key(r) is not None}
    exposed = {key(r) for r in records if r[2] == "expose_candidate" and key(r) is not None}
    counts = Counter()
    committed = []
    identities = set()
    for r in records:
        identity = tuple(r[:2])
        assert identity not in identities
        identities.add(identity)
        slot = key(r)
        state = ("no_slot" if slot is None else "paired_slot_candidate" if slot in retained and slot in exposed
                 else "retention_only" if slot in retained else "exposure_only")
        counts["direction:" + r[2]] += 1
        counts["route:" + r[2] + ":" + r[3]] += 1
        counts["value:" + r[2] + ":" + r[4]] += 1
        counts["state:" + state] += 1
        committed.append([*r, state])
    assert counts["direction:retain_candidate"] == accepted[5][1]
    assert counts["direction:expose_candidate"] == accepted[5][3]
    assert len(records) == sum(counts["state:" + s] for s in OWNERSHIP_ROUTE_STATES)
    assert len(records) == sum(counts["direction:" + d] for d in OWNERSHIP_DIRECTIONS)
    return [path, blob, len(records), len(retained), len(exposed), len(retained & exposed),
            dict(sorted(counts.items())), triage_digest(committed)]


def test_p7_1c_2_ownership_route_scope_and_direction_controls():
    source = """class A:
    def write(self, incoming):
        self.payload = incoming
        self.payload[0] = incoming
        foreign.payload = incoming
    def read(self):
        return self.payload.copy()
    def read_direct(self):
        return self.payload
class B:
    def read(self):
        return self.payload
def outside(self):
    return self.payload
"""
    routes = []
    accepted = alias_ledger_row("control.py", "0" * 40, source, routes)
    row = ownership_route_ledger_row("control.py", "0" * 40, routes, accepted)
    assert row[2:6] == [7, 1, 2, 1]
    counts = row[6]
    assert counts["state:paired_slot_candidate"] == 4
    assert counts["state:exposure_only"] == 1
    assert counts["state:no_slot"] == 2
    assert counts["route:retain_candidate:receiver_nested"] == 1
    assert counts["route:expose_candidate:receiver_call_result_hint"] == 1
    assert counts["value:retain_candidate:parameter_name"] == 3
    assert alias_ledger_row("control.py", "0" * 40, source) == accepted
    # Duplicate/omitted edges must be rejected even if the remaining rows are valid.
    for bad in (routes + [routes[0]], routes[:-1]):
        try:
            ownership_route_ledger_row("control.py", "0" * 40, bad, accepted)
        except AssertionError:
            continue
        raise AssertionError("altered route population accepted")
    # Same name in another class is not a match; the direct test above has B.
    assert ownership_slot(ast.parse("self.payload", mode="eval").body, None) is None


def ownership_population_summary(route_ledger, accepted, components):
    assert len(route_ledger) == len(accepted) == 1465
    engine = [r for r in route_ledger if r[0].startswith(("graph_engine/", "audit_engine/"))]
    graph = [r for r in engine if r[0].startswith(("graph_engine/", "audit_engine/semantic_audit/graph/"))]
    assert len(engine) == 392 and len(graph) == 80
    assert triage_digest(engine) == "0556eecc400653151bc62202e266360b76bde21a37b4c5f0da9db5ca00a90853"
    assert triage_digest(graph) == "a570411764660ca4a27787ab0f36c65768e88203dab8bb0678b12eb041f5e57c"
    assert [r[:2] for r in route_ledger] == [r[:2] for r in accepted]
    assert triage_digest(route_ledger) == "5ff4e0f875996b225f8af6f660c4f902c22e24a0e807b3ef03915a7b675cc21d"
    paired = [r[:2] + [r[5]] for r in engine if r[5]]
    assert paired == [r[:3] for r in P7_1C_3_SCOPE]
    assert len(paired) == 21 and sum(r[2] for r in paired) == 24
    assert sum(bool(r[4]) for r in P7_1C_3_SCOPE) == 16
    assert sum(r[4] for r in P7_1C_3_SCOPE) == 17
    assert [r[:2] + [r[5]] for r in route_ledger if r[5]] == [r[:3] for r in P7_1C_4_SCOPE]
    assert len(P7_1C_4_SCOPE) == 58 and sum(r[2] for r in P7_1C_4_SCOPE) == 71
    assert sum(r[3] for r in P7_1C_4_SCOPE) == 17 and sum(r[4] for r in P7_1C_4_SCOPE) == 11
    assert sum(bool(r[4]) for r in P7_1C_4_SCOPE) == 9
    assert all(r[3] + r[4] <= r[2] for r in P7_1C_4_SCOPE)
    assert all(r[3] + r[4] == r[2] for r in P7_1C_4_SCOPE if r[0].startswith(("audit_engine/", "graph_engine/")))
    totals = Counter()
    for group in components.values():
        totals.update(group)
    assert totals["files"] == 1465 and totals["nonzero_files"] == 1234
    assert totals["routes"] == sum(r[2] for r in route_ledger) == 13420
    assert totals["direction:retain_candidate"] == 5580
    assert totals["direction:expose_candidate"] == 7840
    assert totals["routes"] == sum(totals["state:" + k] for k in OWNERSHIP_ROUTE_STATES)
    assert sum(totals[k] for k in totals if k.startswith("route:")) == totals["routes"]
    assert sum(totals[k] for k in totals if k.startswith("value:")) == totals["routes"]
    assert totals["paired_slots"] <= min(totals["retained_slots"], totals["exposed_slots"])
    summary = {"schema": "ae46/p7.1c.2/ownership-route-cohort/v1",
               "accepted_alias_ledger": OWNERSHIP_ACCEPTED_LEDGER,
               "baseline_commit": EFFECT_BASE, "ledger_sha256": triage_digest(route_ledger),
               "fields": ["path", "blob", "routes", "retained_slots", "exposed_slots", "paired_slots", "counts", "route_sha256"],
               "totals": dict(totals), "components": {k: dict(v) for k, v in components.items()},
               "runtime_qualified": 0}
    raw = json.dumps(route_ledger, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    encoded = json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    assert len(encoded.encode("ascii")) <= OWNERSHIP_TRANSPORT_LIMIT
    assert json.JSONDecoder().decode(decode_mutation_transport(envelope).decode("ascii")) == route_ledger
    assert envelope["sha256"] == summary["ledger_sha256"]
    return summary, encoded


# Pinned route ledger cohort; per-row counts are lexical slots, not runtime proof.
P7_1C_3_SCOPE = [
    ["audit_engine/semantic_audit/ae14/lexical.py","90a85b3ac1266722c760668570bd0ccfb68d6c01",1,"test_p7_1c_3_lexical_owner_isolation",1],
    ["audit_engine/semantic_audit/ae32b/evidence_tools.py","c3f86da9cfb9a258e9a4866200c4db2bf61f55b1",3,"test_p7_1c_3_construction_index_identity",1],
    ["audit_engine/semantic_audit/ae32c/git_object_source.py","031a36dbc808d16c6cc5af472c79f86b0aa59b25",1,"verified Git object/provider lifecycle",0],
    ["audit_engine/semantic_audit/ae32c/investigator.py","02d89fd9f98e0488817c797adce2385f519b5c2f",1,"investigation and bounded provider lifecycle",0],
    ["audit_engine/semantic_audit/evolution/impact.py","65c71bd1246735fd72367e5a9e19b52ef5d73d87",1,"test_p7_1c_3_dependency_profile_identity",1],
    ["audit_engine/semantic_audit/evolution/memory.py","08ed2eb5944fa2263e7432ddfe2ff55cd49eadcf",1,"test_p7_1c_3_memory_record_identity",1],
    ["audit_engine/semantic_audit/graph/backend/adapter_traversal.py","b004a3671501be2e4a8a39841a22eea3588e5fc9",1,"native adapter parity and resource lifetime",0],
    ["audit_engine/semantic_audit/graph/backend/capability_registry.py","0e6bf5f15bee71ed14eddd54dd41838e7466681f",1,"test_p7_1c_3_backend_registry_copy_and_live_view",1],
    ["audit_engine/semantic_audit/graph/backend/networkx_adapter.py","3b770bc3fb54820cd4190114e0fc8eab39003f93",1,"test_p7_1c_3_networkx_projection_alias",1],
    ["audit_engine/semantic_audit/graph/backend/scipy_adapter.py","023b66efe032f5878919c4789404e5d83a19edeb",1,"optional SciPy dependency and sparse projection",0],
    ["audit_engine/semantic_audit/graph/backend/snap_worker_adapter.py","df66bcf305dbcac1430c3deccedf8cefe97ea303",1,"external SNAP worker/cache lifecycle",0],
    ["audit_engine/semantic_audit/graph/builder.py","deea00b87f0e32bc851ff7122375936d40863f5d",1,"test_p7_1c_3_builder_graph_alias",1],
    ["audit_engine/semantic_audit/graph/service.py","835eb3eaebe64135cc2bd3d9938598241e4e8b33",1,"test_p7_1c_3_service_engine_isolation",1],
    ["audit_engine/semantic_audit/high_assurance/executable_witness.py","645d5f0aceeaddd23c874aedf6927e96cd401160",1,"test_p7_1c_3_executable_registry_identity",1],
    ["audit_engine/semantic_audit/high_assurance/proof_artifact.py","61f0e689ec4e82226aa7c7cbac100b35fc7e20e9",1,"test_p7_1c_3_proof_store_registry_identity",1],
    ["audit_engine/semantic_audit/high_assurance/registry.py","5ddd5ee8fea6984407e7c561b414671423b78324",1,"test_p7_1c_3_high_assurance_registry_identity",1],
    ["audit_engine/semantic_audit/high_assurance/unsat_proof.py","8b5601e6392d1dbb176e6022ec850e752599ce1b",1,"test_p7_1c_3_unsat_checker_registry_identity",1],
    ["audit_engine/semantic_audit/high_assurance/verification_bridge.py","3c4cc6b3b84312db5324ebdcf3da7dfed68d1a7b",1,"test_p7_1c_3_verification_bridge_descriptor_identity",1],
    ["audit_engine/semantic_audit/orchestration/profiles.py","cb3b2881db3f57152dbdcddf5c3c90f5623fc422",1,"test_p7_1c_3_profile_catalog_identity",1],
    ["audit_engine/semantic_audit/verification/registry.py","dbf1080b6e70b27f3d3ea91b9c7456978c14433e",1,"test_p7_1c_3_verifier_registry_identity",1],
    ["graph_engine/algorithms/bounded_traversal.py","8c20fdca919402b10226e01467889d90967ca8d1",2,"test_p7_1c_3_bounded_traversal_pending_identity",2],
]

# P7.1c.3: bounded behavioral probes for the paired engine ownership cohort.
# These characterize the current contracts, including intentional live aliases;
# no assertion interprets registry ownership as solver or adapter correctness.
def p7_1c_expect_rejection(error, action):
    import pytest
    with pytest.raises(error):
        action()


def test_p7_1c_3_lexical_owner_isolation():
    from audit_engine.semantic_audit.ae14.lexical import LexicalProgram
    a = ast.parse("import os\ndef f(os):\n    return os\n")
    b = ast.parse("import os\ndef f(os):\n    return os\n")
    first, second = LexicalProgram(a, "probe"), LexicalProgram(b, "probe")
    name = a.body[1].body[0].value
    owner, bindings = first.resolve("os", name)
    assert owner is first.owners[name] and owner is not first.root
    assert [binding.kind for binding in bindings] == ["parameter"]
    assert owner is not second.owners[b.body[1].body[0].value]
    p7_1c_expect_rejection(KeyError, lambda: second.resolve("os", name))


def test_p7_1c_3_construction_index_identity():
    from audit_engine.semantic_audit.ae32b.evidence_tools import _ConstructionGraph
    from audit_engine.semantic_audit.core.semantic_graph import SemanticNode
    a, b = _ConstructionGraph(), _ConstructionGraph()
    node = SemanticNode(node_id="p7", entity_type="SoftwareModule")
    a.add_node(node)
    assert a.get_node("p7") is node and b.get_node("p7") is None
    finished = a.finish()
    assert finished.get_node("p7") is node
    a.nodes.clear()
    p7_1c_expect_rejection(ValueError, a.finish)


def test_p7_1c_3_dependency_profile_identity():
    from audit_engine.semantic_audit.evolution.impact import AuditArtifactDependencyIndex, ArtifactDependencyProfile
    a, b = AuditArtifactDependencyIndex(), AuditArtifactDependencyIndex()
    p = ArtifactDependencyProfile("probe", "z", "graph", "context", upstream_artifact_ids=("a",))
    q = ArtifactDependencyProfile("probe", "a", "graph", "context")
    a.add_profile(p)
    assert a.get("z") is p and b.get("z") is None
    assert a.unresolved_upstream_ids() == ("a",)
    a.add_profile(q)
    assert a.profiles() == (q, p) and not a.unresolved_upstream_ids()
    conflict = ArtifactDependencyProfile("probe", "z", "other", "context")
    p7_1c_expect_rejection(ValueError, lambda: a.add_profile(conflict))
    assert a.get("z") is p


def test_p7_1c_3_memory_record_identity():
    from audit_engine.semantic_audit.evolution.memory import AuditLongTermMemory, MemoryRecord
    a, b = AuditLongTermMemory(), AuditLongTermMemory()
    payload = {"items": [1]}
    record = MemoryRecord.create(artifact_type="probe", artifact_id="a", snapshot_id="s", payload=payload)
    payload["items"].append(2)
    assert record.to_dict()["payload"] == {"items": [1]}
    assert a.append_record(record) is record
    assert a.append_record(record) is record and len(a) == 1
    assert a.get_record(record.record_id) is record and b.get_record(record.record_id) is None
    assert a.records_for_artifact("probe", "a") == a.records_for_snapshot("s") == (record,)
    copy = record.to_dict()
    copy["payload"]["items"].append(3)
    assert record.to_dict()["payload"] == {"items": [1]}


def test_p7_1c_3_backend_registry_copy_and_live_view():
    from audit_engine.semantic_audit.graph.backend.capability_registry import BackendCapabilityRegistry
    a, b = BackendCapabilityRegistry(), BackendCapabilityRegistry()
    adapter = object()
    caps = {"enabled": True}
    a.register("probe", adapter, caps)
    caps["enabled"] = False
    assert a.get("probe")["adapter"] is adapter
    assert a.describe() == {"probe": {"enabled": True}}
    a.describe()["probe"]["enabled"] = False
    assert a.describe()["probe"]["enabled"] is True
    # get exposes the live dictionary; describe returns a detached outer view.
    a.get("probe")["capabilities"]["enabled"] = False
    assert a.describe()["probe"]["enabled"] is False
    assert b.list_backends() == []
    p7_1c_expect_rejection(KeyError, lambda: b.get("probe"))


def test_p7_1c_3_networkx_projection_alias():
    from audit_engine.semantic_audit.graph.backend.networkx_adapter import NetworkXAdapter
    from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    graph = SemanticGraph()
    for key in ("a", "b"):
        graph.add_node(SemanticNode(node_id=key, entity_type="SoftwareModule"))
    graph.add_edge(SemanticEdge(source_id="a", target_id="b", relation_type="IMPORTS"))
    a, b = NetworkXAdapter(graph), NetworkXAdapter(graph)
    assert a.export() is a.backend_graph() and a.export() is not b.export()
    assert a.neighbors("a") == ["b"]
    a.export().add_node("external")
    assert "external" in a.nodes() and "external" not in b.nodes()
    assert graph.get_node("external") is None


def test_p7_1c_3_builder_graph_alias():
    from types import SimpleNamespace
    from audit_engine.semantic_audit.graph.builder import SemanticGraphBuilder
    a, b = SemanticGraphBuilder(), SemanticGraphBuilder()
    result = a.build(SimpleNamespace(imports=[], symbols=[]))
    assert result is a.graph and result is not b.graph
    a.add_file_node("a.py")
    a.add_file_node("a.py")
    assert len(result.nodes) == 1 and result.get_node("a.py") is not None
    assert b.graph.get_node("a.py") is None


def test_p7_1c_3_service_engine_isolation():
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph
    a, b = SemanticGraphAnalysisService(SemanticGraph()), SemanticGraphAnalysisService(SemanticGraph())
    assert a.engine is not b.engine and a.memory is not b.memory
    c = SemanticGraphAnalysisService(SemanticGraph(), memory=a.memory)
    assert c.memory is a.memory and c.engine is not a.engine


def test_p7_1c_3_executable_registry_identity():
    from audit_engine.semantic_audit.high_assurance.executable_witness import (
        ExecutableHarnessRegistry, ExecutableHarnessDescriptor, RegisteredExecutableHarness,
    )
    a, b = ExecutableHarnessRegistry(), ExecutableHarnessRegistry()
    h = RegisteredExecutableHarness(ExecutableHarnessDescriptor("probe", "1"), lambda payload: payload)
    a.register(h)
    assert a.require("probe") is h and a.harnesses() == (h,)
    p7_1c_expect_rejection(ValueError, lambda: a.register(h))
    p7_1c_expect_rejection(KeyError, lambda: b.require("probe"))
    assert a.require("probe") is h


def test_p7_1c_3_proof_store_registry_identity(tmp_path):
    from audit_engine.semantic_audit.high_assurance.proof_artifact import (
        LocalContentAddressedProofStore, ProofArtifactStoreRegistry,
    )
    a, b = ProofArtifactStoreRegistry(), ProofArtifactStoreRegistry()
    store = LocalContentAddressedProofStore(tmp_path, store_id="probe")
    a.register(store)
    assert a.get("probe") is store and a.ids() == ("probe",)
    assert b.get("probe") is None
    p7_1c_expect_rejection(ValueError, lambda: a.register(store))
    assert a.get("probe") is store


def test_p7_1c_3_high_assurance_registry_identity():
    from types import SimpleNamespace
    from audit_engine.semantic_audit.high_assurance.registry import HighAssuranceAdapterRegistry
    a, b = HighAssuranceAdapterRegistry(), HighAssuranceAdapterRegistry()
    adapter = SimpleNamespace(descriptor=SimpleNamespace(adapter_id="probe"))
    a.register(adapter)
    assert a.require("probe") is adapter and a.adapters() == (adapter,) and len(a) == 1
    p7_1c_expect_rejection(ValueError, lambda: a.register(adapter))
    p7_1c_expect_rejection(KeyError, lambda: b.require("probe"))
    assert a.get("probe") is adapter


def test_p7_1c_3_unsat_checker_registry_identity():
    from types import SimpleNamespace
    from audit_engine.semantic_audit.high_assurance.unsat_proof import UnsatProofCheckerRegistry, UnsatProofCheckerDescriptor
    a, b = UnsatProofCheckerRegistry(), UnsatProofCheckerRegistry()
    checker = SimpleNamespace(descriptor=UnsatProofCheckerDescriptor("probe", "1", "probe-format"))
    a.register(checker)
    assert a.get("probe-format") is checker and a.formats() == ("probe-format",)
    p7_1c_expect_rejection(ValueError, lambda: a.register(checker))
    assert b.get("probe-format") is None and a.get("probe-format") is checker


def test_p7_1c_3_profile_catalog_identity():
    from types import SimpleNamespace
    from audit_engine.semantic_audit.orchestration.profiles import VerifierProfileCatalog
    a, b = VerifierProfileCatalog(), VerifierProfileCatalog()
    x, y = SimpleNamespace(verifier_id="z"), SimpleNamespace(verifier_id="a")
    a.register(x)
    a.register(y)
    assert a.get("z") is x and a.profiles() == (y, x) and len(a) == 2
    p7_1c_expect_rejection(ValueError, lambda: a.register(x))
    assert b.get("z") is None and a.get("z") is x


def test_p7_1c_3_verifier_registry_identity():
    from types import SimpleNamespace
    from audit_engine.semantic_audit.verification.registry import VerifierRegistry
    a, b = VerifierRegistry(), VerifierRegistry()
    verifier = SimpleNamespace(descriptor=SimpleNamespace(verifier_id="probe", supported_obligation_types=("probe",)))
    a.register(verifier)
    obligation = SimpleNamespace(requested_verifier_ids=(), obligation_type="probe")
    assert a.get("probe") is verifier and a.compatible(obligation) == (verifier,)
    assert b.get("probe") is None and b.compatible(obligation) == ()
    p7_1c_expect_rejection(ValueError, lambda: a.register(verifier))
    assert a.get("probe") is verifier and len(a) == 1


def test_p7_1c_3_bounded_traversal_pending_identity():
    from graph_engine.algorithms.bounded_traversal import State, LegacyBuilder
    a, b = State("a", 2, 5, 5), State("a", 2, 5, 5)
    assert a.next_expansion() == ("a", 0)
    pending = a.begin("token", "b")
    assert a.pending is pending and b.pending is None
    a.commit("value")
    assert a.pending is None and len(a.steps) == 1 and len(b.steps) == 0
    assert a.steps[0].incidence is pending and a.hits[0].node == "b"
    builder, other = LegacyBuilder(), LegacyBuilder()
    value = object()
    builder.append_indexed(value, "token")
    assert builder.finish()[0] is value and other.finish() == []


def test_p7_1c_3_verification_bridge_descriptor_identity():
    from types import SimpleNamespace
    from audit_engine.semantic_audit.high_assurance.registry import HighAssuranceAdapterRegistry
    from audit_engine.semantic_audit.high_assurance.verification_bridge import ControlledHighAssuranceVerifier
    registry = HighAssuranceAdapterRegistry()
    adapter = SimpleNamespace(descriptor=SimpleNamespace(
        adapter_id="probe", version="1", supported_obligation_types=("probe",),
    ))
    registry.register(adapter)
    executor = SimpleNamespace(registry=registry)
    a, b = ControlledHighAssuranceVerifier(executor, "probe"), ControlledHighAssuranceVerifier(executor, "probe")
    assert a.adapter is b.adapter is adapter
    assert a.descriptor is a.descriptor and a.descriptor == b.descriptor
    assert a.descriptor is not b.descriptor
    assert a.descriptor.verifier_id == "probe"
    adapter.descriptor.version = "2"
    assert a.descriptor.version == b.descriptor.version == "1"


# Complete repository-wide paired-slot partition (accepted P7.1c.2 identities).
P7_1C_4_SCOPE = [
    ["analysis/gap_detector.py","a37fd79bf6f7cbdb0bab633d6aecb51cdfbf8867",1,0,1,"test_p7_1c_4_gap_detector_cache_alias","real cache path; simulated lookup"],
    ["analysis/iteration_history.py","63f25f37c694fcd71999dbe50050504a1b5cb19a",1,0,1,"test_p7_1c_4_iteration_history_copy_and_live_view","real history ownership"],
    ["audit_engine/semantic_audit/ae14/lexical.py","90a85b3ac1266722c760668570bd0ccfb68d6c01",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/ae32b/evidence_tools.py","c3f86da9cfb9a258e9a4866200c4db2bf61f55b1",3,1,2,"test_p7_1c_4_evidence_file_module_membership","real bounded repository snapshot"],
    ["audit_engine/semantic_audit/ae32c/git_object_source.py","031a36dbc808d16c6cc5af472c79f86b0aa59b25",1,0,1,"test_p7_1c_4_git_object_verified_cache","real local Git object verification"],
    ["audit_engine/semantic_audit/ae32c/investigator.py","02d89fd9f98e0488817c797adce2385f519b5c2f",1,0,1,"test_p7_1c_4_investigator_limits_identity","real investigator constructor; inert provider and evidence doubles"],
    ["audit_engine/semantic_audit/evolution/impact.py","65c71bd1246735fd72367e5a9e19b52ef5d73d87",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/evolution/memory.py","08ed2eb5944fa2263e7432ddfe2ff55cd49eadcf",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/graph/backend/adapter_traversal.py","b004a3671501be2e4a8a39841a22eea3588e5fc9",1,0,1,"test_p7_1c_4_native_backend_identity_and_parity","real in-process SciPy traversal"],
    ["audit_engine/semantic_audit/graph/backend/capability_registry.py","0e6bf5f15bee71ed14eddd54dd41838e7466681f",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/graph/backend/networkx_adapter.py","3b770bc3fb54820cd4190114e0fc8eab39003f93",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/graph/backend/scipy_adapter.py","023b66efe032f5878919c4789404e5d83a19edeb",1,0,1,"test_p7_1c_4_scipy_projection_ownership","real sparse projection"],
    ["audit_engine/semantic_audit/graph/backend/snap_worker_adapter.py","df66bcf305dbcac1430c3deccedf8cefe97ea303",1,0,1,"test_p7_1c_4_snap_audit_cache_transport_boundary","real cache method; simulated RPC; no worker qualification"],
    ["audit_engine/semantic_audit/graph/builder.py","deea00b87f0e32bc851ff7122375936d40863f5d",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/graph/service.py","835eb3eaebe64135cc2bd3d9938598241e4e8b33",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/high_assurance/executable_witness.py","645d5f0aceeaddd23c874aedf6927e96cd401160",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/high_assurance/proof_artifact.py","61f0e689ec4e82226aa7c7cbac100b35fc7e20e9",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/high_assurance/registry.py","5ddd5ee8fea6984407e7c561b414671423b78324",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/high_assurance/unsat_proof.py","8b5601e6392d1dbb176e6022ec850e752599ce1b",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/high_assurance/verification_bridge.py","3c4cc6b3b84312db5324ebdcf3da7dfed68d1a7b",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/orchestration/profiles.py","cb3b2881db3f57152dbdcddf5c3c90f5623fc422",1,1,0,"","prior probe, no extension"],
    ["audit_engine/semantic_audit/verification/registry.py","dbf1080b6e70b27f3d3ea91b9c7456978c14433e",1,1,0,"","prior probe, no extension"],
    ["docs/audit-engine/regression-campaign/profile_p6f1_workload.py","6f0ffa1f1df5345171611bec1e6c6385e7bc661c",1,0,0,"","documented workload; source-only deferred"],
    ["graph_engine/algorithms/bounded_traversal.py","8c20fdca919402b10226e01467889d90967ca8d1",2,2,0,"","prior probe, no extension"],
    ["processing/label_registry.py","bd11f1804a4a81f5e7c88fc46bb0876a4747a365",2,0,2,"test_p7_1c_4_label_registry_immutable_identity","real immutable registry"],
    ["providers/openai_compatible.py","bc03ba138d17cf20db0335a1cb7496b38b8c2d58",2,0,0,"","non-engine production; source-only deferred"],
    ["scripts/audit_gap_detector_contract.py","9f78a34976a482a9e6a32ae7bc665abdc713b17a",1,0,0,"","diagnostic script; source-only deferred"],
    ["scripts/audit_stage3_5d_evidence_relevance.py","d96d2e4b67317262969102dc091630ddf0900f63",2,0,0,"","diagnostic script; source-only deferred"],
    ["scripts/audit_stage4_5c_validity_extractor.py","609815c4566218dd3d12f3efd024770b04dcd27b",2,0,0,"","diagnostic script; source-only deferred"],
    ["scripts/audit_stage5_final.py","76a24243b6bf750a7665717f162f2456706a36a0",1,0,0,"","diagnostic script; source-only deferred"],
    ["scripts/audit_stage5_targeted.py","912f569fa59f89efcff6323796d4672cd214415c",1,0,0,"","diagnostic script; source-only deferred"],
    ["scripts/audit_stage7_relationship_analyzer.py","171f12fc8c6f02e58cd16cf048015b039b92fe6d",1,0,0,"","diagnostic script; source-only deferred"],
    ["scripts/audit_stage7_relationship_service.py","9f72bc420f0bed1ed946b586b0eb869ec237790d",1,0,0,"","diagnostic script; source-only deferred"],
    ["tests/semantic_audit/test_ae31_report_only_diagnosis.py","d8e6da11b63dab0396de418e248dcd80fc284abc",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_audit/test_ae32c_endpoint_negotiation.py","08d9e123131875abf1056931eff702a0a9adcaef",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_audit/test_ae32c_patch4_incident_evaluation.py","9cdc1366edc0d77a768919e9ef3a8e8121067a99",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_ae32c_github_publication.py","b90f97fcfebfeea16d8db38ac454c4d23cdb4064",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_e83_multi_backend_traversal.py","bfe6404e6e17e3bc009486db7435cc3321ba1030",3,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7513_extractor_execution.py","6085237aa9b24002d253ddd825f61988e4ac3dd4",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7514_execution_obligation_reconciliation.py","daf61d0d105d87e9107b13671f6b454708a447be",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7515_typed_evidence.py","f9d8809f3f49275a33c1d7dcdd47d0ccb863a9ab",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7525_cross_store_consistency.py","9b2aa1eb6cba91e478041193812f4835c4c4ede6",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7_5_38_a4_github_provenance.py","2d7e80eebb96961913224b9d35241507d0cab717",2,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7_5_38_a4_github_store.py","b2556570084f8ae927e9a5e37363cdfd7af2068d",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7_5_38_a4_role_verification.py","04b9c8252ea8e973b5b32e1a03aacdc86eff8f27",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_m7_5_38_git_ledger.py","5b1afd69d3a31ad13b0888576d44458d8dccf4c0",2,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_graph/test_snap_worker_adapter.py","de89c43c6280376100599c86a0aab591782f6a21",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/semantic_high_assurance/test_policy_registry.py","d90d136362cf3f3ccc40602b445e71e042cd69b5",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/structural_organization/_f2k5d_neutral_prototype.py","2af1abc869ce4c58c5738f209f49dc847f706a46",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/structural_organization/test_f2g3_detached_binding.py","c2f956554efc666dd196a417b6541dc787eb9943",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/structural_organization/test_f2g3_r3_evidence_bundle.py","fa05d5897f6e473b2f9e4dc81f69aa7a2f30039b",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/structural_organization/test_f2k6b2d2a_unified_producer.py","e4add8beddd1a6b3765839cc4d746edcc1ada3a4",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/test_cloudflare_native_tool_calls.py","d434db5f9e3764f37b225431510a0e2762f7da41",2,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/test_cloudflare_provider_response_safety.py","d15c3aa36c7b5c28aa0fdeed762498d80ee42644",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/test_provider_openai_compatible.py","318c05a9321935f6ff14c74cc11a33dcf5053e0e",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/test_provider_response_limits.py","5ae2bff069b021cc22b6b403d51b4973f747b215",2,0,0,"","test fixture / harness; source-only deferred"],
    ["tests/test_semantic_scholar_reliability.py","0677f37f9933d13dc9f0d5af388576a394af3284",1,0,0,"","test fixture / harness; source-only deferred"],
    ["tools/ae32d_c3_executor.py","07caa90d2cf25bff7c3cd3a09d0e2509855ee25e",1,0,0,"","tooling; source-only deferred"],
]


# P7.1c.4: residual engine slots and selected neighboring production boundaries.
def test_p7_1c_4_evidence_file_module_membership(tmp_path):
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools, EvidenceToolError
    first = tmp_path / "first"
    second = tmp_path / "second"
    first.mkdir()
    second.mkdir()
    (first / "alpha.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (second / "beta.py").write_text("def g():\n    return 2\n", encoding="utf-8")
    a = RepositoryEvidenceTools(first, graph_backend="reference", defer_graph_service=True)
    b = RepositoryEvidenceTools(second, graph_backend="reference", defer_graph_service=True)
    try:
        assert a.file_nodes["alpha.py"] == a._resolve_node("alpha.py") == "file:alpha.py"
        assert a.module_nodes["alpha"] == a._resolve_node("alpha") == "module:alpha"
        assert a.graph.get_node("file:alpha.py") is not None
        assert a.graph.get_node("module:alpha") is not None
        assert "alpha.py" not in b.file_nodes and "alpha" not in b.module_nodes
        p7_1c_expect_rejection(EvidenceToolError, lambda: b._resolve_node("alpha.py"))
        p7_1c_expect_rejection(EvidenceToolError, lambda: b._resolve_node("alpha"))
    finally:
        a.close()
        b.close()


def test_p7_1c_4_git_object_verified_cache(tmp_path):
    from audit_engine.semantic_audit.ae32c.git_object_source import GitObjectSourceProvider, GitObjectSourceError
    def digest(value):
        return hashlib.sha256((json.dumps(value, ensure_ascii=False, sort_keys=True,
                                          separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")).hexdigest()
    git(tmp_path, "init", "-q", "--template=")
    git(tmp_path, "config", "user.name", "Ownership fixture")
    git(tmp_path, "config", "user.email", "ownership@example.invalid")
    path = tmp_path / "probe.py"
    payload = b"answer = 1\n"
    path.write_bytes(payload)
    git(tmp_path, "add", "probe.py")
    git(tmp_path, "-c", "commit.gpgsign=false", "commit", "-qm", "ownership fixture")
    def ident(*args):
        return git(tmp_path, *args).decode("ascii").strip()
    commit = ident("rev-parse", "HEAD")
    source = {"commit_oid": commit, "root_tree_oid": ident("rev-parse", "HEAD^{tree}"),
              "commit_oid_algorithm": ident("rev-parse", "--show-object-format")}
    entries = [{"path": "probe.py", "mode": "100644", "object_type": "blob",
                "git_object_oid": ident("rev-parse", "HEAD:probe.py"),
                "content_sha256": hashlib.sha256(payload).hexdigest()}]
    manifest = {"manifest_schema": "ae32c/source-snapshot-manifest/v1",
                "source": source, "source_snapshot_id": digest(source),
                "source_inventory": {"entries": entries, "entry_count": 1, "sha256": digest(entries)},
                "status": "VERIFIED", "verification": {"status": "VERIFIED"}}
    manifest["manifest_sha256"] = digest(manifest)
    a, b = GitObjectSourceProvider(tmp_path, manifest), GitObjectSourceProvider(tmp_path, manifest)
    path.write_bytes(b"answer = 2\n")
    assert a.coverage_report()["verified_blob_count"] == 0
    data = a.read_entry("probe.py")
    assert data == payload and a.read_entry("probe.py") is data
    assert a.coverage_report()["verified_blob_count"] == 1
    assert b.coverage_report()["verified_blob_count"] == 0
    assert b.read_entry("probe.py") == payload
    p7_1c_expect_rejection(GitObjectSourceError, lambda: a.read_entry("missing.py"))
    assert a.coverage_report()["verified_blob_count"] == 1


def test_p7_1c_4_investigator_limits_identity(tmp_path):
    from dataclasses import FrozenInstanceError
    from types import SimpleNamespace
    from audit_engine.semantic_audit.ae32c.investigator import RepositoryInvestigator, InvestigationLimits
    limits = InvestigationLimits(max_rounds=4, max_tokens_per_call=400, finalization_max_tokens_per_call=800)
    def create(**kwargs):
        return RepositoryInvestigator(tmp_path, SimpleNamespace(), evidence_tools=SimpleNamespace(),
                                      clock=lambda: 0.0, id_factory=lambda: "ownership-probe", **kwargs)
    a, b = create(limits=limits), create()
    assert a.limits is limits and b.limits is not limits
    assert a._response_token_limit(1) == 400
    assert a._response_token_limit(4) == 800
    p7_1c_expect_rejection(FrozenInstanceError, lambda: setattr(limits, "max_rounds", 9))
    assert a.limits.max_rounds == 4


def p7_1c_4_small_graph():
    from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    graph = SemanticGraph()
    for node in ("a", "b"):
        graph.add_node(SemanticNode(node_id=node, entity_type="SoftwareModule"))
    for relation in ("IMPORTS", "USES"):
        graph.add_edge(SemanticEdge(source_id="a", target_id="b", relation_type=relation))
    return graph


def test_p7_1c_4_native_backend_identity_and_parity():
    from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
    graph = p7_1c_4_small_graph()
    engine = NativeAdapterGraphTraversalEngine(graph, "scipy", verify_parity=True)
    try:
        assert engine.backend_name == "scipy"
        assert engine.graph is not graph
        result = engine.walk("a", direction="outgoing", max_depth=1)
        assert {(step.source_id, step.target_id, step.relation_type) for step in result.steps} == {
            ("a", "b", "IMPORTS"), ("a", "b", "USES")}
        assert engine.backend_name == "scipy"
    finally:
        engine.close()


def test_p7_1c_4_scipy_projection_ownership():
    from audit_engine.semantic_audit.graph.backend.scipy_adapter import SciPyAdapter
    graph = p7_1c_4_small_graph()
    a, b = SciPyAdapter(graph), SciPyAdapter(graph)
    assert a.export() is a.backend_graph() is a.matrix
    assert b.matrix is not a.matrix
    assert a.neighbors("a") == ["b"]
    assert int(a.matrix.sum()) == int(b.matrix.sum()) == 2
    assert len(list(a.iter_native_edges())) == 2
    a.matrix.data[0] = 3
    assert int(b.matrix.sum()) == 2 and len(graph.edges) == 2
    p7_1c_expect_rejection(ValueError, lambda: list(a.iter_native_edges()))


def test_p7_1c_4_snap_audit_cache_transport_boundary():
    from types import SimpleNamespace
    from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import SNAPWorkerAdapter, SNAPWorkerProtocolError
    # Deliberately test the real cache/read API with a controlled RPC seam.
    # This is not a Docker, transport-framing, or SNAP-native execution test.
    adapter = SNAPWorkerAdapter.__new__(SNAPWorkerAdapter)
    adapter._projection = SimpleNamespace(nodes=[None], edges=[])
    adapter._audit_cache = None
    adapter._edge_ids = {}
    calls = []
    def request(operation):
        calls.append(operation)
        return {"nodes": [{"id": "p", "metadata": {"items": [len(calls)]}}], "edges": []}
    adapter._request = request
    original = adapter._ensure_audit()
    assert adapter._ensure_audit() is original and calls == ["audit"]
    node = next(adapter.iter_native_nodes())
    node["metadata"]["items"].append(99)
    assert original["nodes"][0]["metadata"]["items"] == [1]
    adapter.refresh_native_audit()
    assert calls == ["audit", "audit"] and adapter._ensure_audit() is not original
    assert next(adapter.iter_native_nodes())["metadata"]["items"] == [2]
    adapter._request = lambda operation: {"nodes": [], "edges": []}
    p7_1c_expect_rejection(SNAPWorkerProtocolError, adapter.refresh_native_audit)
    assert adapter._audit_cache is None


def test_p7_1c_4_gap_detector_cache_alias(monkeypatch):
    from analysis.gap_detector import GapDetector
    a, b = GapDetector({"gap_detection": {"wikipedia_pages": []}}), GapDetector({})
    calls = []
    def related(topic):
        calls.append(topic)
        return ["probe-topic"]
    monkeypatch.setattr(a, "_fetch_related_topics", related)
    monkeypatch.setattr("analysis.gap_detector.time.time", lambda: 101)
    def reject(*args, **kwargs):
        raise AssertionError("network must not be used on a cache hit")
    monkeypatch.setattr("analysis.gap_detector.requests.get", reject)
    first = a.fetch_wikipedia_taxonomy()
    assert first and first is a.wiki_cache
    assert a.fetch_wikipedia_taxonomy() is first and len(calls) == 1
    assert b.wiki_cache == []


def test_p7_1c_4_iteration_history_copy_and_live_view():
    from analysis.iteration_history import IterationHistory
    a, b = IterationHistory(), IterationHistory()
    counts = {"probe": 2}
    a.set_anomaly_counts(counts)
    counts["probe"] = 9
    assert a.get_anomaly_counts() == {"probe": 2}
    a.get_anomaly_counts()["probe"] = 7
    assert a.get_anomaly_counts() == {"probe": 2}
    a.to_dict()["anomaly_counts"]["probe"] = 3
    assert a.get_anomaly_counts() == {"probe": 3}
    assert b.get_anomaly_counts() == {}


def test_p7_1c_4_label_registry_immutable_identity():
    from processing.label_registry import LabelRegistry, LabelRecord, LabelRegistryError
    from dataclasses import FrozenInstanceError
    rec = LabelRecord("probe", "equation", "eq:probe")
    entries = [rec]
    a, b = LabelRegistry(entries), LabelRegistry([])
    entries.clear()
    assert a.records == (rec,) and a.resolve("probe") is rec
    assert a.target_ids == frozenset({"probe"}) and a.labels == frozenset({"eq:probe"})
    p7_1c_expect_rejection(LabelRegistryError, lambda: b.resolve("probe"))
    p7_1c_expect_rejection(LabelRegistryError, lambda: LabelRegistry([rec, rec]))
    p7_1c_expect_rejection(FrozenInstanceError, lambda: setattr(rec, "target_id", "other"))


# P7.1c.5: exact historical residual routes and evidence disposition.
P7_1C_5_SCOPE = [
    ["docs/audit-engine/regression-campaign/profile_p6f1_workload.py","6f0ffa1f1df5345171611bec1e6c6385e7bc661c",1,"isolated_observer_synthetic_frame","test_p7_1c_5_observer_rows",[["Observer",68,"self","rows",[["retain_candidate","__init__",77],["retain_candidate","row",157],["expose_candidate","row",160]]]],"164aeebdc1ce2aaffe46c75beb9beb2d3e1a60382e5fa0bd18c13f9cfd4314ca"],
    ["providers/openai_compatible.py","bc03ba138d17cf20db0335a1cb7496b38b8c2d58",2,"production_provider_local_state","test_p7_1c_5_provider_budget_state",[["OpenAICompatibleProvider",241,"self","logical_calls",[["retain_candidate","__init__",283],["expose_candidate","total_calls",400]]],["OpenAICompatibleProvider",241,"self","max_tokens_per_call",[["retain_candidate","__init__",268],["expose_candidate","_effective_max_tokens",414]]]],"ba570a0e807759045f77f59e6e8676e637755e48604fb888a8e8c36843fbd712"],
    ["scripts/audit_gap_detector_contract.py","9f78a34976a482a9e6a32ae7bc665abdc713b17a",1,"isolated_fixture_class","test_p7_1c_5_gap_script_response",[["StubResponse",16,"self","payload",[["retain_candidate","__init__",18],["expose_candidate","json",24]]]],"713afd6a4a5dac8c1c4296b06d65a81c14d8b77e52eb353f2ff4cf9f9881b39f"],
    ["scripts/audit_stage3_5d_evidence_relevance.py","d96d2e4b67317262969102dc091630ddf0900f63",2,"isolated_fixture_class","test_p7_1c_5_evidence_relevance_script",[["StubProvider",9,"self","exhausted",[["retain_candidate","__init__",12],["expose_candidate","budget_exhausted",16]]],["StubParser",23,"self","parsed",[["retain_candidate","__init__",25],["expose_candidate","parse",28]]]],"b9b1d8ec1b3d3a8013edaf63e4117d90bd8c05ba6724aa7102d0e6046b043a96"],
    ["scripts/audit_stage4_5c_validity_extractor.py","609815c4566218dd3d12f3efd024770b04dcd27b",2,"isolated_fixture_class","test_p7_1c_5_validity_extractor_script",[["StubProvider",7,"self","exhausted",[["retain_candidate","__init__",10],["expose_candidate","budget_exhausted",14]]],["StubProvider",7,"self","response",[["retain_candidate","__init__",9],["expose_candidate","generate",18]]]],"e8cfd09cd65308244e4a2f272b5bfada2adb4564eae7588f54707587f8a03df5"],
    ["scripts/audit_stage5_final.py","76a24243b6bf750a7665717f162f2456706a36a0",1,"isolated_fixture_class","test_p7_1c_5_stage5_final_script",[["StubProvider",31,"self","exhausted",[["retain_candidate","__init__",34],["expose_candidate","budget_exhausted",44]]]],"4006cfabee19504c2fcca90d7c296f7f6a06423090190eff2fdda5ed6a720773"],
    ["scripts/audit_stage5_targeted.py","912f569fa59f89efcff6323796d4672cd214415c",1,"isolated_fixture_class","test_p7_1c_5_stage5_targeted_script",[["StubProvider",23,"self","exhausted",[["retain_candidate","__init__",27],["expose_candidate","budget_exhausted",30]]]],"da44f9003addb9a4788051013ea4816adf03d46c943bdfa6e9a3a82fbc7b679e"],
    ["scripts/audit_stage7_relationship_analyzer.py","171f12fc8c6f02e58cd16cf048015b039b92fe6d",1,"isolated_fixture_class","test_p7_1c_5_stage7_analyzer_script",[["StubProvider",25,"self","exhausted",[["retain_candidate","__init__",28],["expose_candidate","budget_exhausted",32]]]],"4571de2f1a4cce2de3b8e4bf213fd0fc71c0edd9d0402b234b370484faf1ca62"],
    ["scripts/audit_stage7_relationship_service.py","9f72bc420f0bed1ed946b586b0eb869ec237790d",1,"isolated_fixture_class","test_p7_1c_5_stage7_service_script",[["StubProvider",23,"self","exhausted",[["retain_candidate","__init__",26],["expose_candidate","budget_exhausted",30]]]],"7cc1a957165331c7b16f4cf400214be2ec8ba853c9f68951ff609afa5ffb6fc8"],
    ["tests/semantic_audit/test_ae31_report_only_diagnosis.py","d8e6da11b63dab0396de418e248dcd80fc284abc",1,"isolated_fixture_class","test_p7_1c_5_ae31_response_fixture",[["FakeResponse",348,"self","_data",[["retain_candidate","__init__",351],["expose_candidate","json",355]]]],"bcdd72c5370e04418a627b8436eab7634ee842d500a80ae951ec90b78b49ac8c"],
    ["tests/semantic_audit/test_ae32c_endpoint_negotiation.py","08d9e123131875abf1056931eff702a0a9adcaef",1,"isolated_fixture_class","test_p7_1c_5_endpoint_response_fixture",[["FakeHTTPResponse",29,"self","data",[["retain_candidate","__init__",31],["expose_candidate","json",36]]]],"5c0b9caedf8c4fef2bc77ceddab3301eedc4022d4f05936d51aac2ae57fb2007"],
    ["tests/semantic_audit/test_ae32c_patch4_incident_evaluation.py","9cdc1366edc0d77a768919e9ef3a8e8121067a99",1,"isolated_fixture_class","test_p7_1c_5_preflight_response_queue",[["PreflightFakeProvider",805,"self","responses",[["retain_candidate","__init__",810],["expose_candidate","chat",820],["expose_candidate","chat_with_response_tool",852]]]],"6a3d760b39525939ebaa14719dc67b271e2193d9fa8d92dcca395ce7775c523f"],
    ["tests/semantic_graph/test_ae32c_github_publication.py","b90f97fcfebfeea16d8db38ac454c4d23cdb4064",1,"isolated_fixture_class","test_p7_1c_5_github_publication_fake_commits",[["FakeGitHub",17,"self","commits",[["retain_candidate","__init__",20],["expose_candidate","request",45],["retain_candidate","request",53]]]],"3ca4830eb2af8ef18abc6432d34172550f5561b08f505543a9b7378503024f35"],
    ["tests/semantic_graph/test_e83_multi_backend_traversal.py","bfe6404e6e17e3bc009486db7435cc3321ba1030",3,"isolated_fixture_class","test_p7_1c_5_snap_graph_fixture",[["_SnapNode",200,"self","_id",[["retain_candidate","__init__",202],["expose_candidate","GetId",205]]],["_FakeTNEANet",222,"self","edge_values",[["retain_candidate","AddStrAttrDatE",253],["retain_candidate","AddIntAttrDatE",256],["expose_candidate","GetStrAttrDatE",271],["expose_candidate","GetIntAttrDatE",274]]],["_FakeTNEANet",222,"self","node_values",[["retain_candidate","AddStrAttrDatN",250],["expose_candidate","GetStrAttrDatN",268]]]],"357a86998e44540dc03d6540ee8526fac54b9a9fae7d5d7f8c8881f91af2695a"],
    ["tests/semantic_graph/test_m7513_extractor_execution.py","6085237aa9b24002d253ddd825f61988e4ac3dd4",1,"isolated_fixture_class","test_p7_1c_5_committed_reader_fixture",[["_CommittedBytesReader",53,"self","blobs",[["retain_candidate","__init__",55],["expose_candidate","read_entry",62]]]],"5486a1e42fdf7805e9ad898f846f18f6301dc10951d14f76e3ba6de22fff9062"],
    ["tests/semantic_graph/test_m7514_execution_obligation_reconciliation.py","daf61d0d105d87e9107b13671f6b454708a447be",1,"isolated_fixture_class","test_p7_1c_5_reconciliation_reader_fixture",[["Reader",96,"self","raw",[["retain_candidate","__init__",98],["expose_candidate","read_entry",106]]]],"fce03171388d3ee43e812f7070cb71fa66f2b7a54ef39af937d28f410ed99406"],
    ["tests/semantic_graph/test_m7515_typed_evidence.py","f9d8809f3f49275a33c1d7dcdd47d0ccb863a9ab",1,"isolated_fixture_class","test_p7_1c_5_typed_evidence_reader_fixture",[["Reader",148,"self","files",[["retain_candidate","__init__",150],["expose_candidate","read_entry",157]]]],"0dda647eca1f1ffa6b3bffb2e1973299a2aa6cdf0de5a419347fb609baf80a94"],
    ["tests/semantic_graph/test_m7525_cross_store_consistency.py","9b2aa1eb6cba91e478041193812f4835c4c4ede6",1,"deferred_integration","cross-store invalidation fixture requires dedicated integration profile",[["CrossStoreConsistencyFailureInjectionTests",14,"self","fixture",[["retain_candidate","setUp",16],["expose_candidate","_invalidate",22]]]],"50081ba1d25ad108aa80ba0f32acb568889abe99cb61c5c7362d1302c88825db"],
    ["tests/semantic_graph/test_m7_5_38_a4_github_provenance.py","2d7e80eebb96961913224b9d35241507d0cab717",2,"isolated_fixture_class","test_p7_1c_5_provenance_http_fixtures",[["FakeResponse",190,"self","_payload",[["retain_candidate","__init__",195],["expose_candidate","json",199]]],["FakeSession",202,"self","responses",[["retain_candidate","__init__",204],["expose_candidate","get",214]]]],"5d5fff6d9284795b36b9198299f9c9fbf934c0a739745b8cdc5ef8a6a5f2d79a"],
    ["tests/semantic_graph/test_m7_5_38_a4_github_store.py","b2556570084f8ae927e9a5e37363cdfd7af2068d",1,"isolated_fixture_class","test_p7_1c_5_github_store_response_fixture",[["Response",16,"self","payload",[["retain_candidate","__init__",20],["expose_candidate","json",23]]]],"3ea6556cf0cef5587b2eb02111b5fb4cca79002f25bc6e7b1e5c743ee78a4dd6"],
    ["tests/semantic_graph/test_m7_5_38_a4_role_verification.py","04b9c8252ea8e973b5b32e1a03aacdc86eff8f27",1,"isolated_fixture_class","test_p7_1c_5_role_store_fixture",[["MemoryGitStore",486,"self","commit",[["retain_candidate","__init__",488],["retain_candidate","append",501],["expose_candidate","append",503]]]],"836d8e256187b7e6bd48b716cb1c9d7a65fcfc5830d5ee54ecca9f67adee354c"],
    ["tests/semantic_graph/test_m7_5_38_git_ledger.py","5b1afd69d3a31ad13b0888576d44458d8dccf4c0",2,"isolated_fixture_class","test_p7_1c_5_git_ledger_fixture",[["MemoryGitStore",30,"self","commit",[["retain_candidate","__init__",35],["retain_candidate","append",52],["expose_candidate","append",54]]],["Response",287,"self","_payload",[["retain_candidate","__init__",289],["expose_candidate","json",293]]]],"cf22a7e038fdd08e6318e93e07c2a87bbb4bf32ecf200fa9f8a174a565e8c790"],
    ["tests/semantic_graph/test_snap_worker_adapter.py","de89c43c6280376100599c86a0aab591782f6a21",1,"isolated_fixture_class","test_p7_1c_5_snap_process_fixture",[["_FakeProcess",144,"self","returncode",[["retain_candidate","__init__",157],["expose_candidate","poll",171],["retain_candidate","wait",174],["retain_candidate","terminate",180],["retain_candidate","kill",186]]]],"fb02b39700a61c4d3da95ff443714526bb3aa7dd95e2dd0a62d05d2ea8e49bfe"],
    ["tests/semantic_high_assurance/test_policy_registry.py","d90d136362cf3f3ccc40602b445e71e042cd69b5",1,"isolated_fixture_class","test_p7_1c_5_denied_adapter_fixture",[["NeverRunAdapter",22,"self","_descriptor",[["retain_candidate","__init__",23],["expose_candidate","descriptor",25]]]],"6f0fe94b89bf8831667de0ae211aac1dcc969e4e154905c8909e65abadb40a12"],
    ["tests/structural_organization/_f2k5d_neutral_prototype.py","2af1abc869ce4c58c5738f209f49dc847f706a46",1,"isolated_fixture_class","test_p7_1c_5_neutral_prototype_fixture",[["State",62,"self","pending",[["retain_candidate","__init__",80],["retain_candidate","begin",105],["expose_candidate","begin",106],["retain_candidate","commit",111]]]],"5392ee7a8b69c3e39ef6503c5a64e9a808dfb2f2c3f00a5803ae271369eae82e"],
    ["tests/structural_organization/test_f2g3_detached_binding.py","c2f956554efc666dd196a417b6541dc787eb9943",1,"prior_integration_evidence","test_fresh_binding_frozen_registry_reuse_and_owned_publication",[["DetachedRunner",74,"self","_records",[["retain_candidate","__init__",78],["expose_candidate","record",82],["retain_candidate","_execute",182]]]],"313b6900c77a398c79ec3bedfacf7af823ad81528f0521061f2f752b45bc4532"],
    ["tests/structural_organization/test_f2g3_r3_evidence_bundle.py","fa05d5897f6e473b2f9e4dc81f69aa7a2f30039b",1,"prior_integration_evidence","test_reader_refusal_prevents_publication_and_prior_record_survives",[["R3Runner",101,"self","_records",[["expose_candidate","evidence",104],["retain_candidate","_execute",212]]]],"d0c890f95000480b0c2b7287dc0389de8705e3f664bed10aaa00906855382139"],
    ["tests/structural_organization/test_f2k6b2d2a_unified_producer.py","e4add8beddd1a6b3765839cc4d746edcc1ada3a4",1,"isolated_fixture_class","test_p7_1c_5_legacy_builder_fixture",[["LegacyBuilder",71,"self","_rows",[["retain_candidate","__init__",74],["expose_candidate","finish",83]]]],"7f95d9da9d5d852628da196566e6dc413274ec27cb4da5a801d6b155b26aa792"],
    ["tests/test_cloudflare_native_tool_calls.py","d434db5f9e3764f37b225431510a0e2762f7da41",2,"isolated_fixture_class","test_p7_1c_5_cloudflare_native_fixtures",[["FakeResponse",18,"self","_payload",[["retain_candidate","__init__",20],["expose_candidate","json",26]]],["RawChunkResponse",1557,"self","chunks",[["retain_candidate","__init__",1560],["expose_candidate","iter_content",1565]]]],"a0e0cea2d56af801042f2a457178f5819259459bfa41d8f608bd7cdc269a9262"],
    ["tests/test_cloudflare_provider_response_safety.py","d15c3aa36c7b5c28aa0fdeed762498d80ee42644",1,"isolated_fixture_class","test_p7_1c_5_cloudflare_safety_fixture",[["FakeResponse",6,"self","_payload",[["retain_candidate","__init__",8],["expose_candidate","json",13]]]],"f93bfa63997ea376d950c750cfa9f6eb017a8417736538bde5dc708e832c58d7"],
    ["tests/test_provider_openai_compatible.py","318c05a9321935f6ff14c74cc11a33dcf5053e0e",1,"isolated_fixture_class","test_p7_1c_5_openai_response_fixture",[["FakeResponse",8,"self","_payload",[["retain_candidate","__init__",11],["expose_candidate","json",15]]]],"458be4c5a2af6e4a3fb6429d750d03b8adc1a4963be79727dd97781dab6bbd3e"],
    ["tests/test_provider_response_limits.py","5ae2bff069b021cc22b6b403d51b4973f747b215",2,"isolated_fixture_class","test_p7_1c_5_response_limit_fixtures",[["FakeResponse",10,"self","payload",[["retain_candidate","__init__",12],["expose_candidate","json",18]]],["StreamResponse",39,"self","body",[["retain_candidate","__init__",42],["expose_candidate","iter_content",46]]]],"da4ee8ef5bcea50ef81e8ee1384df6485e407b2bd4128d86724e9748aa5bd9c1"],
    ["tests/test_semantic_scholar_reliability.py","0677f37f9933d13dc9f0d5af388576a394af3284",1,"isolated_fixture_class","test_p7_1c_5_scholar_response_fixture",[["FakeResponse",7,"self","_data",[["retain_candidate","__init__",10],["expose_candidate","json",15]]]],"a211a9bcabe60a823f8a73adcda9e4f168e6babe43f1b81b45e0ab47026daec9"],
    ["tools/ae32d_c3_executor.py","07caa90d2cf25bff7c3cd3a09d0e2509855ee25e",1,"tool_session_with_controlled_dependencies","test_p7_1c_5_c3_session_single_binding",[["C3ExecutionSession",191,"self","_investigator",[["retain_candidate","build_investigator",219],["expose_candidate","build_investigator",245]]]],"24626945d2c4f04f01be8f6a960fa18c0ca5c9842e224450f0bbbb9a1d0927cc"],
]


# P7.1c.5 fixture semantics. Execute only selected, pinned class definitions,
# not the enclosing diagnostic script or test module. This is intentionally
# isolated fixture behavior, never a native backend/production qualification.
def p7_1c_5_fixture(index, names, **bindings):
    import sys
    from types import ModuleType
    row = P7_1C_5_SCOPE[index]
    path, blob = row[:2]
    raw = git(ROOT, "cat-file", "blob", blob)
    assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == blob
    tree = ast.parse(raw, filename=path)
    selected = []
    for name in names:
        candidates = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef) and n.name == name]
        lines = {slot[1] for slot in row[5] if slot[0] == name}
        if lines:
            candidates = [n for n in candidates if n.lineno in lines]
        assert len(candidates) == 1, (path, name)
        selected.append(candidates[0])
    mod = ModuleType("_p7_1c_5_fixture_" + str(index))
    mod.__dict__.update(bindings)
    # Dataclasses may resolve annotations against their defining module.
    assert mod.__name__ not in sys.modules
    sys.modules[mod.__name__] = mod
    try:
        exec(compile(ast.Module(body=selected, type_ignores=[]), path, "exec", dont_inherit=True), mod.__dict__)
    finally:
        del sys.modules[mod.__name__]
    return tuple(mod.__dict__[name] for name in names)


def test_p7_1c_5_observer_rows(tmp_path):
    from types import SimpleNamespace
    (Observer,) = p7_1c_5_fixture(0, ["Observer"], GRAPH="audit_engine/semantic_audit/graph/",
                                 TARGETS={}, WITNESS_CHILDREN=set(), perf_counter=lambda: 0.0)
    a, b = Observer(tmp_path, tmp_path / "a.json", {}), Observer(tmp_path, tmp_path / "b.json", {})
    frame = SimpleNamespace(f_back=None, f_code=SimpleNamespace(co_name="probe", co_filename="probe.py"), f_locals={})
    row = a.row(frame, "probe.py", "probe")
    row["calls"] = 2
    assert a.row(frame, "probe.py", "probe") is row
    assert b.row(frame, "probe.py", "probe")["calls"] == 0


def test_p7_1c_5_provider_budget_state(monkeypatch):
    from providers.openai_compatible import OpenAICompatibleProvider
    monkeypatch.delenv("FEA_BENCHMARK_MODE", raising=False)
    a = OpenAICompatibleProvider("openrouter", "fixture-key", "fixture-model", max_tokens_per_call=400, max_logical_calls=1)
    b = OpenAICompatibleProvider("openrouter", "fixture-key", "fixture-model", max_tokens_per_call=800)
    assert a.total_calls == b.total_calls == 0 and a._effective_max_tokens(None) == 400
    assert b._effective_max_tokens(None) == 800 and a._effective_max_tokens(500) == 500
    a.logical_calls += 1
    assert a.total_calls == 1 and a.budget_exhausted()
    assert b.total_calls == 0 and not b.budget_exhausted()


def test_p7_1c_5_gap_script_response():
    (C,) = p7_1c_5_fixture(2, ["StubResponse"])
    p = {}
    a, b = C(p), C({})
    assert a.json() is p and b.json() is not p
    p["seen"] = True
    assert a.json()["seen"] and not b.json()


def test_p7_1c_5_evidence_relevance_script():
    P, C = p7_1c_5_fixture(3, ["StubProvider", "StubParser"])
    a, b = P(exhausted=True), P()
    assert a.budget_exhausted() and not b.budget_exhausted()
    payload = {}
    parser = C(payload)
    assert parser.parse("probe") is payload and C({}).parse("probe") is not payload


def test_p7_1c_5_validity_extractor_script():
    (C,) = p7_1c_5_fixture(4, ["StubProvider"])
    x, y = object(), object()
    a, b = C(x, True), C(y)
    assert a.budget_exhausted() and not b.budget_exhausted()
    assert a.generate("probe") is x and b.generate("probe") is y
    assert a.calls == b.calls == 1


def p7_1c_5_exhaustion_fixture(index, name, args=()):
    (C,) = p7_1c_5_fixture(index, [name], json=json)
    a, b = C(*args), C(*args)
    assert not a.budget_exhausted() and not b.budget_exhausted()
    a.exhausted = True
    assert a.budget_exhausted() and not b.budget_exhausted()


def test_p7_1c_5_stage5_final_script():
    p7_1c_5_exhaustion_fixture(5, "StubProvider")


def test_p7_1c_5_stage5_targeted_script():
    p7_1c_5_exhaustion_fixture(6, "StubProvider")


def test_p7_1c_5_stage7_analyzer_script():
    p7_1c_5_exhaustion_fixture(7, "StubProvider", ("{}",))


def test_p7_1c_5_stage7_service_script():
    p7_1c_5_exhaustion_fixture(8, "StubProvider", ("{}",))


def p7_1c_5_response_fixture(index, name, args=(), kwargs=None):
    (C,) = p7_1c_5_fixture(index, [name], json=json, REPO="fixture/repository")
    payload = {"value": []}
    a = C(*args, **({**(kwargs or {}), **({"payload": payload} if name != "FakeHTTPResponse" else {"data": payload})}))
    assert a.json() is payload
    a.json()["value"].append("probe")
    assert payload["value"] == ["probe"]


def test_p7_1c_5_ae31_response_fixture():
    (C,) = p7_1c_5_fixture(9, ["FakeResponse"], json=json)
    payload = {}
    a, b = C(200, payload), C(200, {})
    assert a.json() is payload and b.json() is not payload


def test_p7_1c_5_endpoint_response_fixture():
    p7_1c_5_response_fixture(10, "FakeHTTPResponse")


def test_p7_1c_5_preflight_response_queue():
    (C,) = p7_1c_5_fixture(11, ["PreflightFakeProvider"])
    first, second = object(), object()
    source = [first, second]
    a, b = C(source), C(source)
    source.clear()
    assert a.chat([]) is first
    assert a.chat_with_response_tool([], tool_definition={}) is second
    assert b.chat([]) is first and not a.responses


def test_p7_1c_5_github_publication_fake_commits():
    (C,) = p7_1c_5_fixture(12, ["FakeGitHub"], REPO="fixture/repository", SOURCE="source")
    a, b = C(), C()
    root = "/repos/fixture/repository/git/commits"
    created = a.request("POST", root, {"tree": "tree", "parents": ["source"]})["sha"]
    assert a.request("GET", root + "/" + created) is a.commits[created]
    assert created not in b.commits


def test_p7_1c_5_snap_graph_fixture():
    Node, C = p7_1c_5_fixture(13, ["_SnapNode", "_FakeTNEANet"])
    a, b = C(), C()
    assert Node(3).GetId() == 3
    a.AddStrAttrDatN(3, "value", "name")
    a.AddStrAttrDatE(4, "edge", "name")
    a.AddIntAttrDatE(4, 9, "number")
    assert a.GetStrAttrDatN(3, "name") == "value"
    assert a.GetStrAttrDatE(4, "name") == "edge" and a.GetIntAttrDatE(4, "number") == 9
    p7_1c_expect_rejection(KeyError, lambda: b.GetStrAttrDatN(3, "name"))
    p7_1c_expect_rejection(KeyError, lambda: b.GetStrAttrDatE(4, "name"))


def p7_1c_5_reader(index, name, retains):
    (C,) = p7_1c_5_fixture(index, [name])
    manifest = {"source_snapshot_id": "probe", "source_inventory": {"entries": [], "sha256": "digest"}}
    payload = {"p": b"original"}
    a = C(manifest, payload)
    payload["p"] = b"changed"
    assert a.read_entry("p") == (b"changed" if retains else b"original")
    p7_1c_expect_rejection(KeyError, lambda: a.read_entry("missing"))


def test_p7_1c_5_committed_reader_fixture():
    p7_1c_5_reader(14, "_CommittedBytesReader", False)


def test_p7_1c_5_reconciliation_reader_fixture():
    p7_1c_5_reader(15, "Reader", True)


def test_p7_1c_5_typed_evidence_reader_fixture():
    p7_1c_5_reader(16, "Reader", False)


def test_p7_1c_5_provenance_http_fixtures():
    R, S = p7_1c_5_fixture(18, ["FakeResponse", "FakeSession"], REPO="fixture/repository")
    payload = {}
    response = R(payload=payload)
    assert response.json() is payload
    responses = [response]
    a, b = S(responses), S(responses)
    responses.clear()
    assert a.get("fixture") is response and b.get("fixture") is response
    p7_1c_expect_rejection(AssertionError, lambda: a.get("fixture"))


def test_p7_1c_5_github_store_response_fixture():
    p7_1c_5_response_fixture(19, "Response")


def p7_1c_5_memory_store(index, response=False):
    import threading
    from audit_engine.decision_ledger.ledger import LedgerConflict, LedgerSnapshot
    names = ["MemoryGitStore"] + (["Response"] if response else [])
    classes = p7_1c_5_fixture(index, names, hashlib=hashlib, threading=threading,
                             LedgerSnapshot=LedgerSnapshot, LedgerConflict=LedgerConflict,
                             _sha=lambda value: hashlib.sha256(value).hexdigest())
    a, b = classes[0](), classes[0]()
    original = a.commit
    result = a.append(expected_commit_sha=original, event_path="probe.json", event_bytes=b"probe")
    assert result == a.commit and result != original and b.commit == original
    p7_1c_expect_rejection(LedgerConflict, lambda: a.append(expected_commit_sha=original, event_path="other.json", event_bytes=b"x"))
    assert a.commit == result
    if response:
        payload = {}
        assert classes[1](payload).json() is payload


def test_p7_1c_5_role_store_fixture():
    p7_1c_5_memory_store(20)


def test_p7_1c_5_git_ledger_fixture():
    p7_1c_5_memory_store(21, True)


def test_p7_1c_5_snap_process_fixture():
    import threading
    _, _, C = p7_1c_5_fixture(22, ["_FakeStdin", "_FakeStdout", "_FakeProcess"], threading=threading, json=json)
    a, b = C(["fake"]), C(["fake"])
    assert a.poll() is None and b.poll() is None
    a.terminate()
    assert a.poll() == -15 and b.poll() is None
    b.kill()
    assert b.poll() == -9 and a.poll() == -15
    a.wait()
    assert a.poll() == 0


def test_p7_1c_5_denied_adapter_fixture():
    (C,) = p7_1c_5_fixture(23, ["NeverRunAdapter"])
    descriptor = object()
    a, b = C(descriptor), C(object())
    assert a.descriptor is descriptor and b.descriptor is not descriptor
    p7_1c_expect_rejection(AssertionError, lambda: a.execute(None, None))


def test_p7_1c_5_neutral_prototype_fixture():
    from collections import deque
    from dataclasses import dataclass
    _, _, _, C = p7_1c_5_fixture(24, ["Pending", "Examination", "Hit", "State"], deque=deque, dataclass=dataclass)
    a, b = C("a", 2, 5, 5), C("a", 2, 5, 5)
    assert a.next_expansion() == ("a", 0)
    pending = a.begin("token", "b")
    assert a.pending is pending and b.pending is None
    a.commit("value")
    assert a.pending is None and a.steps[0].incidence is pending and not b.steps


def test_p7_1c_5_legacy_builder_fixture():
    (C,) = p7_1c_5_fixture(27, ["LegacyBuilder"])
    a, b = C(), C()
    value = object()
    a.append_indexed(value, "token")
    assert a.finish()[0] is value and not b.finish()
    a.finish().clear()
    assert not a.finish()


def test_p7_1c_5_cloudflare_native_fixtures():
    R, S = p7_1c_5_fixture(28, ["FakeResponse", "RawChunkResponse"])
    payload = {}
    assert R(payload).json() is payload
    chunks = [b"a", b"b"]
    a = S(chunks)
    chunks.append(b"c")
    assert list(a.iter_content()) == chunks


def test_p7_1c_5_cloudflare_safety_fixture():
    p7_1c_5_response_fixture(29, "FakeResponse")


def test_p7_1c_5_openai_response_fixture():
    p7_1c_5_response_fixture(30, "FakeResponse")


def test_p7_1c_5_response_limit_fixtures():
    R, S = p7_1c_5_fixture(31, ["FakeResponse", "StreamResponse"])
    payload = {}
    assert R(payload).json() is payload
    body = bytearray(b"abc")
    stream = S(body)
    body[0] = ord("z")
    assert b"".join(stream.iter_content(2)) == b"zbc"


def test_p7_1c_5_scholar_response_fixture():
    (C,) = p7_1c_5_fixture(32, ["FakeResponse"])
    payload = {}
    assert C(200, payload).json() is payload


def test_p7_1c_5_c3_session_single_binding(monkeypatch, tmp_path):
    from types import SimpleNamespace
    from tools import ae32d_c3_executor as module
    calls = []
    monkeypatch.setattr(module, "_validate_provider_profile", lambda provider, contract: calls.append(provider))
    monkeypatch.setattr(module, "_runner_revision", lambda: "fixture-revision")
    witness = object()
    monkeypatch.setattr(module, "RepositoryInvestigator", lambda *args, **kwargs: witness)
    contract = {"provider_name": "fixture", "model_name": "fixture", "source_commit_sha": "source",
                "investigation_requirements": {"required_source_paths": [], "required_context_paths": [],
                "required_context_target": "probe", "required_graph_target": "probe",
                "required_graph_relation_types": ["CALLS"], "required_graph_direction": "outgoing"}}
    session = module.C3ExecutionSession(contract, tmp_path, tmp_path, SimpleNamespace(), object(), None, SimpleNamespace())
    provider = object()
    assert session.build_investigator(provider) is witness and session._investigator is witness
    assert calls == [provider]
    p7_1c_expect_rejection(RuntimeError, lambda: session.build_investigator(provider))
    assert calls == [provider]


def test_p7_1c_5_residual_source_witnesses(record_testsuite_property):
    # All previously deferred source bytes, exact directed routes and lexical
    # class/method/span identities, including the three integration cases.
    for path, blob, count, mode, probe, witnesses, route_digest in P7_1C_5_SCOPE:
        assert git(ROOT, "rev-parse", "HEAD:" + path).decode("ascii").strip() == blob
        raw = git(ROOT, "cat-file", "blob", blob)
        assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == blob
        source = raw.decode("utf-8")
        routes = []
        accepted = alias_ledger_row(path, blob, source, routes)
        route = ownership_route_ledger_row(path, blob, routes, accepted)
        assert route[5] == count and route[7] == route_digest
        tree = ast.parse(source, filename=path)
        owners = {tuple(alias_span(n)): n for n in ast.walk(tree)
                  if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))}
        alias = alias_sites(source, path)
        def key(r):
            return (tuple(r[5][0]), r[5][1], r[5][2]) if r[5] else None
        retain = {key(r) for r in routes if r[2] == "retain_candidate" and key(r)}
        expose = {key(r) for r in routes if r[2] == "expose_candidate" and key(r)}
        observed = []
        for slot in sorted(retain & expose):
            cls = owners[slot[0]]
            methods = [[r[2], owners[tuple(alias[r[0]][1])].name, alias[r[0]][0][1]]
                       for r in routes if key(r) == slot]
            observed.append([cls.name, cls.lineno, slot[1], slot[2], methods])
        assert observed == witnesses
    assert len(P7_1C_5_SCOPE) == 34 and sum(r[2] for r in P7_1C_5_SCOPE) == 43
    assert sum(r[2] for r in P7_1C_5_SCOPE if r[3] == "deferred_integration") == 1
    assert sum(r[2] for r in P7_1C_5_SCOPE if r[3] == "prior_integration_evidence") == 2
    assert sum(r[2] for r in P7_1C_5_SCOPE if r[3] not in {"deferred_integration", "prior_integration_evidence"}) == 40
    record_testsuite_property("oi10_p7_1c_5_residual_scope", json.dumps({
        "schema": "ae46/p7.1c.5/residual-scope/v1", "rows": P7_1C_5_SCOPE,
        "fields": ["path", "blob", "slots", "mode", "probe_or_prior_case", "source_witnesses", "route_digest"],
        "new_behavior_files": 31, "new_targeted_slots": 40,
        "prior_integration_files": 2, "prior_integration_slots": 2,
        "deferred_files": 1, "deferred_slots": 1, "runtime_qualified_by_scope_record": 0,
    }, ensure_ascii=True, separators=(",", ":"), sort_keys=True))


# P7.1c.8: run the actual persisted cross-store fixture in the cumulative
# profile, with one execution per distinct behavior and normal unittest
# setup/cleanup. Do not collect an imported TestCase class a second time.
def p7_1c_8_cross_store_case(monkeypatch, method):
    import unittest
    monkeypatch.syspath_prepend(str(ROOT / "tests" / "semantic_graph"))
    from test_m7525_cross_store_consistency import CrossStoreConsistencyFailureInjectionTests

    class OwnershipCase(CrossStoreConsistencyFailureInjectionTests):
        def test_invalidation_is_owned_by_reconciliation_store_not_check_store(self):
            self.assertFalse(self.fixture.reconciliation_store.invalidation_history(self.fixture.record_id))
            self.assertEqual(len(self.fixture.check_store.history()), 0)
            self._invalidate()
            self.assertEqual(len(self.fixture.reconciliation_store.invalidation_history(self.fixture.record_id)), 1)
            self.assertEqual(len(self.fixture.check_store.history()), 0)

        def test_successful_consume_keeps_invalidation_history_empty(self):
            result = self.fixture.consume()
            self.assertTrue(result["semantic_replay_performed"])
            self.assertFalse(self.fixture.reconciliation_store.invalidation_history(self.fixture.record_id))
            self.assertEqual(len(self.fixture.check_store.history()), 1)

    base = CrossStoreConsistencyFailureInjectionTests
    case = base(method) if method in base.__dict__ else OwnershipCase(method)
    result = unittest.TestResult()
    case.run(result)
    assert result.testsRun == 1
    assert result.wasSuccessful() and not result.skipped and not result.expectedFailures, (
        result.errors, result.failures, result.skipped, result.expectedFailures, result.unexpectedSuccesses)


def test_p7_1c_8_cross_store_before_replay(monkeypatch):
    p7_1c_8_cross_store_case(monkeypatch, "test_invalidation_after_consumer_preflight_is_caught_before_replay")


def test_p7_1c_8_cross_store_during_replay(monkeypatch):
    p7_1c_8_cross_store_case(monkeypatch, "test_invalidation_during_semantic_replay_is_caught_by_postflight")


def test_p7_1c_8_cross_store_clean_currentness(monkeypatch):
    p7_1c_8_cross_store_case(monkeypatch, "test_successful_consumer_returns_pre_replay_and_post_replay_currentness")


def test_p7_1c_8_cross_store_invalidation_ownership(monkeypatch):
    p7_1c_8_cross_store_case(monkeypatch, "test_invalidation_is_owned_by_reconciliation_store_not_check_store")


def test_p7_1c_8_cross_store_clean_ownership(monkeypatch):
    p7_1c_8_cross_store_case(monkeypatch, "test_successful_consume_keeps_invalidation_history_empty")


def test_p7_1c_8_scope_reconciliation(record_testsuite_property):
    # Reconcile the original per-file slot counts. The earlier c.5 table is
    # historical and its deferred label remains unchanged.
    residual = {r[0]: r for r in P7_1C_5_SCOPE}
    assert len(residual) == len(P7_1C_5_SCOPE) == 34
    rows = []
    for path, blob, slots, c3, c4, probe, note in P7_1C_4_SCOPE:
        missing = slots - c3 - c4
        if missing:
            r = residual.pop(path)
            assert r[1] == blob and r[2] == missing
            if r[3] == "deferred_integration":
                assert path == "tests/semantic_graph/test_m7525_cross_store_consistency.py"
                assert missing == 1
                mode = "cross_store_integration_candidate"
            else:
                mode = r[3]
        else:
            mode = "earlier_c3_c4_behavior"
        rows.append([path, blob, slots, c3, c4, missing, mode])
    assert not residual
    assert len(rows) == len({r[0] for r in rows}) == 58
    assert sum(r[2] for r in rows) == 71
    assert sum(r[3] + r[4] for r in rows) == 28
    assert sum(r[5] for r in rows) == 43
    assert sum(r[5] for r in rows if r[6] == "cross_store_integration_candidate") == 1
    assert sum(r[5] for r in rows if r[6] == "prior_integration_evidence") == 2
    record_testsuite_property("oi10_p7_1c_8_paired_reconciliation", json.dumps({
        "schema": "ae46/p7.1c.8/paired-reconciliation/v1", "rows": rows,
        "fields": ["path", "blob", "slots", "c3_slots", "c4_slots", "residual_slots", "residual_mode"],
        "accepted_c5_run": 50140074044, "accepted_cross_store_run": 50458127862,
        "candidate_cross_store_tests": [
            "test_p7_1c_8_cross_store_before_replay",
            "test_p7_1c_8_cross_store_during_replay",
            "test_p7_1c_8_cross_store_clean_currentness",
            "test_p7_1c_8_cross_store_invalidation_ownership",
            "test_p7_1c_8_cross_store_clean_ownership",
        ], "represented_files": 58, "represented_slots": 71,
        "globally_runtime_qualified_by_scope_record": 0,
    }, ensure_ascii=True, separators=(",", ":"), sort_keys=True))


# P7.1d.1: frozen adapter/consumer boundary source census. Import and call
# spellings are candidates, never resolved bindings or executed operations.
P7_1D_NATIVE_ROOTS = {"networkx", "scipy", "igraph", "graph_tool", "snap"}
P7_1D_SPECIAL_OPERATIONS = {
    "iter_native_nodes", "iter_native_edges", "iter_native_edge_occurrences",
    "iter_adjacent_edge_occurrences", "native_adjacency_report",
    "native_execution_counter_snapshot", "backend_graph", "identity_mapping",
    "loss_report", "create_default_registry",
}
P7_1D_GENERIC_OPERATIONS = {
    "export", "nodes", "edges", "neighbors", "capabilities", "walk", "close",
    "get", "register", "describe", "list_backends", "runtime_report", "result_metadata",
}
P7_1D_DYNAMIC_IMPORT = {"__import__", "import_module", "find_spec"}


def p7_1d_family(target):
    if not target:
        return "unresolved"
    if target.split(".")[0] in P7_1D_NATIVE_ROOTS:
        return "native_" + target.split(".")[0]
    for prefix, family in (
        ("audit_engine.semantic_audit.graph.backend", "audit_graph_backend"),
        ("audit_engine.semantic_audit.graph", "audit_graph"),
        ("graph_engine", "neutral_graph"),
        ("audit_engine", "other_audit"),
    ):
        if target == prefix or target.startswith(prefix + "."):
            return family
    return "other"


def p7_1d_dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = p7_1d_dotted(node.value)
        return base + "." + node.attr if base else None
    return None


def p7_1d_from_base(path, node):
    if not node.level:
        return node.module or "", "absolute_spelling"
    package = path.split("/")[:-1]
    if node.level > len(package):
        return None, "relative_unresolved"
    base = package[:len(package) - node.level + 1]
    if node.module:
        base.extend(node.module.split("."))
    return ".".join(base), "relative_path_hypothesis"


def p7_1d_boundary_row(path, blob, source, expected_calls, *, all_import_rows=None, import_context_rows=None, source_rows=None, binding_rows=None, receiver_rows=None, factory_rows=None, argument_scans=None, instance_scans=None, constructor_scans=None, inheritance_scans=None, class_catalogs=None, all_receiver_sites=None, extended_receiver_sites=None, field_event_scans=None, parameter_annotation_scans=None):
    tree = ast.parse(source, filename=path)
    parents = p7_1d_7_parent_index(tree) if import_context_rows is not None or source_rows is not None else None
    activation_defs, activation_calls = [], []
    contexts = {}
    selected, imports, calls = [], [], 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            base, mode = (p7_1d_from_base(path, node) if isinstance(node, ast.ImportFrom)
                          else ("", "absolute_spelling"))
            for ordinal, item in enumerate(node.names):
                target = (None if base is None else ".".join(x for x in (base, item.name) if x))
                family = p7_1d_family(target)
                record = ["import", alias_span(node), ordinal, target, item.asname,
                          mode, family, [getattr(node, "level", 0), getattr(node, "module", None), item.name]]
                imports.append(record)
                if parents is not None:
                    contexts[(tuple(record[1]), ordinal)] = p7_1d_7_import_context(node, parents)
                if family != "other":
                    selected.append(record)
        elif isinstance(node, (ast.FunctionDef,ast.AsyncFunctionDef)) and source_rows is not None:
            activation_defs.append(p7_1d_11_definition(node, parents))
        elif isinstance(node, ast.Call):
            calls += 1
            if source_rows is not None:
                activation_calls.append(p7_1d_11_call_row(node, parents))
            callee = p7_1d_dotted(node.func)
            terminal = (callee.rsplit(".", 1)[-1] if callee else
                        node.func.attr if isinstance(node.func, ast.Attribute) else None)
            mode = None
            family = "unresolved"
            target = None
            if terminal in P7_1D_DYNAMIC_IMPORT:
                mode = "dynamic_import_or_probe_spelling"
                if node.args and isinstance(node.args[0], ast.Constant):
                    value = node.args[0].value
                    if isinstance(value, str) and all(t.isidentifier() for t in value.split(".")):
                        target = value
                        family = p7_1d_family(target)
            elif terminal in P7_1D_SPECIAL_OPERATIONS:
                mode = "special_operation_spelling"
            elif terminal in P7_1D_GENERIC_OPERATIONS and callee and any(
                fragment in callee.rsplit(".", 1)[0].lower()
                for fragment in ("adapter", "backend", "native")):
                mode = "generic_operation_receiver_hint"
            elif callee and p7_1d_family(callee).startswith("native_"):
                mode = "native_module_spelling"
                family = p7_1d_family(callee)
            elif terminal == "getattr" and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant):
                attr = node.args[1].value
                if isinstance(attr, str) and attr in P7_1D_SPECIAL_OPERATIONS:
                    mode = "reflective_operation_spelling"
                    target = attr
            if mode:
                selected.append(["call", alias_span(node), 0, target, callee or terminal,
                                 mode, family, None])
    assert calls == expected_calls
    sort_key = lambda record: (record[1][1:], record[0], record[2])
    imports.sort(key=sort_key)
    selected.sort(key=sort_key)
    assert len({(tuple(r[1]), r[0], r[2]) for r in selected}) == len(selected)
    selected_imports = sum(r[0] == "import" for r in selected)
    selected_calls = len(selected) - selected_imports
    assert selected_imports <= len(imports) and selected_calls <= calls
    if all_import_rows is not None:
        all_import_rows.append([path, blob, imports])
    if import_context_rows is not None:
        import_context_rows.append([path, blob, [[r[1], r[2], contexts[(tuple(r[1]), r[2])]] for r in imports]])
    if source_rows is not None:
        assert len(activation_calls)==calls
        activation_defs.sort(key=lambda d:d[0][1:])
        activation_calls.sort(key=lambda c:c[0][1:])
        source_rows.append([path,blob,activation_defs,activation_calls])
    if binding_rows is not None:
        assert source_rows is not None
        binding_rows.append(p7_1d_13_binding_scan(path,blob,tree,parents,activation_calls))
    if receiver_rows is not None:
        assert binding_rows is not None
        receiver_rows.append(p7_1d_14_scan(path, blob, tree, parents, binding_rows[-1]))
    if factory_rows is not None:
        assert receiver_rows is not None
        factory_rows.append([path,blob,p7_1d_15_collect(tree,parents),
                             p7_1d_15_alias_sources(tree,parents,receiver_rows[-1][2])])
    if argument_scans is not None:
        assert source_rows is not None
        argument_scans.append(p7_1d_16_scan(path,blob,tree,parents,set(P7_1D_16_SCAN_MAP.get(path,[]))))
    if instance_scans is not None:
        assert binding_rows is not None and receiver_rows is not None
        sites=p7_1d_17_sites([binding_rows[-1]],[receiver_rows[-1]])[0][2]
        instance_scans.append(p7_1d_17_scan(path,blob,tree,parents,sites))
    if constructor_scans is not None:
        assert source_rows is not None
        constructor_scans.append(p7_1d_16_scan(path,blob,tree,parents,set(P7_1D_17_CONSTRUCTOR_SCAN_MAP.get(path,[]))))
    if inheritance_scans is not None:
        inheritance_scans.append(p7_1d_18_scan(path,blob,tree,parents,instance_scans[-1],receiver_rows[-1],path in P7_1D_18_SCAN_PATHS))
    if class_catalogs is not None:
        class_catalogs.append(p7_1d_19_catalog(path,blob,tree,parents,inheritance_scans[-1]))
    if all_receiver_sites is not None:
        all_receiver_sites.append(p7_1d_20_sites(path,blob,tree,parents,class_catalogs[-1],inheritance_scans[-1]))
    if extended_receiver_sites is not None:
        extended_receiver_sites.append(p7_1d_21_extended_sites(path,blob,tree,parents,class_catalogs[-1]))
    if field_event_scans is not None:
        field_event_scans.append(p7_1d_22_field_scan(path,blob,tree,parents,class_catalogs[-1],extended_receiver_sites[-1]))
    if parameter_annotation_scans is not None:
        parameter_annotation_scans.append(p7_1d_23_parameter_scan(path,blob,tree,class_catalogs[-1],field_event_scans[-1]))
    return [path, blob, len(imports), calls, selected_imports, selected_calls,
            triage_digest(imports), selected]


def p7_1d_boundary_evidence(rows, frozen):
    assert [r[:2] for r in rows] == [[r["path"], r["blob"]] for r in frozen]
    assert len(rows) == len({r[0] for r in rows}) == 1465
    totals, families, components = Counter(), Counter(), {}
    for row, source_row in zip(rows, frozen):
        path, blob, imports, calls, import_n, call_n, digest, records = row
        assert calls == source_row["call_count"]
        assert import_n == sum(r[0] == "import" for r in records)
        assert call_n == sum(r[0] == "call" for r in records)
        counts = {"files": 1, "candidate_files": int(bool(records)),
                  "imports": imports, "calls": calls, "candidate_imports": import_n,
                  "candidate_calls": call_n, "other_imports": imports - import_n,
                  "other_calls": calls - call_n}
        assert min(counts.values()) >= 0
        totals.update(counts)
        components.setdefault(triage_component(path, source_row["scope"]), Counter()).update(counts)
        families.update(r[0] + ":" + r[5] + ":" + r[6] for r in records)
    assert totals["calls"] == 115634
    assert totals["imports"] == totals["candidate_imports"] + totals["other_imports"]
    assert totals["calls"] == totals["candidate_calls"] + totals["other_calls"]
    assert sum(families.values()) == totals["candidate_imports"] + totals["candidate_calls"]
    assert sum(v["files"] for v in components.values()) == 1465
    assert sum(v["files"] for k, v in components.items() if k in {
        "neutral_graph_engine", "graph_backend_boundary", "graph_analysis",
        "audit_graph_integration", "other_audit_engine"}) == 392
    raw = json.dumps(rows, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    summary = {"schema": "ae46/p7.1d.1/boundary-census/v1", "baseline_commit": EFFECT_BASE,
               "baseline_mutation_ledger": EFFECT_BASE_LEDGER,
               "fields": ["path", "blob", "import_items", "calls", "candidate_imports",
                          "candidate_calls", "all_import_digest", "selected_records"],
               "record_fields": ["kind", "span", "ordinal", "target_hint", "alias_or_callee",
                                 "mode", "target_family_hint", "import_syntax"],
               "ledger_sha256": triage_digest(rows), "totals": dict(totals),
               "components": {k: dict(v) for k, v in components.items()},
               "route_cells": dict(families), "runtime_qualified": 0}
    return summary, json.dumps(envelope, sort_keys=True, separators=(",", ":"))


def test_p7_1d_1_import_boundary_controls():
    source = """import networkx as nx, os
from graph_engine import queries
from ..backend import networkx_adapter
from .... import lost
from unrelated import adapter
"""
    row = p7_1d_boundary_row("audit_engine/semantic_audit/graph/analysis/example.py",
                             "0" * 40, source, 0)
    assert row[2:6] == [6, 0, 4, 0]
    assert [r[6] for r in row[7]] == [
        "native_networkx", "neutral_graph", "audit_graph_backend", "other_audit"]
    assert row[7][2][5] == "relative_path_hypothesis"
    assert p7_1d_boundary_row("x.py", "0" * 40, "from . import lost", 0)[7][0][6] == "unresolved"
    assert row == p7_1d_boundary_row("audit_engine/semantic_audit/graph/analysis/example.py",
                                     "0" * 40, source, 0)
    assert row[6] != p7_1d_boundary_row("audit_engine/semantic_audit/graph/analysis/example.py",
                                        "0" * 40, source.replace("os", "sys"), 0)[6]


def test_p7_1d_1_operation_boundary_controls():
    source = """adapter.iter_native_nodes()
backend.neighbors(x)
ordinary.neighbors(x)
getattr(adapter, 'iter_native_nodes')
importlib.import_module('igraph')
import_module(name)
networkx.shortest_path(g, a, b)
ordinary()
"""
    row = p7_1d_boundary_row("control.py", "0" * 40, source, 8)
    assert row[2:6] == [0, 8, 0, 6]
    assert [r[5] for r in row[7]] == [
        "special_operation_spelling", "generic_operation_receiver_hint",
        "reflective_operation_spelling", "dynamic_import_or_probe_spelling",
        "dynamic_import_or_probe_spelling", "native_module_spelling"]
    assert row[7][3][6] == "native_igraph" and row[7][4][6] == "unresolved"
    try:
        p7_1d_boundary_row("control.py", "0" * 40, source, 7)
    except AssertionError:
        pass
    else:
        raise AssertionError("altered call denominator accepted")


# P7.1d.2: preserve the entire accepted boundary ledger; partition every
# selected operation, not just operations suited to installed native libraries.
P7_1D_2_LEDGER = "e8d332a5ce4bdd8821e87bf39ce34a312a4991bce88bf0ff830576c093c5f318"
P7_1D_2_SNAPSHOT_HINTS = {
    "audit_engine/semantic_audit/ae30/evaluator.py": ("_snapshot", 5),
    "tests/semantic_audit/test_ae29_iterative_audit.py": ("base_snapshot", 12),
    "tests/semantic_graph/test_ge01_domain_integration.py": ("view.snapshot", 1),
}


def p7_1d_2_local_snapshot_witness(source, path, record, expected):
    tree = ast.parse(source, filename=path)
    owners = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
              and n.lineno <= record[1][1] <= n.end_lineno]
    owner = min(owners, key=lambda n: n.end_lineno - n.lineno)
    calls = [n for n in ast.walk(owner) if isinstance(n, ast.Call) and alias_span(n) == record[1]]
    assert len(calls) == 1 and p7_1d_dotted(calls[0].func) == record[4]
    # Require a preceding direct function-body assignment to a snapshot
    # producer, not a global spelling or a subsequent assignment.
    assignments = [n for n in owner.body if isinstance(n, ast.Assign)
                   and n.lineno < record[1][1]
                   and any((isinstance(t, ast.Name) and t.id == "snap") or
                           (isinstance(t, ast.Tuple) and t.elts and isinstance(t.elts[0], ast.Name)
                            and t.elts[0].id == "snap") for t in n.targets)]
    assert assignments
    latest = assignments[-1]
    assert isinstance(latest.value, ast.Call)
    producer = p7_1d_dotted(latest.value.func)
    if producer == "_accepted_iteration":
        assert path == "audit_engine/semantic_audit/ae30/evaluator.py"
        assert isinstance(latest.targets[0], ast.Tuple)
        assert len(latest.value.args) == 1 and isinstance(latest.value.args[0], ast.Call)
        assert p7_1d_dotted(latest.value.args[0].func) == expected
        helper = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == producer)
        ret = helper.body[-1]
        assert isinstance(ret, ast.Return) and isinstance(ret.value, ast.Tuple)
        assert isinstance(ret.value.elts[0], ast.Name) and ret.value.elts[0].id == helper.args.args[0].arg
        return [owner.name, latest.lineno, producer + "(" + expected + ")"]
    assert producer == expected
    return [owner.name, latest.lineno, expected]


def p7_1d_2_call_dispositions(rows, read_blob):
    assert triage_digest(rows) == P7_1D_2_LEDGER
    dispositions, counts, snapshot_counts = [], Counter(), Counter()
    for path, blob, imports, calls, import_n, call_n, digest, records in rows:
        local = []
        source = None
        for record in records:
            if record[0] != "call":
                continue
            mode, family = record[5:7]
            witness = None
            if mode == "native_module_spelling" and path in P7_1D_2_SNAPSHOT_HINTS:
                assert record[4] in {"snap.apply", "snap.to_payload", "snap.items"}
                if source is None:
                    raw = read_blob(path, blob)
                    assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == blob
                    encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
                    source = raw.decode(encoding)
                witness = p7_1d_2_local_snapshot_witness(
                    source, path, record, P7_1D_2_SNAPSHOT_HINTS[path][0])
                role = "snapshot_receiver_lexical_witness_not_native_snap"
                snapshot_counts[path] += 1
            elif mode == "native_module_spelling":
                role = "native_module_spelling_unresolved_binding"
            elif mode == "dynamic_import_or_probe_spelling":
                role = ("native_dependency_import_or_probe_hint" if family.startswith("native_")
                        else "other_or_unresolved_import_or_probe_hint")
            elif mode == "generic_operation_receiver_hint":
                role = "generic_receiver_operation_unresolved"
            elif mode == "special_operation_spelling":
                role = "special_operation_unresolved"
            elif mode == "reflective_operation_spelling":
                role = "reflective_operation_unresolved"
            else:
                raise AssertionError(mode)
            local.append([record, role, witness])
            counts[role] += 1
        assert len(local) == call_n
        if local:
            dispositions.append([path, blob, local])
    assert len(dispositions) == 90
    assert sum(counts.values()) == 307
    assert snapshot_counts == {k: v[1] for k, v in P7_1D_2_SNAPSHOT_HINTS.items()}
    assert counts["snapshot_receiver_lexical_witness_not_native_snap"] == 18
    assert counts["native_module_spelling_unresolved_binding"] == 4
    adjacency = [[path, blob, r[1], r[4]] for path, blob, local in dispositions
                 for r, role, witness in local if (r[4] or "").endswith("iter_adjacent_edge_occurrences")]
    assert adjacency == [row[:4] for row in P7_1D_2A_ADJACENCY_SCOPE]
    assert triage_digest(dispositions) == "4e3933c69533d9d4b331ed289536139faf1c98af8ab14048540786d86b4e3066"
    return {"schema": "ae46/p7.1d.2/operation-dispositions/v1",
            "source_ledger_sha256": P7_1D_2_LEDGER, "files": 90, "calls": 307,
            "counts": dict(counts), "rows": dispositions,
            "digest": triage_digest(dispositions), "runtime_qualified_by_disposition": 0}


def test_p7_1d_2_snapshot_witness_controls():
    source = "def f():\n    snap = base_snapshot()\n    return snap.apply(x)\n"
    row = p7_1d_boundary_row("control.py", "0" * 40, source, 2)
    assert p7_1d_2_local_snapshot_witness(source, "control.py", row[7][0], "base_snapshot") == [
        "f", 2, "base_snapshot"]
    p7_1c_expect_rejection(AssertionError, lambda: p7_1d_2_local_snapshot_witness(
        source.replace("base_snapshot()", "other_factory()"), "control.py", row[7][0], "base_snapshot"))


def p7_1d_2_graph():
    from audit_engine.semantic_audit.core.semantic_graph import SemanticNode, SemanticEdge
    graph = p7_1c_4_small_graph()
    graph.add_node(SemanticNode(node_id="isolated", entity_type="SoftwareModule"))
    graph.add_edge(SemanticEdge(source_id="a", target_id="a", relation_type="USES",
                                attributes={"ordinal": 2}, metadata={"origin": "p7.1d.2"}))
    return graph


def p7_1d_2_pipeline(backend):
    from audit_engine.semantic_audit.graph.backend.backend_factory import BackendFactory
    from audit_engine.semantic_audit.graph.backend.backend_pipeline import BackendPipeline
    from audit_engine.semantic_audit.graph.backend.backend_selector import BackendSelectionPolicy
    from audit_engine.semantic_audit.graph.backend.capability_registry import create_default_registry
    from audit_engine.semantic_audit.graph.backend.execution_context import BackendExecutionContext
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    graph = p7_1d_2_graph()
    before = graph_fingerprint(graph)
    registry = create_default_registry()
    assert registry.get(backend)["capabilities"]["available"]
    pipeline = BackendPipeline(BackendSelectionPolicy(registry), BackendFactory())
    result = pipeline.execute({"directed": True}, BackendExecutionContext(graph, task_type="boundary_probe"),
                              preferred_backend=backend)
    adapter = result.output
    assert result.backend == backend and result.metadata == {"task_type": "boundary_probe"}
    assert result.summary()["lossless"] is (backend != "scipy")
    assert result.provenance_records[0].to_dict()["backend"] == backend
    assert result.transformation_records[0].to_dict()["operation"] == "backend_projection"
    assert result.transformation_records[0].to_dict()["output_type"] == type(adapter).__name__
    assert set(adapter.nodes()) == {"a", "b", "isolated"}
    assert set(adapter.neighbors("a")) == {"a", "b"}
    assert adapter.neighbors("isolated") == []
    # The interface promises Iterable, not a reusable sequence. Materialize once.
    observed = tuple(adapter.iter_adjacent_edge_occurrences("a", "outgoing"))
    assert {e.occurrence_id for e in observed} == {0, 1, 2}
    assert {(e.source_id, e.target_id, e.relation_type) for e in observed} == {
        ("a", "b", "IMPORTS"), ("a", "b", "USES"), ("a", "a", "USES")}
    loop = next(e for e in observed if e.occurrence_id == 2)
    assert loop.attributes == {"ordinal": 2} and loop.metadata == {"origin": "p7.1d.2"}
    assert {e.occurrence_id for e in adapter.iter_adjacent_edge_occurrences("a", "incoming")} == {2}
    assert tuple(adapter.iter_adjacent_edge_occurrences("isolated", "both")) == ()
    both = tuple(adapter.iter_adjacent_edge_occurrences("a", "both"))
    assert len(both) == 3 and {e.occurrence_id for e in both} == {0, 1, 2}
    assert tuple(adapter.iter_adjacent_edge_occurrences("a", "outgoing")) == observed
    p7_1c_expect_rejection(KeyError, lambda: tuple(adapter.iter_adjacent_edge_occurrences("missing", "both")))
    native = adapter.export()
    if backend == "networkx":
        import networkx
        assert isinstance(native, networkx.MultiDiGraph) and native.number_of_edges() == 3
    elif backend == "scipy":
        from scipy.sparse import csr_matrix
        assert isinstance(native, csr_matrix) and native.shape == (3, 3) and int(native.sum()) == 3
    else:
        import igraph
        assert isinstance(native, igraph.Graph) and native.vcount() == 3 and native.ecount() == 3
    assert graph_fingerprint(graph) == before


def test_p7_1d_2_pipeline_networkx():
    p7_1d_2_pipeline("networkx")


def test_p7_1d_2_pipeline_scipy():
    p7_1d_2_pipeline("scipy")


def test_p7_1d_2_pipeline_igraph():
    p7_1d_2_pipeline("igraph")


def p7_1d_2_consumer(backend):
    from audit_engine.semantic_audit.graph.backend.networkx_traversal import NetworkXGraphTraversalEngine
    from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
    graph = p7_1c_4_small_graph()
    engine = (NetworkXGraphTraversalEngine(graph, verify_parity=True) if backend == "networkx"
              else NativeAdapterGraphTraversalEngine(graph, backend, verify_parity=True))
    try:
        before = engine.native_execution_counter_snapshot()
        result = engine.walk("a", direction="outgoing", max_depth=1)
        after = engine.native_execution_counter_snapshot()
        assert {(s.source_id, s.target_id, s.relation_type) for s in result.steps} == {
            ("a", "b", "IMPORTS"), ("a", "b", "USES")}
        assert after["native_adjacency_lookups"] > before["native_adjacency_lookups"]
        assert after["native_edge_occurrences_read"] >= before["native_edge_occurrences_read"] + 2
        meta = engine.result_metadata()
        assert meta["computation_backend"] == backend
        assert meta["backend_parity_status"] == "verified_against_reference_per_query"
    finally:
        if backend != "networkx":
            engine.close()


def test_p7_1d_2_consumer_networkx():
    p7_1d_2_consumer("networkx")


def test_p7_1d_2_consumer_scipy():
    p7_1d_2_consumer("scipy")


def test_p7_1d_2_consumer_igraph():
    p7_1d_2_consumer("igraph")


def test_p7_1d_2_projection_validator():
    from audit_engine.semantic_audit.graph.backend.backend_benchmark import verify_projection
    from audit_engine.semantic_audit.graph.backend.networkx_adapter import NetworkXAdapter
    from audit_engine.semantic_audit.graph.backend.scipy_adapter import SciPyAdapter
    graph = p7_1d_2_graph()
    nx, sp = NetworkXAdapter(graph), SciPyAdapter(graph)
    report = verify_projection(graph, nx, sp)
    assert report["status"] == "verified" and report["multiedge_occurrences"] == 3
    assert report["unique_pairs"] == 2 and report["self_loops"] == 1
    sp.matrix.data[0] += 1
    from audit_engine.semantic_audit.graph.backend.backend_benchmark import BenchmarkError
    p7_1c_expect_rejection(BenchmarkError, lambda: verify_projection(graph, nx, sp))


def test_p7_1d_2_unavailable_selection_and_optional_import(monkeypatch):
    from audit_engine.semantic_audit.graph.backend import optional_backend_support as support
    from audit_engine.semantic_audit.graph.backend.backend_selector import BackendSelectionPolicy
    from audit_engine.semantic_audit.graph.backend.capability_registry import BackendCapabilityRegistry
    from types import SimpleNamespace
    import importlib
    registry = BackendCapabilityRegistry()
    registry.register("graph-tool", "GraphToolAdapter", {"available": False, "directed": True})
    registry.register("snap", "SNAPAdapter", {"available": False, "directed": True})
    selector = BackendSelectionPolicy(registry)
    assert not selector.find_backends({"directed": True})
    p7_1c_expect_rejection(ValueError, lambda: selector.select({"directed": True}, preferred_backend="snap"))
    monkeypatch.setattr(support, "find_spec", lambda name: None)
    assert not support.backend_available("snap")
    original = importlib.import_module
    def incompatible(name, *args, **kwargs):
        return SimpleNamespace() if name == "snap" else original(name, *args, **kwargs)
    monkeypatch.setattr(importlib, "import_module", incompatible)
    p7_1c_expect_rejection(support.BackendUnavailableError, lambda: support.require_backend("snap"))


def test_p7_1d_2_pipeline_failure_closes_owned_adapter():
    from audit_engine.semantic_audit.graph.backend.backend_pipeline import BackendPipeline
    from audit_engine.semantic_audit.graph.backend.execution_context import BackendExecutionContext
    from types import SimpleNamespace
    events = []
    def fail():
        events.append("loss_report")
        raise ValueError("injected loss failure")
    adapter = SimpleNamespace(loss_report=fail, close=lambda: events.append("close"))
    pipeline = BackendPipeline(SimpleNamespace(select=lambda *a, **k: "controlled"),
                               SimpleNamespace(create=lambda *a: adapter))
    p7_1c_expect_rejection(ValueError, lambda: pipeline.execute({}, BackendExecutionContext(object())))
    assert events == ["loss_report", "close"]


def test_p7_1d_2_optional_factory_route_seam(monkeypatch):
    # Actual factory selection code; no optional native library or worker is
    # started. The module import and adapter constructor are controlled seams.
    import importlib
    from types import SimpleNamespace
    from audit_engine.semantic_audit.graph.backend.backend_factory import BackendFactory
    from audit_engine.semantic_audit.graph.backend.execution_context import BackendExecutionContext
    prefix = "audit_engine.semantic_audit.graph.backend."
    calls = []
    witness = object()
    original_import = importlib.import_module
    def load(name, *args, **kwargs):
        modules = {"graph_tool_adapter": "GraphToolAdapter",
                   "snap_adapter": "SNAPAdapter",
                   "snap_worker_adapter": "SNAPWorkerAdapter"}
        suffix = name.removeprefix(prefix)
        if name.startswith(prefix) and suffix in modules:
            calls.append(name)
            return SimpleNamespace(**{modules[suffix]: lambda graph: (name, graph)})
        return original_import(name, *args, **kwargs)
    monkeypatch.setattr(importlib, "import_module", load)
    monkeypatch.delenv("AE32C_SNAP_WORKER_IMAGE", raising=False)
    factory, context = BackendFactory(), BackendExecutionContext(witness)
    assert factory.create("graph-tool", context) == (prefix + "graph_tool_adapter", witness)
    assert factory.create("snap", context) == (prefix + "snap_adapter", witness)
    monkeypatch.setenv("AE32C_SNAP_WORKER_IMAGE", "controlled-not-launched")
    assert factory.create("snap", context) == (prefix + "snap_worker_adapter", witness)
    p7_1c_expect_rejection(ValueError, lambda: factory.create("unknown", context))
    assert calls == [prefix + x for x in ("graph_tool_adapter", "snap_adapter", "snap_worker_adapter")]


# P7.1d.2a: frozen direct adjacency call witnesses; dynamic aliases and
# calls outside the frozen lexical selection remain out of scope.
P7_1D_2A_ADJACENCY_SCOPE = [
    ["audit_engine/semantic_audit/graph/backend/adapter_traversal.py","b004a3671501be2e4a8a39841a22eea3588e5fc9",["Call",345,22,345,85],"self.adapter.iter_adjacent_edge_occurrences","direct_assignment_len_dependency"],
    ["audit_engine/semantic_audit/graph/backend/networkx_traversal.py","0756c30e62bc05a600f4fc5d467885975e457dc2",["Call",304,23,304,86],"self.adapter.iter_adjacent_edge_occurrences","list_materialization"],
    ["tests/semantic_graph/test_m1_adapter_protocol_networkx.py","bd223f4cac156c771d34b47771295fad8a9aafb9",["Call",50,18,50,72],"adapter.iter_adjacent_edge_occurrences","list_materialization"],
    ["tests/semantic_graph/test_m1_adapter_protocol_networkx.py","bd223f4cac156c771d34b47771295fad8a9aafb9",["Call",57,16,57,91],"adapter.iter_adjacent_edge_occurrences","list_materialization"],
    ["tests/semantic_graph/test_m1_adapter_protocol_networkx.py","bd223f4cac156c771d34b47771295fad8a9aafb9",["Call",59,13,59,91],"adapter.iter_adjacent_edge_occurrences","list_materialization"],
    ["tests/semantic_graph/test_m1_adapter_protocol_networkx.py","bd223f4cac156c771d34b47771295fad8a9aafb9",["Call",107,13,107,93],"iter_adjacent_edge_occurrences","list_materialization"],
    ["tests/semantic_graph/test_m1_adapter_protocol_networkx.py","bd223f4cac156c771d34b47771295fad8a9aafb9",["Call",171,13,171,81],"adapter.iter_adjacent_edge_occurrences","list_materialization"],
    ["tests/semantic_graph/test_m74_snapshot_mutation_integrity.py","36a04d96c1b72fde0ec80de69988335ed0d3153b",["Call",322,30,324,9],"adapter.iter_adjacent_edge_occurrences","tuple_materialization"],
    ["tests/semantic_graph/test_m74_snapshot_mutation_integrity.py","36a04d96c1b72fde0ec80de69988335ed0d3153b",["Call",337,31,339,9],"adapter.iter_adjacent_edge_occurrences","tuple_materialization"],
    ["tests/semantic_graph/test_snap_worker_adapter.py","de89c43c6280376100599c86a0aab591782f6a21",["Call",273,15,273,70],"adapter.iter_adjacent_edge_occurrences","direct_assignment_len_index_dependency"],
    ["tests/structural_organization/test_f2k5b_occurrence_observation.py","5b2bc5c4f373a48b759af2ea403957bed03ade32",["Call",625,18,625,89],"engine.adapter.iter_adjacent_edge_occurrences","tuple_materialization"],
]


def test_p7_1d_2a_adjacency_iterable_consumer_source_witnesses(record_testsuite_property):
    observed = []
    objects = {}
    for path, blob, span, callee, role in P7_1D_2A_ADJACENCY_SCOPE:
        if path not in objects:
            assert git(ROOT, "rev-parse", "HEAD:" + path).decode("ascii").strip() == blob
            raw = git(ROOT, "cat-file", "blob", blob)
            assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == blob
            encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            objects[path] = ast.parse(raw.decode(encoding), filename=path)
        tree = objects[path]
        parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
        calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call) and alias_span(node) == span]
        assert len(calls) == 1
        call = calls[0]
        spelling = p7_1d_dotted(call.func) or call.func.attr
        assert spelling == callee
        parent = parents[call]
        if role.endswith("_materialization"):
            assert isinstance(parent, ast.Call)
            assert p7_1d_dotted(parent.func) == role.split("_")[0] and call in parent.args
        else:
            assert isinstance(parent, ast.Assign) and len(parent.targets) == 1
            assert isinstance(parent.targets[0], ast.Name)
            name = parent.targets[0].id
            owner = parent
            while not isinstance(owner, (ast.FunctionDef, ast.AsyncFunctionDef)):
                owner = parents[owner]
            nodes = list(ast.walk(owner))
            assert any(isinstance(n, ast.Call) and p7_1d_dotted(n.func) == "len"
                       and len(n.args) == 1 and isinstance(n.args[0], ast.Name)
                       and n.args[0].id == name and n.lineno > call.lineno for n in nodes)
            if role == "direct_assignment_len_index_dependency":
                assert any(isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name)
                           and n.value.id == name and n.lineno > call.lineno for n in nodes)
        observed.append([path, blob, span, callee, role])
    assert len(observed) == 11 and len(objects) == 6
    assert triage_digest(observed) == "5f36678d7a8b939b1b6dce9888a9c0fba82adc6e32af9a279944731ca2d0184f"
    assert Counter(row[4] for row in observed) == {
        "list_materialization": 6, "tuple_materialization": 3,
        "direct_assignment_len_dependency": 1, "direct_assignment_len_index_dependency": 1}
    iterable_scope=json.dumps({
        "schema": "ae46/p7.1d.2a/adjacency-iterable-scope/v1", "rows": observed,
        "calls": 11, "files": 6, "source_ledger_sha256": P7_1D_2_LEDGER,
        "scope_sha256": triage_digest(observed), "production_iterable_contract_residual": True,
    }, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
    key="oi10_p7_1d_2a_adjacency_iterable_scope"
    p36_verify_slice({key:iterable_scope},{key:p36_load_manifest(ROOT)["entries"][key]})
    record_testsuite_property(key,iterable_scope)


# P7.1d.3: lexical module path candidates, NOT Python import resolution.
# The same frozen source denominator is used for imports and operations.
def p7_1d_3_module_index(paths):
    index = {}
    for path in paths:
        if path.endswith(".pyi"):
            stem = path[:-4]
        elif path.endswith(".py"):
            stem = path[:-3]
        else:
            raise AssertionError(path)
        parts = stem.split("/")
        if parts[-1] == "__init__":
            parts.pop()
        if parts and all(x.isidentifier() for x in parts):
            index.setdefault(".".join(parts), []).append(path)
    return {name: sorted(values) for name, values in index.items()}


def p7_1d_3_import_role(record, index):
    assert record[0] == "import"
    target, family = record[3], record[6]
    assert record[7] is not None
    level, module, member = record[7]
    is_from = bool(level or module is not None)
    if family.startswith("native_"):
        return ["external_native_dependency_hint", [], []]
    if not target:
        return ["unresolved_relative_or_target", [], []]
    exact = index.get(target, [])
    base = target.rsplit(".", 1)[0] if is_from and "." in target else None
    base_paths = index.get(base, []) if base else []
    if not is_from:
        return ["direct_module_path_candidate" if len(exact) == 1 else
                "direct_multiple_path_candidates" if exact else
                "direct_without_exact_module_path", exact, []]
    if member == "*":
        return ["star_from_module_path_candidate" if base_paths else
                "star_from_unresolved_module", [], base_paths]
    if exact:
        return ["from_item_module_path_candidate" if len(exact) == 1 else
                "from_item_multiple_path_candidates", exact, base_paths]
    return ["from_member_of_module_path_candidate" if base_paths else
            "from_without_exact_module_path", [], base_paths]


def p7_1d_3_import_evidence(rows):
    assert triage_digest(rows) == P7_1D_2_LEDGER
    paths = [row[0] for row in rows]
    index = p7_1d_3_module_index(paths)
    counts, cells = Counter(), Counter()
    dispositions = []
    for path, blob, imports, calls, import_n, call_n, digest, records in rows:
        local = []
        for record in records:
            if record[0] != "import":
                continue
            role = p7_1d_3_import_role(record, index)
            counts[role[0]] += 1
            cells[record[6] + ":" + role[0]] += 1
            local.append([record, role])
        assert len(local) == import_n
        if local:
            dispositions.append([path, blob, local])
    assert sum(counts.values()) == sum(cells.values()) == 5971
    assert len({r[0] for r in dispositions}) == len(dispositions) == 704
    assert len(index) == 1455
    assert dict(counts) == {"from_member_of_module_path_candidate": 5679,
                            "from_item_module_path_candidate": 263,
                            "direct_module_path_candidate": 16,
                            "external_native_dependency_hint": 13}
    assert triage_digest(dispositions) == "a91ac8c617136f594e391f544f39270e472eb0482d610e5e94822d7161ffba47"
    assert sum(len(row[2]) for row in dispositions) == 5971
    raw = json.dumps(dispositions, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    summary = {"schema": "ae46/p7.1d.3/import-consumer-census/v1",
               "boundary_ledger_sha256": P7_1D_2_LEDGER, "source_files": 1465,
               "files_with_selected_imports": len(dispositions), "imports": 5971,
               "module_spellings": len(index), "role_counts": dict(counts),
               "family_role_counts": dict(cells), "ledger_sha256": triage_digest(dispositions),
               "runtime_qualified_by_scope_record": 0}
    return summary, json.dumps(envelope, sort_keys=True, separators=(",", ":"))


def test_p7_1d_3_import_path_controls():
    index = p7_1d_3_module_index(["graph_engine/__init__.py", "graph_engine/model.py",
                                  "graph_engine/model.pyi", "graph_engine/queries/__init__.py",
                                  "graph_engine/data-file.py"])
    assert "graph_engine.data-file" not in index
    source = """import graph_engine
from graph_engine import model, Missing
from graph_engine.queries import *
import networkx
from . import queries
"""
    row = p7_1d_boundary_row("graph_engine/example.py", "0" * 40, source, 0)
    roles = [p7_1d_3_import_role(r, index) for r in row[7]]
    assert [r[0] for r in roles] == [
        "direct_module_path_candidate", "from_item_multiple_path_candidates",
        "from_member_of_module_path_candidate", "star_from_module_path_candidate",
        "external_native_dependency_hint", "from_item_module_path_candidate"]
    assert roles[1][1] == ["graph_engine/model.py", "graph_engine/model.pyi"]
    assert roles[2][2] == ["graph_engine/__init__.py"]
    assert roles[4][1:] == [[], []]


def p7_1d_3_service_probe(backend, kind):
    from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.analysis import AnalysisStatus
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    graph = p7_1d_2_graph()
    before = graph_fingerprint(graph)
    query_type = QueryType(kind)
    if kind == "impact":
        source, expected, constraints = "b", "a", {"relation_types": ["IMPORTS"], "max_depth": 2}
    elif kind == "path":
        source, expected, constraints = "a", "b", {"target_entity": "b", "relation_types": ["IMPORTS"]}
    else:
        source, expected, constraints = "a", "b", {"relation_types": ["IMPORTS"]}
    request = GraphQuery("p71d3-" + kind, query_type, [source], constraints)
    reference = SemanticGraphAnalysisService(graph)
    native = SemanticGraphAnalysisService(graph, traversal_backend=backend, verify_backend_parity=True)
    try:
        first = reference.analyze(request)
        actual = native.analyze(request)
        assert first.status is actual.status is AnalysisStatus.COMPLETED
        assert first.discovered_entities == actual.discovered_entities == (expected,)
        assert first.evidence and actual.evidence == first.evidence
        assert first.observations == actual.observations
        expected_payload, actual_payload = first.to_dict(), actual.to_dict()
        expected_meta, actual_meta = expected_payload.pop("metadata"), actual_payload.pop("metadata")
        assert expected_payload == actual_payload
        assert expected_meta["computation_backend"] == "python_reference_traversal"
        assert "backend_analysis_execution" not in expected_meta
        assert actual_meta["computation_backend"] == backend
        measured = actual_meta["backend_analysis_execution"]
        assert measured["walks_attempted"] == measured["walks_succeeded"] >= 1
        assert measured["parity_verified_walks"] == measured["walks_succeeded"]
        assert measured["parity_failures"] == measured["walks_failed"] == 0
        assert measured["native_adjacency_lookups"] >= 1
        assert measured["native_edge_occurrences_read"] >= 1
        assert len(native.memory) == len(reference.memory) == 1
        assert native.memory.get(actual.analysis_id) == actual
        assert graph_fingerprint(graph) == before
    finally:
        native.engine.close()
        reference.engine.close()


def test_p7_1d_3_service_networkx_structural():
    p7_1d_3_service_probe("networkx", "structural")

def test_p7_1d_3_service_networkx_dependency():
    p7_1d_3_service_probe("networkx", "dependency")

def test_p7_1d_3_service_networkx_path():
    p7_1d_3_service_probe("networkx", "path")

def test_p7_1d_3_service_networkx_impact():
    p7_1d_3_service_probe("networkx", "impact")

def test_p7_1d_3_service_scipy_structural():
    p7_1d_3_service_probe("scipy", "structural")

def test_p7_1d_3_service_scipy_dependency():
    p7_1d_3_service_probe("scipy", "dependency")

def test_p7_1d_3_service_scipy_path():
    p7_1d_3_service_probe("scipy", "path")

def test_p7_1d_3_service_scipy_impact():
    p7_1d_3_service_probe("scipy", "impact")

def test_p7_1d_3_service_igraph_structural():
    p7_1d_3_service_probe("igraph", "structural")

def test_p7_1d_3_service_igraph_dependency():
    p7_1d_3_service_probe("igraph", "dependency")

def test_p7_1d_3_service_igraph_path():
    p7_1d_3_service_probe("igraph", "path")

def test_p7_1d_3_service_igraph_impact():
    p7_1d_3_service_probe("igraph", "impact")


def p7_1d_3_mutation_publication_guard(backend):
    from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    graph = p7_1d_2_graph()
    service = SemanticGraphAnalysisService(graph, traversal_backend=backend, verify_backend_parity=True)
    try:
        first = service.analyze(GraphQuery("p71d3-before", QueryType.DEPENDENCY, ["a"]))
        from copy import deepcopy
        import pytest
        original = deepcopy(first.to_dict())
        graph.edges[0].metadata["changed"] = True
        with pytest.raises(RuntimeError, match="canonical_graph_changed:before_analysis"):
            service.analyze(GraphQuery("p71d3-after", QueryType.DEPENDENCY, ["a"]))
        assert len(service.memory) == 1 and service.memory.get(first.analysis_id).to_dict() == original
    finally:
        service.engine.close()


def test_p7_1d_3_publication_guard_networkx():
    p7_1d_3_mutation_publication_guard("networkx")

def test_p7_1d_3_publication_guard_scipy():
    p7_1d_3_mutation_publication_guard("scipy")

def test_p7_1d_3_publication_guard_igraph():
    p7_1d_3_mutation_publication_guard("igraph")



# P7.1d.4: a finite candidate file graph, not resolved Python dependency execution.
def p7_1d_4_file_graph(paths, dispositions):
    by_path = {row[0]: (row[1], row[2]) for row in dispositions}
    assert len(by_path) == len(dispositions)
    assert set(by_path) <= {path for path, _ in paths}
    path_index = {path: i for i, (path, _) in enumerate(paths)}
    assert len(path_index) == len(paths)
    graph_rows = []
    for path, blob in paths:
        stored_blob, records = by_path.get(path, (blob, []))
        assert stored_blob == blob
        links = Counter()
        other = Counter()
        for record, (role, exact, base) in records:
            assert record[0] == "import"
            if role in {"direct_module_path_candidate", "from_item_module_path_candidate"}:
                candidates = exact
            elif role == "from_member_of_module_path_candidate" or role == "star_from_module_path_candidate":
                candidates = base
            else:
                candidates = []
            if len(candidates) == 1:
                links[path_index[candidates[0]]] += 1
            else:
                other[role] += 1
        assert sum(links.values()) + sum(other.values()) == len(records)
        graph_rows.append([path, blob, [[j, links[j]] for j in sorted(links)],
                           sorted(other.items())])
    return graph_rows


def p7_1d_4_partition_canonical(groups):
    return sorted(sorted(int(i) for i in group) for group in groups)


def p7_1d_4_reference_partitions(n, arcs):
    outgoing = [set() for _ in range(n)]
    incoming = [set() for _ in range(n)]
    for i, j in arcs:
        outgoing[i].add(j)
        incoming[j].add(i)

    def visit(seed, modes):
        visited = {seed}
        todo = [seed]
        while todo:
            current = todo.pop()
            for adjacency in modes:
                for other in adjacency[current] - visited:
                    visited.add(other)
                    todo.append(other)
        return visited

    def partition(strong):
        remaining = set(range(n))
        groups = []
        while remaining:
            seed = min(remaining)
            group = (visit(seed, (outgoing,)) & visit(seed, (incoming,))
                     if strong else visit(seed, (outgoing, incoming)))
            assert group <= remaining
            remaining -= group
            groups.append(group)
        return p7_1d_4_partition_canonical(groups)

    return partition(True), partition(False)


def p7_1d_4_native_partitions(backend, n, arcs):
    if backend == "networkx":
        import networkx as nx
        graph = nx.DiGraph()
        graph.add_nodes_from(range(n))
        graph.add_edges_from(arcs)
        assert graph.number_of_nodes() == n and graph.number_of_edges() == len(arcs)
        groups = nx.strongly_connected_components(graph), nx.weakly_connected_components(graph)
    elif backend == "scipy":
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import connected_components
        graph = csr_matrix(([1] * len(arcs), ([i for i, _ in arcs], [j for _, j in arcs])),
                           shape=(n, n))
        assert graph.shape == (n, n) and graph.nnz == len(arcs)
        groups = []
        for connection in ("strong", "weak"):
            count, labels = connected_components(graph, directed=True, connection=connection)
            by_label = [[] for _ in range(count)]
            for i, label in enumerate(labels):
                by_label[int(label)].append(i)
            groups.append(by_label)
    elif backend == "igraph":
        import igraph
        graph = igraph.Graph(n=n, edges=arcs, directed=True)
        assert graph.vcount() == n and graph.ecount() == len(arcs)
        groups = [graph.connected_components(mode=mode) for mode in ("strong", "weak")]
    else:
        raise AssertionError(backend)
    return tuple(p7_1d_4_partition_canonical(group) for group in groups)


def p7_1d_4_graph_evidence(paths, dispositions, backends=("networkx", "scipy", "igraph")):
    assert triage_digest(dispositions) == "a91ac8c617136f594e391f544f39270e472eb0482d610e5e94822d7161ffba47"
    ledger = p7_1d_4_file_graph(paths, dispositions)
    n = len(ledger)
    assert n == 1465
    arcs = [(i, j) for i, row in enumerate(ledger) for j, count in row[2]]
    assert len(arcs) == len(set(arcs))
    internal = sum(count for row in ledger for _, count in row[2])
    excluded = Counter()
    for row in ledger:
        excluded.update(dict(row[3]))
    assert internal + sum(excluded.values()) == 5971
    assert dict(excluded) == {"external_native_dependency_hint": 13}
    assert internal == 5958
    strong, weak = p7_1d_4_reference_partitions(n, arcs)
    for backend in backends:
        assert p7_1d_4_native_partitions(backend, n, arcs) == (strong, weak)
    for partition in (strong, weak):
        assert sorted(i for group in partition for i in group) == list(range(n))
    nodes_with_outgoing = {i for i, _ in arcs}
    nodes_with_incoming = {j for _, j in arcs}
    loops = {i for i, j in arcs if i == j}
    cyclic = [group for group in strong if len(group) > 1 or group[0] in loops]
    payload = {"rows": ledger, "strong": strong, "weak": weak}
    raw = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    summary = {"schema": "ae46/p7.1d.4/file-candidate-graph/v1",
               "import_ledger_sha256": triage_digest(dispositions), "vertices": n,
               "distinct_directed_arcs": len(arcs), "internal_import_occurrences": internal,
               "excluded_import_occurrences": dict(excluded),
               "outgoing_vertices": len(nodes_with_outgoing),
               "incoming_vertices": len(nodes_with_incoming),
               "isolated_vertices": n - len(nodes_with_outgoing | nodes_with_incoming),
               "self_loops": len(loops), "strong_components": len(strong),
               "weak_components": len(weak), "cyclic_strong_components": len(cyclic),
               "cyclic_vertices": sum(map(len, cyclic)),
               "largest_strong": max(map(len, strong)), "largest_weak": max(map(len, weak)),
               "graph_ledger_sha256": hashlib.sha256(raw).hexdigest(),
               "partition_sha256": triage_digest([strong, weak]),
               "native_partition_parity": list(backends),
               "runtime_import_resolution_proven": False}
    assert summary["distinct_directed_arcs"] == 2753
    assert (summary["strong_components"], summary["weak_components"], summary["isolated_vertices"]) == (1460, 715, 709)
    assert (summary["cyclic_strong_components"], summary["cyclic_vertices"]) == (3, 8)
    assert summary["graph_ledger_sha256"] == "95a9d50910d757845f4786a5ad7b28f7c21ac0cbfac31ec05edb13491361c45b"
    assert summary["partition_sha256"] == "327e158e49a803f1ef818ee3f337dcd0a03afe3cf33cfd3366fece29fe202af0"
    return summary, json.dumps(envelope, sort_keys=True, separators=(",", ":"))


def test_p7_1d_4_file_graph_occurrence_and_ambiguity_control():
    paths = [[x, str(i) * 40] for i, x in enumerate(("a.py", "b.py", "c.py", "d.py"))]
    record = ["import", ["Import", 1, 0, 1, 8], 0, "b", None, "absolute_spelling", "other_audit", [0, None, "b"]]
    dispositions = [["a.py", paths[0][1], [
        [record, ["direct_module_path_candidate", ["b.py"], []]],
        [record, ["from_member_of_module_path_candidate", [], ["b.py"]]],
        [record, ["direct_multiple_path_candidates", ["b.py", "c.py"], []]],
        [record, ["external_native_dependency_hint", [], []]],
    ]]]
    rows = p7_1d_4_file_graph(paths, dispositions)
    assert rows[0][2:] == [[[1, 2]], [("direct_multiple_path_candidates", 1), ("external_native_dependency_hint", 1)]]
    assert all(row[2:] == [[], []] for row in rows[1:])
    assert p7_1d_4_reference_partitions(4, [(0, 1)]) == ([[0], [1], [2], [3]], [[0, 1], [2], [3]])


def p7_1d_4_partition_control(backend):
    arcs = [(0, 0), (0, 1), (1, 0), (1, 2), (3, 4), (4, 3), (4, 4)]
    expected = ([[0, 1], [2], [3, 4], [5]], [[0, 1, 2], [3, 4], [5]])
    assert p7_1d_4_reference_partitions(6, arcs) == expected
    assert p7_1d_4_native_partitions(backend, 6, arcs) == expected
    assert p7_1d_4_native_partitions(backend, 3, []) == ([[0], [1], [2]], [[0], [1], [2]])


def test_p7_1d_4_partition_networkx():
    p7_1d_4_partition_control("networkx")


def test_p7_1d_4_partition_scipy():
    p7_1d_4_partition_control("scipy")


def test_p7_1d_4_partition_igraph():
    p7_1d_4_partition_control("igraph")


def p7_1d_4_no_match_service(backend, case):
    from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.analysis import AnalysisStatus
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.queries.validation import GraphQueryValidationError
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    import pytest
    graph = p7_1d_2_graph()
    before = graph_fingerprint(graph)
    native = SemanticGraphAnalysisService(graph, traversal_backend=backend, verify_backend_parity=True)
    reference = SemanticGraphAnalysisService(graph)
    try:
        if case == "invalid_source":
            request = GraphQuery("p71d4-invalid", QueryType.STRUCTURAL, ["absent"])
            counters = native.engine.traversal_engine.native_execution_counter_snapshot()
            assert counters is not None
            with pytest.raises(GraphQueryValidationError, match="absent from the graph"):
                native.analyze(request)
            assert native.engine.traversal_engine.native_execution_counter_snapshot() == counters
            assert len(native.memory) == 0
        else:
            if case == "isolated":
                request = GraphQuery("p71d4-isolated", QueryType.STRUCTURAL, ["isolated"])
            elif case == "empty_filter":
                request = GraphQuery("p71d4-empty", QueryType.DEPENDENCY, ["a"], {"relation_types": []})
            else:
                raise AssertionError(case)
            expected = reference.analyze(request)
            actual = native.analyze(request)
            assert expected.status is actual.status is AnalysisStatus.NO_MATCH
            assert expected.discovered_entities == actual.discovered_entities == ()
            assert expected.evidence == actual.evidence == ()
            assert expected.observations == actual.observations == ()
            a, b = expected.to_dict(), actual.to_dict()
            a.pop("metadata")
            m = b.pop("metadata")
            assert a == b
            assert m["computation_backend"] == backend
            counters = m["backend_analysis_execution"]
            assert counters["walks_attempted"] == counters["walks_succeeded"] == counters["parity_verified_walks"] == 1
            assert counters["walks_failed"] == counters["parity_failures"] == 0
            assert counters["native_adjacency_lookups"] >= 1
            if case == "isolated":
                assert counters["native_edge_occurrences_read"] == 0
            assert len(native.memory) == 1 and native.memory.get(actual.analysis_id) == actual
        assert graph_fingerprint(graph) == before
    finally:
        native.engine.close()
        reference.engine.close()


def test_p7_1d_4_networkx_isolated():
    p7_1d_4_no_match_service("networkx", "isolated")


def test_p7_1d_4_networkx_empty_filter():
    p7_1d_4_no_match_service("networkx", "empty_filter")


def test_p7_1d_4_networkx_invalid_source():
    p7_1d_4_no_match_service("networkx", "invalid_source")


def test_p7_1d_4_scipy_isolated():
    p7_1d_4_no_match_service("scipy", "isolated")


def test_p7_1d_4_scipy_empty_filter():
    p7_1d_4_no_match_service("scipy", "empty_filter")


def test_p7_1d_4_scipy_invalid_source():
    p7_1d_4_no_match_service("scipy", "invalid_source")


def test_p7_1d_4_igraph_isolated():
    p7_1d_4_no_match_service("igraph", "isolated")


def test_p7_1d_4_igraph_empty_filter():
    p7_1d_4_no_match_service("igraph", "empty_filter")


def test_p7_1d_4_igraph_invalid_source():
    p7_1d_4_no_match_service("igraph", "invalid_source")


# P7.1d.5: exact finite reachability on the accepted lexical candidate graph.
def p7_1d_5_arcs(rows):
    return [(i, j) for i, row in enumerate(rows) for j, _ in row[2]]


def p7_1d_5_reference_reach(n, arcs):
    outgoing, incoming = [set() for _ in range(n)], [set() for _ in range(n)]
    for i, j in arcs:
        outgoing[i].add(j)
        incoming[j].add(i)

    def visit(adj, start):
        seen, todo = {start}, [start]
        while todo:
            for j in adj[todo.pop()] - seen:
                seen.add(j)
                todo.append(j)
        return sorted(seen - {start})

    return [[i, visit(outgoing, i), visit(incoming, i)] for i in range(n)]


def p7_1d_5_native_reach(backend, n, arcs):
    if backend == "networkx":
        import networkx as nx
        graph = nx.DiGraph()
        graph.add_nodes_from(range(n))
        graph.add_edges_from(arcs)
        return [[i, sorted(nx.descendants(graph, i)), sorted(nx.ancestors(graph, i))]
                for i in range(n)]
    if backend == "scipy":
        import numpy as np
        from scipy.sparse import csr_matrix
        from scipy.sparse.csgraph import shortest_path
        graph = csr_matrix(([1] * len(arcs), ([i for i, _ in arcs], [j for _, j in arcs])),
                           shape=(n, n))
        reachable = np.isfinite(shortest_path(graph, method="D", directed=True, unweighted=True))
        np.fill_diagonal(reachable, False)
        return [[i, np.flatnonzero(reachable[i, :]).tolist(), np.flatnonzero(reachable[:, i]).tolist()]
                for i in range(n)]
    if backend == "igraph":
        import igraph
        graph = igraph.Graph(n=n, edges=arcs, directed=True)
        return [[i, sorted(set(graph.subcomponent(i, mode="out")) - {i}),
                 sorted(set(graph.subcomponent(i, mode="in")) - {i})]
                for i in range(n)]
    raise AssertionError(backend)


def p7_1d_5_reach_evidence(graph_payload, backends=("networkx", "scipy", "igraph")):
    assert triage_digest(graph_payload) == "95a9d50910d757845f4786a5ad7b28f7c21ac0cbfac31ec05edb13491361c45b"
    rows = graph_payload["rows"]
    n = len(rows)
    assert n == 1465
    arcs = p7_1d_5_arcs(rows)
    assert len(arcs) == 2753
    reach = p7_1d_5_reference_reach(n, arcs)
    for backend in backends:
        assert p7_1d_5_native_reach(backend, n, arcs) == reach
    pairs_out = {(i, j) for i, out, _ in reach for j in out}
    pairs_in = {(j, i) for i, _, inc in reach for j in inc}
    assert pairs_out == pairs_in
    assert {(i, j) for i, j in arcs if i != j} <= pairs_out
    assert len(pairs_out) == 29785
    assert all(i not in out and i not in inc for i, out, inc in reach)
    # Mutually reachable distinct endpoints must recover exactly the frozen SCC partition.
    mutual = [[i] + sorted(set(out) & set(inc)) for i, out, inc in reach]
    assert p7_1d_4_partition_canonical({tuple(sorted(group)) for group in mutual}) == graph_payload["strong"]
    assert sum(bool(out) for _, out, _ in reach) == 700
    assert sum(bool(inc) for _, _, inc in reach) == 346
    assert max(len(out) for _, out, _ in reach) == 115
    assert max(len(inc) for _, _, inc in reach) == 567
    assert triage_digest(reach) == "7297ba1bf7665f7b3dbaa0fd20507d8ab92a30cab2cccfc1312f7eab4ebbb777"
    raw = json.dumps(reach, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    summary = {"schema": "ae46/p7.1d.5/file-candidate-reachability/v1",
               "graph_ledger_sha256": triage_digest(graph_payload),
               "vertices": n, "direct_arcs": len(arcs),
               "reachable_distinct_ordered_pairs": len(pairs_out),
               "non_direct_reachable_pairs": len(pairs_out - set(arcs)),
               "nonempty_forward_vertices": 700, "nonempty_reverse_vertices": 346,
               "max_forward": 115, "max_reverse": 567,
               "reachability_ledger_sha256": triage_digest(reach),
               "native_exact_reachability_parity": list(backends),
               "runtime_import_resolution_proven": False}
    return summary, json.dumps(envelope, sort_keys=True, separators=(",", ":"))


def p7_1d_5_reach_control(backend):
    arcs = [(0, 0), (0, 1), (1, 0), (1, 2), (3, 4)]
    expected = [[0, [1, 2], [1]], [1, [0, 2], [0]], [2, [], [0, 1]],
                [3, [4], []], [4, [], [3]], [5, [], []]]
    assert p7_1d_5_reference_reach(6, arcs) == expected
    assert p7_1d_5_native_reach(backend, 6, arcs) == expected
    assert p7_1d_5_native_reach(backend, 2, []) == [[0, [], []], [1, [], []]]


def test_p7_1d_5_reach_networkx():
    p7_1d_5_reach_control("networkx")


def test_p7_1d_5_reach_scipy():
    p7_1d_5_reach_control("scipy")


def test_p7_1d_5_reach_igraph():
    p7_1d_5_reach_control("igraph")


def p7_1d_5_service_graph(rows):
    from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    graph = SemanticGraph()
    for path, blob, _, _ in rows:
        graph.add_node(SemanticNode(node_id=path, entity_type="SoftwareModule",
                                    attributes={"frozen_blob": blob},
                                    metadata={"scope": "lexical_import_candidate"}))
    for i, row in enumerate(rows):
        for j, count in row[2]:
            graph.add_edge(SemanticEdge(source_id=rows[i][0], target_id=rows[j][0],
                                        relation_type="IMPORTS", attributes={"candidate_occurrences": count},
                                        metadata={"scope": "lexical_import_candidate"}))
    assert len(graph.nodes) == len(rows)
    assert len(graph.edges) == sum(len(row[2]) for row in rows)
    return graph


def p7_1d_5_service_evidence(rows):
    from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.analysis import AnalysisStatus
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    graph = p7_1d_5_service_graph(rows)
    before = graph_fingerprint(graph)
    index = {row[0]: i for i, row in enumerate(rows)}
    # Two stable, explicitly chosen file roles, not a random sample.
    forward = "tests/structural_organization/oi10_r3e5_installed_probe.py"
    reverse = "graph_engine/model/semantic_graph.py"
    seed_f, seed_r = index[forward], index[reverse]
    arcs = p7_1d_5_arcs(rows)
    expected_forward = {rows[j][0] for i, j in arcs if i == seed_f}
    expected_reverse = {rows[i][0] for i, j in arcs if j == seed_r}
    assert len(expected_forward) == 16 and len(expected_reverse) == 20
    cases = [("forward", forward, "outgoing", expected_forward),
             ("reverse", reverse, "incoming", expected_reverse)]
    reference = SemanticGraphAnalysisService(graph)
    expected = []
    try:
        for case, source, direction, neighbors in cases:
            query = GraphQuery("p71d5-" + case, QueryType.STRUCTURAL, [source],
                               {"direction": direction, "relation_types": ["IMPORTS"]})
            result = reference.analyze(query)
            assert result.status is AnalysisStatus.COMPLETED
            assert set(result.discovered_entities) == neighbors
            assert len(result.evidence) == len(neighbors)
            assert len(result.observations) == len(neighbors)
            payload = result.to_dict()
            payload.pop("metadata")
            expected.append((query, payload))
        assert len(reference.memory) == len(cases)
    finally:
        reference.engine.close()
    records = []
    for backend in ("networkx", "scipy", "igraph"):
        native = SemanticGraphAnalysisService(graph, traversal_backend=backend, verify_backend_parity=True)
        try:
            for (query, expected_payload), (case, source, direction, neighbors) in zip(expected, cases):
                result = native.analyze(query)
                payload = result.to_dict()
                metadata = payload.pop("metadata")
                assert payload == expected_payload
                assert metadata["computation_backend"] == backend
                measured = metadata["backend_analysis_execution"]
                assert measured["walks_attempted"] == measured["walks_succeeded"] == measured["parity_verified_walks"] == 1
                assert measured["walks_failed"] == measured["parity_failures"] == 0
                assert measured["native_adjacency_lookups"] >= 1
                assert measured["native_edge_occurrences_read"] >= len(neighbors)
                assert native.memory.get(result.analysis_id) == result
                records.append({"backend": backend, "case": case, "source": source,
                                "direction": direction, "neighbors": len(neighbors),
                                "result_sha256": hashlib.sha256(json.dumps(payload, sort_keys=True,
                                    ensure_ascii=True, separators=(",", ":")).encode("ascii")).hexdigest(),
                                "counters": measured})
            assert len(native.memory) == len(cases)
            assert graph_fingerprint(graph) == before
        finally:
            native.engine.close()
    assert len(records) == 6
    return {"schema": "ae46/p7.1d.5/full-candidate-graph-service/v1",
            "vertices": len(rows), "arcs": len(arcs), "queries": records,
            "source_fingerprint": before, "runtime_import_resolution_proven": False}


def test_p7_1d_5_service_graph_preserves_multiplicity_and_isolation():
    rows = [["a.py", "a" * 40, [[1, 3]], []],
            ["b.py", "b" * 40, [], []], ["isolated.py", "c" * 40, [], []]]
    graph = p7_1d_5_service_graph(rows)
    assert [n.node_id for n in graph.nodes] == ["a.py", "b.py", "isolated.py"]
    assert graph.nodes[2].attributes == {"frozen_blob": "c" * 40}
    assert len(graph.edges) == 1
    edge = graph.edges[0]
    assert (edge.source_id, edge.target_id, edge.relation_type) == ("a.py", "b.py", "IMPORTS")
    assert edge.attributes == {"candidate_occurrences": 3}
    assert edge.metadata == {"scope": "lexical_import_candidate"}


# P7.1d.6: extend the frozen census to every syntactic import alias occurrence.
# All earlier selected records and graph properties remain separate and exact.
def p7_1d_6_complete_import_rows(boundary_rows, all_import_rows):
    assert [r[:2] for r in boundary_rows] == [r[:2] for r in all_import_rows]
    assert len({r[0] for r in all_import_rows}) == len(all_import_rows)
    index = p7_1d_3_module_index([r[0] for r in boundary_rows])
    full, selected = [], []
    for boundary, (path, blob, records) in zip(boundary_rows, all_import_rows):
        assert len(records) == boundary[2]
        assert triage_digest(records) == boundary[6]
        assert all(r[0] == "import" for r in records)
        assert len({(tuple(r[1]), r[2]) for r in records}) == len(records)
        earlier = [r for r in boundary[7] if r[0] == "import"]
        assert [r for r in records if r[6] != "other"] == earlier
        annotated = [[r, p7_1d_3_import_role(r, index)] for r in records]
        full.append([path, blob, annotated])
        selected_records = [r for r in annotated if r[0][6] != "other"]
        if selected_records:
            selected.append([path, blob, selected_records])
    return full, selected


def p7_1d_6_shard_import_rows(full):
    # Fixed file-count shards; do not omit a large row or enlarge the transport cap.
    chunks = [full[i:i + 500] for i in range(0, len(full), 500)]
    envelopes, restored = [], []
    for chunk in chunks:
        raw = json.dumps(chunk, ensure_ascii=True, separators=(",", ":")).encode("ascii")
        envelope = encode_mutation_transport(raw)
        decoded = decode_mutation_transport(envelope)
        assert decoded == raw
        restored.extend(json.loads(decoded))
        envelopes.append(json.dumps(envelope, sort_keys=True, separators=(",", ":")))
    assert restored == full
    return envelopes


def p7_1d_6_graph_extension(paths, full, selected):
    original = p7_1d_4_file_graph(paths, selected)
    expanded = p7_1d_4_file_graph(paths, full)
    assert [r[:2] for r in original] == [r[:2] for r in expanded]
    for old, new in zip(original, expanded):
        counts = dict(new[2])
        assert all(counts.get(j, 0) >= count for j, count in old[2])
        excluded = dict(new[3])
        assert all(excluded.get(role, 0) >= count for role, count in old[3])
    return original, expanded


def p7_1d_6_complete_evidence(boundary_rows, all_import_rows, previous_selected, previous_graph):
    assert triage_digest(boundary_rows) == P7_1D_2_LEDGER
    assert len(boundary_rows) == 1465
    full, selected = p7_1d_6_complete_import_rows(boundary_rows, all_import_rows)
    assert selected == previous_selected
    assert triage_digest(selected) == "a91ac8c617136f594e391f544f39270e472eb0482d610e5e94822d7161ffba47"
    assert sum(len(row[2]) for row in full) == 14219
    assert sum(bool(row[2]) for row in full) == 1362
    assert sum(r[0][6] == "other" for row in full for r in row[2]) == 8248
    assert sum(any(r[0][6] == "other" for r in row[2]) for row in full) == 1290
    assert len(selected) == 704
    roles, other_roles = Counter(), Counter()
    for row in full:
        for record, role in row[2]:
            roles[role[0]] += 1
            if record[6] == "other":
                other_roles[role[0]] += 1
    assert sum(roles.values()) == 14219 and sum(other_roles.values()) == 8248
    envelopes = p7_1d_6_shard_import_rows(full)
    assert len(envelopes) == 3
    manifest = [{"ordinal": i, "files": len(full[i * 500:(i + 1) * 500]),
                 "raw_sha256": json.loads(e)["sha256"], "raw_bytes": json.loads(e)["raw_bytes"]}
                for i, e in enumerate(envelopes)]
    original, expanded = p7_1d_6_graph_extension([r[:2] for r in boundary_rows], full, selected)
    # JSON-normalize excluded occurrence tuples exactly as in the accepted graph.
    assert json.loads(json.dumps(original)) == previous_graph["rows"]
    n = len(expanded)
    old_arcs = set(p7_1d_5_arcs(original))
    arcs = p7_1d_5_arcs(expanded)
    assert len(arcs) == len(set(arcs)) and old_arcs <= set(arcs)
    internal = sum(count for row in expanded for _, count in row[2])
    excluded = Counter()
    for row in expanded:
        excluded.update(dict(row[3]))
    assert internal + sum(excluded.values()) == 14219
    assert internal >= 5958
    assert excluded["external_native_dependency_hint"] == 13
    strong, weak = p7_1d_4_reference_partitions(n, arcs)
    for backend in ("networkx", "scipy", "igraph"):
        assert p7_1d_4_native_partitions(backend, n, arcs) == (strong, weak)
    for partition in (strong, weak):
        assert sorted(i for group in partition for i in group) == list(range(n))
    # Adding arcs cannot split an old connected component.
    for old_partition, new_partition in ((previous_graph["strong"], strong), (previous_graph["weak"], weak)):
        membership = {i: k for k, group in enumerate(new_partition) for i in group}
        assert all(len({membership[i] for i in group}) == 1 for group in old_partition)
    touched = {i for arc in arcs for i in arc}
    loops = {i for i, j in arcs if i == j}
    cyclic = [group for group in strong if len(group) > 1 or group[0] in loops]
    graph = {"rows": expanded, "strong": strong, "weak": weak}
    raw = json.dumps(graph, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    graph_envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(graph_envelope) == raw
    summary = {"schema": "ae46/p7.1d.6/full-import-census/v1",
               "boundary_ledger_sha256": P7_1D_2_LEDGER,
               "selected_import_ledger_sha256": triage_digest(selected),
               "complete_import_ledger_sha256": triage_digest(full),
               "files": n, "files_with_imports": 1362, "files_without_imports": 103,
               "previous_selected_imports": 5971, "additional_other_imports": 8248,
               "files_with_other_imports": 1290, "total_imports": 14219,
               "roles": dict(roles), "additional_other_roles": dict(other_roles),
               "shards": manifest, "runtime_import_resolution_proven": False}
    graph_summary = {"schema": "ae46/p7.1d.6/expanded-file-candidate-graph/v1",
                     "previous_graph_sha256": triage_digest(previous_graph),
                     "complete_import_ledger_sha256": triage_digest(full),
                     "vertices": n, "internal_occurrences": internal,
                     "excluded_occurrences": dict(excluded), "arcs": len(arcs),
                     "additional_distinct_arcs": len(set(arcs) - old_arcs),
                     "isolated_vertices": n - len(touched), "self_loops": len(loops),
                     "strong_components": len(strong), "weak_components": len(weak),
                     "cyclic_components": len(cyclic), "cyclic_vertices": sum(map(len, cyclic)),
                     "graph_sha256": hashlib.sha256(raw).hexdigest(),
                     "partition_sha256": triage_digest([strong, weak]),
                     "native_partition_parity": ["networkx", "scipy", "igraph"],
                     "runtime_import_resolution_proven": False}
    return summary, envelopes, graph_summary, json.dumps(graph_envelope, sort_keys=True, separators=(",", ":"))


def test_p7_1d_6_complete_import_capture_and_selected_preservation():
    captures = []
    code = "import os, graph_engine\nfrom pkg import helper as h\nfrom graph_engine import model\n"
    boundary = p7_1d_boundary_row("a.py", "a" * 40, code, 0, all_import_rows=captures)
    assert boundary[2:6] == [4, 0, 2, 0]
    full, selected = p7_1d_6_complete_import_rows([boundary], captures)
    assert len(full[0][2]) == 4 and len(selected[0][2]) == 2
    assert [r[0][3] for r in full[0][2]] == ["os", "graph_engine", "pkg.helper", "graph_engine.model"]
    assert full[0][2][2][0][4] == "h"
    assert all(r[1][0].endswith("without_exact_module_path") for r in full[0][2])
    # Original frozen digest is sensitive even to a previously unselected record.
    bad = [[captures[0][0], captures[0][1], [list(r) for r in captures[0][2]]]]
    bad[0][2][0][3] = "different"
    p7_1c_expect_rejection(AssertionError, lambda: p7_1d_6_complete_import_rows([boundary], bad))


def test_p7_1d_6_complete_import_projection_extends_selected_graph():
    captures, boundary = [], []
    for path, code in [("a.py", "import b\nfrom graph_engine import model\n"),
                       ("b.py", "import a\n"), ("graph_engine/model.py", ""), ("isolated.py", "")]:
        boundary.append(p7_1d_boundary_row(path, "a" * 40, code, 0, all_import_rows=captures))
    full, selected = p7_1d_6_complete_import_rows(boundary, captures)
    old, new = p7_1d_6_graph_extension([r[:2] for r in boundary], full, selected)
    assert p7_1d_5_arcs(old) == [(0, 2)]
    assert p7_1d_5_arcs(new) == [(0, 1), (0, 2), (1, 0)]
    assert p7_1d_4_reference_partitions(4, p7_1d_5_arcs(new)) == ([[0, 1], [2], [3]], [[0, 1, 2], [3]])


def test_p7_1d_6_complete_import_shards_preserve_empty_rows_and_order():
    full = [[str(i) + ".py", "a" * 40, []] for i in range(1001)]
    envelopes = p7_1d_6_shard_import_rows(full)
    chunks = [json.loads(decode_mutation_transport(json.loads(e))) for e in envelopes]
    assert [len(chunk) for chunk in chunks] == [500, 500, 1]
    assert [row for chunk in chunks for row in chunk] == full


# P7.1d.7: import ancestry is syntactic evidence, never runtime activation.
P7_1D_7_SCOPES = {"FunctionDef", "AsyncFunctionDef", "ClassDef"}
P7_1D_7_CONTROL = {"If", "Try", "TryStar", "ExceptHandler", "For", "AsyncFor",
                    "While", "With", "AsyncWith", "Match", "match_case"}


def p7_1d_7_parent_index(tree):
    parents = {}
    for parent in ast.walk(tree):
        for field, value in ast.iter_fields(parent):
            if isinstance(value, ast.AST):
                parents[value] = (parent, field)
            elif isinstance(value, list):
                for child in value:
                    if isinstance(child, ast.AST):
                        parents[child] = (parent, field)
    return parents


def p7_1d_7_import_context(node, parents):
    chain = []
    while node in parents:
        parent, field = parents[node]
        kind = type(parent).__name__
        if kind in P7_1D_7_SCOPES | P7_1D_7_CONTROL:
            chain.append([kind, field, getattr(parent, "lineno", 0)])
        node = parent
    return list(reversed(chain))


def p7_1d_7_context_role(chain):
    scopes = [x[0] for x in chain if x[0] in P7_1D_7_SCOPES]
    scope = ("function_local" if scopes[-1] in {"FunctionDef", "AsyncFunctionDef"} else "class_body") if scopes else "module_body"
    controlled = any(x[0] in P7_1D_7_CONTROL for x in chain)
    return scope + (":nested_control" if controlled else ":no_listed_control")


def p7_1d_7_context_evidence(full, contexts, expanded):
    assert triage_digest(full) == "74801a943bcb256960bdd60acea1f675a0fe94ec1c2a5b385d99160ad932395a"
    assert triage_digest(expanded) == "822dd34476386a8b767034029c4c0ebed1e01f779b65eb1b596f7308c9308ce9"
    assert [r[:2] for r in full] == [r[:2] for r in contexts] == [r[:2] for r in expanded["rows"]]
    counts, matched_counts = Counter(), Counter()
    path_index = {r[0]: i for i, r in enumerate(full)}
    cyclic = [group for group in expanded["strong"] if len(group) > 1]
    expected_arcs = {(i, j): count for i, row in enumerate(expanded["rows"]) for j, count in row[2]}
    cycle_index = {i: k for k, group in enumerate(cyclic) for i in group}
    cycle_witnesses, ledger, per_arc = [], [], Counter()
    for i, (row, context_row) in enumerate(zip(full, contexts)):
        path, blob, records = row
        entries = context_row[2]
        assert len(entries) == len(records)
        assert [x[:2] for x in entries] == [[r[0][1], r[0][2]] for r in records]
        local = []
        for (record, role), (span, ordinal, chain) in zip(records, entries):
            context_role = p7_1d_7_context_role(chain)
            counts[context_role] += 1
            local.append([span, ordinal, chain])
            category, exact, base = role
            candidates = exact if category in {"direct_module_path_candidate", "from_item_module_path_candidate"} else (
                base if category in {"from_member_of_module_path_candidate", "star_from_module_path_candidate"} else [])
            if len(candidates) != 1:
                continue
            j = path_index[candidates[0]]
            matched_counts[context_role] += 1
            per_arc[(i, j)] += 1
            if i in cycle_index and cycle_index.get(j) == cycle_index[i]:
                cycle_witnesses.append([i, j, record, role, chain])
        ledger.append([path, blob, local])
    assert dict(per_arc) == expected_arcs
    assert sum(counts.values()) == 14219 and sum(matched_counts.values()) == 7493
    assert len(ledger) == 1465 and len(cyclic) == 4 and len(cycle_index) == 13
    witness_counts = Counter((r[0], r[1]) for r in cycle_witnesses)
    assert dict(witness_counts) == {pair: value for pair, value in expected_arcs.items()
                                  if pair[0] in cycle_index and cycle_index.get(pair[1]) == cycle_index[pair[0]]}
    assert len(witness_counts) == 16 and len(cycle_witnesses) == 32
    assert triage_digest(cycle_witnesses) == "148c5ee9529a91ca7f3f4661782adab9109dd7b7bb612dc95deafdce93830dd8"
    assert Counter(p7_1d_7_context_role(r[-1]) for r in cycle_witnesses) == {
        "module_body:no_listed_control": 19, "function_local:no_listed_control": 9,
        "function_local:nested_control": 4}
    context_shards = p7_1d_6_shard_import_rows(ledger)
    assert len(context_shards) == 3
    witness_raw = json.dumps(cycle_witnesses, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    witness_envelope = encode_mutation_transport(witness_raw)
    assert decode_mutation_transport(witness_envelope) == witness_raw
    summary = {"schema": "ae46/p7.1d.7/import-context/v1", "files": 1465,
               "imports": 14219, "matched_internal_occurrences": 7493,
               "import_ledger_sha256": triage_digest(full), "graph_sha256": triage_digest(expanded),
               "context_counts": dict(counts), "matched_context_counts": dict(matched_counts),
               "context_ledger_sha256": triage_digest(ledger),
               "shard_sha256": [json.loads(e)["sha256"] for e in context_shards],
               "cycle_components": len(cyclic), "cycle_vertices": len(cycle_index),
               "cycle_distinct_arcs": len(witness_counts), "cycle_occurrences": len(cycle_witnesses),
               "cycle_witness_sha256": triage_digest(cycle_witnesses),
               "runtime_activation_proven": False}
    return summary, context_shards, json.dumps(witness_envelope, sort_keys=True, separators=(",", ":"))


def p7_1d_7_expanded_reach(expanded, prior, backends=("networkx", "scipy", "igraph")):
    assert triage_digest(expanded) == "822dd34476386a8b767034029c4c0ebed1e01f779b65eb1b596f7308c9308ce9"
    assert triage_digest(prior) == "7297ba1bf7665f7b3dbaa0fd20507d8ab92a30cab2cccfc1312f7eab4ebbb777"
    n = len(expanded["rows"])
    arcs = p7_1d_5_arcs(expanded["rows"])
    assert n == 1465 and len(arcs) == 3519
    reach = p7_1d_5_reference_reach(n, arcs)
    for backend in backends:
        assert p7_1d_5_native_reach(backend, n, arcs) == reach
    assert len(prior) == len(reach)
    for old, new in zip(prior, reach):
        assert old[0] == new[0]
        assert set(old[1]) <= set(new[1]) and set(old[2]) <= set(new[2])
    pairs = {(i, j) for i, out, _ in reach for j in out}
    assert pairs == {(j, i) for i, _, inc in reach for j in inc}
    assert len(pairs) == 35360 and set(arcs) <= pairs
    assert p7_1d_4_partition_canonical({tuple(sorted([i] + sorted(set(out) & set(inc))))
                                        for i, out, inc in reach}) == expanded["strong"]
    assert sum(bool(out) for _, out, _ in reach) == 1044
    assert sum(bool(inc) for _, _, inc in reach) == 587
    assert max(len(out) for _, out, _ in reach) == 115
    assert max(len(inc) for _, _, inc in reach) == 591
    assert triage_digest(reach) == "cecf592b4a107a71a42bea569352766d12aa2725cab5a28c347b023c8be95019"
    raw = json.dumps(reach, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    summary = {"schema": "ae46/p7.1d.7/expanded-reachability/v1",
               "graph_sha256": triage_digest(expanded), "prior_reach_sha256": triage_digest(prior),
               "vertices": n, "arcs": len(arcs), "reachable_pairs": len(pairs),
               "additional_reachable_pairs": len(pairs) - sum(len(r[1]) for r in prior),
               "non_direct_reachable_pairs": len(pairs - set(arcs)),
               "nonempty_forward": 1044, "nonempty_reverse": 587,
               "max_forward": 115, "max_reverse": 591, "reach_sha256": triage_digest(reach),
               "native_exact_reachability_parity": list(backends),
               "runtime_import_resolution_proven": False}
    return summary, json.dumps(envelope, sort_keys=True, separators=(",", ":"))


def test_p7_1d_7_context_capture_and_scope_order():
    source = """import os, sys
if flag:
    import a
else:
    import b
def f():
    try:
        from pkg import c
    except ImportError:
        import d
    class C:
        import e
        def m(self):
            import z
"""
    captures, contexts = [], []
    boundary = p7_1d_boundary_row("a.py", "a" * 40, source, 0,
                                  all_import_rows=captures, import_context_rows=contexts)
    assert boundary[2] == 8
    assert [x[:2] for x in contexts[0][2]] == [[x[1], x[2]] for x in captures[0][2]]
    chains = [r[2] for r in contexts[0][2]]
    assert chains[:2] == [[], []]
    assert chains[2] == [["If", "body", 2]] and chains[3] == [["If", "orelse", 2]]
    assert chains[4] == [["FunctionDef", "body", 6], ["Try", "body", 7]]
    assert chains[5][-2:] == [["Try", "handlers", 7], ["ExceptHandler", "body", 9]]
    assert p7_1d_7_context_role(chains[6]) == "class_body:no_listed_control"
    assert p7_1d_7_context_role(chains[7]) == "function_local:no_listed_control"


def test_p7_1d_7_context_capture_preserves_all_existing_boundary_evidence():
    source = "if flag:\n    from graph_engine import model\nimport os\n"
    old = p7_1d_boundary_row("a.py", "b" * 40, source, 0)
    contexts = []
    new = p7_1d_boundary_row("a.py", "b" * 40, source, 0, import_context_rows=contexts)
    assert old == new
    assert len(contexts[0][2]) == 2
    assert p7_1d_7_context_role(contexts[0][2][0][2]) == "module_body:nested_control"
    assert p7_1d_7_context_role(contexts[0][2][1][2]) == "module_body:no_listed_control"



# P7.1d.8: nested lexical projections, not runtime/import-time execution graphs.
def p7_1d_8_tier_counters(full, contexts):
    assert [r[:2] for r in full] == [r[:2] for r in contexts]
    index = {r[0]: i for i, r in enumerate(full)}
    assert len(index) == len(full)
    direct, no_function, all_arcs = Counter(), Counter(), Counter()
    for i, (row, context) in enumerate(zip(full, contexts)):
        assert len(row[2]) == len(context[2])
        for (record, role), (span, ordinal, chain) in zip(row[2], context[2]):
            assert [record[1], record[2]] == [span, ordinal]
            category, exact, base = role
            targets = exact if category in {"direct_module_path_candidate", "from_item_module_path_candidate"} else (
                base if category in {"from_member_of_module_path_candidate", "star_from_module_path_candidate"} else [])
            if len(targets) != 1:
                continue
            arc = (i, index[targets[0]])
            all_arcs[arc] += 1
            if not any(item[0] in {"FunctionDef", "AsyncFunctionDef"} for item in chain):
                no_function[arc] += 1
                if not chain:
                    direct[arc] += 1
    assert all(value <= no_function[arc] for arc, value in direct.items())
    assert all(value <= all_arcs[arc] for arc, value in no_function.items())
    return direct, no_function, all_arcs


def p7_1d_8_tier_payload(n, counter, backends):
    arcs = sorted(counter)
    assert all(0 <= i < n and 0 <= j < n and counter[i, j] > 0 for i, j in arcs)
    strong, weak = p7_1d_4_reference_partitions(n, arcs)
    reach = p7_1d_5_reference_reach(n, arcs)
    for backend in backends:
        assert p7_1d_4_native_partitions(backend, n, arcs) == (strong, weak)
        assert p7_1d_5_native_reach(backend, n, arcs) == reach
    pairs = {(i, j) for i, out, _ in reach for j in out}
    assert pairs == {(j, i) for i, _, inc in reach for j in inc}
    assert {(i, j) for i,j in arcs if i != j} <= pairs
    assert p7_1d_4_partition_canonical({tuple(sorted([i] + sorted(set(out) & set(inc))))
                                        for i, out, inc in reach}) == strong
    loops = {i for i, j in arcs if i == j}
    cyclic = [group for group in strong if len(group) > 1 or group[0] in loops]
    payload = {"arcs": [[i,j,counter[i,j]] for i,j in arcs], "strong": strong,
               "weak": weak, "reach": reach}
    summary = {"vertices": n, "occurrences": sum(counter.values()), "arcs": len(arcs),
               "isolated_vertices": n - len({i for arc in arcs for i in arc}),
               "strong_components": len(strong), "weak_components": len(weak),
               "cyclic_components": len(cyclic), "cyclic_vertices": sum(map(len, cyclic)),
               "reachable_pairs": len(pairs), "sha256": triage_digest(payload)}
    return summary, payload


def p7_1d_8_require_nested_reach(old, new):
    assert len(old) == len(new)
    for a,b in zip(old,new):
        assert a[0] == b[0]
        assert set(a[1]) <= set(b[1]) and set(a[2]) <= set(b[2])


def p7_1d_8_context_graph_evidence(full, contexts, expanded, expanded_reach,
                                    backends=("networkx", "scipy", "igraph")):
    assert triage_digest(full) == "74801a943bcb256960bdd60acea1f675a0fe94ec1c2a5b385d99160ad932395a"
    assert triage_digest(contexts) == "474b27bd572a066f16f17078fbb45ee8f87c6b2ba430b8cb34b6bae0013ec4b4"
    assert triage_digest(expanded) == "822dd34476386a8b767034029c4c0ebed1e01f779b65eb1b596f7308c9308ce9"
    assert triage_digest(expanded_reach) == "cecf592b4a107a71a42bea569352766d12aa2725cab5a28c347b023c8be95019"
    n = len(full)
    assert n == 1465
    direct, no_function, all_arcs = p7_1d_8_tier_counters(full, contexts)
    assert dict(all_arcs) == {(i,j): count for i,row in enumerate(expanded["rows"]) for j,count in row[2]}
    assert sum(all_arcs.values()) == 7493
    d_summary, d_payload = p7_1d_8_tier_payload(n,direct,backends)
    f_summary, f_payload = p7_1d_8_tier_payload(n,no_function,backends)
    assert d_summary["sha256"] == "152dfefa53b91cd9f424d7e25c89c67bb500e70f91002805538179feb8abefd0"
    assert f_summary["sha256"] == "b43e3599a0256a138122235f462a4e5ffa5fd21bba36c60e414821739a8cb32c"
    p7_1d_8_require_nested_reach(d_payload["reach"], f_payload["reach"])
    p7_1d_8_require_nested_reach(f_payload["reach"], expanded_reach)
    for old, new in ((d_payload,f_payload), (f_payload,expanded)):
        for mode in ("strong","weak"):
            membership = {i:k for k,group in enumerate(new[mode]) for i in group}
            assert all(len({membership[i] for i in group}) == 1 for group in old[mode])
    assert [d_summary[k] for k in ("occurrences","arcs","strong_components","weak_components","cyclic_components",
                                   "reachable_pairs","isolated_vertices")] == [7014,3299,1465,306,0,24747,262]
    assert [f_summary[k] for k in ("occurrences","arcs","strong_components","weak_components","cyclic_components",
                                   "reachable_pairs","isolated_vertices")] == [7020,3305,1465,305,0,24766,262]
    # The full cyclic SCCs are preserved only in the all-context graph.
    assert sum(len(c)>1 for c in expanded["strong"]) == 4
    assert sum(len(c) for c in expanded["strong"] if len(c)>1) == 13
    envelopes=[]
    for payload in (d_payload,f_payload):
        raw=json.dumps(payload,ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        envelopes.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    summary={"schema":"ae46/p7.1d.8/context-projected-candidate-graphs/v1",
             "import_sha256":triage_digest(full),"context_sha256":triage_digest(contexts),
             "expanded_graph_sha256":triage_digest(expanded),
             "module_direct":d_summary,"no_function_ancestor":f_summary,
             "all_contexts":{"vertices":n,"occurrences":7493,"arcs":3519,
                             "strong_components":1456,"weak_components":287,"cyclic_components":4,
                             "cyclic_vertices":13,"reachable_pairs":35360,"isolated_vertices":246},
             "additional_function_enclosed_occurrences":sum(all_arcs.values())-sum(no_function.values()),
             "function_only_distinct_arcs":len(set(all_arcs)-set(no_function)),
             "native_exact_partition_and_reach_parity":list(backends),
             "runtime_activation_proven":False}
    return summary, envelopes


def test_p7_1d_8_context_tiers_keep_mixed_arcs_and_nested_classes():
    def row(ordinal, chain):
        r=["import",["Import",1,0,1,8],ordinal,"b",None,"absolute_spelling","other",[0,None,"b"]]
        return [r,["direct_module_path_candidate",["b.py"],[]]], [r[1],ordinal,chain]
    pairs = [row(0,[]),row(1,[["If","body",1]]),
             row(2,[["FunctionDef","body",1],["ClassDef","body",2]]),
             row(3,[["ClassDef","body",1]])]
    full=[["a.py","a"*40,[p[0] for p in pairs]],["b.py","b"*40,[]]]
    contexts=[["a.py","a"*40,[p[1] for p in pairs]],["b.py","b"*40,[]]]
    direct,no_function,all_arcs=p7_1d_8_tier_counters(full,contexts)
    assert direct=={(0,1):1} and no_function=={(0,1):3} and all_arcs=={(0,1):4}


def test_p7_1d_8_context_tier_cycle_and_reachability_control():
    old, a = p7_1d_8_tier_payload(4, Counter({(0,1):2,(1,2):1}), ())
    new, b = p7_1d_8_tier_payload(4, Counter({(0,1):2,(1,2):1,(2,0):1}), ())
    assert old["cyclic_components"]==0 and old["reachable_pairs"]==3
    assert new["cyclic_components"]==1 and new["cyclic_vertices"]==3 and new["reachable_pairs"]==6
    p7_1d_8_require_nested_reach(a["reach"],b["reach"])
    p7_1c_expect_rejection(AssertionError,lambda:p7_1d_8_require_nested_reach(b["reach"],a["reach"]))


# P7.1d.9: exact lexical-edge counterfactuals, not runtime activation.
def p7_1d_9_search(adj, start, skip):
    seen = {start}
    todo = [start]
    while todo:
        i = todo.pop()
        for j in adj[i]:
            if (i, j) != skip and j not in seen:
                seen.add(j)
                todo.append(j)
    seen.remove(start)
    return seen


def p7_1d_9_edge_sensitivity(n, base, full_arcs, base_reach, full_reach):
    assert set(base) <= set(full_arcs)
    p7_1d_8_require_nested_reach(base_reach, full_reach)
    forward = [set(row[1]) for row in full_reach]
    backward = [set(row[2]) for row in full_reach]
    assert [r[0] for r in full_reach] == list(range(n))
    assert [(i, sorted(forward[i]), sorted(backward[i])) for i in range(n)] == [
        (r[0], r[1], r[2]) for r in full_reach]
    adj = [set() for _ in range(n)]
    rev = [set() for _ in range(n)]
    for i, j in full_arcs:
        adj[i].add(j)
        rev[j].add(i)
    delta = [[i, sorted(forward[i] - set(base_reach[i][1])),
                 sorted(backward[i] - set(base_reach[i][2]))] for i in range(n)]
    added = {(i, j) for i, out, _ in delta for j in out}
    assert added == {(j, i) for i, _, inc in delta for j in inc}
    critical_union = set()
    rows = []
    for u, v in sorted(set(full_arcs) - set(base)):
        # Only vertices reaching u can lose a path crossing u->v.
        lost = {(i, j) for i in backward[u] | {u}
                for j in forward[i] - p7_1d_9_search(adj, i, (u, v))}
        reverse_lost = {(i, j) for j in forward[v] | {v}
                        for i in backward[j] - p7_1d_9_search(rev, j, (v, u))}
        assert lost == reverse_lost and lost <= added
        critical_union.update(lost)
        # Removal cannot merge SCCs; only the SCC containing a cyclic arc can split.
        cyclic = u == v or u in forward[v]
        affected = sorted({u} | (forward[u] & backward[u])) if cyclic else []
        fragments = p7_1d_4_partition_canonical({
            tuple(i for i in affected if i == x or
                  (i, x) not in lost and (x, i) not in lost)
            for x in affected})
        assert sum(map(len, fragments)) == len(affected)
        rows.append([u, v, sorted([list(pair) for pair in lost]), affected, fragments])
    return {"reach_delta": delta, "edge_removals": rows,
            "singly_sensitive_pairs": sorted([list(pair) for pair in critical_union])}



def p7_1d_9_native_removal_parity(n, total, full_reach, removals):
    # Sparse shortest-path queries on all affected source candidates, not a dense
    # all-pairs rerun for every deletion. The other sources cannot reach the edge.
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import shortest_path
    for u,v,expected,_,_ in removals:
        arcs = sorted(set(total) - {(u,v)})
        graph = csr_matrix(([1]*len(arcs), ([i for i,_ in arcs], [j for _,j in arcs])),
                           shape=(n,n))
        sources = sorted(set(full_reach[u][2]) | {u})
        distances = shortest_path(graph, method="D", directed=True, unweighted=True, indices=sources)
        lost = []
        for i, d in zip(sources, distances):
            after = set(np.flatnonzero(np.isfinite(d)).tolist()) - {i}
            before = set(full_reach[i][1])
            assert after <= before
            lost.extend([i,j] for j in sorted(before-after))
        assert lost == expected

def p7_1d_9_function_witnesses(full, contexts):
    assert [r[:2] for r in full] == [r[:2] for r in contexts]
    index = {r[0]: i for i, r in enumerate(full)}
    rows = []
    for i, (row, ctx) in enumerate(zip(full, contexts)):
        assert len(row[2]) == len(ctx[2])
        for (record, role), (span, ordinal, chain) in zip(row[2], ctx[2]):
            assert [record[1], record[2]] == [span, ordinal]
            category, exact, base = role
            targets = exact if category in {"direct_module_path_candidate", "from_item_module_path_candidate"} else (
                base if category in {"from_member_of_module_path_candidate", "star_from_module_path_candidate"} else [])
            if len(targets) == 1 and any(c[0] in {"FunctionDef", "AsyncFunctionDef"} for c in chain):
                rows.append([i, index[targets[0]], record, role, chain])
    return rows


def p7_1d_9_evidence(full, contexts, expanded, expanded_reach, no_function_payload):
    assert triage_digest(no_function_payload) == "b43e3599a0256a138122235f462a4e5ffa5fd21bba36c60e414821739a8cb32c"
    assert triage_digest(expanded_reach) == "cecf592b4a107a71a42bea569352766d12aa2725cab5a28c347b023c8be95019"
    _, base, total = p7_1d_8_tier_counters(full, contexts)
    assert dict(base) == {(i,j): count for i,j,count in no_function_payload["arcs"]}
    assert dict(total) == {(i,j): count for i,row in enumerate(expanded["rows"]) for j,count in row[2]}
    witnesses = p7_1d_9_function_witnesses(full, contexts)
    assert Counter((r[0], r[1]) for r in witnesses) == total - base
    sensitivity = p7_1d_9_edge_sensitivity(len(full), base, total,
                                           no_function_payload["reach"], expanded_reach)
    removals = sensitivity["edge_removals"]
    p7_1d_9_native_removal_parity(len(full), total, expanded_reach, removals)
    delta = sensitivity["reach_delta"]
    assert len(removals) == 214 and len(witnesses) == 473
    assert sum(len(row[1]) for row in delta) == 10594
    payload = {"function_occurrences": witnesses, **sensitivity}
    summary = {"schema": "ae46/p7.1d.9/function-edge-sensitivity/v1",
               "vertices": len(full), "function_occurrences": len(witnesses),
               "function_occurrence_arcs": len(total - base),
               "mixed_context_arcs": len(set(total - base) & set(base)),
               "function_only_arcs": len(removals),
               "function_only_source_files": len({r[0] for r in removals}),
               "function_only_target_files": len({r[1] for r in removals}),
               "additional_pairs": sum(len(r[1]) for r in delta),
               "forward_changed_files": sum(bool(r[1]) for r in delta),
               "reverse_changed_files": sum(bool(r[2]) for r in delta),
               "edges_with_single_removal_loss": sum(bool(r[2]) for r in removals),
               "edges_without_single_removal_loss": sum(not r[2] for r in removals),
               "cycle_member_edges": sum(bool(r[3]) for r in removals),
               "scc_splitting_edges": sum(len(r[4]) > 1 for r in removals),
               "singly_sensitive_pairs": len(sensitivity["singly_sensitive_pairs"]),
               "max_single_removal_loss": max(map(lambda r:len(r[2]),removals)),
               "native_exact_removal_parity": "scipy",
               "payload_sha256": triage_digest(payload), "runtime_activation_proven": False}
    assert summary["payload_sha256"] == "ca979495b0a0046e640a4052f684c1a10bcd53240be638c8c4c92e0ebe30dea8"
    raw = json.dumps(payload,ensure_ascii=True,separators=(",",":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    return summary, json.dumps(envelope,sort_keys=True,separators=(",",":"))


def test_p7_1d_9_redundant_and_essential_function_edges():
    # 0->2 is redundant; 2->3 creates unique reachability for three sources.
    base = [(0,1),(1,2)]
    total = base + [(0,2),(2,3)]
    p = p7_1d_9_edge_sensitivity(4,base,total,p7_1d_5_reference_reach(4,base),
                                  p7_1d_5_reference_reach(4,total))
    assert p["edge_removals"] == [[0,2,[],[],[]],[2,3,[[0,3],[1,3],[2,3]],[],[]]]
    assert p["singly_sensitive_pairs"] == [[0,3],[1,3],[2,3]]


def test_p7_1d_9_cycle_removal_fragments_and_dual_path():
    base = [(0,1),(1,2)]
    total = base + [(2,0),(0,2)]
    p = p7_1d_9_edge_sensitivity(4,base,total,p7_1d_5_reference_reach(4,base),
                                  p7_1d_5_reference_reach(4,total))
    assert p["edge_removals"] == [[0,2,[],[0,1,2],[[0,1,2]]],
                                 [2,0,[[1,0],[2,0],[2,1]],[0,1,2],[[0],[1],[2]]]]


# P7.1d.10: exhaustive minimal two-arc cuts, plus the cycle-only subset lattice.
def p7_1d_10_tree(adj, source, skip):
    parents = {source: None}
    todo = [source]
    for i in todo:
        for j in adj[i]:
            if (i,j) not in skip and j not in parents:
                parents[j] = i
                todo.append(j)
    return parents


def p7_1d_10_path_ids(parents, target, edge_ids):
    result = []
    while parents[target] is not None:
        prev = parents[target]
        if (prev,target) in edge_ids:
            result.append(edge_ids[prev,target])
        target = prev
    return result


def p7_1d_10_minimal_double_cuts(adj, edges, queries, single):
    # For every two-edge minimal cut one edge is on the first witnessed path;
    # after its removal the other must occur on an alternative witnessed path.
    edge_ids = {edge:i for i,edge in enumerate(edges)}
    cuts = {}
    evaluated = 0
    for source, targets in sorted(queries.items()):
        tree = p7_1d_10_tree(adj, source, set())
        first = {}
        for target in targets:
            for e in p7_1d_10_path_ids(tree,target,edge_ids):
                if (source,target) not in single[e]:
                    first.setdefault(e,[]).append(target)
        candidates = {}
        for e, ts in sorted(first.items()):
            alt = p7_1d_10_tree(adj,source,{edges[e]})
            for target in ts:
                assert target in alt
                for f in p7_1d_10_path_ids(alt,target,edge_ids):
                    assert f != e
                    if (source,target) not in single[f]:
                        candidates.setdefault(tuple(sorted((e,f))),set()).add(target)
        for (e,f), ts in sorted(candidates.items()):
            after = p7_1d_10_tree(adj,source,{edges[e],edges[f]})
            evaluated += 1
            for target in sorted(ts - after.keys()):
                cuts.setdefault((e,f),set()).add((source,target))
    return cuts,evaluated


def p7_1d_10_joint_payload(n, arcs, prior):
    rows = prior["edge_removals"]
    edges = [(r[0],r[1]) for r in rows]
    single = [set(map(tuple,r[2])) for r in rows]
    assert len(set(edges)) == len(edges) and set(edges) <= set(arcs)
    adj, rev = [[] for _ in range(n)], [[] for _ in range(n)]
    for i,j in sorted(arcs):
        adj[i].append(j)
        rev[j].append(i)
    delta = prior["reach_delta"]
    forward = {i:out for i,out,_ in delta if out}
    backward = {i:inc for i,_,inc in delta if inc}
    cuts, work = p7_1d_10_minimal_double_cuts(adj,edges,forward,single)
    reverse_cuts, reverse_work = p7_1d_10_minimal_double_cuts(
        rev,[(j,i) for i,j in edges],backward,[{(j,i) for i,j in s} for s in single])
    assert cuts == {k:{(j,i) for i,j in v} for k,v in reverse_cuts.items()}
    added = {(i,j) for i,out in forward.items() for j in out}
    union = set().union(*single)
    pairs = []
    for e in range(len(edges)):
        for f in range(e+1,len(edges)):
            extra = cuts.get((e,f),set())
            assert extra <= added and not extra & (single[e] | single[f])
            pairs.append([e,f,len(single[e] | single[f]) + len(extra),
                          sorted(map(list,extra))])
    newly_sensitive = set().union(*cuts.values()) - union if cuts else set()
    return {"pairs":pairs,"newly_sensitive":sorted(map(list,newly_sensitive)),
            "forward_work":work,"reverse_work":reverse_work}


def p7_1d_10_cycle_lattice(arcs, prior, backends):
    from itertools import combinations
    rows = prior["edge_removals"]
    ids = [i for i,r in enumerate(rows) if r[3]]
    vertices = sorted({v for i in ids for v in rows[i][3]})
    index = {v:i for i,v in enumerate(vertices)}
    internal = {(index[i],index[j]) for i,j in arcs if i in index and j in index}
    translated = {i:(index[rows[i][0]], index[rows[i][1]]) for i in ids}
    results, minimal = [], []
    for k in range(len(ids)+1):
        for subset in combinations(ids,k):
            remaining = sorted(internal - {translated[i] for i in subset})
            strong, weak = p7_1d_4_reference_partitions(len(vertices),remaining)
            for backend in backends:
                assert p7_1d_4_native_partitions(backend,len(vertices),remaining) == (strong,weak)
            loops = {i for i,j in remaining if i == j}
            cyclic = [[vertices[i] for i in c] for c in strong if len(c)>1 or c[0] in loops]
            results.append([list(subset),cyclic])
            if not cyclic and not any(set(x) <= set(subset) for x in minimal):
                minimal.append(list(subset))
    return {"cycle_edge_ids":ids,"vertices":vertices,"subsets":results,"minimal_acyclic":minimal}



def p7_1d_10_native_joint_controls(n, arcs, prior, full_reach, joint, cycle):
    from itertools import combinations
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import shortest_path
    rows = prior["edge_removals"]
    pairs = joint["pairs"]
    by_id = {(r[0],r[1]):r for r in pairs}
    selected = {(r[0],r[1]) for r in pairs if r[3]}
    selected.update(combinations(cycle["cycle_edge_ids"],2))
    selected.add(tuple(max(pairs,key=lambda r:r[2])[:2]))
    selected.add(tuple(next(r for r in pairs if not r[2])[:2]))
    selected.add(tuple(next(r for r in pairs if r[2] and not r[3])[:2]))
    for e,f in sorted(selected):
        u,v = rows[e][:2]
        x,y = rows[f][:2]
        remaining = sorted(set(arcs)-{(u,v),(x,y)})
        graph = csr_matrix(([1]*len(remaining),([i for i,_ in remaining],[j for _,j in remaining])),
                           shape=(n,n))
        sources = sorted({u,x} | set(full_reach[u][2]) | set(full_reach[x][2]))
        distances = shortest_path(graph,method="D",directed=True,unweighted=True,indices=sources)
        observed = set()
        for i,d in zip(sources,distances):
            after = set(np.flatnonzero(np.isfinite(d)).tolist()) - {i}
            before = set(full_reach[i][1])
            assert after <= before
            observed.update((i,j) for j in before-after)
        expected = set(map(tuple,rows[e][2])) | set(map(tuple,rows[f][2])) | set(map(tuple,by_id[e,f][3]))
        assert observed == expected and len(observed) == by_id[e,f][2]
    return len(selected)

def p7_1d_10_evidence(expanded, prior, full_reach, backends=("networkx","scipy","igraph")):
    assert triage_digest(prior) == "ca979495b0a0046e640a4052f684c1a10bcd53240be638c8c4c92e0ebe30dea8"
    assert triage_digest(expanded) == "822dd34476386a8b767034029c4c0ebed1e01f779b65eb1b596f7308c9308ce9"
    assert triage_digest(full_reach) == "cecf592b4a107a71a42bea569352766d12aa2725cab5a28c347b023c8be95019"
    n = len(expanded["rows"])
    arcs = [(i,j) for i,row in enumerate(expanded["rows"]) for j,_ in row[2]]
    joint = p7_1d_10_joint_payload(n,arcs,prior)
    cycle = p7_1d_10_cycle_lattice(arcs,prior,backends)
    native_count = p7_1d_10_native_joint_controls(n,arcs,prior,full_reach,joint,cycle)
    payload = {"joint":joint,"cycle":cycle}
    pairs = joint["pairs"]
    assert n == 1465 and len(pairs) == 22791 and len(cycle["subsets"]) == 128
    summary = {"schema":"ae46/p7.1d.10/joint-function-edge-sensitivity/v1",
               "vertices":n,"edge_pairs":len(pairs),
               "pairs_with_joint_loss":sum(r[2]>0 for r in pairs),
               "pairs_with_emergent_loss":sum(bool(r[3]) for r in pairs),
               "max_joint_loss":max(r[2] for r in pairs),
               "max_emergent_loss":max(len(r[3]) for r in pairs),
               "newly_sensitive_pairs":len(joint["newly_sensitive"]),
               "forward_work":joint["forward_work"],"reverse_work":joint["reverse_work"],
               "cycle_subsets":len(cycle["subsets"]),
               "acyclic_subsets":sum(not r[1] for r in cycle["subsets"]),
               "minimal_acyclic_subsets":len(cycle["minimal_acyclic"]),
               "minimum_acyclic_size":min(map(len,cycle["minimal_acyclic"])),
               "native_exact_cycle_partition_parity":list(backends),
               "native_scipy_joint_controls":native_count,
               "payload_sha256":triage_digest(payload),"runtime_activation_proven":False}
    assert summary["payload_sha256"] == "446b835143d4e764451bdc6637e07c206d866e6d4804d4b33e9b1af5222a4572"
    raw = json.dumps(payload,ensure_ascii=True,separators=(",",":")).encode("ascii")
    envelope = encode_mutation_transport(raw)
    assert decode_mutation_transport(envelope) == raw
    return summary,json.dumps(envelope,sort_keys=True,separators=(",",":"))


def test_p7_1d_10_parallel_paths_joint_loss():
    arcs = [(0,1),(1,3),(0,2),(2,3)]
    base = [(1,3),(2,3)]
    delta = p7_1d_9_edge_sensitivity(4,base,arcs,p7_1d_5_reference_reach(4,base),
                                      p7_1d_5_reference_reach(4,arcs))
    p = p7_1d_10_joint_payload(4,arcs,delta)
    assert p["pairs"] == [[0,1,3,[[0,3]]]]
    assert p["newly_sensitive"] == [[0,3]]


def test_p7_1d_10_cycle_lattice_requires_joint_breaks():
    arcs = [(0,1),(1,0),(1,2),(2,1)]
    base = [(0,1),(1,2)]
    prior = p7_1d_9_edge_sensitivity(3,base,arcs,p7_1d_5_reference_reach(3,base),
                                      p7_1d_5_reference_reach(3,arcs))
    p = p7_1d_10_cycle_lattice(arcs,prior,())
    assert len(p["subsets"]) == 4 and p["minimal_acyclic"] == [[0,1]]


def test_p7_1d_10_all_pairs_match_brute_force_with_three_alternatives():
    from itertools import combinations
    base = [(1,4),(2,4),(3,4)]
    arcs = base + [(0,1),(0,2),(0,3),(4,5)]
    prior = p7_1d_9_edge_sensitivity(6,base,arcs,p7_1d_5_reference_reach(6,base),
                                      p7_1d_5_reference_reach(6,arcs))
    joint = p7_1d_10_joint_payload(6,arcs,prior)
    rows = prior["edge_removals"]
    before = {(i,j) for i,out,_ in p7_1d_5_reference_reach(6,arcs) for j in out}
    expected = []
    for e,f in combinations(range(len(rows)),2):
        remaining = set(arcs)-{tuple(rows[e][:2]),tuple(rows[f][:2])}
        after = {(i,j) for i,out,_ in p7_1d_5_reference_reach(6,remaining) for j in out}
        loss = before-after
        extra = loss-(set(map(tuple,rows[e][2])) | set(map(tuple,rows[f][2])))
        expected.append([e,f,len(loss),sorted(map(list,extra))])
    assert joint["pairs"] == expected
    assert [0,4] not in joint["newly_sensitive"]


# P7.1d.11: syntactic call/definition census, not Python name binding or execution.
def p7_1d_11_call_context(node, parents):
    owner = None
    class_body = False
    headers = []
    generator = False
    controlled = False
    while node in parents:
        parent, field = parents[node]
        kind = type(parent).__name__
        if isinstance(parent, (ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda)):
            if field == "body":
                if owner is None:
                    owner = [kind,parent.lineno,getattr(parent,"name",None)]
            else:
                headers.append([kind,parent.lineno,field])
        elif isinstance(parent,ast.ClassDef):
            if field == "body":
                class_body = True
            else:
                headers.append([kind,parent.lineno,field])
        if isinstance(parent,ast.GeneratorExp):
            generator = True
        if kind in P7_1D_7_CONTROL:
            controlled = True
        node = parent
    region = ("lambda_body" if owner and owner[0]=="Lambda" else "function_body" if owner else
              "class_body_no_callable_body" if class_body else "module_or_definition_expression")
    return [region,owner,headers,generator,controlled]


def p7_1d_11_definition(node, parents):
    lineage = []
    cursor = node
    while cursor in parents:
        parent, field = parents[cursor]
        if isinstance(parent,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            lineage.append([type(parent).__name__,parent.lineno,parent.name,field])
        cursor = parent
    return [alias_span(node),node.name,list(reversed(lineage))]


def p7_1d_11_call_row(node, parents):
    dotted = p7_1d_dotted(node.func)
    terminal = (dotted.rsplit(".",1)[-1] if dotted else
                node.func.attr if isinstance(node.func,ast.Attribute) else None)
    return [alias_span(node),dotted,terminal,p7_1d_11_call_context(node,parents)]


def p7_1d_11_alias_candidates(full,direct_definitions,file_index):
    aliases = []
    for row in full:
        local = {}
        for record,role in row[2]:
            category,exact,base = role
            if (category=="from_member_of_module_path_candidate" and len(base)==1 and
                    record[4] and record[4]!=record[-1][2]):
                matches = direct_definitions.get((file_index[base[0]],record[-1][2]),[])
                if matches:
                    local.setdefault(record[4],[]).append([record[1],record[2],matches])
        aliases.append(local)
    return aliases


def p7_1d_11_source_evidence(full, source_rows, sensitivity):
    assert [r[:2] for r in full] == [r[:2] for r in source_rows]
    assert triage_digest(sensitivity) == "ca979495b0a0046e640a4052f684c1a10bcd53240be638c8c4c92e0ebe30dea8"
    owners, occurrence_owners = {}, []
    definitions_by_name = Counter()
    definitions = []
    for path,blob,defs,calls in source_rows:
        index = {(d[0][0],d[0][1]):d for d in defs}
        assert len(index) == len(defs)
        definitions.append(index)
        definitions_by_name.update(d[1] for d in defs)
    for i,j,record,role,chain in sensitivity["function_occurrences"]:
        scopes = [c for c in chain if c[0] in {"FunctionDef","AsyncFunctionDef"}]
        assert scopes and all(c[1]=="body" for c in scopes)
        scope = scopes[-1]
        key = (i,scope[0],scope[2])
        d = definitions[i][key[1:]]
        assert d[0][1] <= record[1][1] <= d[0][3]
        owners[key] = d
        occurrence_owners.append([i,j,record[1],record[2],list(key)])
    ids = {key:k for k,key in enumerate(sorted(owners))}
    owner_rows = [[*key,owners[key]] for key in sorted(owners)]
    occurrence_rows = [[*r[:4],ids[tuple(r[4])]] for r in occurrence_owners]
    names = {d[1] for d in owners.values()}
    assert len(owners)==278 and len(names)==269
    assert triage_digest([owner_rows,occurrence_rows]) == "cb254662bf8b382bf2a23f58d6dd5f56d0e107008306f8a3b6374cd61f8e9b18"
    name_index = {name:[k for k,r in enumerate(owner_rows) if r[3][1]==name] for name in sorted(names)}
    # Aliased from-imports are file-scoped spelling candidates only, not binding proof.
    file_index = {r[0]:i for i,r in enumerate(full)}
    direct_definitions = {}
    for key,k in ids.items():
        d = owners[key]
        if not d[2]:
            direct_definitions.setdefault((key[0],d[1]),[]).append(k)
    aliases = p7_1d_11_alias_candidates(full,direct_definitions,file_index)
    counts, matched, ledger = Counter(), Counter(), []
    for i,(path,blob,defs,calls) in enumerate(source_rows):
        assert len({tuple(c[0]) for c in calls})==len(calls)
        regions = Counter(c[3][0] for c in calls)
        counts.update(regions)
        candidates = []
        for c in calls:
            direct = c[2] in names
            alias = c[1] in aliases[i]  # bare name only; dotted access not assumed equivalent
            if direct or alias:
                candidates.append([c,int(direct),int(alias)])
                matched[c[3][0]] += 1
        ledger.append([path,blob,len(defs),triage_digest(defs),len(calls),
                       dict(sorted(regions.items())),triage_digest(calls),aliases[i],candidates])
    assert len(occurrence_rows)==473 and len(ledger)==1465
    assert sum(counts.values())==115634
    assert sum(matched.values())==sum(len(r[-1]) for r in ledger)
    owner_payload = {"owners":owner_rows,"occurrences":occurrence_rows,
                     "names":[[name,name_index[name],definitions_by_name[name]]
                              for name in sorted(names)]}
    raw = json.dumps(owner_payload,ensure_ascii=True,separators=(",",":")).encode("ascii")
    env = encode_mutation_transport(raw)
    assert decode_mutation_transport(env)==raw
    shards = []
    recovered = []
    # Fixed 100-file chunks keep even the largest file group bounded.
    for i in range(0,len(ledger),100):
        raw = json.dumps(ledger[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e = encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==ledger and len(shards)==15
    summary = {"schema":"ae46/p7.1d.11/lexical-caller-boundary/v1",
               "vertices":len(ledger),"all_calls":sum(counts.values()),
               "all_definitions":sum(r[2] for r in ledger),"call_regions":dict(counts),
               "import_owner_definitions":len(owners),"owner_names":len(names),
               "function_occurrences":len(occurrence_rows),"candidate_calls":sum(matched.values()),
               "candidate_regions":dict(matched),"candidate_files":sum(bool(r[-1]) for r in ledger),
               "alias_candidate_files":sum(bool(r[-2]) for r in ledger),
               "owner_sha256":triage_digest(owner_payload),"ledger_sha256":triage_digest(ledger),
               "shard_sha256":[json.loads(e)["sha256"] for e in shards],
               "runtime_activation_proven":False,"binding_resolved":False}
    return summary,json.dumps(env,sort_keys=True,separators=(",",":")),shards


def test_p7_1d_11_header_body_and_nested_class_controls():
    source = """@decorate()
def f(x=default()):
    class C(base()):
        x=inside_class()
        def method(self):
            return inside_method()
    return lambda x=lam_default(): lam_body()
outside()
"""
    tree=ast.parse(source)
    parents=p7_1d_7_parent_index(tree)
    rows={r[2]:r[3] for r in (p7_1d_11_call_row(n,parents) for n in ast.walk(tree) if isinstance(n,ast.Call))}
    assert rows["decorate"][0]==rows["default"][0]==rows["outside"][0]=="module_or_definition_expression"
    assert rows["decorate"][2][0][2]=="decorator_list"
    assert rows["default"][2][0][2]=="args"
    assert rows["base"][1]==rows["inside_class"][1]==["FunctionDef",2,"f"]
    assert rows["inside_method"][1]==["FunctionDef",5,"method"]
    assert rows["lam_default"][1]==["FunctionDef",2,"f"]
    assert rows["lam_body"][0]=="lambda_body"


def test_p7_1d_11_definition_identity_and_deferred_expression_controls():
    tree=ast.parse("""class A:
    def f(self):
        return (consume(x) for x in produce())
class B:
    async def f(self):
        return consume(1)
""")
    parents=p7_1d_7_parent_index(tree)
    defs=[p7_1d_11_definition(n,parents) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    assert defs[0][1]==defs[1][1]=="f" and defs[0][2]!=defs[1][2]
    calls=[p7_1d_11_call_row(n,parents) for n in ast.walk(tree) if isinstance(n,ast.Call)]
    assert sum(c[3][3] for c in calls)==2  # generator region, not a claim of deferred execution
    assert {c[3][1][0] for c in calls}=={"FunctionDef","AsyncFunctionDef"}

def test_p7_1d_11_renamed_import_candidate_controls():
    span=["ImportFrom",1,0,1,25]
    def record(alias,role):
        return [["import",span,0,"target.f",alias,"absolute_spelling","other",[0,"target","f"]],role]
    full=[["caller.py","a",[
        record("renamed",["from_member_of_module_path_candidate",[],["target.py"]]),
        record("f",["from_member_of_module_path_candidate",[],["target.py"]]),
        record("ambiguous",["from_member_of_module_path_candidate",[],["target.py","other.py"]])]],
        ["target.py","b",[]],["other.py","c",[]]]
    result=p7_1d_11_alias_candidates(full,{(1,"f"):[0,1]},{r[0]:i for i,r in enumerate(full)})
    assert result==[{"renamed":[[span,0,[0,1]]]}, {}, {}]


# P7.1d.12: path-supported lexical caller routes. No runtime binding conclusion.
def p7_1d_12_import_scope(chain, call_context):
    from_functions = [c for c in chain if c[0] in {"FunctionDef","AsyncFunctionDef"}]
    if from_functions:
        nearest = from_functions[-1]
        # A class body nested inside this function does not bind in that function.
        if any(c[0]=="ClassDef" for c in chain[chain.index(nearest)+1:]):
            return None
        owner = call_context[1]
        return "same_callable_body_hint" if owner and owner[:2]==[nearest[0],nearest[2]] else None
    if any(c[0]=="ClassDef" for c in chain):
        return None
    return "module_scope_hint"


def p7_1d_12_import_routes(full, contexts, owner_payload):
    assert [r[:2] for r in full]==[r[:2] for r in contexts]
    file_index = {r[0]:i for i,r in enumerate(full)}
    direct = {}
    for k,(i,kind,line,d) in enumerate(owner_payload["owners"]):
        if not d[2]:
            direct.setdefault((i,d[1]),[]).append(k)
    output = []
    for row,ctx in zip(full,contexts):
        index = {}
        assert len(row[2])==len(ctx[2])
        for (rec,role),(span,ordinal,chain) in zip(row[2],ctx[2]):
            assert [rec[1],rec[2]]==[span,ordinal]
            cat,exact,base=role
            item=rec[-1][2]
            if cat=="from_member_of_module_path_candidate" and len(base)==1:
                for k in direct.get((file_index[base[0]],item),[]):
                    index.setdefault(rec[4] or item,[]).append([k,"from_member_path",span,ordinal,chain])
            elif cat in {"direct_module_path_candidate","from_item_module_path_candidate"} and len(exact)==1:
                if cat=="direct_module_path_candidate":
                    prefix=rec[4] or item
                else:
                    prefix=rec[4] or item
                # Only one attribute beyond the explicitly imported module spelling:
                # no inference through re-exports, packages or returned objects.
                target=file_index[exact[0]]
                for (i,name),ks in direct.items():
                    if i==target:
                        for k in ks:
                            index.setdefault(prefix+"."+name,[]).append([k,"module_member_path",span,ordinal,chain])
        output.append(index)
    return output


def p7_1d_12_routes(full, contexts, owner_payload, caller_rows):
    assert [r[:2] for r in full]==[r[:2] for r in caller_rows]
    assert triage_digest(owner_payload)=="a5fbffdb1302771942c83f79955604a1749f5adadfc6f7032e087a1af1fa8372"
    assert triage_digest(caller_rows)=="a525067c35f8eee5f181271f38e9b287033908b6192396662b4b65444fe7db65"
    owners=owner_payload["owners"]
    name_ids={name:ids for name,ids,_ in owner_payload["names"]}
    by_file={}
    for k,(i,kind,line,d) in enumerate(owners):
        by_file.setdefault(i,[]).append((k,kind,line,d))
    imports=p7_1d_12_import_routes(full,contexts,owner_payload)
    result=[]
    for i, old in enumerate(caller_rows):
        rows=[]
        for c,direct,alias in old[-1]:
            span,dotted,terminal,context=c
            routes=[]
            if dotted and "." not in dotted:
                for k,kind,line,d in by_file.get(i,[]):
                    if d[1]!=dotted:
                        continue
                    if not d[2]:
                        routes.append([k,"same_file_module_definition",d[0]])
                    elif (d[2][-1][0] in {"FunctionDef","AsyncFunctionDef"} and context[1]
                          and context[1][:2]==d[2][-1][:2] and d[2][-1][3]=="body"):
                        routes.append([k,"same_enclosing_callable_definition",d[0]])
                    if (not d[2] or d[2][-1][0] in {"FunctionDef","AsyncFunctionDef"}) and context[1] and context[1]==[kind,line,d[1]]:
                        routes.append([k,"same_callable_recursion_spelling",d[0]])
            for k,kind,ispan,ordinal,chain in imports[i].get(dotted,[]):
                scope=p7_1d_12_import_scope(chain,context)
                if scope:
                    routes.append([k,kind,ispan,ordinal,scope,ispan[1]<=span[1],chain])
            target_ids=sorted({r[0] for r in routes})
            rows.append([span,dotted,terminal,name_ids.get(terminal,[]),target_ids,routes])
        result.append([*old[:2],rows])
    assert sum(len(r[2]) for r in result)==5601
    return result


def p7_1d_12_receiver_routes(owner_payload, caller_rows, source_rows):
    assert [r[:2] for r in caller_rows]==[r[:2] for r in source_rows]
    methods={}
    for k,(i,kind,line,d) in enumerate(owner_payload["owners"]):
        if d[2] and d[2][-1][0]=="ClassDef" and d[2][-1][3]=="body":
            methods.setdefault((i,tuple(d[2][-1][:3]),d[1]),[]).append(k)
    result=[]
    for i,(old,src) in enumerate(zip(caller_rows,source_rows)):
        defs={(d[0][0],d[0][1]):d for d in src[2]}
        rows=[]
        for c,_,_ in old[-1]:
            span,dotted,terminal,ctx=c
            if not (dotted and dotted.count(".")==1 and dotted.split(".")[0] in {"self","cls"} and ctx[1]):
                continue
            d=defs.get(tuple(ctx[1][:2]))
            if d and d[2] and d[2][-1][0]=="ClassDef" and d[2][-1][3]=="body":
                ids=methods.get((i,tuple(d[2][-1][:3]),terminal),[])
                if ids:
                    rows.append([span,dotted,d[0],d[2][-1],ids])
        result.append([*old[:2],rows])
    return result


def p7_1d_12_source_routes(full,contexts,owner_payload,caller_rows,source_rows,sensitivity):
    core=p7_1d_12_routes(full,contexts,owner_payload,caller_rows)
    receiver=p7_1d_12_receiver_routes(owner_payload,caller_rows,source_rows)
    summary=p7_1d_12_summary(core,receiver)
    assert summary["core_sha256"]=="231f21719dac648a25d483e2fa0268d61e0b27f859cb89b44c026809223db23b"
    assert summary["receiver_sha256"]=="3974910e8ea22d264420a72d0e275596ce8db5d4a49ff955d3da7541647085b9"
    assert triage_digest(sensitivity)=="ca979495b0a0046e640a4052f684c1a10bcd53240be638c8c4c92e0ebe30dea8"
    support=Counter()
    for r,rr in zip(core,receiver):
        extra={tuple(c[0]):c[-1] for c in rr[2]}
        for c in r[2]:
            support.update(set(c[4])|set(extra.get(tuple(c[0]),[])))
    cycle_arcs={(r[0],r[1]) for r in sensitivity["edge_removals"] if r[3]}
    cycle_owners=sorted({r[4] for r in owner_payload["occurrences"] if (r[0],r[1]) in cycle_arcs})
    assert len(support)==61 and len(cycle_owners)==7 and sum(k in support for k in cycle_owners)==4
    summary["owner_support_counts"]=[support[k] for k in range(len(owner_payload["owners"]))]
    summary["supported_owner_count"]=len(support)
    summary["cycle_owner_support"]=[[k,support[k]] for k in cycle_owners]
    summary["supported_files"]=sum(bool(any(c[4] for c in r[2]) or rr[2]) for r,rr in zip(core,receiver))
    assert summary["supported_files"]==80
    assert [r[:2] for r in core]==[r[:2] for r in receiver]
    payload=[[r[0],r[1],r[2],s[2]] for r,s in zip(core,receiver)]
    shards=p7_1d_6_shard_import_rows(payload)
    assert len(shards)==3
    summary["shard_sha256"]=[json.loads(e)["sha256"] for e in shards]
    return summary,shards


def p7_1d_12_summary(core,receiver):
    counts=Counter()
    route_counts=Counter()
    for row,rr in zip(core,receiver):
        extras={tuple(r[0]):r[-1] for r in rr[2]}
        assert len(extras)==len(rr[2])
        for span,dotted,terminal,name_ids,ids,routes in row[2]:
            receiver_ids=extras.get(tuple(span),[])
            targets=set(ids)|set(receiver_ids)
            counts["candidate_calls"]+=1
            counts["path_supported_calls"]+=bool(ids)
            counts["receiver_supported_calls"]+=bool(receiver_ids)
            counts["supported_calls"]+=bool(targets)
            counts["single_supported_identity"]+=len(targets)==1
            counts["multiple_supported_identities"]+=len(targets)>1
            counts["no_supported_identity"]+=not targets
            counts["name_only_multiple_ids"]+=not targets and len(name_ids)>1
            route_counts.update(r[1] for r in routes)
            if receiver_ids:
                route_counts["same_class_receiver_spelling"]+=len(receiver_ids)
    assert counts["candidate_calls"]==5601
    assert counts["supported_calls"]+counts["no_supported_identity"]==5601
    summary={"schema":"ae46/p7.1d.12/path-supported-caller-routes/v1",
             "vertices":len(core),"counts":dict(counts),"routes":dict(route_counts),
             "core_sha256":triage_digest(core),"receiver_sha256":triage_digest(receiver),
             "binding_resolved":False,"runtime_activation_proven":False}
    return summary


def test_p7_1d_12_import_scope_controls():
    span=["Call",10,0,10,5]
    context=["function_body",["FunctionDef",8,"f"],[],False,False]
    assert p7_1d_12_import_scope([],context)=="module_scope_hint"
    assert p7_1d_12_import_scope([["FunctionDef","body",8]],context)=="same_callable_body_hint"
    assert p7_1d_12_import_scope([["FunctionDef","body",7]],context) is None
    assert p7_1d_12_import_scope([["ClassDef","body",3]],context) is None
    assert p7_1d_12_import_scope([["FunctionDef","body",8],["ClassDef","body",9]],context) is None


def test_p7_1d_12_module_path_and_alias_controls():
    d=[["FunctionDef",2,0,3,7],"f",[]]
    owners={"owners":[[1,"FunctionDef",2,d]]}
    def imp(kind,item,alias,role):
        span=[kind,1,0,1,22]
        return [["import",span,0,"pkg.mod",alias,"absolute_spelling","other",[0,None,item]],role]
    a=imp("Import","pkg.mod",None,["direct_module_path_candidate",["pkg/mod.py"],[]])
    b=imp("ImportFrom","f","alias",["from_member_of_module_path_candidate",[],["pkg/mod.py"]])
    full=[["caller.py","a",[a,b]],["pkg/mod.py","b",[]]]
    ctx=[["caller.py","a",[[r[0][1],r[0][2],[]] for r in [a,b]]],["pkg/mod.py","b",[]]]
    routes=p7_1d_12_import_routes(full,ctx,owners)[0]
    assert set(routes)=={"pkg.mod.f","alias"}
    assert routes["pkg.mod.f"][0][:2]==[0,"module_member_path"]
    assert routes["alias"][0][:2]==[0,"from_member_path"]


def test_p7_1d_12_receiver_class_identity_controls():
    lineage=[["ClassDef",1,"A","body"]]
    owner=[0,"FunctionDef",2,[["FunctionDef",2,4,3,12],"target",lineage]]
    c=["Call",6,8,6,21]
    ctx=["function_body",["FunctionDef",5,"caller"],[],False,False]
    old=[["a.py","a",[[[c,"self.target","target",ctx],1,0]]]]
    def caller(classname):
        return [["a.py","a",[[["FunctionDef",5,4,6,21],"caller",[["ClassDef",1,classname,"body"]]]],[]]]
    assert p7_1d_12_receiver_routes({"owners":[owner]},old,caller("A"))[0][2][0][-1]==[0]
    assert not p7_1d_12_receiver_routes({"owners":[owner]},old,caller("B"))[0][2]


# P7.1d.13: conservative binding-event screen. Syntactic regions are not a resolver.
P7_1D_13_NAMES = ["__getattr__","_backend_execution_allowed","_build_graph_service","_case_forged_acceptance_transition","_check_optional_live","_create_traversal_engine","_domain_data","_edge_evidence_id","_fixture","_graph_fingerprint","_intake_inputs","_mock_dossier_layers","_mutation_assessment","_source_executed","_static","_uri","_verified_base_graph","_verified_provider","_verified_view","_verify_contract","_verify_snapshot","analysis_receipt_factory","append","append_trust_configured_approval_issue_git","archive","bind_ae28_interpretation","build_assessment","build_fake_archive","build_report","build_verified_dataset","builtin_unsat_proof_checker_registry","capture","checked_repo","child","classify_call","compare_snapshots","consume_trust_configured_approval_once_git","create_verified","cycle","evaluate","evaluate_trusted_historical_regressions","execute","export_to_directory","extract","from_verified_assurance_cycle","impact","install_verified_graph_snapshot_v2","load_generation","local_zip","main","ownership_probes","paired","phase_child","phase_write","prepare_c3_execution","records_snapshot","render_document","render_document_model","resolve_view","run","run_experiment","setUp","test_actual_production_source","test_ae02_verified_impact_links_sealed_source_generations","test_ae02_verified_impact_rejects_outside_changed_scope","test_ae29_protected_paths_are_intrinsically_excluded","test_attested_graph_rejects_modified_edges","test_backend_registry_marks_all_adapters_as_semantic_query_capable","test_base_snapshot_receipt_rebinding_is_rejected","test_both_consumers_bind_and_call_neutral_leaf","test_builtin_adapter_registry_does_not_implicitly_activate_solver","test_candidate_action_count_cannot_exceed_composition_depth","test_check_observed_execution_before_publication","test_citation_blocks_resolve_against_explicit_reference_keys","test_citations_can_resolve_sources_beyond_legacy_25_reference_boundary","test_cli_canonical_file_replay","test_cli_diff_and_verify_round_trip","test_cli_module_source_parses","test_cli_reject_duplicate_json_keys","test_cli_reject_symlinks","test_cli_rejects_noncanonical_claim","test_cli_rejects_symlink_and_noncanonical_file","test_cli_snapshot_and_verify_round_trip","test_cloudflare_honors_benchmark_token_cap","test_comparison_artifact_writer_rejects_output_inside_checkout","test_comparison_artifacts_are_published_as_a_unique_hashed_bundle","test_confirmed_signed_assessment_requires_persisted_coverage_stores","test_conservative_path_transition_controls","test_corrupt_pinned_blob_fails_closed","test_cycle_scan_budget_is_explicitly_incomplete","test_discovery_off_does_not_make_metadata_request","test_document_model_interface_discovery","test_dossier_manifest_mismatch_rejected","test_drive_qualified_target_paths_are_rejected","test_end_to_end_type_checking_shadow_not_incorrectly_tagged","test_exact_existing_observation_node_is_reused_idempotently","test_excluded_source_file_node_fabrication_is_rejected","test_existing_canonical_graph_reused","test_existing_output_rejected","test_expected_verification_answer_is_not_sent_to_external_solver","test_explicit_backend_selection_never_silently_falls_back","test_external_object_alternates_are_rejected_by_capture_and_provider","test_f1a_trusted_old_object_pickle_to_new_class","test_f1b_enum_value_and_string_semantics","test_f1b_known_answer_direction_and_occurrences","test_f1b_trusted_historical_enum_pickles","test_failure_during_pointer_promotion_is_fail_closed","test_failure_injected_final_pointer_commit_marks_attempt_failed","test_formal_router_remains_inactive","test_g35_graph_does_not_accept_forged_authority","test_gap_identity_cannot_be_rewritten_in_a_later_revision","test_gitlink_is_not_read_as_regular_source_blob","test_gitlink_is_reported_as_pointer_and_never_as_verified_submodule_content","test_graph_attribute_receipt_profile_captures_checked_nodes","test_graph_impact_is_registered_as_graph_derived_tool","test_graph_pilot_preflight_uses_trusted_selected_backend","test_graph_tool_repository_conformance_routes_context_tools_through_native_adjacency","test_igraph_repository_conformance_routes_context_tools_through_native_adjacency","test_implicit_namespace_import_yields_inconclusive_not_external_clean","test_independent_tip_checkpoint_detects_deleted_final_event","test_independent_verifier_rejects_edited_report_even_if_rehashed","test_injected_publication_failure_invalidates_latest_success","test_installed_native_lifecycle","test_interrupted_pointer_commit_is_marked_failed","test_interrupted_publication_remains_noncurrent","test_invalid_pair_rejected_even_if_both_ids_are_in_same_analysis","test_invalid_small_rup_proof_can_fall_back_to_independent_exhaustion","test_invalidation_after_consumer_preflight_is_caught_before_replay","test_invalidation_during_semantic_replay_is_caught_by_postflight","test_investigator_accepts_labelled_text_action_then_returns_to_canonical_protocol","test_large_valid_rup_proof_is_validated_without_bounded_enumeration","test_latex_ir_interface_discovery","test_latex_ir_semantic_objects_discovery","test_legacy_and_alias","test_legacy_core_reference_validator_is_not_mutated","test_live_baseline_completion_allowance_is_bounded_but_above_previous_truncation_cap","test_live_evaluation_help_exposes_trusted_graph_backend_selection","test_live_preflight_shape_single_system_fallback_success_after_native_400","test_m74_impact_cycle_scan_budget_is_explicitly_incomplete","test_m74_impact_duplicate_and_oversized_change_sets_fail_closed","test_m74_seeded_topology_workloads_cover_all_public_analysis_tasks","test_manifest_tree_mismatch_is_rejected","test_manipulated_expected_contract_cannot_appear_perfect","test_missing_dossier_rejected","test_missing_pinned_blob_fails_closed","test_missing_promisor_blob_does_not_trigger_lazy_fetch","test_mutation_evidence_is_replayed_before_human_review_is_trusted","test_mutation_impact_provenance_reverified_against_sealed_generations","test_n01b_incomplete_impact_reports_measured_work_not_complete_coverage","test_native_calls_with_wrong_function_or_ambiguous_content_fail_closed","test_native_g4_integration_if_installed","test_native_g4_real_integration_if_available","test_native_provider_tool_call_accepts_strict_json_string_arguments","test_native_provider_tool_call_normalizes_final_action_without_tool_permission","test_native_provider_tool_call_normalizes_to_canonical_tool_action","test_native_provider_tool_call_rejects_duplicate_keys_in_string_arguments","test_native_provider_tool_call_rejects_invalid_envelopes","test_native_snap_adapter_if_available","test_networkx_guard_cost_is_observed_not_waived","test_networkx_mutation_guards_remain_reachable","test_new_lexical_version_changes_source_audit_identity","test_no_direct_code_execution_used_by_evaluator","test_no_output_inside_source_and_incomplete_input_has_failure_marker","test_no_section_mapping_blocks_review_plan","test_no_subprocess_source_execution_in_static_assessor","test_normalized_citation_keys_are_stable_across_evidence_ordering","test_object_disappearance_between_type_check_and_read_fails_closed","test_observation_publication_fails_closed_when_source_changes","test_openrouter_404_classifier_requires_explicit_parameter_routing_rejection","test_openrouter_preflight_uses_negotiated_probe_without_repository_tool_dispatch","test_openrouter_strict_schema_request_and_optional_healing","test_openrouter_tool_call_is_inert_and_untrusted","test_optional_ae09_source_correlation_is_not_proof_of_root_cause","test_optional_backend_unavailable_has_actionable_error","test_parallel_edges_are_preserved_as_distinct_observations","test_path_aliases_and_windows_device_names_are_rejected","test_pipeline_interface_discovery","test_policy_denial_does_not_promote_evidence_state","test_policy_graph_integrity_from_original","test_portable_message_coalescer_does_not_move_untrusted_later_messages","test_provider_smoke_makes_one_call_and_never_prints_raw_response","test_provider_smoke_requires_explicit_consent","test_public_ae29_package_exports_deterministic_bridge","test_public_package_exports_controller_intake_contract","test_publication_manifest_records_state_identity_contract_and_hashes","test_q04_historical_generation_preserves_v1_analysis_receipt_bindings","test_q05_policy_change_is_not_semantic_context_change","test_qwen_native_tool_call_preserves_duplicate_key_arguments_for_local_rejection","test_qwen_native_tool_call_preserves_non_object_arguments_for_local_rejection","test_qwen_truncated_native_arguments_are_returned_as_inert_data_for_normalizer","test_qwen_xhigh_reasoning_effort_and_reasoning_fingerprint_are_safe_preflight_metadata","test_read_only_source_bounds_archive_downloads","test_read_only_source_lists_successful_runs_for_fixed_workflow_and_branch","test_read_only_source_paginates_artifacts_and_checks_complete_count","test_read_only_source_rejects_incomplete_or_truncated_pagination","test_read_only_source_rejects_malformed_workflow_run_listing","test_read_only_source_strips_injected_session_credentials","test_read_only_source_uses_fixed_repository_and_rejects_caller_urls","test_read_only_token_is_scoped_to_github_api_not_raw_or_redirect_hosts","test_real_g3_dependency_graph_end_to_end","test_real_g4_native_dataset_import_for_current_branch","test_real_ge02_persisted_store_source_readonly","test_real_investigator_accepts_second_incident_contract","test_receipt_and_finding_deep_immutability_without_id_drift","test_recomputed_forged_parent_identity_is_rejected","test_reference_archive_checksum_rebinding_does_not_create_ground_truth","test_reference_both_direction_returns_self_loop_occurrence_once","test_registry_separates_discovery_from_conformance_and_approval","test_rehashed_but_replaced_observation_rejected","test_rehashed_revised_report_cannot_forge_source","test_reject_cross_domain","test_reject_nonfinite_json_literal","test_reject_oversized_input","test_reject_source_output","test_release_checker_detects_broken_test_target","test_release_checker_detects_missing_profile_and_compiled_files","test_replay_rejects_source_change_or_rehashed_forgery","test_report_digest_is_recomputed_from_canonical_body","test_report_mutation_and_rehash_not_enough","test_repository_conformance_runner_reports_snapshot_and_source_manifest","test_repository_conformance_runner_requires_native_context_tool_routing","test_resealed_but_fabricated_metrics_are_detected","test_resealed_forged_hypothesis_rejected","test_resolved_gap_requires_matching_persisted_resolution_evidence","test_response_too_large_diagnostic_is_allowlisted","test_review_swapped_during_independent_verification_is_rejected","test_rewitnessed_event_retains_before_and_after_proofs","test_runner_error_is_not_scored_as_kill","test_runtime_architecture_reports_selected_optional_backend_as_active","test_same_generation_with_two_independently_verified_ae06_publications","test_scipy_repository_conformance_routes_context_tools_through_native_adjacency","test_sealed_replay_fails_if_graph_semantics_forged_with_matching_hashes","test_sealed_report_replay_and_tamper","test_shadow_generation_does_not_change_active_legacy_assembly","test_signed_assessment_cannot_rebind_candidate_set_identity","test_snap_fake_module_is_not_accepted_as_isolated_worker_conformance","test_source_and_context_instance_binding","test_source_change_between_manifest_scan_and_index_fails_closed","test_source_changes_after_scan_are_not_clean","test_source_generation_tampering_rejected","test_source_only_control_withholds_all_graph_derived_tools_and_summary_metadata","test_source_publication_tamper_detected","test_stale_base_snapshot_is_rejected","test_symlink_blob_is_not_followed_or_read_as_source","test_symlinked_artifact_rejected","test_tampered_g35_edge_rejected_with_recomputed_digest","test_timeout_is_not_scored_as_kill","test_top_level_builder_must_match_identity_builder","test_total_byte_budget_marks_scan_incomplete","test_typed_bundle_cannot_claim_semantic_acceptance","test_unexecuted_function_import_prevents_false_clean_report","test_unfiltered_structural_analysis_treats_new_relation_type_as_relevant","test_unknown_issue_keeps_unverified_fallback","test_unresolved_gap_prevents_coverage_closure","test_unresolved_multi_action_composition_requires_review","test_unsafe_source_id_uses_deterministic_hashed_citation_key","test_unsupported_relation_cannot_imply_dependency","test_untrusted_verifier_override_is_rejected","test_verified_finding_becomes_stale_when_its_edge_evidence_is_removed","test_weighted_sum_requires_explicit_weights","valid_inputs","validate_obligation_binding","verified_impact","verify","verify_approved_evidence_package_state","verify_directory","verify_ed25519_repair_approval","verify_record","walk"]
P7_1D_13_ALIAS_FILE = "audit_engine/semantic_audit/ae17/investigate.py"


def p7_1d_13_scope(node,parents):
    chain=[]
    while node in parents:
        parent,field=parents[node]
        if ((isinstance(parent,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda,ast.ClassDef)) and field=="body")
            or isinstance(parent,(ast.ListComp,ast.SetComp,ast.DictComp,ast.GeneratorExp))):
            chain.append([type(parent).__name__,parent.lineno,parent.col_offset])
        node=parent
    return list(reversed(chain))


def p7_1d_13_events(node,parents,roots,dotted):
    entries=[]
    scope=None
    if isinstance(node,ast.Name) and isinstance(node.ctx,(ast.Store,ast.Del)):
        parent=parents.get(node,(None,None))[0]
        kind=("delete" if isinstance(node.ctx,ast.Del) else
              "named_expression_store" if isinstance(parent,ast.NamedExpr) else "store")
        entries=[(node.id,kind,None)]
    elif isinstance(node,ast.Attribute) and isinstance(node.ctx,(ast.Store,ast.Del)):
        spelling=p7_1d_dotted(node)
        if spelling in dotted:
            entries=[(spelling,"attribute_delete" if isinstance(node.ctx,ast.Del) else "attribute_store",None)]
    elif isinstance(node,ast.arg):
        args=parents.get(node,(None,None))[0]
        owner=parents.get(args,(None,None))[0]
        if isinstance(owner,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda)):
            positional=args.posonlyargs+args.args
            kind="receiver_parameter" if positional and positional[0] is node and node.arg in {"self","cls"} else "parameter"
            entries=[(node.arg,kind,None)]
            scope=p7_1d_13_scope(owner,parents)+[[type(owner).__name__,owner.lineno,owner.col_offset]]
    elif isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
        entries=[(node.name,"definition",None)]
    elif isinstance(node,(ast.Import,ast.ImportFrom)):
        entries=[(item.asname or (item.name.split(".")[0] if isinstance(node,ast.Import) else item.name),
                  "star_import" if item.name=="*" else "import",i) for i,item in enumerate(node.names)]
    elif isinstance(node,(ast.Global,ast.Nonlocal)):
        entries=[(name,"global_declaration" if isinstance(node,ast.Global) else "nonlocal_declaration",i)
                 for i,name in enumerate(node.names)]
    elif isinstance(node,ast.ExceptHandler) and node.name:
        entries=[(node.name,"exception_binding",None)]
    elif isinstance(node,(ast.MatchAs,ast.MatchStar)) and node.name:
        entries=[(node.name,"pattern_binding",None)]
    elif isinstance(node,ast.MatchMapping) and node.rest:
        entries=[(node.rest,"pattern_binding",None)]
    entries=[r for r in entries if r[0] in roots or r[0] in dotted or r[1]=="star_import"]
    if not entries:
        return []
    if scope is None:
        scope=p7_1d_13_scope(node,parents)
    return [[name,kind,alias_span(node),ordinal,scope] for name,kind,ordinal in entries]


def p7_1d_13_binding_scan(path,blob,tree,parents,activation_calls):
    names=set(P7_1D_13_NAMES)
    calls=[c for c in activation_calls if c[2] in names or
           (path==P7_1D_13_ALIAS_FILE and c[1]=="ae16_build")]
    selected={tuple(c[0]):c for c in calls}
    assert len(selected)==len(calls)
    roots={c[1].split(".")[0] for c in calls if c[1]}
    dotted={".".join(c[1].split(".")[:j]) for c in calls if c[1] for j in range(2,len(c[1].split("."))+1)}
    scopes={}
    events=[]
    if selected:
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and tuple(alias_span(node)) in selected:
                scopes[tuple(alias_span(node))]=p7_1d_13_scope(node,parents)
            if roots:
                events.extend(p7_1d_13_events(node,parents,roots,dotted))
    assert set(scopes)==set(selected)
    events.sort(key=lambda r:(r[2][1:],r[0],r[1],-1 if r[3] is None else r[3]))
    return [path,blob,events,[[c[0],c[1],scopes[tuple(c[0])]] for c in calls]]


def p7_1d_13_screen_row(path_row,binding_row):
    assert path_row[:2]==binding_row[:2]
    events=binding_row[2]
    scopes={tuple(r[0]):(r[1],r[2]) for r in binding_row[3]}
    receiver={tuple(r[0]):r[-1] for r in path_row[3]}
    assert set(scopes)=={tuple(c[0]) for c in path_row[2]}
    by_name={}
    for i,event in enumerate(events):
        by_name.setdefault(event[0],[]).append(i)
    output=[]
    for span,dotted,terminal,name_ids,ids,routes in path_row[2]:
        spelling,scope=scopes[tuple(span)]
        assert spelling==dotted
        root=dotted.split(".")[0] if dotted else None
        relevant=set(by_name.get("*",[])) if root else set()
        if root:
            parts=dotted.split(".")
            for k in range(1,len(parts)+1):
                relevant.update(by_name.get(".".join(parts[:k]),[]))
        same,enclosing,other,origins,competition=[],[],[],[],[]
        for i in sorted(relevant):
            name,kind,espan,ordinal,escope=events[i]
            if escope==scope:
                same.append(i)
            elif scope[:len(escope)]==escope:
                enclosing.append(i)
            else:
                other.append(i)
            # Exact earlier path witness, not a proof of the binding's value.
            origin=any(espan==r[2] and ((kind=="import" and r[1] in {"from_member_path","module_member_path"} and ordinal==r[3])
                       or (kind=="definition" and r[1] in {"same_file_module_definition","same_enclosing_callable_definition","same_callable_recursion_spelling"}))
                       for r in routes)
            if receiver.get(tuple(span)) and kind=="receiver_parameter" and name==root and escope==scope:
                origin=True
            if origin:
                origins.append(i)
            elif escope==scope or scope[:len(escope)]==escope or kind=="named_expression_store":
                competition.append(i)
        supported=bool(ids or receiver.get(tuple(span)))
        output.append([span,dotted,root,scope,same,enclosing,other,origins,competition,supported])
    return [*path_row[:2],events,output]


def p7_1d_13_summary(rows):
    counts=Counter()
    for path,blob,events,calls in rows:
        counts["files"]+=1
        counts["binding_event_records"]+=len(events)
        for span,dotted,root,scope,same,enclosing,other,origins,competition,supported in calls:
            counts["candidate_calls"]+=1
            counts["root_spelling_available"]+=bool(root)
            counts["complex_callee_unexamined"]+=not root
            counts["calls_with_same_region_events"]+=bool(same)
            counts["calls_with_enclosing_region_events"]+=bool(enclosing)
            counts["calls_with_other_region_events"]+=bool(other)
            counts["calls_with_nonorigin_events"]+=bool(competition)
            if supported:
                counts["supported_calls"]+=1
                counts["supported_with_origin_event"]+=bool(origins)
                counts["supported_without_origin_event"]+=not origins
                counts["supported_with_competing_events"]+=bool(competition)
                counts["supported_no_listed_competing_event"]+=not competition
    return dict(counts)


def p7_1d_13_evidence(path_rows,binding_rows,owner_payload):
    assert [r[:2] for r in path_rows]==[r[:2] for r in binding_rows]
    assert sorted(P7_1D_13_NAMES)==sorted(r[0] for r in owner_payload["names"])
    ledger=[p7_1d_13_screen_row(p,b) for p,b in zip(path_rows,binding_rows)]
    counts=p7_1d_13_summary(ledger)
    assert counts["files"]==1465 and counts["candidate_calls"]==5601 and counts["supported_calls"]==289
    supported=[[r[0],r[1],r[2],[c for c in r[3] if c[-1]]] for r in ledger if any(c[-1] for c in r[3])]
    assert len(supported)==80
    assert counts["supported_with_origin_event"]==289 and counts["supported_with_competing_events"]==0
    assert triage_digest(supported)=="0fb1b51d699ae4f0cf26dfb26113bed6e024244ba51e81ab071b93c4bdff9edf"
    summary={"schema":"ae46/p7.1d.13/lexical-binding-event-screen/v1",
             "counts":counts,"supported_sha256":triage_digest(supported),
             "ledger_sha256":triage_digest(ledger),"binding_resolved":False,"runtime_activation_proven":False}
    shards=[]
    recovered=[]
    for i in range(0,len(ledger),100):
        raw=json.dumps(ledger[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==ledger and len(shards)==15
    summary["shard_sha256"]=[json.loads(e)["sha256"] for e in shards]
    return summary,shards


def test_p7_1d_13_shadow_events_and_unrelated_regions():
    tree=ast.parse("""from pkg import f
def a(f):
    f()
    f=other
def b():
    f()
""")
    parents=p7_1d_7_parent_index(tree)
    events=[e for n in ast.walk(tree) for e in p7_1d_13_events(n,parents,{"f"},set())]
    assert {e[1] for e in events}=={"import","parameter","store"}
    calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call)]
    bind=["x.py","b",events,[[alias_span(n),"f",p7_1d_13_scope(n,parents)] for n in calls]]
    imp=next(e for e in events if e[1]=="import")
    rows=[[alias_span(n),"f","f",[0],[0],[[0,"from_member_path",imp[2],0,"module_scope_hint",True,[]]]] for n in calls]
    result=p7_1d_13_screen_row(["x.py","b",rows,[]],bind)[3]
    assert len(result[0][8])==2 and len(result[1][8])==0
    assert len(result[0][7])==len(result[1][7])==1


def test_p7_1d_13_binding_forms_and_receiver_controls():
    tree=ast.parse("""class A:
    def f(self):
        self.target=other
        self.target()
def g(x):
    global z
    del z
    try:
        pass
    except Exception as z:
        pass
    match x:
        case {"a": z, **rest}:
            pass
""")
    parents=p7_1d_7_parent_index(tree)
    events=[e for n in ast.walk(tree) for e in p7_1d_13_events(n,parents,{"self","z","rest"},{"self.target"})]
    assert {e[1] for e in events}=={"receiver_parameter","attribute_store","global_declaration","delete","exception_binding","pattern_binding"}
    n=next(n for n in ast.walk(tree) if isinstance(n,ast.Call))
    span=alias_span(n)
    out=p7_1d_13_screen_row(["x.py","b",[[span,"self.target","target",[0],[],[]]],[[span,"self.target",None,None,[0]]]],
                            ["x.py","b",events,[[span,"self.target",p7_1d_13_scope(n,parents)]]])[3][0]
    assert [events[i][1] for i in out[7]]==["receiver_parameter"]
    assert [events[i][1] for i in out[8]]==["attribute_store"]
    prefix=p7_1d_13_screen_row(["x.py","b",[[span,"self.target.method","method",[],[],[]]],[]],
                               ["x.py","b",events,[[span,"self.target.method",p7_1d_13_scope(n,parents)]]])[3][0]
    assert "attribute_store" in [events[i][1] for i in prefix[8]]


def test_p7_1d_13_star_comprehension_and_header_controls():
    tree=ast.parse("""from pkg import *
def f(x=call()):
    return [call() for call in things]
""")
    parents=p7_1d_7_parent_index(tree)
    events=[e for n in ast.walk(tree) for e in p7_1d_13_events(n,parents,{"call"},set())]
    assert any(e[1]=="star_import" and not e[4] for e in events)
    assert any(e[1]=="store" and e[4][-1][0]=="ListComp" for e in events)
    scopes=[p7_1d_13_scope(n,parents) for n in ast.walk(tree) if isinstance(n,ast.Call)]
    assert [] in scopes and any(s and s[-1][0]=="ListComp" for s in scopes)


# P7.1d.14: explicit construction and receiver assignment provenance.
# These are source witnesses, not reaching definitions or inferred runtime types.
def p7_1d_14_shape(node):
    if node is None:
        return None
    return [type(node).__name__, p7_1d_dotted(node),
            p7_1d_dotted(node.func) if isinstance(node, ast.Call) else None]


def p7_1d_14_scan(path, blob, tree, parents, binding):
    selected = {tuple(c[0]): c for c in binding[3]}
    calls, events, spellings = {}, [], set()
    if selected:
        nodes = list(ast.walk(tree))
        for node in nodes:
            if not isinstance(node, ast.Call) or tuple(alias_span(node)) not in selected:
                continue
            key = tuple(alias_span(node))
            receiver = node.func.value if isinstance(node.func, ast.Attribute) else None
            shape = p7_1d_14_shape(receiver)
            calls[key] = [list(key), node.func.attr if receiver is not None else None,
                          alias_span(receiver) if receiver is not None else None, shape,
                          selected[key][2], p7_1d_11_call_context(node, parents)]
            if shape and shape[1]:
                spellings.add(shape[1])
        for node in nodes:
            if isinstance(node, ast.Assign):
                targets, value, annotation = node.targets, node.value, None
            elif isinstance(node, ast.AnnAssign):
                targets, value, annotation = [node.target], node.value, node.annotation
            elif isinstance(node, ast.NamedExpr):
                targets, value, annotation = [node.target], node.value, None
            else:
                continue
            for target in targets:
                spelling = p7_1d_dotted(target)
                if spelling in spellings:
                    events.append([spelling, alias_span(target), alias_span(node),
                                   p7_1d_13_scope(node, parents), p7_1d_14_shape(value),
                                   p7_1d_11_call_context(node, parents), p7_1d_14_shape(annotation)])
    assert set(calls) == set(selected)
    events.sort(key=lambda e: (e[2][1:], e[1][1:], e[0]))
    return [path, blob, events, [calls[tuple(c[0])] for c in binding[3]]]


def p7_1d_14_class_routes(full, contexts, owner_payload):
    assert [r[:2] for r in full] == [r[:2] for r in contexts]
    files = {r[0]: i for i, r in enumerate(full)}
    classes = {}
    for k, (i, _, _, d) in enumerate(owner_payload["owners"]):
        if len(d[2]) == 1 and d[2][0][0] == "ClassDef" and d[2][0][3] == "body":
            cls = tuple(d[2][0][:3])
            classes.setdefault(i, {}).setdefault(cls, {}).setdefault(d[1], []).append(k)
    output = []
    for i, (row, ctx) in enumerate(zip(full, contexts)):
        index = {}
        for cls, methods in classes.get(i, {}).items():
            index.setdefault(cls[2], []).append([i, list(cls), methods, "same_file_class", None, None, []])
        assert len(row[2]) == len(ctx[2])
        for (rec, role), (span, ordinal, chain) in zip(row[2], ctx[2]):
            assert [rec[1], rec[2]] == [span, ordinal]
            category, exact, base = role
            item = rec[-1][2]
            if category == "from_member_of_module_path_candidate" and len(base) == 1:
                target = files[base[0]]
                for cls, methods in classes.get(target, {}).items():
                    if cls[2] == item:
                        index.setdefault(rec[4] or item, []).append(
                            [target, list(cls), methods, "from_class_path", span, ordinal, chain])
            elif category in {"direct_module_path_candidate", "from_item_module_path_candidate"} and len(exact) == 1:
                target = files[exact[0]]
                for cls, methods in classes.get(target, {}).items():
                    index.setdefault((rec[4] or item) + "." + cls[2], []).append(
                        [target, list(cls), methods, "module_class_path", span, ordinal, chain])
        output.append(index)
    return output


def p7_1d_14_project(path_row, scan, class_routes):
    assert path_row[:2] == scan[:2]
    events = scan[2]
    by_name = {}
    for j, event in enumerate(events):
        by_name.setdefault(event[0], []).append(j)
    old_receiver = {tuple(c[0]) for c in path_row[3]}
    rows = []
    assert len(path_row[2]) == len(scan[3])
    for old, call in zip(path_row[2], scan[3]):
        span, method, recv_span, shape, scope, context = call
        assert span == old[0]
        if method is not None:
            assert method == old[2]
        same, other, routes = [], [], []
        # Only exact spelling, exact lexical body, and textual precedence.
        # All other matching events are retained, not used as reaching definitions.
        if shape and shape[1]:
            for j in by_name.get(shape[1], []):
                e = events[j]
                (same if e[3] == scope and e[2][3:] <= span[1:3] else other).append(j)
        candidates = []
        if shape and shape[2]:
            candidates.append([None, shape[2], context, recv_span])
        for j in same:
            e = events[j]
            if e[4] and e[4][2]:
                candidates.append([j, e[4][2], e[5], e[2]])
        for j, spelling, origin_context, origin_span in candidates:
            for target, cls, methods, kind, ispan, ordinal, chain in class_routes.get(spelling, []):
                if method not in methods:
                    continue
                hint = ("same_file_class_spelling" if ispan is None else
                        p7_1d_12_import_scope(chain, origin_context))
                if hint:
                    routes.append([j, spelling, target, cls, methods[method], kind, ispan,
                                   ordinal, hint, (cls[1] < origin_span[1] if ispan is None else
                                                   ispan[3:] <= origin_span[1:3])])
        rows.append([*call, same, other, routes, bool(old[4] or tuple(span) in old_receiver)])
    return [*scan[:2], events, rows]


def p7_1d_14_populations(full, owner_payload, path_rows, indices):
    """Distinguish conservative replay coverage from strict route eligibility."""
    assert [r[:2] for r in full] == [r[:2] for r in path_rows]
    assert len(indices) == len(full)
    class_methods = [(i, d[1]) for i, _, _, d in owner_payload["owners"]
                     if len(d[2]) == 1 and d[2][0][0] == "ClassDef" and d[2][0][3] == "body"]
    class_paths = {full[i][0] for i, _ in class_methods}
    method_names = {name for _, name in class_methods}
    broad, strict = [], []
    for i, (row, calls, index) in enumerate(zip(full, path_rows, indices)):
        terminals = {c[2] for c in calls[2] if c[1] is None or "." in c[1]}
        # A possible path to any selected class-containing file and any selected
        # method spelling is deliberately broader than a class-specific route.
        if (terminals & method_names and
            (row[0] in class_paths or any(class_paths.intersection(role[1] + role[2])
                                          for _, role in row[2]))):
            broad.append(i)
        local_methods = {name for routes in index.values() for route in routes for name in route[2]}
        if terminals & local_methods:
            strict.append(i)
    assert set(strict) <= set(broad)
    return broad, strict


def p7_1d_14_evidence(full, contexts, owner_payload, path_rows, receiver_rows):
    assert [r[:2] for r in full] == [r[:2] for r in path_rows] == [r[:2] for r in receiver_rows]
    assert triage_digest(owner_payload) == "a5fbffdb1302771942c83f79955604a1749f5adadfc6f7032e087a1af1fa8372"
    assert triage_digest([r[:3] for r in path_rows]) == "231f21719dac648a25d483e2fa0268d61e0b27f859cb89b44c026809223db23b"
    indices = p7_1d_14_class_routes(full, contexts, owner_payload)
    ledger = [p7_1d_14_project(p, s, idx) for p, s, idx in zip(path_rows, receiver_rows, indices)]
    # Retain the original independently replayed broad census and separately
    # pin the class-specific subset. No relaxation of either evidence digest.
    broad_ids, strict_ids = p7_1d_14_populations(full, owner_payload, path_rows, indices)
    broad = [ledger[i] for i in broad_ids]
    strict = [ledger[i] for i in strict_ids]
    assert len(broad) == 90 and sum(len(r[3]) for r in broad) == 913
    assert triage_digest(broad) == "6355d09a3d1d927673cd29adadfe5fc4e19060b32572d7d2c9a0be25d7702a2a"
    assert len(strict) == 23 and sum(len(r[3]) for r in strict) == 397
    assert triage_digest(strict) == "fde2fa5524f41945b724b864575ea393b63b343615021e1e0653b6573383d5a2"
    strict_set = set(strict_ids)
    assert all(not any(c[8] for c in r[3]) or i in strict_set for i, r in enumerate(ledger))
    route_rows = [[r[0], r[1], c] for r in ledger for c in r[3] if c[8]]
    assert triage_digest(route_rows) == "bbb0a751a3f814cc867eeb10657b0715ef8880916495d29184075cd8ca21528b"
    counts = Counter(files=len(ledger), assignment_events=sum(len(r[2]) for r in ledger))
    shapes, owner_routes = Counter(), Counter()
    for r in ledger:
        for c in r[3]:
            counts["candidate_calls"] += 1
            shape, same, other, routes, prior = c[3], c[6], c[7], c[8], c[9]
            shapes[shape[0] if shape else "non_attribute_callee"] += 1
            counts["attribute_calls"] += bool(shape)
            counts["prior_supported"] += prior
            counts["earlier_same_region_assignment_calls"] += bool(same)
            counts["other_assignment_event_calls"] += bool(other)
            counts["construction_route_calls"] += bool(routes)
            counts["additional_construction_route_calls"] += bool(routes and not prior)
            counts["direct_construction_route_calls"] += any(route[0] is None for route in routes)
            counts["assignment_construction_route_calls"] += any(route[0] is not None for route in routes)
            owner_routes.update({k for route in routes for k in route[4]})
    assert counts["files"] == 1465 and counts["candidate_calls"] == 5601
    assert counts["attribute_calls"] == 4396 and counts["prior_supported"] == 289
    assert sum(shapes.values()) == counts["candidate_calls"]
    assert counts["construction_route_calls"] == counts["additional_construction_route_calls"] == 12
    assert counts["direct_construction_route_calls"] == 10 and counts["assignment_construction_route_calls"] == 2
    summary = {"schema": "ae46/p7.1d.14/receiver-construction-provenance/v2",
               "counts": dict(counts), "shape_counts": dict(shapes),
               "owner_route_counts": sorted(owner_routes.items()),
               "ledger_sha256": triage_digest(ledger), "broad_replay_sha256": triage_digest(broad),
               "broad_replay_files": len(broad), "broad_replay_calls": sum(len(r[3]) for r in broad),
               "strict_eligible_sha256": triage_digest(strict), "strict_eligible_files": len(strict),
               "strict_eligible_calls": sum(len(r[3]) for r in strict), "route_sha256": triage_digest(route_rows),
               "binding_resolved": False, "runtime_activation_proven": False}
    shards, recovered = [], []
    for i in range(0, len(ledger), 100):
        raw = json.dumps(ledger[i:i+100], ensure_ascii=True, separators=(",", ":")).encode("ascii")
        e = encode_mutation_transport(raw)
        assert decode_mutation_transport(e) == raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e, sort_keys=True, separators=(",", ":")))
    assert recovered == ledger and len(shards) == 15
    summary["shard_sha256"] = [json.loads(e)["sha256"] for e in shards]
    return summary, shards


def p7_1d_14_control(source):
    tree = ast.parse(source)
    parents = p7_1d_7_parent_index(tree)
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and
             isinstance(n.func, ast.Attribute) and n.func.attr == "go"]
    calls.sort(key=lambda n: alias_span(n)[1:])
    binding = ["x.py", "b", [], [[alias_span(n), p7_1d_dotted(n.func),
                                   p7_1d_13_scope(n, parents)] for n in calls]]
    scan = p7_1d_14_scan("x.py", "b", tree, parents, binding)
    old = ["x.py", "b", [[c[0], c[1], "go", [0], [], []] for c in binding[3]], []]
    return scan, old


def test_p7_1d_14_direct_assignment_and_textual_order():
    scan, old = p7_1d_14_control("a = C()\na.go()\nC().go()\na = D()\na.go()\n[].go()\n")
    idx = {"C": [[0, ["ClassDef", 1, "C"], {"go": [0]}, "same_file_class", None, None, []]]}
    rows = p7_1d_14_project(old, scan, idx)[3]
    assert [bool(r[8]) for r in rows] == [True, True, True, False]
    assert rows[0][6] == [0] and rows[0][7] == [1]
    assert rows[1][8][0][0] is None and rows[2][6] == [0, 1]
    assert rows[3][3][0] == "List"


def test_p7_1d_14_scope_and_annotation_controls():
    scan, old = p7_1d_14_control("def f():\n    a: C\n    a.go()\ndef g():\n    a = C()\n    a.go()\n")
    idx = {"C": [[0, ["ClassDef", 1, "C"], {"go": [0]}, "same_file_class", None, None, []]]}
    rows = p7_1d_14_project(old, scan, idx)[3]
    assert rows[0][6] == [0] and rows[0][7] == [1] and not rows[0][8]
    assert rows[1][6] == [1] and rows[1][7] == [0] and rows[1][8]
    assert scan[2][0][6] == ["Name", "C", None]


def test_p7_1d_14_import_path_uniqueness_control():
    owner = {"owners": [[0, "FunctionDef", 2, [["FunctionDef", 2, 4, 2, 12], "go", [["ClassDef", 1, "C", "body"]]]]]}
    span = ["ImportFrom", 1, 0, 1, 20]
    rec = ["import", span, 0, "a.C", "Alias", "absolute_spelling", "other", [0, "a", "C"]]
    full = [["a.py", "a", []], ["b.py", "b", [[rec, ["from_member_of_module_path_candidate", [], ["a.py"]]]]]]
    contexts = [["a.py", "a", []], ["b.py", "b", [[span, 0, []]]]]
    idx = p7_1d_14_class_routes(full, contexts, owner)
    assert idx[1]["Alias"][0][2] == {"go": [0]}
    full[1][2][0][1][2].append("b.py")
    assert p7_1d_14_class_routes(full, contexts, owner)[1] == {}



def test_p7_1d_14_broad_replay_is_not_strict_route_eligibility():
    owner = {"owners": [
        [0, "FunctionDef", 2, [["FunctionDef", 2, 4, 2, 12], "go", [["ClassDef", 1, "C", "body"]]]],
        [1, "FunctionDef", 2, [["FunctionDef", 2, 4, 2, 12], "stop", [["ClassDef", 1, "D", "body"]]]],
    ]}
    span = ["ImportFrom", 1, 0, 1, 20]
    rec = ["import", span, 0, "a.C", "Alias", "absolute_spelling", "other", [0, "a", "C"]]
    role = ["from_member_of_module_path_candidate", [], ["a.py"]]
    full = [["a.py", "a", []], ["d.py", "d", []],
            ["b.py", "b", [[rec, role]]], ["c.py", "c", [[rec, role]]]]
    contexts = [[r[0], r[1], [[span, 0, []]] if r[2] else []] for r in full]
    paths = [[r[0], r[1], [], []] for r in full]
    paths[2][2] = [[["Call", 2, 0, 2, 8], "x.stop", "stop", [], [], []]]
    paths[3][2] = [[["Call", 2, 0, 2, 8], "x.go", "go", [], [], []]]
    indices = p7_1d_14_class_routes(full, contexts, owner)
    assert p7_1d_14_populations(full, owner, paths, indices) == ([2, 3], [3])


# P7.1d.15: one-hop factory-return provenance, not runtime dispatch.
def p7_1d_15_owner(node, parents):
    while node in parents:
        parent, field = parents[node]
        if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            if (isinstance(parent, ast.FunctionDef) and field == "body" and
                isinstance(parents.get(parent, (None, None))[0], ast.Module)):
                return parent
            return None
        node = parent
    return None


def p7_1d_15_collect(tree, parents):
    """Collect returns and yields without walking nested functions as their owner."""
    defs = {n: [alias_span(n), n.name, bool(n.decorator_list), False, []]
            for n in tree.body if isinstance(n, ast.FunctionDef)}
    if defs:
        for node in ast.walk(tree):
            if isinstance(node, (ast.Return, ast.Yield, ast.YieldFrom)):
                owner = p7_1d_15_owner(node, parents)
                if owner in defs:
                    if isinstance(node, ast.Return):
                        defs[owner][4].append([alias_span(node), p7_1d_14_shape(node.value),
                                               p7_1d_11_call_context(node, parents)])
                    else:
                        defs[owner][3] = True
    for row in defs.values():
        row[4].sort(key=lambda r:r[0][1:])
    return list(defs.values())


def p7_1d_15_alias_sources(tree, parents, receiver_events):
    # The RHS of any exact receiver assignment can introduce a spelling
    # not itself used as a receiver. Collect direct-call assignments to it.
    names={e[4][1] for e in receiver_events if e[4] and e[4][1]
           and e[4][0] in {"Name","Attribute"}}
    output=[]
    if names:
        for node in ast.walk(tree):
            if isinstance(node,ast.Assign):
                targets,value=node.targets,node.value
            elif isinstance(node,(ast.AnnAssign,ast.NamedExpr)):
                targets,value=[node.target],node.value
            else:
                continue
            if not isinstance(value,ast.Call):
                continue
            shape=p7_1d_14_shape(value)
            if not shape[2]:
                continue
            for target in targets:
                spelling=p7_1d_dotted(target)
                if spelling in names:
                    output.append([spelling,alias_span(target),alias_span(node),
                                   p7_1d_13_scope(node,parents),shape,p7_1d_11_call_context(node,parents)])
    output.sort(key=lambda e:(e[2][1:],e[1][1:],e[0]))
    return output


def p7_1d_15_catalog(full, class_indices, factory_rows):
    assert [r[:2] for r in full] == [r[:2] for r in factory_rows]
    catalog = []
    for i, (row, idx) in enumerate(zip(factory_rows, class_indices)):
        result = []
        if idx:
            for definition in row[2]:
                dspan, name, decorated, generator, returns = definition
                if decorated or generator:
                    continue
                witnesses = []
                for j, (span, shape, context) in enumerate(returns):
                    if not shape or not shape[2]:
                        continue
                    for target, cls, methods, kind, ispan, ordinal, chain in idx.get(shape[2], []):
                        scope = ("same_file_class_spelling" if ispan is None else
                                 p7_1d_12_import_scope(chain, context))
                        if scope:
                            witnesses.append([j, shape[2], target, cls, methods, kind, ispan,
                                              ordinal, scope, cls[1] < span[1] if ispan is None
                                              else ispan[3:] <= span[1:3]])
                if witnesses:
                    result.append([definition, witnesses])
        catalog.append([*row[:2], result])
    return catalog


def p7_1d_15_factory_indices(full, contexts, catalog):
    assert [r[:2] for r in full] == [r[:2] for r in contexts] == [r[:2] for r in catalog]
    files = {r[0]: i for i, r in enumerate(full)}
    factories = {}
    for i, row in enumerate(catalog):
        for j, (definition, _) in enumerate(row[2]):
            factories.setdefault(i, {}).setdefault(definition[1], []).append(j)
    indices = []
    for i, (row, ctx) in enumerate(zip(full, contexts)):
        idx = {}
        for name, ids in factories.get(i, {}).items():
            idx.setdefault(name, []).extend([i, j, "same_file_factory", None, None, []] for j in ids)
        assert len(row[2]) == len(ctx[2])
        for (rec, role), (span, ordinal, chain) in zip(row[2], ctx[2]):
            assert [rec[1], rec[2]] == [span, ordinal]
            category, exact, base = role
            item = rec[-1][2]
            if category == "from_member_of_module_path_candidate" and len(base) == 1:
                target = files[base[0]]
                for j in factories.get(target, {}).get(item, []):
                    idx.setdefault(rec[4] or item, []).append([target,j,"from_factory_path",span,ordinal,chain])
            elif category in {"direct_module_path_candidate","from_item_module_path_candidate"} and len(exact) == 1:
                target = files[exact[0]]
                for name, ids in factories.get(target, {}).items():
                    idx.setdefault((rec[4] or item)+"."+name, []).extend(
                        [target,j,"module_factory_path",span,ordinal,chain] for j in ids)
        indices.append(idx)
    return indices


def p7_1d_15_project(receiver, catalog, idx, class_idx=None, alias_sources=()):
    class_idx = class_idx or {}
    events = receiver[2]
    by_name = {}
    for i,e in enumerate(alias_sources):
        by_name.setdefault(e[0],[]).append(i)
    output = []
    for c in receiver[3]:
        span, method, recv_span, shape, scope, context, same, other, previous, prior = c
        candidates = []
        if shape and shape[2]:
            candidates.append([None,shape[2],context,recv_span])
        for j in same:
            e = events[j]
            if e[4] and e[4][2]:
                candidates.append([j,e[4][2],e[5],e[2]])
        routes = []
        for j, spelling, origin_context, origin_span in candidates:
            for target, k, kind, ispan, ordinal, chain in idx.get(spelling, []):
                hint = ("same_file_factory_spelling" if ispan is None else
                        p7_1d_12_import_scope(chain, origin_context))
                if not hint:
                    continue
                definition, witnesses = catalog[target][2][k]
                for w, witness in enumerate(witnesses):
                    if method in witness[4]:
                        routes.append([j,spelling,target,k,w,witness[4][method],kind,ispan,ordinal,hint,
                                       definition[0][1]<origin_span[1] if ispan is None else
                                       ispan[3:]<=origin_span[1:3]])
        # A separate bounded local alias route: exact RHS spelling and earlier
        # same-region assignment, including RHS spellings not used as receivers.
        # Neither assignment is asserted to reach the call.
        alias_origins, alias_routes = [], []
        for j in same:
            e = events[j]
            if not e[4] or not e[4][1] or e[4][0] not in {"Name","Attribute"}:
                continue
            for k in by_name.get(e[4][1],[]):
                source = alias_sources[k]
                if (source[3]!=e[3] or source[2][3:]>e[2][1:3]
                    or not source[4] or not source[4][2]):
                    continue
                spelling=source[4][2]
                alias_origins.append([j,k,spelling])
                for target,cls,methods,kind,ispan,ordinal,chain in class_idx.get(spelling,[]):
                    if method not in methods:
                        continue
                    hint=("same_file_class_spelling" if ispan is None else
                          p7_1d_12_import_scope(chain,source[5]))
                    if hint:
                        alias_routes.append([j,k,spelling,target,cls,methods[method],kind,ispan,ordinal,hint,
                                             cls[1]<source[2][1] if ispan is None else
                                             ispan[3:]<=source[2][1:3]])
        # Even unresolved candidate origins are retained as source-record pointers.
        output.append([span, [[j, spelling] for j,spelling,_,_ in candidates], routes,
                       bool(prior or previous),alias_origins,alias_routes])
    return [*receiver[:2],output]


def p7_1d_15_model(full, contexts, owner_payload, receiver, factory_rows):
    class_indices = p7_1d_14_class_routes(full, contexts, owner_payload)
    catalog = p7_1d_15_catalog(full,class_indices,factory_rows)
    indices = p7_1d_15_factory_indices(full,contexts,catalog)
    ledger = [p7_1d_15_project(r,catalog,idx,ci,fr[3] if ci else ())
              for r,idx,ci,fr in zip(receiver,indices,class_indices,factory_rows)]
    return catalog,ledger,class_indices


def p7_1d_15_evidence(full, contexts, owner_payload, receiver, factory_rows):
    assert [r[:2] for r in full] == [r[:2] for r in receiver] == [r[:2] for r in factory_rows]
    assert triage_digest(receiver) == "1e6ca1fe8c149a318f9fec1481adf108a8ba49adb935eef80bcadac36e866162"
    catalog,ledger,class_indices = p7_1d_15_model(full,contexts,owner_payload,receiver,factory_rows)
    source_subset = [r for r,idx in zip(factory_rows,class_indices) if idx]
    assert len(source_subset)==105
    counts = Counter(files=len(ledger), factory_source_files=len(source_subset),
                     qualified_factory_definitions=sum(len(r[2]) for r in catalog),
                     qualified_factory_files=sum(bool(r[2]) for r in catalog))
    counts["return_witnesses"]=sum(len(w) for r in catalog for _,w in r[2])
    for r in ledger:
        for _,candidates,routes,prior,alias_origins,alias_routes in r[2]:
            counts["candidate_calls"]+=1
            counts["calls_with_call_origins"]+=bool(candidates)
            counts["factory_route_calls"]+=bool(routes)
            counts["additional_factory_route_calls"]+=bool(routes and not prior)
            counts["direct_factory_route_calls"]+=any(x[0] is None for x in routes)
            counts["assigned_factory_route_calls"]+=any(x[0] is not None for x in routes)
            counts["calls_with_alias_call_origins"]+=bool(alias_origins)
            counts["alias_construction_route_calls"]+=bool(alias_routes)
            counts["additional_alias_construction_route_calls"]+=bool(alias_routes and not prior and not routes)
    assert counts["files"]==1465 and counts["candidate_calls"]==5601
    assert counts["additional_factory_route_calls"]<=counts["factory_route_calls"]
    counts["alias_source_events"]=sum(len(r[3]) for r in source_subset)
    assert counts=={"files":1465,"factory_source_files":105,"qualified_factory_definitions":2,"qualified_factory_files":2,"return_witnesses":2,"alias_source_events":3,"candidate_calls":5601,"calls_with_call_origins":684,"factory_route_calls":0,"additional_factory_route_calls":0,"direct_factory_route_calls":0,"assigned_factory_route_calls":0,"calls_with_alias_call_origins":0,"alias_construction_route_calls":0,"additional_alias_construction_route_calls":0}
    assert triage_digest(source_subset)=="f8675b8bebecba59506b1fc81f888a1bee9ab1146e3282b6179048e1245e0981"
    assert triage_digest(catalog)=="4634986e4ee5e51adfe8a800f09e05d61a71acb6664aecefd422608125d4b017"
    assert triage_digest(ledger)=="415e649561980a34f2c8e9e4b8b31d9a0a079fa0e0a86e6be7bc124b038cd504"
    summary={"schema":"ae46/p7.1d.15/one-hop-factory-return/v1","counts":dict(counts),
             "source_subset_sha256":triage_digest(source_subset),
             "catalog_sha256":triage_digest(catalog),"ledger_sha256":triage_digest(ledger),
             "binding_resolved":False,"runtime_activation_proven":False}
    payload=[[*r[:2],c[2],fr[3] if ci else [],r[2]]
             for c,r,fr,ci in zip(catalog,ledger,factory_rows,class_indices)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary["shard_sha256"]=[json.loads(e)["sha256"] for e in shards]
    return summary,shards


def test_p7_1d_15_factory_scope_generator_decorator_controls():
    tree=ast.parse("class C:\n    def go(self): pass\ndef factory():\n    def inner(): return C()\n    return C()\ndef generator():\n    yield 1\n    return C()\n@wrap\ndef decorated(): return C()\nasync def asynchronous(): return C()\n")
    rows=p7_1d_15_collect(tree,p7_1d_7_parent_index(tree))
    assert [r[1] for r in rows]==["factory","generator","decorated"]
    assert len(rows[0][4])==1 and rows[0][4][0][0][1]==5
    idx={"C":[[0,["ClassDef",1,"C"],{"go":[0]},"same_file_class",None,None,[]]]}
    cat=p7_1d_15_catalog([["x.py","b",[]]],[idx],[["x.py","b",rows]])
    assert len(cat[0][2])==1 and cat[0][2][0][0][1]=="factory"


def test_p7_1d_15_factory_import_and_direct_assignment_controls():
    tree=ast.parse("class C:\n    def go(self): pass\ndef factory():\n    return C()\n")
    rows=p7_1d_15_collect(tree,p7_1d_7_parent_index(tree))
    idx={"C":[[0,["ClassDef",1,"C"],{"go":[0]},"same_file_class",None,None,[]]]}
    span=["ImportFrom",1,0,1,25]
    rec=["import",span,0,"a.factory","make","absolute_spelling","other",[0,"a","factory"]]
    role=["from_member_of_module_path_candidate",[],["a.py"]]
    full=[["a.py","a",[]],["b.py","b",[[rec,role]]]]
    ctx=[["a.py","a",[]],["b.py","b",[[span,0,[]]]]]
    cat=p7_1d_15_catalog(full,[idx,{}],[["a.py","a",rows],["b.py","b",[]]])
    routes=p7_1d_15_factory_indices(full,ctx,cat)
    scan,old=p7_1d_14_control("make().go()\na=make()\na.go()\n")
    receiver=p7_1d_14_project(old,scan,{})
    result=p7_1d_15_project(receiver,cat,routes[1])[2]
    assert len(result)==2 and all(r[2] for r in result)
    assert result[0][2][0][0] is None and result[1][2][0][0]==0
    role[2].append("b.py")
    assert p7_1d_15_factory_indices(full,ctx,cat)[1]=={}


def test_p7_1d_15_alias_region_and_order_control():
    idx={"C":[[0,["ClassDef",1,"C"],{"go":[0]},"same_file_class",None,None,[]]]}
    tree=ast.parse("b=C()\na=b\na.go()\ndef other():\n    a=b\n    a.go()\n")
    scan,old=p7_1d_14_control("b=C()\na=b\na.go()\ndef other():\n    a=b\n    a.go()\n")
    receiver=p7_1d_14_project(old,scan,{})
    sources=p7_1d_15_alias_sources(tree,p7_1d_7_parent_index(tree),receiver[2])
    result=p7_1d_15_project(receiver,[],{},idx,sources)[2]
    assert result[0][5] and not result[1][5]
    assert result[0][4]==[[0,0,"C"]]


# P7.1d.16: explicit argument/parameter and receiver provenance.
def p7_1d_16_parameter_rows(binding, receiver):
    assert [r[:2] for r in binding]==[r[:2] for r in receiver]
    result=[]
    targets={}
    for i,(br,rr) in enumerate(zip(binding,receiver)):
        by_name={}
        for j,e in enumerate(br[2]):
            if e[1] in {"parameter","receiver_parameter"}:
                by_name.setdefault(e[0],[]).append(j)
        local=[]
        for c in rr[3]:
            span,method,_,shape,scope,context,*_=c
            if not shape or not shape[1]:
                continue
            root=shape[1].split(".")[0]
            ids=[j for j in by_name.get(root,[]) if br[2][j][4]==scope]
            if not ids:
                continue
            local.append([span,method,shape[1],shape[0],scope,context[1],ids])
            if (shape[0]=="Name" and len(scope)==1 and scope[0][0]=="FunctionDef"
                and scope[0][2]==0 and context[1] and context[1][:2]==scope[0][:2]
                and any(br[2][j][1]=="parameter" for j in ids)):
                key=(i,context[1][1],context[1][2])
                targets.setdefault(key,[]).append([span,root,method])
        result.append([*rr[:2],local])
    return result,[[i,line,name,sites] for (i,line,name),sites in sorted(targets.items())]


def p7_1d_16_indices(full, contexts, targets):
    assert [r[:2] for r in full]==[r[:2] for r in contexts]
    lookup={r[0]:i for i,r in enumerate(full)}
    names={}
    for k,(i,line,name,sites) in enumerate(targets):
        names.setdefault(i,{}).setdefault(name,[]).append(k)
    indices=[]
    for i,(row,ctx) in enumerate(zip(full,contexts)):
        idx={}
        for name,ids in names.get(i,{}).items():
            idx.setdefault(name,[]).extend([k,"same_file_function",None,None,[]] for k in ids)
        assert len(row[2])==len(ctx[2])
        for (rec,role),(span,ordinal,chain) in zip(row[2],ctx[2]):
            assert [rec[1],rec[2]]==[span,ordinal]
            cat,exact,base=role
            item=rec[-1][2]
            if cat=="from_member_of_module_path_candidate" and len(base)==1:
                for k in names.get(lookup[base[0]],{}).get(item,[]):
                    idx.setdefault(rec[4] or item,[]).append([k,"from_function_path",span,ordinal,chain])
            elif cat in {"direct_module_path_candidate","from_item_module_path_candidate"} and len(exact)==1:
                for name,ids in names.get(lookup[exact[0]],{}).items():
                    idx.setdefault((rec[4] or item)+"."+name,[]).extend(
                        [k,"module_function_path",span,ordinal,chain] for k in ids)
        indices.append(idx)
    return indices


def p7_1d_16_signature(node):
    a=node.args
    positional=a.posonlyargs+a.args
    required=len(positional)-len(a.defaults)
    params=[]
    for i,arg in enumerate(positional):
        params.append([arg.arg,"posonly" if i<len(a.posonlyargs) else "positional",
                       i>=required,alias_span(arg),p7_1d_14_shape(arg.annotation)])
    if a.vararg:
        params.append([a.vararg.arg,"vararg",False,alias_span(a.vararg),
                       p7_1d_14_shape(a.vararg.annotation)])
    for arg,default in zip(a.kwonlyargs,a.kw_defaults):
        params.append([arg.arg,"kwonly",default is not None,alias_span(arg),
                       p7_1d_14_shape(arg.annotation)])
    if a.kwarg:
        params.append([a.kwarg.arg,"kwarg",False,alias_span(a.kwarg),
                       p7_1d_14_shape(a.kwarg.annotation)])
    return [alias_span(node),node.name,bool(node.decorator_list),params]


def p7_1d_16_scan(path,blob,tree,parents,spellings):
    defs=[p7_1d_16_signature(n) for n in tree.body
          if isinstance(n,ast.FunctionDef) and n.name in spellings]
    calls,events=[],[]
    names=set()
    if spellings:
        nodes=list(ast.walk(tree))
        for node in nodes:
            if not isinstance(node,ast.Call):
                continue
            spelling=p7_1d_dotted(node.func)
            if spelling not in spellings:
                continue
            calls.append([alias_span(node),spelling,p7_1d_11_call_context(node,parents),
                          [[alias_span(a),p7_1d_14_shape(a)] for a in node.args],
                          [[k.arg,alias_span(k.value),p7_1d_14_shape(k.value)] for k in node.keywords],
                          p7_1d_13_scope(node,parents)])
            names.update(sh[1] for _,sh in calls[-1][3] if sh[1] and sh[0] in {"Name","Attribute"})
            names.update(sh[1] for _,_,sh in calls[-1][4] if sh[1] and sh[0] in {"Name","Attribute"})
        for node in nodes:
            if isinstance(node,ast.Assign):
                targets,value=node.targets,node.value
            elif isinstance(node,(ast.AnnAssign,ast.NamedExpr)):
                targets,value=[node.target],node.value
            else:
                targets,value=[],None
            for target in targets:
                name=p7_1d_dotted(target)
                if name in names:
                    events.append([name,"assignment",alias_span(node),p7_1d_13_scope(node,parents),
                                   p7_1d_14_shape(value),p7_1d_11_call_context(node,parents)])
            if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda)):
                a=node.args
                args=a.posonlyargs+a.args+a.kwonlyargs+([a.vararg] if a.vararg else [])+([a.kwarg] if a.kwarg else [])
                scope=p7_1d_13_scope(node,parents)+[[type(node).__name__,node.lineno,node.col_offset]]
                for arg in args:
                    if arg.arg in names:
                        events.append([arg.arg,"parameter",alias_span(arg),scope,p7_1d_14_shape(arg.annotation),None])
    calls.sort(key=lambda c:c[0][1:])
    events.sort(key=lambda e:(e[2][1:],e[0],e[1]))
    return [path,blob,defs,calls,events]


def p7_1d_16_bind(signature, call):
    if signature[2]:
        return "decorated_signature_unresolved",{}
    params=signature[3]
    _,_,_,args,keywords,_=call
    if any(a[1][0]=="Starred" for a in args) or any(k[0] is None for k in keywords):
        return "unpacked_arguments_unresolved",{}
    positional=[p for p in params if p[1] in {"posonly","positional"}]
    by_name={p[0]:p for p in params if p[1] in {"posonly","positional","kwonly"}}
    vararg=any(p[1]=="vararg" for p in params)
    kwarg=any(p[1]=="kwarg" for p in params)
    if len(args)>len(positional) and not vararg:
        return "excess_positional_arguments",{}
    bound={p[0]:["positional",i] for i,p in enumerate(positional[:len(args)])}
    keyword_names=set()
    for i,(name,_,_) in enumerate(keywords):
        if name in keyword_names:
            return "duplicate_keyword",{}
        keyword_names.add(name)
        p=by_name.get(name)
        if p is None:
            if not kwarg:
                return "unknown_keyword",{}
            continue
        if p[1]=="posonly":
            return "positional_only_keyword_unresolved",{}
        if name in bound:
            return "duplicate_parameter",{}
        bound[name]=["keyword",i]
    if any(p[0] not in bound and not p[2] for p in by_name.values()):
        return "missing_required_parameter",{}
    return "explicit_signature_shape",bound


def p7_1d_16_project(full,contexts,owner_payload,parameter_rows,targets,scans):
    indices=p7_1d_16_indices(full,contexts,targets)
    classes=p7_1d_14_class_routes(full,contexts,owner_payload)
    signatures=[]
    for i,line,name,sites in targets:
        matches=[d for d in scans[i][2] if d[0][1]==line and d[1]==name]
        assert len(matches)==1
        assert {s[1] for s in sites} <= {p[0] for p in matches[0][3]}
        signatures.append(matches[0])
    ledger=[]
    for i,(scan,idx,ci) in enumerate(zip(scans,indices,classes)):
        rows=[]
        by_name={}
        for j,event in enumerate(scan[4]):
            by_name.setdefault(event[0],[]).append(j)
        for call in scan[3]:
            span,spelling,context,args,kwargs,scope=call
            routes=[]
            for k,kind,ispan,ordinal,chain in idx.get(spelling,[]):
                hint=("same_file_function_spelling" if ispan is None else
                      p7_1d_12_import_scope(chain,context))
                if not hint:
                    continue
                signature=signatures[k]
                status,bound=p7_1d_16_bind(signature,call)
                matches=[]
                for site,parameter,method in targets[k][3]:
                    if parameter not in bound:
                        continue
                    a_kind,a_index=bound[parameter]
                    argspan,shape=args[a_index] if a_kind=="positional" else kwargs[a_index][1:]
                    constructor_routes=[]
                    if shape[2]:
                        for target,cls,methods,ckind,cspan,cordinal,cchain in ci.get(shape[2],[]):
                            if method not in methods:
                                continue
                            chint=("same_file_class_spelling" if cspan is None else
                                   p7_1d_12_import_scope(cchain,context))
                            if chint:
                                constructor_routes.append([target,cls,methods[method],ckind,cspan,cordinal,chint,
                                                           cls[1]<argspan[1] if cspan is None else cspan[3:]<=argspan[1:3]])
                    origins=[]
                    if shape[0] in {"Name","Attribute"} and shape[1]:
                        for j in by_name.get(shape[1],[]):
                            e=scan[4][j]
                            if e[3]!=scope or e[2][3:]>span[1:3]:
                                continue
                            origin_routes=[]
                            if e[1]=="assignment" and e[4] and e[4][2]:
                                for target,cls,methods,ckind,cspan,cordinal,cchain in ci.get(e[4][2],[]):
                                    if method not in methods:
                                        continue
                                    chint=("same_file_class_spelling" if cspan is None else
                                           p7_1d_12_import_scope(cchain,e[5]))
                                    if chint:
                                        origin_routes.append([target,cls,methods[method],ckind,cspan,cordinal,chint,
                                                              cls[1]<e[2][1] if cspan is None else cspan[3:]<=e[2][1:3]])
                            origins.append([j,origin_routes])
                    matches.append([site,parameter,method,a_kind,a_index,argspan,shape,constructor_routes,origins])
                routes.append([k,kind,ispan,ordinal,hint,status,
                               signature[0][1]<span[1] if ispan is None else ispan[3:]<=span[1:3],matches])
            rows.append([call,routes])
        # Every eligible file and all selected calls are retained even if no route.
        ledger.append([*scan[:2],rows])
    return signatures,ledger,indices


def p7_1d_16_counts(parameter_rows,targets,ledger,indices):
    counts=Counter(files=len(ledger),parameter_receiver_files=sum(bool(r[2]) for r in parameter_rows),
                   parameter_receiver_calls=sum(len(r[2]) for r in parameter_rows),
                   target_definitions=len(targets),target_receiver_sites=sum(len(t[3]) for t in targets),
                   eligible_source_files=sum(bool(x) for x in indices))
    shapes=Counter()
    for row in ledger:
        for call,routes in row[2]:
            counts["candidate_inbound_calls"]+=1
            counts["path_route_calls"]+=bool(routes)
            counts["signature_shape_calls"]+=any(r[5]=="explicit_signature_shape" for r in routes)
            counts["explicit_parameter_calls"]+=any(r[7] for r in routes)
            counts["parameter_receiver_links"]+=sum(len(r[7]) for r in routes)
            counts["constructor_supported_links"]+=sum(bool(m[7]) for r in routes for m in r[7])
            counts["links_with_caller_origin"]+=sum(bool(m[8]) for r in routes for m in r[7])
            counts["links_with_caller_construction_route"]+=sum(any(x[1] for x in m[8]) for r in routes for m in r[7])
            for route in routes:
                shapes.update(m[6][0] for m in route[7])
    return dict(counts),dict(shapes)


def test_p7_1d_16_argument_binding_controls():
    tree=ast.parse("def f(a, /, b=1, *, c): pass\nf(1,c=2)\nf(1,2,c=3)\nf(a=1,c=2)\nf(1,b=2,c=3,other=4)\nf(*x,c=2)\nf(1,2,b=3,c=4)\nf(1)\n")
    row=p7_1d_16_scan("x.py","b",tree,p7_1d_7_parent_index(tree),{"f"})
    sig=row[2][0]
    results=[p7_1d_16_bind(sig,c) for c in row[3]]
    assert results[0]==("explicit_signature_shape",{"a":["positional",0],"c":["keyword",0]})
    assert results[1][1]["b"]==["positional",1]
    assert [r[0] for r in results[2:]]==["positional_only_keyword_unresolved","unknown_keyword",
        "unpacked_arguments_unresolved","duplicate_parameter","missing_required_parameter"]


def test_p7_1d_16_variadic_and_decorated_controls():
    tree=ast.parse("def f(a,*rest,b=1,**kwargs): pass\nf(1,2,b=3,extra=4)\nf(1,**kw)\n@wrap\ndef g(a): pass\ng(1)\n")
    row=p7_1d_16_scan("x.py","b",tree,p7_1d_7_parent_index(tree),{"f","g"})
    assert p7_1d_16_bind(row[2][0],row[3][0])==("explicit_signature_shape",{"a":["positional",0],"b":["keyword",0]})
    assert p7_1d_16_bind(row[2][0],row[3][1])[0]=="unpacked_arguments_unresolved"
    assert p7_1d_16_bind(row[2][1],row[3][2])[0]=="decorated_signature_unresolved"


def test_p7_1d_16_import_route_and_constructor_argument():
    span=["ImportFrom",1,0,1,20]
    rec=["import",span,0,"a.f","run","absolute_spelling","other",[0,"a","f"]]
    role=["from_member_of_module_path_candidate",[],["a.py"]]
    full=[["a.py","a",[]],["b.py","b",[[rec,role]]]]
    ctx=[["a.py","a",[]],["b.py","b",[[span,0,[]]]]]
    t=[[0,1,"f",[[["Call",2,4,2,10],"obj","go"]]]]
    a=ast.parse("def f(obj):\n    obj.go()\n")
    b=ast.parse("from a import f as run\nclass C:\n    def go(self): pass\nrun(C())\nx=C()\nrun(x)\n")
    scans=[p7_1d_16_scan("a.py","a",a,p7_1d_7_parent_index(a),{"f"}),
           p7_1d_16_scan("b.py","b",b,p7_1d_7_parent_index(b),{"run"})]
    owner={"owners":[[1,"FunctionDef",3,[["FunctionDef",3,4,3,22],"go",[["ClassDef",2,"C","body"]]]]]}
    sig,ledger,idx=p7_1d_16_project(full,ctx,owner,[],t,scans)
    match=ledger[1][2][0][1][0][7][0]
    assert match[1:5]==["obj","go","positional",0] and match[7][0][2]==[0]
    alias=ledger[1][2][1][1][0][7][0]
    assert alias[8] and alias[8][0][1][0][2]==[0]
    role[2].append("b.py")
    assert p7_1d_16_indices(full,ctx,t)[1]=={}


# Exact scope of the independent replay, derived from accepted imports and
# parameter-receiver ledger; CI reconstructs the map before accepting it.
P7_1D_16_SCAN_MAP = {
  "audit_engine/decision_ledger/__init__.py": [
    "append_event"
  ],
  "audit_engine/decision_ledger/approval_consumption.py": [
    "append_event"
  ],
  "audit_engine/decision_ledger/ledger.py": [
    "append_event"
  ],
  "audit_engine/semantic_audit/ae29/git_approval.py": [
    "append_event"
  ],
  "audit_engine/semantic_audit/ae32b/evidence_tools.py": [
    "_normalize_record_value"
  ],
  "audit_engine/semantic_audit/ae32c/graph_rule_candidate_assessment.py": [
    "evaluate_epistemic_coverage"
  ],
  "audit_engine/semantic_audit/ae32c/graph_rule_engine.py": [
    "_attribute_match"
  ],
  "audit_engine/semantic_audit/epistemic/__init__.py": [
    "evaluate_epistemic_coverage",
    "evaluate_persisted_assurance"
  ],
  "audit_engine/semantic_audit/epistemic/coverage.py": [
    "evaluate_epistemic_coverage"
  ],
  "audit_engine/semantic_audit/epistemic/coverage_dossier.py": [
    "evaluate_epistemic_coverage"
  ],
  "audit_engine/semantic_audit/epistemic/dossier_verification.py": [
    "evaluate_epistemic_coverage"
  ],
  "audit_engine/semantic_audit/epistemic/persisted_assurance.py": [
    "evaluate_persisted_assurance"
  ],
  "audit_engine/semantic_audit/evolution/envelope_lifecycle.py": [
    "execute_envelope_lifecycle"
  ],
  "audit_engine/semantic_audit/orchestration/__init__.py": [
    "execute_orchestration_plan"
  ],
  "audit_engine/semantic_audit/orchestration/adaptive.py": [
    "execute_orchestration_plan"
  ],
  "audit_engine/semantic_audit/orchestration/execution.py": [
    "execute_orchestration_plan"
  ],
  "audit_engine/semantic_audit/orchestration/service.py": [
    "execute_orchestration_plan"
  ],
  "core/knowledge_graph_builder.py": [
    "_ensure_concept"
  ],
  "core/pipeline.py": [
    "phase_extract",
    "phase_research",
    "phase_write"
  ],
  "main.py": [
    "phase_extract",
    "phase_research"
  ],
  "scripts/audit_acquisition_adapter_contract.py": [
    "_require"
  ],
  "tests/fixtures/ae12/risk_patterns.py": [
    "shared"
  ],
  "tests/semantic_audit/test_ae32b_evidence_tools.py": [
    "evidence_tools._normalize_record_value",
    "module._normalize_record_value"
  ],
  "tests/semantic_domain_verification/test_candidate_promotion.py": [
    "_verified_candidate",
    "_verified_receipt"
  ],
  "tests/semantic_graph/test_m74_repository_side_effects.py": [
    "evidence_tools_module._normalize_record_value"
  ],
  "tests/semantic_graph/test_m7_5_38_git_ledger.py": [
    "append_event"
  ],
  "tests/structural_organization/f2d4_experiment.py": [
    "execute"
  ],
  "tests/structural_organization/oi10_r3e5_installed_probe.py": [
    "life.execute_envelope_lifecycle"
  ],
  "tests/structural_organization/test_f2k5b_occurrence_observation.py": [
    "call"
  ],
  "tests/structural_organization/test_f2k6b_occurrence_compatibility.py": [
    "change"
  ],
  "tests/structural_organization/test_oi10_r3e4_envelope_lifecycle.py": [
    "life.execute_envelope_lifecycle"
  ],
  "tests/structural_organization/test_oi10_r4b_envelope_route_assessment.py": [
    "life.execute_envelope_lifecycle"
  ],
  "tests/structural_organization/test_oi10_r4c2b1_envelope_journal_admission.py": [
    "life.execute_envelope_lifecycle"
  ],
  "tests/structural_organization/test_oi10_r4c2b2_terminal_evidence.py": [
    "life.execute_envelope_lifecycle"
  ],
  "tests/structural_organization/test_oi10_r4c3p6c_construction_index.py": [
    "et._normalize_record_value"
  ],
  "tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py": [
    "walk"
  ],
  "tests/test_milestone06_repository_interfaces.py": [
    "pipeline.phase_extract",
    "pipeline.phase_research",
    "pipeline.phase_write"
  ],
  "tools/ae32d_validate_benchmark.py": [
    "load",
    "validate"
  ],
  "tools/gb06_source_snapshot_integrity_benchmark.py": [
    "evidence_module._normalize_record_value"
  ]
}

def p7_1d_16_evidence(full, contexts, owner_payload, binding, receiver, scans):
    assert [r[:2] for r in full]==[r[:2] for r in binding]==[r[:2] for r in receiver]==[r[:2] for r in scans]
    assert triage_digest(binding)=="b94f522905870f4858349b496902d0c1964e25b4cbd9b9fdb6b023879fae19ad"
    assert triage_digest(receiver)=="1e6ca1fe8c149a318f9fec1481adf108a8ba49adb935eef80bcadac36e866162"
    parameter_rows,targets=p7_1d_16_parameter_rows(binding,receiver)
    signatures,ledger,indices=p7_1d_16_project(full,contexts,owner_payload,parameter_rows,targets,scans)
    assert {row[0]:sorted(idx) for row,idx in zip(full,indices) if idx}==P7_1D_16_SCAN_MAP
    counts,shapes=p7_1d_16_counts(parameter_rows,targets,ledger,indices)
    assert counts=={"files":1465,"parameter_receiver_files":115,"parameter_receiver_calls":481,"target_definitions":21,"target_receiver_sites":28,"eligible_source_files":39,"candidate_inbound_calls":105,"path_route_calls":105,"signature_shape_calls":98,"explicit_parameter_calls":98,"parameter_receiver_links":115,"constructor_supported_links":0,"links_with_caller_origin":110,"links_with_caller_construction_route":0}
    assert shapes=={"Name":114,"Call":1}
    assert triage_digest(parameter_rows)=="4c270590e9e50d8e44ac65438f6473a99c788d0c57fafbe338452c847a702df8"
    assert triage_digest(targets)=="7c19c3fd5f7ecbe7e1f5dfa494ab0ae97700b95c27c8054204f76e0844b6ca0d"
    assert triage_digest(scans)=="d77b7595dab15896b8247c21b62941dc3888ae0f612cf893af1c2303b207b450"
    assert triage_digest(signatures)=="c8b38a3d6ca67a41beb4eb8b0a2c1f178d830dae213828d0daf2a877894d017f"
    assert triage_digest(ledger)=="7be3fcd88e0f9f5b15adc439b2afc230864f28ddbd86f1a49054a3f9c446e24e"
    kinds=Counter()
    for b,r in zip(binding,parameter_rows):
        for c in r[2]:
            kinds.update({b[2][j][1] for j in c[6]})
    assert kinds=={"parameter":70,"receiver_parameter":411}
    status=Counter(x[5] for row in ledger for _,rs in row[2] for x in rs)
    assert status=={"explicit_signature_shape":98,"unpacked_arguments_unresolved":7}
    origins=Counter(scans[i][4][j][1] for i,row in enumerate(ledger)
                    for _,rs in row[2] for route in rs for match in route[7] for j,_ in match[8])
    assert origins=={"assignment":101,"parameter":22}
    assert len({x[0] for row in ledger for _,rs in row[2] for x in rs if x[7]})==16
    summary={"schema":"ae46/p7.1d.16/parameter-receiver-provenance/v1",
             "counts":counts,"argument_shapes":shapes,"parameter_kinds":dict(kinds),
             "signature_status":dict(status),"caller_origin_kinds":dict(origins),
             "parameter_sha256":triage_digest(parameter_rows),"target_sha256":triage_digest(targets),
             "scan_sha256":triage_digest(scans),"signature_sha256":triage_digest(signatures),
             "ledger_sha256":triage_digest(ledger),"target_catalog":[[t,s] for t,s in zip(targets,signatures)],
             "binding_resolved":False,"runtime_activation_proven":False}
    payload=[[*p[:2],p[2],s[2],s[4],r[2]] for p,s,r in zip(parameter_rows,scans,ledger)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary["shard_sha256"]=[json.loads(e)["sha256"] for e in shards]
    return summary,shards


# P7.1d.17: exact lexical class/instance field provenance.
def p7_1d_17_sites(binding,receiver):
    assert [r[:2] for r in binding]==[r[:2] for r in receiver]
    result=[]
    for br,rr in zip(binding,receiver):
        by_name={}
        for j,e in enumerate(br[2]):
            if e[1]=="receiver_parameter":
                by_name.setdefault(e[0],[]).append(j)
        local=[]
        for c in rr[3]:
            span,method,_,shape,scope,context=c[:6]
            if not shape or not shape[1]:
                continue
            root=shape[1].split(".")[0]
            ids=[j for j in by_name.get(root,[]) if br[2][j][4]==scope]
            if ids:
                local.append([span,method,shape[1],shape[0],scope,context[1],ids])
        result.append([*rr[:2],local])
    return result


def p7_1d_17_owner(node,parents):
    # Nearest lexical function must be a direct class-body method.
    while node in parents:
        parent,field=parents[node]
        if isinstance(parent,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda,ast.ClassDef)):
            cls,clsfield=parents.get(parent,(None,None))
            if (isinstance(parent,(ast.FunctionDef,ast.AsyncFunctionDef)) and field=="body"
                and isinstance(cls,ast.ClassDef) and clsfield=="body"):
                return cls,parent
            return None,None
        node=parent
    return None,None


def p7_1d_17_method(node):
    signature=p7_1d_16_signature(node)
    params=node.args.posonlyargs+node.args.args
    first=params[0].arg if params else None
    decorators=[p7_1d_dotted(d) for d in node.decorator_list]
    mode=("plain_instance_spelling" if not decorators and first=="self" else
          "classmethod_spelling" if decorators==["classmethod"] and first=="cls" else
          "decorated_or_other_receiver")
    return [*signature,first,decorators,mode]


def p7_1d_17_scan(path,blob,tree,parents,sites):
    wanted={tuple(s[0]):s for s in sites}
    if not wanted:
        return [path,blob,[],[]]
    nodes=list(ast.walk(tree))
    calls={}
    classes={}
    for node in nodes:
        if not isinstance(node,ast.Call) or tuple(alias_span(node)) not in wanted:
            continue
        key=tuple(alias_span(node))
        cls,owner=p7_1d_17_owner(node,parents)
        calls[key]=(cls,owner)
        if cls is not None:
            classes.setdefault(cls,{"sites":[],"fields":set()})
            s=wanted[key]
            classes[cls]["sites"].append(s)
            parts=s[2].split(".")
            for end in range(2,len(parts)+1):
                classes[cls]["fields"].add(".".join(parts[:end]))
    assert set(calls)==set(wanted)
    ordered=sorted(classes,key=lambda n:alias_span(n)[1:])
    class_ids={cls:i for i,cls in enumerate(ordered)}
    method_nodes={cls:[n for n in cls.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
                  for cls in ordered}
    method_ids={cls:{m:j for j,m in enumerate(method_nodes[cls])} for cls in ordered}
    catalogs=[[alias_span(cls),cls.name,[p7_1d_14_shape(x) for x in cls.bases],
               [p7_1d_17_method(m) for m in method_nodes[cls]],[]] for cls in ordered]
    for node in nodes:
        if isinstance(node,ast.Assign):
            targets,value,kind,annotation=node.targets,node.value,"assign",None
        elif isinstance(node,ast.AnnAssign):
            targets,value,kind,annotation=[node.target],node.value,"annotated_assign",node.annotation
        elif isinstance(node,ast.AugAssign):
            targets,value,kind,annotation=[node.target],node.value,"augmented_assign",None
        elif isinstance(node,ast.Delete):
            targets,value,kind,annotation=node.targets,None,"delete",None
        elif isinstance(node,ast.NamedExpr):
            targets,value,kind,annotation=[node.target],node.value,"named_expression",None
        else:
            continue
        for target in targets:
            spelling=p7_1d_dotted(target)
            if not spelling or not spelling.startswith("self."):
                continue
            cls,owner=p7_1d_17_owner(node,parents)
            if cls not in classes or spelling not in classes[cls]["fields"]:
                continue
            ci,mi=class_ids[cls],method_ids[cls][owner]
            signature=catalogs[ci][3][mi]
            params={p[0] for p in signature[3] if p[1] in {"posonly","positional","kwonly"}}
            shape=p7_1d_14_shape(value)
            parameter=(shape[1] if shape and shape[0]=="Name" and shape[1] in params
                       and shape[1]!=signature[4] else None)
            catalogs[ci][4].append([spelling,alias_span(target),alias_span(node),mi,kind,shape,
                                    p7_1d_14_shape(annotation),p7_1d_11_call_context(node,parents),parameter])
    for cat in catalogs:
        cat[4].sort(key=lambda e:(e[2][1:],e[1][1:],e[0],e[4]))
    rows=[]
    for s in sites:
        cls,owner=calls[tuple(s[0])]
        if cls is None:
            rows.append([s,None,None,"outside_direct_class_method",[],[],[],[]])
            continue
        ci,mi=class_ids[cls],method_ids[cls][owner]
        cat=catalogs[ci];sig=cat[3][mi]
        mode=sig[6]
        direct,exact,prefix,injections=[],[],[],[]
        if mode=="plain_instance_spelling" and s[2]=="self":
            direct=[j for j,m in enumerate(cat[3]) if m[1]==s[1]]
        if mode=="plain_instance_spelling" and s[2].startswith("self."):
            for j,e in enumerate(cat[4]):
                if cat[3][e[3]][6]!="plain_instance_spelling":
                    continue
                if s[2]==e[0]:
                    exact.append(j)
                    if (cat[3][e[3]][1]=="__init__" and e[4] in {"assign","annotated_assign"}
                        and e[8] is not None):
                        injections.append(j)
                elif s[2].startswith(e[0]+"."):
                    prefix.append(j)
        rows.append([s,ci,mi,mode,direct,exact,prefix,injections])
    return [path,blob,catalogs,rows]


def p7_1d_17_counts(scans):
    counts=Counter(files=len(scans),receiver_source_files=sum(bool(r[3]) for r in scans),
                   classes=sum(len(r[2]) for r in scans),field_events=sum(len(c[4]) for r in scans for c in r[2]))
    for r in scans:
        for s,ci,mi,mode,direct,exact,prefix,injections in r[3]:
            counts["receiver_parameter_calls"]+=1
            counts["direct_class_method_calls"]+=ci is not None
            counts["plain_instance_calls"]+=mode=="plain_instance_spelling"
            counts["direct_self_receivers"]+=s[2]=="self"
            counts["attribute_receivers"]+=s[2].startswith("self.")
            counts["same_class_method_candidate_calls"]+=bool(direct)
            counts["exact_field_event_calls"]+=bool(exact)
            counts["prefix_field_event_calls"]+=bool(prefix)
            counts["constructor_parameter_field_calls"]+=bool(injections)
            counts["constructor_parameter_field_links"]+=len(injections)
            counts["same_class_method_links"]+=len(direct)
            counts["exact_field_event_links"]+=len(exact)
    return dict(counts)


def test_p7_1d_17_class_and_injection_identity():
    source="""class A:
    def __init__(self,x):
        self.dep=x
    def run(self):
        self.dep.go()
        self.helper()
    def helper(self): pass
class B:
    def __init__(self,x): self.dep=x
"""
    tree=ast.parse(source);parents=p7_1d_7_parent_index(tree)
    sites=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Call):
            sites.append([alias_span(n),n.func.attr,p7_1d_dotted(n.func.value),type(n.func.value).__name__,
                          p7_1d_13_scope(n,parents),p7_1d_11_call_context(n,parents)[1],[0]])
    scans=p7_1d_17_scan("x.py","b",tree,parents,sites)
    assert len(scans[2])==1 and len(scans[2][0][4])==1
    assert scans[3][0][-1]==[0]
    assert scans[3][1][4]==[2]


def test_p7_1d_17_prefix_mutation_and_decorator_controls():
    source="""class A:
    def __init__(self,x):
        self.dep=x
    def change(self,y):
        self.dep=y
        del self.dep
    def run(self):
        self.dep.child.go()
    @staticmethod
    def invalid(self): self.dep.go()
"""
    tree=ast.parse(source);parents=p7_1d_7_parent_index(tree)
    sites=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Call):
            sites.append([alias_span(n),n.func.attr,p7_1d_dotted(n.func.value),type(n.func.value).__name__,
                          p7_1d_13_scope(n,parents),p7_1d_11_call_context(n,parents)[1],[0]])
    scans=p7_1d_17_scan("x.py","b",tree,parents,sites)
    assert len(scans[2][0][4])==3
    assert scans[3][0][5]==[] and scans[3][0][6]==[0,1,2] and scans[3][0][7]==[]
    assert scans[3][1][3]=="decorated_or_other_receiver" and not any(scans[3][1][4:])


def test_p7_1d_17_nested_callable_not_misassigned():
    tree=ast.parse("class A:\n    def outer(self):\n        def inner(self): self.dep.go()\n")
    parents=p7_1d_7_parent_index(tree)
    n=next(n for n in ast.walk(tree) if isinstance(n,ast.Call))
    site=[alias_span(n),"go","self.dep","Attribute",p7_1d_13_scope(n,parents),
          p7_1d_11_call_context(n,parents)[1],[0]]
    scan=p7_1d_17_scan("x.py","b",tree,parents,[site])
    assert not scan[2] and scan[3][0][3]=="outside_direct_class_method"


def p7_1d_17_constructor_targets(scans):
    targets={}
    for i,row in enumerate(scans):
        for s,ci,mi,mode,direct,exact,prefix,injections in row[3]:
            if not injections:
                continue
            cls=row[2][ci]
            if cls[0][2]!=0:  # no nested class constructor inference
                continue
            for j in injections:
                e=cls[4][j]
                targets.setdefault((i,ci,e[3]),[]).append([s[0],s[1],s[2],j,e[8]])
    return [[i,ci,mi,links] for (i,ci,mi),links in sorted(targets.items())]


def p7_1d_17_constructor_indices(full,contexts,scans,targets):
    assert [r[:2] for r in full]==[r[:2] for r in contexts]==[r[:2] for r in scans]
    files={r[0]:i for i,r in enumerate(full)}
    names={}
    for k,(i,ci,mi,links) in enumerate(targets):
        names.setdefault(i,{}).setdefault(scans[i][2][ci][1],[]).append(k)
    output=[]
    for i,(row,ctx) in enumerate(zip(full,contexts)):
        idx={}
        for name,ids in names.get(i,{}).items():
            idx.setdefault(name,[]).extend([k,"same_file_class",None,None,[]] for k in ids)
        assert len(row[2])==len(ctx[2])
        for (rec,role),(span,ordinal,chain) in zip(row[2],ctx[2]):
            assert [rec[1],rec[2]]==[span,ordinal]
            cat,exact,base=role
            item=rec[-1][2]
            if cat=="from_member_of_module_path_candidate" and len(base)==1:
                for k in names.get(files[base[0]],{}).get(item,[]):
                    idx.setdefault(rec[4] or item,[]).append([k,"from_class_path",span,ordinal,chain])
            elif cat in {"direct_module_path_candidate","from_item_module_path_candidate"} and len(exact)==1:
                for name,ids in names.get(files[exact[0]],{}).items():
                    idx.setdefault((rec[4] or item)+"."+name,[]).extend(
                        [k,"module_class_path",span,ordinal,chain] for k in ids)
        output.append(idx)
    return output


def p7_1d_17_constructor_project(full,contexts,scans,targets,call_scans):
    indices=p7_1d_17_constructor_indices(full,contexts,scans,targets)
    signatures=[]
    for i,ci,mi,links in targets:
        cls=scans[i][2][ci];m=cls[3][mi]
        assert m[1]=="__init__" and m[6]=="plain_instance_spelling"
        assert m[3][0][0]=="self" and m[3][0][1] in {"posonly","positional"}
        # Explicit instance construction signature shape, not resolved dispatch.
        signatures.append([m[0],m[1],m[2],m[3][1:]])
    ledger=[]
    for i,(row,idx) in enumerate(zip(call_scans,indices)):
        rows=[]
        by_name={}
        for j,e in enumerate(row[4]):
            by_name.setdefault(e[0],[]).append(j)
        for call in row[3]:
            span,spelling,context,args,kwargs,scope=call
            routes=[]
            for k,kind,ispan,ordinal,chain in idx.get(spelling,[]):
                hint=("same_file_class_spelling" if ispan is None else
                      p7_1d_12_import_scope(chain,context))
                if not hint:
                    continue
                si,ci,mi,links=targets[k]
                cls=scans[si][2][ci]
                status,bound=p7_1d_16_bind(signatures[k],call)
                matches=[]
                for site,method,field,event,parameter in links:
                    if parameter not in bound:
                        continue
                    a_kind,a_index=bound[parameter]
                    argspan,shape=args[a_index] if a_kind=="positional" else kwargs[a_index][1:]
                    origins=[]
                    if shape[0] in {"Name","Attribute"} and shape[1]:
                        origins=[j for j in by_name.get(shape[1],[]) if row[4][j][3]==scope
                                 and row[4][j][2][3:]<=span[1:3]]
                    matches.append([site,method,field,event,parameter,a_kind,a_index,argspan,shape,origins])
                routes.append([k,kind,ispan,ordinal,hint,status,
                               cls[0][1]<span[1] if ispan is None else ispan[3:]<=span[1:3],matches])
            rows.append([call,routes])
        ledger.append([*row[:2],rows])
    return signatures,ledger,indices


def p7_1d_17_constructor_counts(targets,ledger,indices):
    counts=Counter(constructor_targets=len(targets),
                   constructor_source_files=sum(bool(x) for x in indices))
    shapes=Counter();status=Counter()
    for row in ledger:
        for call,routes in row[2]:
            counts["candidate_constructor_calls"]+=1
            counts["constructor_path_calls"]+=bool(routes)
            counts["explicit_constructor_signature_calls"]+=any(r[5]=="explicit_signature_shape" for r in routes)
            counts["injected_argument_calls"]+=any(r[7] for r in routes)
            for route in routes:
                status[route[5]]+=1
                counts["injected_argument_links"]+=len(route[7])
                counts["injected_links_with_caller_origin"]+=sum(bool(m[9]) for m in route[7])
                shapes.update(m[8][0] for m in route[7])
    return dict(counts),dict(shapes),dict(status)


def test_p7_1d_17_constructor_argument_and_ambiguity():
    source="class A:\n    def __init__(self,x,*,y=1): self.dep=x\n    def run(self): self.dep.go()\n"
    tree=ast.parse(source);parents=p7_1d_7_parent_index(tree)
    n=next(n for n in ast.walk(tree) if isinstance(n,ast.Call))
    site=[alias_span(n),"go","self.dep","Attribute",p7_1d_13_scope(n,parents),
          p7_1d_11_call_context(n,parents)[1],[0]]
    scans=[p7_1d_17_scan("a.py","a",tree,parents,[site]),["b.py","b",[],[]]]
    targets=p7_1d_17_constructor_targets(scans)
    span=["ImportFrom",1,0,1,20]
    rec=["import",span,0,"a.A","Make","absolute_spelling","other",[0,"a","A"]]
    role=["from_member_of_module_path_candidate",[],["a.py"]]
    full=[["a.py","a",[]],["b.py","b",[[rec,role]]]]
    ctx=[["a.py","a",[]],["b.py","b",[[span,0,[]]]]]
    b=ast.parse("from a import A as Make\ndep=C()\nMake(dep)\nMake(*args)\n")
    cs=[p7_1d_16_scan("a.py","a",tree,parents,{"A"}),
        p7_1d_16_scan("b.py","b",b,p7_1d_7_parent_index(b),{"Make"})]
    sig,ledger,idx=p7_1d_17_constructor_project(full,ctx,scans,targets,cs)
    route=ledger[1][2][0][1][0]
    assert route[5]=="explicit_signature_shape" and route[7][0][4]=="x" and route[7][0][9]
    assert ledger[1][2][1][1][0][5]=="unpacked_arguments_unresolved"
    role[2].append("b.py")
    assert p7_1d_17_constructor_indices(full,ctx,scans,targets)[1]=={}


# Exact constructor source cohort independently replayed and reconstructed in CI.
P7_1D_17_CONSTRUCTOR_SCAN_MAP = {
  "audit_engine/semantic_audit/ae01/source.py": [
    "_Facts"
  ],
  "audit_engine/semantic_audit/evolution/__init__.py": [
    "IncrementalReverificationExecutor"
  ],
  "audit_engine/semantic_audit/evolution/canonical_admission.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_admission.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_archive.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_catalog.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_lifecycle.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_link.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_planning.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_preparation.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/envelope_replay.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/execution.py": [
    "IncrementalReverificationExecutor"
  ],
  "audit_engine/semantic_audit/evolution/intent_archive.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/intent_execution.py": [
    "IncrementalReverificationExecutor",
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/intent_replay.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/legacy_intent.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/evolution/ordered_admission.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/graph/analysis/canonical_capture.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/graph/analysis/intent_capture.py": [
    "_CheckedWalk"
  ],
  "audit_engine/semantic_audit/graph/analysis/ordered_capture.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/high_assurance/__init__.py": [
    "ControlledExternalCnfSolverAdapter",
    "ControlledHighAssuranceVerifier"
  ],
  "audit_engine/semantic_audit/high_assurance/builtins.py": [
    "ControlledHighAssuranceVerifier"
  ],
  "audit_engine/semantic_audit/high_assurance/external_solver.py": [
    "ControlledExternalCnfSolverAdapter"
  ],
  "audit_engine/semantic_audit/high_assurance/verification_bridge.py": [
    "ControlledHighAssuranceVerifier"
  ],
  "audit_engine/semantic_audit/integration/envelope_route_assessment.py": [
    "v2._CheckedWalk"
  ],
  "audit_engine/semantic_audit/rules/__init__.py": [
    "DomainRuleExecutor"
  ],
  "audit_engine/semantic_audit/rules/execution.py": [
    "DomainRuleExecutor"
  ],
  "tests/structural_organization/oi10_r3c5_installed_probe.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/oi10_r3d5_installed_probe.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/oi10_r3e5_installed_probe.py": [
    "direct.IncrementalReverificationExecutor",
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_f2i2_selector_preparation_contract.py": [
    "StatefulLabel"
  ],
  "tests/structural_organization/test_oi09_r2b2_executor_boundary.py": [
    "executor_module.IncrementalReverificationExecutor"
  ],
  "tests/structural_organization/test_oi09_r3_1_intent_capture.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r3_2a_capture_replay.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r3_2b_legacy_recovery.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r3_2c1_executor_integration.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r3_2c2_execution_archive.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r3_3_activation_gate.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r4_2a_lifecycle.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r4_2b_native_capture.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi09_r4_3a_full_recomputation.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3c4a_ordered_capture.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3c4b_canonical_capture.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3c5_system_qualification.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3d1_envelope_catalog.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3d2_envelope_replay.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3d3_envelope_archive.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3d4_envelope_planning.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3e1_consumer_boundary.py": [
    "direct.IncrementalReverificationExecutor",
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3e2_envelope_admission.py": [
    "direct.IncrementalReverificationExecutor",
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3e3_envelope_preparation.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r3e4_envelope_lifecycle.py": [
    "v2._CheckedWalk"
  ],
  "tests/structural_organization/test_oi10_r4b_envelope_route_assessment.py": [
    "v2._CheckedWalk"
  ],
  "tools/qualify_oi09_r4_1_installed.py": [
    "v2._CheckedWalk"
  ]
}

def p7_1d_17_evidence(full,contexts,binding,receiver,instance_scans,constructor_scans):
    assert [r[:2] for r in full]==[r[:2] for r in binding]==[r[:2] for r in receiver]==[r[:2] for r in instance_scans]==[r[:2] for r in constructor_scans]
    assert triage_digest(binding)=="b94f522905870f4858349b496902d0c1964e25b4cbd9b9fdb6b023879fae19ad"
    assert triage_digest(receiver)=="1e6ca1fe8c149a318f9fec1481adf108a8ba49adb935eef80bcadac36e866162"
    sites=p7_1d_17_sites(binding,receiver)
    assert [r[2] for r in sites]==[[c[0] for c in r[3]] for r in instance_scans]
    assert triage_digest(sites)=="4594025371dda1ec1bd92d098982ebe2a1b408d8dd04108a31b5f8b94f901221"
    assert triage_digest(instance_scans)=="374e727f9ccbf752183b678056baa4c47c9407754717875807ecf653a2e957e7"
    counts=p7_1d_17_counts(instance_scans)
    assert counts=={"files":1465,"receiver_source_files":88,"classes":104,"field_events":126,"receiver_parameter_calls":411,"direct_class_method_calls":411,"plain_instance_calls":411,"direct_self_receivers":70,"attribute_receivers":341,"same_class_method_candidate_calls":69,"exact_field_event_calls":306,"prefix_field_event_calls":17,"constructor_parameter_field_calls":8,"constructor_parameter_field_links":8,"same_class_method_links":69,"exact_field_event_links":351}
    targets=p7_1d_17_constructor_targets(instance_scans)
    signatures,ledger,indices=p7_1d_17_constructor_project(full,contexts,instance_scans,targets,constructor_scans)
    assert {row[0]:sorted(idx) for row,idx in zip(full,indices) if idx}==P7_1D_17_CONSTRUCTOR_SCAN_MAP
    ctorcounts,shapes,status=p7_1d_17_constructor_counts(targets,ledger,indices)
    assert ctorcounts=={"constructor_targets":7,"constructor_source_files":54,"candidate_constructor_calls":4,"constructor_path_calls":4,"explicit_constructor_signature_calls":4,"injected_argument_calls":4,"injected_argument_links":4,"injected_links_with_caller_origin":3}
    assert shapes=={"Name":3,"Attribute":1}
    assert status=={"explicit_signature_shape":4}
    assert triage_digest(targets)=="999cf3a5f67a6ced33efd1a33da9350c3d9deb4343cedda0caa5f51184a8c0c2"
    assert triage_digest(constructor_scans)=="f95fc2c9079e23f3e34e0477098b839372a1605cb5a8189e156d86fefd978170"
    assert triage_digest(signatures)=="ca81a7c8ac0cf8bb0a673f750057b4838c1f10e5873c35422728796a22334ba2"
    assert triage_digest(ledger)=="6d590929db89c22ef3c1c11cd4106bb7415f15d8853cdb21e039fa4118f7d1e1"
    assert sum(bool(r[3]) or bool(idx) for r,idx in zip(instance_scans,indices))==134
    summary={"schema":"ae46/p7.1d.17/instance-field-constructor-provenance/v1",
             "counts":counts,"constructor_counts":ctorcounts,"constructor_argument_shapes":shapes,
             "constructor_signature_status":status,"independently_replayed_union_files":134,
             "site_sha256":triage_digest(sites),"instance_scan_sha256":triage_digest(instance_scans),
             "constructor_target_sha256":triage_digest(targets),"constructor_scan_sha256":triage_digest(constructor_scans),
             "constructor_signature_sha256":triage_digest(signatures),"constructor_ledger_sha256":triage_digest(ledger),
             "constructor_target_catalog":[[t,s] for t,s in zip(targets,signatures)],
             "binding_resolved":False,"runtime_activation_proven":False}
    payload=[[*r[:2],r[2],r[3],cs[2],cs[4],l[2]]
             for r,cs,l in zip(instance_scans,constructor_scans,ledger)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary["shard_sha256"]=[json.loads(e)["sha256"] for e in shards]
    return summary,shards


# P7.1d.18: explicit lexical base-class and bounded super candidates.
def p7_1d_18_scan(path,blob,tree,parents,instance,receiver,include_catalog):
    selected={tuple(c[0]):c for c in receiver[3] if c[3] and c[3][2]=="super"}
    root=bool(instance[2] or selected)
    if not include_catalog:
        assert not root
        return [path,blob,[],[],[],[]]
    nodes=list(ast.walk(tree))
    classes=sorted([n for n in nodes if isinstance(n,ast.ClassDef)],key=lambda n:alias_span(n)[1:])
    ids={cls:i for i,cls in enumerate(classes)}
    spans={tuple(alias_span(cls)):i for i,cls in enumerate(classes)}
    catalog=[]
    for cls in classes:
        methods=[[alias_span(m),m.name,type(m).__name__,[p7_1d_dotted(d) for d in m.decorator_list]]
                 for m in cls.body if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef))]
        catalog.append([alias_span(cls),cls.name,p7_1d_13_scope(cls,parents),
                        [[alias_span(b),p7_1d_14_shape(b),p7_1d_11_call_context(b,parents)] for b in cls.bases],
                        [p7_1d_dotted(d) for d in cls.decorator_list],
                        [[k.arg,p7_1d_14_shape(k.value)] for k in cls.keywords],methods])
    target_ids={spans[tuple(c[0])] for c in instance[2]}
    supers=[]
    seen=set()
    if root:
        for node in nodes:
            if not isinstance(node,ast.Call) or not isinstance(node.func,ast.Attribute):
                continue
            obj=node.func.value
            if not isinstance(obj,ast.Call) or p7_1d_dotted(obj.func)!="super":
                continue
            span=alias_span(node);key=tuple(span)
            if key in selected:
                seen.add(key)
            cls,method=p7_1d_17_owner(node,parents)
            ci=ids.get(cls)
            if ci is not None:
                target_ids.add(ci)
            mode=p7_1d_17_method(method)[6] if method is not None else "outside_direct_class_method"
            supers.append([span,node.func.attr,alias_span(obj),key in selected,
                           ci,alias_span(method) if method is not None else None,
                           mode,len(obj.args),len(obj.keywords)])
    assert seen==set(selected)
    supers.sort(key=lambda c:c[0][1:])
    self_sites=[]
    for row in instance[3]:
        s,ci,mi,mode,*_=row
        if ci is not None and s[2]=="self":
            self_sites.append([s[0],s[1],spans[tuple(instance[2][ci][0])],mode])
    return [path,blob,catalog,sorted(target_ids),supers,self_sites]


def p7_1d_18_base_paths(full,contexts,scans):
    assert [r[:2] for r in full]==[r[:2] for r in contexts]==[r[:2] for r in scans]
    files={r[0]:i for i,r in enumerate(full)}
    output=[]
    for i,(row,ctx,scan) in enumerate(zip(full,contexts,scans)):
        assert len(row[2])==len(ctx[2])
        local=[]
        for ci in scan[3]:
            cls=scan[2][ci]
            bases=[]
            for span,shape,context in cls[3]:
                spelling=shape[1]
                routes=[]
                if spelling and "." not in spelling:
                    routes.append([i,spelling,"same_file_class_spelling",None,None,None])
                if spelling:
                    for (rec,role),(ispan,ordinal,chain) in zip(row[2],ctx[2]):
                        assert [rec[1],rec[2]]==[ispan,ordinal]
                        cat,exact,base=role
                        item=rec[-1][2]
                        target=None;name=None
                        if cat=="from_member_of_module_path_candidate" and len(base)==1 and spelling==(rec[4] or item):
                            target=files[base[0]];name=item
                        elif cat in {"direct_module_path_candidate","from_item_module_path_candidate"} and len(exact)==1:
                            prefix=(rec[4] or item)+"."
                            if spelling.startswith(prefix) and "." not in spelling[len(prefix):]:
                                target=files[exact[0]];name=spelling[len(prefix):]
                        if target is not None:
                            hint=p7_1d_12_import_scope(chain,context)
                            if hint and ispan[3:]<=span[1:3]:
                                routes.append([target,name,cat,ispan,ordinal,hint])
                bases.append([span,shape,routes])
            local.append([ci,bases])
        output.append([*row[:2],local])
    return output


def p7_1d_18_project(scans,base_paths):
    output=[]
    for i,(scan,paths) in enumerate(zip(scans,base_paths)):
        assert scan[:2]==paths[:2]
        classes=scan[2]
        base_rows=[]; lookup={}
        for ci,bases in paths[2]:
            cls=classes[ci]; resolved=[]; overrides=[]
            for ordinal,(span,shape,routes) in enumerate(bases):
                candidates=[]
                for ri,(fi,name,kind,*_) in enumerate(routes):
                    for bi,b in enumerate(scans[fi][2]):
                        if b[1]!=name:
                            continue
                        if kind=="same_file_class_spelling":
                            if bi==ci or b[0][3:]>span[1:3] or b[2] not in ([],cls[2]):
                                continue
                        elif b[2]:
                            continue
                        candidates.append([fi,bi,ri])
                identities=sorted({tuple(c[:2]) for c in candidates})
                unique=list(identities[0]) if len(identities)==1 else None
                resolved.append([ordinal,candidates,unique])
                if unique is not None:
                    fi,bi=unique
                    for mi,m in enumerate(cls[6]):
                        for bmi,bm in enumerate(scans[fi][2][bi][6]):
                            if m[1]==bm[1]:
                                overrides.append([ordinal,fi,bi,mi,bmi])
            lookup[ci]=resolved
            base_rows.append([ci,resolved,overrides])
        def method_candidates(ci,name):
            if ci is None:
                return []
            result=[]
            for ordinal,_,unique in lookup[ci]:
                if unique is not None:
                    fi,bi=unique
                    result.extend([ordinal,fi,bi,mi] for mi,m in enumerate(scans[fi][2][bi][6]) if m[1]==name)
            return result
        self_rows=[]
        for span,name,ci,mode in scan[5]:
            local=[mi for mi,m in enumerate(classes[ci][6]) if m[1]==name]
            self_rows.append([span,ci,local,method_candidates(ci,name)])
        super_rows=[]
        for span,name,_,selected,ci,owner,mode,args,kwargs in scan[4]:
            candidates=method_candidates(ci,name)
            eligible=(ci is not None and len(lookup[ci])==1 and len(candidates)==1
                      and mode=="plain_instance_spelling" and args==kwargs==0)
            super_rows.append([span,selected,ci,candidates,"single_explicit_base_method_candidate" if eligible else "unresolved_or_nonrestricted_form"])
        output.append([*scan[:2],base_rows,self_rows,super_rows])
    return output


def p7_1d_18_counts(scans,paths,projected):
    return {"files":len(scans),"root_files":sum(bool(r[3]) for r in scans),
            "catalog_files":sum(bool(r[2]) for r in scans),
            "catalog_classes":sum(len(r[2]) for r in scans),"target_classes":sum(len(r[3]) for r in scans),
            "explicit_base_expressions":sum(len(b) for r in paths for _,b in r[2]),
            "unique_base_candidates":sum(x[2] is not None for r in projected for _,b,_ in r[2] for x in b),
            "override_spelling_links":sum(len(o) for r in projected for _,_,o in r[2]),
            "self_sites":sum(len(r[3]) for r in projected),
            "self_sites_with_base_candidates":sum(bool(s[3]) for r in projected for s in r[3]),
            "super_sites":sum(len(r[4]) for r in projected),
            "prior_selected_super_sites":sum(s[1] for r in projected for s in r[4]),
            "single_base_super_candidates":sum(s[4]=="single_explicit_base_method_candidate" for r in projected for s in r[4])}

def p7_1d_18_fixture(source):
    tree=ast.parse(source)
    parents=p7_1d_7_parent_index(tree)
    calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
           and isinstance(n.func.value,ast.Call) and p7_1d_dotted(n.func.value.func)=="super"]
    receiver=["a.py","a",[],[[alias_span(n),None,None,["Call",None,"super"]] for n in calls]]
    return p7_1d_18_scan("a.py","a",tree,parents,["a.py","a",[],[]],receiver,True)


def test_p7_1d_18_single_base_and_override():
    scan=p7_1d_18_fixture("class A:\n def f(self): pass\nclass B(A):\n def f(self): return super().f()\n")
    paths=p7_1d_18_base_paths([["a.py","a",[]]],[["a.py","a",[]]],[scan])
    projected=p7_1d_18_project([scan],paths)
    assert projected[0][2][0][1][0][2]==[0,0]
    assert projected[0][2][0][2]==[[0,0,0,0,0]]
    assert projected[0][4][0][4]=="single_explicit_base_method_candidate"


def test_p7_1d_18_duplicate_and_multiple_bases():
    scan=p7_1d_18_fixture("class A:\n def f(self): pass\nclass A:\n def f(self): pass\nclass B:\n def f(self): pass\nclass C(A,B):\n def f(self): return super().f()\n")
    paths=p7_1d_18_base_paths([["a.py","a",[]]],[["a.py","a",[]]],[scan])
    projected=p7_1d_18_project([scan],paths)
    assert projected[0][2][0][1][0][2] is None
    assert len(projected[0][2][0][1][0][1])==2
    assert projected[0][4][0][4]=="unresolved_or_nonrestricted_form"


def test_p7_1d_18_explicit_super_and_import_candidate():
    scan=p7_1d_18_fixture("from b import A\nclass C(A):\n def f(self): return super(C,self).f()\n")
    t=ast.parse("class A:\n def f(self): pass\n")
    other=p7_1d_18_scan("b.py","b",t,p7_1d_7_parent_index(t),["b.py","b",[],[]],["b.py","b",[],[]],True)
    ispan=["ImportFrom",1,0,1,15]
    rec=["import",ispan,0,"b.A",None,"absolute_spelling","other",[0,"b","A"]]
    full=[["a.py","a",[[rec,["from_member_of_module_path_candidate",[],["b.py"]]]]],["b.py","b",[]]]
    ctx=[["a.py","a",[[ispan,0,[]]]],["b.py","b",[]]]
    paths=p7_1d_18_base_paths(full,ctx,[scan,other])
    projected=p7_1d_18_project([scan,other],paths)
    assert projected[0][2][0][1][0][2]==[1,0]
    assert projected[0][4][0][3]==[[0,1,0,0]]
    assert projected[0][4][0][4]=="unresolved_or_nonrestricted_form"

P7_1D_18_SCAN_PATHS = set([
  "audit_engine/semantic_audit/ae01/source.py",
  "audit_engine/semantic_audit/ae02/lifecycle.py",
  "audit_engine/semantic_audit/ae12/analyze.py",
  "audit_engine/semantic_audit/ae15/flow.py",
  "audit_engine/semantic_audit/ae29/controller.py",
  "audit_engine/semantic_audit/ae32b/evidence_tools.py",
  "audit_engine/semantic_audit/ae32c/investigator.py",
  "audit_engine/semantic_audit/core/semantic_graph.py",
  "audit_engine/semantic_audit/epistemic/assurance_store.py",
  "audit_engine/semantic_audit/epistemic/coverage_dossier.py",
  "audit_engine/semantic_audit/epistemic/execution_obligation_reconciliation.py",
  "audit_engine/semantic_audit/epistemic/qualification_consumer_gate.py",
  "audit_engine/semantic_audit/epistemic/qualification_reconciliation_store.py",
  "audit_engine/semantic_audit/epistemic/store.py",
  "audit_engine/semantic_audit/epistemic/typed_evidence.py",
  "audit_engine/semantic_audit/evolution/execution.py",
  "audit_engine/semantic_audit/evolution/intent_execution.py",
  "audit_engine/semantic_audit/graph/analysis/dependency.py",
  "audit_engine/semantic_audit/graph/analysis/impact.py",
  "audit_engine/semantic_audit/graph/analysis/intent_capture.py",
  "audit_engine/semantic_audit/graph/analysis/path.py",
  "audit_engine/semantic_audit/graph/analysis/structural.py",
  "audit_engine/semantic_audit/graph/analysis/traversal.py",
  "audit_engine/semantic_audit/graph/backend/adapter_interface.py",
  "audit_engine/semantic_audit/graph/backend/adapter_traversal.py",
  "audit_engine/semantic_audit/graph/backend/networkx_traversal.py",
  "audit_engine/semantic_audit/graph/backend/scipy_adapter.py",
  "audit_engine/semantic_audit/graph/persistent_domain_state.py",
  "audit_engine/semantic_audit/graph/service.py",
  "audit_engine/semantic_audit/high_assurance/external_solver.py",
  "audit_engine/semantic_audit/high_assurance/validation_evidence_store.py",
  "audit_engine/semantic_audit/high_assurance/verification_bridge.py",
  "audit_engine/semantic_audit/rules/execution.py",
  "audit_engine/semantic_audit/verification/__init__.py",
  "docs/audit-engine/regression-campaign/profile_p6f1_workload.py",
  "docs/audit-engine/regression-campaign/profile_p6f1b_workload.py",
  "docs/audit-engine/regression-campaign/profile_p6f3c_workload.py",
  "graph_engine/algorithms/bounded_traversal.py",
  "graph_engine/model/semantic_graph.py",
  "processing/document_quality_report.py",
  "providers/cloudflare.py",
  "providers/openai_compatible.py",
  "scripts/audit_stage5_targeted.py",
  "tests/semantic_audit/test_ae131_protected_contracts.py",
  "tests/semantic_audit/test_ae32c_endpoint_negotiation.py",
  "tests/semantic_audit/test_ae32c_final_shape_feedback.py",
  "tests/semantic_audit/test_ae32c_investigator.py",
  "tests/semantic_audit/test_ae32c_native_response_tool_integration.py",
  "tests/semantic_audit/test_ae32c_operational_failure_modes.py",
  "tests/semantic_audit/test_ae32c_patch4_incident_evaluation.py",
  "tests/semantic_audit/test_ae32c_phase_e1_reliability.py",
  "tests/semantic_audit/test_ae32c_phase_e2_coverage.py",
  "tests/semantic_audit/test_ae32c_provider_response_bridge.py",
  "tests/semantic_audit/test_ae32c_validation_gate.py",
  "tests/semantic_graph/test_ae32b_verified_projection_integration.py",
  "tests/semantic_graph/test_ae32c_ae32b_projection_orchestrator.py",
  "tests/semantic_graph/test_ae32c_decision_frame.py",
  "tests/semantic_graph/test_ae32c_graph_rule_candidate_assessment.py",
  "tests/semantic_graph/test_ae32c_graph_rule_engine.py",
  "tests/semantic_graph/test_ae32c_graph_rule_finding_candidates.py",
  "tests/semantic_graph/test_ae32c_graph_snapshot_v2.py",
  "tests/semantic_graph/test_ae32c_source_scope_inventory.py",
  "tests/semantic_graph/test_ae32c_trusted_publisher.py",
  "tests/semantic_graph/test_e83_multi_backend_traversal.py",
  "tests/semantic_graph/test_gb01_optional_native_backends.py",
  "tests/semantic_graph/test_m7510_coverage_dossier.py",
  "tests/semantic_graph/test_m7511_dossier_verification.py",
  "tests/semantic_graph/test_m7514_execution_obligation_reconciliation.py",
  "tests/semantic_graph/test_m7516_semantic_qualification.py",
  "tests/semantic_graph/test_m7518_qualification_reconciliation_store.py",
  "tests/semantic_graph/test_m7519_qualification_reconciliation_currentness.py",
  "tests/semantic_graph/test_m7520_qualification_consumer_gate.py",
  "tests/semantic_graph/test_m7521_qualification_reconciliation_consumer.py",
  "tests/semantic_graph/test_m7525_cross_store_consistency.py",
  "tests/semantic_graph/test_m7542_projection_verifier.py",
  "tests/semantic_graph/test_m758_epistemic_coverage.py",
  "tests/semantic_graph/test_m75_epistemic_provenance.py",
  "tests/semantic_graph/test_m75_epistemic_store.py",
  "tests/semantic_graph/test_m7_5_38_a4_authoritative_ledger.py",
  "tests/semantic_graph/test_m7_5_38_a4_github_provenance.py",
  "tests/semantic_graph/test_m7_5_38_a4_github_store.py",
  "tests/semantic_graph/test_m7_5_38_git_ledger.py",
  "tests/semantic_graph/test_snap_worker_adapter.py",
  "tests/semantic_high_assurance/test_validation_evidence_store.py",
  "tests/structural_organization/_f2k5d_neutral_prototype.py",
  "tests/structural_organization/oi10_r3e5_installed_probe.py",
  "tests/structural_organization/test_f2g3_detached_binding.py",
  "tests/structural_organization/test_f2g3_r2_verification_boundary.py",
  "tests/structural_organization/test_f2h3_operation_bridge.py",
  "tests/structural_organization/test_f2i2_selector_preparation_contract.py",
  "tests/structural_organization/test_f2k6b2_correction_candidates.py",
  "tests/structural_organization/test_f2k6b2d2a_unified_producer.py",
  "tests/structural_organization/test_f2k6d2_native_integrity.py",
  "tests/structural_organization/test_oi10_r3e4_envelope_lifecycle.py",
  "tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py",
  "tests/test_ae32c_provider_compatibility_smoke.py",
  "tests/test_authoring_math_integrity.py",
  "tests/test_cloudflare_native_tool_calls.py",
  "writing/dynamic_writer.py",
  "writing/policy_dynamic_writer.py"
])

def p7_1d_18_evidence(full,contexts,instance,receiver,scans):
    assert [r[:2] for r in full]==[r[:2] for r in instance]==[r[:2] for r in receiver]==[r[:2] for r in scans]
    assert triage_digest(instance)=="374e727f9ccbf752183b678056baa4c47c9407754717875807ecf653a2e957e7"
    assert triage_digest(receiver)=="1e6ca1fe8c149a318f9fec1481adf108a8ba49adb935eef80bcadac36e866162"
    paths=p7_1d_18_base_paths(full,contexts,scans)
    roots={r[0] for r,rec in zip(instance,receiver) if r[2] or any(c[3] and c[3][2]=="super" for c in rec[3])}
    targets={full[route[0]][0] for r in paths for _,bases in r[2] for _,_,routes in bases for route in routes}
    assert roots | targets == P7_1D_18_SCAN_PATHS and len(roots)==96 and len(P7_1D_18_SCAN_PATHS)==100
    projected=p7_1d_18_project(scans,paths)
    counts=p7_1d_18_counts(scans,paths,projected)
    assert counts=={"files":1465,"root_files":96,"catalog_files":98,"catalog_classes":248,"target_classes":131,"explicit_base_expressions":61,"unique_base_candidates":19,"override_spelling_links":48,"self_sites":70,"self_sites_with_base_candidates":0,"super_sites":51,"prior_selected_super_sites":10,"single_base_super_candidates":28}
    hashes=[triage_digest(value) for value in (scans,paths,projected)]
    assert hashes==["c5ec9ec69ecdfc4876f6fad71d9c9cb5cecd4ca2a89318f0321454e905bb4fcc","81fc412d756f19bf6df287f5930a8ee9f78690e562c8528d971a58782fd876a2","c07860725c0203884aedb81d794dfd2ab2bccaf223671ac621db869ffdd32fbf"]
    payload=[[*s[:2],*s[2:],p[2],*q[2:]] for s,p,q in zip(scans,paths,projected)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.18/inheritance-super-provenance/v1",
             "counts":counts,"independently_replayed_union_files":100,
             "scan_sha256":hashes[0],"base_path_sha256":hashes[1],"projection_sha256":hashes[2],
             "shard_sha256":[json.loads(e)["sha256"] for e in shards],
             "runtime_binding_proven":False,"mro_resolved":False}
    return summary,shards



def p7_1d_19_c3_merge(sequences):
    pending=[list(s) for s in sequences if s]
    result=[]
    while pending:
        head=next((s[0] for s in pending if all(s[0] not in t[1:] for t in pending)),None)
        if head is None:
            return None
        result.append(head)
        pending=[s[1:] if s[0]==head else s for s in pending]
        pending=[s for s in pending if s]
    return result


def p7_1d_19_closure(scans,paths,projected):
    # Work on lexical identities, never on imported executable classes.
    classes={(i,ci):c for i,r in enumerate(scans) for ci,c in enumerate(r[2])}
    direct={}
    for i,r in enumerate(projected):
        for ci,bs,_ in r[2]:
            assert (i,ci) in classes
            direct[i,ci]=[tuple(b[2]) if b[2] is not None else None for b in bs]
    assert set(direct)==set(classes)
    cache={};active=set();root=(-1,-1)
    def visit(key):
        if key in cache:
            return cache[key]
        if key in active:
            return ("cycle",[])
        c=classes[key]; bases=direct[key]
        if c[2] or c[4] or c[5]:
            value=("scope_decorator_or_keyword_boundary",[])
        elif any(b is None for b in bases):
            value=("unresolved_direct_base",[])
        elif len(set(bases))!=len(bases):
            value=("duplicate_direct_base",[])
        elif not bases:
            value=("lexical_order_candidate",[key,root])
        else:
            active.add(key)
            parents=[visit(b) for b in bases]
            active.remove(key)
            if any(s!="lexical_order_candidate" for s,_ in parents):
                value=("ancestor_boundary",[])
            else:
                merged=p7_1d_19_c3_merge([seq for _,seq in parents]+[bases])
                value=("inconsistent_c3_order",[]) if merged is None else ("lexical_order_candidate",[key,*merged])
        cache[key]=value
        return value
    def first_method(order,name):
        for key in order:
            if key==root:
                # The implicit root is not an inspected class.
                return ["implicit_root_uninspected",[]]
            matches=[m for m,x in enumerate(classes[key][6]) if x[1]==name]
            if matches:
                refs=[[key[0],key[1],m] for m in matches]
                return ["unique_method_spelling_candidate" if len(matches)==1 else "duplicate_method_spelling",refs]
        return ["no_method_spelling_in_catalog",[]]
    output=[]
    for i,r in enumerate(scans):
        clsrows=[];selfrows=[];supers=[]
        for ci,c in enumerate(r[2]):
            status,order=visit((i,ci))
            clsrows.append([ci,status,[list(k) for k in order]])
        for span,name,ci,mode in r[5]:
            status,order=visit((i,ci))
            result=first_method(order,name) if status=="lexical_order_candidate" and mode=="plain_instance_spelling" else ["order_or_receiver_boundary",[]]
            selfrows.append([span,ci,*result])
        for span,name,_,selected,ci,owner,mode,args,kwargs in r[4]:
            result=["order_or_receiver_boundary",[]]
            if ci is not None and not args and not kwargs and mode=="plain_instance_spelling":
                status,order=visit((i,ci))
                if status=="lexical_order_candidate":
                    result=first_method(order[1:],name)
            supers.append([span,ci,selected,*result])
        output.append([*r[:2],clsrows,selfrows,supers])
    return output


def p7_1d_19_counts(scans,paths,projected,closure):
    counts=Counter(files=len(scans),catalog_classes=sum(len(r[2]) for r in scans),
                   base_expressions=sum(len(b) for r in paths for _,b in r[2]),
                   unique_base_candidates=sum(x[2] is not None for r in projected for _,bs,_ in r[2] for x in bs))
    for r in closure:
        for _,status,order in r[2]:
            counts["class_"+status]+=1
            if len(order)>2: counts["class_order_with_explicit_ancestor"]+=1
        for _,_,status,_ in r[3]:counts["self_"+status]+=1
        for _,_,_,status,_ in r[4]:counts["super_"+status]+=1
    return dict(counts)


def p7_1d_19_catalog(path,blob,tree,parents,prior):
    # Reuse the already parsed source and the pinned catalog where available.
    if path in P7_1D_18_SCAN_PATHS:
        catalog=prior[2]
    else:
        catalog=p7_1d_18_scan(path,blob,tree,parents,[path,blob,[],[]],[path,blob,[],[]],True)[2]
    # Separate traversal validates identity and direct method membership of the
    # discovery catalog, including classes nested in functions and controls.
    class Census(ast.NodeVisitor):
        def __init__(self):self.rows=[]
        def visit_ClassDef(self,node):
            self.rows.append([alias_span(node),node.name,
                [[alias_span(m),m.name] for m in node.body if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef))]])
            self.generic_visit(node)
    v=Census();v.visit(tree)
    expected=sorted(v.rows,key=lambda c:c[0][1:])
    assert expected==[[c[0],c[1],[[m[0],m[1]] for m in c[6]]] for c in catalog]
    return [path,blob,catalog]

def test_p7_1d_19_c3_diamond_and_inconsistent():
    a,b,c,d,o=(0,0),(0,1),(0,2),(0,3),(-1,-1)
    assert p7_1d_19_c3_merge([[b,a,o],[c,a,o],[b,c]])==[b,c,a,o]
    assert p7_1d_19_c3_merge([[b,c,a,o],[c,b,a,o],[b,c]]) is None
    assert p7_1d_19_c3_merge([[d,b,c,a,o],[d]])==[d,b,c,a,o]


def test_p7_1d_19_scope_and_unresolved_boundaries():
    tree=ast.parse("class A(Missing): pass\nclass B(A): pass\n@decorate\nclass C: pass\nclass D: pass\n")
    scan=p7_1d_18_scan("a.py","a",tree,p7_1d_7_parent_index(tree),["a.py","a",[],[]],["a.py","a",[],[]],True)
    scan[3]=list(range(len(scan[2])))
    s=[scan];paths=p7_1d_18_base_paths([["a.py","a",[]]],[["a.py","a",[]]],s)
    result=p7_1d_19_closure(s,paths,p7_1d_18_project(s,paths))
    assert [r[1] for r in result[0][2]]==["unresolved_direct_base","ancestor_boundary","scope_decorator_or_keyword_boundary","lexical_order_candidate"]


def test_p7_1d_19_catalog_nested_and_direct_method_membership():
    tree=ast.parse("class A:\n def f(self):\n  class B:\n   async def g(self): pass\n if flag:\n  def h(self): pass\n")
    row=p7_1d_19_catalog("fixture.py","x",tree,p7_1d_7_parent_index(tree),["fixture.py","x",[]])
    assert [c[1] for c in row[2]]==["A","B"]
    assert [[m[1] for m in c[6]] for c in row[2]]==[["f"],["g"]]

def p7_1d_19_evidence(full,contexts,scans,catalogs):
    assert [r[:2] for r in full]==[r[:2] for r in scans]==[r[:2] for r in catalogs]
    assert triage_digest(scans)=="c5ec9ec69ecdfc4876f6fad71d9c9cb5cecd4ca2a89318f0321454e905bb4fcc"
    assert all(c[2]==s[2] for c,s in zip(catalogs,scans) if s[0] in P7_1D_18_SCAN_PATHS)
    assert len(catalogs)==1465
    expanded=[[*r[:3],list(range(len(r[2]))),r[4],r[5]] for r in scans]
    paths=p7_1d_18_base_paths(full,contexts,expanded)
    projected=p7_1d_18_project(expanded,paths)
    closure=p7_1d_19_closure(expanded,paths,projected)
    counts=p7_1d_19_counts(expanded,paths,projected,closure)
    assert counts=={"files":1465,"catalog_classes":248,"base_expressions":109,"unique_base_candidates":32,"class_unresolved_direct_base":68,"class_scope_decorator_or_keyword_boundary":74,"class_lexical_order_candidate":99,"self_unique_method_spelling_candidate":10,"super_order_or_receiver_boundary":30,"class_ancestor_boundary":7,"class_order_with_explicit_ancestor":11,"super_unique_method_spelling_candidate":21,"self_order_or_receiver_boundary":60}
    hashes=[triage_digest(value) for value in (paths,projected,closure)]
    assert hashes==["01d9836b1e9035c65041c322ba3a946470287dd3da648577d7b397be7f8e9c99","322dd5a000c0626d8a9a55f331e5dd5fbd0d911d22dae9a525af8758f1609fbf","2a6a74af81fdcdf92947b7f31d9eb70eae33486b769ef7d5d1bbf855211a7bf8"]
    # All-file catalog is discovery evidence bound to frozen Git identities.
    # Do not claim independent external source replay for newly examined files.
    discovery={"files":len(catalogs),"files_with_classes":sum(bool(r[2]) for r in catalogs),
               "classes":sum(len(r[2]) for r in catalogs),
               "base_expressions":sum(len(c[3]) for r in catalogs for c in r[2]),
               "direct_class_methods":sum(len(c[6]) for r in catalogs for c in r[2]),
               "scope_counts":dict(Counter("nested" if c[2] else "top_level_lexical" for r in catalogs for c in r[2]))}
    assert discovery["classes"]>=counts["catalog_classes"]
    assert discovery["files_with_classes"]>=98
    payload=[[*c, p[2], q[2], *z[2:]] for c,p,q,z in zip(catalogs,paths,projected,closure)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.19/lexical-c3-and-class-discovery/v1",
             "bounded_counts":counts,"discovery_counts":discovery,
             "bounded_paths_sha256":hashes[0],"bounded_projection_sha256":hashes[1],
             "bounded_closure_sha256":hashes[2],"catalog_sha256":triage_digest(catalogs),
             "discovery_counts_pre_pinned":False,"runtime_dispatch_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards



def p7_1d_20_expand(catalogs,prior):
    assert [r[:2] for r in catalogs]==[r[:2] for r in prior]
    assert all(c[2]==r[2] for c,r in zip(catalogs,prior) if c[0] in P7_1D_18_SCAN_PATHS)
    return [[*c,list(range(len(c[2]))),r[4],r[5]] for c,r in zip(catalogs,prior)]


def p7_1d_20_sites(path,blob,tree,parents,catalog,prior):
    assert catalog[:2]==prior[:2]==[path,blob]
    ids={tuple(c[0]):i for i,c in enumerate(catalog[2])}
    selected={tuple(s[0]) for s in prior[4] if s[3]}
    self_sites=[];supers=[]
    # Only direct syntactic receiver forms; nested/indirect scopes and aliases
    # are not promoted to runtime receiver binding.
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call) or not isinstance(node.func,ast.Attribute):
            continue
        obj=node.func.value
        direct_self=isinstance(obj,ast.Name) and obj.id=="self"
        super_form=isinstance(obj,ast.Call) and p7_1d_dotted(obj.func)=="super"
        if not (direct_self or super_form):
            continue
        span=alias_span(node)
        cls,method=p7_1d_17_owner(node,parents)
        ci=ids[tuple(alias_span(cls))] if cls is not None else None
        mode=p7_1d_17_method(method)[6] if method is not None else "outside_direct_class_method"
        if direct_self and ci is not None:
            self_sites.append([span,node.func.attr,ci,mode])
        elif super_form:
            supers.append([span,node.func.attr,alias_span(obj),tuple(span) in selected,
                           ci,alias_span(method) if method is not None else None,
                           mode,len(obj.args),len(obj.keywords)])
    self_sites.sort(key=lambda s:s[0][1:])
    supers.sort(key=lambda s:s[0][1:])
    assert all(s in self_sites for s in prior[5])
    assert all(s in supers for s in prior[4])
    assert {tuple(s[0]) for s in supers if s[3]}==selected
    return [path,blob,supers,self_sites]


def p7_1d_20_site_counts(closure):
    counts=Counter(files=len(closure))
    for r in closure:
        for _,_,status,_ in r[3]: counts["self_"+status]+=1
        for _,_,selected,status,_ in r[4]:
            counts["super_"+status]+=1
            counts["prior_selected_super"]+=bool(selected)
    counts["self_sites"]=sum(len(r[3]) for r in closure)
    counts["super_sites"]=sum(len(r[4]) for r in closure)
    counts["files_with_sites"]=sum(bool(r[3] or r[4]) for r in closure)
    return dict(counts)


def test_p7_1d_20_all_catalog_cross_file_base():
    a=ast.parse("class A:\n def f(self): pass\n")
    b=ast.parse("from a import A\nclass B(A):\n def f(self): return super().f()\n")
    cats=[];prior=[]
    for path,t in [("a.py",a),("b.py",b)]:
        empty=[path,path,[],[],[],[]]
        prior.append(empty)
        cats.append(p7_1d_18_scan(path,path,t,p7_1d_7_parent_index(t),[path,path,[],[]],[path,path,[],[]],True)[:3])
    expanded=p7_1d_20_expand(cats,prior)
    span=["ImportFrom",1,0,1,15]
    rec=["import",span,0,"a.A",None,"absolute_spelling","other",[0,"a","A"]]
    full=[["a.py","a.py",[]],["b.py","b.py",[[rec,["from_member_of_module_path_candidate",[],["a.py"]]]]]]
    ctx=[["a.py","a.py",[]],["b.py","b.py",[[span,0,[]]]]]
    paths=p7_1d_18_base_paths(full,ctx,expanded)
    project=p7_1d_18_project(expanded,paths)
    sites=p7_1d_20_sites("b.py","b.py",b,p7_1d_7_parent_index(b),cats[1],prior[1])
    expanded[1][4:]=sites[2:]
    result=p7_1d_19_closure(expanded,paths,project)
    assert result[1][2]==[[0,"lexical_order_candidate",[[1,0],[0,0],[-1,-1]]]]
    assert result[1][4][0][3:]==["unique_method_spelling_candidate",[[0,0,0]]]


def test_p7_1d_20_direct_receiver_scope_and_preservation():
    t=ast.parse("class A:\n def f(self):\n  self.g()\n  def nested(): self.g()\n  return super().g()\nsuper().g()\n")
    p=p7_1d_7_parent_index(t);empty=["fixture.py","x",[],[],[],[]]
    cat=p7_1d_18_scan("fixture.py","x",t,p,["fixture.py","x",[],[]],["fixture.py","x",[],[]],True)[:3]
    row=p7_1d_20_sites("fixture.py","x",t,p,cat,empty)
    assert len(row[3])==1 and len(row[2])==2
    assert row[2][1][4] is None
    prior=[*empty[:4],row[2][:1],row[3]]
    prior[4][0][3]=True
    assert p7_1d_20_sites("fixture.py","x",t,p,cat,prior)[2][0][3] is True


def test_p7_1d_20_ambiguous_base_remains_unresolved():
    t=ast.parse("class A: pass\nclass A: pass\nclass B(A): pass\n")
    p=p7_1d_7_parent_index(t);empty=["fixture.py","x",[],[],[],[]]
    cat=p7_1d_18_scan("fixture.py","x",t,p,["fixture.py","x",[],[]],["fixture.py","x",[],[]],True)[:3]
    expanded=p7_1d_20_expand([cat],[empty])
    paths=p7_1d_18_base_paths([["fixture.py","x",[]]],[["fixture.py","x",[]]],expanded)
    projected=p7_1d_18_project(expanded,paths)
    assert len(projected[0][2][2][1][0][1])==2
    assert p7_1d_19_closure(expanded,paths,projected)[0][2][2][1]=="unresolved_direct_base"

def p7_1d_20_evidence(full,contexts,prior,catalogs,sites):
    assert [r[:2] for r in full]==[r[:2] for r in prior]==[r[:2] for r in catalogs]==[r[:2] for r in sites]
    assert len(full)==1465
    assert triage_digest(catalogs)=="19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e"
    expanded=p7_1d_20_expand(catalogs,prior)
    paths=p7_1d_18_base_paths(full,contexts,expanded)
    projected=p7_1d_18_project(expanded,paths)
    closure=p7_1d_19_closure(expanded,paths,projected)
    counts=p7_1d_19_counts(expanded,paths,projected,closure)
    assert counts=={"files":1465,"catalog_classes":1040,"base_expressions":471,"unique_base_candidates":70,"class_scope_decorator_or_keyword_boundary":419,"class_lexical_order_candidate":266,"class_order_with_explicit_ancestor":16,"class_unresolved_direct_base":327,"class_ancestor_boundary":28,"self_unique_method_spelling_candidate":10,"super_order_or_receiver_boundary":30,"super_unique_method_spelling_candidate":21,"self_order_or_receiver_boundary":60}
    hashes=[triage_digest(value) for value in (paths,projected,closure)]
    assert hashes==["8c19a04d4c640d5f11c8268252f0d97dd19cc40a105bef67ceebd3bb297f8145","28c0e1cc93ef30264500e415cc7c951fa62301ad34ddfe9f33c565ec4dc2f35e","f7f747cb2bbed851f3dc7de67b99cf2382c103110a02373de17edcafa9a409b5"]
    bounded=[[*r[:3],list(range(len(r[2]))),r[4],r[5]] for r in prior]
    bp=p7_1d_18_base_paths(full,contexts,bounded)
    bproj=p7_1d_18_project(bounded,bp)
    bc=p7_1d_19_closure(bounded,bp,bproj)
    assert triage_digest(bc)=="2a6a74af81fdcdf92947b7f31d9eb70eae33486b769ef7d5d1bbf855211a7bf8"
    assert all(c==closure[i][2][c[0]] for i,r in enumerate(bc) for c in r[2])
    assert all(r[3:]==q[3:] for r,q in zip(bc,closure))
    # Broad source census is a new discovery, not a pre-pinned replay.
    for r,old in zip(sites,prior):
        assert all(s in r[2] for s in old[4]) and all(s in r[3] for s in old[5])
    broad=[[*e[:4],*r[2:]] for e,r in zip(expanded,sites)]
    broad_closure=p7_1d_19_closure(broad,paths,projected)
    assert all(r[2]==q[2] for r,q in zip(broad_closure,closure))
    for base,new in zip(closure,broad_closure):
        assert all(s in new[3] for s in base[3]) and all(s in new[4] for s in base[4])
    discovery=p7_1d_20_site_counts(broad_closure)
    assert discovery["self_sites"]>=70 and discovery["super_sites"]>=51 and discovery["prior_selected_super"]==10
    payload=[[*p[:2],p[2],q[2],*z[2:],*s[2:],*w[3:]]
             for p,q,z,s,w in zip(paths,projected,closure,sites,broad_closure)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.20/all-class-closure-and-receiver-discovery/v1",
             "all_class_counts":counts,"discovery_counts":discovery,
             "catalog_sha256":triage_digest(catalogs),"path_sha256":hashes[0],
             "projection_sha256":hashes[1],"closure_sha256":hashes[2],
             "preserved_bounded_classes":248,"preserved_prior_self_sites":70,"preserved_prior_super_sites":51,
             "discovery_scan_sha256":triage_digest(sites),"discovery_closure_sha256":triage_digest(broad_closure),
             "discovery_counts_pre_pinned":False,"runtime_dispatch_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards



def p7_1d_21_receiver_candidates(catalogs,projected,sites,closure):
    assert [r[:2] for r in catalogs]==[r[:2] for r in projected]==[r[:2] for r in sites]==[r[:2] for r in closure]
    classes={(fi,ci):c for fi,r in enumerate(catalogs) for ci,c in enumerate(r[2])}
    direct={}
    for fi,r in enumerate(projected):
        for ci,bs,_ in r[2]:
            direct[fi,ci]=[tuple(b[2]) if b[2] is not None else None for b in bs]
    assert set(direct)==set(classes)
    def lookup(key,name,include_local,eligible):
        if key is None:
            return ["owner_boundary",[],[],0]
        # Reachability through unique lexical direct-base candidates only.
        # All matching methods are retained; reachability is not lookup order.
        local=[[key[0],key[1],mi,0] for mi,m in enumerate(classes[key][6]) if m[1]==name] if include_local else []
        seen={key};queue=deque([(key,0)]);ancestors=[];unresolved=0
        while queue:
            node,d=queue.popleft()
            for base in direct[node]:
                if base is None:
                    unresolved+=1
                elif base not in seen:
                    seen.add(base);queue.append((base,d+1))
                    ancestors.extend([base[0],base[1],mi,d+1] for mi,m in enumerate(classes[base][6]) if m[1]==name)
        ancestors.sort(key=lambda m:(m[3],m[:3]))
        if not eligible: status="receiver_form_boundary"
        elif len(local)==1: status="unique_local_class_spelling"
        elif len(local)>1: status="duplicate_local_class_spelling"
        elif len(ancestors)==1: status="unique_known_ancestor_spelling"
        elif ancestors: status="multiple_known_ancestor_spellings"
        else: status="no_known_class_method_spelling"
        return [status,local,ancestors,unresolved]
    out=[]
    for fi,(r,z) in enumerate(zip(sites,closure)):
        self_rows=[];super_rows=[]
        assert len(r[3])==len(z[3]) and len(r[2])==len(z[4])
        for site,old in zip(r[3],z[3]):
            span,name,ci,mode=site
            assert old[:2]==[span,ci]
            result=lookup((fi,ci),name,True,mode=="plain_instance_spelling")
            self_rows.append([span,ci,old[2],*result])
        for site,old in zip(r[2],z[4]):
            span,name,_,selected,ci,owner,mode,args,kwargs=site
            assert old[:3]==[span,ci,selected]
            result=lookup((fi,ci) if ci is not None else None,name,False,mode=="plain_instance_spelling" and args==kwargs==0)
            super_rows.append([span,ci,selected,old[3],*result])
        out.append([*r[:2],self_rows,super_rows])
    return out


def p7_1d_21_counts(rows):
    counts=Counter(files=len(rows),site_files=sum(bool(r[2] or r[3]) for r in rows))
    for r in rows:
        for site in r[2]:
            _,_,old,status,local,ancestor,unresolved=site
            counts["self_"+status]+=1
            if old!="unique_method_spelling_candidate" and status=="unique_local_class_spelling":
                counts["self_additional_unique_local_spelling"]+=1
            if local: counts["self_with_local_spelling"]+=1
            if ancestor: counts["self_with_ancestor_spelling"]+=1
            if unresolved: counts["self_with_unresolved_base_expression"]+=1
        for site in r[3]:
            _,_,_,old,status,local,ancestor,unresolved=site
            counts["super_"+status]+=1
            assert not local
            if ancestor:counts["super_with_ancestor_spelling"]+=1
            if unresolved:counts["super_with_unresolved_base_expression"]+=1
            if old!="unique_method_spelling_candidate" and status=="unique_known_ancestor_spelling":
                counts["super_additional_unique_known_ancestor_spelling"]+=1
    counts["self_sites"]=sum(len(r[2]) for r in rows)
    counts["super_sites"]=sum(len(r[3]) for r in rows)
    return dict(counts)


def p7_1d_21_extended_sites(path,blob,tree,parents,catalog):
    # Discovery of direct cls and dotted self/cls prefixes, separate from
    # already pinned self and super populations. No attribute type inference.
    assert catalog[:2]==[path,blob]
    ids={tuple(c[0]):i for i,c in enumerate(catalog[2])}
    rows=[]
    for n in ast.walk(tree):
        if not isinstance(n,ast.Call) or not isinstance(n.func,ast.Attribute):
            continue
        dotted=p7_1d_dotted(n.func.value)
        if not dotted or not (dotted=="cls" or dotted.startswith("self.") or dotted.startswith("cls.")):
            continue
        cls,method=p7_1d_17_owner(n,parents)
        if cls is None:continue
        ci=ids[tuple(alias_span(cls))]
        rows.append([alias_span(n),dotted,n.func.attr,ci,alias_span(method),p7_1d_17_method(method)[6]])
    rows.sort(key=lambda x:x[0][1:])
    assert len({tuple(r[0]) for r in rows})==len(rows)
    return [path,blob,rows]

def test_p7_1d_21_local_spelling_despite_order_boundary():
    t=ast.parse("@wrap\nclass A(Missing):\n def f(self): return self.g()\n def g(self): pass\n")
    par=p7_1d_7_parent_index(t);empty=["fixture.py","x",[],[],[],[]]
    cat=p7_1d_18_scan("fixture.py","x",t,par,["fixture.py","x",[],[]],["fixture.py","x",[],[]],True)[:3]
    scans=p7_1d_20_expand([cat],[empty]);paths=p7_1d_18_base_paths([["fixture.py","x",[]]],[["fixture.py","x",[]]],scans)
    projected=p7_1d_18_project(scans,paths);site=p7_1d_20_sites("fixture.py","x",t,par,cat,empty)
    scans[0][4:]=site[2:]
    closure=p7_1d_19_closure(scans,paths,projected)
    row=p7_1d_21_receiver_candidates([cat],projected,[site],closure)[0][2][0]
    assert row[2:]==["order_or_receiver_boundary","unique_local_class_spelling",[[0,0,1,0]],[],1]


def test_p7_1d_21_ancestor_candidates_no_mro_claim():
    t=ast.parse("class A:\n def f(self): pass\nclass B:\n def f(self): pass\nclass C(A,B,Missing):\n def g(self): return super().f()\n def h(self): return super(C,self).f()\n")
    par=p7_1d_7_parent_index(t);empty=["fixture.py","x",[],[],[],[]]
    cat=p7_1d_18_scan("fixture.py","x",t,par,["fixture.py","x",[],[]],["fixture.py","x",[],[]],True)[:3]
    scans=p7_1d_20_expand([cat],[empty]);paths=p7_1d_18_base_paths([["fixture.py","x",[]]],[["fixture.py","x",[]]],scans)
    projected=p7_1d_18_project(scans,paths);site=p7_1d_20_sites("fixture.py","x",t,par,cat,empty)
    scans[0][4:]=site[2:]
    closure=p7_1d_19_closure(scans,paths,projected)
    result=p7_1d_21_receiver_candidates([cat],projected,[site],closure)[0][3]
    assert result[0][4:]==["multiple_known_ancestor_spellings",[],[[0,0,0,1],[0,1,0,1]],1]
    assert result[1][4]=="receiver_form_boundary"


def test_p7_1d_21_extended_receiver_scope():
    t=ast.parse("class A:\n @classmethod\n def f(cls):\n  cls.g()\n  cls.field.g()\n def h(self):\n  self.field.g()\n  self.g()\n  def nested(): self.field.g()\n")
    par=p7_1d_7_parent_index(t)
    cat=p7_1d_18_scan("fixture.py","x",t,par,["fixture.py","x",[],[]],["fixture.py","x",[],[]],True)[:3]
    result=p7_1d_21_extended_sites("fixture.py","x",t,par,cat)
    assert [r[1] for r in result[2]]==["cls","cls.field","self.field"]
    assert [r[-1] for r in result[2]]==["classmethod_spelling","classmethod_spelling","plain_instance_spelling"]

def p7_1d_21_evidence(catalogs,all_class_shards,extended):
    # Consume the exact previously qualified all-class transport, not a second
    # loosely coupled source scan or a changed historical contract.
    rows=[r for shard in all_class_shards for r in json.loads(decode_mutation_transport(json.loads(shard)))]
    assert len(rows)==len(catalogs)==len(extended)==1465
    assert [r[:2] for r in rows]==[r[:2] for r in catalogs]==[r[:2] for r in extended]
    assert triage_digest(catalogs)=="19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e"
    projected=[[*r[:2],r[3]] for r in rows]
    sites=[[*r[:2],*r[7:9]] for r in rows]
    closure=[[*r[:2],r[4],*r[9:11]] for r in rows]
    assert triage_digest(projected)=="06febe463e03a6d1ab35af9ee39397e7beb9e6004222a668d4674479d4480d90"
    assert triage_digest(sites)=="bdb5c16d5ad0de32e66d5f9330cae1643aadf9e908a7b9f2717590d2faca85ed"
    assert triage_digest(closure)=="cd2ae2b52466712f9ca8d3923211bece087d9140437eb2a8226902298928047a"
    candidates=p7_1d_21_receiver_candidates(catalogs,projected,sites,closure)
    counts=p7_1d_21_counts(candidates)
    assert counts=={"files":1465,"site_files":197,"self_unique_local_class_spelling":1917,"self_with_local_spelling":1921,"super_unique_known_ancestor_spelling":33,"super_with_ancestor_spelling":40,"self_additional_unique_local_spelling":978,"self_with_unresolved_base_expression":2959,"self_no_known_class_method_spelling":2064,"super_no_known_class_method_spelling":41,"super_with_unresolved_base_expression":48,"self_receiver_form_boundary":4,"self_with_ancestor_spelling":10,"super_multiple_known_ancestor_spellings":7,"self_unique_known_ancestor_spelling":6,"super_additional_unique_known_ancestor_spelling":9,"super_receiver_form_boundary":1,"self_sites":3991,"super_sites":82}
    assert triage_digest(candidates)=="b17f1c9b55e8d4f0f34c6d49cd836ef10936a3406a007faac9d2d68eb1dc3b72"
    discovery=Counter(files=len(extended),files_with_sites=sum(bool(r[2]) for r in extended))
    for ext,old,cat in zip(extended,sites,catalogs):
        known={tuple(s[0]) for s in old[2]+old[3]}
        for span,dotted,name,ci,method,mode in ext[2]:
            assert tuple(span) not in known
            assert 0<=ci<len(cat[2])
            assert any(m[0]==method for m in cat[2][ci][6])
            discovery["direct_cls" if dotted=="cls" else "self_attribute" if dotted.startswith("self.") else "cls_attribute"]+=1
            discovery["mode_"+mode]+=1
    discovery["sites"]=sum(len(r[2]) for r in extended)
    payload=[[*r,x[2]] for r,x in zip(candidates,extended)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.21/receiver-spelling-and-attribute-discovery/v1",
             "qualification_counts":counts,"discovery_counts":dict(discovery),
             "candidate_sha256":triage_digest(candidates),"extended_scan_sha256":triage_digest(extended),
             "discovery_counts_pre_pinned":False,"runtime_dispatch_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards



def p7_1d_22_prior_events(catalogs,instances):
    assert [r[:2] for r in catalogs]==[r[:2] for r in instances]
    output=[]
    for cat,ins in zip(catalogs,instances):
        ids={tuple(c[0]):i for i,c in enumerate(cat[2])}
        events=[]
        for c in ins[2]:
            ci=ids[tuple(c[0])]
            methods={tuple(m[0]):i for i,m in enumerate(cat[2][ci][6])}
            for e in c[4]:
                mi=methods[tuple(c[3][e[3]][0])]
                events.append([ci,*e[:3],mi,*e[4:]])
        events.sort(key=lambda e:(e[0],e[3][1:],e[2][1:],e[1],e[5]))
        output.append([*cat[:2],events])
    return output


def p7_1d_22_field_scan(path,blob,tree,parents,catalog,extended):
    assert [path,blob]==catalog[:2]==extended[:2]
    prefixes={}
    for span,dotted,name,ci,method,mode in extended[2]:
        parts=dotted.split(".")
        prefixes.setdefault(ci,set()).update(".".join(parts[:end]) for end in range(2,len(parts)+1))
    if not any(prefixes.values()):return [path,blob,[]]
    ids={tuple(c[0]):i for i,c in enumerate(catalog[2])}
    methods=[{tuple(m[0]):i for i,m in enumerate(c[6])} for c in catalog[2]]
    events=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign):targets,value,kind,annotation=n.targets,n.value,"assign",None
        elif isinstance(n,ast.AnnAssign):targets,value,kind,annotation=[n.target],n.value,"annotated_assign",n.annotation
        elif isinstance(n,ast.AugAssign):targets,value,kind,annotation=[n.target],n.value,"augmented_assign",None
        elif isinstance(n,ast.Delete):targets,value,kind,annotation=n.targets,None,"delete",None
        else:continue
        for target in targets:
            spelling=p7_1d_dotted(target)
            if not spelling or not (spelling.startswith("self.") or spelling.startswith("cls.")):continue
            cls,method=p7_1d_17_owner(n,parents)
            if cls is None:continue
            ci=ids[tuple(alias_span(cls))]
            if spelling not in prefixes.get(ci,set()):continue
            mi=methods[ci][tuple(alias_span(method))]
            signature=p7_1d_17_method(method)
            params={p[0] for p in signature[3] if p[1] in {"posonly","positional","kwonly"}}
            shape=p7_1d_14_shape(value)
            parameter=(shape[1] if shape and shape[0]=="Name" and shape[1] in params and shape[1]!=signature[4] else None)
            events.append([ci,spelling,alias_span(target),alias_span(n),mi,kind,shape,
                           p7_1d_14_shape(annotation),p7_1d_11_call_context(n,parents),parameter])
    events.sort(key=lambda e:(e[0],e[3][1:],e[2][1:],e[1],e[5]))
    return [path,blob,events]


def p7_1d_22_field_project(catalogs,extended,events):
    assert [r[:2] for r in catalogs]==[r[:2] for r in extended]==[r[:2] for r in events]
    output=[]
    for cat,ext,ev in zip(catalogs,extended,events):
        by_class={}
        for ei,e in enumerate(ev[2]):by_class.setdefault(e[0],[]).append((ei,e))
        result=[]
        for span,dotted,name,ci,method,mode in ext[2]:
            own=cat[2][ci]
            methods=own[6]
            local=[mi for mi,m in enumerate(methods) if m[1]==name] if dotted=="cls" else []
            exact=[];prefix=[];earlier=[];inject=[];deletes=[]
            for ei,e in by_class.get(ci,[]):
                if dotted==e[1]:exact.append(ei)
                elif dotted.startswith(e[1]+"."):prefix.append(ei)
                else:continue
                if methods[e[4]][0]==method and e[3][3:]<=span[1:3]:earlier.append(ei)
                if e[5]=="delete":deletes.append(ei)
                if (methods[e[4]][1]=="__init__" and e[5] in {"assign","annotated_assign"}
                    and e[9] is not None and e[1].startswith("self.")):
                    inject.append(ei)
            # Counts are lexical event candidates; earlier source position is
            # not a reaching definition and constructor input is not a type.
            result.append([span,ci,dotted,mode,local,exact,prefix,earlier,inject,deletes])
        output.append([*ext[:2],result])
    return output


def p7_1d_22_counts(events,projected):
    counts=Counter(files=len(projected),files_with_sites=sum(bool(r[2]) for r in projected),
                   event_files=sum(bool(r[2]) for r in events),events=sum(len(r[2]) for r in events))
    for r in projected:
        for span,ci,dotted,mode,local,exact,prefix,earlier,inject,deletes in r[2]:
            counts["sites"]+=1
            if dotted=="cls":
                counts["direct_cls_sites"]+=1
                counts["cls_with_unique_own_spelling"]+=len(local)==1
                continue
            counts["attribute_sites"]+=1
            if exact:counts["exact_event_sites"]+=1
            if prefix:counts["prefix_event_sites"]+=1
            if exact or prefix:counts["any_event_sites"]+=1
            else:counts["no_known_event_sites"]+=1
            if earlier:counts["same_method_earlier_event_sites"]+=1
            if inject:counts["constructor_parameter_event_sites"]+=1
            if deletes:counts["delete_event_sites"]+=1
            counts["exact_links"]+=len(exact);counts["prefix_links"]+=len(prefix)
    return dict(counts)

def p7_1d_22_fixture(source):
    t=ast.parse(source);p=p7_1d_7_parent_index(t)
    cat=p7_1d_18_scan("fixture.py","x",t,p,["fixture.py","x",[],[]],["fixture.py","x",[],[]],True)[:3]
    ext=p7_1d_21_extended_sites("fixture.py","x",t,p,cat)
    ev=p7_1d_22_field_scan("fixture.py","x",t,p,cat,ext)
    return cat,ext,ev,p7_1d_22_field_project([cat],[ext],[ev])[0]


def test_p7_1d_22_constructor_and_prefix():
    cat,ext,ev,result=p7_1d_22_fixture("class A:\n def __init__(self, dependency): self.field=dependency\n def run(self): self.field.part.call()\n")
    assert len(ev[2])==1 and ev[2][0][9]=="dependency"
    assert result[2][0][5:]==[[],[0],[],[0],[]]


def test_p7_1d_22_scope_earlier_and_delete():
    cat,ext,ev,result=p7_1d_22_fixture("class A:\n def run(self):\n  self.field=make()\n  def nested(): self.field=ignore()\n  self.field.call()\n  del self.field\nclass B:\n def other(self): self.field=ignore()\n")
    assert [e[5] for e in ev[2]]==["assign","delete"]
    assert result[2][0][5:]==[[0,1],[],[0],[],[1]]


def test_p7_1d_22_class_receiver_differentiation():
    cat,ext,ev,result=p7_1d_22_fixture("class A:\n @classmethod\n def f(cls):\n  cls.field=value\n  cls.field.call()\n  cls.g()\n @classmethod\n def g(cls): pass\n def h(self): self.field.call()\n")
    assert len(ev[2])==1 and ev[2][0][1]=="cls.field"
    assert result[2][0][5:]==[[0],[],[0],[],[]]
    assert result[2][1][4]==[1] and result[2][2][5:]==[[],[],[],[],[]]

def p7_1d_22_evidence(catalogs,instances,receiver_candidate_shards,event_scans):
    rows=[r for shard in receiver_candidate_shards for r in json.loads(decode_mutation_transport(json.loads(shard)))]
    assert len(rows)==len(catalogs)==len(instances)==len(event_scans)==1465
    assert [r[:2] for r in rows]==[r[:2] for r in catalogs]==[r[:2] for r in instances]==[r[:2] for r in event_scans]
    extended=[[*r[:2],r[4]] for r in rows]
    assert triage_digest(extended)=="3e1225eaafd777ebe0602013bd9bca24e9f744ab7883e962416e00007fca6af0"
    assert triage_digest([r[:4] for r in rows])=="b17f1c9b55e8d4f0f34c6d49cd836ef10936a3406a007faac9d2d68eb1dc3b72"
    assert triage_digest(catalogs)=="19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e"
    prior=p7_1d_22_prior_events(catalogs,instances)
    baseline=p7_1d_22_field_project(catalogs,extended,prior)
    counts=p7_1d_22_counts(prior,baseline)
    assert counts=={"files":1465,"files_with_sites":188,"event_files":75,"events":126,"sites":1339,"attribute_sites":1333,"no_known_event_sites":731,"exact_links":849,"prefix_links":53,"exact_event_sites":576,"any_event_sites":602,"constructor_parameter_event_sites":13,"same_method_earlier_event_sites":73,"direct_cls_sites":6,"cls_with_unique_own_spelling":6,"prefix_event_sites":26}
    assert triage_digest(prior)=="9c29d9b24a8c7184fa0b1a15e206e6f07adfdc491419e390c3b20d18b27c8b3d"
    assert triage_digest(baseline)=="45fb98cdaae2810266354cae8b297f1cd57914bead9cb75d562d7c6603bc324b"
    # A prior event must survive exact normalization into the all-class IDs.
    for old,new in zip(prior,event_scans):
        assert all(e in new[2] for e in old[2])
    sample_pins={"audit_engine/semantic_audit/ae01/source.py":[5,"57bf9e9a178d47b28b89486f144568ebe21b233e2cc0357a2da67f0b70c1de8a"],"audit_engine/semantic_audit/ae32b/evidence_tools.py":[34,"ec9bf7a73cf173241fa8930c8eddb1debeb16c402d36077fe1dbe33573fc6d2f"],"audit_engine/semantic_audit/ae32c/investigator.py":[22,"132e065573779424add77e088e8b0d6879400cda76438463cd6d2dc1a1f97ee9"],"graph_engine/algorithms/bounded_traversal.py":[6,"74a3a5e1ecf3c76d6b3e19c3429390d6fa45801556bac07806e1efd5c69c5524"]}
    assert {r[0]:[len(r[2]),triage_digest(r)] for r in event_scans if r[0] in sample_pins}==sample_pins
    projected=p7_1d_22_field_project(catalogs,extended,event_scans)
    discovery=p7_1d_22_counts(event_scans,projected)
    assert discovery["sites"]==counts["sites"] and discovery["events"]>=counts["events"]
    for key in ("any_event_sites","exact_links","prefix_links","constructor_parameter_event_sites","same_method_earlier_event_sites"):
        assert discovery[key]>=counts[key]
    payload=[[*p[:2],old[2],b[2],ev[2],p[2]] for old,b,ev,p in zip(prior,baseline,event_scans,projected)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.22/attribute-field-event-provenance/v1",
             "qualification_counts":counts,"discovery_counts":discovery,
             "prior_event_sha256":triage_digest(prior),"baseline_projection_sha256":triage_digest(baseline),
             "field_scan_sha256":triage_digest(event_scans),"field_projection_sha256":triage_digest(projected),
             "independently_source_replayed_sample":sample_pins,
             "discovery_counts_pre_pinned":False,"runtime_dispatch_proven":False,"reaching_definition_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards



def p7_1d_23_parameter_scan(path,blob,tree,catalog,events):
    assert [path,blob]==catalog[:2]==events[:2]
    selected=[(i,e) for i,e in enumerate(events[2]) if e[9] is not None]
    if not selected:return [path,blob,[]]
    nodes={tuple(alias_span(n)):n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    result=[]
    for ei,e in selected:
        method=catalog[2][e[0]][6][e[4]][0]
        signature=p7_1d_17_method(nodes[tuple(method)])
        candidates=[p for p in signature[3] if p[0]==e[9] and p[1] in {"posonly","positional","kwonly"}]
        assert len(candidates)==1
        result.append([ei,method,candidates[0]])
    return [path,blob,result]


def p7_1d_23_origin_routes(full,contexts,catalogs,events,parameters):
    assert [r[:2] for r in full]==[r[:2] for r in contexts]==[r[:2] for r in catalogs]==[r[:2] for r in events]==[r[:2] for r in parameters]
    files={r[0]:i for i,r in enumerate(full)}
    names={}
    for fi,r in enumerate(catalogs):
        for ci,c in enumerate(r[2]):
            if not c[2]:names.setdefault((fi,c[1]),[]).append(ci)
    def lookup(fi,spelling,span,context):
        if not spelling:return []
        routes=[]
        if "." not in spelling:
            for ci in names.get((fi,spelling),[]):
                if catalogs[fi][2][ci][0][1:3]<=span[1:3]:
                    routes.append([fi,ci,"same_file_class_spelling",None,None,None])
        assert len(full[fi][2])==len(contexts[fi][2])
        for (rec,role),(ispan,ordinal,chain) in zip(full[fi][2],contexts[fi][2]):
            assert [rec[1],rec[2]]==[ispan,ordinal]
            cat,exact,base=role;item=rec[-1][2];target=None;name=None
            if cat=="from_member_of_module_path_candidate" and len(base)==1 and spelling==(rec[4] or item):
                target=files[base[0]];name=item
            elif cat in {"direct_module_path_candidate","from_item_module_path_candidate"} and len(exact)==1:
                prefix=(rec[4] or item)+"."
                if spelling.startswith(prefix) and "." not in spelling[len(prefix):]:
                    target=files[exact[0]];name=spelling[len(prefix):]
            if target is not None:
                hint=p7_1d_12_import_scope(chain,context)
                if hint and ispan[3:]<=span[1:3]:
                    routes.extend([target,ci,cat,ispan,ordinal,hint] for ci in names.get((target,name),[]))
        return routes
    def annotation_spelling(shape):
        return shape[1] if shape and shape[0] in {"Name","Attribute"} else None
    output=[]
    for fi,(r,p) in enumerate(zip(events,parameters)):
        pmap={ei:(method,param) for ei,method,param in p[2]}
        assert set(pmap)=={i for i,e in enumerate(r[2]) if e[9] is not None}
        local=[]
        for ei,e in enumerate(r[2]):
            labels=[]
            if e[6] and e[6][0]=="Call":
                labels.append(["rhs_call",e[6][2],lookup(fi,e[6][2],e[3],e[8])])
            if e[7] is not None:
                spell=annotation_spelling(e[7])
                labels.append(["field_annotation",spell,lookup(fi,spell,e[3],e[8])])
            if ei in pmap:
                method,param=pmap[ei]
                spell=annotation_spelling(param[4])
                # Parameter annotation at definition: method-local imports
                # are not a lexical annotation witness.
                labels.append(["parameter_annotation",spell,lookup(fi,spell,param[3],["definition",None,[],False,False])])
            local.append([ei,labels])
        output.append([*r[:2],local])
    return output


def p7_1d_23_origin_project(catalogs,extended,fields,origins):
    assert [r[:2] for r in catalogs]==[r[:2] for r in extended]==[r[:2] for r in fields]==[r[:2] for r in origins]
    out=[]
    for cat,ext,field,origin in zip(catalogs,extended,fields,origins):
        result=[]
        for site,f in zip(ext[2],field[2]):
            span,dotted,name,ci,method,mode=site
            assert f[:4]==[span,ci,dotted,mode]
            candidates=[]
            # Only exact field witnesses; prefix relationships do not
            # determine the class of a deeper attribute.
            for ei in f[5]:
                assert origin[2][ei][0]==ei
                for role,spell,routes in origin[2][ei][1]:
                    identities=sorted({tuple(route[:2]) for route in routes})
                    for fi,bi in identities:
                        own=[mi for mi,m in enumerate(catalogs[fi][2][bi][6]) if m[1]==name]
                        candidates.append([ei,role,fi,bi,len(identities)==1,own])
            result.append([span,ci,candidates])
        assert len(result)==len(ext[2])==len(field[2])
        out.append([*ext[:2],result])
    return out


def p7_1d_23_counts(events,parameters,origins,projected):
    counts=Counter(files=len(events),events=sum(len(r[2]) for r in events),
        parameter_events=sum(len(r[2]) for r in parameters),parameter_files=sum(bool(r[2]) for r in parameters),
        sites=sum(len(r[2]) for r in projected),site_files=sum(bool(r[2]) for r in projected))
    for r in origins:
        for _,labels in r[2]:
            for role,spelling,routes in labels:
                counts[role+"_events"]+=1
                ids={tuple(x[:2]) for x in routes}
                if len(ids)==1:counts[role+"_unique_class_spelling"]+=1
                elif ids:counts[role+"_multiple_class_spellings"]+=1
                else:counts[role+"_no_known_class_spelling"]+=1
    for r in projected:
        for _,_,candidates in r[2]:
            if candidates:counts["sites_with_class_spelling"]+=1
            if any(c[4] and len(c[5])==1 for c in candidates):counts["sites_with_unique_class_and_method_spelling"]+=1
            for role in {c[1] for c in candidates}:
                counts[role+"_sites_with_class_spelling"]+=1
                if any(c[1]==role and c[4] and len(c[5])==1 for c in candidates):counts[role+"_sites_with_unique_class_and_method_spelling"]+=1
    return dict(counts)

def p7_1d_23_fixture(path,source):
    tree=ast.parse(source);parents=p7_1d_7_parent_index(tree)
    cat=p7_1d_18_scan(path,path,tree,parents,[path,path,[],[]],[path,path,[],[]],True)[:3]
    ext=p7_1d_21_extended_sites(path,path,tree,parents,cat)
    ev=p7_1d_22_field_scan(path,path,tree,parents,cat,ext)
    param=p7_1d_23_parameter_scan(path,path,tree,cat,ev)
    return cat,ext,ev,param


def test_p7_1d_23_rhs_and_exact_method_spelling():
    cat,ext,ev,param=p7_1d_23_fixture("a.py","class Worker:\n def run(self): pass\nclass Owner:\n def __init__(self): self.worker=Worker()\n def run(self): self.worker.run()\n")
    full=[["a.py","a.py",[]]];ctx=full
    origins=p7_1d_23_origin_routes(full,ctx,[cat],[ev],[param])
    fields=p7_1d_22_field_project([cat],[ext],[ev])
    projected=p7_1d_23_origin_project([cat],[ext],fields,origins)
    assert projected[0][2][0][2]==[[0,"rhs_call",0,0,True,[0]]]


def test_p7_1d_23_parameter_annotation_import_route():
    a=p7_1d_23_fixture("a.py","class Worker:\n def run(self): pass\n")
    b=p7_1d_23_fixture("b.py","from a import Worker\nclass Owner:\n def __init__(self, dep: Worker): self.worker=dep\n def run(self): self.worker.run()\n")
    span=["ImportFrom",1,0,1,20]
    rec=["import",span,0,"a.Worker",None,"absolute_spelling","other",[0,"a","Worker"]]
    full=[["a.py","a.py",[]],["b.py","b.py",[[rec,["from_member_of_module_path_candidate",[],["a.py"]]]]]]
    ctx=[["a.py","a.py",[]],["b.py","b.py",[[span,0,[]]]]]
    cats,ext,ev,params=map(list,zip(a,b))
    origins=p7_1d_23_origin_routes(full,ctx,cats,ev,params)
    fields=p7_1d_22_field_project(cats,ext,ev)
    projected=p7_1d_23_origin_project(cats,ext,fields,origins)
    assert projected[1][2][0][2]==[[0,"parameter_annotation",0,0,True,[0]]]
    # Function-local import must not become a definition-time annotation path.
    ctx[1][2][0][2]=[["FunctionDef","__init__",3,0]]
    assert p7_1d_23_origin_routes(full,ctx,cats,ev,params)[1][2][0][1][0][2]==[]


def test_p7_1d_23_ambiguous_names_and_prefix_boundary():
    cat,ext,ev,param=p7_1d_23_fixture("a.py","class Worker:\n def run(self): pass\nclass Worker:\n def run(self): pass\nclass Owner:\n def __init__(self): self.worker=Worker()\n def run(self):\n  self.worker.run()\n  self.worker.child.run()\n")
    full=[["a.py","a.py",[]]]
    origins=p7_1d_23_origin_routes(full,full,[cat],[ev],[param])
    fields=p7_1d_22_field_project([cat],[ext],[ev])
    result=p7_1d_23_origin_project([cat],[ext],fields,origins)[0][2]
    assert len(result[0][2])==2 and all(not c[4] for c in result[0][2])
    assert result[1][2]==[]

def p7_1d_23_evidence(full,contexts,catalogs,extended,events,parameters,field_shards):
    rows=[r for shard in field_shards for r in json.loads(decode_mutation_transport(json.loads(shard)))]
    assert len(full)==len(rows)==len(catalogs)==len(extended)==len(events)==len(parameters)==1465
    assert [r[:2] for r in full]==[r[:2] for r in rows]==[r[:2] for r in catalogs]==[r[:2] for r in extended]==[r[:2] for r in events]==[r[:2] for r in parameters]
    assert [r[4] for r in rows]==[r[2] for r in events]
    fields=[[*r[:2],r[5]] for r in rows]
    assert triage_digest(catalogs)=="19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e"
    assert triage_digest(extended)=="3e1225eaafd777ebe0602013bd9bca24e9f744ab7883e962416e00007fca6af0"
    assert triage_digest(events)=="fea9bf6063bb24b2fed51e20e6c5c95092dfaf1e63d35fdb82045975f3b3759b"
    assert triage_digest(fields)=="9307235f310c4b9a261f21e7e3dcad4b14b150082bb217e1517e608e57f33075"
    origins=p7_1d_23_origin_routes(full,contexts,catalogs,events,parameters)
    projected=p7_1d_23_origin_project(catalogs,extended,fields,origins)
    counts=p7_1d_23_counts(events,parameters,origins,projected)
    assert counts=={"files":1465,"events":386,"parameter_events":46,"parameter_files":36,"sites":1339,"site_files":188,"field_annotation_events":76,"field_annotation_no_known_class_spelling":76,"parameter_annotation_events":46,"parameter_annotation_no_known_class_spelling":36,"rhs_call_events":150,"rhs_call_no_known_class_spelling":118,"rhs_call_unique_class_spelling":32,"parameter_annotation_unique_class_spelling":10,"sites_with_class_spelling":226,"sites_with_unique_class_and_method_spelling":221,"rhs_call_sites_with_class_spelling":205,"rhs_call_sites_with_unique_class_and_method_spelling":200,"parameter_annotation_sites_with_class_spelling":21,"parameter_annotation_sites_with_unique_class_and_method_spelling":21}
    hashes=[triage_digest(value) for value in (parameters,origins,projected)]
    assert hashes==["43dd6cf65a278801ea85994ad1b6fabb62860f574de2dece204f1c1000d51fe5","8e7a2720d558243482f0e09d57913c18c261c22bf7f45f3cb1f6f630b5266fda","2c7be5f2e69d02f8ac0ad3a63ab0ee594e17939afd278f41bde783ffeb71ac51"]
    payload=[[*p[:2],p[2],o[2],q[2]] for p,o,q in zip(parameters,origins,projected)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.23/attribute-origin-class-spelling/v1",
             "qualification_counts":counts,"parameter_scan_sha256":hashes[0],
             "origin_route_sha256":hashes[1],"site_projection_sha256":hashes[2],
             "independently_source_replayed_parameter_files":36,
             "runtime_type_proven":False,"runtime_dispatch_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards



def p7_1d_24_project(catalogs, bases, orders, extended, events, origins, prior):
    """Join frozen lexical ledgers without re-parsing or inferring live types."""
    assert all([r[:2] for r in ledger]==[r[:2] for r in catalogs]
               for ledger in (bases,orders,extended,events,origins,prior))
    classes={(fi,ci):c for fi,r in enumerate(catalogs) for ci,c in enumerate(r[2])}
    edges={(fi,ci):[tuple(b[2]) if b[2] is not None else None for b in bs]
           for fi,r in enumerate(bases) for ci,bs,_ in r[2]}
    ordermap={(fi,ci):(status,order) for fi,r in enumerate(orders) for ci,status,order in r[2]}
    assert set(classes)==set(edges)==set(ordermap)
    eventmap={}
    for fi,r in enumerate(events):
        assert len(r[2])==len(origins[fi][2])
        for ei,e in enumerate(r[2]):
            assert origins[fi][2][ei][0]==ei
            eventmap.setdefault((fi,e[0]),[]).append((ei,e))
    cache={}
    def reach(key):
        if key not in cache:
            seen={key};queue=deque([(key,0)]);found=[];unknown=0
            while queue:
                current,depth=queue.popleft()
                for b in edges[current]:
                    if b is None: unknown+=1
                    elif b not in seen:
                        seen.add(b);queue.append((b,depth+1));found.append([*b,depth+1])
            cache[key]=(sorted(found,key=lambda v:(v[2],v[:2])),unknown)
        return cache[key]
    def method_lookup(key,name):
        own=[[key[0],key[1],mi] for mi,m in enumerate(classes[key][6]) if m[1]==name]
        ancestors,unknown=reach(key)
        inherited=[[afi,aci,mi,d] for afi,aci,d in ancestors
                   for mi,m in enumerate(classes[afi,aci][6]) if m[1]==name]
        status,order=ordermap[key];first=[]
        if status=="lexical_order_candidate":
            for afi,aci in order:
                if [afi,aci]==[-1,-1]:break
                first=[[afi,aci,mi] for mi,m in enumerate(classes[afi,aci][6]) if m[1]==name]
                if first:break
        return [own,inherited,unknown,status,first]
    output=[]
    for fi,r in enumerate(extended):
        assert len(r[2])==len(prior[fi][2])
        rows=[]
        for site,old in zip(r[2],prior[fi][2]):
            span,dotted,name,ci,method,mode=site
            assert old[:2]==[span,ci]
            ancestor_classes,owner_unknown=reach((fi,ci))
            exact=[];prefix=[];inherited_origins=[]
            for afi,aci,depth in ancestor_classes:
                for ei,e in eventmap.get((afi,aci),[]):
                    if dotted==e[1]:
                        exact.append([afi,aci,ei,depth])
                        for role,spell,routes in origins[afi][2][ei][1]:
                            ids=sorted({tuple(route[:2]) for route in routes})
                            for tfi,tci in ids:
                                inherited_origins.append([afi,aci,ei,role,tfi,tci,len(ids)==1,
                                                          method_lookup((tfi,tci),name)])
                    elif dotted.startswith(e[1]+"."):
                        prefix.append([afi,aci,ei,depth])
            local=[]
            for ei,role,tfi,tci,unique,own in old[2]:
                lookup=method_lookup((tfi,tci),name)
                assert [m[2] for m in lookup[0]]==own
                local.append([ei,role,tfi,tci,unique,lookup])
            # Direct cls spelling is a separate class-receiver lane.
            cls_lookup=method_lookup((fi,ci),name) if dotted=="cls" else None
            rows.append([span,ci,owner_unknown,exact,prefix,local,inherited_origins,cls_lookup])
        output.append([*r[:2],rows])
    return output


def p7_1d_24_counts(projected):
    c=Counter(files=len(projected),site_files=sum(bool(r[2]) for r in projected))
    for r in projected:
        for _,_,unknown,exact,prefix,local,ancestor,cls in r[2]:
            c["sites"]+=1
            if unknown:c["owner_unresolved_base_sites"]+=1
            if exact:c["ancestor_exact_field_sites"]+=1
            if prefix:c["ancestor_prefix_field_sites"]+=1
            if exact or prefix:c["ancestor_field_sites"]+=1
            c["ancestor_exact_links"]+=len(exact);c["ancestor_prefix_links"]+=len(prefix)
            if ancestor:c["ancestor_origin_sites"]+=1
            if ancestor and not local:c["ancestor_origin_only_sites"]+=1
            if local:c["local_origin_sites"]+=1
            if local or ancestor:c["any_origin_sites"]+=1
            if any(x[-1][1] for x in local+ancestor):c["origin_known_ancestor_method_sites"]+=1
            if any(not x[-1][0] and x[-1][1] for x in local+ancestor):c["origin_ancestor_method_without_direct_sites"]+=1
            if any(x[-1][2] for x in local+ancestor):c["origin_unresolved_base_sites"]+=1
            if any(x[-1][3]=="lexical_order_candidate" and len(x[-1][4])==1
                   and x[-2] for x in local+ancestor):c["origin_unique_class_and_c3_first_spelling_sites"]+=1
            if any(x[-1][3]=="lexical_order_candidate" and len(x[-1][4])==1
                   and x[-2] and not x[-1][0] for x in local+ancestor):c["origin_unique_inherited_c3_first_spelling_sites"]+=1
            if cls is not None:c["direct_cls_sites"]+=1
    return dict(c)


def test_p7_1d_24_inherited_method_and_field_witness():
    # Minimal lexical ledgers: A declares work, B(A) does not, C owns field
    # and D(C) calls that field. Both ancestry lanes must remain distinct.
    cats=[["a","a",[[None,"A",[],[],[],[],[[None,"work"]]],
                     [None,"B",[],[],[],[],[]],
                     [None,"C",[],[],[],[],[]],
                     [None,"D",[],[],[],[],[]]]]]
    bases=[["a","a",[[0,[],[]],[1,[[0,[],[0,0]]],[]],
                      [2,[],[]],[3,[[0,[],[0,2]]],[]]]]]
    orders=[["a","a",[[0,"lexical_order_candidate",[[0,0],[-1,-1]]],
                       [1,"lexical_order_candidate",[[0,1],[0,0],[-1,-1]]],
                       [2,"lexical_order_candidate",[[0,2],[-1,-1]]],
                       [3,"lexical_order_candidate",[[0,3],[0,2],[-1,-1]]]]]]
    ext=[["a","a",[[["Call",1],"self.field","work",3,[],"plain_instance_spelling"],
                      [["Call",2],"self.field.child","work",3,[],"plain_instance_spelling"]]]]
    events=[["a","a",[[2,"self.field"]]]]
    origins=[["a","a",[[0,[["rhs_call","B",[[0,1]]]]]]]]
    prior=[["a","a",[[["Call",1],3,[]],[["Call",2],3,[]]]]]
    got=p7_1d_24_project(cats,bases,orders,ext,events,origins,prior)[0][2]
    assert got[0][3:5]==[[[0,2,0,1]],[]]
    assert got[0][6]==[[0,2,0,"rhs_call",0,1,True,[[],[[0,0,0,1]],0,"lexical_order_candidate",[[0,0,0]]]]]
    assert got[1][3:7]==[[],[[0,2,0,1]],[],[]]


def test_p7_1d_24_unresolved_and_duplicate_spellings():
    cats=[["a","a",[[None,"A",[],[],[],[],[[None,"work"],[None,"work"]]],
                     [None,"B",[],[],[],[],[]]]]]
    bases=[["a","a",[[0,[],[]],[1,[[0,[],[0,0]],[1,[],None]],[]]]]]
    orders=[["a","a",[[0,"lexical_order_candidate",[[0,0],[-1,-1]]],
                       [1,"unresolved_direct_base",[]]]]]
    ext=[["a","a",[[["Call",1],"self.field","work",1,[],"plain_instance_spelling"]]]]
    ev=[["a","a",[[1,"self.field"]]]]
    origins=[["a","a",[[0,[]]]]]
    prior=[["a","a",[[["Call",1],1,[[0,"rhs_call",0,1,True,[]]]]]]]
    got=p7_1d_24_project(cats,bases,orders,ext,ev,origins,prior)[0][2][0]
    assert got[2]==1
    assert got[5][0][-1]==[[],[[0,0,0,1],[0,0,1,1]],1,"unresolved_direct_base",[]]


def test_p7_1d_24_ambiguous_origins_preserved():
    cats=[["a","a",[[None,"A",[],[],[],[],[[None,"work"]]],
                     [None,"B",[],[],[],[],[[None,"work"]]]]]]
    bases=[["a","a",[[0,[],[]],[1,[],[]]]]]
    orders=[["a","a",[[i,"lexical_order_candidate",[[0,i],[-1,-1]]] for i in range(2)]]]
    ext=[["a","a",[[["Call",1],"self.field","work",0,[],"plain_instance_spelling"]]]]
    ev=[["a","a",[[0,"self.field"]]]]
    origins=[["a","a",[[0,[]]]]]
    prior=[["a","a",[[["Call",1],0,[[0,"rhs_call",0,0,False,[0]],[0,"rhs_call",0,1,False,[0]]]]]]]
    result=p7_1d_24_project(cats,bases,orders,ext,ev,origins,prior)
    assert len(result[0][2][0][5])==2
    assert p7_1d_24_counts(result).get("origin_unique_class_and_c3_first_spelling_sites",0)==0


def p7_1d_24_target_interests(bases,extended):
    edges={(fi,ci):[tuple(b[2]) for b in bs if b[2] is not None]
           for fi,r in enumerate(bases) for ci,bs,_ in r[2]}
    targets={}
    for fi,r in enumerate(extended):
        for _,dotted,_,ci,_,_ in r[2]:
            if dotted=="cls":continue
            seen={(fi,ci)};queue=deque(edges[fi,ci])
            while queue:
                key=queue.popleft()
                if key in seen:continue
                seen.add(key);queue.extend(edges[key])
                targets.setdefault(key,set()).add(dotted)
    return [[fi,ci,sorted(values)] for (fi,ci),values in sorted(targets.items())]


def p7_1d_24_scan_targets(catalogs,interests,objects):
    # The interest rows are derived from qualified descendant sites, not
    # actual callsites within the ancestor. The field scanner uses only
    # the receiver spelling and owner class index from these rows.
    targets={}
    for fi,ci,dotted in interests:
        targets.setdefault(fi,[]).extend([[None,d,None,ci,None,None] for d in dotted])
    events=[];parameters=[]
    for fi,(path,blob,cat) in enumerate(catalogs):
        if fi not in targets:
            events.append([path,blob,[]]);parameters.append([path,blob,[]]);continue
        source=objects[blob]
        assert hashlib.sha1(b"blob "+str(len(source)).encode("ascii")+b"\0"+source).hexdigest()==blob
        encoding,_=tokenize.detect_encoding(io.BytesIO(source).readline)
        tree=ast.parse(source.decode(encoding),filename=path)
        parents=p7_1d_7_parent_index(tree)
        catalog=[path,blob,cat]
        ev=p7_1d_22_field_scan(path,blob,tree,parents,catalog,[path,blob,targets[fi]])
        events.append(ev)
        parameters.append(p7_1d_23_parameter_scan(path,blob,tree,catalog,ev))
    return events,parameters


def test_p7_1d_24_interest_scan_descendant_only_field():
    source=b"class A:\n def init(self): self.field=Worker()\nclass B(A):\n def run(self): self.field.work()\n"
    blob=hashlib.sha1(b"blob "+str(len(source)).encode("ascii")+b"\0"+source).hexdigest()
    tree=ast.parse(source);parents=p7_1d_7_parent_index(tree)
    cat=p7_1d_18_scan("a.py",blob,tree,parents,["a.py",blob,[],[]],["a.py",blob,[],[]],True)[:3]
    ext=p7_1d_21_extended_sites("a.py",blob,tree,parents,cat)
    bases=[["a.py",blob,[[0,[],[]],[1,[[0,[],[0,0]]],[]]]]]
    interests=p7_1d_24_target_interests(bases,[ext])
    assert interests==[[0,0,["self.field"]]]
    assert p7_1d_22_field_scan("a.py",blob,tree,parents,cat,ext)[2]==[]
    ev,params=p7_1d_24_scan_targets([cat],interests,{blob:source})
    assert len(ev[0][2])==1 and ev[0][2][0][1]=="self.field"
    assert not params[0][2]


def p7_1d_24_evidence(full,contexts,catalogs,extended,events,all_class_shards,origin_shards,objects):
    ac=[r for s in all_class_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    previous=[r for s in origin_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(ac)==len(previous)==len(catalogs)==1465
    assert [r[:2] for r in ac]==[r[:2] for r in previous]==[r[:2] for r in catalogs]
    bases=[[*r[:2],r[3]] for r in ac]
    orders=[[*r[:2],r[4]] for r in ac]
    origins=[[*r[:2],r[3]] for r in previous]
    prior=[[*r[:2],r[4]] for r in previous]
    interests=p7_1d_24_target_interests(bases,extended)
    new_events,params=p7_1d_24_scan_targets(catalogs,interests,objects)
    new_origins=p7_1d_23_origin_routes(full,contexts,catalogs,new_events,params)
    projected=p7_1d_24_project(catalogs,bases,orders,extended,new_events,new_origins,prior)
    counts=p7_1d_24_counts(projected)
    counts.update(ancestor_interest_classes=len(interests),ancestor_interest_files=len({q[0] for q in interests}),
                  ancestor_interest_spellings=sum(len(v) for _,_,v in interests),
                  ancestor_field_events=sum(len(r[2]) for r in new_events),
                  ancestor_parameter_events=sum(len(r[2]) for r in params))
    counts["ancestor_previously_known_events"]=sum(e in events[i][2] for i,r in enumerate(new_events) for e in r[2])
    counts["ancestor_new_events"]=counts["ancestor_field_events"]-counts["ancestor_previously_known_events"]
    assert counts=={'files': 1465, 'site_files': 188, 'sites': 1339, 'ancestor_exact_links': 7, 'ancestor_prefix_links': 1, 'local_origin_sites': 226, 'any_origin_sites': 226, 'origin_unique_class_and_c3_first_spelling_sites': 211, 'owner_unresolved_base_sites': 532, 'origin_unresolved_base_sites': 14, 'ancestor_prefix_field_sites': 1, 'ancestor_field_sites': 8, 'ancestor_exact_field_sites': 7, 'direct_cls_sites': 6, 'ancestor_interest_classes': 11, 'ancestor_interest_files': 9, 'ancestor_interest_spellings': 32, 'ancestor_field_events': 5, 'ancestor_parameter_events': 3, 'ancestor_previously_known_events': 5, 'ancestor_new_events': 0}
    hashes=[triage_digest(v) for v in (catalogs,bases,orders,extended,events,origins,prior,interests,new_events,params,new_origins,projected)]
    assert hashes==['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', '06febe463e03a6d1ab35af9ee39397e7beb9e6004222a668d4674479d4480d90', '6a4f99aa588c7a4c913114a56fa74aa263152b8c8ed00287444f72b328a5b3c0', '3e1225eaafd777ebe0602013bd9bca24e9f744ab7883e962416e00007fca6af0', 'fea9bf6063bb24b2fed51e20e6c5c95092dfaf1e63d35fdb82045975f3b3759b', '8e7a2720d558243482f0e09d57913c18c261c22bf7f45f3cb1f6f630b5266fda', '2c7be5f2e69d02f8ac0ad3a63ab0ee594e17939afd278f41bde783ffeb71ac51', '1229c9833b3d28ca2c1d4c7c9ba44a88dfec7ee522bc53fc1c32dfca550e7602', 'd2d1866abc93cebc20440fb0b5639868234947b4d64a41ff20586c8d1dba73ec', '9b7755f1610fb193458824b9646c159e37c00c16e08b5b62e4fde60a8be9ec4c', '34b17d71e5266f897553e753f5d9eff32fb9e8bca6b9ea40289057824dfb088f', '7583a630a79914fd07fec336028d6099629b09e53f0498b7a3a60f1cfa1cd97a']

    target_rows={}
    for fi,ci,dotted in interests:target_rows.setdefault(fi,[]).append([ci,dotted])
    payload=[[*r[:2],target_rows.get(i,[]),e[2],p[2],o[2],r[2]]
             for i,(r,e,p,o) in enumerate(zip(projected,new_events,params,new_origins))]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.24/attribute-ancestor-qualification/v1",
             "qualification_counts":counts,"input_and_output_hashes":hashes,
             "hash_order":["class_catalog","base_projection","class_order","extended_sites","prior_field_events",
                           "prior_origin_routes","prior_origin_projection","ancestor_interests","ancestor_field_events",
                           "ancestor_parameter_scan","ancestor_origin_routes","ancestor_site_projection"],
             "independently_source_replayed_ancestor_files":9,"ancestor_origin_sites":counts.get("ancestor_origin_sites",0),
             "origin_known_ancestor_method_sites":counts.get("origin_known_ancestor_method_sites",0),
             "origin_unique_inherited_c3_first_spelling_sites":counts.get("origin_unique_inherited_c3_first_spelling_sites",0),
             "runtime_type_proven":False,"runtime_dispatch_proven":False,"reaching_definition_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards


# These finite vocabularies classify spellings, not imported objects.
P7_1D_25_BUILTIN_SPELLINGS = frozenset({"ValueError","RuntimeError","Exception","NotImplementedError",
    "ImportError","AssertionError","str","int","dict","list"})
P7_1D_25_STDLIB_SPELLINGS = frozenset({"typing.Protocol","enum.Enum","abc.ABC","ast.NodeVisitor",
    "unittest.TestCase","ctypes.Structure","urllib.request.HTTPRedirectHandler"})
P7_1D_25_THIRD_PARTY_SPELLINGS = frozenset({"yaml.SafeLoader","yaml.BaseLoader","requests.exceptions.RequestException"})


def p7_1d_25_unresolved(catalogs,paths,bases,full,contexts):
    assert all([r[:2] for r in ledger]==[r[:2] for r in catalogs]
               for ledger in (paths,bases,full,contexts))
    files={r[0]:i for i,r in enumerate(catalogs)}
    basename={}
    for i,r in enumerate(catalogs):
        basename.setdefault(r[0].rsplit("/",1)[-1].removesuffix(".py"),[]).append(i)
    output=[]
    for fi,cat in enumerate(catalogs):
        local=[]
        assert len(cat[2])==len(paths[fi][2])==len(bases[fi][2])
        for ci,cls in enumerate(cat[2]):
            pi,prs=paths[fi][2][ci];bi,bs,_=bases[fi][2][ci]
            assert pi==bi==ci and len(prs)==len(bs)==len(cls[3])
            rows=[]
            for ordinal,(span,shape,context) in enumerate(cls[3]):
                bidx,candidates,identity=bs[ordinal]
                assert bidx==ordinal and prs[ordinal][:2]==[span,shape]
                if identity is not None:continue
                spelling=shape[1]
                routes=prs[ordinal][2]
                matches=[];hops=[]
                if spelling:
                    for (rec,role),(ispan,io,chain) in zip(full[fi][2],contexts[fi][2]):
                        assert [rec[1],rec[2]]==[ispan,io]
                        level,module,item=rec[-1]
                        alias=rec[4]
                        if ispan[0]=="Import":
                            prefix=alias or item
                            if not (spelling==prefix or spelling.startswith(prefix+".")):continue
                            qualified=item+spelling[len(prefix):]
                        elif ispan[0]=="ImportFrom":
                            prefix=alias or item
                            if not (spelling==prefix or spelling.startswith(prefix+".")):continue
                            qualified=rec[3]+spelling[len(prefix):] if rec[3] else None
                        else:continue
                        hint=p7_1d_12_import_scope(chain,context)
                        eligible=bool(hint and ispan[3:]<=span[1:3])
                        names=basename.get(item,[]) if ispan[0]=="Import" and not role[1] and not role[2] else []
                        matches.append([ispan,io,qualified,role,eligible,names])
                    # One explicit re-export hop, only through previously
                    # admitted exact module-member routes. Preserve all matches.
                    for intermediate,member,kind,ispan,io,hint in routes:
                        if kind!="from_member_of_module_path_candidate":continue
                        for (rec,role),(jspan,jo,chain) in zip(full[intermediate][2],contexts[intermediate][2]):
                            assert [rec[1],rec[2]]==[jspan,jo]
                            level,module,item=rec[-1]
                            if (chain or jspan[0]!="ImportFrom" or (rec[4] or item)!=member
                                or role[0]!="from_member_of_module_path_candidate" or len(role[2])!=1):continue
                            target=files[role[2][0]]
                            for tci,tcls in enumerate(catalogs[target][2]):
                                if tcls[1]==item and not tcls[2]:
                                    hops.append([intermediate,member,ispan,io,jspan,jo,target,tci])
                ids={tuple(h[-2:]) for h in hops}
                eligible=[m for m in matches if m[4]]
                qualified={m[2] for m in eligible}
                repo=any(r[2]!="same_file_class_spelling" for r in routes)
                if candidates: label="ambiguous_catalog_class"
                elif len(ids)==1: label="one_hop_reexport_class_spelling"
                elif ids: label="ambiguous_reexport_class_spelling"
                elif repo: label="repository_module_member_boundary"
                elif spelling in P7_1D_25_BUILTIN_SPELLINGS and not eligible:
                    label="builtin_spelling_only"
                elif qualified and qualified<=P7_1D_25_STDLIB_SPELLINGS:
                    label="stdlib_import_spelling"
                elif qualified and qualified<=P7_1D_25_THIRD_PARTY_SPELLINGS:
                    label="third_party_import_spelling"
                elif any(m[5] for m in eligible):label="unqualified_module_basename_candidate"
                elif eligible:label="other_import_spelling_boundary"
                elif matches:label="import_scope_or_precedence_boundary"
                else:label="no_supported_import_or_class_spelling"
                rows.append([ordinal,span,spelling,label,matches,hops])
            local.append([ci,rows])
        output.append([*cat[:2],local])
    return output


def p7_1d_25_impact(bases,classified,sites,extended,origins):
    assert all([r[:2] for r in ledger]==[r[:2] for r in bases]
               for ledger in (classified,sites,extended,origins))
    edge={(fi,ci):[tuple(b[2]) for b in bs if b[2] is not None]
          for fi,r in enumerate(bases) for ci,bs,_ in r[2]}
    unknown={(fi,ci):[[fi,ci,b[0],b[3]] for b in bs]
             for fi,r in enumerate(classified) for ci,bs in r[2]}
    assert set(edge)==set(unknown)
    cache={}
    def reach(key):
        if key is None:return []
        if key not in cache:
            seen={key};queue=deque([key]);out=[]
            while queue:
                current=queue.popleft();out.extend(unknown[current])
                for nxt in edge[current]:
                    if nxt not in seen:seen.add(nxt);queue.append(nxt)
            cache[key]=sorted(out)
        return cache[key]
    result=[]
    for fi,(r,ext,origin) in enumerate(zip(sites,extended,origins)):
        self_rows=[[s[0],s[2],reach((fi,s[2]))] for s in r[3]]
        super_rows=[[s[0],s[4],reach((fi,s[4])) if s[4] is not None else []] for s in r[2]]
        assert len(ext[2])==len(origin[2])
        ext_rows=[]
        for s,o in zip(ext[2],origin[2]):
            assert [s[0],s[3]]==o[:2]
            refs=sorted({(v[2],v[3]) for v in o[2]})
            ext_rows.append([s[0],s[3],reach((fi,s[3])),
                             [[*key,reach(key)] for key in refs]])
        result.append([*r[:2],self_rows,super_rows,ext_rows])
    return result


def p7_1d_25_counts(classified,impact):
    counts=Counter(files=len(classified))
    for r in classified:
        if any(bs for _,bs in r[2]):counts["unresolved_files"]+=1
        for ci,bs in r[2]:
            counts["classes"]+=1
            if bs:counts["unresolved_classes"]+=1
            for b in bs:
                counts["unresolved_expressions"]+=1
                counts["base_"+b[3]]+=1
    for r in impact:
        for lane,ss in zip(("self","super","extended"),r[2:]):
            if ss:counts[lane+"_files"]+=1
            for s in ss:
                counts[lane+"_sites"]+=1
                if s[2]:counts[lane+"_unresolved_sites"]+=1
                for label in {u[3] for u in s[2]}:counts[lane+"_affected_"+label]+=1
                if lane=="extended":
                    if any(v[2] for v in s[3]):counts["origin_unresolved_sites"]+=1
                    for label in {u[3] for v in s[3] for u in v[2]}:
                        counts["origin_affected_"+label]+=1
    return dict(counts)


def p7_1d_25_reexport_methods(catalogs,classified,impact,sites,extended):
    hops={(fi,ci,b[0]):sorted({tuple(h[-2:]) for h in b[5]})
          for fi,r in enumerate(classified) for ci,bs in r[2] for b in bs if b[5]}
    def lookup(unresolved,name):
        return sorted({(u[0],u[1],u[2],tfi,tci,mi)
                       for u in unresolved for tfi,tci in hops.get(tuple(u[:3]),[])
                       for mi,m in enumerate(catalogs[tfi][2][tci][6]) if m[1]==name})
    out=[]
    for r,s,e in zip(impact,sites,extended):
        assert [len(r[2]),len(r[3]),len(r[4])]==[len(s[3]),len(s[2]),len(e[2])]
        self_rows=[];super_rows=[];ext_rows=[]
        for row,site in zip(r[2],s[3]):
            assert row[0]==site[0];self_rows.append([row[0],lookup(row[2],site[1])])
        for row,site in zip(r[3],s[2]):
            assert row[0]==site[0];super_rows.append([row[0],lookup(row[2],site[1])])
        for row,site in zip(r[4],e[2]):
            assert row[0]==site[0]
            ext_rows.append([row[0],lookup(row[2],site[2]),
                             [[v[0],v[1],lookup(v[2],site[2])] for v in row[3]]])
        out.append([*r[:2],self_rows,super_rows,ext_rows])
    # Tuple-to-list normalization preserves exact JSON roundtrip semantics.
    return json.loads(json.dumps(out,ensure_ascii=True,separators=(",",":")))


def p7_1d_25_method_counts(rows):
    c=Counter()
    for r in rows:
        for lane,ss in zip(("self","super","extended"),r[2:]):
            for s in ss:
                if s[1]:c[lane+"_reexport_method_spelling_sites"]+=1
                if lane=="extended" and any(v[2] for v in s[2]):
                    c["origin_reexport_method_spelling_sites"]+=1
    return dict(c)


def p7_1d_25_source_witness(catalogs,classified,full,objects):
    cache={}
    def index(fi):
        if fi not in cache:
            path,blob,_=catalogs[fi];source=objects[blob]
            assert hashlib.sha1(b"blob "+str(len(source)).encode("ascii")+b"\0"+source).hexdigest()==blob
            encoding,_=tokenize.detect_encoding(io.BytesIO(source).readline)
            tree=ast.parse(source.decode(encoding),filename=path)
            cache[fi]={tuple(alias_span(n)):n for n in ast.walk(tree)
                       if isinstance(n,(ast.ClassDef,ast.ImportFrom))}
        return cache[fi]
    def check_import(fi,span,ordinal):
        node=index(fi)[tuple(span)]
        assert isinstance(node,ast.ImportFrom)
        rec,role=next((r,q) for r,q in full[fi][2] if r[1:3]==[span,ordinal])
        a=node.names[ordinal]
        assert [node.level,node.module,a.name]==rec[-1] and a.asname==rec[4]
        return a.asname or a.name,a.name
    verified=[]
    for fi,r in enumerate(classified):
        for ci,bs in r[2]:
            for ordinal,span,spelling,label,matches,hops in bs:
                for mid,member,ispan,iordinal,jspan,jo,target,tci in hops:
                    owner=index(fi)[tuple(catalogs[fi][2][ci][0])]
                    assert alias_span(owner.bases[ordinal])==span and p7_1d_dotted(owner.bases[ordinal])==spelling
                    assert check_import(fi,ispan,iordinal)==(spelling,member)
                    bound,name=check_import(mid,jspan,jo)
                    assert bound==member
                    node=index(target)[tuple(catalogs[target][2][tci][0])]
                    assert node.name==name==catalogs[target][2][tci][1]
                    assert [[alias_span(m),m.name] for m in node.body if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef))]==[[m[0],m[1]] for m in catalogs[target][2][tci][6]]
                    verified.append([fi,ci,ordinal,mid,target,tci])
    return verified,sorted(cache)


def test_p7_1d_25_builtin_import_and_scope_boundaries():
    spans=[["Name",4,i,4,i+1] for i in range(3)]
    ctx=["module_or_definition_expression",None,[],False,False]
    cls=[None,"A",[],[[s,["Name",name,None],ctx] for s,name in zip(spans,["ValueError","Enum","Protocol"])],[],[],[]]
    cat=[["a.py","a",[cls]]]
    paths=[["a.py","a",[[0,[[s,shape,[]] for s,shape,_ in cls[3]]]]]]
    bases=[["a.py","a",[[0,[[i,[],None] for i in range(3)],[]]]]]
    a=["ImportFrom",1,0,1,20];b=["ImportFrom",2,0,2,20]
    full=[["a.py","a",[[["import",a,0,"enum.Enum",None,"absolute_spelling","other",[0,"enum","Enum"]],["from_without_exact_module_path",[],[]]],
                        [["import",b,0,"typing.Protocol",None,"absolute_spelling","other",[0,"typing","Protocol"]],["from_without_exact_module_path",[],[]]]]]]
    contexts=[["a.py","a",[[a,0,[]],[b,0,[["FunctionDef","body",2]]]]]]
    r=p7_1d_25_unresolved(cat,paths,bases,full,contexts)[0][2][0][1]
    assert [v[3] for v in r]==["builtin_spelling_only","stdlib_import_spelling","import_scope_or_precedence_boundary"]


def test_p7_1d_25_reexport_alias_and_source_identity():
    sources=[b"from bridge import Export as Parent\nclass Child(Parent): pass\n",
             b"from endpoint import Actual as Export\n",
             b"class Actual:\n def work(self): pass\n"]
    names=["child.py","bridge.py","endpoint.py"]
    cats=[];full=[];contexts=[];objects={}
    for i,(path,source) in enumerate(zip(names,sources)):
        blob=hashlib.sha1(b"blob "+str(len(source)).encode("ascii")+b"\0"+source).hexdigest()
        objects[blob]=source
        t=ast.parse(source);parents=p7_1d_7_parent_index(t)
        cat=p7_1d_18_scan(path,blob,t,parents,[path,blob,[],[]],[path,blob,[],[]],True)[:3]
        cats.append(cat);records=[];ctx=[]
        for n in t.body:
            if isinstance(n,ast.ImportFrom):
                a=n.names[0];span=alias_span(n)
                records.append([["import",span,0,n.module+"."+a.name,a.asname,"absolute_spelling","other",[0,n.module,a.name]],
                                ["from_member_of_module_path_candidate",[],[names[i+1]]]])
                ctx.append([span,0,[]])
        full.append([path,blob,records]);contexts.append([path,blob,ctx])
    scans=[[*c,list(range(len(c[2]))),[],[]] for c in cats]
    paths=p7_1d_18_base_paths(full,contexts,scans)
    bases=p7_1d_18_project(scans,paths)
    result=p7_1d_25_unresolved(cats,paths,bases,full,contexts)
    assert result[0][2][0][1][0][3]=="one_hop_reexport_class_spelling"
    assert p7_1d_25_source_witness(cats,result,full,objects)==([[0,0,0,1,2,0]],[0,1,2])
    cats[2][2].append(cats[2][2][0])
    scans=[[*c,list(range(len(c[2]))),[],[]] for c in cats]
    paths=p7_1d_18_base_paths(full,contexts,scans)
    bases=p7_1d_18_project(scans,paths)
    result=p7_1d_25_unresolved(cats,paths,bases,full,contexts)
    assert result[0][2][0][1][0][3]=="ambiguous_reexport_class_spelling"


def test_p7_1d_25_transitive_unresolved_identity_and_method_candidates():
    bases=[["a","a",[[0,[[0,[],[0,1]]],[]],[1,[[0,[],[0,0]],[1,[],None]],[]],[2,[],[]]]]]
    classified=[["a","a",[[0,[]],[1,[[1,[],"B","one_hop_reexport_class_spelling",[],[[0,"B",[],0,[],0,0,2]]]]],[2,[]]]]]
    sites=[["a","a",[],[[["Call",1],"work",0,"plain_instance_spelling"]]]]
    ext=[["a","a",[[["Call",2],"self.field","work",0,[],"plain_instance_spelling"]]]]
    origins=[["a","a",[[["Call",2],0,[[0,"rhs_call",0,1,True,[]]]]]]]
    impact=p7_1d_25_impact(bases,classified,sites,ext,origins)
    assert impact[0][2][0][2]==[[0,1,1,"one_hop_reexport_class_spelling"]]
    assert impact[0][4][0][3]==[[0,1,[[0,1,1,"one_hop_reexport_class_spelling"]]]]
    cats=[["a","a",[[None,"A",[],[],[],[],[]],[None,"B",[],[],[],[],[]],[None,"T",[],[],[],[],[[None,"work"]]]]]]
    got=p7_1d_25_reexport_methods(cats,classified,impact,sites,ext)
    assert got[0][2][0][1]==[[0,1,1,0,2,0]]
    assert p7_1d_25_method_counts(got)=={"self_reexport_method_spelling_sites":1,"extended_reexport_method_spelling_sites":1,"origin_reexport_method_spelling_sites":1}


def p7_1d_25_evidence(full,contexts,catalogs,extended,all_class_shards,origin_shards,ancestry_shards,objects):
    ac=[r for s in all_class_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    oc=[r for s in origin_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    previous=[r for s in ancestry_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(ac)==len(oc)==len(previous)==len(catalogs)==1465
    assert [r[:2] for r in ac]==[r[:2] for r in oc]==[r[:2] for r in previous]==[r[:2] for r in catalogs]
    paths=[[*r[:2],r[2]] for r in ac];bases=[[*r[:2],r[3]] for r in ac]
    sites=[[*r[:2],*r[7:9]] for r in ac];origins=[[*r[:2],r[4]] for r in oc]
    classified=p7_1d_25_unresolved(catalogs,paths,bases,full,contexts)
    impact=p7_1d_25_impact(bases,classified,sites,extended,origins)
    # Reconcile the complete P7.1d.24 site population and its unresolved
    # owner and origin dispositions, without changing its original ledger.
    assert sum(bool(s[2]) for r in impact for s in r[4])==sum(bool(s[2]) for r in previous for s in r[6])==532
    assert sum(any(v[2] for v in s[3]) for r in impact for s in r[4])==14
    assert all([s[0] for s in r[4]]==[s[0] for s in prev[6]] for r,prev in zip(impact,previous))
    methods=p7_1d_25_reexport_methods(catalogs,classified,impact,sites,extended)
    witness,source_files=p7_1d_25_source_witness(catalogs,classified,full,objects)
    counts=p7_1d_25_counts(classified,impact)
    counts.update(p7_1d_25_method_counts(methods))
    counts.update(reexport_source_files=len(source_files),reexport_source_witnesses=len(witness))
    assert counts=={'files': 1465, 'classes': 1040, 'unresolved_files': 283, 'unresolved_classes': 351, 'unresolved_expressions': 401, 'base_builtin_spelling_only': 213, 'base_stdlib_import_spelling': 160, 'base_one_hop_reexport_class_spelling': 11, 'base_third_party_import_spelling': 4, 'base_unqualified_module_basename_candidate': 6, 'base_no_supported_import_or_class_spelling': 7, 'self_files': 176, 'self_sites': 3991, 'extended_files': 188, 'extended_sites': 1339, 'super_files': 44, 'super_sites': 82, 'self_unresolved_sites': 2959, 'self_affected_stdlib_import_spelling': 2948, 'extended_unresolved_sites': 532, 'extended_affected_stdlib_import_spelling': 526, 'super_unresolved_sites': 48, 'super_affected_stdlib_import_spelling': 7, 'super_affected_builtin_spelling_only': 17, 'super_affected_one_hop_reexport_class_spelling': 9, 'extended_affected_one_hop_reexport_class_spelling': 2, 'origin_unresolved_sites': 14, 'origin_affected_one_hop_reexport_class_spelling': 14, 'super_affected_third_party_import_spelling': 1, 'self_affected_builtin_spelling_only': 3, 'extended_affected_builtin_spelling_only': 1, 'self_affected_third_party_import_spelling': 2, 'super_affected_unqualified_module_basename_candidate': 6, 'self_affected_unqualified_module_basename_candidate': 6, 'extended_affected_unqualified_module_basename_candidate': 3, 'super_affected_no_supported_import_or_class_spelling': 8, 'super_reexport_method_spelling_sites': 8, 'origin_reexport_method_spelling_sites': 13, 'reexport_source_files': 11, 'reexport_source_witnesses': 11}
    assert source_files==[220, 262, 441, 443, 541, 853, 1180, 1263, 1274, 1283, 1290]
    hashes=[triage_digest(v) for v in (catalogs,paths,bases,sites,extended,origins,full,contexts,classified,impact,methods,witness)]
    assert hashes==['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', '8c19a04d4c640d5f11c8268252f0d97dd19cc40a105bef67ceebd3bb297f8145', '06febe463e03a6d1ab35af9ee39397e7beb9e6004222a668d4674479d4480d90', 'bdb5c16d5ad0de32e66d5f9330cae1643aadf9e908a7b9f2717590d2faca85ed', '3e1225eaafd777ebe0602013bd9bca24e9f744ab7883e962416e00007fca6af0', '2c7be5f2e69d02f8ac0ad3a63ab0ee594e17939afd278f41bde783ffeb71ac51', '74801a943bcb256960bdd60acea1f675a0fe94ec1c2a5b385d99160ad932395a', '474b27bd572a066f16f17078fbb45ee8f87c6b2ba430b8cb34b6bae0013ec4b4', '6734871740b1be6a48523366312b7d03a3a8b08a2b064026a892f5a82d73096b', '8538b792039534742256bcf70929d1f18a6c9944ea0158a9e22f65225b0a7553', 'dc680fabf9c5ef324d06fc120bcdeed4d4f90975ac84795f97e80dc2b4bb0a6f', '8e900f4d457adece2c99f26b8970c83f867f1edf72e075db81a3320cad3615d4']

    # Transport all original file identities; only nonempty expression and
    # impact rows need repeating because the full ledgers are hash pinned.
    payload=[]
    for c,r,m in zip(classified,impact,methods):
        lanes=[]
        for lane,ss,ms in zip(("self","super","extended"),r[2:],m[2:]):
            lanes.append([[s,mm] for s,mm in zip(ss,ms)
                          if s[2] or (lane=="extended" and any(v[2] for v in s[3]))])
        payload.append([*c[:2],[[ci,bs] for ci,bs in c[2] if bs],*lanes])
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw))
        shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.25/unresolved-base-expression-qualification/v1",
             "qualification_counts":counts,"input_and_output_hashes":hashes,
             "hash_order":["catalogs","base_paths","base_projection","receiver_sites","extended_sites",
                           "origin_projection","import_rows","import_contexts","unresolved_base_rows",
                           "impact_rows","reexport_method_rows","source_witnesses"],
             "source_file_indices":source_files,"historical_edges_promoted":0,
             "runtime_binding_proven":False,"runtime_dispatch_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards


def p7_1d_26_binding_inventory(tree,name):
    """Conservative all-scope syntactic binder census; not a name resolver.

    A nested competing binder is deliberately retained even if irrelevant.
    Dynamic namespace operations remain a separate review boundary.
    """
    direct={id(n) for n in tree.body}
    events=[];dynamic=[]
    for n in ast.walk(tree):
        span=alias_span(n) if hasattr(n,"lineno") else None
        def record(kind,detail=None):
            events.append([span,kind,id(n) in direct,detail])
        if isinstance(n,(ast.Import,ast.ImportFrom)):
            for ordinal,a in enumerate(n.names):
                bound=a.asname or (a.name.split(".")[0] if isinstance(n,ast.Import) else a.name)
                if bound==name or bound=="*":
                    record("wildcard_import" if bound=="*" else "import_binding",[ordinal,a.name,a.asname])
        elif isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name:
            record("definition_binding",type(n).__name__)
        elif isinstance(n,ast.arg) and n.arg==name:record("parameter_binding")
        elif isinstance(n,ast.Name) and n.id==name and isinstance(n.ctx,(ast.Store,ast.Del)):
            record("name_"+type(n.ctx).__name__)
        elif isinstance(n,(ast.Global,ast.Nonlocal)) and name in n.names:record(type(n).__name__)
        elif isinstance(n,ast.ExceptHandler) and n.name==name:record("exception_binding")
        elif isinstance(n,(ast.MatchAs,ast.MatchStar)) and n.name==name:record("pattern_binding")
        elif isinstance(n,ast.MatchMapping) and n.rest==name:record("pattern_mapping_binding")
        elif isinstance(n,(ast.Attribute,ast.Subscript)) and isinstance(n.ctx,(ast.Store,ast.Del)):
            value=n
            while isinstance(value,(ast.Attribute,ast.Subscript)):value=value.value
            if isinstance(value,ast.Name) and value.id==name:record("member_"+type(n.ctx).__name__)
        if isinstance(n,ast.Call):
            spelling=p7_1d_dotted(n.func)
            if spelling and spelling.split(".")[-1] in {"exec","eval","globals","locals","vars","setattr","delattr","__import__","import_module"}:
                dynamic.append([span,spelling])
    return sorted(events,key=lambda v:(v[0][1:],v[1],str(v[3]))),sorted(dynamic,key=lambda v:v[0][1:])


def p7_1d_26_bound_expression(tree,root):
    # Record assignment RHS shape without executing values or following calls.
    output=[]
    for n in ast.walk(tree):
        if isinstance(n,ast.Assign):ts=n.targets;value=n.value
        elif isinstance(n,(ast.AnnAssign,ast.NamedExpr)):ts=[n.target];value=n.value
        else:continue
        def selected(t,v):
            if isinstance(t,ast.Name) and t.id==root:return [v]
            if isinstance(t,(ast.Tuple,ast.List)) and isinstance(v,(ast.Tuple,ast.List)) and len(t.elts)==len(v.elts):
                return [x for tt,vv in zip(t.elts,v.elts) for x in selected(tt,vv)]
            return []
        for v in [v for t in ts for v in selected(t,value)]:
            output.append([alias_span(n),type(v).__name__ if v is not None else None,
                           p7_1d_dotted(v) if v is not None else None,
                           p7_1d_dotted(v.func) if isinstance(v,ast.Call) else None])
    return sorted(output,key=lambda r:r[0][1:])


def p7_1d_26_review(catalogs,prior,objects):
    assert [r[:2] for r in catalogs]==[r[:2] for r in prior]
    cache={};binding_cache={}
    def tree(fi):
        if fi not in cache:
            path,blob,_=catalogs[fi];source=objects[blob]
            assert hashlib.sha1(b"blob "+str(len(source)).encode("ascii")+b"\0"+source).hexdigest()==blob
            enc,_=tokenize.detect_encoding(io.BytesIO(source).readline)
            cache[fi]=ast.parse(source.decode(enc),filename=path)
        return cache[fi]
    def inventory(fi,name):
        key=(fi,name)
        if key not in binding_cache:binding_cache[key]=p7_1d_26_binding_inventory(tree(fi),name)
        return binding_cache[key]
    def check(fi,name,expected,kind,ordinal=None):
        ev,dyn=inventory(fi,name)
        matches=[e for e in ev if e[0]==expected and e[1]==kind and e[2]
                 and (ordinal is None or e[3][0]==ordinal)]
        # No competing binder anywhere in the examined file. This is stronger
        # than absence of competing module-level binders, but not proof against
        # mutation by external code or dynamic name handling.
        return [fi,name,expected,ordinal,ev,dyn,len(matches)==len(ev)==1]
    out=[]
    for fi,r in enumerate(prior):
        rows=[]
        for ci,bs in r[2]:
            for ordinal,span,spelling,label,matches,hops in bs:
                if label not in {"one_hop_reexport_class_spelling","unqualified_module_basename_candidate",
                                 "no_supported_import_or_class_spelling"}:continue
                owner=next(n for n in ast.walk(tree(fi)) if isinstance(n,ast.ClassDef) and alias_span(n)==catalogs[fi][2][ci][0])
                assert alias_span(owner.bases[ordinal])==span and p7_1d_dotted(owner.bases[ordinal])==spelling
                root=spelling.split(".")[0] if spelling else ""
                routes=[];rhs=p7_1d_26_bound_expression(tree(fi),root)
                if hops:
                    for mid,member,ispan,iordinal,jspan,jo,target,tci in hops:
                        end=catalogs[target][2][tci]
                        checks=[check(fi,root,ispan,"import_binding",iordinal),
                                check(mid,member,jspan,"import_binding",jo),
                                check(target,end[1],end[0],"definition_binding")]
                        # Import explicitly precedes consumer definition.
                        ok=all(c[-1] for c in checks) and ispan[3:]<=span[1:3]
                        routes.append([target,tci,checks,"single_explicit_binder_each_file" if ok else "competing_or_nonmodule_binder"])
                    label2="reexport_lexical_binding_candidate" if len(routes)==1 and routes[0][-1]=="single_explicit_binder_each_file" else "reexport_binding_boundary"
                elif label=="unqualified_module_basename_candidate":
                    for ispan,iordinal,qualified,role,eligible,names in matches:
                        if not eligible:continue
                        for target in names:
                            # A same-directory basename is only a hypothesis
                            # about sys.path; never add it to the strict graph.
                            tree(target)
                            same_dir=r[0].rsplit("/",1)[0]==catalogs[target][0].rsplit("/",1)[0]
                            suffix=spelling.split(".")[1:]
                            candidates=[(tci,c) for tci,c in enumerate(catalogs[target][2]) if len(suffix)==1 and c[1]==suffix[0] and not c[2]]
                            if not candidates and suffix:
                                e,d=inventory(target,suffix[0])
                                routes.append([target,None,[check(fi,root,ispan,"import_binding",iordinal),
                                    [target,suffix[0],e,d,p7_1d_26_bound_expression(tree(target),suffix[0])]],
                                    "basename_member_expression_boundary"])
                            for tci,c in candidates:
                                checks=[check(fi,root,ispan,"import_binding",iordinal),check(target,c[1],c[0],"definition_binding")]
                                ok=same_dir and all(v[-1] for v in checks)
                                routes.append([target,tci,checks,"same_directory_lexical_candidate" if ok else "basename_binding_boundary"])
                    label2="basename_direct_class_candidate" if len(routes)==1 and routes[0][-1]=="same_directory_lexical_candidate" else "basename_indirect_or_ambiguous_boundary"
                else:
                    label2="assignment_expression_boundary" if rhs else "unsupported_binding_boundary"
                ev,dyn=inventory(fi,root)
                rows.append([ci,ordinal,spelling,label,label2,routes,rhs,ev,dyn])
        out.append([*r[:2],rows])
    return out,sorted(cache)


def p7_1d_26_overlay(catalogs,bases,review,include_basename=False):
    # Counterfactual projection only. Never mutate the accepted base ledger.
    result=json.loads(json.dumps(bases,ensure_ascii=True,separators=(",",":")))
    admitted=[]
    for fi,r in enumerate(review):
        for ci,ordinal,spelling,old,label,routes,*_ in r[2]:
            if label!="reexport_lexical_binding_candidate" and not (include_basename and label=="basename_direct_class_candidate"):continue
            assert len(routes)==1
            target,tci=routes[0][:2]
            current=result[fi][2][ci][1][ordinal]
            assert current[0]==ordinal and current[2] is None
            current[2]=[target,tci]
            admitted.append([fi,ci,ordinal,target,tci])
    return result,admitted


def p7_1d_26_orders(catalogs,paths,bases,sites,extended,origins):
    scans=[[*c,list(range(len(c[2]))),*s[2:]] for c,s in zip(catalogs,sites)]
    closure=p7_1d_19_closure(scans,paths,bases)
    ordermap={(fi,ci):(status,order) for fi,r in enumerate(closure) for ci,status,order in r[2]}
    def first(key,name):
        status,order=ordermap[key]
        if status!="lexical_order_candidate":return [status,[]]
        for fi,ci in order:
            if [fi,ci]==[-1,-1]:return ["implicit_root_uninspected",[]]
            methods=[[fi,ci,mi] for mi,m in enumerate(catalogs[fi][2][ci][6]) if m[1]==name]
            if methods:return ["unique_method_spelling_candidate" if len(methods)==1 else "duplicate_method_spelling",methods]
        return ["no_method_spelling_in_catalog",[]]
    output=[]
    for fi,(r,e,o) in enumerate(zip(closure,extended,origins)):
        ext=[]
        assert len(e[2])==len(o[2])
        for site,old in zip(e[2],o[2]):
            assert [site[0],site[3]]==old[:2]
            name=site[2];refs=sorted({(v[2],v[3]) for v in old[2]})
            cls=first((fi,site[3]),name) if site[1]=="cls" else None
            ext.append([site[0],site[3],[[*key,first(key,name)] for key in refs],cls])
        output.append([*r,ext])
    return output


def p7_1d_26_delta(before,after):
    assert [r[:2] for r in before]==[r[:2] for r in after]
    out=[];counts=Counter(files=len(before))
    for a,b in zip(before,after):
        lanes=[]
        for lane,old,new in zip(("class","self","super","extended"),a[2:],b[2:]):
            assert len(old)==len(new)
            counts[lane+"_population"]+=len(old)
            changes=[]
            for x,y in zip(old,new):
                assert x[0]==y[0]
                if x!=y:
                    counts[lane+"_changed"]+=1;changes.append([x,y])
                    if lane=="class":counts["class_"+x[1]+"_to_"+y[1]]+=1
                    if lane=="self":counts["self_"+x[2]+"_to_"+y[2]]+=1
                    if lane=="super":counts["super_"+x[3]+"_to_"+y[3]]+=1
            lanes.append(changes)
        out.append([*a[:2],*lanes])
    return out,dict(counts)


def test_p7_1d_26_binding_inventory_retains_shadow_and_dynamic_boundary():
    t=ast.parse("from x import A\ndef f(A):\n A=1\n globals()['A']=2\nclass B(A): pass\n")
    e,d=p7_1d_26_binding_inventory(t,"A")
    assert [v[1] for v in e]==["import_binding","parameter_binding","name_Store"]
    assert e[0][2] and not e[1][2] and d[0][1]=="globals"
    t=ast.parse("from x import A\nfrom y import *\ndel A\n")
    e,_=p7_1d_26_binding_inventory(t,"A")
    assert [v[1] for v in e]==["import_binding","wildcard_import","name_Del"]


def test_p7_1d_26_tuple_assignment_and_conditional_shape():
    t=ast.parse("other, walk = mod.other, mod.walk\nbase = A if flag else B\n")
    assert p7_1d_26_bound_expression(t,"walk")[0][1:]==["Attribute","mod.walk",None]
    assert p7_1d_26_bound_expression(t,"base")[0][1:]==["IfExp",None,None]


def test_p7_1d_26_overlay_is_separate_and_does_not_promote_basename():
    bases=[["a","a",[[0,[[0,[],None]],[]],[1,[[0,[],None]],[]],[2,[],[]]]]]
    review=[["a","a",[[0,0,"A","old","reexport_lexical_binding_candidate",[[0,2,[],"single_explicit_binder_each_file"]],[],[],[]],
                      [1,0,"B","old","basename_direct_class_candidate",[[0,2,[],"same_directory_lexical_candidate"]],[],[],[]]]]]
    overlay,edges=p7_1d_26_overlay([],bases,review)
    assert edges==[[0,0,0,0,2]] and overlay[0][2][1][1][0][2] is None
    both,edges=p7_1d_26_overlay([],bases,review,True)
    assert len(edges)==2 and both[0][2][1][1][0][2]==[0,2]
    assert all(b[1][0][2] is None for b in bases[0][2][:2])


def test_p7_1d_26_delta_preserves_unchanged_lane_and_counts():
    a=[["x","b",[[0,"unresolved_direct_base",[]]],[[["Call",1],0,"order_or_receiver_boundary",[]]],[],[]]]
    b=[["x","b",[[0,"lexical_order_candidate",[[0,0],[-1,-1]]]],[[["Call",1],0,"unique_method_spelling_candidate",[[0,0,0]]]],[],[]]]
    d,c=p7_1d_26_delta(a,b)
    assert c["class_changed"]==c["self_changed"]==1 and c["super_population"]==0
    assert d[0][2]==[[a[0][2][0],b[0][2][0]]] and d[0][4:]==[[],[]]


def p7_1d_26_evidence(catalogs,extended,all_class_shards,origin_shards,base_shards,objects):
    ac=[r for s in all_class_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    oc=[r for s in origin_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    prior=[r for s in base_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(ac)==len(oc)==len(prior)==len(catalogs)==1465
    assert [r[:2] for r in ac]==[r[:2] for r in oc]==[r[:2] for r in prior]==[r[:2] for r in extended]==[r[:2] for r in catalogs]
    paths=[[*r[:2],r[2]] for r in ac];bases=[[*r[:2],r[3]] for r in ac]
    sites=[[*r[:2],*r[7:9]] for r in ac];origins=[[*r[:2],r[4]] for r in oc]
    review,source_files=p7_1d_26_review(catalogs,prior,objects)
    before=p7_1d_26_orders(catalogs,paths,bases,sites,extended,origins)
    assert all(x[2:5]==[a[4],a[9],a[10]] for x,a in zip(before,ac))
    over1,admit1=p7_1d_26_overlay(catalogs,bases,review)
    over2,admit2=p7_1d_26_overlay(catalogs,bases,review,True)
    after1=p7_1d_26_orders(catalogs,paths,over1,sites,extended,origins)
    after2=p7_1d_26_orders(catalogs,paths,over2,sites,extended,origins)
    d1,c1=p7_1d_26_delta(before,after1);d2,c2=p7_1d_26_delta(after1,after2)
    counts=Counter(row[4] for r in review for row in r[2])
    counts.update(reviewed_expressions=sum(len(r[2]) for r in review),source_files=len(source_files),
         reexport_with_namespace_operation=sum(any(ch[5] for route in row[5] for ch in route[2]) for r in review for row in r[2] if row[4]=="reexport_lexical_binding_candidate"),
         reexport_overlay_edges=len(admit1),basename_overlay_extra_edges=len(admit2)-len(admit1))
    assert dict(counts)=={'reexport_lexical_binding_candidate': 11, 'basename_indirect_or_ambiguous_boundary': 1, 'basename_direct_class_candidate': 5, 'assignment_expression_boundary': 7, 'reviewed_expressions': 24, 'source_files': 23, 'reexport_with_namespace_operation': 4, 'reexport_overlay_edges': 11, 'basename_overlay_extra_edges': 5}
    assert c1=={'files': 1465, 'class_population': 1040, 'self_population': 3991, 'super_population': 82, 'extended_population': 1339, 'class_changed': 4, 'class_unresolved_direct_base_to_ancestor_boundary': 2, 'extended_changed': 14, 'class_unresolved_direct_base_to_lexical_order_candidate': 2, 'super_changed': 2, 'super_order_or_receiver_boundary_to_unique_method_spelling_candidate': 2}
    assert c2=={'files': 1465, 'class_population': 1040, 'self_population': 3991, 'super_population': 82, 'extended_population': 1339, 'class_changed': 5, 'class_unresolved_direct_base_to_ancestor_boundary': 1, 'class_unresolved_direct_base_to_lexical_order_candidate': 4, 'self_changed': 4, 'self_order_or_receiver_boundary_to_unique_method_spelling_candidate': 4, 'super_changed': 1, 'super_order_or_receiver_boundary_to_unique_method_spelling_candidate': 1}
    assert source_files==[220, 262, 441, 443, 541, 853, 1177, 1180, 1204, 1205, 1206, 1225, 1226, 1232, 1236, 1263, 1274, 1278, 1280, 1281, 1282, 1283, 1290]
    hashes=[triage_digest(v) for v in (catalogs,paths,bases,sites,extended,origins,prior,review,admit1,admit2,before,after1,after2,d1,d2)]
    assert hashes==['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', '8c19a04d4c640d5f11c8268252f0d97dd19cc40a105bef67ceebd3bb297f8145', '06febe463e03a6d1ab35af9ee39397e7beb9e6004222a668d4674479d4480d90', 'bdb5c16d5ad0de32e66d5f9330cae1643aadf9e908a7b9f2717590d2faca85ed', '3e1225eaafd777ebe0602013bd9bca24e9f744ab7883e962416e00007fca6af0', '2c7be5f2e69d02f8ac0ad3a63ab0ee594e17939afd278f41bde783ffeb71ac51', 'b7213a921a9d1308bb48d22d35581070c8a86f27f841f4441cea658dbe161d54', 'fe01d6b68051bac777bbce74de69961d1157c2174bf7af60d2e940b88b625c6f', '239684b3c86baf0bbb3e64baead74c4e77900b2c487f859e7a0e9c40c1e42bce', '1e916e786ae7977aaeacdbdad55c01806a688db610cf1f2d4a23c2b5f1cc597c', 'c87223696e9d35bb302fb7546d28994d0dc6bc13b6e72ede4454c6836e66401a', '3b99a2402a1572509c5c7d36699e7f190343b22e8d3fb76e32b24112c911c2e6', '65f243f3fc7cbfaa46d5a2f317d97d84761b048dd736c62c5396331bd15a6509', '16d06a3c20fc87acd195f45308531a0dd662d1470ec74eb91a638ded42a04e38', '16b904bb79ca925448f68174a4ac13e95384bfb6a627c878f08b5fc917fe6caa']

    payload=[[*r[:2],r[2],*a[2:],*b[2:]] for r,a,b in zip(review,d1,d2)]
    shards,recovered=[],[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    summary={"schema":"ae46/p7.1d.26/reexport-binding-and-inheritance-sensitivity/v1",
             "qualification_counts":dict(counts),"reexport_only_delta":c1,"additional_basename_delta":c2,
             "input_and_output_hashes":hashes,
             "hash_order":["catalog","base_paths","accepted_base_projection","receiver_sites","extended_sites",
                           "origin_projection","accepted_unresolved_transport","binding_review","reexport_overlay_edges",
                           "combined_overlay_edges","accepted_orders","reexport_orders","combined_orders",
                           "reexport_delta","additional_basename_delta"],
             "source_file_indices":source_files,"historical_edges_promoted":0,
             "runtime_binding_proven":False,"runtime_dispatch_proven":False,
             "shard_sha256":[json.loads(e)["sha256"] for e in shards]}
    return summary,shards


def p7_1d_27_review(catalogs, prior, objects):
    """Bounded, non-executing assignment-origin witnesses; never promote edges."""
    cache = {}
    paths = {r[0]: i for i, r in enumerate(catalogs)}
    def tree(fi):
        if fi not in cache:
            path, blob, _ = catalogs[fi]
            raw = objects[blob]
            assert hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest() == blob
            enc, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            cache[fi] = ast.parse(raw.decode(enc), filename=path)
        return cache[fi]
    def module(fi, spelling):
        p = spelling.replace(".", "/")
        exact = [paths[x] for x in (p+".py", p+"/__init__.py") if x in paths]
        same = catalogs[fi][0].rsplit("/",1)[0]+"/"+p+".py"
        if not exact and "." not in spelling and same in paths:
            return ["module", paths[same], "same_directory_hypothesis"]
        if len(exact)==1:
            return ["module", exact[0], "repository_path_hypothesis"]
        return ["boundary", "module_missing_or_ambiguous", spelling]
    def pairs(target,value):
        if isinstance(target,ast.Name):
            return [(target.id,value)]
        if isinstance(target,(ast.Tuple,ast.List)) and isinstance(value,(ast.Tuple,ast.List)) and len(target.elts)==len(value.elts):
            return [p for t,v in zip(target.elts,value.elts) for p in pairs(t,v)]
        return []
    def lookup(fi,name,scope,use,active):
        key=(fi,name,scope.lineno if scope is not None else 0)
        if key in active or len(active)>=20:
            return ["boundary","cycle_or_depth",fi,name]
        active=active+(key,)
        body=tree(fi).body if scope is None else scope.body
        rows=[]
        for n in body:
            if isinstance(n,ast.Assign):
                rows.extend((n,"assignment",v) for t in n.targets for k,v in pairs(t,n.value) if k==name)
            elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name) and n.target.id==name:
                rows.append((n,"assignment",n.value))
            elif isinstance(n,ast.Import):
                rows.extend((n,"import",a.name) for a in n.names if (a.asname or a.name.split(".")[0])==name and (a.asname or "." not in a.name))
            elif isinstance(n,ast.ImportFrom) and n.level==0:
                rows.extend((n,"from",(n.module,a.name)) for a in n.names if (a.asname or a.name)==name)
            elif isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name:
                rows.append((n,"definition",n))
        # Require unique direct binder and reject any additional visible stores.
        # Nested scope stores are deliberately conservative boundaries.
        inventory,dynamic=p7_1d_26_binding_inventory(tree(fi),name)
        if scope is not None:
            inventory=[r for r in inventory if scope.lineno<=r[0][1]<=scope.end_lineno]
        if not rows and scope is not None and not inventory:
            return lookup(fi,name,None,None,active)
        if len(rows)!=1 or len(inventory)!=1:
            return ["boundary","missing_or_competing_binding",fi,name,inventory]
        n,kind,v=rows[0]
        if use is not None and n.end_lineno>=use:
            return ["boundary","binding_not_before_use",fi,name,alias_span(n)]
        if kind=="assignment":
            result=expr(fi,v,scope,n.lineno,active)
        elif kind=="import":
            result=["result",module(fi,v)]
        elif kind=="from":
            m,member=v
            sub=module(fi,m+"."+member)
            if sub[0]=="module":
                result=["result",sub]
            else:
                mo=module(fi,m)
                result=lookup(mo[1],member,None,None,active) if mo[0]=="module" else ["result",mo]
        elif isinstance(v,ast.ClassDef):
            ids=[i for i,c in enumerate(catalogs[fi][2]) if c[0]==alias_span(v)]
            result=["result",["class",fi,ids[0]]] if len(ids)==1 else ["boundary","class_catalog_mismatch"]
        else:
            result=["boundary","nonclass_definition",fi,name]
        return ["binding",fi,name,alias_span(n),kind,dynamic,result]
    def terminal(result):
        while result[0] in ("binding","attribute","dynamic_import","literal_concat"):
            result=result[-1]
        return result[1] if result[0]=="result" else result
    def expr(fi,n,scope,use,active):
        if isinstance(n,ast.Name):
            return lookup(fi,n.id,scope,use,active)
        if isinstance(n,ast.Attribute):
            root=expr(fi,n.value,scope,use,active)
            m=terminal(root)
            tail=lookup(m[1],n.attr,None,None,active) if m[0]=="module" else ["boundary","nonmodule_attribute",n.attr]
            return ["attribute",alias_span(n),root,tail]
        if isinstance(n,ast.IfExp):
            return ["conditional",alias_span(n.test),ast.dump(n.test,include_attributes=False),
                    expr(fi,n.body,scope,use,active),expr(fi,n.orelse,scope,use,active)]
        if isinstance(n,ast.Constant) and isinstance(n.value,str):
            return ["result",["literal",n.value]]
        if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add):
            a,b=expr(fi,n.left,scope,use,active),expr(fi,n.right,scope,use,active)
            x,y=terminal(a),terminal(b)
            return ["literal_concat",alias_span(n),a,b,["result",["literal",x[1]+y[1]]]] if x[0]==y[0]=="literal" else ["boundary","nonliteral_concat",a,b]
        if isinstance(n,ast.Call) and p7_1d_dotted(n.func)=="importlib.import_module" and len(n.args)==1 and not n.keywords:
            inv,_=p7_1d_26_binding_inventory(tree(fi),"importlib")
            evidence=expr(fi,n.args[0],scope,use,active)
            value=terminal(evidence)
            if len(inv)==1 and inv[0][1]=="import_binding" and inv[0][3][1]=="importlib" and inv[0][2] and inv[0][0][3]<use and value[0]=="literal":
                return ["dynamic_import",alias_span(n),inv,evidence,["result",module(fi,value[1])]]
        return ["boundary","unsupported_expression",ast.dump(n,include_attributes=False) if n is not None else None]
    out=[]
    for fi,r in enumerate(prior):
        assert r[:2]==catalogs[fi][:2]
        rows=[]
        for b in r[2]:
            if b[4] not in ("assignment_expression_boundary","basename_indirect_or_ambiguous_boundary"):
                continue
            ci,ordinal=b[:2]
            owner=next(n for n in ast.walk(tree(fi)) if isinstance(n,ast.ClassDef) and alias_span(n)==catalogs[fi][2][ci][0])
            scopes=[n for n in ast.walk(tree(fi)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and owner in n.body]
            assert len(scopes)<=1
            base=owner.bases[ordinal]
            assert p7_1d_dotted(base)==b[2]
            witness=expr(fi,base,scopes[0] if scopes else None,owner.lineno,())
            rows.append([ci,ordinal,b[2],witness])
        out.append([*r[:2],rows])
    return out,sorted(cache)


def p7_1d_27_terminal_classes(witness):
    """Enumerate only complete lexical class endpoints; conditional arms stay separate."""
    kind=witness[0]
    if kind in ("binding","attribute","dynamic_import","literal_concat"):
        return p7_1d_27_terminal_classes(witness[-1])
    if kind=="conditional":
        return [c for arm in witness[-2:] for c in p7_1d_27_terminal_classes(arm)]
    if kind=="result" and witness[1][0]=="class":
        return [witness[1][1:]]
    return [None]


def p7_1d_27_sensitivity(catalogs, ac, extended, origins, prior, review):
    paths=[[*r[:2],r[2]] for r in ac]
    bases=[[*r[:2],r[3]] for r in ac]
    sites=[[*r[:2],*r[7:9]] for r in ac]
    accepted=p7_1d_26_orders(catalogs,paths,bases,sites,extended,origins)
    assert all(x[2:5]==[a[4],a[9],a[10]] for x,a in zip(accepted,ac))
    baseline,previous_edges=p7_1d_26_overlay(catalogs,bases,prior,True)
    before=p7_1d_26_orders(catalogs,paths,baseline,sites,extended,origins)
    fixed=[];conditional=[]
    for fi,r in enumerate(review):
        for ci,ordinal,_,witness in r[2]:
            endpoints=p7_1d_27_terminal_classes(witness)
            if len(endpoints)==1 and endpoints[0] is not None:
                fixed.append([fi,ci,ordinal,*endpoints[0]])
            elif len(endpoints)==2 and all(x is not None for x in endpoints):
                conditional.append([fi,ci,ordinal,endpoints])
    def overlay(edges):
        result=json.loads(json.dumps(baseline,ensure_ascii=True,separators=(",",":")))
        for fi,ci,ordinal,tfi,tci in edges:
            current=result[fi][2][ci][1][ordinal]
            assert current[0]==ordinal and current[2] is None
            current[2]=[tfi,tci]
        return result
    assert len(conditional)==2
    lanes=[["unconditional",fixed]]
    for a in range(2):
        for b in range(2):
            lanes.append(["arms_%d_%d"%(a,b),fixed+[[*c[:3],*c[3][arm]] for c,arm in zip(conditional,(a,b))]])
    results=[];deltas=[]
    for label,edges in lanes:
        after=p7_1d_26_orders(catalogs,paths,overlay(edges),sites,extended,origins)
        delta,counts=p7_1d_26_delta(before,after)
        results.append([label,edges,dict(counts),triage_digest(after),triage_digest(delta)])
        deltas.append(delta)
    payload=[[*r[:2],r[2],*[d[i][2:] for d in deltas]] for i,r in enumerate(review)]
    return fixed,conditional,results,payload


def p7_1d_27_fixture(sources, owner_name):
    catalogs=[];objects={};prior=[]
    for path,source in sources:
        raw=source.encode("utf-8")
        blob=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
        objects[blob]=raw
        classes=sorted((n for n in ast.walk(ast.parse(source)) if isinstance(n,ast.ClassDef)),key=lambda n:n.lineno)
        catalogs.append([path,blob,[[alias_span(n),n.name] for n in classes]])
        prior.append([path,blob,[[i,0,p7_1d_dotted(n.bases[0]),None,"assignment_expression_boundary"] for i,n in enumerate(classes) if n.name==owner_name]])
    review,_=p7_1d_27_review(catalogs,prior,objects)
    return next(b[-1] for r in review for b in r[2])


def test_p7_1d_27_tuple_alias_chain_and_indirect_class():
    witness=p7_1d_27_fixture([("a.py","import b as mod\nx,y = mod.A, 3\nclass C(x): pass\n"),("b.py","class A: pass\n")],"C")
    assert p7_1d_27_terminal_classes(witness)==[[1,0]]


def test_p7_1d_27_conditional_preserves_both_arms():
    witness=p7_1d_27_fixture([("a.py","class A: pass\nclass B: pass\ndef probe(flag):\n    base = A if flag else B\n    class C(base): pass\n")],"C")
    assert p7_1d_27_terminal_classes(witness)==[[0,0],[0,1]]
    assert witness[-1][0]=="conditional"


def test_p7_1d_27_competing_and_cyclic_origins_do_not_resolve():
    for source in ("class A: pass\nx=A\nx=A\nclass C(x): pass\n",
                   "x=y\ny=x\nclass C(x): pass\n",
                   "class A: pass\ndef f(A):\n    class C(A): pass\n"):
        witness=p7_1d_27_fixture([("a.py",source)],"C")
        assert p7_1d_27_terminal_classes(witness)==[None]


def test_p7_1d_27_literal_import_and_dynamic_argument_boundary():
    sources=[("a.py","import importlib\nPREFIX='b'\nm=importlib.import_module(PREFIX+'')\nclass C(m.A): pass\n"),("b.py","class A: pass\n")]
    assert p7_1d_27_terminal_classes(p7_1d_27_fixture(sources,"C"))==[[1,0]]
    sources[0]=("a.py","import importlib\nm=importlib.import_module(input())\nclass C(m.A): pass\n")
    assert p7_1d_27_terminal_classes(p7_1d_27_fixture(sources,"C"))==[None]


def p7_1d_27_evidence(catalogs,extended,all_class_shards,origin_shards,reexport_shards,objects):
    ac=[r for s in all_class_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    oc=[r for s in origin_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    prior=[r for s in reexport_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(ac)==len(oc)==len(prior)==len(catalogs)==1465
    assert [r[:2] for r in ac]==[r[:2] for r in oc]==[r[:2] for r in prior]==[r[:2] for r in extended]==[r[:2] for r in catalogs]
    origins=[[*r[:2],r[4]] for r in oc]
    review,files=p7_1d_27_review(catalogs,prior,objects)
    fixed,conditional,results,payload=p7_1d_27_sensitivity(catalogs,ac,extended,origins,prior,review)
    assert sum(len(r[2]) for r in review)==8 and len(fixed)==6 and len(conditional)==2
    assert len(results)==5 and len({r[3] for r in results})==1
    hashes=[triage_digest(v) for v in (prior,review,fixed,conditional,results,payload)]
    assert files==[345, 348, 361, 1177, 1204, 1219, 1220, 1222, 1224, 1225, 1226, 1230, 1232, 1233, 1235, 1236]
    assert hashes==['82bdccf69ea1f23b0e7b4fe4d45b7b8f6005b3fbb20bdc66c9a5425a03db3c60', '05157df134fa993c7b7f338431d888fed5cd60b65943ad8bab159354e0a4b36b', 'b70e46494b564b4236fd8d4b6afcf37a8dcf8a5dfe381fc32490a0bc050487f4', 'a5d75d145855d78192367b54bc5abfd5f33f89fad5bd70bf9dda54458371417c', 'aa42c026383e2d0e25f6d0f96f2686a4f7ef26a62a7c1a80e1f7fdca0fcea01d', '4c74cad5eb41a9a5f5c8743799059be410c8ecdd8f32d17874db04cab8c236f6']
    shards=[];recovered=[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    return {"schema":"ae46/p7.1d.27/assignment-origin-conditional-inheritance/v1",
            "source_file_indices":files,"expressions":8,"single_endpoint_candidates":fixed,
            "conditional_endpoint_candidates":conditional,"sensitivity_lanes":results,
            "input_and_output_hashes":hashes,"hash_order":["prior","review","fixed","conditional","lanes","payload"],
            "historical_edges_promoted":0,"runtime_binding_proven":False,"runtime_dispatch_proven":False,
            "shard_sha256":[json.loads(e)["sha256"] for e in shards]},shards



def p7_1d_28_scope_review(catalogs, ac, reexport, assignment, objects):
    """Separate nested lexical hypotheses; no execution, no historical promotion."""
    classes={(i,j):c for i,r in enumerate(catalogs) for j,c in enumerate(r[2])}
    projection=[[*r[:2],r[3]] for r in ac]
    projected,_=p7_1d_26_overlay(catalogs,projection,reexport,True)
    lanes={};records={};sources=[]
    # A direct-base candidate may include all conditional arms, not a selected arm.
    for fi,r in enumerate(projected):
        for ci,bs,_ in r[2]:
            lanes[fi,ci]=[[[b[2]]] if b[2] is not None else [[None]] for b in bs]
    for fi,r in enumerate(assignment):
        for ci,ordinal,_,w in r[2]:
            endpoints=p7_1d_27_terminal_classes(w)
            lanes[fi,ci][ordinal]=[[e] for e in endpoints]
    def owner_chain(n,parents):
        out=[]
        while n in parents:
            n=parents[n]
            if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef,ast.Lambda)):
                out.append(n)
        return out
    for fi,r in enumerate(catalogs):
        if not any(c[2] for c in r[2]):continue
        source=objects[r[1]]
        assert hashlib.sha1(b"blob "+str(len(source)).encode("ascii")+b"\0"+source).hexdigest()==r[1]
        enc,_=tokenize.detect_encoding(io.BytesIO(source).readline)
        tree=ast.parse(source.decode(enc),filename=r[0]);sources.append(fi)
        nodes=list(ast.walk(tree));parents={child:n for n in nodes for child in ast.iter_child_nodes(n)}
        classnodes={tuple(alias_span(n)):n for n in nodes if isinstance(n,ast.ClassDef)}
        binding_cache={}
        def inventory(name):
            if name not in binding_cache:binding_cache[name]=p7_1d_26_binding_inventory(tree,name)
            return binding_cache[name]
        for ci,c in enumerate(r[2]):
            if not c[2]:continue
            cls=classnodes[tuple(c[0])]
            chain=owner_chain(cls,parents)
            scope=chain[0] if chain else None
            direct=isinstance(scope,(ast.FunctionDef,ast.AsyncFunctionDef)) and cls in scope.body
            def in_scope(ev):
                return scope is not None and scope.lineno<=ev[0][1]<=scope.end_lineno
            own,own_dynamic=inventory(cls.name)
            local=[e for e in own if in_scope(e)]
            unique=direct and len(local)==1 and local[0][0]==alias_span(cls) and local[0][1]=="definition_binding"
            calls=[];method_calls=[]
            for n in nodes:
                if not isinstance(n,ast.Call):continue
                ch=owner_chain(n,parents)
                if isinstance(n.func,ast.Name) and n.func.id==cls.name and scope is not None and ch and ch[0] is scope:
                    calls.append([alias_span(n),"post_definition_direct_name_candidate" if unique and n.lineno>cls.end_lineno else "binding_or_order_boundary"])
                if len(ch)<2 or ch[1] is not cls or ch[0] not in cls.body or not isinstance(n.func,ast.Attribute):continue
                recv=n.func.value
                kind=None
                if isinstance(recv,ast.Call) and isinstance(recv.func,ast.Name) and recv.func.id=="super" and not recv.args and not recv.keywords:
                    kind="zero_argument_super_spelling"
                elif isinstance(recv,ast.Name) and recv.id=="self":
                    kind="self_spelling"
                if kind:method_calls.append([alias_span(n),alias_span(ch[0]),kind,n.func.attr])
            bases=[]
            for ordinal,base in enumerate(cls.bases):
                spelling=p7_1d_dotted(base);root=spelling.split(".")[0] if spelling else ""
                ev,dyn=inventory(root)
                local_base=[e for e in ev if in_scope(e)]
                visible=local_base if local_base else [e for e in ev if e[2]]
                # Evidence is intentionally conservative: one binder before the class.
                # Assignment-origin witnesses retain their own stricter source checks.
                body=scope.body if local_base and direct else tree.body
                allowed={tuple(alias_span(n)) for n in body if isinstance(n,(ast.Import,ast.ImportFrom,ast.ClassDef))}
                bound=len(visible)==1 and tuple(visible[0][0]) in allowed and visible[0][0][3]<cls.lineno and visible[0][1] in ("import_binding","definition_binding")
                witness=next((w for j,o,_,w in assignment[fi][2] if j==ci and o==ordinal),None)
                alternatives=[v[0] for v in lanes[fi,ci][ordinal]]
                if not bound and witness is None:alternatives=[None]
                bases.append([ordinal,alias_span(base),spelling,visible,dyn,bound,witness is not None,alternatives])
            records[fi,ci]=[ci,alias_span(cls),[alias_span(n) for n in chain],direct,unique,local,own_dynamic,bases,calls,method_calls]
    # A finite per-class lexical C3 sensitivity, using the accepted parent graph
    # outside this nested scope review. No mutation of the historical graph.
    root=(-1,-1);cache={};active=set()
    def orders(key):
        if key in cache:return cache[key]
        if key in active:return [["cycle",[]]]
        c=classes[key];rec=records.get(key)
        if c[4] or c[5] or (rec is not None and (not rec[3] or not rec[4])):
            return [["scope_or_binding_boundary",[]]]
        if c[2] and rec is None:return [["scope_or_binding_boundary",[]]]
        options=[b[-1] for b in rec[7]] if rec is not None else [[v[0] for v in b] for b in lanes[key]]
        combos=[[]]
        for opts in options:
            if len(combos)*len(opts)>16:return [["alternative_limit",[]]]
            combos=[a+[b] for a in combos for b in opts]
        active.add(key);result=[]
        for combo in combos:
            if any(v is None for v in combo):
                result.append(["unresolved_base",[]]);continue
            parents=[tuple(v) for v in combo]
            if len(set(parents))!=len(parents):
                result.append(["duplicate_base",[]]);continue
            if not parents:result.append(["lexical_order_candidate",[list(key),list(root)]]);continue
            parent_options=[orders(p) for p in parents]
            combinations=[[]]
            for opts in parent_options:
                if len(combinations)*len(opts)>16:
                    combinations=None;break
                combinations=[a+[b] for a in combinations for b in opts]
            if combinations is None:result.append(["alternative_limit",[]]);continue
            for combo2 in combinations:
                if any(s!="lexical_order_candidate" for s,_ in combo2):
                    result.append(["ancestor_boundary",[]]);continue
                merged=p7_1d_19_c3_merge([[tuple(v) for v in order] for _,order in combo2]+[parents])
                result.append(["inconsistent_c3",[]] if merged is None else ["lexical_order_candidate",[list(key),*[list(v) for v in merged]]])
        active.remove(key);cache[key]=result
        return result
    def method(order,kind,name):
        for pair in order[1:] if kind=="zero_argument_super_spelling" else order:
            if tuple(pair)==root:return ["implicit_root_uninspected",[]]
            matches=[[*pair,i] for i,m in enumerate(classes[tuple(pair)][6]) if m[1]==name]
            if matches:return ["unique_method_spelling_candidate" if len(matches)==1 else "duplicate_method_spelling",matches]
        return ["no_method_spelling",[]]
    out=[];counts=Counter(files=len(catalogs),nested_classes=len(records),source_files=len(sources))
    for fi,r in enumerate(catalogs):
        rr=[]
        for ci,c in enumerate(r[2]):
            if (fi,ci) not in records:continue
            rec=records[fi,ci];oo=orders((fi,ci))
            dispatch=[[m,[[status,method(order,m[2],m[3]) if status=="lexical_order_candidate" else ["order_boundary",[]]] for status,order in oo]] for m in rec[9]]
            rr.append([*rec,oo,dispatch])
            counts.update(base_expressions=len(rec[7]),direct_function_definitions=int(rec[3]),unique_local_definitions=int(rec[4]),constructor_spelling_sites=len(rec[8]),method_spelling_sites=len(rec[9]),order_alternatives=len(oo))
            counts.update(x[1] for x in rec[8])
            counts.update("order_"+x[0] for x in oo)
            for _,dd in dispatch:
                counts.update("dispatch_"+m[0] for _,m in dd)
        out.append([*r[:2],rr])
    return out,sources,dict(counts)


def p7_1d_28_fixture(source, edges=(), conditional=()):
    raw=source.encode("utf-8")
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
    tree=ast.parse(source);path="fixture.py"
    c=p7_1d_19_catalog(path,blob,tree,p7_1d_7_parent_index(tree),[path,blob,[]])
    projection=[[i,[[o,[],next((list(target) for j,b,target in edges if (j,b)==(i,o)),None)] for o in range(len(row[3]))],[]] for i,row in enumerate(c[2])]
    assignments=[[ci,0,"base",["conditional",[],None,["result",["class",0,a]],["result",["class",0,b]]]] for ci,a,b in conditional]
    review,_,_=p7_1d_28_scope_review([c],[[path,blob,[],projection]],[[path,blob,[]]],[[path,blob,assignments]],{blob:raw})
    return review[0][2]


def test_p7_1d_28_post_definition_call_and_super_order():
    row=p7_1d_28_fixture("class A:\n def m(self): pass\ndef f():\n class B(A):\n  def m(self): super().m()\n B()\n",[(1,0,(0,0))])[0]
    assert row[8][0][1]=="post_definition_direct_name_candidate"
    assert row[-2]==[["lexical_order_candidate",[[0,1],[0,0],[-1,-1]]]]
    assert row[-1][0][1][0][1]==["unique_method_spelling_candidate",[[0,0,0]]]


def test_p7_1d_28_competing_binder_and_conditional_definition():
    rows=p7_1d_28_fixture("def f(flag):\n class A: pass\n A=object\n A()\n if flag:\n  class B: pass\n B()\n")
    assert all(r[-2]==[["scope_or_binding_boundary",[]]] for r in rows)
    assert all(r[8][0][1]=="binding_or_order_boundary" for r in rows)


def test_p7_1d_28_conditional_order_and_dispatch_remain_distinct():
    row=p7_1d_28_fixture("class A:\n def m(self): pass\nclass B:\n def m(self): pass\ndef f(flag):\n base=A if flag else B\n class C(base):\n  def m(self): super().m()\n C()\n",conditional=[(2,0,1)])[0]
    assert [o[1][1] for o in row[-2]]==[[0,0],[0,1]]
    assert [d[1][1] for d in row[-1][0][1]]==[[[0,0,0]],[[0,1,0]]]


def test_p7_1d_28_parameter_shadow_keeps_base_unresolved():
    row=p7_1d_28_fixture("class A: pass\ndef f(A):\n class B(A): pass\n B()\n",[(1,0,(0,0))])[0]
    assert row[-2]==[["unresolved_base",[]]]
    assert row[8][0][1]=="post_definition_direct_name_candidate"


def p7_1d_28_evidence(catalogs,all_class_shards,reexport_shards,assignment_shards,objects):
    ac=[r for s in all_class_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    reexport=[r for s in reexport_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assignment=[r for s in assignment_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(catalogs)==len(ac)==len(reexport)==len(assignment)==1465
    assert [r[:2] for r in catalogs]==[r[:2] for r in ac]==[r[:2] for r in reexport]==[r[:2] for r in assignment]
    review,files,counts=p7_1d_28_scope_review(catalogs,ac,reexport,assignment,objects)
    hashes=[triage_digest(v) for v in (catalogs,ac,reexport,assignment,review)]
    assert files==[202, 220, 506, 508, 510, 853, 857, 884, 892, 893, 896, 897, 900, 903, 906, 911, 912, 923, 934, 981, 993, 1014, 1019, 1027, 1028, 1044, 1077, 1110, 1196, 1197, 1212, 1218, 1225, 1226, 1227, 1232, 1236, 1238, 1263, 1287, 1290, 1299, 1332, 1335, 1355, 1374]
    assert counts=={'files': 1465, 'nested_classes': 94, 'source_files': 46, 'base_expressions': 42, 'direct_function_definitions': 85, 'unique_local_definitions': 85, 'constructor_spelling_sites': 84, 'method_spelling_sites': 28, 'order_alternatives': 96, 'post_definition_direct_name_candidate': 76, 'order_ancestor_boundary': 3, 'order_unresolved_base': 8, 'order_lexical_order_candidate': 76, 'dispatch_unique_method_spelling_candidate': 27, 'binding_or_order_boundary': 8, 'order_scope_or_binding_boundary': 9, 'dispatch_order_boundary': 3}
    assert hashes==['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', '9380ac31f29e72db73691f1cd948edfd3c36be0e2b90cf17623de6f1fc5114fd', '82bdccf69ea1f23b0e7b4fe4d45b7b8f6005b3fbb20bdc66c9a5425a03db3c60', '4c74cad5eb41a9a5f5c8743799059be410c8ecdd8f32d17874db04cab8c236f6', 'da651e736566230e45beaa9340fba005ef63a101519f67c19c401305bf140ecd']
    shards=[];recovered=[]
    for i in range(0,len(review),100):
        raw=json.dumps(review[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==review and len(shards)==15
    return {"schema":"ae46/p7.1d.28/nested-lexical-scope-and-dispatch/v1",
            "qualification_counts":counts,"source_file_indices":files,"input_and_output_hashes":hashes,
            "hash_order":["catalog","all_class","reexport","assignment","scope_review"],
            "historical_edges_promoted":0,"runtime_binding_proven":False,"runtime_dispatch_proven":False,
            "shard_sha256":[json.loads(e)["sha256"] for e in shards]},shards



def p7_1d_29_residual_review(catalogs, ac, nested, objects):
    """Reconcile residual causes without erasing historical boundaries."""
    cache={}
    def parsed(fi):
        if fi not in cache:
            path,blob,_=catalogs[fi];raw=objects[blob]
            assert hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()==blob
            enc,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
            tree=ast.parse(raw.decode(enc),filename=path)
            nodes=list(ast.walk(tree));parents={c:n for n in nodes for c in ast.iter_child_nodes(n)}
            cache[fi]=(tree,nodes,parents,{tuple(alias_span(n)):n for n in nodes if isinstance(n,ast.ClassDef)})
        return cache[fi]
    def region(n,parents):
        chain=[]
        while n in parents:
            p=parents[n]
            if isinstance(p,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Lambda,ast.Module)):
                return (alias_span(p) if not isinstance(p,ast.Module) else None),list(reversed(chain))
            field=next(k for k,v in ast.iter_fields(p) if v is n or isinstance(v,list) and n in v)
            if isinstance(p,(ast.If,ast.For,ast.AsyncFor,ast.While,ast.With,ast.AsyncWith,ast.Try,ast.ExceptHandler,ast.Match,ast.match_case)):
                if not hasattr(p,"lineno"):return None,list(reversed(chain))
                chain.append([alias_span(p),field])
            n=p
        return None,list(reversed(chain))
    def external(fi,node):
        tree,nodes,parents,_=parsed(fi)
        spelling=p7_1d_dotted(node)
        root=spelling.split(".")[0] if spelling else ""
        ev,dyn=p7_1d_26_binding_inventory(tree,root)
        # Explicit finite builtin spelling set; no runtime lookup.
        if spelling in {"int","dict","list","str","RuntimeError"} and not ev:
            return ["builtin_spelling_candidate",spelling,ev,dyn,[]]
        imports=[]
        enclosing=node
        while enclosing in parents and not isinstance(enclosing,(ast.FunctionDef,ast.AsyncFunctionDef,ast.Module)):
            enclosing=parents[enclosing]
        local=[e for e in ev if not isinstance(enclosing,ast.Module) and enclosing.lineno<=e[0][1]<=enclosing.end_lineno]
        visible=local if local else [e for e in ev if e[2]]
        body=enclosing.body if local else tree.body
        for n in body:
            if isinstance(n,ast.Import):
                for a in n.names:
                    bound=a.asname or a.name.split(".")[0]
                    prefix=bound if a.asname else a.name
                    if bound==root and spelling and spelling.startswith(prefix+"."):
                        imports.append([alias_span(n),a.name,a.asname])
            elif isinstance(n,ast.ImportFrom) and n.level==0:
                for a in n.names:
                    if (a.asname or a.name)==root and spelling==root:
                        imports.append([alias_span(n),n.module+"."+a.name,a.asname])
        # Only known external module-prefix or imported ABC spellings; keep
        # all root binders, including multiple imports of one package.
        eligible=[v for v in imports if v[0][3]<node.lineno and v[1] in {"ctypes","urllib.request","abc.ABC"}]
        if len(eligible)==1 and visible and all(e[1]=="import_binding" and any(alias_span(n)==e[0] for n in body if isinstance(n,(ast.Import,ast.ImportFrom))) for e in visible):
            return ["external_import_spelling_candidate",spelling,ev,dyn,eligible,visible]
        return ["external_or_unresolved_boundary",spelling,ev,dyn,imports]
    def ancestor(fi,ci,active=()):
        if (fi,ci) in active or len(active)>=16:return ["ancestor_cycle_or_cap",fi,ci]
        tree,_,_,cn=parsed(fi);c=catalogs[fi][2][ci];n=cn[tuple(c[0])]
        if n.decorator_list or n.keywords:
            ds=[]
            for d in n.decorator_list:
                root=p7_1d_dotted(d.func if isinstance(d,ast.Call) else d)
                ev,dyn=p7_1d_26_binding_inventory(tree,root.split(".")[0] if root else "")
                ds.append([alias_span(d),ast.dump(d,include_attributes=False),ev,dyn])
            return ["decorated_or_keyword_ancestor_boundary",fi,ci,ds,[ast.dump(k,include_attributes=False) for k in n.keywords]]
        bases=ac[fi][3][ci][1]
        if any(b[2] is None for b in bases):
            return ["ancestor_unresolved_base",fi,ci,[[b[0],external(fi,n.bases[b[0]])] for b in bases if b[2] is None]]
        return ["ancestor_catalog_projection",fi,ci,[ancestor(*b[2],active+((fi,ci),)) for b in bases]]
    out=[];counts=Counter(files=len(catalogs))
    for fi,r in enumerate(nested):
        rr=[]
        for old in r[2]:
            ci=old[0];orders=old[-2]
            counts["nested_classes"]+=1
            if any(z[0]=="lexical_order_candidate" for z in orders):
                rr.append([ci,"preserved_prior_lexical_candidate",orders]);counts["preserved_prior_lexical_candidate"]+=1;continue
            counts["residual_classes"]+=1
            tree,nodes,parents,cn=parsed(fi);n=cn[tuple(old[1])]
            scope,guards=region(n,parents)
            ev,dyn=p7_1d_26_binding_inventory(tree,n.name)
            local=old[5];unique=len(local)==1 and local[0][0]==old[1] and local[0][1]=="definition_binding"
            calls=[]
            callnodes={tuple(alias_span(z)):z for z in nodes if isinstance(z,ast.Call)}
            for span,_ in old[8]:
                call=callnodes[tuple(span)];cs,cg=region(call,parents)
                # Same or descendant control-arm sequence and source order, not dominance.
                label="same_or_descendant_region_post_definition_spelling" if unique and cs==scope and cg[:len(guards)]==guards and call.lineno>n.end_lineno else "region_or_order_boundary"
                calls.append([span,cs,cg,label]);counts[label]+=1
            evidence=[]
            for b in old[7]:
                for target in b[-1]:
                    if target is None:evidence.append([b[0],external(fi,n.bases[b[0]])])
                    else:evidence.append([b[0],ancestor(*target)])
            if guards and unique and not n.bases and not n.decorator_list and not n.keywords:
                label="guarded_implicit_root_order_candidate"
                candidate=[[fi,ci],[-1,-1]]
            elif guards:
                label="guarded_ancestor_or_binding_boundary";candidate=[]
            elif evidence and all(v[1][0] in {"builtin_spelling_candidate","external_import_spelling_candidate"} for v in evidence):
                label="external_base_spelling_qualified_order_boundary";candidate=[]
            else:
                label="ancestor_order_boundary";candidate=[]
            counts[label]+=1
            for _,e in evidence:
                counts[e[0]]+=1
                if e[0]=="ancestor_unresolved_base":
                    for _,z in e[3]:counts["ancestor_"+z[0]]+=1
            rr.append([ci,label,orders,scope,guards,local,dyn,evidence,calls,candidate])
        out.append([*r[:2],rr])
    return out,sorted(cache),dict(counts)


def p7_1d_29_fixture(source,edges=()):
    raw=source.encode("utf-8");blob=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
    tree=ast.parse(source);path="fixture.py"
    c=p7_1d_19_catalog(path,blob,tree,p7_1d_7_parent_index(tree),[path,blob,[]])
    projection=[[i,[[o,[],next((list(t) for j,b,t in edges if (j,b)==(i,o)),None)] for o in range(len(row[3]))],[]] for i,row in enumerate(c[2])]
    ac=[[path,blob,[],projection]];objects={blob:raw}
    nested,_,_=p7_1d_28_scope_review([c],ac,[[path,blob,[]]],[[path,blob,[]]],objects)
    review,_,_=p7_1d_29_residual_review([c],ac,nested,objects)
    return review[0][2]


def test_p7_1d_29_guard_arm_and_descendant_region_not_dominance():
    row=p7_1d_29_fixture("def f(flag):\n if flag:\n  class A: pass\n  if flag: A()\n else: A()\n A()\n")[0]
    assert row[1]=="guarded_implicit_root_order_candidate" and row[-1]==[[0,0],[-1,-1]]
    assert [c[-1] for c in sorted(row[-2],key=lambda c:c[0][1:])]==["same_or_descendant_region_post_definition_spelling","region_or_order_boundary","region_or_order_boundary"]


def test_p7_1d_29_builtin_spelling_and_shadow_boundary():
    row=p7_1d_29_fixture("def f():\n class A(int): pass\n")[0]
    assert row[7][0][1][0]=="builtin_spelling_candidate" and row[-1]==[]
    row=p7_1d_29_fixture("def f(int):\n class A(int): pass\n")[0]
    assert row[7][0][1][0]=="external_or_unresolved_boundary" and row[-1]==[]


def test_p7_1d_29_external_import_scope_and_competing_binding():
    row=p7_1d_29_fixture("def other():\n import ctypes\ndef f():\n import ctypes\n class A(ctypes.Structure): pass\n")[0]
    assert row[7][0][1][0]=="external_import_spelling_candidate"
    row=p7_1d_29_fixture("def f():\n import ctypes\n ctypes=object\n class A(ctypes.Structure): pass\n")[0]
    assert row[7][0][1][0]=="external_or_unresolved_boundary"


def test_p7_1d_29_decorated_ancestor_not_promoted():
    row=p7_1d_29_fixture("from dataclasses import dataclass\n@dataclass\nclass A: pass\ndef f():\n class B(A): pass\n",[(1,0,(0,0))])[0]
    assert row[7][0][1][0]=="decorated_or_keyword_ancestor_boundary"
    assert row[-1]==[] and row[2]==[["ancestor_boundary",[]]]


def p7_1d_29_evidence(catalogs,all_class_shards,nested_shards,objects):
    ac=[r for s in all_class_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    nested=[r for s in nested_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(catalogs)==len(ac)==len(nested)==1465
    assert [r[:2] for r in catalogs]==[r[:2] for r in ac]==[r[:2] for r in nested]
    review,files,counts=p7_1d_29_residual_review(catalogs,ac,nested,objects)
    hashes=[triage_digest(v) for v in (catalogs,ac,nested,review)]
    assert files==[202, 220, 347, 510, 541, 1014, 1196, 1197, 1218, 1227, 1238, 1263, 1287, 1290, 1374]
    assert counts=={'files': 1465, 'nested_classes': 94, 'residual_classes': 20, 'same_or_descendant_region_post_definition_spelling': 18, 'ancestor_order_boundary': 3, 'decorated_or_keyword_ancestor_boundary': 7, 'external_base_spelling_qualified_order_boundary': 8, 'external_import_spelling_candidate': 2, 'preserved_prior_lexical_candidate': 74, 'builtin_spelling_candidate': 6, 'ancestor_unresolved_base': 1, 'ancestor_external_import_spelling_candidate': 1, 'guarded_implicit_root_order_candidate': 4, 'guarded_ancestor_or_binding_boundary': 5}
    assert hashes==['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', '9380ac31f29e72db73691f1cd948edfd3c36be0e2b90cf17623de6f1fc5114fd', 'da651e736566230e45beaa9340fba005ef63a101519f67c19c401305bf140ecd', 'aeb6cb1405e57e1e92eb6ecc1e148c9f1da3d7238acd36394763314a4d65bd92']
    shards=[];recovered=[]
    for i in range(0,len(review),100):
        raw=json.dumps(review[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw)
        assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==review and len(shards)==15
    return {"schema":"ae46/p7.1d.29/residual-nested-boundary-reconciliation/v1",
            "qualification_counts":counts,"source_file_indices":files,"input_and_output_hashes":hashes,
            "hash_order":["catalog","all_class","nested_review","residual_review"],
            "historical_edges_promoted":0,"runtime_binding_proven":False,"runtime_dispatch_proven":False,
            "shard_sha256":[json.loads(e)["sha256"] for e in shards]},shards



# Exact Git-verified declaration reconstruction, not normal module import or
# execution of the original containing function/control path.
P7_1D_30_CHILD = r"""
import abc, ast, builtins, ctypes, dataclasses, json, re, sys, types, typing
import urllib.request
import __future__
data=json.load(sys.stdin)
trees={int(i):ast.parse(s) for i,s in data["sources"].items()}
modules={}
def namespace(fi):
    if fi not in modules:
        m=types.ModuleType("p7_1d_30_file_"+str(fi));sys.modules[m.__name__]=m
        m.__dict__.update({"dataclass":dataclasses.dataclass,"field":dataclasses.field,
                           "ABC":abc.ABC,"abstractmethod":abc.abstractmethod,
                           "ctypes":ctypes,"urllib":urllib,"MappingProxyType":types.MappingProxyType,
                           "Mapping":typing.Mapping,"Dict":typing.Dict,"List":typing.List,
                           "Any":typing.Any,"Optional":typing.Optional,"re":re,"calls":[]})
        modules[fi]=m
    return modules[fi].__dict__
def run(fi,n):
    # Source's original annotation compilation mode, not the probe's mode.
    future=any(isinstance(x,ast.ImportFrom) and x.module=="__future__" and
               any(a.name=="annotations" for a in x.names) for x in trees[fi].body)
    exec(compile(ast.Module(body=[n],type_ignores=[]),"<p7.1d.30 verified declaration>", "exec",
                 flags=__future__.annotations.compiler_flag if future else 0,dont_inherit=True),namespace(fi))
def exact_class(fi,line,name):
    found=[n for n in ast.walk(trees[fi]) if isinstance(n,ast.ClassDef) and n.lineno==line and n.name==name]
    assert len(found)==1
    run(fi,found[0]);return namespace(fi)[name]
def top(fi,name):
    nodes=[n for n in trees[fi].body if
           isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==name or
           isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name]
    assert len(nodes)==1
    run(fi,nodes[0]);return namespace(fi)[name]
# Execute only these ancestor declarations and the exact snapshot helpers needed
# by the selected behavioral probe. No original module's initialization executes.
for n in ("MAX_FILES","MAX_FILE_BYTES","MAX_TOTAL_BYTES","PATH","IterativeAuditError","_require_path","_normalize_files"):
    top(202,n)
ancestors={(202,1):exact_class(202,126,"RepositorySnapshot"),
           (347,3):exact_class(347,41,"SemanticGraphAdapter")}
ancestors[(541,0)]=exact_class(541,6,"SemanticNode")
top(541,"SemanticEdge")
ancestors[(541,2)]=exact_class(541,60,"SemanticGraph")
snapshot=ancestors[(202,1)]
assert dataclasses.is_dataclass(snapshot) and snapshot.__dataclass_params__.frozen
assert tuple(f.name for f in dataclasses.fields(snapshot))==("files",)
for key,names in (((541,0),("node_id","entity_type","attributes","metadata")),((541,2),("nodes","edges"))):
    parent=ancestors[key]
    assert dataclasses.is_dataclass(parent) and tuple(f.name for f in dataclasses.fields(parent))==names
abc_parent=ancestors[(347,3)]
assert abc_parent.__mro__==(abc_parent,abc.ABC,object)
assert abc_parent.__abstractmethods__==frozenset(("export","capabilities","identity_mapping","loss_report"))
try:abc_parent()
except TypeError:pass
else:raise AssertionError("abstract base instantiated")
external={"int":int,"dict":dict,"list":list,"str":str,"RuntimeError":RuntimeError,
          "ctypes.Structure":ctypes.Structure,"urllib.request.HTTPRedirectHandler":urllib.request.HTTPRedirectHandler}
records=[];mros=[]
for fi,ci,line,name,origin in data["cases"]:
    ns=namespace(fi)
    if isinstance(origin,str):
        base=external[origin]
    else:
        base=ancestors[tuple(origin)]
        ns[base.__name__]=base
    ns["calls"]=[];ns["digest"]="p7.1d.30-probe-digest"
    child=exact_class(fi,line,name)
    assert child.__bases__==(base,) and child.__mro__==(child,*base.__mro__)
    if name=="Stub":
        obj=child({})
        assert type(obj) is child and obj.snapshot_sha256==ns["digest"] and dict(obj.files)=={}
        try:obj.files={}
        except dataclasses.FrozenInstanceError:pass
        else:raise AssertionError("frozen inherited field mutated")
        behavior="snapshot_property_override_and_frozen_field"
    elif name=="LegacyAdapter":
        obj=child()
        assert not child.__abstractmethods__ and type(obj.export()) is object
        assert obj.capabilities()==obj.identity_mapping()==obj.loss_report()=={}
        behavior="abc_concrete_implementation"
    elif base is ancestors[(541,0)]:
        obj=child("n","kind");other=child("m","kind")
        assert obj.node_id=="n" and obj.entity_type=="kind" and obj.attributes=={} and obj.metadata=={}
        obj.attributes["probe"]=1
        assert other.attributes=={} and type(obj) is child
        behavior="dataclass_node_fields_and_factory_isolation"
    elif base is ancestors[(541,2)]:
        obj=child();other=child()
        assert obj.nodes==obj.edges==[] and obj.to_dict()=={"nodes":[],"edges":[]}
        obj.nodes.append(ancestors[(541,0)]("n","kind"))
        assert other.nodes==[] and obj.to_dict()["nodes"][0]["id"]=="n"
        if "to_dict" in child.__dict__:
            assert len(ns["calls"])==2 and all(v is obj for v in ns["calls"])
            behavior="dataclass_graph_factory_and_super_override"
        else:behavior="dataclass_graph_factory_and_serialization"
    elif base is ctypes.Structure:
        obj=child();obj.FileAttributes=3;obj.ReparseTag=7
        assert obj.FileAttributes==3 and obj.ReparseTag==7
        assert ctypes.sizeof(child)==2*ctypes.sizeof(ctypes.c_uint32)
        behavior="ctypes_field_layout_without_os_call"
    elif base is urllib.request.HTTPRedirectHandler:
        obj=child();assert obj.redirect_request(None,None,302,"",{}, "https://example.invalid") is None
        behavior="redirect_override_without_network"
    elif name=="StringSubclass":
        obj=child("x")
        try:"prefix"+obj
        except AssertionError as e:assert str(e)=="namespace subclass used in concatenation"
        else:raise AssertionError("radd override not exercised")
        assert ns["calls"]==["concat"]
        behavior="str_reflected_add_override"
    elif base is RuntimeError:
        obj=child("marker");assert str(obj)=="marker"
        try:raise obj
        except RuntimeError as e:assert e is obj
        behavior="exception_identity"
    else:
        value={int:3,dict:{"a":1},list:[1],str:"s"}[base]
        obj=child(value);assert type(obj) is child and obj==value
        behavior="builtin_subclass_construction"
    assert type(obj) is child
    records.append([fi,ci,origin,behavior,True,True])
    mros.append([fi,ci,[[v.__module__,v.__qualname__] for v in child.__mro__],type(child).__qualname__])
print(json.dumps({"records":records,"observed_mros":mros,"implementation":sys.implementation.name,
                  "version":list(sys.version_info[:3])},sort_keys=True,separators=(",",":")))
"""


def p7_1d_30_material(catalogs,residual,objects):
    sources={};cases=[]
    def source(fi):
        if fi not in sources:
            path,blob,_=catalogs[fi];raw=objects[blob]
            assert hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()==blob
            enc,_=tokenize.detect_encoding(io.BytesIO(raw).readline);sources[fi]=raw.decode(enc)
    for fi,r in enumerate(residual):
        assert r[:2]==catalogs[fi][:2]
        for n in r[2]:
            if n[1] in ("preserved_prior_lexical_candidate","guarded_implicit_root_order_candidate"):continue
            ci=n[0];c=catalogs[fi][2][ci];assert len(n[7])==1 and n[7][0][0]==0
            e=n[7][0][1]
            if e[0] in ("builtin_spelling_candidate","external_import_spelling_candidate"):
                origin=e[1]
            else:
                assert e[0] in ("decorated_or_keyword_ancestor_boundary","ancestor_unresolved_base")
                origin=e[1:3];source(origin[0])
            source(fi);cases.append([fi,ci,c[0][1],c[1],origin])
    return sources,cases


def p7_1d_30_probe(sources,cases):
    import subprocess,sys,tempfile
    # Isolated interpreter, detached cwd. No network request or repo module import.
    with tempfile.TemporaryDirectory(prefix="p7-1d-30-") as cwd:
        result=subprocess.run([sys.executable,"-I","-c",P7_1D_30_CHILD],
            input=json.dumps({"sources":sources,"cases":cases}),text=True,
            capture_output=True,cwd=cwd,timeout=20,check=False)
        assert result.returncode==0, result.stderr[-4000:]
    return json.loads(result.stdout)


def p7_1d_30_validate_records(cases,observed,expected):
    rows=observed["records"];mros=observed["observed_mros"]
    assert len(rows)==len(mros)==len(cases)
    assert rows==expected
    for case,row,mro in zip(cases,rows,mros):
        assert row[:2]==mro[:2]==case[:2] and row[2]==case[-1]
        assert row[-2:]==[True,True]
        assert len(mro[2])>=3 and mro[2][0]==["p7_1d_30_file_"+str(case[0]),case[3]]
        assert mro[2][-1]==["builtins","object"]
    return rows


def p7_1d_30_control():
    cases=[[0,0,1,"Child","int"]]
    expected=[[0,0,"int","builtin_subclass_construction",True,True]]
    observed={"records":json.loads(json.dumps(expected)),"observed_mros":[[0,0,[["p7_1d_30_file_0","Child"],["builtins","int"],["builtins","object"]],"type"]]}
    return cases,observed,expected


def test_p7_1d_30_record_identity_and_behavior_contract():
    a,b,c=p7_1d_30_control()
    assert p7_1d_30_validate_records(a,b,c)==c
    b["records"][0][3]="unqualified_behavior"
    try:p7_1d_30_validate_records(a,b,c)
    except AssertionError:pass
    else:raise AssertionError("incorrect behavior accepted")


def test_p7_1d_30_false_identity_and_wrong_mro_rejected():
    for mode in ("identity","mro"):
        a,b,c=p7_1d_30_control()
        if mode=="identity":b["records"][0][-2]=False
        else:b["observed_mros"][0][2][0][1]="Other"
        try:p7_1d_30_validate_records(a,b,c)
        except AssertionError:pass
        else:raise AssertionError("incorrect identity evidence accepted")


def test_p7_1d_30_missing_case_rejected():
    a,b,c=p7_1d_30_control();b["records"]=[]
    try:p7_1d_30_validate_records(a,b,c)
    except AssertionError:pass
    else:raise AssertionError("missing case accepted")


def test_p7_1d_30_tampered_source_rejected_before_execution():
    cat=[["fixture.py","0"*40,[[["ClassDef",1,0,1,18],"A"]]]]
    row=[0,"external_base_spelling_qualified_order_boundary",[],None,[],[],[],[[0,["builtin_spelling_candidate","int"]]]]
    try:p7_1d_30_material(cat,[["fixture.py","0"*40,[row]]],{"0"*40:b"class A(int): pass"})
    except AssertionError:pass
    else:raise AssertionError("unverified source admitted")


def p7_1d_30_evidence(catalogs,residual_shards,objects):
    residual=[r for s in residual_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(catalogs)==len(residual)==1465
    sources,cases=p7_1d_30_material(catalogs,residual,objects)
    assert sorted(sources)==[202, 220, 347, 510, 541, 1014, 1196, 1218, 1263, 1287, 1290, 1374]
    assert cases==[[202, 2, 1477, 'Stub', [202, 1]], [220, 2, 442, 'FileAttributeTagInfo', 'ctypes.Structure'], [510, 0, 105, 'IntSubclass', 'int'], [510, 1, 107, 'DictSubclass', 'dict'], [510, 2, 109, 'ListSubclass', 'list'], [510, 3, 111, 'StrSubclass', 'str'], [1014, 0, 97, 'LegacyAdapter', [347, 3]], [1196, 1, 139, 'StringSubclass', 'str'], [1218, 0, 143, 'Marker', 'RuntimeError'], [1263, 0, 178, 'Derived', [541, 2]], [1287, 1, 187, 'DerivedGraph', [541, 2]], [1287, 2, 191, 'DerivedNode', [541, 0]], [1290, 1, 220, 'Derived', [541, 2]], [1290, 2, 224, 'DerivedNode', [541, 0]], [1290, 3, 345, 'Derived', [541, 2]], [1374, 1, 71, 'NoRedirect', 'urllib.request.HTTPRedirectHandler']]
    expected=[[202, 2, [202, 1], 'snapshot_property_override_and_frozen_field', True, True], [220, 2, 'ctypes.Structure', 'ctypes_field_layout_without_os_call', True, True], [510, 0, 'int', 'builtin_subclass_construction', True, True], [510, 1, 'dict', 'builtin_subclass_construction', True, True], [510, 2, 'list', 'builtin_subclass_construction', True, True], [510, 3, 'str', 'builtin_subclass_construction', True, True], [1014, 0, [347, 3], 'abc_concrete_implementation', True, True], [1196, 1, 'str', 'str_reflected_add_override', True, True], [1218, 0, 'RuntimeError', 'exception_identity', True, True], [1263, 0, [541, 2], 'dataclass_graph_factory_and_serialization', True, True], [1287, 1, [541, 2], 'dataclass_graph_factory_and_serialization', True, True], [1287, 2, [541, 0], 'dataclass_node_fields_and_factory_isolation', True, True], [1290, 1, [541, 2], 'dataclass_graph_factory_and_serialization', True, True], [1290, 2, [541, 0], 'dataclass_node_fields_and_factory_isolation', True, True], [1290, 3, [541, 2], 'dataclass_graph_factory_and_super_override', True, True], [1374, 1, 'urllib.request.HTTPRedirectHandler', 'redirect_override_without_network', True, True]]
    observed=p7_1d_30_probe(sources,cases)
    records=p7_1d_30_validate_records(cases,observed,expected)
    bykey={(r[0],r[1]):r for r in records}
    assert len(bykey)==16
    payload=[[*r[:2],[[n[0],n[1],bykey.get((fi,n[0]))] for n in r[2]]] for fi,r in enumerate(residual)]
    hashes=[triage_digest(v) for v in (catalogs,residual,cases,records,payload)]
    assert hashes==['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', 'aeb6cb1405e57e1e92eb6ecc1e148c9f1da3d7238acd36394763314a4d65bd92', 'cc32b09366d38588bb404c4453f067b8a7911bf82d5fd98993fb8b6bf60a3b43', '429c807742a665fc27efdf94391728134182084cd2b534adf5ae690b5a969b6f', '825673865242ae24c9912dc874502fb123675beffe71490c6bda8b044592a511']
    shards=[];recovered=[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw);assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    return {"schema":"ae46/p7.1d.30/isolated-exact-declaration-runtime-qualification/v1",
            "files":1465,"source_file_indices":sorted(sources),"nested_classes":94,
            "probe_cases":16,"external_base_cases":8,"decorated_ancestor_cases":7,"abc_ancestor_cases":1,
            "runtime_observation":observed,"input_and_output_hashes":hashes,
            "hash_order":["catalog","residual_review","cases","normalized_runtime_records","payload"],
            "original_module_runtime_binding_proven":False,"original_context_dispatch_proven":False,
            "historical_edges_promoted":0,"shard_sha256":[json.loads(e)["sha256"] for e in shards]},shards



P7_1D_31_OBSERVER = r"""
import builtins, contextlib, dataclasses, pathlib, sys, types

@contextlib.contextmanager
def p33_generated_initializers(registry):
    # CPython 3.11 dataclass implementation seam; no filename-only inference.
    original=dataclasses._create_fn
    def wrapped(*args,**kwargs):
        fn=original(*args,**kwargs)
        if fn.__name__=="__init__":registry[id(fn)]=fn
        return fn
    dataclasses._create_fn=wrapped
    try:yield
    finally:dataclasses._create_fn=original

def p34_raw_code_owners(receiver,code):
    # Raw MRO dictionaries only: never invoke the member or its descriptor.
    # Coverage is limited to exact Python functions and standard wrappers.
    mro=type.__getattribute__(receiver,"__mro__")
    matches=[]
    for i,cls in enumerate(mro):
        for name,raw in type.__getattribute__(cls,"__dict__").items():
            if type(raw) is types.FunctionType:
                functions=[("function",raw)]
            elif type(raw) is property:
                functions=[("property_getter",raw.fget),("property_setter",raw.fset),("property_deleter",raw.fdel)]
            elif type(raw) in (staticmethod,classmethod):
                functions=[("staticmethod" if type(raw) is staticmethod else "classmethod",raw.__func__)]
            else:
                continue
            for kind,fn in functions:
                if type(fn) is types.FunctionType and fn.__code__ is code:
                    matches.append((i,cls,name,kind))
    return matches

def p34_owner_receipt(receiver,code,triple):
    matches=p34_raw_code_owners(receiver,code)
    assert len(matches)==1, ("ambiguous or missing raw code ownership",len(matches))
    index,cls,name,kind=matches[0]
    assert (cls.__module__,cls.__qualname__,name)==tuple(triple)
    assert kind in ("function","property_getter")
    mro=type.__getattribute__(receiver,"__mro__")
    same_name=tuple(i for i,owner in enumerate(mro) if name in type.__getattribute__(owner,"__dict__"))
    assert index in same_name
    return (index,kind,same_name)

def p35_call_instruction(code,offset):
    import dis
    instructions=list(dis.get_instructions(code,show_caches=True))
    indices=[i for i,v in enumerate(instructions) if v.offset==offset]
    assert len(indices)==1
    i=indices[0]
    while i>0 and instructions[i].opname=="CACHE":
        i-=1
    op=instructions[i]
    assert op.opname=="CALL", ("unexpected caller instruction",op.opname,offset)
    pos=op.positions
    assert all(type(v) is int for v in (pos.lineno,pos.end_lineno,pos.col_offset,pos.end_col_offset))
    return op.offset,(pos.lineno,pos.end_lineno,pos.col_offset,pos.end_col_offset)

def p35_super_frame_receipt(receiver,callee,root,name):
    # Finite lane: child and immediate base each directly own the named function.
    cls=type(receiver);mro=type.__getattribute__(cls,"__mro__")
    assert len(mro)>=2
    derived=type.__getattribute__(cls,"__dict__")[name]
    base=type.__getattribute__(mro[1],"__dict__")[name]
    assert type(derived) is type(base) is types.FunctionType
    caller=callee.f_back
    assert caller is not None and caller.f_code is derived.__code__ and callee.f_code is base.__code__
    assert caller.f_locals.get(caller.f_code.co_varnames[0]) is receiver
    assert callee.f_locals.get(callee.f_code.co_varnames[0]) is receiver
    assert caller.f_locals.get("__class__") is cls
    assert caller.f_globals.get("super",caller.f_builtins.get("super")) is builtins.super
    offset,pos=p35_call_instruction(caller.f_code,caller.f_lasti)
    path=pathlib.Path(caller.f_code.co_filename).resolve().relative_to(pathlib.Path(root).resolve()).as_posix()
    return [path,caller.f_code.co_firstlineno,caller.f_code.co_qualname,caller.f_lasti,offset,list(pos)]

class Observer:
    def __init__(self,root,cases,resolve_base):
        self.root=pathlib.Path(root).resolve()
        self.cases={(str(self.root/c["path"]),c["line"],c["name"]):c for c in cases if c["lane"]!="deferred_native"}
        self.resolve_base=resolve_base
        self.events={}
        self.receivers={}
        self.generated={}
        self.provenance=set()
        self.negative=set()
        self.owner_receipts=set()
        self.super_call_receipts=[]
    def member_receipt(self,cls,method,code):
        raw=vars(cls)[method]
        fn=raw.fget if isinstance(raw,property) else raw
        assert isinstance(fn,types.FunctionType) and fn.__code__ is code
        if self.generated.get(id(fn)) is fn:
            assert method=="__init__" and raw is fn and "__dataclass_fields__" in vars(cls)
            assert dataclasses.is_dataclass(cls)
            return ("dataclass_generated_init",None,None)
        path=pathlib.Path(code.co_filename).resolve().relative_to(self.root).as_posix()
        return ("property_getter" if isinstance(raw,property) else "python_function",path,code.co_firstlineno)
    def receipts(self):
        return [list(x) for x in sorted(self.provenance)]
    def negatives(self):
        return [list(x) for x in sorted(self.negative)]
    @contextlib.contextmanager
    def observe(self):
        original=builtins.__build_class__
        oldprofile=sys.getprofile()
        assert oldprofile is None
        def build(fn,name,*bases,**kwargs):
            result=original(fn,name,*bases,**kwargs)
            code=fn.__code__
            case=self.cases.get((code.co_filename,code.co_firstlineno,name))
            if case is not None:
                base=self.resolve_base(case)
                assert result.__bases__==(base,) and result.__mro__==(result,*base.__mro__)
                assert result.__qualname__==case["owner"]+".<locals>."+name
                key=(case["fi"],case["ci"])
                event=self.events.setdefault(key,{"creations":0,"mro":[[v.__module__,v.__qualname__] for v in result.__mro__],"methods":set()})
                assert event["mro"]==[[v.__module__,v.__qualname__] for v in result.__mro__]
                event["creations"]+=1
                codes={}
                for cls in result.__mro__:
                    for method,value in vars(cls).items():
                        if isinstance(value,property): value=value.fget
                        if isinstance(value,types.FunctionType):
                            codes[value.__code__]=[cls.__module__,cls.__qualname__,method]
                self.receivers[id(result)]=(result,key,codes)
                neg={(1196,1):"__radd__",(1227,1):"__get__"}.get(key)
                if neg is not None:
                    fn=vars(result)[neg]
                    self.negative.add((*key,neg,*self.member_receipt(result,neg,fn.__code__)))
            return result
        def profile(frame,event,arg):
            if event!="call":return
            code=frame.f_code
            if not code.co_varnames or not code.co_argcount:return
            # Only record methods of registered actual class objects. No descriptor lookup.
            if code not in self.codes:return
            selfobj=frame.f_locals.get(code.co_varnames[0])
            entry=self.receivers.get(id(type(selfobj)))
            if entry is not None and entry[0] is type(selfobj) and code in entry[2]:
                triple=tuple(entry[2][code])
                self.events[entry[1]]["methods"].add(triple)
                cls,= [v for v in entry[0].__mro__ if (v.__module__,v.__qualname__)==triple[:2]]
                self.provenance.add((*entry[1],*triple,*self.member_receipt(cls,triple[2],code)))
                owner_receipt=p34_owner_receipt(entry[0],code,triple)
                self.owner_receipts.add((*entry[1],*triple,*owner_receipt))
                # Observe only the accepted later-owner lane, never general dispatch.
                if entry[1]==(1290,3) and tuple(triple)==("graph_engine.model.semantic_graph","SemanticGraph","to_dict"):
                    assert owner_receipt==(1,"function",(0,1))
                    self.super_call_receipts.append([*entry[1],*triple,*p35_super_frame_receipt(selfobj,frame,self.root,"to_dict")])
        # Update code filter immediately after class creation; use event-local
        # member code identities rather than names for profile attribution.
        self.codes=set()
        def wrapped(fn,name,*bases,**kwargs):
            result=build(fn,name,*bases,**kwargs)
            entry=self.receivers.get(id(result))
            if entry is not None:self.codes.update(entry[2])
            return result
        try:
            builtins.__build_class__=wrapped
            sys.setprofile(profile)
            yield
        finally:
            sys.setprofile(oldprofile)
            builtins.__build_class__=original
    def rows(self):
        return [[*key,event["creations"],event["mro"],[list(v) for v in sorted(event["methods"])]] for key,event in sorted(self.events.items())]
"""

P7_1D_31_CHILD = r"""
import ctypes, importlib, io, json, pathlib, sys, urllib.request
from unittest.mock import patch
import pytest
from contextlib import redirect_stdout
data=json.load(sys.stdin);root=pathlib.Path(data["root"]).resolve()
sys.path[:0]=[str(root),str(root/"tests/structural_organization"),str(root/"docs/audit-engine/regression-campaign")]
sys.dont_write_bytecode=True
def base(case):
    owner,name=case["base"]
    return getattr(importlib.import_module(owner),name)
observer=Observer(root,data["cases"],base)

# Direct original-context calls; two are explicit external-interface seams.
with redirect_stdout(sys.stderr),p33_generated_initializers(observer.generated):
    controller=importlib.import_module("audit_engine.semantic_audit.ae29.controller")
    evidence=importlib.import_module("audit_engine.semantic_audit.ae32b.evidence_tools")
    reps=importlib.import_module("profile_p6f4e_representations")
    neutral=importlib.import_module("graph_engine.model.snapshot_integrity")
    publisher=importlib.import_module("tools.ae32c_trusted_publisher")
    with observer.observe():
        stub=controller._snapshot_stub("p7.1d.31-digest")
        assert stub.snapshot_sha256=="p7.1d.31-digest" and dict(stub.files)=={}
    with observer.observe():
        result=reps.semantic_gate(neutral)
        assert set(result)=={"current","flat","compact"}
        assert all(v["unsupported_capture"]>0 and v["detachment"]==2 for v in result.values())
    class Kernel:
        def GetFileInformationByHandleEx(self,*args):raise AssertionError("unreplaced")
    class Call:
        def __call__(self,handle,kind,pointer,size):
            assert handle==7 and kind==9 and size==2*ctypes.sizeof(ctypes.c_uint32)
            fields=ctypes.cast(pointer,ctypes.POINTER(ctypes.c_uint32))
            fields[0]=17;fields[1]=3
            return 1
    kernel=Kernel();kernel.GetFileInformationByHandleEx=Call()
    with observer.observe():
        assert evidence._windows_handle_attributes(kernel,7)==17
    requests=[]
    class Opener:
        def open(self,request,timeout):
            assert timeout==60;requests.append(request.full_url)
            return io.BytesIO(b"probe-only")
    def fake_opener(handler):
        obj=handler()
        assert obj.redirect_request(None,None,302,"",{},"https://example.invalid") is None
        return Opener()
    with patch.object(urllib.request,"build_opener",fake_opener),observer.observe():
        assert publisher._download_artifact("https://example.invalid","probe-token","owner/repo",1)==b"probe-only"
    assert requests==["https://example.invalid/repos/owner/repo/actions/artifacts/1/zip"]

    class Plugin:
        def __init__(self):self.passed=[]
        @pytest.hookimpl(hookwrapper=True)
        def pytest_runtest_call(self,item):
            with observer.observe():yield
        def pytest_runtest_logreport(self,report):
            if report.when=="call" and report.passed:self.passed.append(report.nodeid)
    plugin=Plugin()
    status=pytest.main(["-q","-p","no:cacheprovider","-o","addopts=",*data["nodes"]],plugins=[plugin])
    assert status==0 and sorted(plugin.passed)==sorted(data["nodes"]), (status,plugin.passed)
print(json.dumps({"rows":observer.rows(),"member_receipts":observer.receipts(),"negative_receipts":observer.negatives(),"owner_receipts":[list(x) for x in sorted(observer.owner_receipts)],"super_call_receipts":observer.super_call_receipts,"passed":sorted(plugin.passed),"implementation":sys.implementation.name,"version":list(sys.version_info[:3])},sort_keys=True,separators=(",",":")))
"""


def p7_1d_31_material(catalogs,residual,objects):
    import pathlib
    mode={202:"direct",220:"mocked_external",510:"direct",1374:"mocked_external",1238:"deferred_native"}
    node_suffix={(1263,0):"[subclass-graph_type]",(1287,1):"[graph_subclass]",(1287,2):"[record_subclass]",
                 (1290,1):"[graph_subclass]",(1290,2):"[record_subclass]"}
    sources={};cases=[];nodes=[]
    def tree(fi):
        if fi not in sources:
            path,blob,_=catalogs[fi];raw=objects[blob]
            assert hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()==blob
            enc,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
            sources[fi]=ast.parse(raw.decode(enc),filename=path)
        return sources[fi]
    for fi,r in enumerate(residual):
        assert r[:2]==catalogs[fi][:2]
        for n in r[2]:
            if n[1]=="preserved_prior_lexical_candidate":continue
            ci=n[0];c=catalogs[fi][2][ci];t=tree(fi)
            cls=next(z for z in ast.walk(t) if isinstance(z,ast.ClassDef) and alias_span(z)==c[0])
            fn=next(z for z in ast.walk(t) if isinstance(z,ast.FunctionDef) and z.lineno==c[2][-1][1])
            lane=mode.get(fi,"pytest")
            if not n[7]:base=["builtins","object"]
            else:
                assert len(n[7])==1
                origin=n[7][0][1]
                if origin[0]=="builtin_spelling_candidate":base=["builtins",origin[1]]
                elif origin[0]=="external_import_spelling_candidate":base=origin[1].rsplit(".",1)
                else:
                    ai,ac=origin[1:3];tree(ai)
                    base=[catalogs[ai][0][:-3].replace("/","."),catalogs[ai][2][ac][1]]
            cases.append({"fi":fi,"ci":ci,"path":r[0],"line":cls.lineno,"name":cls.name,"owner":fn.name,"lane":lane,"base":base})
            if lane=="pytest":nodes.append(r[0]+"::"+fn.name+node_suffix.get((fi,ci),""))
    return cases,sorted(set(nodes)),sorted(sources)


P7_1D_31A_HISTORICAL_CHILD = r"""
import json, pathlib, sys
import pytest
from contextlib import redirect_stdout
data=json.load(sys.stdin)
root=pathlib.Path(data["root"]).resolve()
sys.path[:0]=[str(root),str(root/"tests/structural_organization")]
sys.dont_write_bytecode=True
assert len(data["cases"])==len(data["nodes"])==1
observer=Observer(root,data["cases"],lambda _:object)
class Plugin:
    def __init__(self):self.passed=[]
    @pytest.hookimpl(hookwrapper=True)
    def pytest_runtest_call(self,item):
        with observer.observe():yield
    def pytest_runtest_logreport(self,report):
        if report.when=="call" and report.passed:self.passed.append(report.nodeid)
plugin=Plugin()
with redirect_stdout(sys.stderr):
    status=pytest.main(["-q","-p","no:cacheprovider","-o","addopts=",*data["nodes"]],plugins=[plugin])
    assert status==0 and plugin.passed==data["nodes"],(status,plugin.passed)
print(json.dumps({"rows":observer.rows(),"member_receipts":observer.receipts(),"negative_receipts":observer.negatives(),"owner_receipts":[list(x) for x in sorted(observer.owner_receipts)],"super_call_receipts":observer.super_call_receipts,"passed":plugin.passed,"implementation":sys.implementation.name,
                  "version":list(sys.version_info[:3])},sort_keys=True,separators=(",",":")))
"""

P7_1D_31A_NODE = "tests/structural_organization/test_f2k6b2d2b_effective_binding.py::test_static_binding_does_not_invoke_descriptor"
P7_1D_31A_TREE = "0f5ac28f20a7aedeb6f8db6b918d6ae563e1e2af"
P7_1D_31A_COMMIT = "195ce226b4b60cf4ab96d7b11f2897c7baba3748"
P7_1D_31A_CAPSULE = "docs/audit-engine/regression-campaign/p7_1d_31a_historical_blobs.json"
P7_1D_31A_CAPSULE_SHA256 = "49db4346be5c45834f42e7ed406c574fb2c7777cef90614d574b54ad7f434792"
P7_1D_31A_DESCRIPTOR_BLOB = "e940489e624ef9f8dd379418e8e6d62c7dd0883b"


def p7_1d_31a_decode(raw):
    assert hashlib.sha256(raw).hexdigest()==P7_1D_31A_CAPSULE_SHA256
    entries=json.loads(raw)
    assert len(entries)==17
    blobs={}
    for oid,encoded in entries.items():
        packed=base64.b64decode(encoded,validate=True)
        dec=zlib.decompressobj()
        value=dec.decompress(packed,1024*1024+1)
        assert len(value)<=1024*1024 and dec.eof and not dec.unused_data and not dec.unconsumed_tail
        assert hashlib.sha1(b"blob "+str(len(value)).encode("ascii")+b"\0"+value).hexdigest()==oid
        blobs[oid]=value
    assert sum(map(len,blobs.values()))<=2*1024*1024
    return blobs


def p7_1d_31a_partition(cases,nodes):
    assert len(nodes)==len(set(nodes))==11 and P7_1D_31A_NODE in nodes
    path=P7_1D_31A_NODE.split("::")[0]
    historical=[c for c in cases if c["path"]==path]
    assert len(historical)==1 and historical[0]["lane"]=="pytest"
    c=historical[0]
    assert (c["fi"],c["ci"],c["name"],c["owner"],c["base"])==(
        1227,1,"Sentinel","test_static_binding_does_not_invoke_descriptor",["builtins","object"])
    current=[c for c in cases if c["path"]!=path]
    assert len(current)==19
    return current,[n for n in nodes if n!=P7_1D_31A_NODE],historical,[P7_1D_31A_NODE]


def p7_1d_31a_materialize(root,target):
    # Actual historical tracked tree, not old source patched into current imports.
    # No git fetch, checkout mutation, runtime package install or credentials.
    import test_f2b6_cumulative_extraction_gate as gate
    rows=gate.tree_rows()
    _,r2a=gate.oi09_r2a_producer_rows(rows)
    historical=gate.f2k6b2d2b_historical_rows(r2a)
    assert len(historical)==2581 and gate.git_tree(historical)==P7_1D_31A_TREE
    current={p:(mode,oid) for p,mode,oid in rows}
    blobs=p7_1d_31a_decode((root/P7_1D_31A_CAPSULE).read_bytes())
    missing={oid for p,mode,oid in historical if current.get(p)!=(mode,oid)}
    assert missing==set(blobs)
    assert [oid for p,_,oid in historical if p==P7_1D_31A_NODE.split("::")[0]]==[P7_1D_31A_DESCRIPTOR_BLOB]
    for path,mode,oid in historical:
        rel=Path(path)
        assert not rel.is_absolute() and ".." not in rel.parts
        raw=blobs[oid] if oid in blobs else (root/rel).read_bytes()
        assert gate.blob_id(raw)==oid,path
        dest=target/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(raw)
        dest.chmod(int(mode,8)&0o777)
    return {"commit":P7_1D_31A_COMMIT,"tree":P7_1D_31A_TREE,"tracked_leaves":len(historical),
            "restored_blobs":sorted(blobs),"capsule_sha256":P7_1D_31A_CAPSULE_SHA256,
            "scope":"historical tracked source bytes; no historical Git metadata or dependency environment replay"}


def p7_1d_31a_run(root,cases,nodes,child,timeout):
    import os,subprocess,sys
    env=dict(os.environ);env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"]="1";env.pop("PYTEST_ADDOPTS",None)
    result=subprocess.run([sys.executable,"-I","-c",P7_1D_31_OBSERVER+child],
        input=json.dumps({"root":str(root),"cases":cases,"nodes":nodes}),
        text=True,capture_output=True,cwd=root,env=env,timeout=timeout,check=False)
    assert result.returncode==0,result.stderr[-12000:]
    observed=json.loads(result.stdout)
    assert observed["passed"]==nodes
    assert sorted(tuple(r[:2]) for r in observed["rows"])==sorted(
        (c["fi"],c["ci"]) for c in cases if c["lane"]!="deferred_native")
    return observed


def p7_1d_31_probe(root,cases,nodes):
    import tempfile,time
    current,current_nodes,historical,history_nodes=p7_1d_31a_partition(cases,nodes)
    # Retain a single 90-second child execution budget for both interpreters.
    deadline=time.monotonic()+90
    first=p7_1d_31a_run(root,current,current_nodes,P7_1D_31_CHILD,deadline-time.monotonic())
    with tempfile.TemporaryDirectory(prefix="p7-1d-31a-") as directory:
        historic_root=Path(directory)
        receipt=p7_1d_31a_materialize(root,historic_root)
        remaining=deadline-time.monotonic()
        assert remaining>0,"historical materialization exhausted shared budget"
        second=p7_1d_31a_run(historic_root,historical,history_nodes,P7_1D_31A_HISTORICAL_CHILD,remaining)
    assert (first["implementation"],first["version"])==(second["implementation"],second["version"])
    return {"passed":sorted(first["passed"]+second["passed"]),
        "rows":sorted(first["rows"]+second["rows"],key=lambda r:r[:2]),
        "implementation":first["implementation"],"version":first["version"],
        "member_receipts":first["member_receipts"]+second["member_receipts"],
        "negative_receipts":first["negative_receipts"]+second["negative_receipts"],
        "owner_receipts":first["owner_receipts"]+second["owner_receipts"],
        "super_call_receipts":first["super_call_receipts"]+second["super_call_receipts"],
        "contexts":{"current":{"nodes":current_nodes,"observed_case_keys":[r[:2] for r in first["rows"]]},
                    "historical":{**receipt,"nodes":history_nodes,"observed_case_keys":[r[:2] for r in second["rows"]]}}}


def test_p7_1d_31a_capsule_exact_git_objects():
    raw=(ROOT/P7_1D_31A_CAPSULE).read_bytes()
    blobs=p7_1d_31a_decode(raw)
    assert b"        return candidates\n" in blobs["0b321e8a3e1c2d6e750c8dcca47db13ae1de6b91"]
    try:p7_1d_31a_decode(raw+b" ")
    except AssertionError:pass
    else:raise AssertionError("tampered capsule accepted")


def test_p7_1d_31a_partition_fails_closed():
    historic={"fi":1227,"ci":1,"path":P7_1D_31A_NODE.split("::")[0],"name":"Sentinel",
              "lane":"pytest","owner":"test_static_binding_does_not_invoke_descriptor",
              "base":["builtins","object"]}
    current=[{"path":"other_%d.py"%i} for i in range(19)]
    nodes=sorted([P7_1D_31A_NODE]+["other_%d.py::test_case"%i for i in range(10)])
    a,b,c,d=p7_1d_31a_partition(current+[historic],nodes)
    assert a==current and b==[n for n in nodes if n!=P7_1D_31A_NODE]
    assert c==[historic] and d==[P7_1D_31A_NODE]
    for cases,selection in [(current,nodes),(current+[historic],b),(current+[historic,historic],nodes)]:
        try:p7_1d_31a_partition(cases,selection)
        except AssertionError:pass
        else:raise AssertionError("invalid historical routing accepted")


def p7_1d_31_validate(cases,nodes,observed):
    assert observed["passed"]==nodes
    rows=observed["rows"];expected={(c["fi"],c["ci"]) for c in cases if c["lane"]!="deferred_native"}
    assert len(rows)==len(expected) and {tuple(r[:2]) for r in rows}==expected
    bykey={tuple(r[:2]):r for r in rows}
    for c in cases:
        key=c["fi"],c["ci"]
        if key not in expected:continue
        r=bykey[key]
        assert isinstance(r[2],int) and r[2]>0 and r[3][0][1]==c["owner"]+".<locals>."+c["name"]
        assert r[3][-1]==["builtins","object"]
        assert all(len(m)==3 for m in r[4])
    # Required positive and negative method observations, not counts tied to
    # an interpreter implementation. Negative means only this observed call lane.
    for key,method in [((202,2),"snapshot_sha256"),((1014,0),"iter_adjacent_edge_occurrences"),
                       ((1197,0),"__getattribute__"),((1290,3),"to_dict"),((1374,1),"redirect_request")]:
        if key in expected:assert method in {m[2] for m in bykey[key][4]}
    for key,method in [((1196,1),"__radd__"),((1227,1),"__get__")]:
        if key in expected:assert method not in {m[2] for m in bykey[key][4]}
    return bykey


def p7_1d_31_observer_fixture(tmp_path,wrong=False,reach=True):
    import builtins,sys
    source=tmp_path/"fixture.py"
    source.write_text("def owner():\n class Child(int):\n  def marker(self): return 7\n x=Child(2)\n return x.marker()\n",encoding="utf-8")
    env={};exec(compile(source.read_text(),str(source),"exec"),env)
    c={"fi":0,"ci":0,"path":"fixture.py","line":2,"name":"Child","owner":"owner","lane":"direct","base":["builtins","int"]}
    ns={};exec(P7_1D_31_OBSERVER,ns)
    observer=ns["Observer"](tmp_path,[c],lambda _:str if wrong else int)
    original=builtins.__build_class__;before=sys.getprofile()
    try:
        with observer.observe():
            if reach:assert env["owner"]()==7
    finally:
        assert builtins.__build_class__ is original and sys.getprofile() is before
    return observer.rows()


def test_p7_1d_31_original_class_and_method_observation(tmp_path):
    rows=p7_1d_31_observer_fixture(tmp_path)
    # The fixture has an actual enclosing function, not extracted class AST.
    assert len(rows)==1 and rows[0][:3]==[0,0,1]
    assert rows[0][3][0][1]=="owner.<locals>.Child"
    assert any(m[2]=="marker" for m in rows[0][4])


def test_p7_1d_31_wrong_base_fails_closed_and_restores_hooks(tmp_path):
    try:p7_1d_31_observer_fixture(tmp_path,wrong=True)
    except AssertionError:pass
    else:raise AssertionError("wrong base accepted")


def test_p7_1d_31_unreached_class_not_observed(tmp_path):
    assert p7_1d_31_observer_fixture(tmp_path,reach=False)==[]


def test_p7_1d_31_missing_runtime_case_rejected():
    case={"fi":0,"ci":0,"lane":"direct","name":"Child","owner":"owner"}
    try:p7_1d_31_validate([case],[],{"passed":[],"rows":[]})
    except AssertionError:pass
    else:raise AssertionError("missing observed target accepted")


def p7_1d_31_evidence(root,catalogs,residual_shards,objects):
    residual=[r for s in residual_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    assert len(catalogs)==len(residual)==1465
    cases,nodes,files=p7_1d_31_material(catalogs,residual,objects)
    assert len(cases)==20 and len(nodes)==11 and len(files)==15
    assert Counter(c["lane"] for c in cases)=={"pytest":11,"direct":5,"mocked_external":2,"deferred_native":2}
    # Verify actual working-tree source bytes as well as Git objects before imports.
    for fi in files:
        path,blob,_=catalogs[fi]
        assert (root/path).read_bytes()==objects[blob]
    hashes=[triage_digest(v) for v in (catalogs,residual,cases,nodes)]
    assert hashes==['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', 'aeb6cb1405e57e1e92eb6ecc1e148c9f1da3d7238acd36394763314a4d65bd92', 'bfd89fb8a0c1f7f5e9fbf0a7a654613ce03350b77db99fce9fd2f554374e246b', '417bbce1fdd4a25d2cd8d506140aa6c4963a39ea3d95103dc4ce04eb6458a934']
    observed=p7_1d_31_probe(root,cases,nodes)
    bykey=p7_1d_31_validate(cases,nodes,observed)
    casekey={(c["fi"],c["ci"]):c for c in cases}
    payload=[[*r[:2],[[n[0],n[1],casekey.get((fi,n[0])),bykey.get((fi,n[0]))] for n in r[2]]] for fi,r in enumerate(residual)]
    shards=[];recovered=[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw);assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    return {"schema":"ae46/p7.1d.31/original-context-finite-runtime-qualification/v1",
            "files":1465,"nested_classes":94,"source_file_indices":files,"scheduled_cases":18,
            "deferred_native_cases":2,"selected_pytest_nodes":nodes,"runtime_observation":observed,
            "input_hashes":hashes,"output_hash":triage_digest(payload),"historical_edges_promoted":0,
            "scope":"finite original-context class construction and observed Python method calls; two explicit mocked external boundaries; one explicitly historical source context (not current runtime evidence)",
            "shard_sha256":[json.loads(e)["sha256"] for e in shards]},shards


P7_1D_32_INPUT_HASHES = ['19f52c329c5e74f0985d745bc9df40822809ad9cc958a30bceb1e4181f10121e', '9380ac31f29e72db73691f1cd948edfd3c36be0e2b90cf17623de6f1fc5114fd', 'da651e736566230e45beaa9340fba005ef63a101519f67c19c401305bf140ecd', 'aeb6cb1405e57e1e92eb6ecc1e148c9f1da3d7238acd36394763314a4d65bd92', '825673865242ae24c9912dc874502fb123675beffe71490c6bda8b044592a511', 'a4112170c991f515428a54343a4d59afe4d1484a43254f2af6f4cdb4685dec2d']
P7_1D_32_COUNTS = {'non_nested_static_only': 942, 'class_creation_events': 29, 'observed_member_pairs': 16, 'source_declared_member_candidates': 9, 'runtime_member_without_direct_declaration': 7, 'matching_isolated_mros': 16, 'nested_constructor_spelling_sites': 84, 'nested_method_spelling_sites': 28, 'current_original_context': 15, 'current_mocked_external_context': 2, 'nested_lexical_only': 74, 'historical_original_context': 1, 'native_context_deferred': 2, 'ancestor_identity_observed_only': 4}
P7_1D_32_OUTPUT_HASH = '8e72e87815c99565f024add6e40f57272074129eebfc3eaff6ec602eed2e3fbd'

# P7.1d.32: join existing evidence instead of adding another runtime campaign.
def p7_1d_32_module_matches(path, module):
    whole=path[:-3].replace("/",".")
    # Pytest and the regression campaign load these source modules by basename.
    return module==whole or (path.startswith(("tests/","docs/")) and module==whole.rsplit(".",1)[-1])


def p7_1d_32_mro(catalogs,key,case,observed,isolated):
    fi,ci=key
    path,_,classes=catalogs[fi]
    cls=classes[ci]
    actual=observed[3]
    assert observed[:2]==list(key) and type(observed[2]) is int and observed[2]>0
    assert case["path"]==path and case["line"]==cls[0][1] and case["name"]==cls[1]
    assert p7_1d_32_module_matches(path,actual[0][0])
    assert actual[0][1]==case["owner"]+".<locals>."+cls[1]
    assert actual[-1]==["builtins","object"]
    assert len({tuple(x) for x in actual})==len(actual)
    refs=[list(key)]
    if isolated is None:
        assert actual[1:]==[["builtins","object"]] and case["base"]==["builtins","object"]
        refs.append(None)
    else:
        assert isolated[:2]==list(key)
        reference=isolated[2]
        assert len(reference)==len(actual)
        assert reference[0]==["p7_1d_30_file_"+str(fi),cls[1]]
        for expected,seen in zip(reference[1:],actual[1:]):
            module,name=expected
            if module.startswith("p7_1d_30_file_"):
                ai=int(module.rsplit("_",1)[-1])
                ap,_,ac=catalogs[ai]
                choices=[i for i,c in enumerate(ac) if c[1]==name and not c[2]]
                assert len(choices)==1 and seen[1]==name and p7_1d_32_module_matches(ap,seen[0])
                refs.append([ai,choices[0]])
            else:
                # External and builtin ancestors are compared as observed,
                # not reinterpreted using import spelling alone.
                assert seen==expected
                refs.append(None)
    return [[*entry,ref] for entry,ref in zip(actual,refs)]


def p7_1d_32_methods(catalogs,mro,methods):
    owners={tuple(row[:2]):row[2] for row in mro}
    assert len(owners)==len(mro)
    assert methods==sorted(methods) and len({tuple(m) for m in methods})==len(methods)
    result=[]
    for module,owner,name in methods:
        assert (module,owner) in owners
        ref=owners[module,owner]
        # No AST declaration claim for external members or synthesized methods.
        if ref is None:
            result.append([module,owner,name,"external_owner",None])
            continue
        fi,ci=ref
        declared=[i for i,m in enumerate(catalogs[fi][2][ci][6]) if m[1]==name]
        if len(declared)==1:
            disposition="unique_direct_method_declaration_spelling"
            target=[fi,ci,declared[0]]
        else:
            disposition="runtime_member_without_unique_direct_declaration"
            target=None
        result.append([module,owner,name,disposition,target])
    return result


def p7_1d_32_join(catalogs,all_class,nested,residual,external,original,isolated_summary,original_summary):
    assert len(catalogs)==len(all_class)==len(nested)==len(residual)==len(external)==len(original)==1465
    assert len({r[0] for r in catalogs})==1465
    iso_rows=isolated_summary["runtime_observation"]["observed_mros"]
    iso={tuple(r[:2]):r for r in iso_rows}
    obs=original_summary["runtime_observation"]
    runtime={tuple(r[:2]):r for r in obs["rows"]}
    contexts=obs["contexts"]
    current={tuple(k) for k in contexts["current"]["observed_case_keys"]}
    historic={tuple(k) for k in contexts["historical"]["observed_case_keys"]}
    assert len(iso)==len(iso_rows)==16 and len(runtime)==len(obs["rows"])==18
    assert len(current)==17 and historic=={(1227,1)}
    assert not current&historic and current|historic==set(runtime) and set(iso)<=current
    assert contexts["historical"]["commit"]==P7_1D_31A_COMMIT and contexts["historical"]["tree"]==P7_1D_31A_TREE
    assert contexts["historical"]["tracked_leaves"]==2581
    assert contexts["historical"]["capsule_sha256"]==P7_1D_31A_CAPSULE_SHA256
    assert sorted(contexts["current"]["nodes"]+contexts["historical"]["nodes"])==obs["passed"]==original_summary["selected_pytest_nodes"]
    assert contexts["historical"]["nodes"]==[P7_1D_31A_NODE]
    assert isolated_summary["runtime_observation"]["implementation"]==obs["implementation"]=="cpython"

    payload=[];ancestors={};seen=set();isoseen=set();counts=Counter()
    for fi,(cat,ac,scope,res,ext,ori) in enumerate(zip(catalogs,all_class,nested,residual,external,original)):
        assert cat[:2]==ac[:2]==scope[:2]==res[:2]==ext[:2]==ori[:2]
        classes=cat[2]
        assert [x[0] for x in ac[4]]==list(range(len(classes)))
        ns=[ci for ci,c in enumerate(classes) if c[2]]
        assert all([x[0] for x in r[2]]==ns for r in (scope,res,ext,ori))
        lookup={r[0]:(r,s,t,u) for r,s,t,u in zip(scope[2],res[2],ext[2],ori[2])}
        out=[]
        for ci,c in enumerate(classes):
            key=fi,ci
            state=ac[4][ci][1]
            detail=None
            tier="non_nested_static_only"
            if ci in lookup:
                n,r,e,o=lookup[ci]
                assert n[1]==c[0] and r[:2]==e[:2]==o[:2]
                case,observed=o[2:]
                assert (observed is not None)==(key in runtime)
                assert (e[2] is not None)==(key in iso)
                if e[2] is not None:
                    assert e[2][:2]==list(key) and e[2][-2:]==[True,True]
                    isoseen.add(key)
                if observed is None:
                    if case is None:
                        assert r[1]=="preserved_prior_lexical_candidate"
                        tier="nested_lexical_only"
                    else:
                        assert case["lane"]=="deferred_native"
                        tier="native_context_deferred"
                    detail=[r[1],n[8],n[9],e[2],None]
                else:
                    assert case is not None and observed==runtime[key]
                    assert (case["fi"],case["ci"])==key
                    tier=("historical_original_context" if key in historic else
                          "current_mocked_external_context" if case["lane"]=="mocked_external" else
                          "current_original_context")
                    if key in historic:assert case["lane"]=="pytest"
                    else:assert case["lane"] in {"pytest","direct","mocked_external"}
                    mro=p7_1d_32_mro(catalogs,key,case,observed,iso.get(key))
                    if e[2] is not None and isinstance(e[2][2],list):
                        assert mro[1][2]==e[2][2]
                    methods=p7_1d_32_methods(catalogs,mro,observed[4])
                    for v in mro[1:]:
                        if v[2] is not None:ancestors.setdefault(tuple(v[2]),[]).append([fi,ci,tier])
                    counts["class_creation_events"]+=observed[2]
                    counts["observed_member_pairs"]+=len(methods)
                    counts["source_declared_member_candidates"]+=sum(m[4] is not None for m in methods)
                    counts["runtime_member_without_direct_declaration"]+=sum(m[3]=="runtime_member_without_unique_direct_declaration" for m in methods)
                    counts["matching_isolated_mros"]+=int(key in iso)
                    seen.add(key)
                    detail=[r[1],n[8],n[9],e[2],[case["lane"],observed[2],mro,methods]]
                counts["nested_constructor_spelling_sites"]+=len(n[8])
                counts["nested_method_spelling_sites"]+=len(n[9])
            counts[tier]+=1
            out.append([ci,c[0],state,tier,detail,[]])
        payload.append([*cat[:2],out])
    assert seen==set(runtime) and isoseen==set(iso)
    for (fi,ci),uses in sorted(ancestors.items()):
        row=payload[fi][2][ci]
        assert row[3]=="non_nested_static_only" and not row[5]
        row[3]="ancestor_identity_observed_only"
        row[5]=sorted(uses)
        counts["non_nested_static_only"]-=1
        counts["ancestor_identity_observed_only"]+=1
    assert sum(len(r[2]) for r in payload)==1040
    assert len(ancestors)==4
    return payload,dict(counts)


def test_p7_1d_32_owner_identity_not_name_only():
    cat=[["package/a.py","a",[[[ "ClassDef",1,0,2,0],"Ancestor",[],[],[],[],[[["FunctionDef",2,1,2,9],"method","FunctionDef",[]]]]]]]
    mro=[["package.a","Ancestor",[0,0]],["builtins","object",None]]
    assert p7_1d_32_methods(cat,mro,[["package.a","Ancestor","method"]])[0][-1]==[0,0,0]
    try:p7_1d_32_methods(cat,mro,[["other.a","Ancestor","method"]])
    except AssertionError:pass
    else:raise AssertionError("method owner name alone admitted")


def test_p7_1d_32_generated_member_not_static_declaration():
    cat=[["a.py","a",[[["ClassDef",1,0,2,0],"A",[],[],["dataclass"],[],[]]]]]
    mro=[["a","A",[0,0]],["builtins","object",None]]
    assert p7_1d_32_methods(cat,mro,[["a","A","__init__"]])[0][-2:]==[
        "runtime_member_without_unique_direct_declaration",None]


def test_p7_1d_32_mro_external_identity_mismatch():
    cat=[["a.py","a",[[["ClassDef",3,0,4,0],"Child",[["FunctionDef",1,0]],[],[],[],[]]]]]
    case={"path":"a.py","line":3,"name":"Child","owner":"owner","base":["builtins","int"]}
    actual=[0,0,1,[["a","owner.<locals>.Child"],["builtins","int"],["builtins","object"]],[]]
    isolated=[0,0,[["p7_1d_30_file_0","Child"],["builtins","int"],["builtins","object"]],"type"]
    assert len(p7_1d_32_mro(cat,(0,0),case,actual,isolated))==3
    actual[3][1]=["other","int"]
    try:p7_1d_32_mro(cat,(0,0),case,actual,isolated)
    except AssertionError:pass
    else:raise AssertionError("external MRO module change admitted")


def p7_1d_32_evidence(catalogs,all_class_shards,nested_shards,residual_shards,external_shards,original_shards,external_summary,original_summary):
    def unpack(shards):
        return [r for s in shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    sources=[unpack(s) for s in (all_class_shards,nested_shards,residual_shards,external_shards,original_shards)]
    hashes=[triage_digest(v) for v in (catalogs,*sources)]
    assert hashes==P7_1D_32_INPUT_HASHES
    payload,counts=p7_1d_32_join(catalogs,*sources,external_summary,original_summary)
    assert counts==P7_1D_32_COUNTS
    assert triage_digest(payload)==P7_1D_32_OUTPUT_HASH
    shards=[];recovered=[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw);assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    return {"schema":"ae46/p7.1d.32/class-runtime-evidence-crosswalk/v1",
            "files":1465,"catalog_classes":1040,"nested_classes":94,"counts":counts,
            "input_hashes":hashes,"output_hash":P7_1D_32_OUTPUT_HASH,
            "scope":"disjoint observed contexts, ancestor identity only, and preserved static candidates; method references are declaration spelling matches, not call-site proof",
            "historical_edges_promoted":0,"static_call_sites_promoted":0,
            "shard_sha256":[json.loads(e)["sha256"] for e in shards]},shards


# P7.1d.33: qualify member origin, not merely declaration-name coincidence.
def p7_1d_33_join(catalogs,reconciled,receipts,negatives):
    assert len(catalogs)==len(reconciled)==1465
    assert triage_digest(catalogs)==P7_1D_32_INPUT_HASHES[0]
    assert triage_digest(reconciled)==P7_1D_32_OUTPUT_HASH
    observed={tuple(r[:5]):r[5:] for r in receipts}
    assert len(observed)==len(receipts)==16
    negative={tuple(r[:3]):r[3:] for r in negatives}
    assert len(negative)==len(negatives)==2
    assert set(negative)=={(1196,1,"__radd__"),(1227,1,"__get__")}
    counts=Counter();out=[];seen=set();generated=set()
    for fi,(cat,rec) in enumerate(zip(catalogs,reconciled)):
        assert cat[:2]==rec[:2] and len(cat[2])==len(rec[2])
        classes=[]
        for ci,(c,r) in enumerate(zip(cat[2],rec[2])):
            assert r[0]==ci and r[1]==c[0]
            counts["classes"]+=1
            counts["class_decorator_spelling"]+=bool(c[4])
            counts["direct_method_declarations"]+=len(c[6])
            counts["method_decorator_spelling"]+=sum(bool(m[3]) for m in c[6])
            links=[]
            if r[3] in {"current_original_context","current_mocked_external_context","historical_original_context"}:
                methods=r[4][-1][-1]
                for module,owner,name,disposition,target in methods:
                    key=(fi,ci,module,owner,name)
                    assert key in observed
                    kind,path,line=observed[key];seen.add(key);counts[kind]+=1
                    if target is None:
                        assert disposition=="runtime_member_without_unique_direct_declaration"
                        assert kind=="dataclass_generated_init" and name=="__init__" and path is line is None
                        refs=[v[2] for v in r[4][-1][2] if v[:2]==[module,owner]]
                        assert len(refs)==1 and refs[0] is not None
                        ai,ac=refs[0];anc=catalogs[ai][2][ac]
                        assert anc[4] and not any(m[1]==name for m in anc[6])
                        generated.add((ai,ac))
                        links.append([module,owner,name,kind,refs[0],None,None])
                    else:
                        ai,ac,mi=target;method=catalogs[ai][2][ac][6][mi]
                        assert method[1]==name and path==catalogs[ai][0]
                        expected="property_getter" if method[3]==["property"] else "python_function"
                        assert kind==expected
                        assert (line==method[0][1] if not method[3] else 0<line<=method[0][1])
                        links.append([module,owner,name,kind,target,path,line])
            negatives_here=[]
            for name in ("__radd__","__get__"):
                key=(fi,ci,name)
                if key in negative:
                    kind,path,line=negative[key]
                    method,=[m for m in c[6] if m[1]==name]
                    assert kind=="python_function" and path==cat[0] and line==method[0][1]
                    assert not any(k[:2]==(fi,ci) and k[4]==name for k in observed)
                    negatives_here.append([name,kind,path,line,"not_observed_in_selected_call_lane"])
                    counts["negative_lane_controls"]+=1
            classes.append([ci,c[0],c[4],[[m[0],m[1],m[3]] for m in c[6]],r[3],links,negatives_here])
        out.append([*cat[:2],classes])
    assert seen==set(observed) and generated=={(202,1),(541,0),(541,2)}
    assert counts["classes"]==1040 and counts["direct_method_declarations"]==2801
    assert counts["class_decorator_spelling"]==325 and counts["method_decorator_spelling"]==180
    assert counts["dataclass_generated_init"]==7 and counts["python_function"]==8
    assert counts["property_getter"]==1 and counts["negative_lane_controls"]==2
    return out,dict(counts)


def p7_1d_33_evidence(catalogs,reconcile_shards,original_summary):
    rec=[r for s in reconcile_shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    obs=original_summary["runtime_observation"]
    payload,counts=p7_1d_33_join(catalogs,rec,obs.pop("member_receipts"),obs.pop("negative_receipts"))
    shards=[];recovered=[]
    for i in range(0,len(payload),100):
        raw=json.dumps(payload[i:i+100],ensure_ascii=True,separators=(",",":")).encode("ascii")
        e=encode_mutation_transport(raw);assert decode_mutation_transport(e)==raw
        recovered.extend(json.loads(raw));shards.append(json.dumps(e,sort_keys=True,separators=(",",":")))
    assert recovered==payload and len(shards)==15
    return {"schema":"ae46/p7.1d.33/member-provenance/v1","files":1465,"counts":counts,
            "input_hashes": [P7_1D_32_INPUT_HASHES[0],P7_1D_32_OUTPUT_HASH],
            "output_hash":triage_digest(payload),"historical_edges_promoted":0,"static_call_sites_promoted":0,
            "scope":"static decorator spellings and finite call-frame/raw-member identity; CPython dataclass generator interception; no general descriptor dispatch or call-site proof",
            "shard_sha256":[json.loads(e)["sha256"] for e in shards]},shards


def test_p7_1d_33_generator_identity_and_restoration(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    import dataclasses
    old=dataclasses._create_fn
    generated={}
    with ns["p33_generated_initializers"](generated):
        @dataclasses.dataclass
        class A:
            value:int
        assert A(3).value==3
        fn=vars(A)["__init__"]
        assert generated[id(fn)] is fn
    assert dataclasses._create_fn is old
    assert ns["Observer"](tmp_path,[],lambda _:None).generated=={}
    try:
        with ns["p33_generated_initializers"](generated):raise RuntimeError("control")
    except RuntimeError:pass
    assert dataclasses._create_fn is old


def test_p7_1d_33_raw_property_and_wrong_code(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    source=tmp_path/"property_control.py"
    env={}
    exec(compile("class A:\n @property\n def value(self): raise RuntimeError('not invoked')\n",str(source),"exec"),env)
    cls=env["A"];fn=vars(cls)["value"].fget
    ob=ns["Observer"](tmp_path,[],lambda _:None)
    assert ob.member_receipt(cls,"value",fn.__code__)==("property_getter","property_control.py",2)
    try:ob.member_receipt(cls,"value",(lambda:None).__code__)
    except AssertionError:pass
    else:raise AssertionError("wrong member code accepted")


def test_p7_1d_33_generated_label_requires_real_dataclass(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    ob=ns["Observer"](tmp_path,[],lambda _:None)
    class Fake:
        def __init__(self):pass
    fn=vars(Fake)["__init__"]
    ob.generated[id(fn)]=fn
    try:ob.member_receipt(Fake,"__init__",fn.__code__)
    except AssertionError:pass
    else:raise AssertionError("unqualified generated method accepted")


# P7.1d.34: distinguish exact raw-code ownership from lookup/dispatch.
P7_1D_33_OUTPUT_HASH = "0ea3a24b3bda3fd66a0c5e479b5aae8c47e116aee211dde2a76643afee62c7af"

def p7_1d_34_join(payload,rows,receipts):
    assert triage_digest(payload)==P7_1D_33_OUTPUT_HASH
    runtime={tuple(r[:2]):r for r in rows}
    assert len(runtime)==len(rows)==18
    observed={tuple(r[:5]):r[5:] for r in receipts}
    assert len(observed)==len(receipts)==16
    expected={}
    for fi,file in enumerate(payload):
        for c in file[2]:
            for link in c[5]:
                expected[(fi,c[0],*link[:3])]=link[3]
    assert set(expected)==set(observed)
    assert set(expected)=={(*r[:2],*m) for r in rows for m in r[4]}
    records=[]
    for key,origin in sorted(expected.items()):
        index,kind,same_name=observed[key]
        mro=runtime[key[:2]][3]
        assert type(index) is int and 0<=index<len(mro)
        assert mro[index]==list(key[2:4])
        assert kind==("property_getter" if origin=="property_getter" else "function")
        assert same_name==sorted(set(same_name)) and index in same_name
        assert all(type(i) is int and 0<=i<len(mro) for i in same_name)
        records.append([*key,index,kind,same_name,
                        "first_raw_name_owner" if index==same_name[0] else "later_raw_name_owner"])
    return records


def p7_1d_34_evidence(summary,shards,original_summary):
    assert summary["output_hash"]==P7_1D_33_OUTPUT_HASH
    payload=[r for s in shards for r in json.loads(decode_mutation_transport(json.loads(s)))]
    obs=original_summary["runtime_observation"]
    rows=p7_1d_34_join(payload,obs["rows"],obs.pop("owner_receipts"))
    return {"schema":"ae46/p7.1d.34/raw-code-owner/v1","predecessor_hash":P7_1D_33_OUTPUT_HASH,
            "observations":rows,"counts":dict(Counter(r[-1] for r in rows)),
            "output_hash":triage_digest(rows),"historical_edges_promoted":0,"static_call_sites_promoted":0,
            "scope":"unique supported raw MRO code owner at observed call; same-name owner order is not lookup or dispatch proof; arbitrary descriptors and native code excluded"}


def test_p7_1d_34_alias_code_collision(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    class A:
        def f(self):pass
        g=f
    try:ns["p34_owner_receipt"](A,A.f.__code__,(A.__module__,A.__qualname__,"f"))
    except AssertionError:pass
    else:raise AssertionError("alias silently qualified")


def test_p7_1d_34_shadowed_raw_owner(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    class A:
        def f(self):pass
    class B(A):
        def f(self):return super().f()
    assert ns["p34_owner_receipt"](B,A.f.__code__,(A.__module__,A.__qualname__,"f"))==(1,"function",(0,1))
    assert ns["p34_owner_receipt"](B,B.f.__code__,(B.__module__,B.__qualname__,"f"))==(0,"function",(0,1))


def test_p7_1d_34_property_nonexecution_and_wrapper_collision(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    class A:
        @property
        def f(self):raise RuntimeError("descriptor executed")
    fn=vars(A)["f"].fget
    assert ns["p34_owner_receipt"](A,fn.__code__,(A.__module__,A.__qualname__,"f"))==(0,"property_getter",(0,))
    A.other=staticmethod(fn)
    try:ns["p34_owner_receipt"](A,fn.__code__,(A.__module__,A.__qualname__,"f"))
    except AssertionError:pass
    else:raise AssertionError("wrapper collision accepted")


# P7.1d.35: one finite selected source call expression, not a call-graph promotion.
P7_1D_34_OUTPUT_HASH = "6ced1227a8203b5296454f7aaab8342d5c236a93f683b4ae43f0c96b3c7c4c52"
P7_1D_35_SOURCE = "tests/structural_organization/test_oi10_r4c3p6f4b_outer_integrity.py"
P7_1D_35_BLOB = "518b83e26a6423c5194d9852179cc5140fcef907"
P7_1D_35_KEY = [1290,3,"graph_engine.model.semantic_graph","SemanticGraph","to_dict"]
P7_1D_35_CALLER = "test_custom_projection_no_extra_calls.<locals>.Derived.to_dict"

def p35_source_span(raw,class_line,method_line,name):
    import ast
    classes=[n for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.ClassDef) and n.lineno==class_line]
    assert len(classes)==1
    methods=[n for n in classes[0].body if isinstance(n,ast.FunctionDef) and n.name==name and n.lineno==method_line]
    assert len(methods)==1
    returns=[n.value for n in methods[0].body if isinstance(n,ast.Return)]
    assert len(returns)==1
    outer=returns[0]
    assert isinstance(outer,ast.Call) and not outer.args and not outer.keywords
    attr=outer.func
    assert isinstance(attr,ast.Attribute) and attr.attr==name
    inner=attr.value
    assert isinstance(inner,ast.Call) and not inner.args and not inner.keywords
    assert isinstance(inner.func,ast.Name) and inner.func.id=="super"
    return [outer.lineno,outer.end_lineno,outer.col_offset,outer.end_col_offset]

def p35_compiled_call_site(raw,path,line,qualname,lasti):
    import types,dis
    # Independently compile pinned source without importing or executing it.
    pending=[compile(raw,path,"exec",dont_inherit=True)]
    candidates=[]
    while pending:
        code=pending.pop()
        if code.co_firstlineno==line and code.co_qualname==qualname:
            candidates.append(code)
        pending.extend(v for v in code.co_consts if isinstance(v,types.CodeType))
    assert len(candidates)==1
    instructions=list(dis.get_instructions(candidates[0],show_caches=True))
    at=[i for i,v in enumerate(instructions) if v.offset==lasti]
    assert len(at)==1
    i=at[0]
    while i>0 and instructions[i].opname=="CACHE":i-=1
    op=instructions[i];assert op.opname=="CALL"
    pos=op.positions
    return op.offset,[pos.lineno,pos.end_lineno,pos.col_offset,pos.end_col_offset]


def p7_1d_35_join(ownership,raw,receipts):
    assert ownership["output_hash"]==P7_1D_34_OUTPUT_HASH
    assert triage_digest(ownership["observations"])==P7_1D_34_OUTPUT_HASH
    later=[r for r in ownership["observations"] if r[-1]=="later_raw_name_owner"]
    assert later==[[*P7_1D_35_KEY,1,"function",[0,1],"later_raw_name_owner"]]
    assert hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()==P7_1D_35_BLOB
    span=p35_source_span(raw,345,346,"to_dict")
    assert len(receipts)==4
    for r in receipts:
        assert r[:5]==P7_1D_35_KEY
        path,line,qualname,lasti,offset,pos=r[5:]
        assert (path,line,qualname)==(P7_1D_35_SOURCE,346,P7_1D_35_CALLER)
        assert type(lasti) is type(offset) is int and 0<=offset<=lasti and (lasti-offset)%2==0
        assert pos==span
        assert p35_compiled_call_site(raw,path,line,qualname,lasti)==(offset,pos)
    assert all(r==receipts[0] for r in receipts)
    return {"schema":"ae46/p7.1d.35/selected-super-call/v1","predecessor_hash":P7_1D_34_OUTPUT_HASH,
            "source_blob":P7_1D_35_BLOB,"source_span":span,"observed_call_count":len(receipts),
            "receipt":receipts[0],"output_hash":triage_digest(receipts),
            "historical_edges_promoted":0,"static_call_sites_promoted":0,
            "scope":"selected CPython caller frame and CALL source span, same receiver and class cell, builtin super binding; no general dispatch or static edge promotion"}

def p7_1d_35_evidence(root,catalogs,objects,ownership,original):
    path,blob,_=catalogs[1290]
    assert (path,blob)==(P7_1D_35_SOURCE,P7_1D_35_BLOB)
    raw=objects[blob];assert (root/path).read_bytes()==raw
    obs=original["runtime_observation"]
    assert obs["implementation"]=="cpython" and obs["version"][:2]==[3,11]
    assert [1290,3] in obs["contexts"]["current"]["observed_case_keys"]
    return p7_1d_35_join(ownership,raw,obs.pop("super_call_receipts"))


def test_p7_1d_35_real_super_frame_identity(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    import sys
    source=tmp_path/"super_case.py"
    raw="class A:\n def f(self):return 7\nclass B(A):\n def f(self):return super().f()\n"
    env={"__name__":"super_case"};exec(compile(raw,str(source),"exec"),env)
    obj=env["B"]();code=vars(env["A"])["f"].__code__;receipts=[]
    def profile(frame,event,arg):
        if event=="call" and frame.f_code is code:
            receipts.append(ns["p35_super_frame_receipt"](obj,frame,tmp_path,"f"))
    old=sys.getprofile()
    try:
        sys.setprofile(profile);assert obj.f()==7
    finally:sys.setprofile(old)
    assert len(receipts)==1 and receipts[0][:3]==["super_case.py",4,"B.f"]
    assert receipts[0][-1]==p35_source_span(raw,3,4,"f")


def test_p7_1d_35_direct_base_invocation_rejected(tmp_path):
    ns={};exec(P7_1D_31_OBSERVER,ns)
    import sys
    class A:
        def f(self):return 7
    class B(A):
        def f(self):return super().f()
    obj=B();rejected=[]
    def profile(frame,event,arg):
        if event=="call" and frame.f_code is A.f.__code__:
            try:ns["p35_super_frame_receipt"](obj,frame,tmp_path,"f")
            except AssertionError:rejected.append(True)
    old=sys.getprofile()
    try:
        sys.setprofile(profile);assert A.f(obj)==7
    finally:sys.setprofile(old)
    assert rejected==[True]


def test_p7_1d_35_source_shape_rejected():
    src="class B(A):\n def f(self):return super().f()\n"
    assert p35_source_span(src,1,2,"f")==[2,2,20,31]
    for bad in ("class B(A):\n def f(self):return A.f(self)\n",
                "class B(A):\n def f(self):return super(B,self).f()\n",
                "class B(A):\n def f(self):return super().g()\n"):
        try:p35_source_span(bad,1,2,"f")
        except AssertionError:pass
        else:raise AssertionError("unexpected expression qualified")


# P7.1d.36: closure of the finite investigation, not authorization to refactor.
P7_1D_36_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1d.36-Consolidated-Closure-51075962604.json"
P7_1D_36_MANIFEST_SHA256 = "613c4706b4f9d868f4f737c241d3343e2f5931bb66206c3901bc09836109f420"
P7_1D_36_SEPARATE = "oi10_p7_1d_2a_adjacency_iterable_scope"

def p36_load_manifest(root):
    raw=(root/P7_1D_36_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_1D_36_MANIFEST_SHA256
    result=json.loads(raw)
    assert result["schema"]=="ae46/p7.1d.36/closure-evidence-index/v1"
    return result


def p36_capture(captured,name,value):
    assert name not in captured, ("duplicate evidence property",name)
    captured[name]=value


def p36_commitment(name,value):
    if "transport" in name:
        raw=decode_mutation_transport(json.loads(value))
        kind="transport"
    else:
        raw=json.dumps(json.loads(value),sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")
        kind="json"
    return {"kind":kind,"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}


def p36_verify_slice(captured,expected):
    assert set(captured)==set(expected), ("evidence membership",sorted(set(captured)^set(expected)))
    for name,value in captured.items():
        assert p36_commitment(name,value)==expected[name], ("evidence commitment mismatch",name)


def p36_verify_cumulative(captured,manifest):
    import re
    entries=manifest["entries"]
    assert len(entries)==390 and len(manifest["reverse"])==38
    assert Counter(v["kind"] for v in entries.values())=={"transport":351,"json":39}
    assert {int(re.match(r"oi10_p7_1d_(\d+)",k).group(1)) for k in entries}==set(range(1,36))
    expected={k:v for k,v in entries.items() if k!=P7_1D_36_SEPARATE}
    p36_verify_slice(captured,expected)
    def read(suffix):return json.loads(captured["oi10_p7_1d_"+suffix])
    boundary=read("1_boundary_summary")["totals"]
    operations=read("2_operation_dispositions")
    imports=read("6_complete_summary")
    graph=read("6_expanded_graph_summary")
    reach=read("7_expanded_reach_summary")
    caller=read("11_caller_summary")
    route=read("12_path_summary")["counts"]
    classes=read("32_reconciliation_summary")["counts"]
    provenance=read("33_provenance_summary")["counts"]
    ownership=read("34_raw_owner_summary")
    selected=read("35_super_call_summary")
    assert boundary["files"]==imports["files"]==graph["vertices"]==reach["vertices"]==caller["vertices"]==1465
    assert boundary["candidate_calls"]==operations["calls"]==sum(operations["counts"].values())==307
    assert boundary["imports"]==imports["total_imports"]==sum(imports["roles"].values())==14219
    assert graph["internal_occurrences"]+sum(graph["excluded_occurrences"].values())==14219
    assert graph["arcs"]==reach["arcs"]==3519 and reach["reachable_pairs"]==35360
    assert boundary["calls"]==caller["all_calls"]==115634
    assert caller["candidate_calls"]==route["candidate_calls"]==route["supported_calls"]+route["no_supported_identity"]==5601
    partition={k:classes[k] for k in ("non_nested_static_only","ancestor_identity_observed_only","nested_lexical_only","current_original_context","current_mocked_external_context","historical_original_context","native_context_deferred")}
    assert sum(partition.values())==provenance["classes"]==1040
    assert sum(partition[k] for k in ("nested_lexical_only","current_original_context","current_mocked_external_context","historical_original_context","native_context_deferred"))==94
    assert provenance["dataclass_generated_init"]+provenance["python_function"]+provenance["property_getter"]==classes["observed_member_pairs"]==sum(ownership["counts"].values())==16
    assert selected["observed_call_count"]==4 and ownership["counts"]["later_raw_name_owner"]==1
    assert selected["predecessor_hash"]==ownership["output_hash"]
    assert manifest["decision"]["authority"]=="HOLD" and manifest["decision"]["OI-10"]=="OPEN"
    assert manifest["decision"]["runtime_graph_complete"] is False and manifest["decision"]["relocation_authorized"] is False
    return {"schema":"ae46/p7.1d.36/bounded-closure/v1","manifest_sha256":P7_1D_36_MANIFEST_SHA256,
            "cumulative_properties_verified":len(expected),"separate_iterable_property_expected":1,
            "reverse_tree_properties_expected":38,"transport_properties":351,"class_partition":partition,
            "source_snapshot":manifest["source"],"decision":manifest["decision"],
            "scope":"closure of enumerated finite investigations; independent iterable and inverse checks remain separate; no production or relocation authority"}


def test_p7_1d_36_manifest_membership_and_duplicate_controls():
    key="oi10_p7_1d_1_example"
    value='{"a":1}'
    expected={key:p36_commitment(key,value)}
    p36_verify_slice({key:value},expected)
    for bad in ({},{key:value,"extra":value},{key:'{"a":2}'}):
        try:p36_verify_slice(bad,expected)
        except AssertionError:pass
        else:raise AssertionError("invalid evidence index slice accepted")
    captured={}
    p36_capture(captured,key,value)
    try:p36_capture(captured,key,value)
    except AssertionError:pass
    else:raise AssertionError("duplicate evidence property accepted")


def test_p7_1d_36_transport_commitment_control():
    key="oi10_p7_1d_1_example_transport"
    value=json.dumps(encode_mutation_transport(b'["frozen"]'))
    expected={key:p36_commitment(key,value)}
    p36_verify_slice({key:value},expected)
    changed=json.dumps(encode_mutation_transport(b'["changed"]'))
    try:p36_verify_slice({key:changed},expected)
    except AssertionError:pass
    else:raise AssertionError("resealed changed transport accepted")


# P7.1e.1: actual service-produced result ownership; characterize observed
# legacy behavior, not a normative contract or authorization to mutate records.
P7_1E_1_SOURCE_PINS = {
    "audit_engine.semantic_audit.graph.service": "835eb3eaebe64135cc2bd3d9938598241e4e8b33",
    "audit_engine.semantic_audit.graph.analysis.engine": "8f45666ca9423bc621026a464022da0d3e4ce636",
    "audit_engine.semantic_audit.graph.analysis.memory": "ae0977ccddbb861de731976eb3fe9f1589b68707",
    "audit_engine.semantic_audit.graph.analysis.results": "ddbfebe12ef4519afb25f17559ef6432862ccddc",
    "audit_engine.semantic_audit.graph.analysis.dependency": "516f0dc2eaaea40b46573d2df74554a40811df87",
    "audit_engine.semantic_audit.graph.analysis.evidence": "0f3ad4ed9a9ea29af99c6e71bfa1a36f5bba0ee2",
    "audit_engine.semantic_audit.graph.analysis.helpers": "303bf586465d173cbce01104303d396c64bcb57a",
}


def p7_1e_1_actual_result():
    import importlib
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    from audit_engine.semantic_audit.graph.analysis.models import AnalysisStatus
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint

    for module_name, expected in P7_1E_1_SOURCE_PINS.items():
        module = importlib.import_module(module_name)
        raw = Path(module.__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == expected
    graph = p7_1c_4_small_graph()
    graph.edges[0].attributes["nested"] = {"items": [1]}
    query = GraphQuery("p7.1e.1", QueryType.DEPENDENCY, ["a"])
    service = SemanticGraphAnalysisService(graph)
    result = service.analyze(query)
    assert service.engine.memory is service.memory and len(service.memory) == 1
    assert result.status is AnalysisStatus.COMPLETED
    assert result.source_entities == ("a",) and result.discovered_entities == ("b",)
    assert len(result.evidence) == 1
    assert (result.evidence[0].subject_id, result.evidence[0].predicate,
            result.evidence[0].object_id) == ("a", "IMPORTS", "b")
    assert result.graph_fingerprint == graph_fingerprint(graph)
    assert result.parameters["relation_types"] == ["IMPORTS", "DEPENDS_ON"]
    assert result.evidence[0].provenance["edge_attributes"] == {"nested": {"items": [1]}}
    return graph, query, service, result


def p7_1e_1_read(memory, result):
    return memory.get(result.analysis_id,
                      current_graph_fingerprint=result.graph_fingerprint,
                      current_semantic_context_fingerprint=result.semantic_context.fingerprint)


def test_p7_1e_1_actual_parameter_export_and_freshness(p13_record_property):
    from copy import deepcopy
    from audit_engine.semantic_audit.graph.analysis.helpers import make_analysis_id
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    graph, query, service, result = p7_1e_1_actual_result()
    independent = SemanticGraphAnalysisService(graph).analyze(query)
    baseline = deepcopy(independent.to_dict())
    assert result.to_dict() == baseline
    assert result is not independent
    first = p7_1e_1_read(service.memory, result)
    second = p7_1e_1_read(service.memory, result)
    assert first is second is result
    export = first.to_dict()
    assert export["parameters"] is not result.parameters
    assert export["parameters"]["relation_types"] is result.parameters["relation_types"]
    export["parameters"]["max_depth"] = 99
    assert second.parameters["max_depth"] == baseline["parameters"]["max_depth"]
    export["parameters"]["relation_types"].append("P7_E1_PROBE")
    assert second.parameters["relation_types"] == ["IMPORTS", "DEPENDS_ON", "P7_E1_PROBE"]
    result.parameters["relation_types"].append("P7_E1_DIRECT")
    assert export["parameters"]["relation_types"][-1] == "P7_E1_DIRECT"
    assert independent.to_dict() == baseline
    assert graph_fingerprint(graph) == result.graph_fingerprint
    assert p7_1e_1_read(service.memory, result) is result
    assert service.memory.stale_analysis_ids(result.graph_fingerprint,
        semantic_context_fingerprint=result.semantic_context.fingerprint) == ()
    recomputed = make_analysis_id(analysis_type=result.analysis_type, query_id=result.query_id,
        graph_fingerprint=result.graph_fingerprint, parameters=result.parameters,
        semantic_context=result.semantic_context)
    assert recomputed != result.analysis_id
    assert service.memory.get(result.analysis_id, current_graph_fingerprint="different") is None
    assert service.memory.get(result.analysis_id,
        current_semantic_context_fingerprint="different") is None
    assert service.memory.get(result.analysis_id, current_graph_fingerprint="different",
        current_semantic_context_fingerprint="different", allow_stale=True) is result
    p13_record_property("oi10_p7_1e_1_parameter_ownership", json.dumps({
        "source_pins": P7_1E_1_SOURCE_PINS, "actual_service": True,
        "outer_detached": True, "nested_shared": True, "two_readers_same": True,
        "direct_and_export_mutation_visible": True, "independent_result_unchanged": True,
        "graph_and_context_freshness_pass": True, "recomputed_identity_differs": True,
        "explicit_stale_controls": True}, sort_keys=True))


def test_p7_1e_1_actual_evidence_export_vs_direct_mutation(p13_record_property):
    from copy import deepcopy
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    graph, _, service, result = p7_1e_1_actual_result()
    baseline = deepcopy(result.to_dict())
    reader = p7_1e_1_read(service.memory, result)
    exported = reader.to_dict()["evidence"][0]["provenance"]["edge_attributes"]["nested"]["items"]
    live = result.evidence[0].provenance["edge_attributes"]["nested"]["items"]
    assert exported is not live
    exported.append(2)
    assert result.to_dict() == baseline
    live.append(3)
    assert p7_1e_1_read(service.memory, result).evidence[0].provenance[
        "edge_attributes"]["nested"]["items"] == [1, 3]
    assert graph.edges[0].attributes["nested"]["items"] == [1]
    assert graph_fingerprint(graph) == result.graph_fingerprint
    assert result.evidence[0].evidence_id == baseline["evidence"][0]["evidence_id"]
    assert result.analysis_id == baseline["analysis_id"]
    p13_record_property("oi10_p7_1e_1_evidence_ownership", json.dumps({
        "actual_service": True, "export_detached": True, "direct_result_shared": True,
        "caller_graph_unchanged": True, "fresh_read_exposes_changed_provenance": True,
        "stored_ids_unchanged": True}, sort_keys=True))


def test_p7_1e_1_actual_equivalent_rerecord_and_conflict(p13_record_property):
    from copy import deepcopy
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    import pytest
    graph, query, service, first = p7_1e_1_actual_result()
    second = SemanticGraphAnalysisService(graph).analyze(query)
    memory = service.memory
    baseline = deepcopy(first.to_dict())
    assert second is not first and second.to_dict() == baseline
    memory.record(second)
    assert len(memory) == 1 and p7_1e_1_read(memory, first) is second
    first.parameters["relation_types"].append("OLD_REFERENCE")
    assert second.to_dict() == baseline
    with pytest.raises(ValueError, match="Analysis identity collision with different content"):
        memory.record(first)
    assert len(memory) == 1 and p7_1e_1_read(memory, second) is second
    assert second.to_dict() == baseline
    second.parameters["relation_types"].append("RETAINED_REFERENCE")
    pristine = SemanticGraphAnalysisService(graph).analyze(query)
    assert pristine.to_dict() == baseline
    with pytest.raises(ValueError, match="Analysis identity collision with different content"):
        memory.record(pristine)
    assert len(memory) == 1 and p7_1e_1_read(memory, second) is second
    assert second.parameters["relation_types"][-1] == "RETAINED_REFERENCE"
    p13_record_property("oi10_p7_1e_1_rerecord_ownership", json.dumps({
        "actual_service": True, "equal_rerecord_replaces_reference": True,
        "old_reference_detached_after_replacement": True,
        "conflicting_old_reference_rejected": True,
        "pristine_rerecord_after_retained_mutation_rejected": True,
        "conflict_preserves_selected_reference": True}, sort_keys=True))


# P7.1e.2: characterize exact-byte LFS parser and actual Git/graph consumers.
# All commits and cache mutations are confined to pytest temporary directories.
P7_1E_2_SOURCE_PINS = {
    "audit_engine.semantic_audit.ae32c.lfs_payload_verifier": "47042c4c5d5eeb64076e144acbf43062693cbe24",
    "audit_engine.semantic_audit.ae32c.git_object_source": "031a36dbc808d16c6cc5af472c79f86b0aa59b25",
    "tools.ae32c_source_snapshot_manifest": "e00caa27b454d3dbb2fdf18019141a20b56861bd",
    "tools.ae32c_graph_snapshot": "dfe2f3ae11f834b5e391d0469eefeaa44ec1a8aa",
    "audit_engine.semantic_audit.ae32b.evidence_tools": "c3f86da9cfb9a258e9a4866200c4db2bf61f55b1",
    "audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator": "689be62b962b26c1cbf584e3ce513794f52f06af",
    "audit_engine.semantic_audit.ae32c.source_scope_inventory": "55a0ff2791ec8e98535ed42b221c23f891f0122f",
    "audit_engine.semantic_audit.ae32c.assessment_trust": "6e3d430432894a8a170e713d900ecc4efd3c2512",
}
P7_1E_2_SEPARATORS = (0x0b, 0x0c, 0x1c, 0x1d, 0x1e)


def p7_1e_2_pointer():
    payload = b"payload"
    oid = hashlib.sha256(payload).hexdigest()
    return f"version https://git-lfs.github.com/spec/v1\noid sha256:{oid}\nsize 7\n".encode("ascii")


def p7_1e_2_variants():
    canonical = p7_1e_2_pointer()
    return {"src/canonical.txt": canonical, **{
        f"src/separator-{sep:02x}.txt": canonical.replace(b"\n", bytes([sep]), 1)
        for sep in P7_1E_2_SEPARATORS}}


def p7_1e_2_repo(tmp_path, variants):
    import importlib
    import subprocess
    from tools.ae32c_source_snapshot_manifest import capture_manifest, verify_manifest
    from audit_engine.semantic_audit.ae32c.git_object_source import GitObjectSourceProvider
    for name, expected in P7_1E_2_SOURCE_PINS.items():
        raw = Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == expected
    root = tmp_path / "repo"
    root.mkdir()

    def run(*args):
        return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True).stdout

    run("init", "--object-format=sha1")
    run("config", "user.email", "audit-test@example.invalid")
    run("config", "user.name", "Audit Test")
    run("config", "core.autocrlf", "false")
    (root / "src").mkdir()
    contents = {"src/graph.py": b"import networkx as nx\n", **variants}
    for path, data in contents.items():
        (root / path).write_bytes(data)
    run("add", ".")
    run("-c", "commit.gpgsign=false", "commit", "-m", "LFS exact-byte fixture")
    manifest = capture_manifest(root, event_name="push", repository_name="test/repo",
                                ref="refs/heads/test")
    manifest_path = tmp_path / "source-manifest.json"
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    manifest = verify_manifest(root, manifest_path)
    assert manifest["status"] == "VERIFIED"
    provider = GitObjectSourceProvider(root, manifest)
    entries = {row["path"]: row for row in provider.iter_entries()}
    assert set(entries) == set(contents)
    for path, data in contents.items():
        assert run("show", "HEAD:" + path) == data
        assert entries[path]["content_sha256"] == hashlib.sha256(data).hexdigest()
        assert entries[path]["git_object_oid"] == hashlib.sha1(
            f"blob {len(data)}\0".encode() + data).hexdigest()
        assert provider.read_entry_prefix(path, 1024) == (data[:1024], len(data))
    store = tmp_path / "objects"
    oid = hashlib.sha256(b"payload").hexdigest()
    obj = store / oid[:2] / oid[2:4] / oid
    obj.parent.mkdir(parents=True)
    obj.write_bytes(b"payload")
    return root, manifest, provider, store, obj, contents


def p7_1e_2_records(report, expected_paths):
    records = {row["path"]: row for row in report["records"]}
    assert len(records) == report["pointer_count"] == len(expected_paths)
    assert set(records) == set(expected_paths)
    assert report["scan_complete"] is True
    assert all(report[k] is False for k in (
        "remote_payload_provenance_verified", "atomic_snapshot_established", "production_approval"))
    payload = {k: v for k, v in report.items() if k != "attestation_sha256"}
    assert report["attestation_sha256"] == hashlib.sha256(
        (json.dumps(payload, ensure_ascii=False, sort_keys=True,
                    separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")).hexdigest()
    return records


def test_p7_1e_2_actual_git_pointer_and_payload_controls(tmp_path, p13_record_property):
    from audit_engine.semantic_audit.ae32c.lfs_payload_verifier import (
        parse_lfs_pointer, verify_lfs_payloads, LfsPayloadVerificationError,
    )
    import pytest
    variants = p7_1e_2_variants()
    canonical = p7_1e_2_pointer()
    invalid = {
        "src/bad-crlf.txt": (canonical.replace(b"\n", b"\r\n"), "lfs_pointer_line_ending_invalid"),
        "src/bad-size.txt": (canonical.replace(b"size 7", b"size 07"), "lfs_pointer_size_field_invalid"),
        "src/bad-terminal.txt": (canonical[:-1], "lfs_pointer_line_ending_invalid"),
        "src/bad-bound.txt": (canonical + b"x" * (1024 - len(canonical)), "lfs_pointer_size_invalid"),
    }
    all_variants = {**variants, **{p: raw for p, (raw, _) in invalid.items()}}
    _, manifest, provider, store, obj, _ = p7_1e_2_repo(tmp_path, all_variants)
    report = verify_lfs_payloads(provider, store)
    records = p7_1e_2_records(report, all_variants)
    assert report["source_snapshot_id"] == manifest["source_snapshot_id"]
    assert report["scanned_regular_blob_count"] == len(all_variants) + 1
    assert report["status"] == "UNVERIFIED" and report["verified_payload_count"] == 6
    assert report["unverified_payload_count"] == 4 and report["lfs_payload_verified"] is False
    parsed = parse_lfs_pointer(canonical)
    assert parsed == {"oid": hashlib.sha256(b"payload").hexdigest(), "size": 7, "extensions": {}}
    for path, raw in variants.items():
        assert parse_lfs_pointer(raw) == parsed
        # Independently constructed LF-only byte oracle, not parser re-encoding.
        assert (raw == canonical) is (path == "src/canonical.txt")
        assert records[path]["status"] == "VERIFIED_LOCAL_PAYLOAD"
        assert records[path]["pointer_sha256"] == hashlib.sha256(raw).hexdigest()
        assert records[path]["sha256"] == parsed["oid"] and records[path]["actual_size"] == 7
    assert len({records[p]["pointer_sha256"] for p in variants}) == 6
    for path, (raw, reason) in invalid.items():
        with pytest.raises(LfsPayloadVerificationError, match="^" + reason + "$"):
            parse_lfs_pointer(raw)
        assert records[path]["status"] == "UNVERIFIED" and records[path]["reason"] == reason
    no_cache = verify_lfs_payloads(provider)
    assert no_cache["status"] == "NOT_SUPPLIED" and no_cache["verified_payload_count"] == 0
    absent = p7_1e_2_records(no_cache, all_variants)
    assert all(absent[p]["reason"] == "lfs_object_store_not_supplied" for p in variants)
    obj.write_bytes(b"PAYLOAD")  # equal length, distinct content
    corrupt = verify_lfs_payloads(provider, store)
    corrupt_rows = p7_1e_2_records(corrupt, all_variants)
    assert corrupt["verified_payload_count"] == 0 and corrupt["unverified_payload_count"] == 10
    assert all(corrupt_rows[p]["reason"] == "lfs_payload_sha256_mismatch:" + parsed["oid"]
               for p in variants)
    p13_record_property("oi10_p7_1e_2_git_pointer_payload", json.dumps({
        "source_pins": P7_1E_2_SOURCE_PINS, "actual_committed_blobs": 11,
        "lf_control": 1, "non_lf_accepted": list(P7_1E_2_SEPARATORS),
        "rejected_negative_reasons": {p: reason for p, (_, reason) in invalid.items()},
        "same_length_payload_hash_rejections": 6, "no_cache_unverified": 10,
        "false_authority_flags": True}, sort_keys=True))


def test_p7_1e_2_actual_graph_and_source_scope_consumers(tmp_path, p13_record_property):
    from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
    from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
        prepare_ae32b_projection, install_prepared_ae32b_projection,
    )
    from audit_engine.semantic_audit.ae32c.assessment_trust import (
        CanonicalAssessmentScope, canonical_trust_json,
    )
    from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
        SourceScopeInventoryError, verify_source_scope_inventory, verify_source_scope_receipt,
    )
    from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import build_graph_rule_finding_candidates
    from audit_engine.semantic_audit.ae32c.lfs_payload_verifier import verify_lfs_payloads
    from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
    from audit_engine.semantic_audit.epistemic.coverage import CoverageObligation, ObligationDisposition
    from audit_engine.semantic_audit.epistemic.rule_coverage import build_rule_derived_coverage_manifest
    from tools.ae32c_graph_snapshot import build_graph_snapshot, verify_graph_manifest
    import pytest
    variants = p7_1e_2_variants()
    root, manifest, provider, store, _, contents = p7_1e_2_repo(tmp_path, variants)
    claim = AssuranceClaim("claim:p7-e2", "prop:p7-e2", "repository", "scope:p7-e2",
                           manifest["source_snapshot_id"], "temporary exact-byte qualification")
    tools = RepositoryEvidenceTools(root, source_revision=manifest["source"]["commit_oid"],
                                    graph_backend="reference", source_provider=provider,
                                    defer_graph_service=True)
    try:
        local = verify_lfs_payloads(provider, store)
        assert local["status"] == "VERIFIED_LOCAL_PAYLOADS" and local["verified_payload_count"] == 6
        graph_manifest = build_graph_snapshot(source_manifest=manifest, graph=tools.graph,
            evidence_report=tools.report, represented_paths=set(tools.file_nodes),
            file_hashes=dict(tools.file_hashes), python_runtime="3.11.test", lfs_attestation=local)
        verify_graph_manifest(graph_manifest)
        assert graph_manifest["coverage"]["lfs_payloads"]["verified_payload_count"] == 6
        prep = prepare_ae32b_projection(tools, source_manifest=manifest, source_reader=provider,
            claim=claim, rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",), python_runtime="3.11.test")
        assert prep.lfs_attestation["status"] == "NOT_SUPPLIED"
        assert prep.lfs_attestation["unverified_payload_count"] == 6
        units = {row["path"]: row for row in prep.base_graph_manifest["coverage"]["source_units"]}
        assert set(units) == set(contents)
        assert all(row["status"] == "represented" for row in units.values())
        assessments = {oid: CoverageObligation(oid, ObligationDisposition.UNKNOWN,
            limitation="temporary structural qualification, not semantic acceptance")
            for oid in prep.plan.expected_obligation_ids}
        coverage = build_rule_derived_coverage_manifest(claim, prep.plan, assessments=assessments)
        installed = install_prepared_ae32b_projection(prep, coverage_manifest=coverage, scope_exclusions={})
        candidates = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE", tools=tools, installation=installed)
        def verify(exclusions):
            payload = {"scope_id": claim.scope_id, "scope_version": "1", "repository_id": 12345,
                       "include_paths": ["src"], "exclude_paths": list(exclusions)}
            scope = CanonicalAssessmentScope(claim.scope_id, "1", 12345, ("src",), tuple(exclusions),
                hashlib.sha256(canonical_trust_json(payload)).hexdigest())
            return verify_source_scope_inventory(tools=tools, installation=installed,
                candidate_set=candidates, scope=scope, policy_id="p7-e2-test", policy_sha256="a"*64)
        with pytest.raises(SourceScopeInventoryError,
                           match="^in_scope_lfs_pointer_payload_unverified:src/canonical.txt$"):
            verify(())
        ordinary = verify(tuple(sorted(variants)))
        assert verify_source_scope_receipt(ordinary) and ordinary.in_scope_source_count == 1
        assert ordinary.source_units[0][0] == "src/graph.py" and ordinary.excluded_source_count == 6
        # Exclude only the canonical pointer, not the five alternate encodings.
        receipt = verify(("src/canonical.txt",))
        assert verify_source_scope_receipt(receipt)
        assert receipt.source_entry_count == 7 and receipt.in_scope_source_count == 6
        assert receipt.excluded_source_count == 1 and receipt.out_of_scope_source_count == 0
        assert {row[0] for row in receipt.source_units} == set(contents) - {"src/canonical.txt"}
        for row in receipt.source_units:
            assert row[4] == hashlib.sha256(contents[row[0]]).hexdigest()
        p13_record_property("oi10_p7_1e_2_actual_scope_classification", json.dumps({
            "real_git_provider": True, "actual_graph_manifest_verifier": True,
            "verified_local_pointer_records": 6, "projection_without_cache_unverified": 6,
            "actual_projection_and_candidate_set": True, "canonical_scope_refusal": True,
            "ordinary_scope_control": True, "non_lf_scope_receipt_count": 5,
            "receipt_verified": True, "admission_or_authority_executed": False}, sort_keys=True))
    finally:
        tools.close()


def test_p7_1e_2_actual_cache_disappearance_boundary(tmp_path, monkeypatch, p13_record_property):
    import errno
    import pytest
    from audit_engine.semantic_audit.ae32c import lfs_payload_verifier as lfs
    _, _, provider, store, obj, _ = p7_1e_2_repo(tmp_path,
        {"src/canonical.txt": p7_1e_2_pointer()})
    assert lfs.verify_lfs_payloads(provider, store)["verified_payload_count"] == 1
    safe = lfs._safe_object_path
    calls = []
    def disappear(root, oid):
        actual = safe(root, oid)
        assert actual == obj and actual.read_bytes() == b"payload"
        calls.append(actual)
        actual.unlink()
        return actual
    with monkeypatch.context() as patch:
        patch.setattr(lfs, "_safe_object_path", disappear)
        with pytest.raises(FileNotFoundError) as outcome:
            lfs.verify_lfs_payloads(provider, store)
        assert outcome.value.errno == errno.ENOENT and Path(outcome.value.filename) == obj
    assert calls == [obj] and not obj.exists() and lfs._safe_object_path is safe
    missing = lfs.verify_lfs_payloads(provider, store)
    row = p7_1e_2_records(missing, {"src/canonical.txt"})["src/canonical.txt"]
    assert row["reason"] == "lfs_payload_missing:" + hashlib.sha256(b"payload").hexdigest()
    obj.write_bytes(b"payload")
    assert lfs.verify_lfs_payloads(provider, store)["verified_payload_count"] == 1
    p13_record_property("oi10_p7_1e_2_cache_disappearance", json.dumps({
        "real_git_source": True, "original_path_validation_reached": True,
        "deterministic_post_validation_unlink": True, "precise_uncaught_enoent": True,
        "missing_before_validation_report": True, "restored_cache_control": True,
        "uncontrolled_race_claim": False}, sort_keys=True))


# P7.1e.3: exact occurrence multiset, ownership and native typed correspondence.
# Independent byte/ordinal oracle does not call production identity or projection.
P7_1E_3_SOURCE_PINS = {
    "graph_engine.model.semantic_graph": "b174b838bec42b8a34f721afc0b52ee8824dd975",
    "graph_engine.model.edge_projection": "b0ca1dcc0cf584609277683293964a08f5b219f9",
    "graph_engine.model.snapshot_integrity": "c2ce596f2b3c5cfe38a82df91fbab98576946506",
    "graph_engine.algorithms.bounded_traversal": "8c20fdca919402b10226e01467889d90967ca8d1",
    "audit_engine.semantic_audit.graph.analysis.identity": "d98d7c832a49bd1f1fe0f172186d448c796244be",
    "audit_engine.semantic_audit.graph.analysis.traversal": "7a78668b4c8e18375448d03381c433e32f91f7fd",
    "audit_engine.semantic_audit.graph.analysis.evidence": "0f3ad4ed9a9ea29af99c6e71bfa1a36f5bba0ee2",
    "audit_engine.semantic_audit.graph.analysis.ordered_capture": "669e3ccef1d456b5b11f665a866fb811ff0804ee",
    "audit_engine.semantic_audit.graph.analysis.canonical_capture": "b0bd4fafeb9c583c3dac77e076206b8dedddd765",
    "audit_engine.semantic_audit.graph.backend.networkx_traversal": "0756c30e62bc05a600f4fc5d467885975e457dc2",
    "audit_engine.semantic_audit.graph.backend.networkx_adapter": "3b770bc3fb54820cd4190114e0fc8eab39003f93",
}


def p7_1e_3_pin_sources():
    import importlib
    for name, expected in P7_1E_3_SOURCE_PINS.items():
        raw = Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == expected


def p7_1e_3_wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def p7_1e_3_fixture(reverse=False, shared=True):
    from copy import deepcopy
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    # Positions 0 and 2 have equal complete payload. Position 3 compares equal
    # under Python bool/int equality, but differs in canonical typed bytes.
    rows = [
        {"source": "a", "target": "b", "relation": "IMPORTS",
         "attributes": {"nested": [True]}, "metadata": {"tag": "parallel"}},
        {"source": "a", "target": "a", "relation": "IMPORTS",
         "attributes": {"nested": ["loop"]}, "metadata": {}},
        {"source": "a", "target": "b", "relation": "IMPORTS",
         "attributes": {"nested": [True]}, "metadata": {"tag": "parallel"}},
        {"source": "a", "target": "b", "relation": "IMPORTS",
         "attributes": {"nested": [1]}, "metadata": {"tag": "parallel"}},
        {"source": "c", "target": "a", "relation": "IMPORTS",
         "attributes": {"nested": ["incoming"]}, "metadata": {}},
        {"source": "a", "target": "b", "relation": "USES",
         "attributes": {}, "metadata": {}},
    ]
    edges = [SemanticEdge(row["source"], row["target"], row["relation"],
                          deepcopy(row["attributes"]), deepcopy(row["metadata"])) for row in rows]
    if shared:
        edges[2] = edges[0]
    if reverse:
        rows.reverse()
        edges.reverse()
    graph = SemanticGraph()
    for node in ("a", "b", "c", "isolated"):
        graph.add_node(SemanticNode(node, "SoftwareModule"))
    for edge in edges:
        graph.add_edge(edge)
    return graph, rows


def p7_1e_3_expected(rows, direction, limit=None):
    """Independent finite one-hop oracle over input ordinals; no traversal API."""
    selected = []
    incident_count = 0
    for ordinal, row in enumerate(rows):
        source, target = row["source"], row["target"]
        outgoing = source == "a" and direction in ("outgoing", "both")
        incoming = target == "a" and direction in ("incoming", "both")
        if not (outgoing or incoming):
            continue
        incident_count += 1
        if row["relation"] != "IMPORTS":
            continue
        neighbor = target if outgoing else source
        evidence_id = "edge:" + hashlib.sha256(p7_1e_3_wire(row)).hexdigest()[:24]
        key = (neighbor, row["relation"], source, target, ordinal)
        selected.append((key, (source, target, row["relation"], "a", neighbor, evidence_id, 1), row))
    selected.sort(key=lambda item: item[0])
    stopped = limit is not None and len(selected) > limit
    if limit is not None:
        selected = selected[:limit]
    return selected, incident_count, stopped


def p7_1e_3_assert_walk(result, expected, stopped):
    steps = [(s.source_id, s.target_id, s.relation_type, s.traversed_from,
              s.traversed_to, s.evidence_id, s.depth) for s in result.steps]
    wanted = [s for _, s, _ in expected]
    assert steps == wanted and Counter(steps) == Counter(wanted)
    assert result.examined_edges == len(expected)
    assert result.truncated is stopped
    assert result.stop_reason == ("max_traversal_steps" if stopped else None)
    expected_evidence = {step[5]: row for _, step, row in expected}
    assert [r.evidence_id for r in result.evidence] == sorted(expected_evidence)
    for record in result.evidence:
        row = expected_evidence[record.evidence_id]
        assert (record.subject_id, record.object_id, record.predicate) == (
            row["source"], row["target"], row["relation"])
        assert p7_1e_3_wire(record.provenance) == p7_1e_3_wire({
            "edge_attributes": row["attributes"], "edge_metadata": row["metadata"]})
    hit_steps = {}
    for step in wanted:
        if step[4] != "a":
            hit_steps.setdefault(step[4], step)
    assert result.visited_nodes == tuple(sorted(hit_steps))
    for hit in result.hits:
        assert hit.depth == 1 and len(hit.path) == 1
        s = hit.path[0]
        assert (s.source_id, s.target_id, s.relation_type, s.traversed_from,
                s.traversed_to, s.evidence_id, s.depth) == hit_steps[hit.node_id]


def test_p7_1e_3_actual_reference_and_networkx_occurrence_oracle(p13_record_property):
    from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
    from audit_engine.semantic_audit.graph.backend.networkx_traversal import NetworkXGraphTraversalEngine
    p7_1e_3_pin_sources()
    cells = []
    for reverse in (False, True):
        graph, rows = p7_1e_3_fixture(reverse)
        assert len(rows) == 6 and len({p7_1e_3_wire(row) for row in rows}) == 5
        ref = GraphTraversalEngine(graph)
        native = NetworkXGraphTraversalEngine(graph, verify_parity=True)
        # Native occurrence IDs are snapshot positions, even for equal-valued
        # records and repeated Python object references. No cross-snapshot ID claim.
        records = list(native.adapter.iter_native_edge_occurrences())
        assert Counter(r.occurrence_id for r in records) == Counter(range(6))
        for r in records:
            assert p7_1e_3_wire({"source": r.source_id, "target": r.target_id,
                "relation": r.relation_type, "attributes": r.attributes,
                "metadata": r.metadata}) == p7_1e_3_wire(rows[r.occurrence_id])
        for direction, limit in (("both", None), ("outgoing", None), ("incoming", None), ("both", 2)):
            expected, incident, stopped = p7_1e_3_expected(rows, direction, limit)
            kwargs = dict(direction=direction, relation_types=["IMPORTS"], max_depth=1, max_steps=limit)
            result = ref.walk("a", **kwargs)
            p7_1e_3_assert_walk(result, expected, stopped)
            before = native.native_execution_counter_snapshot()
            observed = native.walk("a", **kwargs)
            after = native.native_execution_counter_snapshot()
            p7_1e_3_assert_walk(observed, expected, stopped)
            assert observed == result
            assert after["native_adjacency_lookups"] - before["native_adjacency_lookups"] == 1
            assert after["native_edge_occurrences_read"] - before["native_edge_occurrences_read"] == incident
            assert after["parity_verified_queries"] - before["parity_verified_queries"] == 1
            # Deliberately losing multiplicity is not equivalent to this oracle.
            if direction == "both" and limit is None:
                assert len(expected) == 5 and len(result.evidence) == 4
                assert len({step for _, step, _ in expected}) < len(expected)
            cells.append([reverse, direction, limit, len(expected), len(result.evidence), incident, stopped])
    p13_record_property("oi10_p7_1e_3_occurrence_oracle", json.dumps({
        "source_pins": P7_1E_3_SOURCE_PINS, "actual_backends": ["reference", "networkx"],
        "cells": cells, "native_exact_ordinal_coverage": 6,
        "distinct_content_not_occurrence_identity": True, "first_hit_and_bound_exact": True},
        sort_keys=True))


def test_p7_1e_3_actual_canonical_copy_alias_and_type_boundaries(p13_record_property):
    import pytest
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    from audit_engine.semantic_audit.graph.analysis.canonical_capture import normalize_graph
    from audit_engine.semantic_audit.graph.analysis.ordered_capture import ordered_graph_bytes, OrderedBindingError
    from graph_engine.model.snapshot_integrity import freeze_ordered, equal_ordered
    p7_1e_3_pin_sources()
    source, rows = p7_1e_3_fixture()
    split, _ = p7_1e_3_fixture(shared=False)
    reversed_graph, _ = p7_1e_3_fixture(reverse=True)
    assert source.edges[0] is source.edges[2] and split.edges[0] is not split.edges[2]
    assert source.edges[0] == source.edges[3]  # bool/int value equality
    before = ordered_graph_bytes(source)
    assert before == ordered_graph_bytes(split) != ordered_graph_bytes(reversed_graph)
    assert graph_fingerprint(source) == graph_fingerprint(split) == graph_fingerprint(reversed_graph)
    normalized = normalize_graph(source)
    normalized_reversed = normalize_graph(reversed_graph)
    after = ordered_graph_bytes(normalized)
    assert after == ordered_graph_bytes(normalized_reversed)
    observed = json.loads(after)["graph"]["edges"]
    assert [p7_1e_3_wire(row) for row in observed] == sorted(p7_1e_3_wire(row) for row in rows)
    assert Counter(map(p7_1e_3_wire, observed)) == Counter(map(p7_1e_3_wire, rows))
    duplicates = [i for i, row in enumerate(observed) if p7_1e_3_wire(row) == p7_1e_3_wire(rows[0])]
    assert len(duplicates) == 2
    first, second = [normalized.edges[i] for i in duplicates]
    assert first is not second and first.attributes["nested"] is not second.attributes["nested"]
    first.attributes["nested"].append("isolated")
    assert second.attributes["nested"] == [True] and ordered_graph_bytes(source) == before
    assert ordered_graph_bytes(normalized_reversed) == after
    assert ordered_graph_bytes(normalized) != after
    assert not equal_ordered([1], freeze_ordered([True]))
    assert not equal_ordered([-0.0], freeze_ordered([0.0]))
    for nonfinite in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(ValueError, match="unsupported witness float"):
            freeze_ordered(nonfinite)
    # Ordered capture's restricted domain is distinct from the witness domain.
    source.edges[0].attributes["nested"] = [0.0]
    with pytest.raises(OrderedBindingError, match="^graph_value_type$"):
        ordered_graph_bytes(source)
    p13_record_property("oi10_p7_1e_3_alias_and_typed_value", json.dumps({
        "source_shared_occurrences": 2, "normalized_separate_occurrences": 2,
        "exact_multiset_count": 6, "value_wire_ignores_alias_topology": True,
        "ordered_wire_distinguishes_permutation": True, "canonical_normalization_detaches": True,
        "typed_witness_bool_int_and_signed_zero_distinct": True,
        "nonfinite_witness_rejected": 3, "ordered_capture_float_rejected": True}, sort_keys=True))


def test_p7_1e_3_actual_networkx_type_equal_projection_mutation(p13_record_property):
    from audit_engine.semantic_audit.graph.analysis.ordered_capture import ordered_graph_bytes
    from audit_engine.semantic_audit.graph.backend.networkx_traversal import (
        NetworkXGraphTraversalEngine, BackendProjectionError,
    )
    import pytest
    p7_1e_3_pin_sources()
    graph, rows = p7_1e_3_fixture()
    native = NetworkXGraphTraversalEngine(graph, verify_parity=True)
    kwargs = dict(direction="both", relation_types=["IMPORTS"], max_depth=1)
    expected, _, stopped = p7_1e_3_expected(rows, "both")
    baseline = native.walk("a", **kwargs)
    p7_1e_3_assert_walk(baseline, expected, stopped)
    source_bytes = ordered_graph_bytes(graph)
    owned_bytes = ordered_graph_bytes(native.graph)
    data = native.native_graph.get_edge_data("a", "b", 0)
    assert data["attributes"]["nested"] == [True] and type(data["attributes"]["nested"][0]) is bool
    before = native.native_execution_counter_snapshot()
    # Real native projection only. Python equality says True == 1, but the
    # independent typed-byte oracle detects a changed occurrence payload.
    data["attributes"]["nested"][0] = 1
    assert type(native.graph.edges[0].attributes["nested"][0]) is bool
    assert ordered_graph_bytes(graph) == source_bytes and ordered_graph_bytes(native.graph) == owned_bytes
    current = next(r for r in native.adapter.iter_native_edge_occurrences() if r.occurrence_id == 0)
    assert current.attributes == rows[0]["attributes"]
    assert p7_1e_3_wire(current.attributes) != p7_1e_3_wire(rows[0]["attributes"])
    observed = native.walk("a", **kwargs)
    p7_1e_3_assert_walk(observed, expected, stopped)
    assert observed == baseline
    mid = native.native_execution_counter_snapshot()
    assert mid["queries_succeeded"] == before["queries_succeeded"] + 1
    assert mid["parity_verified_queries"] == before["parity_verified_queries"] + 1
    assert type(data["attributes"]["nested"][0]) is int
    # Distinguish the equality gap from a disabled verifier with a genuinely
    # unequal value mutation and an exact refusal, then restore and requery.
    data["attributes"]["nested"][0] = 2
    with pytest.raises(BackendProjectionError, match="^networkx_projection_semantic_payload_mismatch$"):
        native.walk("a", **kwargs)
    failed = native.native_execution_counter_snapshot()
    assert failed["queries_failed"] == mid["queries_failed"] + 1
    assert failed["queries_succeeded"] == mid["queries_succeeded"]
    data["attributes"]["nested"][0] = True
    assert native.walk("a", **kwargs) == baseline
    assert ordered_graph_bytes(graph) == source_bytes and ordered_graph_bytes(native.graph) == owned_bytes
    p13_record_property("oi10_p7_1e_3_networkx_typed_projection", json.dumps({
        "actual_native_occurrence": 0, "native_bool_to_int_typed_difference": True,
        "canonical_source_and_owned_bytes_unchanged": True, "query_and_parity_accepted": True,
        "returned_canonical_evidence_unchanged": True, "unequal_mutation_refused": True,
        "restored_control": True, "no_production_authority_claim": True}, sort_keys=True))


# P7.1e.4: correspondence vs result truth, in isolated synthetic task-local
# records only. No external approval, persistent publication, or production writes.
P7_1E_4_SOURCE_PINS = {
    "audit_engine.semantic_audit.evolution.intent_replay": "df5a3e31b5a49b14e40ab6285505004fc1d57a6e",
    "audit_engine.semantic_audit.evolution.ordered_admission": "66a4d6791124b90d0b5b3e8355324a06a7d08593",
    "audit_engine.semantic_audit.evolution.canonical_admission": "a00d11e723771afa337f8c5dc0266c7410810abd",
    "audit_engine.semantic_audit.graph.analysis.intent_capture": "0cefbd2db01434192b028eea0705eb3286564406",
    "audit_engine.semantic_audit.graph.analysis.ordered_capture": "669e3ccef1d456b5b11f665a866fb811ff0804ee",
    "audit_engine.semantic_audit.graph.analysis.canonical_capture": "b0bd4fafeb9c583c3dac77e076206b8dedddd765",
}
P7_1E_4_REVISION = "e6cb32745c5c72792ef78b25e8505291c7db486e"


def p7_1e_4_case():
    import importlib
    from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
    from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
    p7_1e_3_pin_sources()
    for name, expected in P7_1E_4_SOURCE_PINS.items():
        raw = Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == expected
    graph, rows = p7_1e_3_fixture(shared=False)
    query = GraphQuery("p7.1e.4", QueryType.DEPENDENCY, ["a"],
                       {"direction": "both", "relation_types": ["IMPORTS"], "max_depth": 1})
    return graph, rows, query, SemanticContext()


def p7_1e_4_wire(value):
    # Independent canonical frame encoding: do not call production _wire or sha256.
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def p7_1e_4_digest(value):
    return hashlib.sha256(value).hexdigest()


def p7_1e_4_oracle(result, rows):
    # The e.3 independent fixture-ordinal oracle is unchanged. Check the
    # dependency analyzer's public result, not a purported capture's self-report.
    selected, _, stopped = p7_1e_3_expected(rows, "both")
    expected = {step[5]: row for _, step, row in selected}
    found = {"b", "c"}
    evidence = result["evidence"]
    actual = Counter(r["evidence_id"] for r in evidence)
    return {
        "discovered": set(result["discovered_entities"]) == found
                      and len(result["discovered_entities"]) == len(found),
        "examined": type(result["metadata"]["examined_edges"]) is int
                    and result["metadata"]["examined_edges"] == len(selected),
        "evidence_ids": actual == Counter(expected.keys()),
        "evidence_bytes": all(r["evidence_id"] in expected and p7_1e_4_wire(r["provenance"])
            == p7_1e_4_wire({"edge_attributes": expected[r["evidence_id"]]["attributes"],
                              "edge_metadata": expected[r["evidence_id"]]["metadata"]})
            for r in evidence),
        "status": result["status"] == "completed" and not stopped,
    }


def p7_1e_4_mutate(bundle, kind, *, reseal):
    from copy import deepcopy
    changed = deepcopy(bundle)
    result = changed["result"]
    if kind == "discovered":
        result["discovered_entities"] = ["b", "isolated"]
    elif kind == "examined":
        result["metadata"]["examined_edges"] = 4
    elif kind == "evidence_ids":
        result["evidence"].pop()
    elif kind == "scope":
        result["source_entities"] = ["isolated"]
    else:
        raise AssertionError(kind)
    if reseal:
        changed["receipt"]["result_sha256"] = p7_1e_4_digest(p7_1e_4_wire(result))
    return changed


def test_p7_1e_4_actual_v2_correspondence_vs_oracle(p13_record_property):
    from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
    from audit_engine.semantic_audit.evolution.intent_replay import (
        encode_bundle, read_bundle, CaptureAdmissionError,
    )
    import pytest
    graph, rows, query, context = p7_1e_4_case()
    cells = []
    for backend in ("reference", "networkx"):
        capture = v2.capture_analysis(graph, query, semantic_context=context, backend=backend)
        raw = encode_bundle(capture)
        bundle = json.loads(raw)
        assert p7_1e_4_wire(bundle) == raw
        anchor = p7_1e_4_digest(capture.receipt_bytes)
        assert anchor == capture.receipt_sha256
        args = dict(predecessor_graph=graph, predecessor_context=context)
        assert read_bundle(raw, expected_receipt_sha256=anchor, **args) == capture
        assert all(p7_1e_4_oracle(bundle["result"], rows).values())
        for kind in ("discovered", "examined", "evidence_ids"):
            stale = p7_1e_4_mutate(bundle, kind, reseal=False)
            with pytest.raises(CaptureAdmissionError, match="^result_binding$"):
                read_bundle(p7_1e_4_wire(stale), expected_receipt_sha256=anchor, **args)
            changed = p7_1e_4_mutate(bundle, kind, reseal=True)
            new_anchor = p7_1e_4_digest(p7_1e_4_wire(changed["receipt"]))
            assert new_anchor != anchor
            assert {k for k in bundle["receipt"] if bundle["receipt"][k] != changed["receipt"][k]} == {
                "result_sha256"}
            with pytest.raises(CaptureAdmissionError, match="^receipt_digest$"):
                read_bundle(p7_1e_4_wire(changed), expected_receipt_sha256=anchor, **args)
            # Supplied test digest is deliberately *not* an independent trust decision.
            observed = read_bundle(p7_1e_4_wire(changed), expected_receipt_sha256=new_anchor, **args)
            assert observed.result_bytes == p7_1e_4_wire(changed["result"])
            verdict = p7_1e_4_oracle(json.loads(observed.result_bytes), rows)
            assert {k for k, ok in verdict.items() if not ok} == {kind}
            assert changed["receipt"]["publication_authorized"] is False
            assert changed["receipt"]["producer_authenticated"] is False
            cells.append([backend, kind, "stale_result_refused", "old_receipt_refused",
                          "new_test_digest_correspondence_accepted", "independent_oracle_refused"])
        bad = p7_1e_4_mutate(bundle, "scope", reseal=True)
        with pytest.raises(CaptureAdmissionError, match="^result_scope$"):
            read_bundle(p7_1e_4_wire(bad),
                expected_receipt_sha256=p7_1e_4_digest(p7_1e_4_wire(bad["receipt"])), **args)
        assert encode_bundle(capture) == raw
    p13_record_property("oi10_p7_1e_4_v2_result_correspondence", json.dumps({
        "source_pins": P7_1E_4_SOURCE_PINS, "actual_producers": ["reference", "networkx"],
        "cells": cells, "resealed_wrong_source_refused": 2, "authority_claims": False},
        sort_keys=True))


def test_p7_1e_4_actual_ordered_canonical_nested_correspondence(p13_record_property):
    from copy import deepcopy
    from audit_engine.semantic_audit.graph.analysis.ordered_capture import capture_ordered, OrderedBindingError
    from audit_engine.semantic_audit.graph.analysis.canonical_capture import capture_canonical
    from audit_engine.semantic_audit.evolution.ordered_admission import read_ordered
    from audit_engine.semantic_audit.evolution.canonical_admission import read_canonical
    import pytest
    graph, rows, query, context = p7_1e_4_case()
    args = dict(semantic_context=context, backend="reference", producer_revision=P7_1E_4_REVISION)
    read_args = dict(graph=graph, query=query, **args)
    raw = capture_ordered(graph, query, **args)
    original = json.loads(raw)
    anchor = p7_1e_4_digest(raw)
    pristine = read_ordered(raw, expected_sha256=anchor, **read_args)
    assert all(p7_1e_4_oracle(json.loads(pristine.capture.result_bytes), rows).values())
    changed = deepcopy(original)
    changed["capture"] = p7_1e_4_mutate(original["capture"], "evidence_ids", reseal=True)
    altered = p7_1e_4_wire(changed)
    assert changed["binding"] == original["binding"] and changed["binding_sha256"] == original["binding_sha256"]
    with pytest.raises(OrderedBindingError, match="^envelope_digest$"):
        read_ordered(altered, expected_sha256=anchor, **read_args)
    correspondence = read_ordered(altered, expected_sha256=p7_1e_4_digest(altered), **read_args)
    assert correspondence.binding_sha256 == pristine.binding_sha256
    assert {k for k, ok in p7_1e_4_oracle(json.loads(correspondence.capture.result_bytes), rows).items()
            if not ok} == {"evidence_ids"}
    assert not correspondence.publication_authorized and not correspondence.reuse_authorized
    assert not correspondence.producer_authenticated
    wrong = deepcopy(changed)
    wrong["binding"]["ordered_graph_sha256"] = "0"*64
    wrong["binding_sha256"] = p7_1e_4_digest(p7_1e_4_wire(wrong["binding"]))
    wrong_raw = p7_1e_4_wire(wrong)
    with pytest.raises(OrderedBindingError, match="^execution_binding$"):
        read_ordered(wrong_raw, expected_sha256=p7_1e_4_digest(wrong_raw), **read_args)
    canonical_raw = capture_canonical(graph, query, **args)
    canonical = json.loads(canonical_raw)
    pristine_canonical = read_canonical(canonical_raw,
        expected_sha256=p7_1e_4_digest(canonical_raw), **read_args)
    assert all(p7_1e_4_oracle(json.loads(pristine_canonical.ordered.capture.result_bytes), rows).values())
    changed_canonical = deepcopy(canonical)
    changed_canonical["ordered_capture"]["capture"] = p7_1e_4_mutate(
        canonical["ordered_capture"]["capture"], "discovered", reseal=True)
    stale_nested = p7_1e_4_wire(changed_canonical)
    with pytest.raises(OrderedBindingError, match="^canonical_nested_digest$"):
        read_canonical(stale_nested, expected_sha256=p7_1e_4_digest(stale_nested), **read_args)
    changed_canonical["ordered_capture_sha256"] = p7_1e_4_digest(
        p7_1e_4_wire(changed_canonical["ordered_capture"]))
    changed_raw = p7_1e_4_wire(changed_canonical)
    assert changed_canonical["source_binding"] == canonical["source_binding"]
    assert changed_canonical["computation"] == canonical["computation"]
    modified = read_canonical(changed_raw, expected_sha256=p7_1e_4_digest(changed_raw), **read_args)
    assert modified.computation_sha256 == pristine_canonical.computation_sha256
    assert {k for k, ok in p7_1e_4_oracle(json.loads(modified.ordered.capture.result_bytes), rows).items()
            if not ok} == {"discovered"}
    assert not modified.publication_authorized and not modified.reuse_authorized
    assert not modified.producer_authenticated
    p13_record_property("oi10_p7_1e_4_nested_correspondence", json.dumps({
        "actual_ordered_and_canonical_producers": True, "old_envelope_digest_refused": True,
        "resealed_wrong_binding_refused": True, "old_nested_digest_refused": True,
        "ordered_resealed_missing_evidence_read": True, "canonical_resealed_discovery_read": True,
        "independent_oracle_distinguishes_both": True, "authority_claims": False}, sort_keys=True))


def test_p7_1e_4_actual_task_local_catalog_and_replay(p13_record_property):
    from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
    from audit_engine.semantic_audit.evolution.intent_replay import (
        encode_bundle, CaptureCatalog, CaptureAdmissionError, replay_capture, CaptureReplayStatus,
    )
    import pytest
    graph, rows, query, context = p7_1e_4_case()
    capture = v2.capture_analysis(graph, query, semantic_context=context, backend="reference")
    raw = encode_bundle(capture)
    bundle = json.loads(raw)
    assert all(p7_1e_4_oracle(bundle["result"], rows).values())
    original_anchor = p7_1e_4_digest(capture.receipt_bytes)
    changed = p7_1e_4_mutate(bundle, "examined", reseal=True)
    changed_raw = p7_1e_4_wire(changed)
    changed_anchor = p7_1e_4_digest(p7_1e_4_wire(changed["receipt"]))
    args = dict(predecessor_graph=graph, predecessor_context=context)
    catalog = CaptureCatalog([original_anchor])
    assert catalog.admit(raw, expected_receipt_sha256=original_anchor, **args) == original_anchor
    with pytest.raises(CaptureAdmissionError, match="^unapproved_receipt$"):
        catalog.admit(changed_raw, expected_receipt_sha256=changed_anchor, **args)
    assert len(catalog) == 1 and catalog.get(changed_anchor) is None
    collision = CaptureCatalog([original_anchor, changed_anchor])
    collision.admit(raw, expected_receipt_sha256=original_anchor, **args)
    with pytest.raises(CaptureAdmissionError, match="^attempt_collision$"):
        collision.admit(changed_raw, expected_receipt_sha256=changed_anchor, **args)
    assert len(collision) == 1 and collision.get(original_anchor) == capture
    # A separate synthetic allowlist explicitly stipulates trust for this
    # fixture digest. No external authority supplied or invoked.
    fixture = CaptureCatalog([changed_anchor])
    fixture.admit(changed_raw, expected_receipt_sha256=changed_anchor, **args)
    assert not p7_1e_4_oracle(json.loads(fixture.get(changed_anchor).result_bytes), rows)["examined"]
    outcome = replay_capture(fixture, changed_anchor, **args, successor_graph=graph,
                             successor_context=context, backend="reference")
    assert outcome.status is CaptureReplayStatus.REPLAYED and outcome.succeeded
    assert outcome.capture is not None
    assert all(p7_1e_4_oracle(json.loads(outcome.capture.result_bytes), rows).values())
    assert json.loads(outcome.capture.receipt_bytes)["attempt_id"] != changed["receipt"]["attempt_id"]
    assert outcome.capture.receipt_sha256 != changed_anchor
    assert len(fixture) == 1 and fixture.get(outcome.capture.receipt_sha256) is None
    assert outcome.to_dict()["publication_authorized"] is False
    assert outcome.to_dict()["incremental_coverage_established"] is False
    p13_record_property("oi10_p7_1e_4_catalog_replay_boundary", json.dumps({
        "fixture_allowlist_only": True, "unapproved_digest_refused": True,
        "same_attempt_collision_refused": True, "explicit_fixture_digest_read": True,
        "independent_replay_restores_exact_oracle": True,
        "new_attempt_not_auto_admitted": True, "publication_or_incremental_authority": False},
        sort_keys=True))


# P7.1e.5: actual local Git object/ref persistence; injected response schedules
# at the test adapter boundary. No remote, credentials or protected ref.
P7_1E_5_PINS = {
    "audit_engine.decision_ledger.ledger": "9bce4bf562e8138954127e3fb47ca96a4d1c17b9",
    "audit_engine.decision_ledger.approval_consumption": "79c3c6613643c3e5f9f03dda47d2143ae8f24aad",
}


class P7_1E_5_LocalGit:
    ref = "refs/heads/fixture"

    def __init__(self, path):
        self.path = path
        path.mkdir()
        self.git("init", "--bare", "--object-format=sha1")
        self.before = None
        self.after = None
        self.before_ref = None
        self.cas_rejections = 0
        self.append_calls = 0

    def git(self, *args, data=None, check=True):
        import subprocess
        proc = subprocess.run(["git", "-C", str(self.path),
            "-c", "user.name=P7 fixture", "-c", "user.email=fixture@example.invalid",
            "-c", "commit.gpgsign=false", *args], input=data, capture_output=True,
            check=check, timeout=10)
        return proc.stdout if check else proc

    def oid(self, *args, **kwargs):
        return self.git(*args, **kwargs).decode("ascii").strip()

    def commit(self, records, parent=None):
        rows = []
        for name, raw in sorted(records.items()):
            oid = self.oid("hash-object", "-w", "--stdin", data=raw)
            assert oid == hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()
            rows.append(f"100644 blob {oid}\t{name}\n")
        tree = self.oid("mktree", data="".join(rows).encode("ascii"))
        args = ["commit-tree", tree] + (["-p", parent] if parent else [])
        return self.oid(*args, data=b"isolated qualification fixture\n")

    def read_snapshot(self):
        from audit_engine.decision_ledger.ledger import LedgerSnapshot
        tip = self.oid("rev-parse", self.ref)
        tree = self.oid("rev-parse", tip+"^{tree}")
        records = {}
        for row in self.git("ls-tree", "-z", tree).split(b"\0"):
            if row:
                meta, name = row.split(b"\t")
                mode, kind, oid = meta.decode("ascii").split()
                assert mode == "100644" and kind == "blob"
                raw = self.git("cat-file", "blob", oid)
                assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() == oid
                records[name.decode("ascii")] = raw
        return LedgerSnapshot(tip, tree, records)

    def is_descendant(self, ancestor, descendant):
        result = self.git("merge-base", "--is-ancestor", ancestor, descendant, check=False)
        assert result.returncode in (0, 1)
        return result.returncode == 0

    def append(self, *, expected_commit_sha, event_path, event_bytes):
        from audit_engine.decision_ledger.ledger import LedgerConflict
        self.append_calls += 1
        hook, self.before = self.before, None
        if hook:
            hook(self)
        snapshot = self.read_snapshot()
        if event_path in snapshot.records or snapshot.commit_sha != expected_commit_sha:
            raise LedgerConflict("fixture_expected_tip")
        records = dict(snapshot.records)
        records[event_path] = event_bytes
        next_tip = self.commit(records, expected_commit_sha)
        hook, self.before_ref = self.before_ref, None
        if hook:
            hook(self)
        result = self.git("update-ref", self.ref, next_tip, expected_commit_sha, check=False)
        if result.returncode:
            self.cas_rejections += 1
            raise LedgerConflict("fixture_cas")
        hook, self.after = self.after, None
        if hook:
            hook(self)
        return next_tip


def p7_1e_5_setup(path):
    import importlib
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from audit_engine.decision_ledger.ledger import LedgerPolicy, TrustedSigner, build_event, event_bytes
    for name, expected in P7_1E_5_PINS.items():
        raw = Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() == expected
    key = Ed25519PrivateKey.generate()
    policy = LedgerPolicy({"fixture-key": TrustedSigner("fixture-key",
        key.public_key().public_bytes_raw(), 1795952600, 1796053600,
        roles=frozenset({"ledger_approver"}))})
    signing = {"fixture-key": key}
    actor = {"actor_id": "p7-fixture", "actor_type": "system"}
    issue = build_event(event_id="issue-000001", event_type="approval_issued",
        recorded_at="2026-11-29T12:00:00Z", actor=actor,
        payload={"approval_id":"approval-00001", "nonce":"nonce-0000001",
                 "approval_record_sha256":"a"*64, "repair_sha256":"b"*64,
                 "base_snapshot_sha256":"c"*64, "after_snapshot_sha256":"d"*64,
                 "approval_policy_sha256":"e"*64, "expires_at":1795957200},
        previous_record_sha256=None, signing_keys=signing)
    store = P7_1E_5_LocalGit(path)
    tip = store.commit({"issue-000001.json": event_bytes(issue)})
    store.git("update-ref", store.ref, tip, "0"*40)
    args = dict(expected_commit_sha=tip, approval_id="approval-00001",
        nonce="nonce-0000001", approval_record_sha256="a"*64,
        operation_id="operation-00001", event_id="consume-000001",
        actor=actor, signing_keys=signing, policy=policy,
        now_epoch=lambda:1795953600, recorded_at=lambda:"2026-11-29T12:00:00Z")
    return store, args


def p7_1e_5_lost(store):
    from audit_engine.decision_ledger.ledger import LedgerAmbiguousOutcome
    raise LedgerAmbiguousOutcome("injected_local_response_loss")


def p7_1e_5_verify(store, args, receipt):
    from audit_engine.decision_ledger.ledger import verify_snapshot
    snapshot = store.read_snapshot()
    state = verify_snapshot(snapshot, args["policy"])
    events = [e for e in state.ordered_events if e["event_type"] == "approval_consumed"]
    assert len(events) == 1 and events[0]["record_sha256"] == receipt.event_digest
    assert receipt.observed_commit_sha == snapshot.commit_sha
    assert json.loads(snapshot.records[receipt.event_id+".json"]) == events[0]
    assert not receipt.execution_authorized and not receipt.repository_mutation_authorized
    return snapshot


def test_p7_1e_5_actual_git_commit_response_schedules(tmp_path, p13_record_property):
    from audit_engine.decision_ledger.approval_consumption import consume_approval, ApprovalConsumptionError
    import pytest
    cells = []
    for mode in ("before", "after"):
        store, args = p7_1e_5_setup(tmp_path/mode)
        original = store.read_snapshot()
        setattr(store, mode, p7_1e_5_lost)
        if mode == "before":
            with pytest.raises(ApprovalConsumptionError, match="ambiguous_outcome_event_not_found"):
                consume_approval(store, max_retries=0, **args)
            assert store.read_snapshot() == original
            assert store.append_calls == 1
        receipt = consume_approval(store, **args)
        snap = p7_1e_5_verify(store,args,receipt)
        assert receipt.recovered_after_ambiguous_outcome == (mode == "after")
        assert store.is_descendant(original.commit_sha,snap.commit_sha)
        assert store.oid("rev-list","--count",snap.commit_sha) == "2"
        replay = consume_approval(store, **args)
        assert replay.idempotent_replay and replay.event_digest == receipt.event_digest
        assert store.read_snapshot() == snap
        assert store.append_calls == (2 if mode == "before" else 1)
        cells.append([mode, "unchanged_then_explicit_retry" if mode == "before" else
                      "committed_then_recovered", "one_consumption", "idempotent_replay"])
    p13_record_property("oi10_p7_1e_5_actual_git_response_schedules", json.dumps({
        "source_pins":P7_1E_5_PINS, "cells":cells, "authority_claims":False},sort_keys=True))


def test_p7_1e_5_actual_git_revocation_wins(tmp_path,p13_record_property):
    from audit_engine.decision_ledger.approval_consumption import consume_approval, ApprovalConsumptionError
    from audit_engine.decision_ledger.ledger import build_event, event_bytes, verify_snapshot
    import pytest
    store,args = p7_1e_5_setup(tmp_path/"revoked")
    original = store.read_snapshot()
    state = verify_snapshot(original,args["policy"])
    event = build_event(event_id="revoke-000001",event_type="approval_revoked",
        recorded_at=args["recorded_at"](), actor=args["actor"],
        payload={"approval_id":args["approval_id"],"reason":"fixture race"},
        previous_record_sha256=state.tip_digest,signing_keys=args["signing_keys"])
    def competing(target):
        target.append(expected_commit_sha=original.commit_sha,
            event_path=event["event_id"]+".json",event_bytes=event_bytes(event))
    store.before_ref = competing
    with pytest.raises(ApprovalConsumptionError,match="^approval_revoked$"):
        consume_approval(store,**args)
    final = store.read_snapshot()
    verified = verify_snapshot(final,args["policy"])
    assert store.is_descendant(original.commit_sha,final.commit_sha)
    assert store.oid("rev-list","--count",final.commit_sha) == "2"
    assert verified.revoked_approvals == frozenset({args["approval_id"]})
    assert not verified.consumed_approvals and "consume-000001.json" not in final.records
    assert store.append_calls == 2 and store.cas_rejections == 1
    p13_record_property("oi10_p7_1e_5_actual_git_revocation",json.dumps({
        "actual_ref_cas_conflict":True,"revocation_persisted":True,
        "consumption_refused_after_recheck":True,"authority_claims":False},sort_keys=True))


def test_p7_1e_5_actual_git_non_descendant_recovery_contrast(tmp_path,p13_record_property):
    from audit_engine.decision_ledger.approval_consumption import consume_approval, ApprovalConsumptionError
    from audit_engine.decision_ledger.ledger import LedgerAmbiguousOutcome, verify_snapshot
    import pytest
    store,args = p7_1e_5_setup(tmp_path/"rewritten")
    original = store.read_snapshot()
    def rewrite(target):
        committed = target.read_snapshot()
        detached = target.commit(committed.records)  # valid signed bytes, unrelated Git root
        assert not target.is_descendant(original.commit_sha,detached)
        target.git("update-ref",target.ref,detached,committed.commit_sha)
        raise LedgerAmbiguousOutcome("injected_loss_and_ref_rewrite")
    store.after = rewrite
    # Characterization, not desired policy: recovery finds matching operation
    # before checking ancestry; ordinary replay checks ancestry.
    receipt = consume_approval(store,**args)
    final = p7_1e_5_verify(store,args,receipt)
    assert receipt.recovered_after_ambiguous_outcome
    assert not store.is_descendant(original.commit_sha,final.commit_sha)
    assert store.oid("rev-list","--count",final.commit_sha) == "1"
    assert len(verify_snapshot(final,args["policy"]).ordered_events) == 2
    with pytest.raises(ApprovalConsumptionError,match="ledger_ref_not_descendant_of_original_expected_tip"):
        consume_approval(store,**args)
    assert store.read_snapshot() == final and store.append_calls == 1
    p13_record_property("oi10_p7_1e_5_non_descendant_recovery_contrast",json.dumps({
        "signed_event_chain_valid":True,"git_ancestry_invalid":True,
        "ambiguity_recovery_returns_non_authorizing_receipt":True,
        "ordinary_idempotent_replay_refuses_same_ref":True,
        "fixture_ref_rewrite_only":True,"authority_claims":False},sort_keys=True))


# P7.1e.6: actual SciPy/igraph native projection and ownership controls.
# No optional dependency substitution, no simulated library or new authority.
P7_1E_6_PINS = {
    "audit_engine.semantic_audit.graph.backend.scipy_adapter": "023b66efe032f5878919c4789404e5d83a19edeb",
    "audit_engine.semantic_audit.graph.backend.igraph_adapter": "e0632fa6ecab44d39faba111d78723dd315cc571",
    "audit_engine.semantic_audit.graph.backend.adapter_traversal": "b004a3671501be2e4a8a39841a22eea3588e5fc9",
    "audit_engine.semantic_audit.graph.backend.optional_backend_support": "b20807023eaf0b1d71c1c21a1c5dfdf8f59ac16d",
}


def p7_1e_6_pin_sources():
    import importlib
    p7_1e_3_pin_sources()
    for name, expected in P7_1E_6_PINS.items():
        raw = Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() == expected


def p7_1e_6_edge_record(record):
    return {"source": record.source_id, "target": record.target_id,
            "relation": record.relation_type, "attributes": record.attributes,
            "metadata": record.metadata}


def test_p7_1e_6_actual_native_exact_occurrence_oracle(p13_record_property):
    from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
    from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection
    from scipy.sparse import csr_matrix
    import igraph
    p7_1e_6_pin_sources()
    cells = []
    versions = {}
    for backend in ("scipy", "igraph"):
        for reverse in (False, True):
            graph, rows = p7_1e_3_fixture(reverse)
            engine = NativeAdapterGraphTraversalEngine(graph, backend, verify_parity=True)
            try:
                assert isinstance(engine.native_graph, csr_matrix if backend == "scipy" else igraph.Graph)
                assert engine.native_graph is engine.adapter.export()
                versions[backend] = engine.result_metadata()["backend_library_version"]
                edges = list(engine.adapter.iter_native_edges())
                assert Counter(r["occurrence"] for r in edges) == Counter(range(6))
                for row in edges:
                    assert p7_1e_3_wire({k:v for k,v in row.items() if k != "occurrence"}) == p7_1e_3_wire(rows[row["occurrence"]])
                for direction, limit in (("both",None),("outgoing",None),("incoming",None),("both",2)):
                    expected, incident, stopped = p7_1e_3_expected(rows,direction,limit)
                    # Independent input position oracle for all native incident
                    # records, including unselected relation and parallel duplicates.
                    wanted = [i for i,row in enumerate(rows)
                              if (direction in ("outgoing","both") and row["source"] == "a")
                              or (direction in ("incoming","both") and row["target"] == "a")]
                    actual = engine.adapter.iter_adjacent_edge_occurrences("a",TraversalDirection(direction))
                    assert [r.occurrence_id for r in actual] == wanted
                    for r in actual:
                        assert p7_1e_3_wire(p7_1e_6_edge_record(r)) == p7_1e_3_wire(rows[r.occurrence_id])
                    # Mutating the returned nested record must not mutate
                    # the original adapter record or later query result.
                    target = next(r for r in actual if "nested" in r.attributes)
                    target.attributes["nested"].append("detached-return-fixture")
                    again = engine.adapter.iter_adjacent_edge_occurrences("a",TraversalDirection(direction))
                    assert [r.occurrence_id for r in again] == wanted
                    for r in again:
                        assert p7_1e_3_wire(p7_1e_6_edge_record(r)) == p7_1e_3_wire(rows[r.occurrence_id])
                    before = engine.native_execution_counter_snapshot()
                    result = engine.walk("a",direction=direction,relation_types=["IMPORTS"],
                                         max_depth=1,max_steps=limit)
                    p7_1e_3_assert_walk(result,expected,stopped)
                    after = engine.native_execution_counter_snapshot()
                    assert after["native_adjacency_lookups"]-before["native_adjacency_lookups"] == 1
                    assert after["native_edge_occurrences_read"]-before["native_edge_occurrences_read"] == incident
                    assert after["parity_verified_queries"]-before["parity_verified_queries"] == 1
                    cells.append([backend,reverse,direction,limit,incident,len(expected),stopped])
            finally:
                engine.close()
    assert len(cells) == 16 and all(versions.values())
    p13_record_property("oi10_p7_1e_6_native_occurrence_oracle",json.dumps({
        "pins":P7_1E_6_PINS,"actual_library_versions":versions,"cells":cells,
        "exact_occurrence_and_typed_payloads":True,"detached_local_records":True,
        "authority_claims":False},sort_keys=True))


def test_p7_1e_6_actual_native_payload_ownership_and_typed_drift(p13_record_property):
    from audit_engine.semantic_audit.graph.backend.adapter_traversal import (
        NativeAdapterGraphTraversalEngine, NativeAdapterProjectionError)
    from audit_engine.semantic_audit.graph.analysis.ordered_capture import ordered_graph_bytes
    import pytest
    p7_1e_6_pin_sources()
    cells = []
    for backend in ("scipy","igraph"):
        graph,rows = p7_1e_3_fixture(shared=False)
        engine = NativeAdapterGraphTraversalEngine(graph,backend,verify_parity=True)
        args = dict(direction="both",relation_types=["IMPORTS"],max_depth=1)
        try:
            expected,_,stopped = p7_1e_3_expected(rows,"both")
            baseline = engine.walk("a",**args)
            p7_1e_3_assert_walk(baseline,expected,stopped)
            source,owned = ordered_graph_bytes(graph),ordered_graph_bytes(engine.graph)
            projection = engine.adapter._projection.edges[0]["attributes"]
            if backend == "scipy":
                live = engine.adapter.metadata["edges"][0]["attributes"]
                assert live is not projection and live["nested"] is not projection["nested"]
            else:
                live = engine.native_graph.es[0]["attributes"]
                assert live is projection and live["nested"] is projection["nested"]
            assert live["nested"] is not engine.graph.edges[0].attributes["nested"]
            assert live["nested"] is not graph.edges[0].attributes["nested"]
            live["nested"][0] = 1
            assert type(projection["nested"][0]) is (int if backend=="igraph" else bool)
            native = next(r for r in engine.adapter.iter_native_edges() if r["occurrence"]==0)
            assert (native["attributes"] is live) == (backend=="igraph")
            assert native["attributes"] == rows[0]["attributes"]
            assert p7_1e_3_wire(native["attributes"]) != p7_1e_3_wire(rows[0]["attributes"])
            assert ordered_graph_bytes(graph)==source and ordered_graph_bytes(engine.graph)==owned
            before = engine.native_execution_counter_snapshot()
            observed = engine.walk("a",**args)
            p7_1e_3_assert_walk(observed,expected,stopped)
            assert observed == baseline
            mid = engine.native_execution_counter_snapshot()
            assert mid["queries_succeeded"]==before["queries_succeeded"]+1
            assert mid["parity_verified_queries"]==before["parity_verified_queries"]+1
            live["nested"][0] = 2
            with pytest.raises(NativeAdapterProjectionError,match="^native_edge_projection_semantic_mismatch$"):
                engine.walk("a",**args)
            failed = engine.native_execution_counter_snapshot()
            assert failed["queries_failed"]==mid["queries_failed"]+1
            assert failed["native_adjacency_lookups"]==mid["native_adjacency_lookups"]
            assert failed["queries_succeeded"]==mid["queries_succeeded"]
            live["nested"][0] = True
            assert engine.walk("a",**args)==baseline
            assert ordered_graph_bytes(graph)==source and ordered_graph_bytes(engine.graph)==owned
            cells.append({"backend":backend,"native_and_projection_share_payload":backend=="igraph",
                          "native_full_read_shares_payload":backend=="igraph",
                          "native_type_drift_detected_by_independent_bytes":True,
                          "original_query_and_parity_accepted_equal_drift":True,
                          "unequal_mutation_refused_before_local_lookup":True,"restored":True})
        finally:
            engine.close()
    p13_record_property("oi10_p7_1e_6_native_payload_ownership",json.dumps({
        "cells":cells,"canonical_source_and_owned_unchanged":True,
        "authority_claims":False},sort_keys=True))


def test_p7_1e_6_actual_scipy_csr_csc_and_multiplicity(p13_record_property):
    from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
    from audit_engine.semantic_audit.graph.analysis.ordered_capture import ordered_graph_bytes
    import numpy as np
    import pytest
    p7_1e_6_pin_sources()
    graph,rows = p7_1e_3_fixture()
    engine = NativeAdapterGraphTraversalEngine(graph,"scipy",verify_parity=True)
    args = dict(direction="both",relation_types=["IMPORTS"],max_depth=1)
    try:
        baseline = engine.walk("a",**args)
        expected,_,stopped = p7_1e_3_expected(rows,"both")
        p7_1e_3_assert_walk(baseline,expected,stopped)
        csr = engine.native_graph
        csc = engine.adapter.matrix_csc
        assert csr is engine.adapter.matrix and csr is engine.adapter.backend_graph()
        assert not np.shares_memory(csr.data,csc.data)
        a,b = (engine.adapter.node_to_index[n] for n in ("a","b"))
        cp = [p for p in range(csr.indptr[a],csr.indptr[a+1]) if csr.indices[p]==b]
        ip = [p for p in range(csc.indptr[b],csc.indptr[b+1]) if csc.indices[p]==a]
        assert len(cp)==len(ip)==1
        cp,ip=cp[0],ip[0]
        count=sum(row["source"]=="a" and row["target"]=="b" for row in rows)
        assert count==4 and int(csr.data[cp])==int(csc.data[ip])==count
        source,owned=ordered_graph_bytes(graph),ordered_graph_bytes(engine.graph)
        before=engine.native_execution_counter_snapshot()
        csr.data[cp]=count+1
        with pytest.raises(ValueError,match="^scipy_csr_csc_index_mismatch$"):
            engine.walk("a",**args)
        csc.data[ip]=count+1
        assert (csr.tocsc()!=csc).nnz==0
        with pytest.raises(ValueError,match="^scipy_projection_multiplicity_mismatch$"):
            engine.walk("a",**args)
        failed=engine.native_execution_counter_snapshot()
        assert failed["queries_failed"]==before["queries_failed"]+2
        assert failed["queries_succeeded"]==before["queries_succeeded"]
        assert failed["native_adjacency_lookups"]==before["native_adjacency_lookups"]
        csr.data[cp]=csc.data[ip]=count
        assert engine.walk("a",**args)==baseline
        assert ordered_graph_bytes(graph)==source and ordered_graph_bytes(engine.graph)==owned
    finally:
        engine.close()
    p13_record_property("oi10_p7_1e_6_scipy_sparse_multiplicity",json.dumps({
        "native_csr_and_csc_independent":True,"source_pair_occurrences":count,
        "one_index_drift_refused":True,"correlated_count_drift_refused":True,
        "failed_before_native_local_lookup":True,"restored_control":True,
        "authority_claims":False},sort_keys=True))


# P7.1e.7: original incremental planner compared to independent one-hop
# occurrence oracle and two fresh actual analyzer products. No reuse invoked.
P7_1E_7_PINS = {
    "audit_engine.semantic_audit.evolution.incremental": "e724c9c6102293a804fbd26f3130f52cc2ad4724",
    "audit_engine.semantic_audit.evolution.invalidation": "5e5c50ad6fbe9e7089ed7c684e5ade7049c98749",
    "audit_engine.semantic_audit.evolution.propagation": "62e77c9513d1af1ea476b53eca73108db380f13c",
    "audit_engine.semantic_audit.evolution.impact": "65c71bd1246735fd72367e5a9e19b52ef5d73d87",
    "audit_engine.semantic_audit.evolution.delta": "eb2f5d1ded60a6df2675bbeb305a616dcfb6ff4a",
    "audit_engine.semantic_audit.evolution.service": "1f219944fc557376d1149f265952beb2191a81fd",
    "audit_engine.semantic_audit.evolution.reverification": "076989c1c23fed2363d745bac603d4df4be2bb23",
    "audit_engine.semantic_audit.evolution.snapshots": "aba4fa4576d0b75a364e0a0d48508cdd08194abc",
    "audit_engine.semantic_audit.graph.analysis.helpers": "303bf586465d173cbce01104303d396c64bcb57a",
    "audit_engine.semantic_audit.graph.analysis.dependency": "516f0dc2eaaea40b46573d2df74554a40811df87",
    "audit_engine.semantic_audit.graph.service": "835eb3eaebe64135cc2bd3d9938598241e4e8b33",
    "graph_engine.contracts.selector_preparation": "b5235b6a841a3d42788f050227b282c88dc8a481",
}


def p7_1e_7_pin_sources():
    import importlib
    p7_1e_3_pin_sources()
    for name,expected in P7_1E_7_PINS.items():
        raw=Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected


def p7_1e_7_row(source,target,relation="IMPORTS"):
    return {"source":source,"target":target,"relation":relation,
            "attributes":{"nested":[True]},"metadata":{"fixture":"p7.1e.7"}}


def p7_1e_7_graph(rows):
    from copy import deepcopy
    from graph_engine.model.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
    graph=SemanticGraph()
    for node in ("a","b","c","remote","other"):
        graph.add_node(SemanticNode(node,"SoftwareModule"))
    for row in rows:
        graph.add_edge(SemanticEdge(row["source"],row["target"],row["relation"],
                                   deepcopy(row["attributes"]),deepcopy(row["metadata"])))
    return graph


def p7_1e_7_oracle(rows,allowed,limit):
    # Independent finite outgoing one-hop oracle. No delta, planner, traversal,
    # evidence or identity production functions. Ignore graph-bound identity
    # fields deliberately, not semantic result status or examination counts.
    candidates=[(ordinal,row) for ordinal,row in enumerate(rows)
                if row["source"]=="a" and row["relation"] in allowed]
    candidates.sort(key=lambda pair:(pair[1]["target"],pair[1]["relation"],
                                    pair[1]["source"],pair[1]["target"],pair[0]))
    stopped=limit is not None and len(candidates)>limit
    selected=[row for _,row in (candidates if limit is None else candidates[:limit])]
    found=sorted({row["target"] for row in selected if row["target"]!="a"})
    expected_evidence={"edge:"+hashlib.sha256(p7_1e_3_wire(row)).hexdigest()[:24]:row
                       for row in selected}
    return dict(discovered=found,examined=len(selected),truncated=stopped,
                stop_reason="max_traversal_steps" if stopped else None,
                status="incomplete" if stopped else ("completed" if found else "no_match"),
                evidence=expected_evidence)


def p7_1e_7_assert_result(result,oracle):
    assert list(result.discovered_entities)==oracle["discovered"]
    assert result.status.value==oracle["status"]
    assert result.metadata["examined_edges"]==oracle["examined"]
    assert result.metadata["truncated"] is oracle["truncated"]
    assert result.metadata["stop_reason"]==oracle["stop_reason"]
    assert [r.evidence_id for r in result.evidence]==sorted(oracle["evidence"])
    for record in result.evidence:
        row=oracle["evidence"][record.evidence_id]
        assert (record.subject_id,record.object_id,record.predicate)==(
            row["source"],row["target"],row["relation"])
        assert p7_1e_3_wire(record.provenance)==p7_1e_3_wire({
            "edge_attributes":row["attributes"],"edge_metadata":row["metadata"]})


def p7_1e_7_run(before_rows,after_rows,*,selector=None,limit=None):
    from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
    from audit_engine.semantic_audit.graph.queries import GraphQuery,QueryType
    from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
    from audit_engine.semantic_audit.evolution import SemanticGraphEvolutionService,IncrementalReverificationService
    context=SemanticContext()
    before,after=p7_1e_7_graph(before_rows),p7_1e_7_graph(after_rows)
    constraints={"direction":"outgoing","max_depth":1}
    if selector is not None:
        constraints["relation_types"]=list(selector)
    if limit is not None:
        constraints["max_traversal_steps"]=limit
    query=GraphQuery("p7.1e.7",QueryType.DEPENDENCY,["a"],constraints)
    allowed=("IMPORTS","DEPENDS_ON") if selector is None else tuple(selector)
    before_expected=p7_1e_7_oracle(before_rows,allowed,limit)
    after_expected=p7_1e_7_oracle(after_rows,allowed,limit)
    old=SemanticGraphAnalysisService(before,semantic_context=context).analyze(query)
    fresh=SemanticGraphAnalysisService(after,semantic_context=context).analyze(query)
    p7_1e_7_assert_result(old,before_expected)
    p7_1e_7_assert_result(fresh,after_expected)
    assert old.graph_fingerprint!=fresh.graph_fingerprint and old.analysis_id!=fresh.analysis_id
    original=p7_1e_3_wire(old.to_dict())
    evolution=SemanticGraphEvolutionService().compare(
        before_graph=before,after_graph=after,before_context=context,artifacts=[old])
    planned=IncrementalReverificationService().assess(evolution=evolution,artifacts=[old])
    assert p7_1e_3_wire(old.to_dict())==original
    assert planned.impact_report.before_snapshot_id==evolution.before_snapshot.snapshot_id
    assert planned.impact_report.after_snapshot_id==evolution.after_snapshot.snapshot_id
    assert not planned.impact_report.unresolved_upstream_ids
    return old,fresh,evolution,planned,before_expected,after_expected


def p7_1e_7_impact(old,evolution,planned,*,validity,reason,coarse):
    from audit_engine.semantic_audit.evolution import ArtifactValidity
    got=planned.impact_report.by_id(old.analysis_id)
    assert got is not None and got.validity is ArtifactValidity(validity)
    assert got.reasons==(() if reason is None else (reason,))
    assert len(evolution.invalidation_report.artifacts)==1
    assert evolution.invalidation_report.artifacts[0].validity is ArtifactValidity(coarse)
    tasks=planned.reverification_plan.tasks
    if validity=="current":
        assert not tasks and planned.reverification_plan.is_empty and not got.change_ids
    else:
        assert len(tasks)==1 and tasks[0].artifact_id==old.analysis_id
        assert tasks[0].action.value=="rerun_analysis" and tasks[0].validity is got.validity
        assert tasks[0].change_ids==got.change_ids and got.change_ids
    return {"impact":validity,"reason":reason,"coarse":coarse,"tasks":len(tasks)}


def test_p7_1e_7_duplicate_occurrence_removal_vs_full_recomputation(p13_record_property):
    p7_1e_7_pin_sources()
    ab=p7_1e_7_row("a","b")
    old,fresh,evolution,planned,b,a=p7_1e_7_run([ab,ab],[ab])
    assert (b["examined"],a["examined"])==(2,1) and b["evidence"]==a["evidence"]
    assert old.evidence==fresh.evidence and old.observations==fresh.observations
    delta=evolution.graph_delta
    assert len(delta.removed_edges)==1 and not delta.removed_evidence_ids and not delta.added_edges
    assert delta.removed_edges[0].edge_fingerprint==old.evidence[0].evidence_id
    partial=p7_1e_7_impact(old,evolution,planned,validity="current",reason=None,coarse="recheck_required")
    old,fresh,evolution,planned,b,a=p7_1e_7_run([ab],[])
    assert (b["examined"],a["examined"])==(1,0) and a["status"]=="no_match"
    assert evolution.graph_delta.removed_evidence_ids==(old.evidence[0].evidence_id,)
    full=p7_1e_7_impact(old,evolution,planned,validity="stale",
                         reason="supporting_evidence_removed",coarse="stale")
    p13_record_property("oi10_p7_1e_7_duplicate_removal_rebuild",json.dumps({
        "pins":P7_1E_7_PINS,"partial_removal":partial,"full_removal":full,
        "partial_examined_before_after":[2,1],"partial_evidence_unchanged":True,
        "independent_rebuild_different_despite_current_plan":True,"reuse_executed":False},sort_keys=True))


def test_p7_1e_7_unexamined_frontier_removal_vs_full_recomputation(p13_record_property):
    p7_1e_7_pin_sources()
    ab,ac=p7_1e_7_row("a","b"),p7_1e_7_row("a","c")
    old,fresh,evolution,planned,b,a=p7_1e_7_run([ab,ac],[ab],limit=1)
    assert b["status"]=="incomplete" and a["status"]=="completed"
    assert b["examined"]==a["examined"]==1 and b["evidence"]==a["evidence"]
    assert old.evidence==fresh.evidence and old.observations==fresh.observations
    assert len(evolution.graph_delta.removed_edges)==1
    assert set(evolution.graph_delta.removed_evidence_ids).isdisjoint(r.evidence_id for r in old.evidence)
    assert evolution.graph_delta.removed_edges[0].target_id=="c"
    removed=p7_1e_7_impact(old,evolution,planned,validity="current",reason=None,coarse="recheck_required")
    # Reverse transition: adding the same edge is a relevant frontier change.
    old,fresh,evolution,planned,b,a=p7_1e_7_run([ab],[ab,ac],limit=1)
    assert b["status"]=="completed" and a["status"]=="incomplete"
    added=p7_1e_7_impact(old,evolution,planned,validity="recheck_required",
                        reason="relevant_neighborhood_changed",coarse="recheck_required")
    p13_record_property("oi10_p7_1e_7_unexamined_removal_rebuild",json.dumps({
        "removed":removed,"reverse_addition":added,"removal_status":["incomplete","completed"],
        "same_evidence_and_examination_count":True,"stop_reason_changed":True,
        "independent_rebuild_different_despite_current_plan":True,"reuse_executed":False},sort_keys=True))


def test_p7_1e_7_explicit_empty_selector_and_irrelevant_addition(p13_record_property):
    p7_1e_7_pin_sources()
    ab=p7_1e_7_row("a","b")
    uses=p7_1e_7_row("a","c","USES")
    cells=[]
    for selector,extra,validity,reason,changed,label in (
        (None,uses,"current",None,False,"default_unselected"),
        ([],uses,"recheck_required","relevant_neighborhood_changed",False,"explicit_empty"),
        (None,p7_1e_7_row("a","c"),"recheck_required","relevant_neighborhood_changed",True,"default_selected"),
        (None,p7_1e_7_row("remote","other"),"current",None,False,"remote_selected"),
    ):
        old,fresh,evolution,planned,b,a=p7_1e_7_run([ab],[ab,extra],selector=selector)
        assert old.parameters["relation_types"]==(["IMPORTS","DEPENDS_ON"] if selector is None else [])
        assert (b!=a) is changed
        if selector==[]:
            assert b["status"]==a["status"]=="no_match" and b["examined"]==a["examined"]==0
        impact=p7_1e_7_impact(old,evolution,planned,validity=validity,reason=reason,coarse="recheck_required")
        cells.append({"mode":label,"semantic_oracle_changed":changed,**impact})
    p13_record_property("oi10_p7_1e_7_selector_rebuild",json.dumps({
        "cells":cells,"explicit_empty_overinvalidation":True,
        "no_inference_of_reuse_authority_from_current":True,"reuse_executed":False},sort_keys=True))


# P7.1e.8: original G4 / RI-01 producers and independent RDFLib parser.
# All candidate sources and detached output files are isolated fixtures.
P7_1E_8_PINS = {
    "audit_engine.semantic_audit.graph.rdf_export":"8e8a8f7d0c4895a181259aa335d0454a28082825",
    "audit_engine.semantic_audit.graph.rdf_interoperability":"0d79c7838ee20360a2eccc5a5c2c52c4ce9cb974",
    "audit_engine.semantic_audit.graph.rdflib_query_layer":"d6f172fe730cd79025706b5f2ed7610e082b33fb",
    "audit_engine.semantic_audit.graph.domain_integration":"0d83d6f1fb874e57c63e525721089ac2a1f27c1a",
    "audit_engine.semantic_audit.graph.persistent_domain_state":"fd53ea65201ed5c8e87ffa893378a6ca0c4f837a",
}


def p7_1e_8_pin_sources():
    import importlib
    for name,expected in P7_1E_8_PINS.items():
        raw=Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected


def p7_1e_8_wire(value):
    # Independent canonical manifest wire including GE-02 final LF.
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),
                      allow_nan=False).encode("utf-8")+b"\n"


def p7_1e_8_view(text_value):
    from graph_engine.model.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
    from audit_engine.semantic_audit.graph.domain_integration import GraphDomainView
    graph=SemanticGraph()
    graph.add_node(SemanticNode("a","ScientificConcept",{"name":text_value,"nested":[True,1]},{}))
    graph.add_node(SemanticNode("b","ScientificProposition",{"statement":"fixture"},{}))
    for _ in range(2):
        graph.add_edge(SemanticEdge("a","b","HAS_CONCEPT",{"weight":1},{}))
    graph.add_edge(SemanticEdge("b","b","LOOP"))
    return GraphDomainView(graph,"scientific_knowledge","a"*64)


def p7_1e_8_parse(raw,format_name):
    from rdflib import Graph
    # Return only exact parsed terms or parser exception type, not arbitrary
    # exception messages (which can contain invalid Unicode scalar values).
    try:
        return Graph().parse(data=raw.decode("utf-8"),format=format_name),None
    except Exception as exc:
        return None,type(exc).__name__


def test_p7_1e_8_g4_supplementary_scalar_exact_roundtrip(p13_record_property):
    from urllib.parse import quote
    from rdflib import URIRef,Literal,__version__
    from audit_engine.semantic_audit.graph.rdf_export import export_view,verify_export
    from audit_engine.semantic_audit.graph.rdf_interoperability import (
        verify_rdf_interoperability,RDFInteroperabilityError)
    import pytest
    p7_1e_8_pin_sources()
    cells=[]
    ns="urn:fea:semantic-graph:v1:"
    subject=URIRef(ns+quote("node:a",safe=""))
    predicate=URIRef(ns+quote("property:attributesJson",safe=""))
    for label,value in (("bmp","alpha Δ é"),("supplementary","alpha \U0001F600")):
        view=p7_1e_8_view(value)
        before=p7_1e_8_wire(view.snapshot())
        bundle=export_view(view)
        assert verify_export(view,bundle) is True
        assert bundle["manifest"]["edge_occurrence_count"]==3
        assert hashlib.sha256(bundle["ntriples"]).hexdigest()==bundle["manifest"]["ntriples_sha256"]
        assert hashlib.sha256(bundle["turtle"]).hexdigest()==bundle["manifest"]["turtle_sha256"]
        if label=="supplementary":
            assert b"\\ud83d\\ude00" in bundle["ntriples"]
        expected=json.dumps({"name":value,"nested":[True,1]},ensure_ascii=False,
                            sort_keys=True,separators=(",",":"))
        parsed=[]
        cell={"case":label,"canonical_export_regeneration":True}
        for member,fmt in (("ntriples","nt"),("turtle","turtle")):
            g,error=p7_1e_8_parse(bundle[member],fmt)
            terms=[] if g is None else list(g.objects(subject,predicate))
            exact=len(terms)==1 and isinstance(terms[0],Literal) and str(terms[0])==expected
            parsed.append(g)
            cell[fmt]={"parser_error":error,"exact_original_scalar":exact}
        agree=all(g is not None for g in parsed) and set(parsed[0])==set(parsed[1])
        exact=agree and all(cell[fmt]["exact_original_scalar"] for fmt in ("nt","turtle"))
        if label=="bmp":
            assert exact
        # The independent term check determines the expected full verifier
        # outcome; a future parser that truly preserves the scalar is not a
        # failure of this test. Any acceptance of altered source terms is.
        if exact:
            report=verify_rdf_interoperability(view,bundle)
            assert report["node_count"]==2 and report["edge_occurrence_count"]==3
            assert report["independent_rdf_parser_equivalence"] is True
            assert report["attributed_multigraph_structure_preserved"] is True
            assert report["scientific_truth_established"] is False
            assert report["automatic_approval_permitted"] is False
            cell["full_verifier"]="exact_roundtrip"
        else:
            assert label=="supplementary"
            with pytest.raises(RDFInteroperabilityError) as caught:
                verify_rdf_interoperability(view,bundle)
            reason=str(caught.value)
            assert reason in ("An RDF serialization cannot be parsed",
                              "RDF representations have different triple sets",
                              "Invalid canonical JSON metadata",
                              "RDF inverse projection differs from verified graph structure")
            cell["full_verifier"]=reason
        cell["parsed_graphs_agree"]=agree
        assert p7_1e_8_wire(view.snapshot())==before
        cells.append(cell)
    p13_record_property("oi10_p7_1e_8_g4_unicode_roundtrip",json.dumps({
        "pins":P7_1E_8_PINS,"rdflib_version":__version__,"cells":cells,
        "source_unchanged":True,"authority_claims":False},sort_keys=True))


def p7_1e_8_candidate(repo,name):
    ident="00000000-0000-0000-0000-000000000001"
    data={"concepts":{ident:{"concept_id":ident,"name":name,"type":"concept",
                           "source_ids":[],"parent_concept_ids":[]}},
          "propositions":{},"relationships":{}}
    repo.mkdir()
    raw=p7_1e_8_wire(data)
    path=repo/"candidate.json"
    path.write_bytes(raw)
    return path,raw


def test_p7_1e_8_ri01_actual_multiline_publication(tmp_path,p13_record_property):
    from rdflib import Dataset
    from audit_engine.semantic_audit.graph import rdflib_query_layer as ri
    import pytest
    p7_1e_8_pin_sources()
    cells=[]
    args=dict(mode="candidate",knowledge_graph="candidate.json",query_id="nodes_by_field",
              argument="name",limit=10)
    for label,value in (("single_line","alpha Δ"),("multiline","alpha Δ\nbeta")):
        repo=tmp_path/("source-"+label)
        path,source=p7_1e_8_candidate(repo,value)
        view,state=ri.resolve_view(repo,mode="candidate",knowledge_graph="candidate.json")
        assert state is None
        before=p7_1e_8_wire(view.snapshot())
        # All original producers invoked, including real G4 export and verifier.
        derived=ri.build_verified_dataset(view)
        results=derived.query("nodes_by_field","name",10)
        assert len(results)==1 and results[0]["value"]["value"]==value
        report,raw=ri.build_report(repo,**args)
        assert results==report["results"] and raw==derived.nquads
        assert hashlib.sha256(raw).hexdigest()==report["dataset_nquads_sha256"]
        assert report["scientific_truth_established"] is False
        assert report["automatic_approval_permitted"] is False
        assert report["authoritative_mutation_permitted"] is False
        output=tmp_path/("detached-"+label)
        ri.write_report(output,repo,report,raw)
        assert (output/"rdf-dataset.nq").read_bytes()==raw
        assert (output/"rdf-query-report.json").read_bytes()==p7_1e_8_wire(report)
        independent=Dataset(default_union=False)
        error=None
        try:
            independent.parse(data=raw.decode("utf-8"),format="nquads")
        except Exception as exc:
            error=type(exc).__name__
        if label=="single_line":
            assert error is None
        if error is None:
            # Stronger independent oracle than the original verifier's count.
            assert set(independent.quads((None,None,None,None)))==set(derived.dataset.quads((None,None,None,None)))
            assert ri.verify_report(output,repo,**args)==report
            result="exact_quad_roundtrip"
        else:
            assert label=="multiline"
            assert b'"""' in raw and value.encode("utf-8") in raw
            with pytest.raises(ri.RDFQueryLayerError,match="^Detached N-Quads cannot be parsed$"):
                ri.verify_report(output,repo,**args)
            result="published_bytes_exact_but_parser_refused"
        assert path.read_bytes()==source and p7_1e_8_wire(view.snapshot())==before
        cells.append({"case":label,"query_value_exact":True,"report_and_bytes_written":True,
                      "nquads_parser_error":error,"full_readback":result,
                      "source_unchanged":True})
    p13_record_property("oi10_p7_1e_8_ri01_multiline_publication",json.dumps({
        "actual_source_resolution_and_g4_consumer":True,"cells":cells,
        "authority_claims":False},sort_keys=True))


def test_p7_1e_8_g4_equivalent_lexical_variants_not_canonical(p13_record_property):
    from copy import deepcopy
    from audit_engine.semantic_audit.graph.rdf_export import export_view,verify_export,RDFExportError
    from audit_engine.semantic_audit.graph.rdf_interoperability import verify_rdf_interoperability,RDFInteroperabilityError
    import pytest
    p7_1e_8_pin_sources()
    view=p7_1e_8_view("lexical control")
    original=export_view(view)
    report=verify_rdf_interoperability(view,original)
    assert report["edge_occurrence_count"]==3
    before=p7_1e_8_wire(view.snapshot())
    baseline,_=p7_1e_8_parse(original["ntriples"],"nt")
    assert baseline is not None
    cells=[]
    xsd=b"http://www.w3.org/2001/XMLSchema#"
    for label,old,new in (
        ("boolean_zero",b'"false"^^<'+xsd+b"boolean>",b'"0"^^<'+xsd+b"boolean>"),
        ("integer_leading_zero",b'"0"^^<'+xsd+b"nonNegativeInteger>",b'"00"^^<'+xsd+b"nonNegativeInteger>"),
    ):
        changed=deepcopy(original)
        for key in ("ntriples","turtle"):
            assert old in changed[key]
            changed[key]=changed[key].replace(old,new,1)
        with pytest.raises(RDFInteroperabilityError,match="^RDF file digest mismatch$"):
            verify_rdf_interoperability(view,changed)
        manifest=changed["manifest"]
        for key in ("ntriples","turtle"):
            manifest[key+"_sha256"]=hashlib.sha256(changed[key]).hexdigest()
        manifest.pop("manifest_sha256")
        manifest["manifest_sha256"]=hashlib.sha256(p7_1e_8_wire(manifest)).hexdigest()
        assert manifest["manifest_sha256"]!=original["manifest"]["manifest_sha256"]
        nt,nt_err=p7_1e_8_parse(changed["ntriples"],"nt")
        ttl,ttl_err=p7_1e_8_parse(changed["turtle"],"turtle")
        assert nt_err is None and ttl_err is None
        equivalent=set(nt)==set(ttl)==set(baseline)
        assert equivalent  # RDFLib's current normalization hypothesis.
        with pytest.raises(RDFExportError,match="^RDF export ntriples differs from independently projected graph$"):
            verify_export(view,changed)
        with pytest.raises(RDFInteroperabilityError,match="^Unrecognized RDF triples or source provenance mismatch$"):
            verify_rdf_interoperability(view,changed)
        assert verify_rdf_interoperability(view,original)==report
        assert p7_1e_8_wire(view.snapshot())==before
        cells.append({"variant":label,"parsed_terms_equivalent":equivalent,
                      "stale_digest_refused":True,"resealed_noncanonical_refused":True})
    p13_record_property("oi10_p7_1e_8_g4_lexical_canonicality",json.dumps({
        "cells":cells,"original_source_unchanged":True,"authority_claims":False},sort_keys=True))

# P7.1e.9: deterministic schedule hooks, original GE-02/AE32C publishers.
P7_1E_9_PINS = {
    "audit_engine.semantic_audit.graph.persistent_domain_state":"fd53ea65201ed5c8e87ffa893378a6ca0c4f837a",
    "audit_engine.semantic_audit.graph.domain_integration":"0d83d6f1fb874e57c63e525721089ac2a1f27c1a",
    "audit_engine.semantic_audit.ae32c.publication":"1dfcd59e64e91758af53aa435e6ce3607b0af030",
    "graph_engine.model.semantic_graph":"b174b838bec42b8a34f721afc0b52ee8824dd975",
}


def p7_1e_9_pin_sources():
    import importlib
    for name,expected in P7_1E_9_PINS.items():
        raw=Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected


def p7_1e_9_read_head(root):
    # Independent byte, content address and HEAD checksum oracle; do not
    # infer semantic validity from successful hashes.
    head_raw=(root/"HEAD.json").read_bytes()
    head=json.loads(head_raw)
    assert head_raw==p7_1e_8_wire(head)
    assert hashlib.sha256(p7_1e_8_wire({k:v for k,v in head.items() if k!="head_sha256"})).hexdigest()==head["head_sha256"]
    receipt_raw=(root/"commits"/(head["receipt_sha256"]+".json")).read_bytes()
    assert hashlib.sha256(receipt_raw).hexdigest()==head["receipt_sha256"]
    receipt=json.loads(receipt_raw)
    snap_raw=(root/"objects"/(receipt["snapshot_object_sha256"]+".json")).read_bytes()
    assert hashlib.sha256(snap_raw).hexdigest()==receipt["snapshot_object_sha256"]
    snap=json.loads(snap_raw)
    assert snap_raw==p7_1e_8_wire(snap)
    calculated=hashlib.sha256(p7_1e_8_wire({k:v for k,v in snap.items() if k!="snapshot_sha256"})[:-1]).hexdigest()
    assert snap["authoritative_mutation_permitted"] is False
    assert snap["scientific_truth_established"] is False
    return head,receipt,snap,calculated


def test_p7_1e_9_ge02_mutation_between_validation_and_lock(tmp_path,monkeypatch,p13_record_property):
    from contextlib import contextmanager
    from audit_engine.semantic_audit.graph import persistent_domain_state as ge
    import pytest
    p7_1e_9_pin_sources()
    cells=[]
    for mutate in (False,True):
        root=tmp_path/("changed" if mutate else "clean")
        store=ge.PersistentDomainGraphStore(root)
        view=p7_1e_8_view("before")
        captured=json.loads(p7_1e_8_wire(view.snapshot()))
        original=store._lock
        hits=[]
        @contextmanager
        def scheduled():
            with original():
                hits.append("acquired_after_snapshot_validation")
                if mutate:
                    view.graph.get_node("a").attributes["name"]="after"
                yield
        with monkeypatch.context() as patch:
            patch.setattr(store,"_lock",scheduled)
            if mutate:
                with pytest.raises(ge.GraphStoreError,match="^Persisted graph failed independent structural reconstruction$"):
                    store.publish(view,expected_head=None)
            else:
                result=store.publish(view,expected_head=None)
                assert result["generation"]==1 and result["changed"] is True
        assert hits==["acquired_after_snapshot_validation"]
        assert not (root/".publication.lock").exists()
        head,receipt,snap,computed=p7_1e_9_read_head(root)
        assert receipt["generation"]==1 and receipt["parent_receipt_sha256"] is None
        assert receipt["transition_object_sha256"] is None
        assert snap["snapshot_sha256"]==captured["snapshot_sha256"]
        if mutate:
            assert snap["graph"]["nodes"][0]["attributes"]["name"]=="after"
            assert snap["graph_fingerprint"]==captured["graph_fingerprint"]
            assert receipt["graph_fingerprint"]==view.fingerprint!=captured["graph_fingerprint"]
            assert computed!=snap["snapshot_sha256"]
            with pytest.raises(ge.GraphStoreError,match="^Persisted graph failed independent structural reconstruction$"):
                store.current_view()
            status="head_advanced_but_readback_refused"
        else:
            assert snap==captured and computed==snap["snapshot_sha256"]
            assert store.current_view().snapshot()==captured and store.verify()["head"]==head["receipt_sha256"]
            status="verified"
        cells.append({"mutated":mutate,"schedule":hits,"head_present":True,
                      "content_addresses_valid":True,"snapshot_digest_valid":computed==snap["snapshot_sha256"],
                      "readback":status,"lock_released":True})
    p13_record_property("oi10_p7_1e_9_ge02_capture_lock_mutation",json.dumps({
        "pins":P7_1E_9_PINS,"cells":cells,"protected_action":False},sort_keys=True))


def test_p7_1e_9_ge02_precommit_postcommit_response_loss(tmp_path,monkeypatch,p13_record_property):
    from audit_engine.semantic_audit.graph import persistent_domain_state as ge
    import pytest
    p7_1e_9_pin_sources()
    cells=[]
    for after in (False,True):
        root=tmp_path/("after" if after else "before")
        store=ge.PersistentDomainGraphStore(root)
        initial=store.publish(p7_1e_8_view("first"),expected_head=None)
        old_head=(root/"HEAD.json").read_bytes()
        candidate=p7_1e_8_view("second")
        expected=json.loads(p7_1e_8_wire(candidate.snapshot()))
        original=ge._replace_head
        hits=[]
        def fault(path,raw):
            hits.append("before")
            if after:
                original(path,raw)
                hits.append("after")
            raise OSError("fixture response interruption")
        with monkeypatch.context() as patch:
            patch.setattr(ge,"_replace_head",fault)
            with pytest.raises(OSError,match="^fixture response interruption$"):
                store.publish(candidate,expected_head=initial["head"])
        assert hits==(["before","after"] if after else ["before"])
        assert not (root/".publication.lock").exists()
        assert not list(root.glob(".head-*.tmp"))
        assert len(list((root/"commits").glob("*.json")))==2
        assert len(list((root/"objects").glob("*.json")))==2
        assert len(list((root/"transitions").glob("*.json")))==1
        state=store.verify()
        assert state["generation"]==(2 if after else 1)
        assert ((root/"HEAD.json").read_bytes()!=old_head) is after
        if after:
            assert store.current_view().snapshot()==expected
            with pytest.raises(ge.GraphStoreError,match="^Stale graph-state expected HEAD$"):
                store.publish(candidate,expected_head=initial["head"])
            retry=store.publish(candidate,expected_head=state["head"])
            assert retry["changed"] is False
        else:
            assert state["head"]==initial["head"]
            retry=store.publish(candidate,expected_head=initial["head"])
            assert retry["changed"] is True
        head,receipt,snap,computed=p7_1e_9_read_head(root)
        assert receipt["generation"]==2 and receipt["parent_receipt_sha256"]==initial["head"]
        assert computed==snap["snapshot_sha256"] and snap==expected
        assert store.verify()["commits_verified"]==2
        assert len(list((root/"commits").glob("*.json")))==2
        cells.append({"fault":"post_replace" if after else "pre_replace","schedule":hits,
                      "generation_after_fault":state["generation"],"reachable_after_fault":state["commits_verified"],
                      "retry_changed":retry["changed"],"verified_generation":2,"lock_released":True})
    p13_record_property("oi10_p7_1e_9_ge02_commit_boundary",json.dumps({
        "cells":cells,"actual_head_and_cas":True,"protected_action":False},sort_keys=True))


def test_p7_1e_9_ae32c_validated_record_mutation(tmp_path,monkeypatch,p13_record_property):
    from contextlib import contextmanager
    from audit_engine.semantic_audit.ae32c import publication as pub
    import pytest
    p7_1e_9_pin_sources()
    cells=[]
    for mutate in (False,True):
        path=tmp_path/("changed.json" if mutate else "clean.json")
        record=pub.build_run_record(repository="fixture",source_revision="rev",source_snapshot_id="src",
            graph_snapshot_id="graph-before",rule_registry_sha256="rules",finding_ledger_sha256="findings",
            configuration_sha256="config",workflow_run_id=1,run_number=1,run_attempt=1,outcome="SUCCEEDED")
        original_record=json.loads(p7_1e_8_wire(record))
        original=pub._lock
        hits=[]
        @contextmanager
        def scheduled(lockpath):
            with original(lockpath):
                hits.append("acquired_after_record_validation")
                if mutate:
                    record["graph_snapshot_id"]="graph-after"
                yield
        with monkeypatch.context() as patch:
            patch.setattr(pub,"_lock",scheduled)
            result=pub.publish_result(path,record,authorized_source_revision="rev")
        assert hits==["acquired_after_record_validation"] and result["decision"]=="PUBLISHED"
        assert not path.with_name(path.name+".lock").exists()
        raw=path.read_bytes()
        state=json.loads(raw)
        assert raw==p7_1e_8_wire(state)
        assert hashlib.sha256(p7_1e_8_wire({k:v for k,v in state.items() if k!="state_sha256"})).hexdigest()==state["state_sha256"]==result["state_sha256"]
        current=state["current"]
        assert current==state["history"][0]["record"] and len(state["history"])==1
        assert current["record_sha256"]==original_record["record_sha256"]==result["current_record_sha256"]
        exact=hashlib.sha256(p7_1e_8_wire({k:v for k,v in current.items() if k!="record_sha256"})).hexdigest()==current["record_sha256"]
        assert exact is (not mutate)
        if mutate:
            assert current["graph_snapshot_id"]=="graph-after"
            with pytest.raises(pub.PublicationError,match="^run_record_integrity_invalid$"):
                pub.verify_run_record(current)
            with pytest.raises(pub.PublicationError,match="^run_record_integrity_invalid$"):
                pub.publish_result(path,original_record,authorized_source_revision="rev")
            assert path.read_bytes()==raw
        else:
            assert current==original_record
            pub.verify_run_record(current)
            repeat=pub.publish_result(path,original_record,authorized_source_revision="rev")
            assert repeat["decision"]=="REJECTED" and repeat["reason"]=="generation_not_strictly_monotonic"
        assert not path.with_name(path.name+".lock").exists()
        cells.append({"mutated":mutate,"schedule":hits,"decision":result["decision"],
                      "outer_state_digest_valid":True,"inner_record_digest_valid":exact,
                      "next_publication_refused":mutate,"lock_released":True})
    p13_record_property("oi10_p7_1e_9_ae32c_record_lock_mutation",json.dumps({
        "cells":cells,"actual_local_publication":True,"authorization_input_fixture_only":True,
        "protected_action":False},sort_keys=True))

# P7.1e.10: original JSON source, persistent reconstruction and result consumers.
P7_1E_10_PINS = {
    "audit_engine.semantic_audit.graph.domain_integration":"0d83d6f1fb874e57c63e525721089ac2a1f27c1a",
    "audit_engine.semantic_audit.graph.persistent_domain_state":"fd53ea65201ed5c8e87ffa893378a6ca0c4f837a",
    "audit_engine.semantic_audit.ae32c.publication":"1dfcd59e64e91758af53aa435e6ce3607b0af030",
    "core.knowledge_graph":"427783b0db940812cc2ce4d366af05181734759d",
}


def p7_1e_10_pin_sources():
    import importlib
    for name,expected in P7_1E_10_PINS.items():
        raw=Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected


def p7_1e_10_digest(value):
    return hashlib.sha256(p7_1e_8_wire(value)).hexdigest()


def p7_1e_10_record(pub,**updates):
    args=dict(repository="fixture",source_revision="rev",source_snapshot_id="src",
        graph_snapshot_id="graph",rule_registry_sha256="rules",finding_ledger_sha256="findings",
        configuration_sha256="config",workflow_run_id=1,run_number=1,run_attempt=1,outcome="SUCCEEDED")
    return pub.build_run_record(**{**args,**updates})


def test_p7_1e_10_ge01_ge02_actual_json_source(tmp_path,capsys,p13_record_property):
    from audit_engine.semantic_audit.graph import domain_integration as domain
    from audit_engine.semantic_audit.graph import persistent_domain_state as ge
    import pytest
    p7_1e_10_pin_sources()
    cells=[]
    for label,token,reason in (
        ("finite_typed",b'[true,1,-0.0,0.0,9007199254740993]',None),
        ("nested_duplicate",b'{"x":1,"x":2}',"Invalid JSON input"),
        ("nan",b'NaN',"Invalid JSON input"),
        ("infinity",b'Infinity',"Invalid JSON input"),
        ("overflow",b'1e999',"Domain input must be finite JSON"),
        ("invalid_utf8",b'"\xff"',"Invalid JSON input"),
    ):
        repo=tmp_path/label
        path,baseline=p7_1e_8_candidate(repo,"marker")
        assert baseline.count(b'"marker"')==1
        raw=baseline.replace(b'"marker"',token)
        path.write_bytes(raw)
        output=tmp_path/(label+".json")
        ge01=["--repository",str(repo),"--knowledge-graph",str(path),"--output",str(output)]
        ge02=["--repository",str(repo),"--knowledge-graph","candidate.json",
              "--store",".graph-state/scientific","--expected-head","none"]
        root=repo/".graph-state"/"scientific"
        if reason is None:
            # Numeric payload in the permissive projected field is a structural
            # control, not a claim that a list is a valid scientific name.
            assert domain.main(ge01)==0
            projected=json.loads(output.read_bytes())
            assert ge.main(ge02)==0
            state=json.loads(capsys.readouterr().out)
            store=ge.PersistentDomainGraphStore(root)
            head,receipt,snap,computed=p7_1e_9_read_head(root)
            assert computed==snap["snapshot_sha256"]
            assert projected==snap==store.current_view().snapshot()
            expected=json.loads(token)
            attr=snap["graph"]["nodes"][0]["attributes"]["name"]
            assert p7_1e_8_wire(attr)==p7_1e_8_wire(expected)==token+b"\n"
            assert [type(x) for x in attr]==[bool,int,float,float,int]
            assert state["generation"]==1 and receipt["snapshot_object_sha256"]
            assert snap["input_sha256"]==hashlib.sha256(p7_1e_8_wire(json.loads(raw))[:-1]).hexdigest()
            disposition="exact_typed_bytes"
        else:
            with pytest.raises(domain.GraphDomainError) as a:
                domain.main(ge01)
            with pytest.raises(domain.GraphDomainError) as b:
                ge.main(ge02)
            assert str(a.value)==str(b.value)==reason
            assert not output.exists() and not root.exists()
            disposition=reason
        assert path.read_bytes()==raw
        cells.append({"case":label,"disposition":disposition,"source_unchanged":True,
                      "published":reason is None})
    p13_record_property("oi10_p7_1e_10_ge_json_source",json.dumps({
        "pins":P7_1E_10_PINS,"cells":cells,"protected_action":False},sort_keys=True))


def p7_1e_10_write_object(root,kind,raw):
    digest=hashlib.sha256(raw).hexdigest()
    (root/kind/(digest+".json")).write_bytes(raw)
    return digest


def test_p7_1e_10_ge02_resealed_json_reconstruction(tmp_path,p13_record_property):
    from audit_engine.semantic_audit.graph import persistent_domain_state as ge
    import pytest
    p7_1e_10_pin_sources()
    cells=[]
    for label,reason in (
        ("canonical",None),
        ("duplicate_key","Corrupted graph-state JSON"),
        ("noncanonical_whitespace","Content-addressed object is corrupted"),
        ("numeric_authority_flag","Graph-state snapshot claims forbidden authority"),
        ("boolean_generation","Nonmonotone graph history"),
    ):
        root=tmp_path/label
        store=ge.PersistentDomainGraphStore(root)
        state=store.publish(p7_1e_8_view("reconstruction"),expected_head=None)
        head,receipt,snap,computed=p7_1e_9_read_head(root)
        assert computed==snap["snapshot_sha256"]
        prior_head=(root/"HEAD.json").read_bytes()
        raw=p7_1e_8_wire(snap)
        if label=="duplicate_key":
            # Same last-wins value and separate byte identity.
            raw=b'{"schema_version":"ignored",'+raw[1:]
            assert json.loads(raw)==snap
        elif label=="noncanonical_whitespace":
            raw=b" "+raw
            assert json.loads(raw)==snap
        elif label=="numeric_authority_flag":
            snap["authoritative_mutation_permitted"]=0
            snap.pop("snapshot_sha256")
            snap["snapshot_sha256"]=hashlib.sha256(p7_1e_8_wire(snap)[:-1]).hexdigest()
            raw=p7_1e_8_wire(snap)
            assert type(json.loads(raw)["authoritative_mutation_permitted"]) is int
        elif label=="boolean_generation":
            receipt["generation"]=True
        receipt["snapshot_object_sha256"]=p7_1e_10_write_object(root,"objects",raw)
        receipt_raw=p7_1e_8_wire(receipt)
        head["receipt_sha256"]=p7_1e_10_write_object(root,"commits",receipt_raw)
        head.pop("head_sha256")
        head["head_sha256"]=p7_1e_10_digest(head)
        head_raw=p7_1e_8_wire(head)
        (root/"HEAD.json").write_bytes(head_raw)
        assert hashlib.sha256(raw).hexdigest()==receipt["snapshot_object_sha256"]
        assert hashlib.sha256(receipt_raw).hexdigest()==head["receipt_sha256"]
        assert p7_1e_10_digest({k:v for k,v in head.items() if k!="head_sha256"})==head["head_sha256"]
        if reason is None:
            assert head_raw==prior_head
            assert store.verify()=={k:v for k,v in state.items() if k not in ("changed","transition")}
            assert store.current_view().snapshot()==snap
        else:
            assert head_raw!=prior_head
            with pytest.raises(ge.GraphStoreError) as a:
                store.verify()
            with pytest.raises(ge.GraphStoreError) as b:
                store.current_view()
            assert str(a.value)==str(b.value)==reason
        assert (root/"HEAD.json").read_bytes()==head_raw
        cells.append({"case":label,"all_content_addresses_resealed":True,
                      "readback":reason or "verified","no_readback_write":True})
    p13_record_property("oi10_p7_1e_10_ge_resealed_reconstruction",json.dumps({
        "cells":cells,"protected_action":False},sort_keys=True))


def test_p7_1e_10_ae32c_json_type_and_duplicate_reconstruction(tmp_path,p13_record_property):
    from audit_engine.semantic_audit.ae32c import publication as pub
    import pytest
    p7_1e_10_pin_sources()
    cells=[]
    with pytest.raises(pub.PublicationError,match="^run_record_field_missing$"):
        p7_1e_10_record(pub,graph_snapshot_id=0)
    for label,changes,reason in (
        ("integer_generation",{},None),
        ("boolean_generation",{"generation":[True,1]},None),
        ("float_generation",{"generation":[1.0,1]},"run_generation_invalid"),
        ("zero_generation",{"generation":[0,1]},"run_generation_invalid"),
        ("numeric_snapshot",{"graph_snapshot_id":0},None),
    ):
        path=tmp_path/(label+".json")
        record=p7_1e_10_record(pub)
        record.update(changes)
        if changes:
            with pytest.raises(pub.PublicationError,match="^run_record_integrity_invalid$"):
                pub.publish_result(path,record,authorized_source_revision="rev")
            assert not path.exists()
            record.pop("record_sha256")
            record["record_sha256"]=p7_1e_10_digest(record)
        if reason:
            with pytest.raises(pub.PublicationError) as caught:
                pub.publish_result(path,record,authorized_source_revision="rev")
            assert str(caught.value)==reason and not path.exists()
        else:
            result=pub.publish_result(path,record,authorized_source_revision="rev")
            assert result["decision"]=="PUBLISHED"
            state=json.loads(path.read_bytes())
            assert p7_1e_8_wire(state["current"])==p7_1e_8_wire(record)
            assert state["current"]["record_sha256"]==p7_1e_10_digest({k:v for k,v in record.items() if k!="record_sha256"})
            assert state["state_sha256"]==p7_1e_10_digest({k:v for k,v in state.items() if k!="state_sha256"})
            next_record=p7_1e_10_record(pub,workflow_run_id=2,run_number=2)
            result=pub.publish_result(path,next_record,authorized_source_revision="rev")
            assert result["decision"]=="PUBLISHED" and result["history_count"]==2
        cells.append({"case":label,"result":reason or "published_and_next_generation_accepted",
                      "generation_type":type(record["generation"][0]).__name__,
                      "snapshot_type":type(record["graph_snapshot_id"]).__name__})
    # Contrast exact canonical GE-02 reconstruction with AE32C last-wins JSON:
    # actual persisted bytes differ but their parsed state and digest agree.
    path=tmp_path/"duplicate-state.json"
    first=p7_1e_10_record(pub)
    pub.publish_result(path,first,authorized_source_revision="rev")
    raw=path.read_bytes()
    duplicate=b'{"repository":"discarded",'+raw[1:]
    assert raw!=duplicate and json.loads(raw)==json.loads(duplicate)
    path.write_bytes(duplicate)
    second=p7_1e_10_record(pub,workflow_run_id=2,run_number=2)
    result=pub.publish_result(path,second,authorized_source_revision="rev")
    assert result["decision"]=="PUBLISHED" and result["history_count"]==2
    state=json.loads(path.read_bytes())
    assert path.read_bytes()==p7_1e_8_wire(state)
    assert state["history"][0]["record"]==first and state["current"]==second
    assert b"discarded" not in path.read_bytes()
    p13_record_property("oi10_p7_1e_10_ae32c_json_reconstruction",json.dumps({
        "cells":cells,"duplicate_state_key_last_wins_and_republished":True,
        "builder_refused_numeric_snapshot":True,"protected_action":False},sort_keys=True))

# P7.1e.11 — actual lazy backend and controlled process execution boundaries.
P7_1E_11_PINS = {
    "audit_engine.semantic_audit.graph.backend.backend_factory":"abd1e28e6d09a44258a59cc871ce27e47e93d94a",
    "audit_engine.semantic_audit.graph.backend.backend_pipeline":"b64e86d025e0a8674947bc39b183b6704e2b9f9f",
    "audit_engine.semantic_audit.graph.backend.capability_registry":"0e6bf5f15bee71ed14eddd54dd41838e7466681f",
    "audit_engine.semantic_audit.graph.backend.backend_selector":"87ea5b9c8b1c1eb9a1667c96cb53c232d5e6760c",
    "audit_engine.semantic_audit.graph.backend.execution_context":"9d8b43e9c7ae0775383f0e29f4846bb9bbfc3d19",
    "audit_engine.semantic_audit.graph.backend.execution_result":"30e689aa97006089ac0e085a9dc9a6283146373f",
    "audit_engine.semantic_audit.graph.backend.networkx_adapter":"3b770bc3fb54820cd4190114e0fc8eab39003f93",
    "audit_engine.semantic_audit.high_assurance.external_process":"d9e11021d5ec72892deda05c38ef3f3f45404c3c",
}


def p7_1e_11_pin_sources():
    import importlib
    for name,expected in P7_1E_11_PINS.items():
        raw=Path(importlib.import_module(name).__file__).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected


def p7_1e_11_pipeline():
    from audit_engine.semantic_audit.graph.backend.backend_factory import BackendFactory
    from audit_engine.semantic_audit.graph.backend.backend_pipeline import BackendPipeline
    from audit_engine.semantic_audit.graph.backend.backend_selector import BackendSelectionPolicy
    from audit_engine.semantic_audit.graph.backend.capability_registry import create_default_registry
    from audit_engine.semantic_audit.graph.backend.execution_context import BackendExecutionContext
    registry=create_default_registry()
    context=BackendExecutionContext(p7_1e_8_view("dynamic").graph,task_type="fixture")
    return registry,BackendPipeline(BackendSelectionPolicy(registry),BackendFactory()),context


def test_p7_1e_11_actual_backend_selection_and_native_invocation(monkeypatch,p13_record_property):
    import pytest
    import networkx as nx
    from audit_engine.semantic_audit.graph.backend.networkx_adapter import NetworkXAdapter
    p7_1e_11_pin_sources()
    registry,pipeline,context=p7_1e_11_pipeline()
    before=p7_1e_8_wire(context.graph.to_dict())
    calls=[]
    actual=pipeline.factory.create
    def observe(name,ctx):
        assert ctx is context
        adapter=actual(name,ctx)
        calls.append((name,adapter))
        return adapter
    with monkeypatch.context() as patch:
        patch.setattr(pipeline.factory,"create",observe)
        with pytest.raises(ValueError,match="unavailable or does not satisfy"):
            pipeline.execute({"multiedges":False},context,preferred_backend="networkx")
        with pytest.raises(ValueError,match="unavailable or does not satisfy"):
            pipeline.execute({},context,preferred_backend="fixture-unknown")
        assert not calls
        result=pipeline.execute({"multiedges":True,"metadata":True},context,preferred_backend="networkx")
    assert len(calls)==1 and calls[0]==("networkx",result.output)
    adapter=result.output
    assert type(adapter) is NetworkXAdapter and type(adapter.backend_graph()) is nx.MultiDiGraph
    assert adapter.semantic_graph is context.graph
    assert result.summary()=={"backend":"networkx","metadata":{"task_type":"fixture"},
                             "provenance_count":1,"transformation_count":1,"lossless":True}
    assert adapter.backend_graph().number_of_edges()==3
    assert adapter.backend_graph().number_of_edges("a","b")==2
    assert adapter.backend_graph().number_of_edges("b","b")==1
    assert adapter.neighbors("a")==["b"]
    observed=list(adapter.iter_adjacent_edge_occurrences("b","both"))
    assert [r.occurrence_id for r in observed]==[0,1,2]
    assert [(r.source_id,r.target_id,r.relation_type) for r in observed]==[
        (e.source_id,e.target_id,e.relation_type) for e in context.graph.edges]
    assert [p7_1e_8_wire(r.attributes) for r in observed]==[p7_1e_8_wire(e.attributes) for e in context.graph.edges]
    state=registry.describe()["networkx"]["acceptance_state"]
    assert state["production_approval"] is False and state["native_adjacency_conformance"]=="not_run"
    assert p7_1e_8_wire(context.graph.to_dict())==before
    p13_record_property("oi10_p7_1e_11_dynamic_backend_native",json.dumps({
        "pins":P7_1E_11_PINS,"rejected_before_factory":2,"actual_create_count":1,
        "backend":"networkx","version":nx.__version__,"native_occurrence_ids":[r.occurrence_id for r in observed],
        "source_unchanged":True,"production_approval":False},sort_keys=True))


def test_p7_1e_11_pipeline_exception_cleanup_and_cause(monkeypatch,p13_record_property):
    import pytest
    from audit_engine.semantic_audit.graph.backend.networkx_adapter import NetworkXAdapter
    p7_1e_11_pin_sources()
    cells=[]
    for cleanup_fails in (False,True):
        _,pipeline,context=p7_1e_11_pipeline()
        saved=pipeline.factory.create
        calls=[]
        adapters=[]
        primary=RuntimeError("fixture loss report failed")
        secondary=OSError("fixture cleanup failed")
        def observe(name,ctx):
            adapter=saved(name,ctx)
            adapters.append(adapter)
            return adapter
        def fail_loss(self):
            assert self is adapters[0] and self.backend_graph().number_of_edges()==3
            calls.append("loss_report")
            raise primary
        def close(self):
            assert self is adapters[0]
            calls.append("close")
            if cleanup_fails:
                raise secondary
        original=NetworkXAdapter.loss_report
        original_close=getattr(NetworkXAdapter,"close",None)
        before=p7_1e_8_wire(context.graph.to_dict())
        with monkeypatch.context() as patch:
            patch.setattr(pipeline.factory,"create",observe)
            patch.setattr(NetworkXAdapter,"loss_report",fail_loss)
            # NetworkX has no external resource to close: this is a synthetic
            # cleanup seam on a real factory-produced adapter, not worker teardown.
            patch.setattr(NetworkXAdapter,"close",close,raising=False)
            with pytest.raises((RuntimeError,OSError)) as caught:
                pipeline.execute({"metadata":True},context,preferred_backend="networkx")
            assert caught.value is (secondary if cleanup_fails else primary)
            if cleanup_fails:
                assert caught.value.__context__ is primary
        assert calls==["loss_report","close"] and len(adapters)==1
        assert NetworkXAdapter.loss_report is original and getattr(NetworkXAdapter,"close",None) is original_close
        assert p7_1e_8_wire(context.graph.to_dict())==before
        clean=pipeline.execute({"metadata":True},context,preferred_backend="networkx")
        assert clean.output.backend_graph().number_of_edges()==3
        cells.append({"cleanup_fails":cleanup_fails,"calls":calls,"primary_is_top_level":not cleanup_fails,
                      "primary_retained_as_context":cleanup_fails,"binding_restored":True,"clean_replay":True})
    p13_record_property("oi10_p7_1e_11_pipeline_cleanup",json.dumps({
        "cells":cells,"actual_factory":True,"synthetic_cleanup_hook":True,"live_worker":False},sort_keys=True))


P7_1E_11_CHILD = r"""
import json,os,sys,time
from pathlib import Path
mode,marker=sys.argv[1:]
request=json.loads(sys.stdin.buffer.read())
Path(marker).write_text(json.dumps({"cwd":os.getcwd(),"home":os.environ["HOME"],
    "tmp":os.environ["TMPDIR"],"pid":os.getpid(),"request":request},sort_keys=True),encoding="utf-8")
protocol=request["transport_protocol"]
if mode=="timeout":
    time.sleep(5)
elif mode=="oversize":
    sys.stderr.buffer.write(b"x"*8192);sys.stderr.flush()
elif mode=="nonzero":
    sys.exit(7)
elif mode=="malformed":
    sys.stdout.write("{}{}")
elif mode=="duplicate":
    sys.stdout.write('{"transport_protocol":"discarded","transport_protocol":'+json.dumps(protocol)+',"payload":{"echo":1}}')
elif mode=="wrong_protocol":
    sys.stdout.write(json.dumps({"transport_protocol":"wrong","payload":{}}))
else:
    sys.stdout.write(json.dumps({"transport_protocol":protocol,"payload":{"echo":request["payload"]}},
                                sort_keys=True,separators=(",",":"),ensure_ascii=False))
    sys.stderr.write("fixture-diagnostic")
"""


def p7_1e_11_runner(ep,mode,marker,*,ack=True,wrong_digest=False,small_input=False):
    import sys
    executable=Path(sys.executable).resolve()
    digest=hashlib.sha256(executable.read_bytes()).hexdigest()
    spec=ep.ExternalProcessSpec("fixture-execution","1",str(executable),
        "0"*64 if wrong_digest else digest,("-c",P7_1E_11_CHILD,mode,str(marker)))
    return ep.ControlledJsonSubprocessRunner(spec,
        risk_acknowledgement=ep.ExternalProcessRiskAcknowledgement(ack,ack),
        max_input_bytes=1 if small_input else 65536,
        max_stderr_bytes=1024 if mode=="oversize" else 65536)


def test_p7_1e_11_external_preflight_no_child(tmp_path,monkeypatch,p13_record_property):
    import pytest
    from audit_engine.semantic_audit.high_assurance import external_process as ep
    p7_1e_11_pin_sources()
    calls=[]
    actual=ep.subprocess.Popen
    def observe(*args,**kwargs):
        calls.append("spawn")
        return actual(*args,**kwargs)
    cells=[]
    with monkeypatch.context() as patch:
        patch.setattr(ep.subprocess,"Popen",observe)
        for label,kwargs,reason in (
            ("no_ack",{"ack":False},"external process denied: network isolation is not enforced and was not acknowledged"),
            ("digest_mismatch",{"wrong_digest":True},"registered executable digest mismatch"),
            ("input_limit",{"small_input":True},"external process input exceeds configured byte limit"),
        ):
            marker=tmp_path/label
            runner=p7_1e_11_runner(ep,"success",marker,**kwargs)
            with pytest.raises(ep.ExternalProcessError) as caught:
                runner.run({"fixture":1},timeout_ms=1000)
            assert str(caught.value)==reason and not marker.exists() and not calls
            cells.append({"case":label,"reason":reason,"child_started":False})
    assert ep.subprocess.Popen is actual
    p13_record_property("oi10_p7_1e_11_external_preflight",json.dumps({
        "cells":cells,"binding_restored":True,"protected_action":False},sort_keys=True))


def test_p7_1e_11_external_actual_terminal_and_cleanup(tmp_path,monkeypatch,p13_record_property):
    import pytest
    from audit_engine.semantic_audit.high_assurance import external_process as ep
    p7_1e_11_pin_sources()
    request={"fixture":"alpha Δ","number":1}
    cells=[]
    actual=ep.subprocess.Popen
    for mode,reason in (
        ("success",None),("duplicate",None),
        ("wrong_protocol","external process transport protocol mismatch"),
        ("malformed","external process stdout is not exactly one JSON document"),
        ("nonzero","external process returned non-zero status 7"),
        ("oversize","external process stderr exceeds configured byte limit"),
        ("timeout","external process timeout"),
    ):
        marker=tmp_path/mode
        spawned=[]
        def observe(*args,**kwargs):
            assert kwargs["shell"] is False and kwargs["start_new_session"] is True
            child=actual(*args,**kwargs)
            spawned.append((child,Path(kwargs["cwd"])))
            return child
        runner=p7_1e_11_runner(ep,mode,marker)
        try:
            with monkeypatch.context() as patch:
                patch.setattr(ep.subprocess,"Popen",observe)
                if reason:
                    with pytest.raises(ep.ExternalProcessError) as caught:
                        runner.run(request,timeout_ms=1000)
                    assert str(caught.value)==reason
                else:
                    result=runner.run(request,timeout_ms=1000)
                    expected={"echo":request} if mode=="success" else {"echo":1}
                    assert dict(result.payload)==expected
                    protocol=runner.spec.protocol_version
                    encoded=json.dumps({"transport_protocol":protocol,"payload":request},
                                       ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
                    if mode=="success":
                        response=json.dumps({"transport_protocol":protocol,"payload":expected},
                                            ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
                        stderr=b"fixture-diagnostic"
                    else:
                        response=('{"transport_protocol":"discarded","transport_protocol":'+json.dumps(protocol)+
                                  ',"payload":{"echo":1}}').encode()
                        stderr=b""
                    tr=result.transcript
                    assert tr.input_sha256==hashlib.sha256(encoded).hexdigest()
                    assert tr.stdout_sha256==hashlib.sha256(response).hexdigest() and tr.stdout_bytes==len(response)
                    assert tr.stderr_sha256==hashlib.sha256(stderr).hexdigest() and tr.stderr_bytes==len(stderr)
                    assert tr.return_code==0 and tr.network_isolation_enforced is False and tr.filesystem_isolation_enforced is False
            assert len(spawned)==1
            child,workdir=spawned[0]
            assert child.poll() is not None and not workdir.exists()
            # If a heavily loaded runner times out before executing the marker,
            # retain the observed absence, but never claim reached execution.
            reached=marker.exists()
            if mode!="timeout":
                assert reached
            if reached:
                evidence=json.loads(marker.read_bytes())
                assert evidence["pid"]==child.pid
                assert evidence["cwd"]==evidence["home"]==evidence["tmp"]==str(workdir)
                assert evidence["request"]=={"transport_protocol":runner.spec.protocol_version,"payload":request}
            cells.append({"case":mode,"outcome":reason or "accepted","child_reached_marker":reached,
                          "direct_child_reaped":True,"workdir_removed":True,
                          "duplicate_transport_key_last_wins":mode=="duplicate"})
        finally:
            # Observer retains Popen objects, so explicitly release retained pipe
            # handles. This is not a claim that the original runner closes them.
            for child,_ in spawned:
                if child.poll() is None:
                    child.kill();child.wait(timeout=1)
                for stream in (child.stdout,child.stderr):
                    if stream is not None:
                        stream.close()
        assert ep.subprocess.Popen is actual
    p13_record_property("oi10_p7_1e_11_external_terminal_cleanup",json.dumps({
        "cells":cells,"actual_subprocess":True,"os_sandbox_claim":False,
        "descendant_cleanup_qualified":False,"observer_pipe_cleanup":True,"protected_action":False},sort_keys=True))


# P7.1e.12: distinguish cryptographic receipt, consumer binding and preflight.
P7_1E_12_PINS = {
    "audit_engine/semantic_audit/ae32c/assessment_trust.py": "6e3d430432894a8a170e713d900ecc4efd3c2512",
    "audit_engine/semantic_audit/epistemic/qualification_consumer_gate.py": "4d7f555443ba61bf027ec1368840d66ef1725fc6",
    "tests/semantic_graph/test_ae32c_assessment_trust.py": "bbf8356dcd6edc85968e67682d1361b39780fc27",
    "tests/semantic_graph/test_m7520_qualification_consumer_gate.py": "fa6565bf38da28d6ceec4c13a438276ece644b15",
    "audit_engine/semantic_audit/ae32c/graph_rule_candidate_assessment.py": "ca2a9e1e1079aecdda525215961f84663c5ae48c",
    "tests/semantic_graph/test_ae32c_graph_rule_candidate_assessment.py": "0b0b21688ca9dc3c7c7239b25a446dee84099164",
}


def p7_1e_12_fixtures(monkeypatch):
    import importlib
    root=Path(__file__).resolve().parents[2]
    for path,expected in P7_1E_12_PINS.items():
        raw=(root/path).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected
    monkeypatch.syspath_prepend(str(root/"tests/semantic_graph"))
    return [importlib.import_module(name) for name in (
        "test_ae32c_assessment_trust","test_ae32c_graph_rule_candidate_assessment",
        "test_m7520_qualification_consumer_gate")]


def test_p7_1e_12_authorization_receipt_temporal_boundary(monkeypatch,p13_record_property):
    import base64
    from dataclasses import replace
    import pytest
    from audit_engine.semantic_audit.ae32c.assessment_trust import (
        AssessmentTrustError,verify_signed_assessment_authorization,
        verify_assessment_authorization_capability)
    fixture,_,_=p7_1e_12_fixtures(monkeypatch)
    now=fixture.NOW
    cells=[]
    for label,kwargs in (("expiry",{"not_after":now+2}),("revocation",{"revoked_at":now+2})):
        key,trust,policy,_=fixture._fixtures(**kwargs)
        envelope=fixture._envelope(key,policy)
        key.public_key().verify(base64.b64decode(envelope["signature_ed25519"],validate=True),
            b"AE32C-GRAPH-RULE-ASSESSMENT-V1\0"+p7_1e_8_wire(envelope["assessment"]))
        def verify(at):
            return verify_signed_assessment_authorization(envelope,policy=policy,trust_config=trust,now_epoch=at)
        receipt=verify(now)
        assert verify(now+1).assessment_sha256==receipt.assessment_sha256
        with pytest.raises(AssessmentTrustError,match="^assessment_signer_not_currently_authorized$"):
            verify(now+2)
        def capable(value,at):
            return verify_assessment_authorization_capability(value,now_epoch=at)
        assert capable(receipt,now) and capable(receipt,now+2)
        assert not capable(receipt,now-1) and not capable(replace(receipt),now)
        assert not capable(receipt,min(receipt.policy_expires_at,receipt.trust_configuration_expires_at))
        cells.append({"case":label,"fresh_before":True,"fresh_at_cutoff":False,
            "issued_capability_at_cutoff":True,"copied_capability":False,
            "before_issuance":False,"at_policy_root_expiry":False})
    p13_record_property("oi10_p7_1e_12_receipt_temporal",json.dumps({
        "pins":P7_1E_12_PINS,"cells":cells,"independent_signature_verified":True,
        "downstream_authorization_exercised":False},sort_keys=True))


def test_p7_1e_12_signed_candidate_scope_and_consumer_binding(monkeypatch,p13_record_property):
    import base64
    from dataclasses import replace
    import pytest
    from audit_engine.semantic_audit.ae32c.assessment_trust import verify_signed_assessment_authorization
    from audit_engine.semantic_audit.ae32c.graph_rule_candidate_assessment import (
        GraphRuleCandidateAssessmentError,verify_signed_graph_rule_candidate_assessment,
        verify_graph_rule_candidate_assessment_capability)
    from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
    trust_fixture,candidate_fixture,_=p7_1e_12_fixtures(monkeypatch)
    fixture=candidate_fixture.GraphRuleCandidateAssessmentTests()
    fixture.setUp()
    cells=[]
    try:
        before=p7_1e_8_wire(fixture.tools.graph_snapshot_v2_manifest["finding_ledger"])
        for label,reason in (
            ("exact",None),
            ("rebound_candidate","signed_assessment_does_not_match_candidate_set"),
            ("outside_scope","candidate_source_reference_outside_authorized_scope"),
            ("confirmation_without_stores","assessment_persisted_coverage_stores_required"),
        ):
            kwargs={"scope_paths":["other"]} if label=="outside_scope" else {}
            key,trust,policy,raw=trust_fixture._fixtures(**kwargs)
            assessment=fixture._assess(assessor_id="assessor-0001",authority_id="authority-team-0001",
                policy_version="1",scope_id="scope:repo",policy_sha256=policy.digest,
                scope_definition_sha256=policy.scopes["scope:repo"].definition_sha256)
            if label=="rebound_candidate":
                assessment["candidate_set_sha256"]="0"*64
            elif label=="confirmation_without_stores":
                assessment["decision"]="CONFIRMED_WITHIN_DECLARED_SCOPE"
            body={k:v for k,v in assessment.items() if k!="assessment_sha256"}
            assessment["assessment_sha256"]=canonical_digest(body)
            signature=key.sign(b"AE32C-GRAPH-RULE-ASSESSMENT-V1\0"+p7_1e_8_wire(assessment))
            envelope={"assessment":assessment,"signer_key_id":"assessor-key-0001",
                "signature_ed25519":base64.b64encode(signature).decode("ascii")}
            auth=verify_signed_assessment_authorization(envelope,policy=policy,trust_config=trust,now_epoch=trust_fixture.NOW)
            assert auth.assessment_sha256==assessment["assessment_sha256"]
            def consume():
                return verify_signed_graph_rule_candidate_assessment(fixture.candidate_set,envelope,
                    policy_raw=raw,trust_config=trust,now_epoch=trust_fixture.NOW)
            if reason:
                with pytest.raises(GraphRuleCandidateAssessmentError,match="^"+reason+"$"):
                    consume()
            else:
                verified=consume()
                assert verified.candidate_set_sha256==fixture.candidate_set.candidate_set_sha256
                assert verified.epistemic_coverage is None
                assert verify_graph_rule_candidate_assessment_capability(verified)
                assert not verify_graph_rule_candidate_assessment_capability(replace(verified))
            assert all(assessment[k] is False for k in ("finding_created","finding_ledger_mutated",
                "semantic_acceptance","obligation_satisfied","repair_authorized"))
            assert p7_1e_8_wire(fixture.tools.graph_snapshot_v2_manifest["finding_ledger"])==before
            cells.append({"case":label,"signature_authorization_receipt":True,
                "candidate_consumer":reason or "accepted","semantic_confirmation":False})
    finally:
        fixture.tearDown()
    p13_record_property("oi10_p7_1e_12_candidate_binding",json.dumps({
        "cells":cells,"actual_candidate_consumer":True,"protected_action":False},sort_keys=True))


def test_p7_1e_12_consumer_preflight_ledger_read_write_contrast(monkeypatch,p13_record_property):
    import sqlite3
    import pytest
    from audit_engine.semantic_audit.epistemic.qualification_consumer_gate import QualificationConsumerGateError
    _,_,consumer_fixture=p7_1e_12_fixtures(monkeypatch)
    fixture=consumer_fixture.QualificationConsumerGateTests()
    fixture.setUp()
    try:
        result=fixture.evaluate()
        store=fixture.check_store
        assert result["downstream_authorization"]=="NOT_EVALUATED" and result["semantic_replay_performed"] is False
        assert result["consumer_preflight_status"]=="CURRENTNESS_CONFIRMED"
        original=store.get(result["check_id"])
        assert store.verify_integrity() and len(store.history())==1
        assert original["current_context_sha256"]==hashlib.sha256(p7_1e_8_wire(fixture.context)).hexdigest()
        def reseal(**changes):
            body={k:v for k,v in original.items() if k!="check_id"}
            body.update(changes)
            return {**body,"check_id":hashlib.sha256(p7_1e_8_wire(body)).hexdigest()}
        malformed=reseal(current_context_sha256="g"*64)
        with pytest.raises(QualificationConsumerGateError,match="^consumer_check_payload_invalid$"):
            store.record(malformed)
        with pytest.raises(sqlite3.IntegrityError,match="append-only"):
            store._db.execute("UPDATE qualification_consumer_checks SET payload=payload")
        store._db.rollback()
        assert store.get(result["check_id"])==original
        # Disposable fixture only: simulate a fully resealed external rewrite,
        # not access through the append-only API or an actual deployed ledger.
        store._db.execute("DROP TRIGGER qualification_consumer_checks_no_update")
        def rewrite(payload):
            raw=p7_1e_8_wire(payload)
            digest=hashlib.sha256(raw).hexdigest()
            check_id=payload["check_id"]
            event=hashlib.sha256(f"1\n{check_id}\n{digest}\n{'0'*64}".encode()).hexdigest()
            store._db.execute("UPDATE qualification_consumer_checks SET check_id=?,payload=?,payload_sha256=?,event_hash=? WHERE sequence=1",
                (check_id,raw.decode(),digest,event))
            store._db.commit()
        rewrite(malformed)
        assert store.verify_integrity() and store.get(malformed["check_id"])==malformed
        assert any(c not in "0123456789abcdef" for c in malformed["current_context_sha256"])
        assert malformed["downstream_authorization"]=="NOT_EVALUATED"
        forbidden=reseal(downstream_authorization="AUTHORIZED")
        rewrite(forbidden)
        assert not store.verify_integrity()
        with pytest.raises(QualificationConsumerGateError,match="^consumer_ledger_integrity_failure$"):
            store.get(forbidden["check_id"])
    finally:
        fixture.tearDown()
    p13_record_property("oi10_p7_1e_12_consumer_ledger_contrast",json.dumps({
        "actual_preflight":True,"normal_nonhex_write_refused":True,
        "append_only_trigger_refused":True,"disposable_external_reseal":True,
        "nonhex_read_accepted":True,"authorization_reseal_refused":True,
        "semantic_replay":False,"protected_action":False},sort_keys=True))


# P7.1e.13: exact behavioral commitment replay, no new production probe.
import pytest as _p13_pytest

P7_1E_13_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1e.13-Consolidated-Closure-51386616600.json"
P7_1E_13_MANIFEST_SHA256 = "6eacdcb141a8aca3d326660428093b49eb208e0d4bb95f275f9d253b1920e781"


def p13_load_manifest(root):
    raw=(root/P7_1E_13_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_1E_13_MANIFEST_SHA256
    manifest=json.loads(raw)
    assert manifest["schema"]=="ae46/p7.1e.13/bounded-closure-index/v1"
    return manifest


def p13_verify_index(manifest,root):
    import re
    entries=manifest["entries"]
    reverse=manifest["reverse"]
    assert len(entries)==37 and len(reverse)==12
    assert Counter(int(re.match(r"oi10_p7_1e_(\d+)_",k).group(1)) for k in entries)=={
        **{i:3 for i in range(1,13) if i!=11},11:4}
    assert all(v["kind"]=="json" for v in entries.values())
    assert set(manifest["qualification"])=={f"Q{i:02d}" for i in range(1,11)}
    assert all(x["status"]=="OPEN" for k,x in manifest["qualification"].items() if k!="Q10")
    assert manifest["qualification"]["Q10"]["status"]=="OPEN_DEFERRED"
    assert set().union(*(set(x["tranches"]) for x in manifest["qualification"].values()))==set(range(1,13))
    assert manifest["decision"]["OI-10"]=="OPEN" and manifest["decision"]["authority"]=="HOLD"
    assert manifest["decision"]["next"]=="P7.1f"
    assert manifest["decision"]["bounded_investigation"]=="sufficient_for_P7.1f_after_consolidation_CI"
    assert all(manifest["decision"][k] is False for k in ("production_change_authorized","relocation_authorized","incremental_reuse_authorized"))
    assert set(manifest["decision"]["residuals_open"])=={f"R{i}" for i in range(1,14)}
    assert manifest["d_manifest_sha256"]==P7_1D_36_MANIFEST_SHA256
    d=p36_load_manifest(root)
    assert len(d["entries"])==390 and len(d["reverse"])==38
    assert Counter(v["kind"] for v in d["entries"].values())=={"transport":351,"json":39}
    # Interpret the existing inverse assertions without importing or executing
    # the test gate. The gate itself reconstructs every tree from actual rows.
    gate=ast.parse((root/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py").read_bytes())
    constants={n.targets[0].id:n.value.value for n in gate.body if isinstance(n,ast.Assign)
        and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and isinstance(n.value,ast.Constant)}
    expected={f"oi10_p7_1e_{i}_reconstructed_p7_1e_{i-1}_tree":
        constants[f"OI10_P7_1E_{i}_PREDECESSOR_TREE"] for i in range(2,13)}
    expected["oi10_p7_1e_1_reconstructed_p7_1d_36_tree"]=constants["OI10_P7_1E_1_PREDECESSOR_TREE"]
    assert reverse==expected
    return entries


@_p13_pytest.fixture(scope="module")
def p13_record_property(record_testsuite_property):
    # Explicit fixture only for e.1–e.12; the historical recorders remain
    # unchanged. Full replay is required if the closure test is selected.
    manifest=p13_load_manifest(ROOT)
    expected=manifest["entries"]
    captured={}
    def capture(name,value):
        assert name in expected, ("unexpected P7.1e evidence",name)
        assert p36_commitment(name,value)==expected[name], ("P7.1e evidence commitment mismatch",name)
        p36_capture(captured,name,value)
        record_testsuite_property(name,value)
    capture.require_full=False
    yield capture
    if capture.require_full:
        p36_verify_slice(captured,expected)
        f1_result=p71f1_verify_behavioral_pins(captured,p71f1_load_manifest(ROOT))
        f1_value=json.dumps(f1_result,sort_keys=True,separators=(",",":"),ensure_ascii=True)
        f2_manifest=p71f2_load_manifest(ROOT)
        p71f2_verify_f1_receipt("oi10_p7_1f_1_behavioral_pin_replay",f1_value,f2_manifest)
        f3_manifest=p71f3_load_manifest(ROOT)
        p71f3_verify_receipt("oi10_p7_1f_1_behavioral_pin_replay",f1_value,f3_manifest)
        record_testsuite_property("oi10_p7_1f_1_behavioral_pin_replay",f1_value)
        f2_result=p71f2_verify_matrix(f2_manifest,p13_load_manifest(ROOT),p71f1_load_manifest(ROOT),ROOT,captured=captured)
        f2_value=json.dumps(f2_result,sort_keys=True,separators=(",",":"),ensure_ascii=True)
        p71f3_verify_receipt("oi10_p7_1f_2_contract_reconciliation",f2_value,f3_manifest)
        record_testsuite_property("oi10_p7_1f_2_contract_reconciliation",f2_value)
        e_value=json.dumps({
            "schema":"ae46/p7.1e.13/bounded-closure/v1",
            "manifest_sha256":P7_1E_13_MANIFEST_SHA256,
            "behavioral_properties_verified":len(captured),
            "reverse_tree_properties_expected":len(manifest["reverse"]),
            "retained_d_manifest_sha256":manifest["d_manifest_sha256"],
            "decision":manifest["decision"]},sort_keys=True,separators=(",",":"),ensure_ascii=True)
        p71f3_verify_receipt("oi10_p7_1e_13_closure_summary",e_value,f3_manifest)
        record_testsuite_property("oi10_p7_1e_13_closure_summary",e_value)
        f3_result=p71f3_verify_index(f3_manifest,p36_load_manifest(ROOT),manifest,p71f1_load_manifest(ROOT),f2_manifest)
        closure_value=json.dumps(f3_result,sort_keys=True,separators=(",",":"),ensure_ascii=True)
        assert p36_commitment("oi10_p7_1f_3_bounded_investigation_closure",closure_value)==p721_load_contract(ROOT)["accepted_closure"]["receipt"]
        record_testsuite_property("oi10_p7_1f_3_bounded_investigation_closure",closure_value)


def test_p7_1e_13_consolidated_membership(p13_record_property):
    manifest=p13_load_manifest(ROOT)
    entries=p13_verify_index(manifest,ROOT)
    # Reconcile the declared property emitters independently of execution,
    # including duplicate declarations. The fixture checks actual emission.
    module=ast.parse(Path(__file__).read_bytes())
    declared=[n.args[0].value for n in ast.walk(module) if isinstance(n,ast.Call)
        and isinstance(n.func,ast.Name) and n.func.id=="p13_record_property"
        and n.args and isinstance(n.args[0],ast.Constant)]
    assert len(declared)==len(set(declared))==37 and set(declared)==set(entries)
    p13_record_property.require_full=True


def test_p7_1e_13_commitment_negative_controls():
    key="oi10_p7_1e_13_fixture"
    value='{"observed":true}'
    expected={key:p36_commitment(key,value)}
    p36_verify_slice({key:value},expected)
    for bad in ({},{key:value,"extra":value},{key:'{"observed":false}'}):
        with _p13_pytest.raises(AssertionError):
            p36_verify_slice(bad,expected)
    seen={}
    p36_capture(seen,key,value)
    with _p13_pytest.raises(AssertionError):
        p36_capture(seen,key,value)


# P7.1f.1: exact file/blob reconciliation, never call/owner identity.
P7_1F_1_MANIFEST="docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.1-Cross-Stage-Source-Reconciliation-51391670057.json"
P7_1F_1_MANIFEST_SHA256="0689ba118577f2e0edaef8ef519a40a1f0a27b089b53ccea200597fbe8328c44"


def p71f1_digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode("ascii")).hexdigest()


def p71f1_load_manifest(root):
    raw=(root/P7_1F_1_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_1F_1_MANIFEST_SHA256
    result=json.loads(raw)
    assert result["schema"]=="ae46/p7.1f.1/cross-stage-source-index/v1"
    return result


def p71f1_pin_rows(captured):
    rows=[]
    for name,value in sorted(captured.items()):
        decoded=json.loads(value)
        for field in ("pins","source_pins"):
            if field not in decoded:
                continue
            assert type(decoded[field]) is dict
            for reference,blob in sorted(decoded[field].items()):
                path=reference if "/" in reference else reference.replace(".","/")+".py"
                assert path.endswith(".py") and type(blob) is str and len(blob)==40
                assert all(x in "0123456789abcdef" for x in blob)
                rows.append([name,field,reference,path,blob])
    return sorted(rows)


def p71f1_pin_map(rows):
    assert len({tuple(row) for row in rows})==len(rows)
    result={}
    for name,field,reference,path,blob in rows:
        assert field in ("pins","source_pins") and name.startswith("oi10_p7_1e_")
        assert path==(reference if "/" in reference else reference.replace(".","/")+".py")
        assert path.endswith(".py") and len(blob)==40 and all(x in "0123456789abcdef" for x in blob)
        assert path not in result or result[path]==blob, ("conflicting behavioral source pins",path)
        result[path]=blob
    return result


def p71f1_join(a,b,c,d,pins):
    am={r["path"]:r for r in a};bm={r["path"]:r for r in b}
    cm={r[0]:r for r in c};dm={r[0]:r for r in d}
    assert len(am)==len(a)==len(bm)==len(b)==len(cm)==len(c)==len(dm)==len(d)
    assert set(am)==set(bm)==set(cm)==set(dm)
    assert set(pins)<=set(am)
    rows=[];totals=Counter();drift=[]
    for path in sorted(am):
        ar,br,cr,dr=am[path],bm[path],cm[path],dm[path]
        assert ar["blob"]==br["blob"], ("current blob mismatch",path)
        assert cr[1]==dr[1] and cr[4]==dr[3], ("frozen identity/count mismatch",path)
        assert ar["ast_status"]==br["ast_status"]=="parsed"
        assert ar["call_count"]==br["call_count"]
        assert cr[3]==sum(cr[5])
        assert len(br["sites"])==sum(br["counts"].values())
        same=ar["blob"]==cr[1]
        a_count=len(ar["sites"]) if same else None
        b_count=len(br["sites"]) if same else None
        if same:
            assert ar["call_count"]==cr[4]
            totals["construction_on_equal_blob"]+=a_count
            totals["mutation_on_equal_blob"]+=b_count
        else:
            drift.append(path)
        totals["equal_blob_paths" if same else "different_blob_paths"]+=1
        totals.update({"files":1,"alias_occurrences":cr[2],"alias_edges":cr[3],"calls":cr[4],
                       "imports":dr[2],"candidate_calls":dr[5]})
        if path in pins:
            assert same and pins[path]==ar["blob"], ("behavioral pin not equal in all stages",path)
            totals["behavioral_pinned_paths"]+=1
        rows.append([path,cr[1],"equal_blob" if same else "different_blob",a_count,b_count,
                     cr[2],cr[3],cr[4],dr[2],dr[4],dr[5],pins.get(path)])
    return rows,dict(totals),drift


def p71f1_verify_source_join(a,b,c,d,manifest):
    pins=p71f1_pin_map(manifest["behavioral_pins"])
    rows,counts,drift=p71f1_join(a,b,c,d,pins)
    assert counts==manifest["counts"] and drift==manifest["different_blob_paths"]
    assert p71f1_digest(rows)==manifest["rows_sha256"]
    assert counts["equal_blob_paths"]+counts["different_blob_paths"]==counts["files"]==1465
    return {"schema":"ae46/p7.1f.1/source-reconciliation/v1","manifest_sha256":P7_1F_1_MANIFEST_SHA256,
            "rows_sha256":manifest["rows_sha256"],"counts":counts,"different_blob_paths":drift,
            "static_sites_promoted":0,"runtime_graph_complete":False}


def p71f1_verify_behavioral_pins(captured,manifest):
    rows=p71f1_pin_rows(captured)
    assert rows==manifest["behavioral_pins"]
    assert len(rows)==manifest["behavioral_pin_count"]==77
    assert len({r[0] for r in rows})==manifest["behavioral_pin_properties"]==12
    assert len(p71f1_pin_map(rows))==manifest["counts"]["behavioral_pinned_paths"]==63
    return {"schema":"ae46/p7.1f.1/behavioral-pin-replay/v1","manifest_sha256":P7_1F_1_MANIFEST_SHA256,
            "pin_rows_sha256":p71f1_digest(rows),"pin_references":len(rows),"distinct_paths":63,
            "explicit_pin_properties":12,"behavioral_properties":len(captured),
            "static_sites_promoted":0,"runtime_graph_complete":False}


def test_p7_1f_1_index_and_scope():
    m=p71f1_load_manifest(ROOT)
    assert m["retained_d_manifest_sha256"]==P7_1D_36_MANIFEST_SHA256
    assert m["retained_e_manifest_sha256"]==P7_1E_13_MANIFEST_SHA256
    e=p13_load_manifest(ROOT);d=p36_load_manifest(ROOT)
    assert len(e["entries"])==37 and len(d["entries"])==390
    assert {r[0] for r in m["behavioral_pins"]}<=set(e["entries"])
    assert len(p71f1_pin_map(m["behavioral_pins"]))==63
    assert len(m["row_fields"])==12 and len(m["behavioral_pin_fields"])==5
    assert m["frozen_b_closure"]["construction_sites"]==4294
    assert m["frozen_b_closure"]["mutation_sites"]==25003
    assert sum(m["frozen_b_closure"]["coordinate_status"].values())==4294
    decision=m["decision"]
    assert decision["OI-10"]=="OPEN" and decision["authority"]=="HOLD"
    assert decision["static_sites_promoted"]==0 and decision["universal_runtime_coverage"] is False
    assert decision["production_change_authorized"] is False
    assert set(decision["residuals_open"])=={f"R{i}" for i in range(1,14)}
    assert set(decision["qualifications_open"])=={f"Q{i:02d}" for i in range(1,11)}


def test_p7_1f_1_join_negative_controls():
    import copy
    p="fixture.py";oid="a"*40;old="b"*40
    a=[{"path":p,"blob":oid,"ast_status":"parsed","call_count":1,"sites":[{}]}]
    b=[{"path":p,"blob":oid,"ast_status":"parsed","call_count":1,"sites":[[]],"counts":{"candidate":1}}]
    c=[[p,oid,1,1,1,[1],"digest"]]
    d=[[p,oid,1,1,1,1,"digest",[]]]
    rows,counts,drift=p71f1_join(a,b,c,d,{p:oid})
    assert rows[0][2:5]==["equal_blob",1,1] and not drift
    c2=copy.deepcopy(c);d2=copy.deepcopy(d);c2[0][1]=d2[0][1]=old
    rows,_,drift=p71f1_join(a,b,c2,d2,{})
    assert rows[0][2:5]==["different_blob",None,None] and drift==[p]
    for args in ((a,b,c2,d2,{p:oid}), (a,b,c2,d,{}),(a,b,c,d,{p:old}),
                 (a+a,b,c,d,{}),(a,b,[],d,{}),(a,b,c,d,{"absent.py":oid})):
        with _p13_pytest.raises(AssertionError):
            p71f1_join(*args)
    pins=[["oi10_p7_1e_fixture","pins","fixture",p,oid]]
    assert p71f1_pin_map(pins)=={p:oid}
    with _p13_pytest.raises(AssertionError):
        p71f1_pin_map(pins+[["oi10_p7_1e_other","pins","fixture",p,old]])


# P7.1f.2: preserve original evidence and reconcile prospective responsibilities.
P7_1F_2_MANIFEST="docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.2-Responsibility-Contract-Residual-Reconciliation-51396035121.json"
P7_1F_2_MANIFEST_SHA256="39d4cf46bf830079c7fdf95d53942d5281b859eb5877f0b062191aaee595e616"


def p71f2_load_manifest(root):
    raw=(root/P7_1F_2_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_1F_2_MANIFEST_SHA256
    result=json.loads(raw)
    assert result["schema"]=="ae46/p7.1f.2/contract-residual-crosswalk/v1"
    return result


def p71f2_verify_f1_receipt(name,value,manifest):
    assert set(manifest["f1_receipts"])=={"oi10_p7_1f_1_source_reconciliation","oi10_p7_1f_1_behavioral_pin_replay"}
    assert p36_commitment(name,value)==manifest["f1_receipts"][name]


def p71f2_historical_crosswalk(root,manifest):
    import re
    docs=manifest["source_documents"]
    assert set(docs)=={"a_closure","p6f_decision"}
    for doc in docs.values():
        raw=(root/doc["path"]).read_bytes()
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==doc["blob"]
    lines=(root/docs["a_closure"]["path"]).read_text(encoding="utf-8").splitlines()
    forward={};reverse={};labels={}
    for line in lines:
        match=re.match(r"^\| (Q\d\d) / [^|]+\|",line)
        if match:
            name=match.group(1)
            assert name not in forward
            forward[name]=re.findall(r"\bR\d+\b",line.split("|")[-2])
        match=re.match(r"^\| (R\d+) \| ([^|]+) \| Q(\d\d(?:/\d\d)*)",line)
        if match:
            name=match.group(1)
            assert name not in reverse
            labels[name]=match.group(2).strip()
            reverse[name]=["Q"+x for x in match.group(3).split("/")]
    assert set(forward)=={f"Q{i:02d}" for i in range(1,11)}
    assert set(reverse)=={f"R{i}" for i in range(1,14)}
    assert all(len(v)==len(set(v)) and set(v)<=set(reverse) for v in forward.values())
    assert all(len(v)==len(set(v)) and set(v)<=set(forward) for v in reverse.values())
    return forward,reverse,labels


def p71f2_verify_matrix(m,e,f1,root,*,captured=None):
    assert m["retained_manifests"]=={"d":P7_1D_36_MANIFEST_SHA256,"e":P7_1E_13_MANIFEST_SHA256,"f1":P7_1F_1_MANIFEST_SHA256}
    forward,reverse,labels=p71f2_historical_crosswalk(root,m)
    assert forward==m["historical_q_to_r"] and reverse==m["historical_r_to_q"]
    fl={(q,r) for q,rs in forward.items() for r in rs}
    rl={(q,r) for r,qs in reverse.items() for q in qs}
    assert len(fl)==56 and len(rl)==57 and fl<=rl
    assert rl-fl=={("Q03","R3")}
    assert m["asymmetries"]==[{"qualification":"Q03","residual":"R3","source_direction":"reverse_only","disposition":"retain_union_link_without_modifying_history"}]
    union=fl|rl
    assert m["reconciled_q_to_r"]=={q:sorted((r for q1,r in union if q1==q),key=lambda r:int(r[1:])) for q in forward}
    assert set(m["residuals"])==set(reverse)
    owners={"neutral_graph_engine","graph_adapter_boundary","audit_engine","persistence_publication_boundary","format_source_boundary","execution_infrastructure","validation_infrastructure"}
    for r,value in m["residuals"].items():
        assert value["label"]==labels[r] and value["status"]=="OPEN"
        assert value["qualifications"]==sorted(q for q,r1 in union if r1==r)
        assert value["proposed_owner"] in owners|{"shared_graph_audit_boundary"}
    assert m["qualification_status"]=={q:v["status"] for q,v in e["qualification"].items()}
    assert m["qualification_status"]["Q10"]=="OPEN_DEFERRED"
    assert m["other_residuals"]==e["decision"]["other_residuals"]
    assert set(m["contract_families"])=={f"C{i:02d}" for i in range(1,10)}
    counts=Counter();qsets={c:set() for c in m["contract_families"]}
    seen=set();pin_counts=Counter(row[0] for row in f1["behavioral_pins"])
    for row in m["behavioral_rows"]:
        key=row["property"];c=row["primary_contract"];t=row["tranche"];qs=row["qualifications"]
        assert key not in seen and key in e["entries"] and c in qsets
        assert key.startswith(f"oi10_p7_1e_{t}_") and type(t) is int
        assert row["commitment"]==e["entries"][key]
        assert type(row["explicit_pin_references"]) is int and row["explicit_pin_references"]==pin_counts[key]
        assert len(qs)==len(set(qs)) and "Q09" in qs and "Q10" not in qs
        assert all(q in e["qualification"] and t in e["qualification"][q]["tranches"] for q in qs)
        assert isinstance(row["observed"],str) and row["observed"].strip()
        assert isinstance(row["limit"],str) and row["limit"].strip()
        if captured is not None:
            assert p36_commitment(key,captured[key])==row["commitment"]
        seen.add(key);counts[c]+=1;qsets[c].update(qs)
    assert seen==set(e["entries"]) and len(seen)==37
    if captured is not None:
        assert set(captured)==seen
    assert sum(row["explicit_pin_references"] for row in m["behavioral_rows"])==77
    assert {q for qs in qsets.values() for q in qs}==set(forward)-{"Q10"}
    assert dict(counts)=={"C01":3,"C02":2,"C03":5,"C04":6,"C05":5,"C06":9,"C07":4,"C08":3}
    for c,family in m["contract_families"].items():
        assert family["status"]=="PROPOSED_NOT_IMPLEMENTED" and family["proposed_owner"] in owners
        assert family["qualifications"]==sorted(qsets[c] if c!="C09" else {"Q09","Q10"})
        assert family["name"].strip() and family["requirement"].strip() and family["phase"].strip()
    assert m["contract_families"]["C01"]["proposed_owner"]==m["contract_families"]["C02"]["proposed_owner"]=="neutral_graph_engine"
    assert m["contract_families"]["C07"]["proposed_owner"]=="audit_engine"
    assert m["contract_families"]["C09"]["phase"]=="deferred_or_separately_authorized"
    decision=m["decision"]
    assert decision["OI10"]=="OPEN" and decision["authority"]=="HOLD"
    assert decision["static_sites_promoted"]==0 and decision["all_contracts_proposed"] is True
    assert all(decision[k] is False for k in ("production_change_authorized","relocation_authorized","incremental_reuse_authorized","universal_runtime_coverage"))
    assert decision["next"]=="P7.1f.3" and decision["following"]=="P7.2"
    return {"schema":"ae46/p7.1f.2/contract-reconciliation/v1","manifest_sha256":P7_1F_2_MANIFEST_SHA256,
            "behavioral_properties":len(seen),"explicit_pin_references":77,
            "contract_families":9,"property_counts_by_contract":{c:counts[c] for c in sorted(qsets)},
            "open_qualifications":10,"open_residuals":13,"historical_forward_links":len(fl),
            "historical_reverse_links":len(rl),"preserved_union_links":len(union),
            "asymmetries":m["asymmetries"],"actual_behavioral_replay":captured is not None,
            "decision":decision}


def test_p7_1f_2_contract_index():
    m=p71f2_load_manifest(ROOT)
    p71f2_verify_matrix(m,p13_load_manifest(ROOT),p71f1_load_manifest(ROOT),ROOT)


def test_p7_1f_2_crosswalk_negative_controls():
    import copy
    m=p71f2_load_manifest(ROOT);e=p13_load_manifest(ROOT);f1=p71f1_load_manifest(ROOT)
    for mutate in (
        lambda x:x["behavioral_rows"].pop(),
        lambda x:x["behavioral_rows"].append(copy.deepcopy(x["behavioral_rows"][0])),
        lambda x:x["behavioral_rows"][0]["commitment"].update(sha256="0"*64),
        lambda x:x["behavioral_rows"][0].update(explicit_pin_references=99),
        lambda x:x["reconciled_q_to_r"]["Q03"].remove("R3"),
        lambda x:x["residuals"]["R13"].update(status="CLOSED"),
        lambda x:x["qualification_status"].update(Q10="OPEN"),
        lambda x:x["contract_families"]["C07"].update(proposed_owner="neutral_graph_engine"),
        lambda x:x["decision"].update(production_change_authorized=True),
    ):
        bad=copy.deepcopy(m);mutate(bad)
        with _p13_pytest.raises(AssertionError):
            p71f2_verify_matrix(bad,e,f1,ROOT)
    with _p13_pytest.raises(AssertionError):
        p71f2_verify_f1_receipt("oi10_p7_1f_1_source_reconciliation",'{"changed":true}',m)


# P7.1f.3: finite investigation closure, not remediation or unrestricted authority.
P7_1F_3_MANIFEST="docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.1f.3-Consolidated-P7.1-Closure-51399611519.json"
P7_1F_3_MANIFEST_SHA256="a23f86a6d498e324cc673342cf45aa6dd2c50a23af74ae8b362aa1e26de2013a"


def p71f3_load_manifest(root):
    raw=(root/P7_1F_3_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_1F_3_MANIFEST_SHA256
    result=json.loads(raw)
    assert result["schema"]=="ae46/p7.1f.3/bounded-investigation-closure/v1"
    return result


def p71f3_verify_receipt(name,value,m):
    assert name in m["summary_receipts"]
    assert p36_commitment(name,value)==m["summary_receipts"][name], ("closure receipt drift",name)


def p71f3_verify_index(m,d,e,f1,f2):
    assert m["retained_manifests"]=={"d":P7_1D_36_MANIFEST_SHA256,"e":P7_1E_13_MANIFEST_SHA256,
                                    "f1":P7_1F_1_MANIFEST_SHA256,"f2":P7_1F_2_MANIFEST_SHA256}
    assert d["decision"]["authority"]==e["decision"]["authority"]==f1["decision"]["authority"]==f2["decision"]["authority"]=="HOLD"
    assert len(d["entries"])==390 and len(e["entries"])==37
    assert Counter(v["kind"] for v in d["entries"].values())=={"transport":351,"json":39}
    assert len(d["reverse"])==38 and len(e["reverse"])==12
    assert m["source_identity"]==f1["counts"] and m["frozen_b_closure"]==f1["frozen_b_closure"]
    assert m["counts"]=={"targeted":3708,"independent":60,"leaves":2988,"properties":2899,
        "d_properties":len(d["entries"]),"d_transports":351,"e_properties":len(e["entries"]),
        "d_inverse":len(d["reverse"]),"e_inverse":len(e["reverse"]),
        "explicit_pins":len(f1["behavioral_pins"]),"pinned_paths":f1["counts"]["behavioral_pinned_paths"],
        "source_paths":f1["counts"]["files"],"equal_blob_paths":f1["counts"]["equal_blob_paths"]}
    assert m["counts"]["explicit_pins"]==77 and m["counts"]["pinned_paths"]==63
    assert m["counts"]["source_paths"]==1465 and m["counts"]["equal_blob_paths"]==1463
    for mkey,fkey in (("qualification_status","qualification_status"),("residuals","residuals"),
        ("other_residuals","other_residuals"),("contract_families","contract_families"),
        ("qualification_residual_union","reconciled_q_to_r"),("asymmetries","asymmetries")):
        assert m[mkey]==f2[fkey]
    assert set(m["qualification_status"])=={f"Q{i:02d}" for i in range(1,11)}
    assert m["qualification_status"]["Q10"]=="OPEN_DEFERRED"
    assert all(v=="OPEN" for k,v in m["qualification_status"].items() if k!="Q10")
    assert set(m["residuals"])=={f"R{i}" for i in range(1,14)}
    assert all(v["status"]=="OPEN" for v in m["residuals"].values())
    assert sum(map(len,m["qualification_residual_union"].values()))==57
    assert all(v["status"]=="PROPOSED_NOT_IMPLEMENTED" for v in m["contract_families"].values())
    receipts=m["summary_receipts"]
    assert set(receipts)==set(f2["f1_receipts"])|{"oi10_p7_1d_36_closure_summary",
        "oi10_p7_1e_13_closure_summary","oi10_p7_1f_2_contract_reconciliation"}
    assert all(receipts[k]==v for k,v in f2["f1_receipts"].items())
    assert all(v["kind"]=="json" and type(v["bytes"]) is int and v["bytes"]>0
        and len(v["sha256"])==64 and all(c in "0123456789abcdef" for c in v["sha256"]) for v in receipts.values())
    assert m["exit_criteria"]=={"bounded_static_inventory":"SATISFIED",
        "retained_historical_and_dynamic_evidence":"SATISFIED","behavioral_negative_controls":"SATISFIED",
        "cross_stage_exact_source_identity":"SATISFIED_WITH_TWO_TEST_MODULE_DRIFTS",
        "responsibility_and_residual_crosswalk":"SATISFIED_WITH_EXPLICIT_HISTORICAL_ASYMMETRY",
        "universal_runtime_graph":"NOT_REQUIRED_NOT_ESTABLISHED","production_remediation":"NOT_REQUIRED_NOT_ESTABLISHED"}
    assert m["decision"]=={"bounded_P7_1_investigation":"SUFFICIENT_FOR_P7_2_AFTER_CLOSURE_CI",
        "general_discovery_required":False,"OI10":"OPEN","authority":"HOLD","production_change_authorized":False,
        "relocation_authorized":False,"incremental_reuse_authorized":False,"universal_runtime_coverage":False,
        "static_sites_promoted":0,"next":"P7.2","entry_scope":["C01","C02","C03"],
        "qualification_status_preserved":True,"contract_status":"PROPOSED_NOT_IMPLEMENTED",
        "targeted_qualification_required_for_new_evidence_gaps":True}
    return {"schema":"ae46/p7.1f.3/bounded-investigation-closure-receipt/v1",
        "manifest_sha256":P7_1F_3_MANIFEST_SHA256,"retained_manifest_count":4,
        "retained_summary_commitments":len(receipts),"retained_d_properties":len(d["entries"]),
        "retained_e_properties":len(e["entries"]),"preserved_union_links":57,
        "open_qualifications":10,"open_residuals":13,"decision":m["decision"]}


def test_p7_1f_3_closure_index():
    p71f3_verify_index(p71f3_load_manifest(ROOT),p36_load_manifest(ROOT),p13_load_manifest(ROOT),
                      p71f1_load_manifest(ROOT),p71f2_load_manifest(ROOT))


def test_p7_1f_3_closure_negative_controls():
    import copy
    m=p71f3_load_manifest(ROOT);d=p36_load_manifest(ROOT);e=p13_load_manifest(ROOT)
    f1=p71f1_load_manifest(ROOT);f2=p71f2_load_manifest(ROOT)
    for mutate in (
        lambda x:x["retained_manifests"].pop("d"),
        lambda x:x["summary_receipts"].pop("oi10_p7_1f_2_contract_reconciliation"),
        lambda x:x["counts"].update(equal_blob_paths=1465),
        lambda x:x["qualification_residual_union"]["Q03"].remove("R3"),
        lambda x:x["qualification_status"].update(Q10="CLOSED"),
        lambda x:x["residuals"]["R1"].update(status="CLOSED"),
        lambda x:x["decision"].update(authority="ALLOW"),
        lambda x:x["decision"].update(universal_runtime_coverage=True),
        lambda x:x["decision"].update(entry_scope=["C01","C02","C03","C07"]),
        lambda x:x["exit_criteria"].update(production_remediation="SATISFIED"),
    ):
        bad=copy.deepcopy(m);mutate(bad)
        with _p13_pytest.raises(AssertionError):
            p71f3_verify_index(bad,d,e,f1,f2)
    with _p13_pytest.raises(AssertionError):
        p71f3_verify_receipt("oi10_p7_1f_2_contract_reconciliation",'{"changed":true}',m)


# P7.2.1: test-only contract reference, not a production snapshot API.
P7_2_1_CONTRACT="docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.1-Versioned-Snapshot-Contract-51402592798.json"
P7_2_1_CONTRACT_SHA256="8febe96553f2a8fe968fe813cc332e8cdd1bf907fc90c97456e1b5c90c21f01e"


def p721_load_contract(root):
    raw=(root/P7_2_1_CONTRACT).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_2_1_CONTRACT_SHA256
    m=json.loads(raw)
    assert m["schema"]=="ae46/p7.2.1/contract-candidate/v1"
    return m


def p721_exact_bytes(value):
    """Finite reference encoding: typed, ordered, no custom callbacks or aliases."""
    remaining=4096
    def encode(v,depth):
        nonlocal remaining
        remaining-=1
        if remaining<0 or depth>16:
            raise ValueError("reference value budget")
        t=type(v)
        if t is type(None): return ["null"]
        if t is bool: return ["bool",v]
        if t is int:
            if v.bit_length()>4096: raise ValueError("reference integer budget")
            return ["int",str(v)]
        if t is float:
            h=v.hex()
            if h in ("inf","-inf","nan"): raise ValueError("nonfinite")
            return ["float",h]
        if t is str:
            if len(v)>262144: raise ValueError("reference string budget")
            return ["str",v]
        if t is list:
            return ["list",[encode(item,depth+1) for item in v]]
        if t is dict:
            if any(type(k) is not str for k in v): raise ValueError("non-string key")
            return ["map",[[encode(k,depth+1),encode(item,depth+1)] for k,item in v.items()]]
        raise ValueError("unsupported exact type")
    raw=json.dumps(encode(value,0),ensure_ascii=True,separators=(",",":")).encode("ascii")
    if len(raw)>262144: raise ValueError("reference encoded budget")
    return raw


def p721_capture(graph, *, lineage, revision, stable_source):
    """Caller attests stable synchronous access; this prototype cannot enforce it."""
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    if stable_source is not True: raise ValueError("stable source prerequisite")
    if type(lineage) is not str or not lineage.strip() or type(revision) is not int or revision<0:
        raise ValueError("version context")
    if type(graph) is not SemanticGraph or type(graph.nodes) is not list or type(graph.edges) is not list:
        raise ValueError("unsupported graph")
    def field(v):
        if type(v) is not str or not v.strip(): raise ValueError("invalid graph identity field")
        return v
    def payload(v):
        if type(v) is not dict: raise ValueError("invalid record payload")
        return v
    nodes=[];edges=[];seen=set()
    for n in graph.nodes:
        if type(n) is not SemanticNode: raise ValueError("unsupported node")
        k=field(n.node_id)
        if k in seen: raise ValueError("duplicate node")
        seen.add(k)
        nodes.append([k,field(n.entity_type),payload(n.attributes),payload(n.metadata)])
    for e in graph.edges:
        if type(e) is not SemanticEdge: raise ValueError("unsupported edge")
        a,b=field(e.source_id),field(e.target_id)
        if a not in seen or b not in seen: raise ValueError("dangling edge")
        edges.append([a,b,field(e.relation_type),payload(e.attributes),payload(e.metadata)])
    raw=p721_exact_bytes([nodes,edges])
    digest=hashlib.sha256(b"ae46/ordered-snapshot-reference/v1\0"+raw).hexdigest()
    version=(lineage,revision,digest)
    return (version,raw,tuple((version,i) for i in range(len(edges))))


def p721_fixture():
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    attrs={"nested":[True,1,1.0,-0.0]};n=SemanticNode("a","entity",attrs)
    other=SemanticNode("b","entity");edge=SemanticEdge("a","b","rel",attrs)
    loop=SemanticEdge("a","a","loop")
    return SemanticGraph([n,other],[edge,loop,edge]),attrs


def test_p7_2_1_source_and_contract(record_testsuite_property):
    m=p721_load_contract(ROOT)
    assert m["scope"]==["C01","C02","C03"] and m["decision"]=={
        "OI10":"OPEN","authority":"HOLD","production_change_authorized":False,
        "relocation_authorized":False,"incremental_reuse_authorized":False,
        "live_adapter_qualification":False,"contract_status":"PROPOSED_TEST_ONLY","next":"P7.2.2"}
    assert m["reference_limits"]=={"depth":16,"values":4096,"integer_bits":4096,"bytes":262144}
    assert len(m["source_pins"])==7
    for path,expected in m["source_pins"].items():
        raw=git(ROOT,"show","HEAD:"+path)
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected
    record_testsuite_property("oi10_p7_2_1_reference_contract",json.dumps({
        "schema":"ae46/p7.2.1/reference-contract-receipt/v1","manifest_sha256":P7_2_1_CONTRACT_SHA256,
        "source_pins":m["source_pins"],"scope":m["scope"],"decision":m["decision"]},sort_keys=True,separators=(",",":")))


def test_p7_2_1_capture_detaches_live_aliases():
    g,attrs=p721_fixture()
    captured=p721_capture(g,lineage="L",revision=0,stable_source=True)
    assert g.to_dict()["nodes"][0]["attributes"] is attrs
    assert g.edges[0] is g.edges[2]
    attrs["nested"].append("changed");g.nodes.reverse()
    assert captured[1]!=p721_capture(g,lineage="L",revision=0,stable_source=True)[1]
    fresh,_=p721_fixture()
    assert captured==p721_capture(fresh,lineage="L",revision=0,stable_source=True)
    assert type(captured[1]) is bytes and len(captured[2])==3 and len(set(captured[2]))==3


def test_p7_2_1_exact_value_and_legacy_order_contrast():
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    assert p721_exact_bytes([True,1,1.0])==b'["list",[["bool",true],["int","1"],["float","0x1.0000000000000p+0"]]]'
    assert len({p721_exact_bytes(x) for x in (True,1,1.0,0.0,-0.0,"1",None)})==7
    assert p721_exact_bytes({"a":1,"b":2})!=p721_exact_bytes({"b":2,"a":1})
    graph,_=p721_fixture();before=graph_fingerprint(graph)
    snapshot=p721_capture(graph,lineage="L",revision=0,stable_source=True)
    graph.edges[:]=[graph.edges[1],graph.edges[0],graph.edges[2]]
    assert graph_fingerprint(graph)==before
    assert p721_capture(graph,lineage="L",revision=0,stable_source=True)[0]!=snapshot[0]


def test_p7_2_1_refuse_unsupported_and_invalid_domain():
    cyc=[];cyc.append(cyc)
    for value in (float("nan"),float("inf"),(1,),{1:2},object(),cyc,[0]*4097,1<<4096,"x"*262145):
        with _p13_pytest.raises(ValueError): p721_exact_bytes(value)
    g,_=p721_fixture()
    with _p13_pytest.raises(ValueError): p721_capture(g,lineage="L",revision=0,stable_source=False)
    with _p13_pytest.raises(ValueError): p721_capture(g,lineage="L",revision=True,stable_source=True)
    g.nodes.append(g.nodes[0])
    with _p13_pytest.raises(ValueError): p721_capture(g,lineage="L",revision=0,stable_source=True)
    g.nodes.pop();g.nodes.pop()
    with _p13_pytest.raises(ValueError): p721_capture(g,lineage="L",revision=0,stable_source=True)


def test_p7_2_1_version_and_projection_scope():
    graph,_=p721_fixture()
    v0,raw,occ=p721_capture(graph,lineage="L",revision=0,stable_source=True)
    v1,raw1,occ1=p721_capture(graph,lineage="L",revision=1,stable_source=True)
    foreign,raw2,occ2=p721_capture(graph,lineage="M",revision=0,stable_source=True)
    assert raw==raw1==raw2 and v0[2]==v1[2]==foreign[2]
    assert len({v0,v1,foreign})==3 and not (set(occ)&set(occ1) or set(occ)&set(occ2))
    # Synthetic mapping requirement, not evidence that a native adapter implements it.
    def correspondence(rows):
        return len(rows)==len(occ) and len({native for native,_ in rows})==len(rows) and {o for _,o in rows}==set(occ)
    valid=list(zip(("n2","n0","n1"),occ))
    assert correspondence(valid) and correspondence(valid[::-1])
    assert not correspondence(valid[:-1])
    assert not correspondence([valid[0],valid[0],valid[2]])
    assert not correspondence(list(zip(("n2","n0","n1"),occ1)))


# P7.2.2: independent finite refinement; historical P7.2.1 remains unchanged.
P7_2_2_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.2-Representation-Ownership-Qualification-51406859468.json"
P7_2_2_SHA256 = "55f863809ca5ae6417ba33fd054b2455839ae7827c5a8e01c540c9908ff1f13b"


def p722_manifest():
    raw=(ROOT/P7_2_2_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_2_2_SHA256
    m=json.loads(raw)
    assert m["schema"]=="ae46/p7.2.2/qualification/v1"
    return m


def p722_key(value):
    """Independent structural equality oracle; not JSON or Python mixed-type equality."""
    import math
    import struct
    remaining=4096
    def key(v,depth):
        nonlocal remaining
        remaining-=1
        if remaining<0 or depth>16:
            raise ValueError("value budget")
        t=type(v)
        if v is None: return ("null",)
        if t is bool: return ("bool",v)
        if t is int and v.bit_length()<=4096: return ("int",v)
        if t is float and math.isfinite(v): return ("float",struct.pack("!d",v))
        if t is str:
            if len(v)>262144 or any(0xd800<=ord(c)<=0xdfff for c in v):
                raise ValueError("not a Unicode scalar string")
            return ("str",v)
        if t is list: return ("list",tuple(key(x,depth+1) for x in v))
        if t is dict and all(type(k) is str for k in v):
            return ("map",tuple((key(k,depth+1),key(x,depth+1)) for k,x in v.items()))
        raise ValueError("unsupported exact value")
    return key(value,0)


def p722_decode(raw):
    """Strict inverse of the finite canonical tagged syntax, restricted to scalar strings."""
    if type(raw) is not bytes or len(raw)>262144:
        raise ValueError("byte domain")
    try:
        tree=json.loads(raw.decode("ascii"))
    except (ValueError,RecursionError) as exc:
        raise ValueError("invalid wire syntax") from exc
    if json.dumps(tree,ensure_ascii=True,separators=(",",":")).encode("ascii")!=raw:
        raise ValueError("noncanonical wire syntax")
    remaining=4096
    def value(r,depth):
        nonlocal remaining
        remaining-=1
        if remaining<0 or depth>16 or type(r) is not list or not r or type(r[0]) is not str:
            raise ValueError("tag or budget")
        tag=r[0]
        if tag=="null" and len(r)==1: return None
        if len(r)!=2: raise ValueError("arity")
        x=r[1]
        if tag=="bool" and type(x) is bool: return x
        if tag=="str" and type(x) is str:
            p722_key(x)
            return x
        if tag=="int" and type(x) is str:
            i=int(x)
            if str(i)==x and i.bit_length()<=4096: return i
        if tag=="float" and type(x) is str:
            import math
            try:
                f=float.fromhex(x)
            except (ValueError,OverflowError) as exc:
                raise ValueError("invalid float") from exc
            if math.isfinite(f) and f.hex()==x: return f
        if tag=="list" and type(x) is list: return [value(v,depth+1) for v in x]
        if tag=="map" and type(x) is list:
            result={}
            for pair in x:
                if type(pair) is not list or len(pair)!=2: raise ValueError("pair")
                k=value(pair[0],depth+1)
                if type(k) is not str or k in result: raise ValueError("map key")
                result[k]=value(pair[1],depth+1)
            return result
        raise ValueError("invalid tag")
    result=value(tree,0)
    p722_key(result)
    return result


def p722_capture(graph, *, lineage="L", revision=0):
    # Stable synchronous access is an external prerequisite, not proven here.
    p722_key(lineage)
    # Independent extraction from actual object fields; ordered rows, not aliases.
    rows=[[[n.node_id,n.entity_type,n.attributes,n.metadata] for n in graph.nodes],
          [[e.source_id,e.target_id,e.relation_type,e.attributes,e.metadata] for e in graph.edges]]
    expected=p722_key(rows)
    snapshot=p721_capture(graph,lineage=lineage,revision=revision,stable_source=True)
    assert expected==p722_key(p722_decode(snapshot[1]))
    return snapshot


def p722_correspondence(snapshot, rows):
    """Locally supplied version tags; not an attestation from the native adapter."""
    expected=p722_decode(snapshot[1])[1]
    if len(rows)!=len(expected) or {occ for occ,_ in rows}!=set(snapshot[2]):
        return False
    return all(p722_key(row)==p722_key(expected[occ[1]]) for occ,row in rows)


def test_p7_2_2_source_and_predecessor_receipt(record_testsuite_property):
    m=p722_manifest()
    assert m["predecessor_manifest_sha256"]==P7_2_1_CONTRACT_SHA256
    assert m["decision"]=={"OI10":"OPEN","authority":"HOLD","production_change_authorized":False,
        "contract_status":"PROPOSED_TEST_ONLY","relocation_authorized":False,
        "incremental_reuse_authorized":False,"next":"P7.2.3"}
    assert m["source_pins"]==p721_load_contract(ROOT)["source_pins"]
    assert m["reference_domain"]=="Unicode scalar strings only; ordered map; no normalization"
    for path,expected in m["source_pins"].items():
        raw=git(ROOT,"show","HEAD:"+path)
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==expected
    p7_1e_6_pin_sources()
    actual={}
    test_p7_2_1_source_and_contract(lambda name,val: actual.update({name:val}))
    assert set(actual)=={"oi10_p7_2_1_reference_contract"}
    assert p36_commitment("oi10_p7_2_1_reference_contract",next(iter(actual.values())))==m["predecessor_receipt"]
    record_testsuite_property("oi10_p7_2_2_refinement_contract",json.dumps({
        "manifest_sha256":P7_2_2_SHA256,"predecessor_receipt":m["predecessor_receipt"],
        "source_pins":m["source_pins"],"adapter_pins":P7_1E_3_SOURCE_PINS|P7_1E_6_PINS,
        "decision":m["decision"],"reference_domain":m["reference_domain"]},sort_keys=True))


def test_p7_2_2_independent_roundtrip_and_partition():
    values=[None,True,False,0,1,-1,0.0,-0.0,1.0,5e-324,1e308,"","1","é","e\u0301",
            "\U0001f600","\x00","\n",[],{},[1,True],[True,1],{"a":1,"b":2},{"b":2,"a":1}]
    assert len({p722_key(v) for v in values})==len(values)
    assert len({p721_exact_bytes(v) for v in values})==len(values)
    shared=[True,{"x":"\U0001f600"}]
    values.extend([{"z":[shared,shared]},[{"é":-0.0},None]])
    for v in values:
        decoded=p722_decode(p721_exact_bytes(v))
        assert p722_key(decoded)==p722_key(v)
    restored=p722_decode(p721_exact_bytes([shared,shared]))
    assert restored[0] is not restored[1]
    assert p722_key(restored[0])==p722_key(restored[1])


def test_p7_2_2_unicode_collision_and_decoder_refusal():
    scalar="\U0001f600"; surrogate="\ud83d\ude00"
    assert scalar!=surrogate and p721_exact_bytes(scalar)==p721_exact_bytes(surrogate)
    for v in (surrogate,"\ud800","\udfff",{surrogate:1},[surrogate]):
        with _p13_pytest.raises(ValueError): p722_key(v)
    assert p722_decode(p721_exact_bytes(scalar))==scalar
    for raw in (b'["str","\\ud800"]',b'["bool",1]',b'["int","01"]',
        b'["float","-inf"]',b'["float","0x1p+99999"]',b'["float","0x1p+0"]',b'["null",0]',
        b'["map",[[["str","a"],["int","1"]],[["str","a"],["int","2"]]]]',
        b'["map",[[["int","1"],["null"]]]]',b'["unknown",0]',b'["null"] ',
        b'["str","\\u0061"]',b'{}',b'x'*262145):
        with _p13_pytest.raises(ValueError): p722_decode(raw)
    g,_=p721_fixture()
    with _p13_pytest.raises(ValueError): p722_capture(g,lineage=surrogate)
    g.edges[0].attributes["bad"]=surrogate
    with _p13_pytest.raises(ValueError): p722_capture(g)


def test_p7_2_2_actual_consumer_ownership(record_testsuite_property):
    from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
    from audit_engine.semantic_audit.graph.queries import GraphQuery,QueryType
    g,_=p7_1e_3_fixture()
    engine=GraphAnalysisEngine(g,traversal_backend="reference")
    try:
        frozen=p722_capture(g)
        assert p722_capture(engine.graph)==frozen
        engine.execute(GraphQuery("p722-before",QueryType.DEPENDENCY,["a"]))
        g.edges.reverse()
        assert p722_capture(g)!=frozen and p722_capture(engine.graph)==frozen
        engine.execute(GraphQuery("p722-reordered",QueryType.DEPENDENCY,["a"]))
        g.edges[0].metadata["changed"]=True
        with _p13_pytest.raises(RuntimeError,match="canonical_graph_changed:before_analysis"):
            engine.execute(GraphQuery("p722-changed",QueryType.DEPENDENCY,["a"]))
        assert p722_capture(engine.graph)==frozen
    finally:
        engine.close()
    record_testsuite_property("oi10_p7_2_2_consumer_ownership",json.dumps({
        "owned_capture_unchanged":True,"legacy_reorder_accepted":True,
        "ordered_capture_difference":True,"legacy_content_mutation_refused":True,
        "production_guard_changed":False},sort_keys=True))


def test_p7_2_2_actual_adapter_correspondence(record_testsuite_property):
    from audit_engine.semantic_audit.graph.backend.networkx_traversal import NetworkXGraphTraversalEngine
    from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
    cells=[]
    for backend in ("networkx","scipy","igraph"):
        g,rows=p7_1e_3_fixture()
        snapshot=p722_capture(g)
        engine=(NetworkXGraphTraversalEngine(g,verify_parity=True) if backend=="networkx"
                else NativeAdapterGraphTraversalEngine(g,backend,verify_parity=True))
        def observed():
            if backend=="networkx":
                pairs=[(r.occurrence_id,p7_1e_6_edge_record(r)) for r in engine.adapter.iter_native_edge_occurrences()]
            else:
                pairs=[(r["occurrence"],r) for r in engine.adapter.iter_native_edges()]
            return [((snapshot[0],i),[r[k] for k in ("source","target","relation","attributes","metadata")])
                    for i,r in pairs]
        try:
            actual=observed()
            assert p722_correspondence(snapshot,actual) and p722_correspondence(snapshot,actual[::-1])
            assert not p722_correspondence(snapshot,actual[:-1])
            assert not p722_correspondence(snapshot,[actual[0]]+actual[:-1])
            foreign=p722_capture(g,revision=1)
            assert not p722_correspondence(foreign,actual)
            if backend=="networkx":
                live=engine.native_graph.get_edge_data("a","b",0)["attributes"]
            elif backend=="scipy":
                live=engine.adapter.metadata["edges"][0]["attributes"]
            else:
                live=engine.native_graph.es[0]["attributes"]
            args=dict(direction="both",relation_types=["IMPORTS"],max_depth=1)
            expected,_,stopped=p7_1e_3_expected(rows,"both")
            before=engine.walk("a",**args)
            p7_1e_3_assert_walk(before,expected,stopped)
            live["nested"][0]=1
            assert not p722_correspondence(snapshot,observed())
            assert p722_capture(g)==snapshot and p722_capture(engine.graph)==snapshot
            assert engine.walk("a",**args)==before
            live["nested"][0]=True
            assert p722_correspondence(snapshot,observed())
            cells.append({"backend":backend,"occurrences":len(actual),"typed_drift_refused":True,
                          "legacy_parity_accepted":True,"source_and_owned_unchanged":True})
        finally:
            close=getattr(engine,"close",None)
            if callable(close): close()
    record_testsuite_property("oi10_p7_2_2_adapter_correspondence",json.dumps({
        "cells":cells,"version_binding":"local test context, not native attestation",
        "production_adapter_changed":False},sort_keys=True))


# P7.2.3: disposition of a proposed design, not production authority.
P7_2_3_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.3-Design-Disposition-51410413739.json"
P7_2_3_SHA256 = "39305abdc760ee30149b78bfc54d366dc48d86170e1013a8af99e4d0cdcedb8a"


def p723_manifest():
    raw=(ROOT/P7_2_3_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_2_3_SHA256
    result=json.loads(raw)
    assert result["schema"]=="ae46/p7.2.3/design-disposition/v1"
    return result


def test_p7_2_3_disposition_and_accepted_receipts(record_testsuite_property):
    m=p723_manifest()
    f3=p71f3_load_manifest(ROOT)
    assert m["predecessor_manifest_sha256"]==P7_2_2_SHA256
    assert m["qualification_status"]==f3["qualification_status"]
    assert m["residual_status"]=={k:v["status"] for k,v in f3["residuals"].items()}
    assert m["other_residuals"]==f3["other_residuals"]
    assert m["decision"]["authority"]=="HOLD" and m["decision"]["OI10"]=="OPEN"
    assert all(m["decision"][k] is False for k in (
        "production_change_authorized","relocation_authorized","incremental_reuse_authorized"))
    assert m["decision"]["contract_status"]=="PROPOSED_TEST_ONLY"
    assert m["decision"]["next"]=="P7.2.4" and m["decision"]["following"]=="P7.2.5"
    assert m["design"]["C01"]=="SELECT_CONTROLLED_EXCLUSIVE_CAPTURE_FOR_PROTOTYPE"
    assert m["design"]["C02"]=="SELECT_REFINED_TYPED_ORDERED_SCALAR_DOMAIN_FOR_PROTOTYPE"
    assert m["design"]["C03"]=="SELECT_VERSION_BOUND_EXACT_OCCURRENCE_INTERFACE_FOR_PROTOTYPE"
    assert m["design"]["alternatives"]=={
        "caller_assertion":"REJECT_AS_ATTESTATION","double_read":"REJECT_AS_ATOMICITY_PROOF",
        "uncoordinated_mutable_graph":"REFUSE","controlled_exclusive_source":"SELECT_FOR_PROTOTYPE",
        "immutable_source":"FUTURE_COMPATIBLE"}
    actual={}
    # Re-execute the actual predecessor emitters (including real adapters)
    # with a private collector. Original CI evidence properties are unmodified.
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_2_2_source_and_predecessor_receipt(collect)
    test_p7_2_2_actual_consumer_ownership(collect)
    test_p7_2_2_actual_adapter_correspondence(collect)
    assert actual==m["predecessor_receipts"]
    record_testsuite_property("oi10_p7_2_3_design_disposition",json.dumps({
        "manifest_sha256":P7_2_3_SHA256,"predecessor_receipts":actual,
        "design":m["design"],"decision":m["decision"],
        "retained_qualification_status":m["qualification_status"],
        "retained_residual_status":m["residual_status"]},sort_keys=True))


def test_p7_2_3_deterministic_torn_double_observation(record_testsuite_property):
    # Explicit read/write schedule over actual graph fields. This is not a
    # claim to instrument p721_capture or prove any runtime thread interleaving.
    from copy import deepcopy
    g,_=p721_fixture()
    n=g.nodes[0]; e=g.edges[0]
    def writer(epoch):
        # Both assignments form one logical writer transaction, not a Python
        # atomic operation. Only completed writer states are admitted here.
        n.metadata["epoch"]=epoch
        e.metadata["epoch"]=epoch
    def node_rows():
        return deepcopy([[x.node_id,x.entity_type,x.attributes,x.metadata] for x in g.nodes])
    def edge_rows():
        return deepcopy([[x.source_id,x.target_id,x.relation_type,x.attributes,x.metadata] for x in g.edges])
    writer(0); committed0=p722_capture(g)
    writer(1); committed1=p722_capture(g)
    # Reader ignores the writer's logical boundary. Repeat the same schedule
    # after restoring state 0 (ABA); both observations can agree falsely.
    samples=[]
    for _ in range(2):
        writer(0); left=node_rows()
        writer(1); right=edge_rows()
        assert left[0][3]["epoch"]==0 and right[0][4]["epoch"]==1
        samples.append(p721_exact_bytes([left,right]))
    assert samples[0]==samples[1]
    assert p722_decode(samples[0])[0][0][3]["epoch"]==0
    assert p722_decode(samples[0])[1][0][4]["epoch"]==1
    assert samples[0] not in {committed0[1],committed1[1]}
    assert p722_capture(g)==committed1
    record_testsuite_property("oi10_p7_2_3_torn_observation",json.dumps({
        "completed_writer_epochs":[0,1],"observed_epoch_pairs":[[0,1],[0,1]],
        "two_reads_equal":True,"equals_completed_writer_state":False,
        "scope":"deterministic split-read model over actual graph fields",
        "runtime_concurrency_proven":False},sort_keys=True))


def test_p7_2_3_version_context_is_not_revision_issuance(record_testsuite_property):
    g,_=p721_fixture()
    initial=p722_capture(g,lineage="L",revision=7)
    same=p722_capture(g,lineage="L",revision=7)
    g.nodes[0].metadata["epoch"]=1
    changed=p722_capture(g,lineage="L",revision=7)
    older=p722_capture(g,lineage="L",revision=6)
    assert initial==same
    assert initial[0][:2]==changed[0][:2] and initial[0][2]!=changed[0][2]
    assert older[0][1]<changed[0][1] and older[1]==changed[1]
    assert not set(initial[2])&set(changed[2])
    # The reference capture permits conflicting and decreasing caller context.
    # A controlled issuer must separately enforce one content per revision.
    record_testsuite_property("oi10_p7_2_3_revision_context_gap",json.dumps({
        "identical_capture_idempotent":True,"conflicting_same_revision_accepted_by_reference":True,
        "decreasing_revision_accepted_by_reference":True,"occurrences_scoped_to_distinct_full_versions":True,
        "production_issuer_implemented":False},sort_keys=True))


def p723_route(source_mode,revision_mode,adapter_mode):
    """Test-only decision classification, not a mechanism enforcing these claims."""
    if source_mode not in ("exclusive_owned","immutable"):
        return "REFUSE_SOURCE"
    if revision_mode not in ("new_revision","identical_retry"):
        return "REFUSE_REVISION"
    if adapter_mode not in ("none","exact_bound"):
        return "REFUSE_PROJECTION"
    return "ELIGIBLE_PROTOTYPE_ONLY"


def test_p7_2_3_design_admission_truth_table(record_testsuite_property):
    from itertools import product
    rows=[]
    source=("exclusive_owned","immutable","borrowed","caller_asserted","double_read","unknown")
    revision=("new_revision","identical_retry","same_revision_conflict","stale","unknown")
    adapter=("none","exact_bound","local_tag_only","typed_drift","missing_occurrence","unknown")
    for s,r,a in product(source,revision,adapter):
        outcome=p723_route(s,r,a)
        rows.append([s,r,a,outcome])
    eligible={(s,r,a) for s,r,a,o in rows if o=="ELIGIBLE_PROTOTYPE_ONLY"}
    assert eligible==set(product(source[:2],revision[:2],adapter[:2]))
    assert Counter(o for _,_,_,o in rows)=={
        "REFUSE_SOURCE":120,"REFUSE_REVISION":36,"REFUSE_PROJECTION":16,
        "ELIGIBLE_PROTOTYPE_ONLY":8}
    assert p723_route("exclusive_owned","new_revision","local_tag_only")=="REFUSE_PROJECTION"
    assert p723_route("caller_asserted","new_revision","exact_bound")=="REFUSE_SOURCE"
    record_testsuite_property("oi10_p7_2_3_admission_truth_table",json.dumps({
        "cells":rows,"eligible_prototype_only":len(eligible),
        "operational_enforcement_proven":False,"production_authorized":False},sort_keys=True))


# P7.2.4: isolated owned-state and revision-issuer prototype, never imported by production.
P7_2_4_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.4-Controlled-Capture-Prototype-51515610496.json"
P7_2_4_SHA256 = "b18dc9f2a5ac13f0c210cb5c6ee95f508c55ebde5f8850ac78cb3d7430188523"


def p724_manifest():
    raw=(ROOT/P7_2_4_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_2_4_SHA256
    m=json.loads(raw)
    assert m["schema"]=="ae46/p7.2.4/controlled-capture-prototype/v1"
    return m


def p724_graph(raw):
    """Decode owned immutable bytes into a fresh mutable value graph."""
    from graph_engine.model.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
    rows=p722_decode(raw)
    if type(rows) is not list or len(rows)!=2 or any(type(r) is not list for r in rows):
        raise ValueError("graph rows")
    nodes,edges=rows
    if any(type(r) is not list or len(r)!=4 for r in nodes) or any(
        type(r) is not list or len(r)!=5 for r in edges):
        raise ValueError("record shape")
    return SemanticGraph([SemanticNode(*r) for r in nodes],[SemanticEdge(*r) for r in edges])


def p724_snapshot(raw,lineage,revision):
    if type(raw) is not bytes:
        raise ValueError("immutable canonical bytes required")
    result=p722_capture(p724_graph(raw),lineage=lineage,revision=revision)
    if result[1]!=raw:
        raise ValueError("noncanonical graph")
    return result


def p724_version(v):
    if (type(v) is not tuple or len(v)!=3 or type(v[0]) is not str
            or type(v[1]) is not int or v[1]<0 or type(v[2]) is not str
            or len(v[2])!=64 or any(c not in "0123456789abcdef" for c in v[2])):
        raise ValueError("invalid expected version")
    p722_key(v[0])
    return v


class P724Owner:
    """Trusted-code prototype: immutable state; one mutable working copy per checkout.

    Lock protects this owner's state, not an externally mutable graph or another
    registry. No user mutator callback is invoked while the state lock is held.
    """
    def __init__(self,lineage,raw):
        from threading import RLock
        self._lock=RLock()
        self._lineage=lineage
        self._current=p724_snapshot(raw,lineage,0)
        self._last_parent=None

    def capture(self):
        with self._lock:
            return self._current

    def checkout(self):
        snapshot=self.capture()
        return snapshot[0],p724_graph(snapshot[1])

    def commit(self,expected,revision,raw):
        p724_version(expected)
        if type(revision) is not int or revision<0:
            raise ValueError("invalid requested revision")
        # Validate a detached immutable candidate before taking the state lock.
        # No mutable object/callback can cross into the owned state.
        candidate=p724_snapshot(raw,self._lineage,revision)
        with self._lock:
            current=self._current
            if revision==current[0][1] and expected==self._last_parent:
                if raw!=current[1]:
                    raise ValueError("conflicting retry")
                return current
            if expected!=current[0]:
                raise ValueError("stale or foreign expected version")
            if revision!=current[0][1]+1:
                raise ValueError("revision must be next")
            self._last_parent=current[0]
            self._current=candidate
            return candidate


class P724Registry:
    """Explicit process-local issuer scope; no global or durable uniqueness claim."""
    def __init__(self):
        from threading import Lock
        self._lock=Lock()
        self._owners={}

    def open(self,lineage,raw):
        candidate=P724Owner(lineage,raw)
        with self._lock:
            if lineage in self._owners:
                raise ValueError("lineage already issued")
            self._owners[lineage]=candidate
            return candidate


def p724_fixture():
    g,_=p721_fixture()
    raw=p722_capture(g)[1]
    return P724Registry(),g,raw


def test_p7_2_4_predecessor_and_scope(record_testsuite_property):
    m=p724_manifest()
    old=p723_manifest()
    assert m["predecessor_manifest_sha256"]==P7_2_3_SHA256
    for k in ("qualification_status","residual_status","other_residuals"):
        assert m[k]==old[k]
    assert m["decision"]=={"OI10":"OPEN","authority":"HOLD","production_change_authorized":False,
        "relocation_authorized":False,"incremental_reuse_authorized":False,
        "contract_status":"PROPOSED_TEST_ONLY","next":"P7.2.5"}
    actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_2_3_disposition_and_accepted_receipts(collect)
    test_p7_2_3_deterministic_torn_double_observation(collect)
    test_p7_2_3_version_context_is_not_revision_issuance(collect)
    test_p7_2_3_design_admission_truth_table(collect)
    assert actual==m["predecessor_receipts"]
    record_testsuite_property("oi10_p7_2_4_prototype_scope",json.dumps({
        "manifest_sha256":P7_2_4_SHA256,"predecessor_receipts":actual,
        "scope":m["scope"],"decision":m["decision"]},sort_keys=True))


def test_p7_2_4_owned_bytes_and_detached_working_graphs(record_testsuite_property):
    registry,g,raw=p724_fixture()
    owner=registry.open("L",raw); initial=owner.capture()
    with _p13_pytest.raises(ValueError):registry.open("L",raw)
    with _p13_pytest.raises(ValueError):registry.open("borrowed",g)
    with _p13_pytest.raises(ValueError):registry.open("mutable",bytearray(raw))
    v,a=owner.checkout();w,b=owner.checkout()
    assert v==w==initial[0] and a is not b
    assert a.edges[0] is not a.edges[2] # value occurrence identity, not alias topology
    g.nodes[0].attributes["nested"].append("external")
    a.edges[0].attributes["nested"].append("working")
    assert p722_capture(b)==initial and owner.capture()==initial
    assert p722_capture(a)[1]!=initial[1]
    candidate=p722_capture(a)[1]
    committed=owner.commit(v,1,candidate)
    a.nodes.reverse();a.edges[0].attributes["nested"].append("later")
    assert owner.capture()==committed and committed[1]==candidate
    assert initial[1]==raw and not set(initial[2])&set(committed[2])
    assert p722_capture(owner.checkout()[1])[1]==candidate
    assert all(type(x) is tuple for x in committed[2]) and type(committed[1]) is bytes
    record_testsuite_property("oi10_p7_2_4_owned_state",json.dumps({
        "external_mutation_isolated":True,"working_copy_isolated":True,"old_capture_unchanged":True,
        "duplicate_lineage_refused_within_registry":True,"borrowed_graph_and_mutable_bytes_refused":True,
        "value_occurrences_preserved":True,"stable_external_handoff_proven":False},sort_keys=True))


def test_p7_2_4_revision_cas_retry_and_rollback(record_testsuite_property):
    registry,_,raw=p724_fixture();owner=registry.open("L",raw)
    zero=owner.capture();v,g=owner.checkout();g.nodes[0].metadata["epoch"]=1
    data=p722_capture(g)[1];one=owner.commit(v,1,data)
    assert owner.commit(v,1,data)==one
    bad=(("conflict",v,1,raw),("stale",v,2,data),("skip",one[0],3,data),
         ("decrease",one[0],0,data),("boolean",one[0],True,data),
         ("foreign",("M",1,one[0][2]),2,data),
         ("typed_expected",("L",True,one[0][2]),2,data),
         ("malformed",one[0],2,b'["null"]'),
         ("noncanonical",one[0],2,data+b" "),
         ("mutable",one[0],2,bytearray(data)))
    for _,expected,revision,value in bad:
        with _p13_pytest.raises(ValueError):owner.commit(expected,revision,value)
        assert owner.capture()==one
    # Valid value syntax but dangling edge fails structural admission.
    rows=p722_decode(data);rows[0].pop()
    with _p13_pytest.raises(ValueError):owner.commit(one[0],2,p721_exact_bytes(rows))
    assert owner.capture()==one
    two=owner.commit(one[0],2,data)
    assert two[0][1]==2 and two[1]==one[1] and two[0]!=one[0]
    assert owner.commit(one[0],2,data)==two
    with _p13_pytest.raises(ValueError):owner.commit(v,1,data)
    assert owner.capture()==two and zero[1]==raw
    record_testsuite_property("oi10_p7_2_4_revision_cas",json.dumps({
        "refused": [x[0] for x in bad]+["dangling_edge","historical_retry"],
        "issued_revisions":[0,1,2],"exact_current_retry":True,
        "same_content_new_revision_distinct":True,"no_failed_state_change":True,
        "durability_proven":False},sort_keys=True))


def test_p7_2_4_coordinated_reader_writer(record_testsuite_property):
    from threading import Thread,Event
    from queue import Queue
    registry,_,raw=p724_fixture();owner=registry.open("L",raw)
    zero=owner.capture();v,g=owner.checkout()
    g.nodes[0].metadata["epoch"]=1
    g.edges[0].metadata["epoch"]=1
    candidate=p722_capture(g)[1]
    probe=Event();results=Queue()
    def reader():
        try:
            # Show that the actual owner lock is held by another thread.
            acquired=owner._lock.acquire(blocking=False)
            if acquired:
                owner._lock.release()
                raise AssertionError("reader acquired writer lock")
            probe.set()
            results.put(("ok",owner.capture()))
        except BaseException as exc:
            probe.set();results.put(("error",exc))
    worker=Thread(target=reader,daemon=True)
    with owner._lock:
        worker.start()
        assert probe.wait(10),"reader lock probe timed out"
        one=owner.commit(v,1,candidate)
    worker.join(10);assert not worker.is_alive()
    status,observed=results.get_nowait()
    assert status=="ok",observed
    assert observed==one and observed!=zero
    decoded=p722_decode(observed[1])
    assert (decoded[0][0][3]["epoch"],decoded[1][0][4]["epoch"])==(1,1)
    record_testsuite_property("oi10_p7_2_4_coordinated_capture",json.dumps({
        "actual_lock_probe_refused":True,"reader_after_writer_commit_matches":True,
        "observed_epoch_pair":[1,1],"old_capture_unchanged":zero[1]==raw,
        "timing_used_only_as_liveness_bound":True,"distributed_atomicity_proven":False},sort_keys=True))


def test_p7_2_4_two_writers_one_revision(record_testsuite_property):
    from threading import Barrier,Thread
    from queue import Queue
    registry,_,raw=p724_fixture();owner=registry.open("L",raw)
    initial=owner.capture()
    values=[]
    for epoch in (1,2):
        v,g=owner.checkout();assert v==initial[0]
        g.nodes[0].metadata["epoch"]=epoch
        values.append(p722_capture(g)[1])
    rendezvous=Barrier(3,timeout=10);results=Queue()
    def writer(data):
        try:
            rendezvous.wait()
            result=owner.commit(initial[0],1,data)
            results.put(("committed",result))
        except ValueError as exc:
            results.put(("refused",str(exc)))
        except BaseException as exc:
            results.put(("error",exc))
    workers=[Thread(target=writer,args=(data,),daemon=True) for data in values]
    for worker in workers:worker.start()
    rendezvous.wait()
    for worker in workers:worker.join(10);assert not worker.is_alive()
    outcomes=[results.get_nowait(),results.get_nowait()]
    assert Counter(status for status,_ in outcomes)=={"committed":1,"refused":1},outcomes
    winner=next(x for status,x in outcomes if status=="committed")
    assert next(x for status,x in outcomes if status=="refused")=="conflicting retry"
    assert winner==owner.capture() and winner[1] in values and winner[0][1]==1
    assert owner.commit(initial[0],1,winner[1])==winner
    record_testsuite_property("oi10_p7_2_4_competing_writers",json.dumps({
        "attempts":2,"committed":1,"conflicting_retry_refused":1,
        "valid_winner":True,"winner_identity_intentionally_not_pinned":True,
        "exact_retry":True,"process_local_scope":True},sort_keys=True))


# P7.2.5: version-bound local adapter prototype; no production route changes.
P7_2_5_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2.5-Version-Bound-Adapter-Qualification-51517610966.json"
P7_2_5_SHA256 = "7e924b04e21f36066ceb21e60bf319038234338558dca758542392591e272446"


def p725_manifest():
    raw=(ROOT/P7_2_5_MANIFEST).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==P7_2_5_SHA256
    m=json.loads(raw)
    assert m["schema"]=="ae46/p7.2.5/version-bound-adapter-qualification/v1"
    return m


def p725_check_rows(snapshot,nodes,edges):
    """Exact typed rows, strict identity, independent of native enumeration order."""
    expected_nodes,expected_edges=p722_decode(snapshot[1])
    by_id={row[0]:row for row in expected_nodes}
    seen=set()
    for row in nodes:
        if type(row) is not list or len(row)!=4 or type(row[0]) is not str:
            raise ValueError("node row")
        key=row[0]
        if key in seen or key not in by_id or p722_key(row)!=p722_key(by_id[key]):
            raise ValueError("node correspondence")
        seen.add(key)
    if seen!=set(by_id):
        raise ValueError("node coverage")
    ordinals=set()
    for version,i,row in edges:
        if (p724_version(version)!=snapshot[0] or type(i) is not int
                or i not in range(len(expected_edges)) or i in ordinals):
            raise ValueError("edge occurrence binding")
        if p722_key(row)!=p722_key(expected_edges[i]):
            raise ValueError("edge typed correspondence")
        ordinals.add(i)
    if ordinals!=set(range(len(expected_edges))):
        raise ValueError("edge coverage")


class P725BoundAdapter:
    """Trusted, synchronous local wrapper; labels belong to owner, not native attestation."""
    def __init__(self,owner,backend):
        from threading import RLock
        from audit_engine.semantic_audit.graph.backend.networkx_traversal import NetworkXGraphTraversalEngine
        from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
        if type(owner) is not P724Owner or backend not in ("networkx","scipy","igraph"):
            raise ValueError("unqualified owner or backend")
        self._lock=RLock()
        self._owner=owner
        self._snapshot=owner.capture()
        self._backend=backend
        self._engine=None
        self._closed=False
        graph=p724_graph(self._snapshot[1])
        try:
            self._engine=(NetworkXGraphTraversalEngine(graph,verify_parity=True)
                if backend=="networkx" else NativeAdapterGraphTraversalEngine(graph,backend,verify_parity=True))
            self._verify(self._owner,self._snapshot[0])
        except BaseException:
            self.close()
            raise

    def _rows(self):
        adapter=self._engine.adapter
        version=self._snapshot[0]
        if self._backend=="networkx":
            nodes=[[r.node_id,r.entity_type,r.attributes,r.metadata] for r in adapter.iter_native_nodes()]
            pairs=[(r.occurrence_id,p7_1e_6_edge_record(r)) for r in adapter.iter_native_edge_occurrences()]
        else:
            # Do not let igraph int coercion or SciPy mixed-type sidecar
            # equality hide a raw ordinal type change.
            if self._backend=="igraph":
                for edge in self._engine.native_graph.es:
                    i=edge["semantic_occurrence"]
                    if type(i) is not int or adapter._edge_ids.get(i)!=edge.index:
                        raise ValueError("native occurrence identity")
            else:
                for records in (adapter.relations,adapter.metadata["edges"]):
                    for i,row in enumerate(records):
                        if type(row.get("occurrence")) is not int or row["occurrence"]!=i:
                            raise ValueError("native occurrence identity")
            nodes=[[r[k] for k in ("id","type","attributes","metadata")] for r in adapter.iter_native_nodes()]
            pairs=[(r["occurrence"],r) for r in adapter.iter_native_edges()]
        edges=[(version,i,[r[k] for k in ("source","target","relation","attributes","metadata")]) for i,r in pairs]
        return nodes,edges

    def _verify(self,owner,version):
        if self._closed:
            raise ValueError("closed projection")
        if owner is not self._owner or p724_version(version)!=self._snapshot[0]:
            raise ValueError("foreign owner or version")
        if owner.capture()!=self._snapshot:
            raise ValueError("stale projection")
        # Canonical owned order and native occurrence payloads are separate checks.
        if p722_capture(self._engine.graph,lineage=version[0],revision=version[1])!=self._snapshot:
            raise ValueError("canonical projection changed")
        p725_check_rows(self._snapshot,*self._rows())

    def walk(self,owner,version,start):
        with self._lock:
            self._verify(owner,version)
            result=self._engine.walk(start,direction="both",relation_types=["IMPORTS"],max_depth=1)
            self._verify(owner,version)
            # Last currentness observation, not an atomic publication permit.
            if owner.capture()!=self._snapshot:
                raise ValueError("stale projection")
            return version,result

    def close(self):
        with self._lock:
            if self._closed:return
            self._closed=True
            engine=self._engine
            self._engine=None
            close=getattr(engine,"close",None)
            if callable(close):close()


def p725_fixture():
    graph,rows=p7_1e_3_fixture()
    raw=p722_capture(graph)[1]
    return P724Registry().open("L",raw),rows


def test_p7_2_5_predecessor_and_disposition(record_testsuite_property):
    m=p725_manifest();old=p724_manifest()
    assert m["predecessor_manifest_sha256"]==P7_2_4_SHA256
    for k in ("qualification_status","residual_status","other_residuals"):
        assert m[k]==old[k]
    assert m["scope"]["backends"]==["networkx","scipy","igraph"]
    assert m["decision"]=={"OI10":"OPEN","authority":"HOLD","production_change_authorized":False,
        "relocation_authorized":False,"incremental_reuse_authorized":False,
        "contract_status":"PROPOSED_TEST_ONLY","bounded_p7_2":"SUFFICIENT_FOR_PILOT_SPECIFICATION_IF_CI_ACCEPTED",
        "next":"P7.3.1","following_scope":"bounded production pilot specification and entry/rollback gates; not automatic activation"}
    actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_2_4_predecessor_and_scope(collect)
    test_p7_2_4_owned_bytes_and_detached_working_graphs(collect)
    test_p7_2_4_revision_cas_retry_and_rollback(collect)
    test_p7_2_4_coordinated_reader_writer(collect)
    test_p7_2_4_two_writers_one_revision(collect)
    assert actual==m["predecessor_receipts"]
    record_testsuite_property("oi10_p7_2_5_adapter_disposition",json.dumps({
        "manifest_sha256":P7_2_5_SHA256,"predecessor_receipts":actual,
        "scope":m["scope"],"decision":m["decision"]},sort_keys=True))


def test_p7_2_5_actual_version_bound_native_walk(record_testsuite_property):
    cells=[]
    for backend in ("networkx","scipy","igraph"):
        owner,rows=p725_fixture();snapshot=owner.capture()
        wrapper=P725BoundAdapter(owner,backend)
        try:
            engine=wrapper._engine
            before=engine.native_execution_counter_snapshot()
            v,result=wrapper.walk(owner,snapshot[0],"a")
            after=engine.native_execution_counter_snapshot()
            expected,incident,stopped=p7_1e_3_expected(rows,"both")
            p7_1e_3_assert_walk(result,expected,stopped)
            assert v==snapshot[0] and owner.capture()==snapshot
            assert after["native_adjacency_lookups"]-before["native_adjacency_lookups"]==1
            assert after["native_edge_occurrences_read"]-before["native_edge_occurrences_read"]==incident
            assert after["parity_verified_queries"]-before["parity_verified_queries"]==1
            nodes,edges=wrapper._rows()
            assert len(nodes)==4 and len(edges)==6
            p725_check_rows(snapshot,nodes[::-1],edges[::-1])
            cells.append([backend,len(nodes),len(edges),incident,len(result.steps)])
        finally:wrapper.close()
    record_testsuite_property("oi10_p7_2_5_native_walk",json.dumps({
        "cells":cells,"independent_finite_oracle":True,"version_bound_to_owner":True,
        "publication_authority":False},sort_keys=True))


def test_p7_2_5_occurrence_and_node_refusal_matrix(record_testsuite_property):
    from copy import deepcopy
    owner,_=p725_fixture();snapshot=owner.capture()
    nodes,edges=p722_decode(snapshot[1])
    version=snapshot[0]
    rows=[(version,i,row) for i,row in enumerate(edges)]
    p725_check_rows(snapshot,nodes,rows)
    foreign=("M",version[1],version[2])
    wrongrev=(version[0],version[1]+1,version[2])
    typed=deepcopy(rows);typed[0][2][3]["nested"][0]=1
    badnode=deepcopy(nodes);badnode[0][2]["new"]=True
    cases=[
        ("missing_node",nodes[:-1],rows),("duplicate_node",nodes+[nodes[0]],rows),
        ("node_payload",badnode,rows),("missing_edge",nodes,rows[:-1]),
        ("duplicate_edge",nodes,rows+[rows[0]]),
        ("foreign_version",nodes,[(foreign,0,edges[0])]+rows[1:]),
        ("wrong_revision",nodes,[(wrongrev,0,edges[0])]+rows[1:]),
        ("boolean_ordinal",nodes,[(version,False,edges[0])]+rows[1:]),
        ("typed_payload",nodes,typed)]
    for _,n,e in cases:
        with _p13_pytest.raises(ValueError):p725_check_rows(snapshot,n,e)
    record_testsuite_property("oi10_p7_2_5_row_refusal",json.dumps({
        "refused":[k for k,_,_ in cases],"scope":"independent synthetic row boundary controls",
        "native_enumeration_order_irrelevant":True},sort_keys=True))


def test_p7_2_5_actual_native_drift_and_cleanup(record_testsuite_property):
    cells=[]
    for backend in ("networkx","scipy","igraph"):
        owner,_=p725_fixture();snapshot=owner.capture();wrapper=P725BoundAdapter(owner,backend)
        engine=wrapper._engine
        close=getattr(engine,"close",None);closed=[]
        if callable(close):
            def counted_close():
                closed.append(True);close()
            engine.close=counted_close
        try:
            if backend=="networkx":
                live=engine.native_graph.get_edge_data("a","b",0)["attributes"]
                node=engine.native_graph.nodes["a"]["attributes"]
            elif backend=="scipy":
                live=engine.adapter.metadata["edges"][0]["attributes"]
                node=engine.adapter.metadata["nodes"]["a"]["attributes"]
            else:
                live=engine.native_graph.es[0]["attributes"]
                node=engine.native_graph.vs[0]["attributes"]
            before=engine.native_execution_counter_snapshot()
            live["nested"][0]=1
            with _p13_pytest.raises(ValueError,match="edge typed correspondence"):
                wrapper.walk(owner,snapshot[0],"a")
            live["nested"][0]=True
            node["drift"]=True
            with _p13_pytest.raises(ValueError,match="node correspondence"):
                wrapper.walk(owner,snapshot[0],"a")
            node.pop("drift")
            if backend=="networkx":
                ordinal=engine.native_graph.get_edge_data("a","b",0);key="__ae32_semantic_edge_occurrence__"
            elif backend=="scipy":
                ordinal=engine.adapter.metadata["edges"][0];key="occurrence"
            else:
                ordinal=engine.native_graph.es[0];key="semantic_occurrence"
            ordinal[key]=False
            with _p13_pytest.raises(ValueError):wrapper.walk(owner,snapshot[0],"a")
            ordinal[key]=0
            if backend=="networkx":engine.native_graph.remove_edge("a","b",0)
            elif backend=="scipy":engine.native_graph.data[0]+=1
            else:engine.native_graph.delete_edges(0)
            # The actual adapter may refuse its corrupted structure before the
            # independent row checker sees it; no native walk may execute.
            with _p13_pytest.raises(ValueError):
                wrapper.walk(owner,snapshot[0],"a")
            assert engine.native_execution_counter_snapshot()==before
            assert owner.capture()==snapshot
        finally:
            wrapper.close();wrapper.close()
        assert len(closed)==int(callable(close))
        assert wrapper._engine is None
        with _p13_pytest.raises(ValueError,match="closed projection"):
            wrapper.walk(owner,snapshot[0],"a")
        cells.append([backend,"typed_edge","node_payload","typed_ordinal","native_structure","closed"])
    record_testsuite_property("oi10_p7_2_5_native_drift_cleanup",json.dumps({
        "cells":cells,"all_refused_before_native_walk":True,"owner_unchanged":True,
        "engine_close_called_once_where_exposed":True,"worker_cleanup_proven":False},sort_keys=True))


def test_p7_2_5_stale_foreign_and_mid_operation_refusal(record_testsuite_property):
    cells=[]
    for backend in ("networkx","scipy","igraph"):
        owner,_=p725_fixture();snapshot=owner.capture()
        # Separate registry can issue the identical tuple. Owner identity must
        # still distinguish the scope, not merely equality of the token.
        foreign=P724Registry().open("L",snapshot[1])
        assert foreign.capture()==snapshot and foreign is not owner
        wrapper=P725BoundAdapter(owner,backend);engine=wrapper._engine
        try:
            before=engine.native_execution_counter_snapshot()
            with _p13_pytest.raises(ValueError,match="foreign owner or version"):
                wrapper.walk(foreign,snapshot[0],"a")
            with _p13_pytest.raises(ValueError,match="foreign owner or version"):
                wrapper.walk(owner,("L",1,snapshot[0][2]),"a")
            assert engine.native_execution_counter_snapshot()==before
            native_walk=engine.walk
            def advancing_walk(*args,**kwargs):
                actual=native_walk(*args,**kwargs)
                owner.commit(snapshot[0],1,snapshot[1])
                return actual
            engine.walk=advancing_walk
            # Deterministic transition after actual native work, before return;
            # no claim to simulate arbitrary thread interleavings.
            with _p13_pytest.raises(ValueError,match="stale projection"):
                wrapper.walk(owner,snapshot[0],"a")
            engine.walk=native_walk
            mid=engine.native_execution_counter_snapshot()
            assert mid["parity_verified_queries"]==before["parity_verified_queries"]+1
            current=owner.capture()
            assert current[1]==snapshot[1] and current[0]!=snapshot[0]
            with _p13_pytest.raises(ValueError,match="stale projection"):
                wrapper.walk(owner,snapshot[0],"a")
            assert engine.native_execution_counter_snapshot()==mid
        finally:wrapper.close()
        fresh=P725BoundAdapter(owner,backend)
        try:
            assert fresh.walk(owner,current[0],"a")[0]==current[0]
        finally:fresh.close()
        cells.append([backend,"foreign_owner","foreign_version","mid_operation_advance","stale","fresh_rebuild"])
    record_testsuite_property("oi10_p7_2_5_currentness",json.dumps({
        "cells":cells,"same_bytes_new_revision_stale":True,"native_work_executed_before_post_refusal":True,
        "no_atomic_publication_guarantee":True},sort_keys=True))


# P7.2 bounded closure and P7.3.1 production pilot specification.
P7_2_CLOSURE_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.2-Consolidated-Bounded-Closure-51519849838.json"
P7_2_CLOSURE_SHA256 = "440c1d1b6598fa41a6a38396c3b91f2dc4c7ddf84c70f068a29d7e9759c88e3c"
P7_3_1_MANIFEST = "docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.1-Pilot-Specification-51519849838.json"
P7_3_1_SHA256 = "c8fbdfd851f8bcf3f50427bc812f41a65b3bbe024779e74fa0d8faf877ddf03e"


def p731_load(path,digest,schema):
    raw=(ROOT/path).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==digest
    m=json.loads(raw)
    assert m["schema"]==schema
    return m


def test_p7_2_bounded_closure_receipts(record_testsuite_property):
    m=p731_load(P7_2_CLOSURE_MANIFEST,P7_2_CLOSURE_SHA256,"ae46/p7.2/bounded-closure/v1")
    f3=p71f3_load_manifest(ROOT)
    assert m["qualification_status"]==f3["qualification_status"]
    assert m["residual_status"]=={k:v["status"] for k,v in f3["residuals"].items()}
    assert m["other_residuals"]==f3["other_residuals"]
    assert m["decision"]=={"P7_2":"CLOSED_BOUNDED_PROTOTYPE","OI10":"OPEN","authority":"HOLD",
        "production_change_authorized":False,"relocation_authorized":False,
        "incremental_reuse_authorized":False,"next":"P7.3.1"}
    assert m["exit"]=={"C01":"BOUNDED_TEST_PROTOTYPE_ACCEPTED","C02":"BOUNDED_TEST_PROTOTYPE_ACCEPTED",
        "C03":"BOUNDED_THREE_BACKEND_ONE_HOP_PROTOTYPE_ACCEPTED",
        "production":"NOT_AUTHORIZED","operational":"NOT_ESTABLISHED"}
    # Exact stage receipt chain, with live replay of the final stage. Its
    # predecessor emitter recursively verifies the prior stage emitters.
    p2=p722_manifest();p3=p723_manifest();p4=p724_manifest();p5=p725_manifest()
    receipts={"oi10_p7_2_1_reference_contract":p2["predecessor_receipt"]}
    for previous in (p3,p4,p5):
        assert not set(receipts)&set(previous["predecessor_receipts"])
        receipts.update(previous["predecessor_receipts"])
    actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_2_5_predecessor_and_disposition(collect)
    test_p7_2_5_actual_version_bound_native_walk(collect)
    test_p7_2_5_occurrence_and_node_refusal_matrix(collect)
    test_p7_2_5_actual_native_drift_and_cleanup(collect)
    test_p7_2_5_stale_foreign_and_mid_operation_refusal(collect)
    assert not set(receipts)&set(actual)
    receipts.update(actual)
    assert len(receipts)==18 and receipts==m["receipts"]
    assert [row[0] for row in m["phases"]]==[f"P7.2.{i}" for i in range(1,6)]
    assert [row[3] for row in m["phases"]]==[3715,3720,3724,3729,3734]
    # Historical inverses are independently reconstructed by the cumulative
    # gate in the same profile: its exact predecessor constants must agree.
    gate=ast.parse((ROOT/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py").read_text())
    constants={}
    for node in gate.body:
        if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name):
            name=node.targets[0].id
            if name in {f"OI10_P7_2_{i}_PREDECESSOR_TREE" for i in range(1,6)}:
                constants[name]=ast.literal_eval(node.value)
    keys=["oi10_p7_2_1_reconstructed_lineage_tree"]+[
        f"oi10_p7_2_{i}_reconstructed_p7_2_{i-1}_tree" for i in range(2,6)]
    assert m["inverse"]=={k:constants[f"OI10_P7_2_{i}_PREDECESSOR_TREE"] for i,k in enumerate(keys,1)}
    assert len(m["source_pins"])==17
    expected=p721_load_contract(ROOT)["source_pins"]|{
        k.replace(".","/")+".py":v for k,v in (P7_1E_3_SOURCE_PINS|P7_1E_6_PINS).items()}
    assert m["source_pins"]==expected
    for path,blob in expected.items():
        raw=git(ROOT,"show","HEAD:"+path)
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==blob
    record_testsuite_property("oi10_p7_2_bounded_closure",json.dumps({
        "manifest_sha256":P7_2_CLOSURE_SHA256,"retained_receipts":len(receipts),
        "reconstructed_predecessors":len(keys),"source_pins":len(expected),
        "exit":m["exit"],"decision":m["decision"],"qualification_status":m["qualification_status"],
        "residual_status":m["residual_status"]},sort_keys=True))


def test_p7_3_1_pilot_boundary_and_packaging(record_testsuite_property):
    import tomllib
    m=p731_load(P7_3_1_MANIFEST,P7_3_1_SHA256,"ae46/p7.3.1/pilot-specification/v1")
    assert m["closure_sha256"]==P7_2_CLOSURE_SHA256
    e=m["entry"]; c=m["contract"]
    assert e["new_module"]=="graph_engine/model/versioned_snapshot.py"
    assert e["new_module"] not in p732_predecessor_rows()
    assert (ROOT/e["new_module"]).is_file()
    assert set(e["existing_files_pinned"])=={"graph_engine/model/semantic_graph.py",
        "graph_engine/model/snapshot_integrity.py","graph_engine/model/__init__.py","pyproject.toml"}
    for path,blob in e["existing_files_pinned"].items():
        raw=git(ROOT,"show","HEAD:"+path)
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==blob
    package=tomllib.loads((ROOT/"pyproject.toml").read_text())
    assert "graph_engine.model" in package["tool"]["setuptools"]["packages"]["find"]["include"]
    assert e["consumer_activation"] is False and e["legacy_namespace_unchanged"] is True
    assert e["dependency_direction"]=="stdlib and graph_engine.model.semantic_graph only; no audit_engine/native/test imports"
    assert c["limits"]=={"depth":16,"values":4096,"integer_bits":4096,"bytes":262144}
    assert c["digest_domain"]==r"graph-engine/ordered-snapshot/v1\0"
    assert c["api"]==["encode_working_graph","decode_graph","SnapshotVersion","VersionedSnapshot",
        "SnapshotRegistry.open","SnapshotOwner.capture","SnapshotOwner.checkout","SnapshotOwner.commit"]
    assert [p[0] for p in m["phases"]]==["P7.3.2","P7.3.3","P7.3.4"]
    assert m["decision"]["authority"]=="HOLD" and m["decision"]["next"]=="P7.3.2"
    assert all(m["decision"][k] is False for k in ("production_change_authorized",
        "consumer_activation_authorized","relocation_authorized","incremental_reuse_authorized"))
    record_testsuite_property("oi10_p7_3_1_pilot_specification",json.dumps({
        "manifest_sha256":P7_3_1_SHA256,"closure_sha256":P7_2_CLOSURE_SHA256,
        "entry":e,"contract":c,"phases":m["phases"],"decision":m["decision"],
        "new_module_absent":True,"existing_packaging_include_verified":True},sort_keys=True))


P731_GATES=("specification_accepted","baseline_exact","additive_neutral_scope","rollback_defined",
    "no_default_route_change","stable_handoff_explicit","independent_oracle_planned","resource_bounds_fixed")


def p731_candidate_disposition(request,gates):
    """Test-only specification predicate; not an authority or runtime gate."""
    if type(request) is not str or request!="additive_candidate":
        return "REFUSE_ROUTE"
    if type(gates) is not dict or set(gates)!=set(P731_GATES):
        return "REFUSE_GATE_SHAPE"
    if any(gates[k] is not True for k in P731_GATES):
        return "HOLD"
    return "ELIGIBLE_ADDITIVE_CANDIDATE_ONLY"


def test_p7_3_1_entry_gate_negative_matrix(record_testsuite_property):
    from itertools import product
    m=p731_load(P7_3_1_MANIFEST,P7_3_1_SHA256,"ae46/p7.3.1/pilot-specification/v1")
    assert m["entry_gates"]==list(P731_GATES)
    outcomes=Counter()
    for bits in product((False,True),repeat=len(P731_GATES)):
        gates=dict(zip(P731_GATES,bits))
        for route in ("additive_candidate","activate_consumer","relocate","incremental_reuse"):
            observed=p731_candidate_disposition(route,gates)
            expected=("ELIGIBLE_ADDITIVE_CANDIDATE_ONLY" if all(bits) else "HOLD") if route=="additive_candidate" else "REFUSE_ROUTE"
            assert observed==expected
            outcomes[observed]+=1
    assert outcomes=={"HOLD":255,"ELIGIBLE_ADDITIVE_CANDIDATE_ONLY":1,"REFUSE_ROUTE":768}
    all_true=dict.fromkeys(P731_GATES,True)
    for gate in P731_GATES:
        missing=dict(all_true);missing.pop(gate)
        assert p731_candidate_disposition("additive_candidate",missing)=="REFUSE_GATE_SHAPE"
        assert p731_candidate_disposition("additive_candidate",dict(all_true,**{gate:1}))=="HOLD"
    assert p731_candidate_disposition("additive_candidate",dict(all_true,unknown=True))=="REFUSE_GATE_SHAPE"
    record_testsuite_property("oi10_p7_3_1_entry_gate_controls",json.dumps({
        "outcomes":dict(outcomes),"boolean_cells":1024,"typed_and_missing_gate_refusals":17,
        "production_activation_permitted":False,"operational_gate_implemented":False},sort_keys=True))


P732_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.2-Additive-Snapshot-51545653873.json'
P732_SHA256 = 'ea0d51188274015d15bb7f9718a05e92833110a1350337fa93186aa52342c001'


def p732_manifest():
    return p731_load(P732_MANIFEST,P732_SHA256,"ae46/p7.3.2/additive-snapshot/v1")


def p732_predecessor_rows():
    # The cumulative gate independently serializes the whole tree; do not
    # infer historical absence from the new module's current working path.
    import importlib.util
    path=ROOT/"tests/structural_organization/test_f2b6_cumulative_extraction_gate.py"
    spec=importlib.util.spec_from_file_location("p732_inverse_gate",path)
    gate=importlib.util.module_from_spec(spec);spec.loader.exec_module(gate)
    rows=gate.restore_rows(gate.tree_rows(),gate.P8_0_ORIGINALS,gate.P8_0_ADDITIONS)
    assert gate.git_tree(rows)==p80_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_C_ORIGINALS,gate.OI10_P7_C_ADDITIONS)
    assert gate.git_tree(rows)==p7c_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_4_4_ORIGINALS,gate.OI10_P7_4_4_ADDITIONS)
    assert gate.git_tree(rows)==p744_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_4_3_ORIGINALS,gate.OI10_P7_4_3_ADDITIONS)
    assert gate.git_tree(rows)==p743_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_4_2_ORIGINALS,gate.OI10_P7_4_2_ADDITIONS)
    assert gate.git_tree(rows)==p742_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_4_1_ORIGINALS,gate.OI10_P7_4_1_ADDITIONS)
    assert gate.git_tree(rows)==p741_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_3_4_ORIGINALS,gate.OI10_P7_3_4_ADDITIONS)
    assert gate.git_tree(rows)==p734_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_3_3_ORIGINALS,gate.OI10_P7_3_3_ADDITIONS)
    assert gate.git_tree(rows)==p733_load()["source"]["tree"]
    rows=gate.restore_rows(rows,gate.OI10_P7_3_2_ORIGINALS,gate.OI10_P7_3_2_ADDITIONS)
    assert gate.git_tree(rows)==p732_manifest()["source"]["tree"]
    return {path:oid for path,mode,oid in rows}


def p732_historical_sources():
    sources={}
    for path,entry in p732_manifest()["historical_packaging_sources"].items():
        raw=decode_mutation_transport(entry["transport"])
        assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==entry["blob"]
        sources[path]=(entry["blob"],raw)
    assert set(sources)==set(p732_manifest()["historical_scope"]["replayed_source_paths"])
    return sources


def p732_check_historical_population(rows):
    m=p732_manifest();old=p732_predecessor_rows()
    sources=p733_historical_sources(); scope=m["historical_scope"]
    current={r["path"]:r["blob"] for r in rows}
    previous={k:v for k,v in old.items() if k.endswith((".py",".pyi"))}
    assert len(current)==len(rows)==scope["current_python_files"]
    assert len(previous)==scope["python_files"]
    assert set(current)-set(previous)==set(scope["removed_only"])
    assert not set(previous)-set(current)
    assert {k for k in previous if previous[k]!=current[k]}==set(sources)|set(scope["moving_investigation_paths"])
    assert all(previous[k]==v[0] for k,v in sources.items())
    assert current[m["new_module"]["path"]]==m["new_module"]["blob"]
    return sources,set(scope["removed_only"])


def p732_historical_construction(rows):
    sources,removed=p732_check_historical_population(rows)
    restored=[]
    for row in rows:
        path=row["path"]
        if path in removed:
            continue
        if path in sources:
            oid,raw=sources[path]
            encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
            data=candidate_sites(raw.decode(encoding),path)
            assert data["ast_status"]=="parsed"
            row={**row,**{k:v for k,v in data.items() if k!="imports"},"blob":oid,"size":len(raw)}
        restored.append(row)
    assert len(restored)==1465
    return restored


def p732_historical_mutation(report):
    sources,removed=p732_check_historical_population(report["rows"])
    rows=[];counts=Counter();scope_counts={};sizes={}
    for row in report["rows"]:
        path=row["path"]
        if path in removed:
            continue
        if path in sources:
            oid,raw=sources[path]
            encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
            data=mutation_sites(raw.decode(encoding),path)
            row={**row,**data,"blob":oid,"size":len(raw),
                 "site_sha256":triage_digest(data["sites"])}
        rows.append(row)
        counts.update(row["counts"])
        scope_counts.setdefault(row["scope"],Counter()).update(row["counts"])
        sizes[row["blob"]]=row["size"]
    assert len(rows)==1465
    result={**report,"rows":rows,"python_files":len(rows),"unique_blob_bytes":sum(sizes.values()),
        "total_sites":sum(counts.values()),"counts":dict(counts),
        "scope_counts":{k:dict(v) for k,v in scope_counts.items()},
        "ledger_sha256":triage_digest([[r["path"],r["blob"],r["site_sha256"]] for r in rows]),
        "population":"historical cohort projected from current tracked tree; packaging sources exactly restored"}
    for k in ("call_count","unclassified_calls","ordinary_name_stores"):
        result[k]=sum(r[k] for r in rows)
    # Revalidate conservation rather than just changing the population count.
    triage=mutation_route_triage(result)
    assert triage["routed"]==result["total_sites"]
    return result


def test_p7_3_2_predecessor_and_structure(record_testsuite_property):
    import sys
    m=p732_manifest();old=p732_predecessor_rows()
    actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_2_bounded_closure_receipts(collect)
    test_p7_3_1_pilot_boundary_and_packaging(collect)
    test_p7_3_1_entry_gate_negative_matrix(collect)
    assert actual==m["predecessor_receipts"]
    assert m["predecessor_inverse"]=={"oi10_p7_3_1_reconstructed_p7_2_5_tree":
        "cfc2ee12602e087b6cbca0c96338f0dc70862016"}
    module=m["new_module"]["path"]
    raw=git(ROOT,"show","HEAD:"+module)
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==m["new_module"]["blob"]
    assert hashlib.sha256(raw).hexdigest()==m["new_module"]["sha256"]
    assert module not in old
    for path,oid in m["source_pins"].items():
        assert old[path]==oid==git(ROOT,"rev-parse","HEAD:"+path).decode().strip()
    for path,(oid,raw_old) in p732_historical_sources().items():
        assert old[path]==oid
        assert git(ROOT,"show","HEAD:"+path)!=raw_old
    tree=ast.parse(raw);modules=set()
    for n in ast.walk(tree):
        if isinstance(n,ast.Import):
            modules.update(a.name for a in n.names)
        elif isinstance(n,ast.ImportFrom):
            assert n.level==0
            modules.add(n.module)
    assert modules=={"dataclasses","hashlib","json","math","threading","graph_engine.model.semantic_graph"}
    assert all(x.split(".")[0] in sys.stdlib_module_names or x=="graph_engine.model.semantic_graph" for x in modules)
    assert m["decision"]["authority"]=="HOLD" and not m["decision"]["consumer_activation_authorized"]
    record_testsuite_property("oi10_p7_3_2_structure",json.dumps({"source":m["new_module"],
        "retained_receipts":len(actual),"historical_tree":m["source"]["tree"],"imports":sorted(modules),
        "historical_scope":m["historical_scope"],"decision":m["decision"]},sort_keys=True))


def test_p7_3_2_exact_wire_and_detachment(record_testsuite_property):
    from graph_engine.model import versioned_snapshot as v
    graph,alias=p721_fixture()
    alias["unicode"]="é𝄞";alias["empty"]={};alias["null"]=None
    alias["numbers"]=[-(2**4095),2**4096-1,5e-324,-0.0,0.0,1.0,True,1]
    reference=p722_capture(graph)
    raw=v.encode_working_graph(graph)
    assert raw==reference[1]
    clone=v.decode_graph(raw)
    assert p722_capture(clone)[1]==raw
    assert clone.nodes[0].attributes is not clone.edges[0].attributes
    assert clone.edges[0] is not clone.edges[2]
    snapshot=v.SnapshotRegistry().open("L",raw).capture()
    assert snapshot.version.digest==hashlib.sha256(b"graph-engine/ordered-snapshot/v1\0"+raw).hexdigest()
    assert snapshot.version.digest!=reference[0][2]
    assert snapshot.occurrences==tuple((snapshot.version,i) for i in range(3))
    alias["nested"][0]=False
    clone.edges[0].attributes["nested"][0]="changed"
    assert v.encode_working_graph(v.decode_graph(snapshot.raw))==raw
    assert v.encode_working_graph(graph)!=raw
    record_testsuite_property("oi10_p7_3_2_wire",json.dumps({"reference_bytes_equal":True,
        "distinct_digest_namespace":True,"occurrences":len(snapshot.occurrences),"detached":True,
        "bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},sort_keys=True))


def test_p7_3_2_refusal_matrix(record_testsuite_property):
    from graph_engine.model import versioned_snapshot as v
    from graph_engine.model.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
    graph,_=p721_fixture();raw=v.encode_working_graph(graph)
    values=[float("nan"),float("inf"),(1,2),{1:"x"},set(),b"x","\ud800"]
    class Custom(str):pass
    values.append(Custom("x"));cycle=[];cycle.append(cycle);values.append(cycle)
    for value in values:
        with _p13_pytest.raises(v.SnapshotRefusal):
            v.encode_working_graph(SemanticGraph([SemanticNode("a","t",{"x":value})],[]))
    malformed=[raw+b" ",bytearray(raw),b"["*5000,b'["int",1]',b'["float","0x1p+999999"]',
               b'["map",[[["str","x"],["null"]],[["str","x"],["null"]]]]',
               b'["str","\\ud800"]',b'["int","01"]',b'["float","nan"]',
               p721_exact_bytes([[["a","t",{},{}],["a","t",{},{}]],[]]),
               p721_exact_bytes([[["a","t",{},{}]],[["a","b","r",{},{}]]]),
               p721_exact_bytes([[[" ","t",{},{}]],[]]),
               p721_exact_bytes([[["a","t",[],{}]],[]]),
               p721_exact_bytes([[],[[]]])]
    for wire in malformed:
        with _p13_pytest.raises(v.SnapshotRefusal):v.decode_graph(wire)
    for bad in (SemanticGraph([SemanticNode("a","t"),SemanticNode("a","t")],[]),
                SemanticGraph([],[SemanticEdge("a","b","r")]),
                SemanticGraph([SemanticNode("","t")],[])):
        with _p13_pytest.raises(v.SnapshotRefusal):v.encode_working_graph(bad)
    record_testsuite_property("oi10_p7_3_2_refusal",json.dumps({"value_cases":len(values),
        "wire_cases":len(malformed),"invalid_graph_cases":3,"typed_refusal":True},sort_keys=True))


def test_p7_3_2_resource_boundaries(record_testsuite_property):
    from graph_engine.model import versioned_snapshot as v
    from graph_engine.model.semantic_graph import SemanticGraph,SemanticNode
    def graph(value):return SemanticGraph([SemanticNode("n","t",{"x":value})],[])
    def nested(n):
        value=None
        for _ in range(n):value=[value]
        return value
    byte_padding=v.MAX_BYTES-len(v.encode_working_graph(graph("")))
    exact=[("depth",nested(12),nested(13)),
           ("values",[None]*4086,[None]*4087),
           ("integer",2**4096-1,2**4096),
           ("bytes","x"*byte_padding,"x"*(byte_padding+1))]
    def unchecked(x):
        # Independent raw tagged form, bypassing reference budget for negative decoding.
        if x is None:return ["null"]
        if type(x) is int:return ["int",str(x)]
        if type(x) is str:return ["str",x]
        if type(x) is list:return ["list",[unchecked(y) for y in x]]
        if type(x) is dict:return ["map",[[unchecked(k),unchecked(y)] for k,y in x.items()]]
        raise AssertionError("fixture type")
    cells=[]
    for name,value,over in exact:
        wire=v.encode_working_graph(graph(value))
        assert wire==p722_capture(graph(value))[1]
        assert v.encode_working_graph(v.decode_graph(wire))==wire
        with _p13_pytest.raises(v.SnapshotRefusal):v.encode_working_graph(graph(over))
        too=json.dumps(unchecked([[["n","t",{"x":over},{}]],[]]),ensure_ascii=True,separators=(",",":")).encode()
        with _p13_pytest.raises(v.SnapshotRefusal):v.decode_graph(too)
        cells.append([name,len(wire),len(too)])
    assert cells[-1][1:]==[262144,262145]
    record_testsuite_property("oi10_p7_3_2_limits",json.dumps({"cells":cells,"exact_accept":4,
        "one_over_encode_refuse":4,"one_over_decode_refuse":4},sort_keys=True))


def test_p7_3_2_owner_cas_and_issuer_scope(record_testsuite_property):
    from dataclasses import FrozenInstanceError,replace
    from graph_engine.model import versioned_snapshot as v
    graph,_=p721_fixture();raw=v.encode_working_graph(graph)
    registry=v.SnapshotRegistry();owner=registry.open("L",raw);first=owner.capture()
    with _p13_pytest.raises(v.SnapshotRefusal):registry.open("L",raw)
    with _p13_pytest.raises(v.SnapshotRefusal):registry.open("other",graph)
    foreign=v.SnapshotRegistry().open("L",raw).capture()
    assert foreign.version==first.version and foreign.version is not first.version
    token,work=owner.checkout()
    assert token is first.version
    work.nodes[0].attributes["new"]=1
    changed=v.encode_working_graph(work)
    for expected,revision,wire in [(foreign.version,1,raw),(replace(token),1,raw),
        (token,True,raw),(token,0,raw),(token,2,raw),(token,1,b"bad"),(token,1,work)]:
        with _p13_pytest.raises(v.SnapshotRefusal):owner.commit(expected,revision,wire)
        assert owner.capture() is first
    with _p13_pytest.raises(FrozenInstanceError):first.version.revision=1
    with _p13_pytest.raises(FrozenInstanceError):first.raw=changed
    second=owner.commit(token,1,raw)
    assert second.raw==first.raw and second.version!=first.version
    assert owner.commit(token,1,raw) is second
    with _p13_pytest.raises(v.SnapshotRefusal):owner.commit(token,1,changed)
    assert owner.capture() is second
    third=owner.commit(second.version,2,changed)
    with _p13_pytest.raises(v.SnapshotRefusal):owner.commit(token,1,raw)
    with _p13_pytest.raises(v.SnapshotRefusal):owner.commit(second.version,3,changed)
    assert owner.capture() is third and third.raw==changed
    assert owner.checkout()[1] is not work
    record_testsuite_property("oi10_p7_3_2_owner",json.dumps({"same_tuple_foreign_refused":True,
        "reconstructed_token_refused":True,"same_bytes_revision_distinct":True,"retry_identity":True,
        "final_revision":third.version.revision,"direct_graph_admission_refused":True},sort_keys=True))


def test_p7_3_2_concurrent_local_cas(record_testsuite_property):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from graph_engine.model import versioned_snapshot as v
    graph,_=p721_fixture();raw=v.encode_working_graph(graph)
    owner=v.SnapshotRegistry().open("L",raw);token=owner.capture().version
    _,a=owner.checkout();_,b=owner.checkout()
    a.nodes[0].attributes["winner"]="a";b.nodes[0].attributes["winner"]="b"
    wires=[v.encode_working_graph(x) for x in (a,b)]
    barrier=Barrier(2)
    def contender(wire):
        barrier.wait(timeout=5)
        try:return owner.commit(token,1,wire)
        except v.SnapshotRefusal:return None
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(contender,wires))
    winner=[x for x in results if x is not None]
    assert len(winner)==1 and owner.capture() is winner[0]
    assert owner.capture().raw in wires and owner.capture().version.revision==1
    assert owner.commit(token,1,owner.capture().raw) is winner[0]
    record_testsuite_property("oi10_p7_3_2_concurrent",json.dumps({"contenders":2,"successful":1,
        "conflicting_refused":1,"exact_retry":True,"scope":"single process, single owner, one race"},sort_keys=True))


P733_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.2a-P7.3.3-Qualification-51557230009.json'
P733_SHA256 = 'f40630b8a3ae9885d9e7306f035c36ff4fc4c0bd1536ffc43c07585116948b5e'


def p733_load():
    return p731_load(P733_MANIFEST,P733_SHA256,"ae46/p7.3.3/conditional-qualification/v1")


def p733_historical_sources():
    sources=p732_historical_sources()
    e=p733_load()["historic_guard_source"]
    raw=decode_mutation_transport(e["transport"])
    assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest()==e["blob"]
    assert e["path"] not in sources
    return {**sources,e["path"]:(e["blob"],raw)}


def test_p7_3_3_failed_run_receipt_replay(record_testsuite_property):
    m=p733_load();actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_3_2_predecessor_and_structure(collect)
    test_p7_3_2_exact_wire_and_detachment(collect)
    test_p7_3_2_refusal_matrix(collect)
    test_p7_3_2_resource_boundaries(collect)
    test_p7_3_2_owner_cas_and_issuer_scope(collect)
    test_p7_3_2_concurrent_local_cas(collect)
    assert actual==m["predecessor_receipts"]
    assert m["source"]["status"]=="FAILED" and m["source"]["failed"]==1
    assert m["predecessor_inverse"]=={"oi10_p7_3_2_reconstructed_p7_3_1_tree":p732_manifest()["source"]["tree"]}
    old=p732_predecessor_rows()
    for path,oid in m["source_pins"].items():
        assert git(ROOT,"rev-parse","HEAD:"+path).decode().strip()==oid
    for path,(oid,raw) in p733_historical_sources().items():
        assert old[path]==oid and git(ROOT,"show","HEAD:"+path)!=raw
    assert m["decision"]["authority"]=="HOLD" and not m["decision"]["consumer_activation_authorized"]
    record_testsuite_property("oi10_p7_3_3_predecessor_replay",json.dumps({
        "manifest_sha256":P733_SHA256,"receipts_replayed":len(actual),
        "failed_source_not_promoted":True,"source_pins":m["source_pins"],
        "historical_sources":{k:v[0] for k,v in p733_historical_sources().items()},
        "decision":m["decision"]},sort_keys=True))


P734_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.3.4-Bounded-Pilot-Disposition-51561010591.json'
P734_SHA256 = 'ef7d5bc11703bfde7fe1629abc6b1bd1f97e3a8a7dcbdaed6acc49fcf9654f05'


def p734_load():
    return p731_load(P734_MANIFEST,P734_SHA256,"ae46/p7.3.4/bounded-pilot-disposition/v1")


def test_p7_3_4_consolidated_receipts(record_testsuite_property):
    m=p734_load()
    actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_3_3_failed_run_receipt_replay(collect)
    from test_oi10_r4c3p6f3a_packaging_contract import test_exact_packaging_migration
    test_exact_packaging_migration(collect)
    assert actual==m["replayed_receipts"]
    assert m["p732_receipts"]==p733_load()["predecessor_receipts"]
    assert m["p731_receipts"]==p732_manifest()["predecessor_receipts"]
    assert m["p732_inverse"]==p733_load()["predecessor_inverse"]
    assert m["p733_inverse"]=={"oi10_p7_3_3_reconstructed_p7_3_2_tree":p733_load()["source"]["tree"]}
    accepted={"claim":"bounded single-process fixture qualification, not general resource or backend performance proof",
        "observations":m["installed_observations"],"semantics":m["installed_semantics"],
        "source_and_installed_equivalent":True,"wheel_builds_reused":True}
    assert p36_commitment("oi10_p7_3_3_installed_source_equivalence",json.dumps(accepted,sort_keys=True))==m["accepted_installed_receipt"]
    for path,oid in (m["runtime_pins"]|m["qualification_pins"]).items():
        assert git(ROOT,"rev-parse","HEAD:"+path).decode().strip()==oid
    d=p36_load_manifest(ROOT);e=p13_load_manifest(ROOT);f=p71f3_load_manifest(ROOT)
    p2=p731_load(P7_2_CLOSURE_MANIFEST,P7_2_CLOSURE_SHA256,"ae46/p7.2/bounded-closure/v1")
    assert m["retained_counts"]=={"d":len(d["entries"]),"e":len(e["entries"]),
        "d_e_inverse":len(d["reverse"])+len(e["reverse"]),"f":len(f["summary_receipts"]),
        "p72":len(p2["receipts"]),"p72_inverse":len(p2["inverse"])}
    assert m["qualification_status"]==f["qualification_status"]
    assert m["residual_status"]=={k:v["status"] for k,v in f["residuals"].items()}
    assert m["other_residuals"]==f["other_residuals"]
    assert m["source"]["status"]=="passed" and m["source"]["tests"]==3746
    assert m["source"]["failed"]==m["source"]["skipped"]==0 and m["source"]["engine_tests"]==60
    assert m["decision"]=={"P7.3":"BOUNDED_PILOT_DISPOSITION_PENDING_CI",
        "qualified_module":"RETAIN_ADDITIVE_OPT_IN_ONLY","OI10":"OPEN","authority":"HOLD",
        "production_change_authorized":False,"consumer_activation_authorized":False,
        "operational_publication_authorized":False,"incremental_reuse_authorized":False,
        "relocation_authorized":False,"next":"P7.4.1_EXPLICIT_CONSUMER_ROUTE_SPECIFICATION_ONLY"}
    record_testsuite_property("oi10_p7_3_4_consolidated",json.dumps({
        "manifest_sha256":P734_SHA256,"source":m["source"],"replayed_receipts":len(actual),
        "retained_counts":m["retained_counts"],"runtime_pins":len(m["runtime_pins"]),
        "qualification_pins":len(m["qualification_pins"]),"decision":m["decision"],
        "qualification_status":m["qualification_status"],"residual_status":m["residual_status"]},sort_keys=True))


def test_p7_3_4_source_semantics_replay(tmp_path,record_testsuite_property):
    # The six-cell prior installed result is accepted evidence; the unchanged
    # F1 packaging test also re-runs all six cells in this profile. Independently
    # repeat its exact pinned source probe here and compare only deterministic
    # semantics, never the prior wall-clock timings.
    import os
    import subprocess
    import sys
    m=p734_load()
    path="tests/structural_organization/test_f1_packaging_baseline.py"
    source=git(ROOT,"show","HEAD:"+path)
    assert hashlib.sha1(f"blob {len(source)}\0".encode()+source).hexdigest()==m["qualification_pins"][path]
    module=ast.parse(source)
    node=next(n for n in module.body if isinstance(n,ast.Assign) and
              any(isinstance(t,ast.Name) and t.id=="P733_PROBE" for t in n.targets))
    probe=ast.literal_eval(node.value)
    environment=tmp_path/"isolated"
    subprocess.run([sys.executable,"-I","-m","venv","--without-pip",str(environment)],
                   cwd=tmp_path,check=True,capture_output=True,timeout=60)
    python=environment/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    cells={}
    for order in ("neutral-first","legacy-first"):
        completed=subprocess.run([str(python),"-I","-c",probe,str(ROOT),order],
                                 cwd=tmp_path,check=True,capture_output=True,timeout=60)
        cells[order]=json.loads(completed.stdout)
        assert cells[order]["semantic"]==m["installed_semantics"]
        assert cells[order]["elapsed_seconds"]>=0
    assert len(m["installed_observations"])==6
    assert set(m["installed_observations"])=={f"{env}/{order}" for env in
        ("source","direct-wheel","rebuilt-wheel") for order in cells}
    record_testsuite_property("oi10_p7_3_4_semantics_replay",json.dumps({
        "manifest_sha256":P734_SHA256,"accepted_installed_cells":6,
        "replayed_source_cells":2,"stable_semantics":m["installed_semantics"],
        "timings_compared":False,"installed_matrix_reexecuted_by_f1":True},sort_keys=True))


P734_GATES=("explicit_review_only","stable_canonical_handoff","owner_token_scope",
    "finite_query_budget","legacy_contract_admissible","typed_occurrence_correspondence",
    "pre_post_currentness","no_publication_or_reuse")


def p734_proposal_disposition(request,gates):
    """Test-only predicate of a future specification, not a runtime route."""
    if type(request) is not dict or set(request)!={"route","mode","root","direction","depth","steps","visited","relations"}:
        return "REFUSE_ROUTE"
    if (type(request["route"]) is not str or request["route"]!="reference_one_hop"
            or type(request["mode"]) is not str or request["mode"]!="detached_review_only"
            or type(request["root"]) is not str or not request["root"].strip()
            or type(request["direction"]) is not str or request["direction"]!="outgoing"
            or type(request["depth"]) is not int or request["depth"]!=1
            or type(request["steps"]) is not int or not 1<=request["steps"]<=128
            or type(request["visited"]) is not int or not 1<=request["visited"]<=129
            or request["relations"] is not None):
        return "REFUSE_ROUTE"
    if type(gates) is not dict or set(gates)!=set(P734_GATES):
        return "REFUSE_GATE_SHAPE"
    if any(gates[k] is not True for k in P734_GATES):
        return "HOLD"
    return "ELIGIBLE_FUTURE_SPECIFICATION_ONLY"


def test_p7_3_4_proposed_consumer_boundary(record_testsuite_property):
    from itertools import product
    m=p734_load(); proposal=m["future_route"]
    assert proposal["consumer"]=="audit_engine.semantic_audit.graph.analysis.traversal.GraphTraversalEngine.walk"
    assert proposal["source_path"]=="audit_engine/semantic_audit/graph/analysis/traversal.py"
    assert proposal["source_blob"]==m["runtime_pins"][proposal["source_path"]]
    assert proposal["gates"]==list(P734_GATES)
    request=proposal["request"]; outcomes=Counter()
    for bits in product((False,True),repeat=len(P734_GATES)):
        gates=dict(zip(P734_GATES,bits))
        result=p734_proposal_disposition(request,gates)
        assert result==("ELIGIBLE_FUTURE_SPECIFICATION_ONLY" if all(bits) else "HOLD")
        outcomes[result]+=1
    assert outcomes=={"HOLD":255,"ELIGIBLE_FUTURE_SPECIFICATION_ONLY":1}
    good=dict.fromkeys(P734_GATES,True)
    for k in good:
        missing=dict(good);missing.pop(k)
        assert p734_proposal_disposition(request,missing)=="REFUSE_GATE_SHAPE"
        assert p734_proposal_disposition(request,dict(good,**{k:1}))=="HOLD"
    bad=[dict(request,route=x) for x in ("default","native","publish","persist","incremental_reuse")]
    bad += [dict(request,root=" "),dict(request,root=None),dict(request,mode="operational"),dict(request,direction="both"),dict(request,depth=True),
            dict(request,depth=2),dict(request,steps=True),dict(request,steps=0),dict(request,steps=129),
            dict(request,visited=False),dict(request,visited=0),dict(request,visited=130),dict(request,relations=[])]
    for case in bad:
        assert p734_proposal_disposition(case,good)=="REFUSE_ROUTE"
    assert p734_proposal_disposition(dict(request,steps=1,visited=1),good)=="ELIGIBLE_FUTURE_SPECIFICATION_ONLY"
    assert p734_proposal_disposition(dict(request,steps=128,visited=129),good)=="ELIGIBLE_FUTURE_SPECIFICATION_ONLY"
    record_testsuite_property("oi10_p7_3_4_future_route",json.dumps({
        "manifest_sha256":P734_SHA256,"consumer":proposal["consumer"],"gates":outcomes,
        "route_refusals":len(bad),"missing_or_typed_gate_controls":16,
        "finite_request_boundary_controls":2,"runtime_route_implemented":False,
        "publication_or_activation_authorized":False},sort_keys=True))


P741_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.1-Explicit-Consumer-Route-Specification-51563842312.json'
P741_SHA256 = '8d9fc6be8e20254ebcf26b9dc1aa1ab67c0c830e2ee2f5bea244a45e1747cc36'


def p741_load():
    return p731_load(P741_MANIFEST,P741_SHA256,"ae46/p7.4.1/explicit-consumer-route-specification/v1")


def test_p7_4_1_pilot_closure_receipts(tmp_path,record_testsuite_property):
    m=p741_load(); prior=p734_load(); actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_3_4_consolidated_receipts(collect)
    test_p7_3_4_source_semantics_replay(tmp_path,collect)
    test_p7_3_4_proposed_consumer_boundary(collect)
    assert actual==m["closure_receipts"]
    assert m["closure_inverse"]=={"oi10_p7_3_4_reconstructed_p7_3_3_tree":prior["source"]["tree"]}
    assert m["prior_manifest_sha256"]==P734_SHA256
    for key in ("retained_counts","runtime_pins","qualification_pins","qualification_status","residual_status","other_residuals"):
        assert m[key]==prior[key]
    assert m["source"]["tests"]==3749 and m["source"]["engine_tests"]==60
    assert m["source"]["failed"]==m["source"]["skipped"]==0
    assert m["decision"]["P7.3"]=="CLOSED_BOUNDED_PILOT"
    assert m["decision"]["authority"]=="HOLD" and m["decision"]["OI10"]=="OPEN"
    assert all(v is False for k,v in m["decision"].items() if k.endswith("_authorized"))
    record_testsuite_property("oi10_p7_4_1_closure",json.dumps({
        "manifest_sha256":P741_SHA256,"source":m["source"],"decision":m["decision"],
        "replayed_receipts":len(actual),"retained_counts":m["retained_counts"]},sort_keys=True))


def p741_plain_json(value):
    """Test-only domain predicate; actual route remains unimplemented."""
    import math
    if value is None or type(value) is bool:
        return True
    if type(value) is int:
        return abs(value)<=9007199254740991
    if type(value) is float:
        return math.isfinite(value)
    if type(value) is str:
        try:
            value.encode("utf-8")
        except UnicodeError:
            return False
        return True
    if type(value) is list:
        return all(p741_plain_json(x) for x in value)
    if type(value) is dict:
        return all(type(k) is str and p741_plain_json(k) and p741_plain_json(v) for k,v in value.items())
    return False


def p741_json(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")


def test_p7_4_1_admission_specification(record_testsuite_property):
    m=p741_load(); contract=m["contract"]; prior=p734_load()["future_route"]
    for k in ("consumer","request","gates"):
        assert contract[k]==prior[k]
    assert contract["max_abs_integer"]==9007199254740991
    class CustomInt(int): pass
    class CustomList(list): pass
    good=[None,True,False,0,1,-9007199254740991,9007199254740991,1.0,-0.0,"é",[],{},{"typed":[True,1,1.0,-0.0,None]}]
    bad=[9007199254740992,-9007199254740992,float("nan"),float("inf"),-float("inf"),"\ud800",
         {1:"x"},(1,),b"x",CustomInt(1),CustomList(),{"nested":[{"bad":object()}]}]
    for v in good:
        assert p741_plain_json(v)
        assert p741_json(json.loads(p741_json(v)))==p741_json(v)
    for v in bad:
        assert not p741_plain_json(v)
    assert len({p741_json(x) for x in (True,1,1.0,0,0.0,-0.0)})==6
    assert contract["publication_authorized"] is contract["automatic_fallback"] is contract["incremental_reuse"] is False
    record_testsuite_property("oi10_p7_4_1_admission",json.dumps({
        "manifest_sha256":P741_SHA256,"contract":contract,"accepted_payload_controls":len(good),
        "refused_payload_controls":len(bad),"typed_json_distinctions":6,
        "operational_route":False},sort_keys=True))


def test_p7_4_1_reference_characterization(record_testsuite_property):
    # Independent explicit record/ordinal oracle, not the proposed route.
    from graph_engine.model import semantic_graph as model
    from graph_engine.model import versioned_snapshot as wire
    from audit_engine.semantic_audit.graph.analysis import traversal as traversal_module
    nodes=[["c","concept",{},{}],["a","concept",{"n":[True,1,1.0,-0.0]},{}],
           ["b","concept",{},{}],["d","concept",{},{}]]
    rows=[["a","b","R",{"v":1},{}],["a","a","R",{},{}],
          ["a","b","R",{"v":1},{}],["a","c","R",{},{}],
          ["a","b","R",{"v":True},{}],["d","a","R",{},{}],
          ["b","d","R",{},{}]]
    # getattr aliases avoid creating new historical constructor census sites.
    graph_type=getattr(model,"SemanticGraph")
    node_type=getattr(model,"SemanticNode")
    edge_type=getattr(model,"SemanticEdge")
    reference=getattr(traversal_module,"GraphTraversalEngine")
    original=graph_type([node_type(*r) for r in nodes],[edge_type(*r) for r in rows])
    raw=wire.encode_working_graph(original)
    owner=wire.SnapshotRegistry().open("p741-fixture",raw)
    captured=owner.capture()
    detached=wire.decode_graph(captured.raw)
    assert detached is not original and wire.encode_working_graph(detached)==raw
    def eid(namespace,record,n):
        return namespace+":"+hashlib.sha256(p741_json(record)).hexdigest()[:n]
    node_records=[dict(zip(("id","type","attributes","metadata"),r)) for r in nodes]
    edge_records=[dict(zip(("source","target","relation","attributes","metadata"),r)) for r in rows]
    fingerprint=eid("graph",{"nodes":sorted(node_records,key=lambda r:(r["id"],r["type"],p741_json(r))),
        "edges":sorted(edge_records,key=lambda r:(r["source"],r["target"],r["relation"],p741_json(r)))},32)
    evidence_ids=[eid("edge",r,24) for r in edge_records]
    assert evidence_ids[0]==evidence_ids[2] and evidence_ids[0]!=evidence_ids[4]
    # Explicit outcomes, independent of production schedule/reducer.
    cases=[(128,129,[1,0,2,4,3],["b","c"],None),
           (5,3,[1,0,2,4,3],["b","c"],None),
           (4,3,[1,0,2,4],["b"],"max_traversal_steps"),
           (5,2,[1,0,2,4,3],["b"],"max_visited_nodes"),
           (1,1,[1],[],"max_traversal_steps"),
           (2,1,[1,0],[],"max_visited_nodes"),
           (1,129,[1],[],"max_traversal_steps")]
    observations=[]
    for steps,vis,ordinals,hits,reason in cases:
        got=reference(detached).walk("a",max_depth=1,max_steps=steps,max_visited_nodes=vis)
        def step(i):
            r=rows[i]
            return {"source_id":r[0],"target_id":r[1],"relation_type":r[2],
                    "traversed_from":"a","traversed_to":r[1],"depth":1,"evidence_id":evidence_ids[i]}
        expected_steps=[step(i) for i in ordinals]
        expected_hits=[{"node_id":h,"depth":1,"path":[next(s for s in expected_steps if s["target_id"]==h)]} for h in hits]
        expected_evidence={}
        for i in ordinals:
            r=rows[i]; item={"evidence_id":evidence_ids[i],"subject_id":r[0],"predicate":r[2],"object_id":r[1],
                "verification_status":"observed","source_kind":"semantic_edge",
                "provenance":{"edge_attributes":r[3],"edge_metadata":r[4]}}
            if evidence_ids[i] in expected_evidence:
                assert p741_json(item)==p741_json(expected_evidence[evidence_ids[i]])
            expected_evidence[evidence_ids[i]]=item
        assert p741_json([s.to_dict() for s in got.steps])==p741_json(expected_steps)
        assert p741_json([h.to_dict() for h in got.hits])==p741_json(expected_hits)
        assert p741_json([e.to_dict() for e in got.evidence])==p741_json([expected_evidence[k] for k in sorted(expected_evidence)])
        assert got.graph_fingerprint==fingerprint and got.start_node=="a" and got.direction.value=="outgoing"
        assert got.visited_nodes==tuple(hits) and got.examined_edges==len(ordinals)
        assert got.stop_reason==reason and got.truncated is (reason is not None)
        assert all(captured.occurrences[i]==(captured.version,i) for i in ordinals)
        observations.append({"steps":steps,"visited":vis,"ordinals":ordinals,"hits":hits,"reason":reason,
                             "evidence_count":len(expected_evidence)})
    assert owner.capture().version is captured.version and wire.encode_working_graph(detached)==raw
    record_testsuite_property("oi10_p7_4_1_reference_characterization",json.dumps({
        "manifest_sha256":P741_SHA256,"graph_fingerprint":fingerprint,"fixture_cases":observations,
        "typed_distinct_evidence":True,"duplicate_occurrence_preserved_in_oracle":True,
        "runtime_route_implemented":False},sort_keys=True))


P742_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.2-Detached-Consumer-Prototype-51573280644.json'
P742_SHA256 = 'f1435c832f1d335bd05e240f1e67f6607e567caaf9939237e4047cd4b331a19a'


def p742_load():
    return p731_load(P742_MANIFEST,P742_SHA256,"ae46/p7.4.2/detached-consumer-prototype/v1")


def test_p7_4_2_specification_receipts(tmp_path,record_testsuite_property):
    m=p742_load(); prior=p741_load(); actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_4_1_pilot_closure_receipts(tmp_path,collect)
    test_p7_4_1_admission_specification(collect)
    test_p7_4_1_reference_characterization(collect)
    assert actual==m["specification_receipts"]
    assert m["specification_inverse"]=={"oi10_p7_4_1_reconstructed_p7_3_4_tree":prior["source"]["tree"]}
    assert m["prior_manifest_sha256"]==P741_SHA256
    for key in ("contract","retained_counts","runtime_pins","qualification_pins","qualification_status","residual_status","other_residuals"):
        assert m[key]==prior[key]
    assert m["source"]["tests"]==3752 and m["source"]["engine_tests"]==60
    assert m["source"]["failed"]==m["source"]["skipped"]==0
    assert m["decision"]["P7.4.1"]=="ACCEPTED_SPECIFICATION_ONLY"
    assert m["decision"]["authority"]=="HOLD" and m["decision"]["OI10"]=="OPEN"
    assert all(v is False for k,v in m["decision"].items() if k.endswith("_authorized"))
    record_testsuite_property("oi10_p7_4_2_specification_replay",json.dumps({
        "manifest_sha256":P742_SHA256,"source":m["source"],"decision":m["decision"],
        "replayed_receipts":len(actual),"retained_counts":m["retained_counts"]},sort_keys=True))


def p742_request_admitted(request):
    if type(request) is not dict or any(type(k) is not str for k in request):
        return False
    if set(request)!={"route","mode","root","direction","depth","steps","visited","relations"}:
        return False
    if any(type(request[k]) is not str for k in ("route","mode","root","direction")):
        return False
    if any(type(request[k]) is not int for k in ("depth","steps","visited")):
        return False
    return (request["route"]=="reference_one_hop" and request["mode"]=="detached_review_only"
            and request["direction"]=="outgoing" and bool(request["root"].strip())
            and p741_plain_json(request["root"]) and request["depth"]==1
            and 1<=request["steps"]<=128 and 1<=request["visited"]<=129
            and request["relations"] is None)


def p742_records(graph):
    # Independent record projection: no graph.to_dict or legacy fingerprint helper.
    return ([{"id":n.node_id,"type":n.entity_type,"attributes":n.attributes,"metadata":n.metadata}
             for n in graph.nodes],
            [{"source":e.source_id,"target":e.target_id,"relation":e.relation_type,
              "attributes":e.attributes,"metadata":e.metadata} for e in graph.edges])


def p742_oracle(nodes,edges,request):
    """Finite one-hop mathematical oracle; no legacy traversal/kernel/evidence calls."""
    def eid(namespace,record,n):
        return namespace+":"+hashlib.sha256(p741_json(record)).hexdigest()[:n]
    root=request["root"]
    graph_id=eid("graph",{"nodes":sorted(nodes,key=lambda r:(r["id"],r["type"],p741_json(r))),
        "edges":sorted(edges,key=lambda r:(r["source"],r["target"],r["relation"],p741_json(r)))},32)
    outgoing=sorted((i for i,e in enumerate(edges) if e["source"]==root),
        key=lambda i:(edges[i]["target"],edges[i]["relation"],edges[i]["source"],edges[i]["target"],i))
    # Derive consumed prefix analytically: step cap, then first excess discovery
    # within the eligible prefix. Root is already visited; offending step counts.
    prefix=outgoing[:request["steps"]]
    discovered={root}; cutoff=None
    for index,i in enumerate(prefix):
        target=edges[i]["target"]
        if target not in discovered and len(discovered)==request["visited"]:
            cutoff=index+1
            break
        discovered.add(target)
    if cutoff is not None:
        prefix=prefix[:cutoff]; reason="max_visited_nodes"
    else:
        reason="max_traversal_steps" if len(outgoing)>len(prefix) else None
    steps=[]; evidence={}; first={}
    for i in prefix:
        e=edges[i]; key=eid("edge",e,24)
        item={"evidence_id":key,"subject_id":e["source"],"predicate":e["relation"],
              "object_id":e["target"],"verification_status":"observed","source_kind":"semantic_edge",
              "provenance":{"edge_attributes":e["attributes"],"edge_metadata":e["metadata"]}}
        if key in evidence and p741_json(item)!=p741_json(evidence[key]):
            raise ValueError("distinct payload collision")
        evidence[key]=item
        step={"source_id":e["source"],"target_id":e["target"],"relation_type":e["relation"],
              "traversed_from":root,"traversed_to":e["target"],"depth":1,"evidence_id":key}
        steps.append(step)
        if e["target"] in discovered and e["target"]!=root:
            first.setdefault(e["target"],step)
    hits=[{"node_id":target,"depth":1,"path":[first[target]]} for target in sorted(first)]
    return {"start_node":root,"direction":"outgoing","graph_fingerprint":graph_id,
            "steps":steps,"hits":hits,"evidence":[evidence[k] for k in sorted(evidence)],
            "visited_nodes":sorted(first),"examined_edges":len(prefix),"stop_reason":reason,
            "truncated":reason is not None},tuple(prefix)


def p742_result_projection(result):
    return {"start_node":result.start_node,"direction":result.direction.value,
            "graph_fingerprint":result.graph_fingerprint,"steps":[s.to_dict() for s in result.steps],
            "hits":[h.to_dict() for h in result.hits],"evidence":[e.to_dict() for e in result.evidence],
            "visited_nodes":list(result.visited_nodes),"examined_edges":result.examined_edges,
            "stop_reason":result.stop_reason,"truncated":result.truncated}


def p742_detached_review(owner,expected,request):
    """Test-only executable prototype, never imported or selected by production.

    Only actual local owner-issued identity is accepted. Pre/post currentness
    is observational, not atomic publication. No fallback or implicit retry.
    """
    from graph_engine.model import versioned_snapshot as wire
    from audit_engine.semantic_audit.graph.analysis import traversal as traversal_module
    def refusal(reason):
        return {"disposition":reason}
    if not p742_request_admitted(request):
        return refusal("REFUSE_REQUEST")
    request=dict(request)
    if type(owner) is not wire.SnapshotOwner:
        return refusal("REFUSE_SNAPSHOT")
    try:
        captured=owner.capture()
        if type(captured) is not wire.VersionedSnapshot:
            return refusal("REFUSE_SNAPSHOT")
        if type(expected) is not wire.SnapshotVersion or captured.version is not expected:
            return refusal("REFUSE_STALE_OR_FOREIGN")
        # Validate canonical bytes/digest again; do not infer validity from equality.
        checked=wire.VersionedSnapshot(captured.version,captured.raw)
        if checked.occurrences!=captured.occurrences:
            return refusal("REFUSE_SNAPSHOT")
        graph=wire.decode_graph(checked.raw)
    except Exception:
        return refusal("REFUSE_SNAPSHOT")
    try:
        nodes,edges=p742_records(graph)
        if not p741_plain_json(nodes) or not p741_plain_json(edges) or not any(n["id"]==request["root"] for n in nodes):
            return refusal("REFUSE_LEGACY_DOMAIN")
        p741_json([nodes,edges])
    except Exception:
        return refusal("REFUSE_LEGACY_DOMAIN")
    try:
        # Oracle computed before the reference effect, so mutated inputs cannot
        # silently redefine the expected result.
        oracle,ordinals=p742_oracle(nodes,edges,request)
        reference=getattr(traversal_module,"GraphTraversalEngine")
        result=reference(graph).walk(request["root"],direction="outgoing",relation_types=None,max_depth=1,max_steps=request["steps"],max_visited_nodes=request["visited"])
        if type(result) is not traversal_module.TraversalResult:
            return refusal("REFUSE_CORRESPONDENCE")
        if p741_json(p742_result_projection(result))!=p741_json(oracle):
            return refusal("REFUSE_CORRESPONDENCE")
        if wire.encode_working_graph(graph)!=checked.raw:
            return refusal("REFUSE_CORRESPONDENCE")
        all_occurrences=captured.occurrences
        occurrences=tuple(all_occurrences[i] for i in ordinals)
        if any(version is not expected or type(index) is not int or index!=ordinal
               for (version,index),ordinal in zip(occurrences,ordinals)):
            return refusal("REFUSE_CORRESPONDENCE")
    except Exception:
        return refusal("REFUSE_CORRESPONDENCE")
    try:
        current=owner.capture()
        if type(current) is not wire.VersionedSnapshot or current.version is not expected or current.raw!=checked.raw:
            return refusal("REFUSE_STALE_RESULT")
    except Exception:
        return refusal("REFUSE_STALE_RESULT")
    return {"disposition":"DETACHED_REVIEW_ONLY","version":expected,"request":request,
            "legacy_result":result,"step_occurrences":occurrences}


def p742_fixture():
    from graph_engine.model import semantic_graph as model
    from graph_engine.model import versioned_snapshot as wire
    graph_type=getattr(model,"SemanticGraph"); node_type=getattr(model,"SemanticNode"); edge_type=getattr(model,"SemanticEdge")
    nodes=[["c","concept",{},{}],["a","concept",{"n":[True,1,1.0,-0.0]},{}],
           ["b","concept",{},{}],["d","concept",{},{}]]
    rows=[["a","b","R",{"v":1},{}],["a","a","R",{},{}],
          ["a","b","R",{"v":1},{}],["a","c","R",{},{}],
          ["a","b","R",{"v":True},{}],["d","a","R",{},{}],["b","d","R",{},{}]]
    original=graph_type([node_type(*r) for r in nodes],[edge_type(*r) for r in rows])
    return original,wire.SnapshotRegistry().open("p742-fixture",wire.encode_working_graph(original))


def test_p7_4_2_detached_success(record_testsuite_property):
    from graph_engine.model import versioned_snapshot as wire
    original,owner=p742_fixture(); snap=owner.capture()
    request=p742_load()["contract"]["request"]
    observations=[]
    cases=[(128,129,[1,0,2,4,3],None),(5,3,[1,0,2,4,3],None),
           (4,3,[1,0,2,4],"max_traversal_steps"),(5,2,[1,0,2,4,3],"max_visited_nodes"),
           (1,1,[1],"max_traversal_steps"),(2,1,[1,0],"max_visited_nodes"),
           (1,129,[1],"max_traversal_steps")]
    for steps,vis,ordinals,reason in cases:
        req=dict(request,steps=steps,visited=vis); got=p742_detached_review(owner,snap.version,req)
        assert set(got)==set(p742_load()["contract"]["result_fields"])
        assert got["disposition"]=="DETACHED_REVIEW_ONLY" and got["version"] is snap.version
        assert got["request"]==req and got["request"] is not req
        assert [i for v,i in got["step_occurrences"]]==ordinals
        assert all(v is snap.version for v,i in got["step_occurrences"])
        result=got["legacy_result"]; assert result.stop_reason==reason
        if steps==128:
            assert result.steps[1].evidence_id==result.steps[2].evidence_id!=result.steps[3].evidence_id
        observations.append({"steps":steps,"visited":vis,"ordinals":ordinals,"reason":reason,
                             "graph_fingerprint":result.graph_fingerprint,"evidence_count":len(result.evidence)})
    # Caller mutation of returned evidence/request must not alias the owned bytes.
    got=p742_detached_review(owner,snap.version,request)
    got["legacy_result"].evidence[0].provenance["edge_attributes"]["external"]=True
    got["request"]["root"]="changed"
    original.edges[0].attributes["changed"]=True
    again=p742_detached_review(owner,snap.version,request)
    assert again["disposition"]=="DETACHED_REVIEW_ONLY"
    assert all("external" not in x.provenance["edge_attributes"] for x in again["legacy_result"].evidence)
    assert owner.capture() is snap and owner.capture().raw==snap.raw
    assert wire.encode_working_graph(original)!=snap.raw
    record_testsuite_property("oi10_p7_4_2_detached_success",json.dumps({
        "manifest_sha256":P742_SHA256,"cases":observations,"detached_mutation_controls":3,
        "distinct_duplicate_ordinals":True,"production_route":False},sort_keys=True))


def test_p7_4_2_preflight_refusals(monkeypatch,record_testsuite_property):
    from graph_engine.model import versioned_snapshot as wire
    from audit_engine.semantic_audit.graph.analysis import traversal as traversal_module
    original,owner=p742_fixture();snap=owner.capture(); req=p742_load()["contract"]["request"]
    calls=[]
    def forbidden(*args,**kwargs):
        calls.append(True)
        raise AssertionError("preflight executed reference")
    monkeypatch.setattr(traversal_module.GraphTraversalEngine,"walk",forbidden)
    bad=[dict(req,**{k:v}) for k,v in (("route","native"),("mode","operational"),("root"," "),("depth",True),
        ("depth",2),("direction","both"),("steps",0),("steps",129),("steps",True),
        ("visited",0),("visited",130),("visited",False),("relations",[]))]
    bad.extend([None,{k:v for k,v in req.items() if k!="root"},dict(req,extra=True)])
    for r in bad:
        assert p742_detached_review(owner,snap.version,r)=={"disposition":"REFUSE_REQUEST"}
    foreign=wire.SnapshotRegistry().open("p742-fixture",snap.raw).capture().version
    equal=wire.SnapshotVersion(snap.version.lineage,snap.version.revision,snap.version.digest)
    assert foreign==equal==snap.version and foreign is not snap.version and equal is not snap.version
    for token in (None,foreign,equal):
        assert p742_detached_review(owner,token,req)=={"disposition":"REFUSE_STALE_OR_FOREIGN"}
    assert p742_detached_review(None,snap.version,req)=={"disposition":"REFUSE_SNAPSHOT"}
    assert p742_detached_review(owner,snap.version,dict(req,root="absent"))=={"disposition":"REFUSE_LEGACY_DOMAIN"}
    original.nodes[0].attributes["outside"]=9007199254740992
    outside=wire.SnapshotRegistry().open("outside",wire.encode_working_graph(original))
    assert p742_detached_review(outside,outside.capture().version,req)=={"disposition":"REFUSE_LEGACY_DOMAIN"}
    owner.commit(snap.version,1,snap.raw)
    assert p742_detached_review(owner,snap.version,req)=={"disposition":"REFUSE_STALE_OR_FOREIGN"}
    monkeypatch.setattr(owner,"capture",lambda: object())
    assert p742_detached_review(owner,snap.version,req)=={"disposition":"REFUSE_SNAPSHOT"}
    assert calls==[]
    record_testsuite_property("oi10_p7_4_2_preflight_refusals",json.dumps({
        "manifest_sha256":P742_SHA256,"request_refusals":len(bad),"stale_or_foreign":4,
        "snapshot_refusals":2,"legacy_domain_refusals":2,"reference_calls":len(calls)},sort_keys=True))


def test_p7_4_2_effect_refusals(monkeypatch,record_testsuite_property):
    from dataclasses import replace
    from audit_engine.semantic_audit.graph.analysis import traversal as traversal_module
    _,owner=p742_fixture(); snap=owner.capture(); req=p742_load()["contract"]["request"]
    reference=traversal_module.GraphTraversalEngine; walk=reference.walk
    calls=[]
    def wrong(self,*args,**kwargs):
        calls.append("wrong")
        return replace(walk(self,*args,**kwargs),examined_edges=999)
    def failed(self,*args,**kwargs):
        calls.append("failed")
        raise RuntimeError("controlled failure")
    def stale(self,*args,**kwargs):
        calls.append("stale")
        result=walk(self,*args,**kwargs)
        owner.commit(snap.version,1,snap.raw)
        return result
    for fn,reason in ((wrong,"REFUSE_CORRESPONDENCE"),(failed,"REFUSE_CORRESPONDENCE"),(stale,"REFUSE_STALE_RESULT")):
        monkeypatch.setattr(reference,"walk",fn)
        assert p742_detached_review(owner,snap.version,req)=={"disposition":reason}
    assert calls==["wrong","failed","stale"] and owner.capture().version.revision==1
    record_testsuite_property("oi10_p7_4_2_effect_refusals",json.dumps({
        "manifest_sha256":P742_SHA256,"correspondence_refusals":2,"stale_result_refusals":1,
        "reference_calls":calls,"fallback_or_retry":False,"publication":False},sort_keys=True))


P743_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.3-Independent-Detached-Qualification-51583719670.json'
P743_SHA256 = '1302fd3cbc3eac7cb35124ccbe062fbf30a687890791e209f67991af55bf001b'


def p743_load():
    return p731_load(P743_MANIFEST,P743_SHA256,"ae46/p7.4.3/independent-detached-qualification/v1")


def test_p7_4_3_accepted_prototype_receipts(tmp_path,monkeypatch,record_testsuite_property):
    m=p743_load(); prior=p742_load(); actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_4_2_specification_receipts(tmp_path,collect)
    test_p7_4_2_detached_success(collect)
    # Isolate each monkeypatch case: its patched bindings must not escape.
    with monkeypatch.context() as mp:
        test_p7_4_2_preflight_refusals(mp,collect)
    with monkeypatch.context() as mp:
        test_p7_4_2_effect_refusals(mp,collect)
    assert actual==m["prototype_receipts"]
    assert m["prototype_inverse"]=={"oi10_p7_4_2_reconstructed_p7_4_1_tree":prior["source"]["tree"]}
    assert m["prior_manifest_sha256"]==P742_SHA256
    for key in ("contract","retained_counts","runtime_pins","qualification_pins","qualification_status","residual_status","other_residuals"):
        assert m[key]==prior[key]
    assert m["source"]["tests"]==3756 and m["source"]["engine_tests"]==60
    assert m["source"]["failed"]==m["source"]["skipped"]==0
    assert m["decision"]["P7.4.2"]=="ACCEPTED_TEST_ONLY_PROTOTYPE"
    assert m["decision"]["authority"]=="HOLD" and m["decision"]["OI10"]=="OPEN"
    assert all(v is False for k,v in m["decision"].items() if k.endswith("_authorized"))
    record_testsuite_property("oi10_p7_4_3_prototype_replay",json.dumps({
        "manifest_sha256":P743_SHA256,"source":m["source"],"decision":m["decision"],
        "replayed_receipts":len(actual),"retained_counts":m["retained_counts"]},sort_keys=True))


def p743_owner(nodes,edges,lineage="p743-fixture"):
    from graph_engine.model import semantic_graph as model
    from graph_engine.model import versioned_snapshot as wire
    graph_type=getattr(model,"SemanticGraph"); node_type=getattr(model,"SemanticNode"); edge_type=getattr(model,"SemanticEdge")
    graph=graph_type([node_type(*r) for r in nodes],[edge_type(*r) for r in edges])
    return wire.SnapshotRegistry().open(lineage,wire.encode_working_graph(graph))


def p743_canonical(value):
    # Independent byte comparison; Python equality conflates bool/int/float.
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")


def p743_expected(nodes,edges,order,root,step_cap,visit_cap):
    """Independent fixture oracle: order supplied by fixture construction,
    not by sorting the prototype's graph, not by calling its oracle.
    """
    import hashlib
    node_records=[{"id":n[0],"type":n[1],"attributes":n[2],"metadata":n[3]} for n in nodes]
    edge_records=[{"source":e[0],"target":e[1],"relation":e[2],"attributes":e[3],"metadata":e[4]} for e in edges]
    def digest(kind,payload,n):
        return kind+":"+hashlib.sha256(p743_canonical(payload)).hexdigest()[:n]
    graph_id=digest("graph",{"nodes":sorted(node_records,key=lambda r:(r["id"],r["type"],p743_canonical(r))),
        "edges":sorted(edge_records,key=lambda r:(r["source"],r["target"],r["relation"],p743_canonical(r)))},32)
    seen={root}; steps=[]; ordinals=[]; hits={}; evidence={}; reason=None
    for i in order:
        if len(steps)==step_cap:
            reason="max_traversal_steps";break
        row=edges[i]; eid=digest("edge",edge_records[i],24)
        step={"source_id":row[0],"target_id":row[1],"relation_type":row[2],
              "traversed_from":root,"traversed_to":row[1],"depth":1,"evidence_id":eid}
        steps.append(step);ordinals.append(i)
        evidence[eid]={"evidence_id":eid,"subject_id":row[0],"object_id":row[1],"predicate":row[2],
                       "verification_status":"observed","source_kind":"semantic_edge",
                       "provenance":{"edge_attributes":row[3],"edge_metadata":row[4]}}
        if row[1] not in seen:
            if len(seen)==visit_cap:
                reason="max_visited_nodes";break
            seen.add(row[1]);hits[row[1]]={"node_id":row[1],"depth":1,"path":[step]}
    return {"start_node":root,"direction":"outgoing","graph_fingerprint":graph_id,
            "steps":steps,"hits":[hits[k] for k in sorted(hits)],
            "evidence":[evidence[k] for k in sorted(evidence)],"visited_nodes":sorted(hits),
            "examined_edges":len(steps),"stop_reason":reason,"truncated":reason is not None},ordinals


def p743_assert_case(owner,nodes,edges,order,root,steps,vis):
    captured=owner.capture()
    req=dict(p743_load()["contract"]["request"],root=root,steps=steps,visited=vis)
    expected,ordinals=p743_expected(nodes,edges,order,root,steps,vis)
    got=p742_detached_review(owner,captured.version,req)
    assert got["disposition"]=="DETACHED_REVIEW_ONLY"
    assert set(got)=={"disposition","version","request","legacy_result","step_occurrences"}
    assert got["version"] is captured.version and p743_canonical(got["request"])==p743_canonical(req)
    assert [i for v,i in got["step_occurrences"]]==ordinals and all(v is captured.version for v,i in got["step_occurrences"])
    res=got["legacy_result"]
    # Independent observation of public fields, not p742_result_projection.
    observed={"start_node":res.start_node,"direction":res.direction.value,"graph_fingerprint":res.graph_fingerprint,
              "steps":[s.to_dict() for s in res.steps],"hits":[h.to_dict() for h in res.hits],
              "evidence":[e.to_dict() for e in res.evidence],"visited_nodes":list(res.visited_nodes),
              "examined_edges":res.examined_edges,"stop_reason":res.stop_reason,"truncated":res.truncated}
    assert p743_canonical(observed)==p743_canonical(expected)
    assert owner.capture() is captured
    return expected,ordinals


def test_p7_4_3_permutation_qualification(record_testsuite_property):
    from itertools import permutations,product
    nodes=[["d","concept",{},{}],["c","concept",{},{}],["a","concept",{"typed":[True,1,1.0,-0.0]},{}],["b","concept",{},{}]]
    rows=[["a","b","Z",{"v":1},{}],["a","a","LOOP",{},{}],
          ["a","b","Z",{"v":1},{}],["a","b","Z",{"v":True},{}]]
    counts=Counter();graph_ids=set();digests=set();ordinal_sequences=set();observations=[]
    for perm in permutations(range(4)):
        # Independently supplied order: self-loop, all stable b occurrences,
        # then c. Incoming and second-hop edges can never be examined.
        edges=[rows[i] for i in perm]+[["a","c","A",{},{}],["d","a","R",{},{}],["b","d","R",{},{}]]
        order=[perm.index(1)]+[i for i,tag in enumerate(perm) if tag!=1]+[4]
        owner=p743_owner(nodes,edges)
        digests.add(owner.capture().version.digest)
        for steps,vis in product((1,2,4,128),(1,2,129)):
            result,ordinals=p743_assert_case(owner,nodes,edges,order,"a",steps,vis)
            counts[result["stop_reason"] or "complete"]+=1
            graph_ids.add(result["graph_fingerprint"])
            if steps==128 and vis==129:
                ordinal_sequences.add(tuple(ordinals))
                observations.append((perm,ordinals,[x["evidence_id"] for x in result["steps"]]))
    assert sum(counts.values())==288 and len(graph_ids)==1 and len(digests)==12 and len(ordinal_sequences)==4
    record_testsuite_property("oi10_p7_4_3_permutation_qualification",json.dumps({
        "manifest_sha256":P743_SHA256,"cases":sum(counts.values()),"outcomes":counts,
        "distinct_snapshot_digests":len(digests),"distinct_legacy_graph_ids":len(graph_ids),
        "distinct_full_ordinal_sequences":len(ordinal_sequences),"full_cases":observations,
        "occurrence_limitation":"derived correspondence, not internal kernel ordinal attestation for indistinguishable duplicates"},sort_keys=True))


def test_p7_4_3_exact_caps_and_revision(record_testsuite_property):
    import time
    nodes=[["a","concept",{},{}]]+[[f"n{i:03d}","concept",{},{}] for i in range(129)]
    rows=[["a",f"n{i:03d}","R",{},{}] for i in range(129)]
    cases=[(0,128,129,None,0),(128,128,129,None,128),(129,128,129,"max_traversal_steps",128),
           (128,128,128,"max_visited_nodes",128),(129,1,1,"max_visited_nodes",1)]
    observations=[];started=time.perf_counter()
    for size,steps,vis,reason,count in cases:
        # Reverse physical order, known ascending label order independently.
        edges=list(reversed(rows[:size])); order=list(reversed(range(size))); owner=p743_owner(nodes,edges)
        before=owner.capture()
        result,ordinals=p743_assert_case(owner,nodes,edges,order,"a",steps,vis)
        assert result["stop_reason"]==reason and result["examined_edges"]==count
        # Same bytes at next revision preserve the semantic result, not token.
        after=owner.commit(before.version,1,before.raw)
        assert after.version is not before.version and after.version.digest==before.version.digest
        req=dict(p743_load()["contract"]["request"],steps=steps,visited=vis)
        assert p742_detached_review(owner,before.version,req)=={"disposition":"REFUSE_STALE_OR_FOREIGN"}
        repeat,repeat_ordinals=p743_assert_case(owner,nodes,edges,order,"a",steps,vis)
        assert p743_canonical(repeat)==p743_canonical(result) and repeat_ordinals==ordinals
        observations.append({"edges":size,"steps":steps,"visited":vis,"reason":reason,"examined":count,"wire_bytes":len(after.raw)})
    elapsed=time.perf_counter()-started
    assert elapsed>=0
    # Resource observation is recorded separately from deterministic semantics.
    record_testsuite_property("oi10_p7_4_3_exact_caps_revision",json.dumps({
        "manifest_sha256":P743_SHA256,"cells":observations,"old_token_refusals":5,
        "same_bytes_new_revision_controls":5},sort_keys=True))
    record_testsuite_property("oi10_p7_4_3_resource_observation",json.dumps({
        "manifest_sha256":P743_SHA256,"elapsed_seconds":elapsed,
        "measured_scope":"five fixtures twice plus five stale-token refusals; no capacity claim"},sort_keys=True))


def test_p7_4_3_correspondence_faults(monkeypatch,record_testsuite_property):
    from dataclasses import replace
    import hashlib
    from audit_engine.semantic_audit.graph.analysis import traversal as traversal_module
    _,owner=p742_fixture(); snap=owner.capture(); req=p743_load()["contract"]["request"]
    reference=traversal_module.GraphTraversalEngine; original=reference.walk
    calls=[]
    def changed_steps(res): return replace(res,steps=tuple(reversed(res.steps)))
    def changed_hits(res): return replace(res,hits=())
    def changed_evidence(res): return replace(res,evidence=res.evidence[:-1])
    def changed_fingerprint(res): return replace(res,graph_fingerprint="graph:wrong")
    def changed_stop(res): return replace(res,truncated=True,stop_reason="max_visited_nodes")
    def changed_type(res):
        # Result field value equality alone would accept bool in place of int.
        evidence=next(e for e in res.evidence if type(e.provenance["edge_attributes"].get("v")) is int)
        evidence.provenance["edge_attributes"]["v"]=True
        return res
    for change in (changed_steps,changed_hits,changed_evidence,changed_fingerprint,changed_stop,changed_type):
        def wrong(self,*args,**kw):
            calls.append(change.__name__)
            return change(original(self,*args,**kw))
        with monkeypatch.context() as mp:
            mp.setattr(reference,"walk",wrong)
            assert p742_detached_review(owner,snap.version,req)=={"disposition":"REFUSE_CORRESPONDENCE"}
    def mutate_graph(self,*args,**kw):
        calls.append("mutated_graph")
        result=original(self,*args,**kw)
        self.graph.nodes[0].attributes["changed"]=True
        return result
    with monkeypatch.context() as mp:
        mp.setattr(reference,"walk",mutate_graph)
        assert p742_detached_review(owner,snap.version,req)=={"disposition":"REFUSE_CORRESPONDENCE"}
    # Force only edge-record hash collisions; snapshot/graph hashes unchanged.
    real_sha=hashlib.sha256
    class EdgeDigest:
        def hexdigest(self):return "0"*64
    def collision(data=b"",*args,**kw):
        if type(data) is bytes:
            try: value=json.loads(data)
            except (ValueError,UnicodeError): value=None
            if type(value) is dict and set(value)=={"source","target","relation","attributes","metadata"}:
                return EdgeDigest()
        return real_sha(data,*args,**kw)
    def unexpected(*args,**kw):
        calls.append("unexpected_collision_effect")
        raise AssertionError("collision must refuse before effect")
    with monkeypatch.context() as mp:
        mp.setattr(hashlib,"sha256",collision)
        mp.setattr(reference,"walk",unexpected)
        assert p742_detached_review(owner,snap.version,req)=={"disposition":"REFUSE_CORRESPONDENCE"}
    assert calls==["changed_steps","changed_hits","changed_evidence","changed_fingerprint","changed_stop","changed_type","mutated_graph"]
    assert owner.capture() is snap
    record_testsuite_property("oi10_p7_4_3_correspondence_faults",json.dumps({
        "manifest_sha256":P743_SHA256,"refusals":8,"effect_calls":calls,"collision_effect_calls":0,
        "forced_collision_not_natural":True,"fallback_or_publication":False},sort_keys=True))


def test_p7_4_3_concurrent_version_fence(monkeypatch,record_testsuite_property):
    from threading import Event,Thread
    from audit_engine.semantic_audit.graph.analysis import traversal as traversal_module
    _,owner=p742_fixture(); snap=owner.capture(); req=p743_load()["contract"]["request"]
    reference=traversal_module.GraphTraversalEngine; original=reference.walk
    arrived=Event();committed=Event();errors=[];calls=[]
    def advance():
        try:
            if not arrived.wait(5):raise AssertionError("reference did not arrive")
            owner.commit(snap.version,1,snap.raw)
        except Exception as exc:
            errors.append(str(exc))
        finally:
            committed.set()
    def effect(self,*args,**kw):
        calls.append("walk")
        result=original(self,*args,**kw)
        arrived.set()
        if not committed.wait(5):raise AssertionError("owner commit did not finish")
        return result
    worker=Thread(target=advance,daemon=True);worker.start()
    try:
        with monkeypatch.context() as mp:
            mp.setattr(reference,"walk",effect)
            got=p742_detached_review(owner,snap.version,req)
    finally:
        arrived.set()
        worker.join(timeout=6)
    assert not worker.is_alive() and not errors and calls==["walk"]
    assert got=={"disposition":"REFUSE_STALE_RESULT"}
    current=owner.capture();assert current.version.revision==1 and current.raw==snap.raw
    assert p742_detached_review(owner,current.version,req)["disposition"]=="DETACHED_REVIEW_ONLY"
    # Check post-capture failure separately; never return a partial result.
    capture=owner.capture; reads=[]
    def failed_capture():
        reads.append(True)
        if len(reads)==2:raise RuntimeError("controlled post-capture failure")
        return capture()
    with monkeypatch.context() as mp:
        mp.setattr(owner,"capture",failed_capture)
        assert p742_detached_review(owner,current.version,req)=={"disposition":"REFUSE_STALE_RESULT"}
    assert len(reads)==2
    record_testsuite_property("oi10_p7_4_3_concurrent_fence",json.dumps({
        "manifest_sha256":P743_SHA256,"synchronized_concurrent_revision_refusal":True,
        "post_capture_failure_refusal":True,"new_revision_review":True,"effect_calls":len(calls),
        "atomic_publication_claim":False},sort_keys=True))


P744_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7.4.4-Bounded-Detached-Disposition-51586845485.json'
P744_SHA256 = 'a166304fbe2735722d07bd3b0d776e4a3730acb6ab1acf51227d17a396396a9b'


def p744_load():
    return p731_load(P744_MANIFEST,P744_SHA256,"ae46/p7.4.4/bounded-detached-disposition/v1")


def test_p7_4_4_consolidated_qualification(tmp_path,monkeypatch,record_testsuite_property):
    import math
    m=p744_load(); prior=p743_load(); actual={}; resource={}
    def collect(name,value):
        if name=="oi10_p7_4_3_resource_observation":
            assert not resource
            resource.update(json.loads(value))
        else:
            assert name not in actual
            actual[name]=p36_commitment(name,value)
    with monkeypatch.context() as mp:
        test_p7_4_3_accepted_prototype_receipts(tmp_path,mp,collect)
    test_p7_4_3_permutation_qualification(collect)
    test_p7_4_3_exact_caps_and_revision(collect)
    with monkeypatch.context() as mp:
        test_p7_4_3_correspondence_faults(mp,collect)
    with monkeypatch.context() as mp:
        test_p7_4_3_concurrent_version_fence(mp,collect)
    assert actual==m["qualification_receipts"]
    assert m["qualification_inverse"]=={"oi10_p7_4_3_reconstructed_p7_4_2_tree":prior["source"]["tree"]}
    assert m["prior_manifest_sha256"]==P743_SHA256
    for key in ("contract","retained_counts","runtime_pins","qualification_pins","qualification_status","residual_status","other_residuals"):
        assert m[key]==prior[key]
    accepted=m["accepted_resource_observation"]
    assert p36_commitment("oi10_p7_4_3_resource_observation",json.dumps(accepted,sort_keys=True))==m["accepted_resource_receipt"]
    assert set(resource)==set(accepted)
    for k in ("manifest_sha256","measured_scope"):
        assert resource[k]==accepted[k]
    for observation in (resource,accepted):
        duration=observation["elapsed_seconds"]
        assert type(duration) is float and math.isfinite(duration) and duration>=0
    # Compare deterministic semantic scope, never require equal wall clock.
    assert m["source"]["tests"]==3761 and m["source"]["engine_tests"]==60
    assert m["source"]["failed"]==m["source"]["skipped"]==0
    assert m["source"]["junit_seconds"]<480
    assert m["decision"]["P7.4.3"]=="ACCEPTED_BOUNDED_INDEPENDENT_QUALIFICATION"
    assert m["decision"]["P7.4"]=="BOUNDED_DISPOSITION_CI_PENDING"
    assert m["decision"]["authority"]=="HOLD" and m["decision"]["OI10"]=="OPEN"
    assert all(v is False for k,v in m["decision"].items() if k.endswith("_authorized"))
    # Code pins are source segments (not moving investigation file blob).
    source=(ROOT/"tests/structural_organization/test_oi10_p7_1a_constructor_census.py").read_text(encoding="utf-8")
    top={n.name:n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
    for name,digest in m["test_only_function_pins"].items():
        assert hashlib.sha256(ast.get_source_segment(source,top[name]).encode("utf-8")).hexdigest()==digest
    record_testsuite_property("oi10_p7_4_4_consolidated_qualification",json.dumps({
        "manifest_sha256":P744_SHA256,"source":m["source"],"decision":m["decision"],
        "replayed_deterministic_receipts":len(actual),"resource_scope_replayed":True,
        "timings_compared":False,"retained_counts":m["retained_counts"],
        "test_only_function_pins":len(m["test_only_function_pins"])},sort_keys=True))


P744_GATES=("exact_source_and_receipts","independent_qualification","bounded_domain",
    "derived_correspondence_disclosed","observational_fence_disclosed","residuals_and_authority_retained")


def p744_disposition(action,gates):
    """Test-only closure decision, never an activation/authorization API."""
    if type(action) is not str or action not in ("retain_test_only","activate_production","native_cutover",
            "publish","incremental_reuse","relocate","discard"):
        return "REFUSE_ACTION"
    if type(gates) is not dict or set(gates)!=set(P744_GATES):
        return "REFUSE_GATE_SHAPE"
    if action!="retain_test_only" or any(gates[k] is not True for k in P744_GATES):
        return "HOLD"
    return "ELIGIBLE_BOUNDED_CLOSE_AFTER_CI"


def test_p7_4_4_disposition_boundary(record_testsuite_property):
    from itertools import product
    m=p744_load();d=m["disposition"]
    assert d["gates"]==list(P744_GATES)
    assert d["retained_route"]=="TEST_ONLY_EXPLICIT_DETACHED_REVIEW"
    assert d["occurrence_claim"]=="DERIVED_CORRESPONDENCE_NOT_KERNEL_ATTESTATION"
    assert d["currentness_claim"]=="OBSERVATIONAL_PRE_POST_NOT_ATOMIC_PUBLICATION"
    assert d["next"]=="P7_PROGRAM_CONSOLIDATION_AND_P8_ENTRY_ASSESSMENT_ONLY"
    actions=("retain_test_only","activate_production","native_cutover","publish","incremental_reuse","relocate","discard")
    outcomes=Counter()
    for bits in product((False,True),repeat=len(P744_GATES)):
        gates=dict(zip(P744_GATES,bits))
        for action in actions:
            result=p744_disposition(action,gates)
            assert result==("ELIGIBLE_BOUNDED_CLOSE_AFTER_CI" if action=="retain_test_only" and all(bits) else "HOLD")
            outcomes[result]+=1
    assert outcomes=={"HOLD":447,"ELIGIBLE_BOUNDED_CLOSE_AFTER_CI":1}
    good=dict.fromkeys(P744_GATES,True)
    for key in P744_GATES:
        missing=dict(good);missing.pop(key)
        assert p744_disposition("retain_test_only",missing)=="REFUSE_GATE_SHAPE"
        assert p744_disposition("retain_test_only",dict(good,**{key:1}))=="HOLD"
    for action in (None,"default","P8_ACTIVATE","close_OI10"):
        assert p744_disposition(action,good)=="REFUSE_ACTION"
    assert m["decision"]["P7.3"]=="CLOSED_BOUNDED_PILOT"
    assert m["decision"]["P7.4.1"]=="ACCEPTED_SPECIFICATION_ONLY"
    assert m["decision"]["P7.4.2"]=="ACCEPTED_TEST_ONLY_PROTOTYPE"
    assert all(v is False for k,v in m["decision"].items() if k.endswith("_authorized"))
    assert m["qualification_status"]==p743_load()["qualification_status"]
    assert m["residual_status"]==p743_load()["residual_status"]
    record_testsuite_property("oi10_p7_4_4_disposition_boundary",json.dumps({
        "manifest_sha256":P744_SHA256,"outcomes":outcomes,"missing_or_typed_gate_controls":12,
        "unknown_action_controls":4,"disposition":d,"authority":"HOLD","OI10":"OPEN"},sort_keys=True))


P7C_MANIFEST = 'docs/audit-engine/AE-46-S1.21-OI-10-R4c.3-P7-Consolidated-Closure-and-P8-Entry-Assessment-51591363578.json'
P7C_SHA256 = 'c608172a2d3abb5ecd42ed41e1d188b9891e17c9a93355e28f4a4daf4cb34ade'
P7C_GATES = ('exact_evidence', 'four_bounded_closures', 'residuals_retained', 'scope_distinguished', 'activation_fenced')


def p7c_load():
    return p731_load(P7C_MANIFEST,P7C_SHA256,"ae46/p7/consolidation-and-p8-entry/v1")


def test_p7_consolidation_historical_closures(tmp_path,monkeypatch,record_testsuite_property):
    m=p7c_load(); actual={}
    def collect(name,value):
        assert name not in actual
        actual[name]=p36_commitment(name,value)
    test_p7_4_4_consolidated_qualification(tmp_path,monkeypatch,collect)
    test_p7_4_4_disposition_boundary(collect)
    assert actual==m["p744_receipts"]
    assert m["p744_inverse"]=={"oi10_p7_4_4_reconstructed_p7_4_3_tree":p744_load()["source"]["tree"]}
    assert m["closure_manifests"]=={P7_1F_3_MANIFEST:P7_1F_3_MANIFEST_SHA256,
        P7_2_CLOSURE_MANIFEST:P7_2_CLOSURE_SHA256,P734_MANIFEST:P734_SHA256,P744_MANIFEST:P744_SHA256}
    f=p71f3_load_manifest(ROOT)
    p2=p731_load(P7_2_CLOSURE_MANIFEST,P7_2_CLOSURE_SHA256,"ae46/p7.2/bounded-closure/v1")
    p3=p734_load(); p4=p744_load()
    assert f["decision"]["bounded_P7_1_investigation"]=="SUFFICIENT_FOR_P7_2_AFTER_CLOSURE_CI"
    assert p2["decision"]["P7_2"]=="CLOSED_BOUNDED_PROTOTYPE"
    assert p3["decision"]["P7.3"]=="BOUNDED_PILOT_DISPOSITION_PENDING_CI"
    assert p4["decision"]["P7.3"]=="CLOSED_BOUNDED_PILOT"
    assert p4["decision"]["P7.4"]=="BOUNDED_DISPOSITION_CI_PENDING"
    assert m["closures"]=={'P7.1': 'CLOSED_BOUNDED_INVESTIGATION', 'P7.2': 'CLOSED_BOUNDED_PROTOTYPE', 'P7.3': 'CLOSED_BOUNDED_PILOT', 'P7.4': 'CLOSED_BOUNDED_TEST_ONLY'}
    for phase in (f,p2,p3,p4):
        assert phase["decision"]["OI10"]=="OPEN" and phase["decision"]["authority"]=="HOLD"
        assert not any(v for k,v in phase["decision"].items() if k.endswith("_authorized"))
        assert phase["qualification_status"]==m["qualification_status"]
        assert phase["other_residuals"]==m["other_residuals"]
    assert m["residual_crosswalk"]==f["residuals"]
    assert m["residual_status"]=={k:v["status"] for k,v in f["residuals"].items()}
    for phase in (p2,p3,p4):
        assert phase["residual_status"]==m["residual_status"]
    assert m["limitations"]==p4["disposition"]["limitations"]
    assert m["source"]["tests"]==3763 and m["source"]["engine_tests"]==60
    assert m["source"]["status"]=="passed" and m["source"]["failed"]==m["source"]["skipped"]==0
    record_testsuite_property("oi10_p7_consolidation_closures",json.dumps({
        "manifest_sha256":P7C_SHA256,"source":m["source"],"closures":m["closures"],
        "replayed_receipts":len(actual),"qualification_status":m["qualification_status"],
        "residual_status":m["residual_status"],"other_residuals":m["other_residuals"]},sort_keys=True))


def p7c_entry_disposition(action,gates):
    if type(action) is not str or action not in ("consolidate_and_assess","declare_global_p7_closed",
            "activate_p8","activate_consumer","publish","native_cutover","relocate","incremental_reuse"):
        return "REFUSE_ACTION"
    if type(gates) is not dict or set(gates)!=set(P7C_GATES):
        return "REFUSE_GATE_SHAPE"
    if action!="consolidate_and_assess" or any(gates[k] is not True for k in P7C_GATES):
        return "HOLD"
    return "ELIGIBLE_BOUNDED_CONSOLIDATION_AFTER_CI"


def test_p7_consolidation_p8_entry_boundary(record_testsuite_property):
    from itertools import product
    m=p7c_load()
    assert m["gates"]==list(P7C_GATES)
    assert m["requirements"]=={'P7_STRUCTURE': 'MET_BOUNDED', 'P7_BEHAVIOR': 'MET_BOUNDED', 'P7_FAILURE_MODES': 'MET_BOUNDED', 'P7_INVARIANTS': 'MET_BOUNDED', 'P7_ALL_REWORKED_FUNCTIONS': 'NOT_ESTABLISHED', 'P8_POLICY_FREE_GRAPH_ENGINE': 'NOT_ESTABLISHED', 'P8_DOCUMENTED_AUDIT_CONSUMER': 'NOT_ESTABLISHED', 'P8_OPTIONAL_BACKENDS': 'NOT_ESTABLISHED', 'P8_LATER_CONSUMER_NEUTRALITY': 'NOT_ESTABLISHED'}
    assert m["decision"]=={'P7_research': 'CONSOLIDATION_CI_PENDING', 'P7_overall_exit': 'NOT_ESTABLISHED', 'P8_entry': 'ASSESSMENT_ONLY', 'OI10': 'OPEN', 'authority': 'HOLD', 'production_change_authorized': False, 'consumer_activation_authorized': False, 'operational_publication_authorized': False, 'incremental_reuse_authorized': False, 'relocation_authorized': False, 'p8_activation_authorized': False}
    assert len(m["qualification_status"])==10 and len(m["residual_status"])==13
    assert m["next"]=="P8_ENTRY_READ_ONLY_BASELINE_ASSESSMENT_AFTER_CONSOLIDATION_CI"
    actions=("consolidate_and_assess","declare_global_p7_closed","activate_p8","activate_consumer",
        "publish","native_cutover","relocate","incremental_reuse")
    outcomes=Counter()
    for bits in product((False,True),repeat=len(P7C_GATES)):
        gates=dict(zip(P7C_GATES,bits))
        for action in actions:
            result=p7c_entry_disposition(action,gates)
            assert result==("ELIGIBLE_BOUNDED_CONSOLIDATION_AFTER_CI" if action=="consolidate_and_assess" and all(bits) else "HOLD")
            outcomes[result]+=1
    assert outcomes=={"HOLD":255,"ELIGIBLE_BOUNDED_CONSOLIDATION_AFTER_CI":1}
    good=dict.fromkeys(P7C_GATES,True)
    for k in P7C_GATES:
        missing=dict(good);missing.pop(k)
        assert p7c_entry_disposition("consolidate_and_assess",missing)=="REFUSE_GATE_SHAPE"
        assert p7c_entry_disposition("consolidate_and_assess",dict(good,**{k:1}))=="HOLD"
    for action in (None,"default","close_OI10"):
        assert p7c_entry_disposition(action,good)=="REFUSE_ACTION"
    record_testsuite_property("oi10_p7_consolidation_p8_entry",json.dumps({
        "manifest_sha256":P7C_SHA256,"requirements":m["requirements"],"decision":m["decision"],
        "outcomes":outcomes,"missing_or_typed_gate_controls":10,"unknown_action_controls":3,
        "next":m["next"]},sort_keys=True))


P80_MANIFEST = 'docs/audit-engine/AE-46-S1.21-P8.0-Read-Only-Architecture-Baseline-51593606464.json'
P80_SHA256 = 'f163666194570d4ce48de4080b67f9a8ee5037ff2d304020cf82d02bdcb62656'


def p80_load():
    return p731_load(P80_MANIFEST,P80_SHA256,"ae46/p8.0/read-only-architecture-baseline/v1")


def p80_scan(text,path):
    # Scope-insensitive lexical candidates, never a resolved invocation graph.
    from importlib.util import resolve_name
    tree=ast.parse(text)
    pkg=path.removesuffix(".py").replace("/",".").rsplit(".",1)[0]
    imports=[]; aliases=set(); dynamics=[]; calls=[]
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            for a in node.names:
                imports.append(a.name)
                if a.name.split(".")[0]=="graph_engine":
                    aliases.add(a.asname or a.name.split(".")[0])
        elif isinstance(node,ast.ImportFrom):
            mod=resolve_name("."*node.level+(node.module or ""),pkg) if node.level else node.module
            imports.append(mod)
            if mod.split(".")[0]=="graph_engine":
                aliases.update(a.asname or a.name for a in node.names if a.name!="*")
    for node in ast.walk(tree):
        if isinstance(node,ast.Call):
            name=spelling(node.func)
            if name.split(".")[0] in aliases:
                calls.append([node.lineno,node.col_offset,name])
            if not name or name.rsplit(".",1)[-1] in DYNAMIC:
                dynamics.append([node.lineno,node.col_offset,name])
    return {"imports":sorted(set(imports)),"call_candidates":sorted(calls),"dynamic_candidates":sorted(dynamics)}


def test_p8_0_pinned_architecture_inventory(tmp_path,monkeypatch,record_testsuite_property):
    m=p80_load();prior=p7c_load();captured={}
    def collect(name,value):
        assert name not in captured
        captured[name]=p36_commitment(name,value)
    test_p7_consolidation_historical_closures(tmp_path,monkeypatch,collect)
    test_p7_consolidation_p8_entry_boundary(collect)
    assert captured==m["prior_receipts"] and m["prior_manifest_sha256"]==P7C_SHA256
    assert m["prior_inverse"]==prior["source"]["tree"]
    for k in ("qualification_status","residual_status","other_residuals","residual_crosswalk"):
        assert m[k]==prior[k]
    assert m["decision"]==dict(prior["decision"],P7_research="CLOSED_BOUNDED_CONSOLIDATED",P8_entry="READ_ONLY_BASELINE_CI_PENDING")
    assert all(v is False for k,v in m["decision"].items() if k.endswith("_authorized"))
    tracked=git(ROOT,"ls-tree","-r","--name-only","HEAD","graph_engine","audit_engine").decode().splitlines()
    assert set(m["source_pins"])=={path for path in tracked if path.endswith(".py")}
    rows={}
    for path,oid in m["source_pins"].items():
        raw=git(ROOT,"show","HEAD:"+path)
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==oid
        # The isolated probe uses working files only after exact content check.
        assert (ROOT/path).read_bytes()==raw
        rows[path]=p80_scan(raw,path)
    g={k:v for k,v in rows.items() if k.startswith("graph_engine/")}
    a={k:v for k,v in rows.items() if k.startswith("audit_engine/")}
    assert len(g)==15 and len(a)==378
    roots=sorted({i.split(".")[0] for r in g.values() for i in r["imports"]})
    assert roots==m["graph_import_roots"]
    importers=sorted(k for k,r in a.items() if any(i.split(".")[0]=="graph_engine" for i in r["imports"]))
    assert importers==m["direct_audit_importers"]
    control=p80_scan("from graph_engine.model import semantic_graph as g\ng.Graph()\ng = other\ng.Graph()\ngetattr(g, name)()", "audit_engine/example.py")
    assert len(control["call_candidates"])==2 and len(control["dynamic_candidates"])==2
    record_testsuite_property("p8_0_architecture_inventory",json.dumps({
        "manifest_sha256":P80_SHA256,"graph_modules":len(g),"audit_modules":len(a),"graph_import_roots":roots,
        "direct_audit_importers":importers,"rows":rows,"binding_claim":"LEXICAL_CANDIDATES_NOT_RESOLVED_OR_EXECUTED",
        "decision":m["decision"],"gate_assessment":m["gate_assessment"]},sort_keys=True))


def test_p8_0_isolated_graph_engine_two_consumers(tmp_path,record_testsuite_property):
    import subprocess
    import sys
    m=p80_load();isolated=tmp_path/"neutral";isolated.mkdir()
    for path,oid in m["source_pins"].items():
        if not path.startswith("graph_engine/"):
            continue
        raw=git(ROOT,"show","HEAD:"+path)
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==oid
        dest=isolated/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
    probe=r'''
import importlib, importlib.util, json, pathlib, pkgutil, sys
root=pathlib.Path(sys.argv[1])
sys.path.insert(0,str(root))
assert importlib.util.find_spec("audit_engine") is None
import graph_engine
mods=sorted(m.name for m in pkgutil.walk_packages(graph_engine.__path__,"graph_engine."))
for name in mods:
    module=importlib.import_module(name)
    assert pathlib.Path(module.__file__).is_relative_to(root)
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from graph_engine.algorithms.strong_components import strongly_connected_components
from graph_engine.algorithms.bounded_traversal import drive
from graph_engine.model.versioned_snapshot import encode_working_graph, decode_graph
from graph_engine.queries.membership import missing_node_ids
from graph_engine.queries.results import GraphQueryResult
observations=[]
for entity,relation in [("module","IMPORTS"),("scientific_claim","SUPPORTED_BY")]:
    graph=SemanticGraph()
    for n in ("A","B","C"):
        graph.add_node(SemanticNode(n,entity))
    for u,v in (("A","B"),("B","A")):
        graph.add_edge(SemanticEdge(u,v,relation))
    assert sorted(strongly_connected_components(["A","B","C"],graph.edges))==[["A","B"],["C"]]
    state=drive("A",1,5,5,lambda n:[(rel,rel.target_id) for rel in graph.edges if rel.source_id==n],
                lambda pending,edge: edge.relation_type)
    assert [(h.node,h.depth) for h in state.hits]==[("B",1)]
    assert missing_node_ids(graph,["C","X","X"])==["X","X"]
    assert graph.to_dict()==decode_graph(encode_working_graph(graph)).to_dict()
    assert GraphQueryResult("q",("B",)).to_dict()["entities"]==["B"]
    for bad in (SemanticEdge("A","missing",relation),):
        try:graph.add_edge(bad)
        except ValueError:pass
        else:raise AssertionError("dangling edge admitted")
    assert len(graph.edges)==2
    observations.append({"domain":entity,"scc":[["A","B"],["C"]],"one_hop":["B"],"dangling_refused":True,"round_trip":True})
assert not any(n=="audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
assert not any(n in sys.modules for n in ("networkx","scipy","igraph","graph_tool","snap"))
print(json.dumps({"modules":["graph_engine"]+mods,"observations":observations,"audit_absent":True,"optional_backends_not_loaded":True},sort_keys=True))
'''
    result=subprocess.run([sys.executable,"-I","-S","-c",probe,str(isolated)],cwd=tmp_path,
                          capture_output=True,text=True,check=True,timeout=30)
    observed=json.loads(result.stdout)
    assert len(observed["modules"])==15
    assert observed["audit_absent"] and observed["optional_backends_not_loaded"]
    assert len(observed["observations"])==2
    record_testsuite_property("p8_0_isolated_graph_engine",json.dumps(observed,sort_keys=True))


def test_p8_0_backend_selection_boundary(record_testsuite_property):
    # Execute only pure selection and unknown-name refusal; no native adapter
    # creation, availability claim, or performance contest.
    import runpy
    m=p80_load();prefix="audit_engine/semantic_audit/graph/backend/"
    for name in ("backend_selector.py","backend_factory.py"):
        raw=(ROOT/(prefix+name)).read_bytes()
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==m["source_pins"][prefix+name]
    Selector=runpy.run_path(str(ROOT/(prefix+"backend_selector.py")))["BackendSelectionPolicy"]
    Factory=runpy.run_path(str(ROOT/(prefix+"backend_factory.py")))["BackendFactory"]
    assert set(Factory._ADAPTERS)==set(m["backend_names"])
    class Registry:
        def describe(self):
            return {n:{"available":n in ("networkx","scipy"),"fixture_capability":n!="scipy"} for n in m["backend_names"]}
    selector=Selector(Registry())
    assert selector.find_backends({"fixture_capability":True})==["networkx"]
    assert selector.select({},preferred_backend="scipy")=="scipy"
    refused=[]
    for name in ("igraph","graph-tool","snap"):
        try:selector.select({},preferred_backend=name)
        except ValueError:refused.append(name)
        else:raise AssertionError("unavailable choice admitted")
    try: selector.select({"fixture_capability":"impossible"})
    except ValueError:pass
    else:raise AssertionError("empty candidate set admitted")
    try:Factory().create("unknown",None)
    except ValueError:pass
    else:raise AssertionError("unknown backend admitted")
    record_testsuite_property("p8_0_backend_selection_boundary",json.dumps({
        "backend_names":m["backend_names"],"fixture_only":True,"unavailable_refusals":refused,
        "native_execution":False,"unavailable_not_fallback":True,"unknown_factory_refused":True,
        "empty_selection_refused":True,"authority":"HOLD"},sort_keys=True))
