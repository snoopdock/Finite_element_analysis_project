"""F2k.6B.1: characterize the actual occurrence representation.

These are deliberately adverse compatibility experiments, not positive
certification of the defects they expose. A remains a source-verified
historical comparator; B uses the real production kernel. No runtime patch.
"""
import ast
import json
import re
import sys
from contextlib import nullcontext
from unittest.mock import patch

import pytest

import test_f2k6_production_traversal as prior
from graph_engine.algorithms import bounded_traversal as kernel
from tools.scan_f1_compatibility import scan, git

ROOT = prior.ROOT
walk = prior.spec.walk
PINS = {
    prior.KERNEL: "0590dd76d33970d8e2e9618ee6a4073265c830a8",
    prior.candidate.REFERENCE: "0b321e8a3e1c2d6e750c8dcca47db13ae1de6b91",
    prior.candidate.NETWORKX: "62fc7941844a42e87af68862a8353179982350fe",
    prior.candidate.ADAPTER: "2c9b97d0b66caa5b462762a45871b46fa9462581",
}
# Independent expected row position sequences for three distinct rows.
# The appended/repeated values are intentionally legacy synthetic rows:
# this table does not confer authentic source occurrence identity on them.
OPERATIONS = (
    ("append", (0,1,2,0), "lookup_fault"),
    ("extend", (0,1,2,2,0), "lookup_fault"),
    ("insert", (0,2,1,2), "lookup_fault"),
    ("pop", (1,2), "wrong_token"),
    ("remove", (0,2), "wrong_token"),
    ("reverse", (2,1,0), "wrong_token"),
    ("setitem", (2,1,2), "wrong_token"),
    ("slice_assign", (2,0,2), "wrong_token"),
    ("delitem", (1,2), "wrong_token"),
    ("del_slice", (2,), "wrong_token"),
    ("iadd", (0,1,2,0), "lookup_fault"),
    ("imul", (0,1,2,0,1,2), "lookup_fault"),
    ("clear", (), "unused_stale_lane"),
    ("base_reverse", (2,1,0), "wrong_token"),
    ("sort", (2,1,0), "preserved"),
    ("append_sort", (0,0,1,2), "sort_fault"),
)
IDS = [r[0] for r in OPERATIONS]


def emit(record, key, payload):
    record("f2k6b_" + key, prior.spec.wire(payload))


def change(rows, name, key):
    # The operation is performed on the returned container, not on a
    # manufactured token trace. The expected sequences above are independent.
    if name == "append":
        rows.append(rows[0])
    elif name == "extend":
        rows.extend([rows[2], rows[0]])
    elif name == "insert":
        rows.insert(1, rows[2])
    elif name == "pop":
        rows.pop(0)
    elif name == "remove":
        rows.remove(rows[1])
    elif name == "reverse":
        rows.reverse()
    elif name == "setitem":
        rows[0] = rows[2]
    elif name == "slice_assign":
        rows[:2] = [rows[2], rows[0]]
    elif name == "delitem":
        del rows[0]
    elif name == "del_slice":
        del rows[:2]
    elif name == "iadd":
        rows += [rows[0]]
    elif name == "imul":
        rows *= 2
    elif name == "clear":
        rows.clear()
    elif name == "base_reverse":
        list.reverse(rows)
    elif name == "sort":
        rows.sort(key=key, reverse=True)
    elif name == "append_sort":
        rows.append(rows[0])
        rows.sort(key=key)
    else:
        raise AssertionError(name)
    return rows


def indexed():
    rows = kernel.IndexedRows()
    for i in range(3):
        rows.append_indexed(i, i)
    return rows


def test_source_bound_occurrence_census(record_testsuite_property):
    for path, oid in PINS.items():
        raw = git(ROOT, "show", "HEAD:" + path)
        assert prior.mut.blob(raw) == oid
        assert (ROOT/path).read_bytes() == raw
    names = ("IndexedRows", "token_at", "_traversal_kernel", "_candidate_edges",
             "_build_adjacency", "append_indexed")
    pattern = re.compile(r"\b(?:" + "|".join(names) + r")\b", re.ASCII)
    dotted = re.compile(r"graph_engine[./]algorithms[./]bounded_traversal", re.ASCII)
    report = scan(ROOT, symbols=names, anchors={"graph_engine.algorithms.bounded_traversal"},
                  token=pattern, dotted=dotted, all_regular=True,
                  schema="ae46/f2k6b-occurrence-census/v1")
    rows = report["rows"]
    assert report["entry_count"] == len(rows) == 2581
    assert report["statuses"] == {"excluded_opaque_format": 13, "scanned": 2568}
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative")
                   for r in rows)
    candidates = []
    for row in rows:
        if not (row.get("symbol_lines") or row.get("dotted_lines") or row.get("target_imports")):
            continue
        path = row["path"]
        item = {"path": path, "blob": row["blob"], "status": row["status"],
                "symbol_lines": row.get("symbol_lines", []), "dotted_lines": row.get("dotted_lines", []),
                "target_imports": row.get("target_imports", []),
                "role": ("known_production_seam" if path in PINS else
                         "test_or_tool_candidate" if path.startswith(("tests/", "tools/")) else
                         "unresolved_text_or_source_candidate")}
        if path.endswith((".py", ".pyi")) and row["status"] == "scanned":
            parsed = ast.parse(git(ROOT, "show", "HEAD:" + path))
            item["definitions"] = [(n.name, n.lineno) for n in ast.walk(parsed)
                                   if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in names]
            item["calls"] = [(ast.unparse(n.func), n.lineno) for n in ast.walk(parsed)
                             if isinstance(n, ast.Call) and
                             ast.unparse(n.func).split(".")[-1] in names]
        candidates.append(item)
    assert set(PINS) <= {r["path"] for r in candidates}
    emit(record_testsuite_property, "source_census", {
        "commit": report["commit"], "tree": report["tree"], "pins": PINS,
        "statuses": report["statuses"], "ast_statuses": report["ast_statuses"],
        "candidates": candidates, "opaque_paths": [r["path"] for r in rows if r["status"] != "scanned"],
        "scope": "lexical/AST screening; unresolved dynamic and external consumers, not a closed-world proof",
    })


@pytest.mark.parametrize("name,expected,disposition", OPERATIONS, ids=IDS)
def test_container_mutation_characterization(name, expected, disposition, record_testsuite_property):
    rows = indexed()
    plain = [0,1,2]
    change(plain, name, lambda x: x)
    assert tuple(plain) == expected
    if disposition == "sort_fault":
        with pytest.raises(AssertionError):
            change(rows, name, lambda x: x)
        assert list(rows) == [0,1,2,0] and rows.tokens == [0,1,2]
        observed, faults = (), []
    else:
        change(rows, name, lambda x: x)
        assert tuple(rows) == expected
        observed, faults = [], []
        for i in range(len(rows)):
            try:
                observed.append(kernel.token_at(rows, i))
            except IndexError:
                faults.append(i)
        if disposition == "lookup_fault":
            assert faults == list(range(3,len(rows))) and observed == [0,1,2]
        elif disposition == "wrong_token":
            assert not faults and tuple(observed) != expected
        elif disposition == "unused_stale_lane":
            assert not observed and rows.tokens == [0,1,2]
        else:
            assert disposition == "preserved" and tuple(observed) == expected and not faults
    emit(record_testsuite_property, "container_" + name, {
        "expected_rows": expected, "actual_rows": list(rows), "lane": rows.tokens,
        "observed_tokens": observed, "lookup_fault_indices": faults, "disposition": disposition,
    })


def exercise(name, *, historical=False, plain=False, cap=None, adjacency=False):
    """Actual subclass override with a historical or production base method."""
    class LegacyExtension(walk.GraphTraversalEngine):
        def _build_adjacency(self):
            outgoing, incoming = super()._build_adjacency()
            if adjacency:
                rows = outgoing["a"]
                if plain:
                    rows = outgoing["a"] = list(rows)
                change(rows, name, lambda e: e.target_id)
            return outgoing, incoming

        def _candidate_edges(self, node_id, **kwargs):
            rows = super()._candidate_edges(node_id, **kwargs)
            if node_id == "a" and not adjacency:
                if plain:
                    rows = list(rows)
                change(rows, name, lambda row: row[1])
            return rows

    ctx = prior.historical_comparison() if historical else nullcontext()
    effects, tokens = [], []
    original_effect = walk.EvidenceRecord.from_edge
    original_begin = kernel.State.begin
    def begin(state, token, neighbor):
        pending = original_begin(state, token, neighbor)
        if pending is not None:
            tokens.append((pending.token, pending.neighbor))
        return pending
    def effect(cls, edge):
        effects.append(edge.target_id)
        return original_effect(edge)
    with ctx, patch.object(kernel.State, "begin", begin), patch.object(
            walk.EvidenceRecord, "from_edge", classmethod(effect)):
        engine = LegacyExtension(prior.candidate.legacy.graph([
            ("a","b","R"), ("a","c","R"), ("a","d","R")]))
        try:
            result = engine.walk("a", max_depth=1, max_steps=cap)
        except (IndexError, AssertionError) as exc:
            return None, effects, tokens, type(exc).__name__
        return result, effects, tokens, None


@pytest.mark.parametrize("name,expected,disposition", OPERATIONS, ids=IDS)
def test_actual_legacy_candidate_override(name, expected, disposition, record_testsuite_property):
    a, ae, at, ax = exercise(name, historical=True)
    plain, pe, pt, px = exercise(name, plain=True)
    actual, effects, tokens, error = exercise(name)
    neighbors = ["bcd"[i] for i in expected]
    assert ax is px is None and a == plain and ae == pe == neighbors
    assert at == [] and pt == [(None,n) for n in neighbors]
    assert a.examined_edges == len(expected)
    assert [s.traversed_to for s in a.steps] == neighbors
    if disposition == "lookup_fault":
        assert actual is None and error == "IndexError"
        assert effects == neighbors[:3] and tokens == list(zip(range(3), effects))
    elif disposition == "sort_fault":
        assert actual is None and error == "AssertionError" and not effects and not tokens
    else:
        assert actual == a and error is None and effects == neighbors
        if disposition == "preserved":
            assert tokens == list(zip(expected, neighbors))
        elif disposition == "wrong_token":
            assert tokens == list(zip(range(len(neighbors)), neighbors))
            assert [t for t,_ in tokens] != list(expected)
        else:
            assert disposition == "unused_stale_lane" and not tokens
    emit(record_testsuite_property, "actual_" + name, {
        "historical_A_steps": neighbors, "plain_B_equal_A": True, "actual_B_equal_A": actual == a,
        "actual_effects": effects, "actual_pending_tokens": tokens, "actual_error": error,
        "disposition": disposition, "scope": "explicit synthetic private subclass, not a discovered repository caller",
    })


@pytest.mark.parametrize("cap", (2,3))
def test_lookup_before_step_refusal(cap, record_testsuite_property):
    a, ae, _, ax = exercise("append", historical=True, cap=cap)
    p, pe, _, px = exercise("append", plain=True, cap=cap)
    b, be, bt, bx = exercise("append", cap=cap)
    assert ax is px is None and a == p
    assert a.truncated and a.stop_reason == "max_traversal_steps" and a.examined_edges == cap
    assert ae == pe == list("bcd")[:cap]
    if cap == 2:
        assert bx is None and b == a and be == ae
    else:
        assert bx == "IndexError" and b is None and be == ae
    emit(record_testsuite_property, "step_refusal_" + str(cap), {
        "legacy_reason": a.stop_reason, "legacy_effects": ae, "actual_effects": be,
        "actual_pending": bt, "actual_error": bx, "actual_equal": a == b,
        "disposition": "defect reached" if cap == 3 else "defect masked by earlier valid lookup",
    })


def test_adjacency_override_failure_before_effect(record_testsuite_property):
    a, ae, _, ax = exercise("append", historical=True, adjacency=True)
    plain, pe, _, px = exercise("append", plain=True, adjacency=True)
    b, be, bt, bx = exercise("append", adjacency=True)
    assert ax is px is None and a == plain and ae == pe == ["b","b","c","d"]
    assert b is None and bx == "IndexError" and be == bt == []
    emit(record_testsuite_property, "adjacency_append", {
        "historical_effects": ae, "plain_B_equal_A": True, "actual_effects": be,
        "actual_error": bx, "phase": "candidate construction before any examination",
    })


def test_alias_reversal_is_not_observable_from_values(record_testsuite_property):
    case, graph = prior.obs.alias_graph()
    assert graph.edges[0] is graph.edges[1]
    class ReversingAdjacency(walk.GraphTraversalEngine):
        def _build_adjacency(self):
            outgoing, incoming = super()._build_adjacency()
            rows = outgoing["a"]
            assert rows[0] is rows[1] and rows.tokens == [0,1]
            rows.reverse()
            assert rows[0] is rows[1] and rows.tokens == [0,1]
            return outgoing, incoming
    baseline = prior.obs.call(walk.GraphTraversalEngine(graph), case)
    actual = ReversingAdjacency(graph)
    tokens = []
    begin = kernel.State.begin
    def observed(state, token, neighbor):
        pending = begin(state, token, neighbor)
        if pending is not None:
            tokens.append(pending.token)
        return pending
    with patch.object(kernel.State, "begin", observed):
        result = prior.obs.call(actual, case)
    assert baseline == result and tokens == [0,1]
    # The specified reverse operation permutes occurrence positions 0 and 1.
    # Equality and even edge object identity cannot detect the permutation.
    emit(record_testsuite_property, "alias_reverse", {
        "expected_position_permutation": [1,0], "actual_tokens": tokens,
        "same_public_result": True, "same_object_at_both_positions": True,
        "disposition": "silent positional mismatch",
    })


@pytest.mark.parametrize("kind", ("list", "tuple", "slice", "copy", "iterator"))
def test_untagged_provider_computational_admission(kind, record_testsuite_property):
    rows = indexed()
    provider = {
        "list": lambda: list(rows), "tuple": lambda: tuple(rows),
        "slice": lambda: rows[:], "copy": rows.copy, "iterator": lambda: iter(rows),
    }[kind]
    # Use ordinary incidence pairs; conversion deliberately removes provenance.
    pairs = kernel.IndexedRows()
    for i in range(3):
        pairs.append_indexed((i,str(i)),i)
    rows = pairs
    if kind == "copy":
        provider = rows.copy
    values = provider()
    calls = []
    def effect(pending, edge):
        calls.append((pending.token, edge))
        return edge
    result = kernel.drive("r",1,None,None,lambda _: values,effect)
    assert calls == [(None,i) for i in range(3)]
    assert result.examined == 3 and [h.node for h in result.hits] == ["0","1","2"]
    emit(record_testsuite_property, "untagged_" + kind, {
        "provider_type": type(values).__name__, "effects": calls, "C": "inconclusive",
        "examined": result.examined, "disposition": "computationally admitted",
    })


def test_sort_key_exception_and_identity(record_testsuite_property):
    marker = RuntimeError("key sentinel")
    receipts = []
    for rows in ([0,1,2], indexed()):
        seen = []
        def key(value):
            seen.append(value)
            if value == 1:
                raise marker
            return value
        with pytest.raises(RuntimeError) as failure:
            rows.sort(key=key)
        assert failure.value is marker and seen == [0,1] and list(rows) == [0,1,2]
        if isinstance(rows,kernel.IndexedRows):
            assert rows.tokens == [0,1,2]
        receipts.append({"type": type(rows).__name__, "key_calls": seen, "exception_identity": True})
    emit(record_testsuite_property, "sort_key_fault", receipts)


def test_sort_callback_container_observation(record_testsuite_property):
    # CPython documents empty-list visibility during builtin list.sort.
    # The paired temporary in IndexedRows.sort changes this observation.
    assert sys.implementation.name == "cpython"
    observed = []
    for rows in ([0,1,2], indexed()):
        seen = []
        def key(value):
            seen.append(len(rows))
            return -value
        rows.sort(key=key)
        assert rows == [2,1,0]
        observed.append(seen)
    assert observed == [[0,0,0],[3,3,3]]
    emit(record_testsuite_property, "sort_callback_visibility", {
        "implementation": sys.implementation.name, "plain": observed[0],
        "indexed": observed[1], "disposition": "private callback observation differs",
    })


def test_exact_list_type_assumption(record_testsuite_property):
    # Explicitly construct the undocumented external assumption, rather
    # than asserting that a repository consumer actually uses it.
    class ExactListConsumer(walk.GraphTraversalEngine):
        def _candidate_edges(self, *args, **kwargs):
            rows = super()._candidate_edges(*args, **kwargs)
            if type(rows) is not list:
                raise TypeError("exact list sentinel")
            return rows
    g = prior.candidate.legacy.graph([("a","b","R")])
    with prior.historical_comparison():
        original = ExactListConsumer(g).walk("a")
    assert original.visited_nodes == ("b",)
    with pytest.raises(TypeError, match="exact list sentinel"):
        ExactListConsumer(g).walk("a")
    emit(record_testsuite_property, "exact_type", {
        "historical": "returned", "production": "TypeError",
        "scope": "synthetic undocumented exact-type assumption; not a public compatibility guarantee",
    })
