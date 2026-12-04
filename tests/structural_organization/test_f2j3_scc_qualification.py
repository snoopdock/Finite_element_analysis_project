"""F2j.3: finite independent qualification of the actual legacy method."""
from collections import deque
from copy import deepcopy
import hashlib
import importlib
import inspect
import json
from pathlib import Path
import sys
import textwrap
from types import MethodType

import pytest

import test_f2j1_scc_boundary as baseline

ROOT = Path(__file__).resolve().parents[2]
impact = importlib.import_module("audit_engine.semantic_audit.graph.analysis.impact")
model = importlib.import_module("graph_engine.model.semantic_graph")
PIN = "b75f2185d1f8776be644c8a6d84d54f166d80ef7"
leaf = importlib.import_module("graph_engine.algorithms.strong_components")
REL = {"IMPORTS", "DEPENDS_ON"}


def emit(record, key, value):
    record("f2j3_" + key, json.dumps(value, sort_keys=True, ensure_ascii=True))


def canonical(blocks):
    return sorted(tuple(sorted(b)) for b in blocks)


def cover(nodes, blocks):
    if not isinstance(blocks, list) or any(not isinstance(b, list) or not b for b in blocks):
        return False
    flat = [v for b in blocks for v in b]
    return len(flat) == len(set(flat)) == len(nodes) and set(flat) == set(nodes)


def closure_partition(nodes, pairs):
    n = len(nodes)
    reach = [[i == j or (u, v) in pairs for j, v in enumerate(nodes)]
             for i, u in enumerate(nodes)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                reach[i][j] = reach[i][j] or (reach[i][k] and reach[k][j])
    remaining = set(range(n))
    out = []
    while remaining:
        i = min(remaining)
        group = [j for j in range(n) if reach[i][j] and reach[j][i]]
        assert set(group) <= remaining
        remaining.difference_update(group)
        out.append([nodes[j] for j in group])
    return out


def structural_check(nodes, pairs, blocks):
    # Raw cover, two independent internal reachability checks, and Kahn
    # elimination of quotient built from ALL original cross-component arcs.
    if not cover(nodes, blocks):
        return False
    owner = {v: i for i, b in enumerate(blocks) for v in b}
    forward = {v: set() for v in nodes}
    backward = {v: set() for v in nodes}
    quotient = {i: set() for i in range(len(blocks))}
    indegree = [0] * len(blocks)
    for u, v in pairs:
        i, j = owner[u], owner[v]
        if i == j:
            forward[u].add(v)
            backward[v].add(u)
        elif j not in quotient[i]:
            quotient[i].add(j)
            indegree[j] += 1

    def reachable(root, adjacency):
        seen, queue = {root}, deque([root])
        while queue:
            for v in adjacency[queue.popleft()]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        return seen

    for block in blocks:
        if any(reachable(block[0], adj) != set(block)
               for adj in (forward, backward)):
            return False
    queue = deque(i for i, d in enumerate(indegree) if not d)
    removed = 0
    while queue:
        i = queue.popleft()
        removed += 1
        for j in quotient[i]:
            indegree[j] -= 1
            if indegree[j] == 0:
                queue.append(j)
    return removed == len(blocks)


def partitions(nodes):
    if not nodes:
        yield []
        return
    for blocks in partitions(nodes[:-1]):
        for i in range(len(blocks)):
            yield [b + [nodes[-1]] if j == i else b[:] for j, b in enumerate(blocks)]
        yield [b[:] for b in blocks] + [[nodes[-1]]]


def graph(nodes, edges):
    g = model.SemanticGraph()
    for v in nodes:
        g.add_node(model.SemanticNode(v, "PythonModule", {"path": v + ".py"}))
    for edge in edges:
        g.add_edge(model.SemanticEdge(*edge))
    return g


def observe(method, scope, on_line=None, trace_code=None):
    code = method.__func__.__code__
    captures = []

    def trace(frame, event, arg):
        if trace_code is not None and frame.f_code is trace_code:
            if event == "line" and on_line is not None:
                on_line(frame)
            return trace
        if frame.f_code is not code:
            # Python 3.11 executes the projection comprehension in a child
            # code object; 3.12+ may inline it. Observe only exact direct
            # child code identities for line coverage, never their returns.
            if on_line is not None and any(frame.f_code is c for c in code.co_consts):
                if event == "line":
                    on_line(frame)
                return trace
            return None
        if event == "call":
            frame.f_trace_lines = on_line is not None and trace_code is None
        elif event == "line" and on_line is not None:
            on_line(frame)
        elif event == "return":
            captures.append(deepcopy(frame.f_locals.get("components")))
        return trace

    previous = sys.gettrace()
    try:
        sys.settrace(trace)
        result = method(set(scope))
    finally:
        sys.settrace(previous)
    assert len(captures) == 1
    return result, captures[0]


def support(edges, nodes):
    return {(e[0], e[1]) for e in edges
            if e[0] in nodes and e[1] in nodes and e[2] in REL}


def expected_rows(g, expected):
    # Independent grouping and identity preimage; existing fingerprint primitive
    # is intentionally shared, so this is not an independent hash oracle.
    out = []
    for block in expected:
        members = set(block)
        internal = [e for e in g.edges if e.source_id in members
                    and e.target_id in members and e.relation_type in REL]
        loop = any(e.source_id == e.target_id for e in internal)
        if len(block) == 1 and not loop:
            continue
        ids = sorted(impact.edge_fingerprint(e) for e in internal)
        relations = sorted({e.relation_type for e in internal})
        payload = {"node_ids": sorted(block), "relations": relations,
                   "edge_evidence_ids": ids}
        cid = "dependency-cycle:" + hashlib.sha256(json.dumps(
            payload, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode()).hexdigest()[:24]
        out.append({"cycle_id": cid, "node_ids": sorted(block),
                    "relation_types": relations, "edge_count": len(internal),
                    "evidence_ids": sorted(set(ids)), "self_loop": loop,
                    "interpretation": "observed_structural_dependency_cycle"})
    return sorted(out, key=lambda x: x["cycle_id"])


def verify(nodes, edges, scope=None, on_line=None):
    g = graph(nodes, edges)
    v = sorted(nodes if scope is None else scope)
    pairs = support(edges, v)
    expected = closure_partition(v, pairs)
    before = deepcopy(g.to_dict())
    analyzer = impact.ImpactAnalyzer(g)
    result, raw = observe(analyzer._dependency_cycles, v, on_line,
                          leaf.strongly_connected_components.__code__ if on_line else None)
    previous, previous_raw = observe(MethodType(baseline.original_method(), analyzer), v)
    assert previous_raw == raw
    assert previous == result
    def wire(value):
        rows, status, evidence, observations, scanned = value
        return json.dumps([rows, status, [e.to_dict() for e in evidence],
                           [o.to_dict() for o in observations], scanned],
                          ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    assert wire(previous) == wire(result)
    assert g.to_dict() == before
    if not v:
        assert raw is None and result == ([], "complete", (), (), 0)
        raw = []
    else:
        assert raw is not None
    assert cover(v, raw)
    assert canonical(raw) == canonical(expected)
    assert structural_check(v, pairs, raw)
    assert all(b == sorted(b) for b in raw)
    owner = {x: i for i, b in enumerate(raw) for x in b}
    assert all(owner[u] <= owner[w] for u, w in pairs)
    rows, status, evidence, observations, scanned = result
    assert status == "complete" and scanned == (len(edges) if v else 0)
    assert rows == expected_rows(g, expected)
    ids = {i for row in rows for i in row["evidence_ids"]}
    assert [e.evidence_id for e in evidence] == sorted(ids)
    assert {i for o in observations for i in o.evidence_ids} == ids
    assert len({o.observation_id for o in observations}) == len(observations)
    for o in observations:
        assert o.metadata["impact_role"] == "dependency_cycle"
        assert any(o.metadata["cycle_node_ids"] == r["node_ids"]
                   and set(o.evidence_ids) <= set(r["evidence_ids"]) for r in rows)
    return result, raw, expected


def test_pinned_actual_source(record_testsuite_property):
    path = ROOT / "audit_engine/semantic_audit/graph/analysis/impact.py"
    raw = path.read_bytes()
    assert baseline.blob_id(raw) == baseline.CURRENT_IMPACT_BLOB
    assert baseline.blob_id(baseline.inverse_source()) == PIN
    assert baseline.blob_id((ROOT / baseline.LEAF_PATH).read_bytes()) == baseline.LEAF_BLOB
    assert Path(inspect.getsourcefile(impact.ImpactAnalyzer._dependency_cycles)).resolve() == path
    emit(record_testsuite_property, "source", {"historical_blob": PIN, "caller_blob": baseline.CURRENT_IMPACT_BLOB,
                                            "leaf_blob": baseline.LEAF_BLOB, "method": "_dependency_cycles"})


@pytest.mark.parametrize("n,expected_checks", [(0, 1), (1, 2), (2, 32), (3, 2560)])
def test_exhaustive_actual_and_checker(n, expected_checks, record_testsuite_property):
    nodes = [chr(97+i) for i in range(n)]
    checks = accepted = executions = 0
    digest = hashlib.sha256()
    for mask in range(1 << (n*n)):
        pairs = {(u, v) for i, u in enumerate(nodes) for j, v in enumerate(nodes)
                 if mask & (1 << (i*n+j))}
        edges = [(u, v, "IMPORTS") for u, v in sorted(pairs)]
        result, raw, expected = verify(nodes, edges)
        executions += 1
        for candidate in partitions(nodes):
            actual = structural_check(nodes, pairs, candidate)
            assert actual == (canonical(candidate) == canonical(expected)), (mask, candidate)
            checks += 1
            accepted += int(actual)
        digest.update((json.dumps({"mask": mask, "partition": raw, "rows": result[0],
                                   "status": result[1], "scanned": result[-1],
                                   "evidence": [e.evidence_id for e in result[2]],
                                   "observations": [o.observation_id for o in result[3]]},
                                  sort_keys=True, separators=(",", ":"))+"\n").encode())
    assert executions == accepted == 1 << (n*n)
    assert checks == expected_checks
    emit(record_testsuite_property, "exhaustive_" + str(n), {
        "n": n, "executions": executions, "partition_code_reached": executions if n else 0,
        "mask_first": 0, "mask_last": executions-1, "candidate_checks": checks,
        "accepted": accepted, "rejected": checks-accepted, "digest": digest.hexdigest()})


@pytest.mark.parametrize("bad", [
    [["a", "b", "c"]], [["a"], ["b"], ["c"]], [["a", "b"]],
    [["a", "b"], ["b", "c"]], [["a", "b"], ["x"]], [["a", "b"], ["c"], []],
], ids=["merge", "split", "missing", "duplicate", "foreign", "empty"])
def test_checker_rejects_bad_partition(bad, record_testsuite_property):
    nodes, pairs = ["a", "b", "c"], {("a","b"), ("b","a"), ("b","c")}
    assert structural_check(nodes, pairs, [["a","b"],["c"]])
    assert not structural_check(nodes, pairs, bad)
    emit(record_testsuite_property, "bad_" + hashlib.sha256(repr(bad).encode()).hexdigest()[:10],
         {"rejected": bad})


@pytest.mark.parametrize("family", ["permutation","rename","transpose","duplicate","toggle","isolate"])
def test_metamorphic(family, record_testsuite_property):
    nodes = ["a","b","c","d"]
    edges = [("a","b","IMPORTS"),("b","a","DEPENDS_ON"),("b","c","IMPORTS"),
             ("c","c","IMPORTS"),("d","a","CALLS")]
    first, p, _ = verify(nodes, edges)
    new_nodes, new_edges = nodes[:], edges[:]
    mapping = dict(zip(nodes, ["z","x","q","r"]))
    if family == "permutation":
        new_nodes, new_edges = nodes[::-1], edges[::-1]
    elif family == "rename":
        new_nodes = list(mapping.values())
        new_edges = [(mapping[u],mapping[v],r) for u,v,r in edges]
    elif family == "transpose":
        new_edges = [(v,u,r) for u,v,r in edges]
    elif family == "duplicate":
        new_edges.append(edges[0])
    elif family == "toggle":
        new_edges.append(("c","a","IMPORTS"))
    else:
        new_nodes.append("isolated")
    second, q, _ = verify(new_nodes, new_edges)
    if family == "permutation":
        assert p == q and first == second
    elif family == "rename":
        assert canonical([[mapping[v] for v in b] for b in p]) == canonical(q)
    elif family == "toggle":
        assert all(any(set(b) <= set(c) for c in q) for b in p)
        assert len(q) < len(p)
        restored, restored_partition, _ = verify(nodes, new_edges[:-1])
        assert restored == first and restored_partition == p
    elif family == "isolate":
        assert canonical(p + [["isolated"]]) == canonical(q)
        assert first == second
    else:
        assert canonical(p) == canonical(q)
        if family == "duplicate":
            a = next(r for r in first[0] if r["node_ids"] == ["a","b"])
            b = next(r for r in second[0] if r["node_ids"] == ["a","b"])
            assert a["evidence_ids"] == b["evidence_ids"]
            assert b["edge_count"] == a["edge_count"]+1
            assert a["cycle_id"] != b["cycle_id"]
    emit(record_testsuite_property, "metamorphic_" + family,
         {"before": p, "after": q, "before_rows": first[0], "after_rows": second[0]})


@pytest.mark.parametrize("seed", ["isolates","bridge","loop_duplicate","typed_scope","chain"])
def test_actual_stable_boundaries(seed, record_testsuite_property):
    fixtures = {
        "isolates": (["a","b"], [], ["a","b"]),
        "bridge": (list("abcd"), [("a","b","IMPORTS"),("b","a","IMPORTS"),
                   ("b","c","IMPORTS"),("c","d","IMPORTS"),("d","c","IMPORTS")], list("abcd")),
        "loop_duplicate": (list("ab"), [("a","a","IMPORTS"),("a","b","IMPORTS"),
                           ("a","b","IMPORTS"),("b","a","DEPENDS_ON")], list("ab")),
        "typed_scope": (list("abc"), [("a","b","IMPORTS"),("b","a","CALLS"),
                        ("b","c","IMPORTS"),("c","a","IMPORTS")], list("ab")),
        "chain": ([str(i) for i in range(12)],
                  [(str(i),str(i+1),"IMPORTS") for i in range(11)],
                  [str(i) for i in range(12)]),
    }
    nodes, edges, scope = fixtures[seed]
    pairs = support(edges, scope)
    true = closure_partition(sorted(scope), pairs)
    src, start = inspect.getsourcelines(leaf.strongly_connected_components)
    def anchors(s):
        return [start+i for i, line in enumerate(src) if line.strip() == s]
    first, second = anchors("while stack:")
    init, = anchors("visited: set[str] = set()")
    finish, = anchors("assigned: set[str] = set()")
    completed, = anchors("components.append(sorted(component))")
    reached = {str(i): 0 for i in [init,first,finish,second,completed]}

    def line(frame):
        number, l = frame.f_lineno, frame.f_locals
        if str(number) not in reached:
            return
        reached[str(number)] += 1
        if number == init:
            assert set(l["adjacency"]) == set(l["reverse"]) == set(scope)
            assert {(u,v) for u, vs in l["adjacency"].items() for v in vs} == pairs
            assert {(v,u) for u, vs in l["reverse"].items() for v in vs} == pairs
        elif number == first:
            stack = l["stack"]
            active = [f[0] for f in stack]
            done = l["finish_order"]
            assert len(active) == len(set(active)) and len(done) == len(set(done))
            assert set(active).isdisjoint(done)
            assert l["visited"] == set(active) | set(done)
            assert all((u,v) in pairs for u,v in zip(active,active[1:]))
            for u, i, neighbors in stack:
                assert neighbors == sorted(v for a,v in pairs if a == u)
                assert 0 <= i <= len(neighbors)
                assert set(neighbors[:i]) <= l["visited"]
            assert all(v in l["visited"] for u,v in pairs if u in done)
        elif number == finish:
            assert set(l["finish_order"]) == l["visited"] == set(scope)
            assert len(l["finish_order"]) == len(scope) and l["stack"] == []
            rank = {v:i for i,v in enumerate(l["finish_order"])}
            owner = {v:i for i,b in enumerate(true) for v in b}
            maximum = {i:max(rank[v] for v in b) for i,b in enumerate(true)}
            assert all(owner[u]==owner[v] or maximum[owner[u]]>maximum[owner[v]]
                       for u,v in pairs)
        else:
            emitted = [v for b in l["components"] for v in b]
            current, pending = l["component"], l["stack"]
            all_seen = emitted + current + pending
            assert len(all_seen) == len(set(all_seen))
            assert l["assigned"] == set(all_seen)
            assert all(u in emitted for u,v in pairs if v in emitted)
            block = next(b for b in true if l["start"] in b)
            assert set(current+pending) <= set(block)
            if number == completed:
                assert not pending and set(current) == set(block)

    _, raw, _ = verify(nodes, edges, scope, line)
    assert all(reached.values()), reached
    emit(record_testsuite_property, "trace_" + seed, {"hits": reached, "partition": raw})


@pytest.mark.parametrize("name,old,new,nodes,edges", [
    ("wrong_reverse", "sorted(reverse[current], reverse=True)",
     "sorted(adjacency[current], reverse=True)", list("ab"), [("a","b","IMPORTS")]),
    ("wrong_finish", "for start in reversed(finish_order):",
     "for start in finish_order:", list("ab"), [("a","b","IMPORTS")]),
    ("skip_root", "for start in nodes:", "for start in nodes[1:]:", list("ab"), []),
    ("omit_projection", "and edge.relation_type in relation_set",
     "and edge.relation_type in relation_set and edge.source_id != 'a'",
     list("ab"), [("a","b","IMPORTS"),("b","a","IMPORTS")]),
    ("premature_assign", "if neighbor not in assigned:",
     "assigned.add(neighbor)\n                if neighbor not in assigned:",
     list("ab"), [("a","b","IMPORTS"),("b","a","IMPORTS")]),
], ids=["wrong_reverse","wrong_finish","skip_root","omit_projection","premature_assign"])
def test_reached_non_equivalent_mutants(name, old, new, nodes, edges, monkeypatch, record_testsuite_property):
    _, baseline, expected = verify(nodes, edges)
    projection = name == "omit_projection"
    real = impact.ImpactAnalyzer._dependency_cycles if projection else leaf.strongly_connected_components
    source = textwrap.dedent(inspect.getsource(real))
    assert source.count(old) == 1
    modified = source.replace(old,new,1)
    target = next(i+1 for i,(a,b) in enumerate(zip(source.splitlines(),modified.splitlines())) if a!=b)
    local = {}
    exec(compile(modified, "<f2j3:" + name + ">", "exec"), real.__globals__, local)
    analyzer = impact.ImpactAnalyzer(graph(nodes,edges))
    changed = local[real.__name__]
    if projection:
        mutant = MethodType(changed, analyzer)
    else:
        monkeypatch.setattr(impact, "strongly_connected_components", changed)
        mutant = analyzer._dependency_cycles
    hits = []
    def line(frame):
        if frame.f_lineno == target:
            hits.append(target)
    result, raw = observe(mutant, nodes, line, None if projection else changed.__code__)
    assert hits and result[1] == "complete"
    pairs = support(edges,nodes)
    assert structural_check(nodes,pairs,baseline)
    assert not structural_check(nodes,pairs,raw)
    assert not cover(nodes,raw) or canonical(raw) != canonical(expected)
    emit(record_testsuite_property, "mutant_" + name, {
        "reached_line": target, "hits": len(hits), "baseline": baseline, "mutant": raw})


def test_original_fingerprint_fault_and_refusal(monkeypatch, record_testsuite_property):
    analyzer = impact.ImpactAnalyzer(graph(["a","b"], [("a","b","IMPORTS")]))
    hits = []
    def fail(edge):
        hits.append((edge.source_id,edge.target_id))
        raise RuntimeError("f2j3 fingerprint fault")
    monkeypatch.setattr(impact,"edge_fingerprint",fail)
    monkeypatch.setattr(analyzer,"MAX_CYCLE_NODES",1)
    monkeypatch.setattr(analyzer,"MAX_CYCLE_SCAN_EDGES",0)
    assert analyzer._dependency_cycles({"a","b"}) == ([], "incomplete_node_limit", (), (), 0)
    assert analyzer._dependency_cycles(set()) == ([], "complete", (), (), 0)
    assert analyzer._dependency_cycles({"a"}) == ([], "incomplete_edge_limit", (), (), 0)
    assert hits == []
    monkeypatch.setattr(analyzer,"MAX_CYCLE_SCAN_EDGES",1)
    with pytest.raises(RuntimeError, match="f2j3 fingerprint fault"):
        analyzer._dependency_cycles({"a"})
    assert hits == [("a","b")]
    emit(record_testsuite_property, "fault_precedence", {"hits": hits, "refusals_before_hash": 3})


def test_actual_reader_first_50_before_filter(tmp_path, monkeypatch, record_testsuite_property):
    # Actual producer and reader; isolate upstream repository resolution and
    # query boundary, not a full public invoke/ingestion test.
    reader = importlib.import_module("audit_engine.semantic_audit.ae32b.evidence_tools")
    nodes = ["n%02d" % i for i in range(52)]
    edges = [(v,v,"IMPORTS") for v in nodes]
    result, _, _ = verify(nodes,edges)
    rows = result[0]
    assert len(rows) == 52 and rows == sorted(rows,key=lambda x:x["cycle_id"])
    root = tmp_path / "repo"
    root.mkdir()
    (root / "fixture.py").write_text("x = 1\n", encoding="utf-8")
    tools = reader.RepositoryEvidenceTools(root, graph_backend="reference", defer_graph_service=True)
    first, beyond = rows[0]["node_ids"][0], rows[50]["node_ids"][0]
    calls = []
    def query(q):
        calls.append(q)
        return {"metadata":{"dependency_cycles":deepcopy(rows), "cycle_analysis_status":"complete",
                            "impact_candidates":[]}, "status":"complete",
                "evidence":[{"evidence_id":e.evidence_id} for e in result[2]],
                "observations":[{"evidence_ids":list(o.evidence_ids)} for o in result[3]]}
    monkeypatch.setattr(tools,"_resolve_node",lambda v:v)
    monkeypatch.setattr(tools,"_query_graph",query)
    monkeypatch.setattr(tools,"_graph_source_paths",lambda r:[])
    visible = tools._graph_impact({"node":first})
    omitted = tools._graph_impact({"node":beyond})
    assert len(calls)==2
    assert visible["dependency_cycles"] == [rows[0]]
    assert visible["metadata"]["dependency_cycles"] == [rows[0]]
    assert [e["evidence_id"] for e in visible["evidence"]] == rows[0]["evidence_ids"]
    assert omitted["dependency_cycles"] == omitted["evidence"] == []
    emit(record_testsuite_property, "reader_prefix", {
        "rows":len(rows),"visible":rows[0]["cycle_id"],"excluded":rows[50]["cycle_id"],
        "boundary":"actual reader; controlled resolution and upstream query payload"})
