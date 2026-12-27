"""F2b.5: finite independent computation oracles and legacy counterexamples.

Expected distances use Floyd-Warshall, not the production BFS or an external
backend. Expected edge examinations are derived from distance/frontier sets.
Tests named legacy/injected characterize current limits, not desired truth.
No production changes, timing competition, arbitrary graph completeness claim,
or claim that a private test double is a supported analyzer injection API.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from dataclasses import replace
import hashlib
from itertools import product
import json
from math import inf

import pytest

from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis import (
    AnalysisStatus, GraphAnalysisMemory, GraphTraversalEngine, ImpactAnalyzer,
    SemanticContext, UnsupportedGraphQueryError,
)
from audit_engine.semantic_audit.graph.analysis import engine as engine_module
from audit_engine.semantic_audit.graph.queries import (
    GraphQuery, GraphQueryValidationError, QueryType,
)

NODES = ("a", "b", "c")
ARCS = tuple((u, v, "R" if i % 2 == 0 else "S", i + 1)
             for i, (u, v) in enumerate((u, v) for u, v in product(NODES, repeat=2) if u != v))
DIRECTIONS = ("outgoing", "incoming", "both")
FILTERS = (None, ("R",), ("S",), ())
DEPTHS = (0, 1, 2, None)


def graph(nodes, rows):
    g = SemanticGraph()
    for node in nodes:
        g.add_node(SemanticNode(node, "Module"))
    for source, target, relation, line in rows:
        g.add_edge(SemanticEdge(source, target, relation, {"weight": 1}, {"line": line}))
    return g


def evidence_id(row):
    u, v, relation, line = row
    payload = {"source": u, "target": v, "relation": relation,
               "attributes": {"weight": 1}, "metadata": {"line": line}}
    data = json.dumps(payload, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")
    return "edge:" + hashlib.sha256(data).hexdigest()[:24]


def arcs(rows, direction, relations):
    """Expand directed edge occurrences into permitted oriented movements."""
    for row in rows:
        u, v, relation, _ = row
        if relations is not None and relation not in relations:
            continue
        if direction in ("outgoing", "both"):
            yield u, v, row
        if direction == "incoming" or (direction == "both" and u != v):
            yield v, u, row


def distances(nodes, moves):
    """Independent min-plus dynamic program; no production traversal imports."""
    d = {(u, v): (0 if u == v else inf) for u, v in product(nodes, repeat=2)}
    for u, v, _ in moves:
        d[u, v] = min(d[u, v], 1)
    for k in nodes:
        for i in nodes:
            for j in nodes:
                d[i, j] = min(d[i, j], d[i, k] + d[k, j])
    return d


def expected_frontier(nodes, rows, start, direction, relations, depth):
    moves = tuple(arcs(rows, direction, relations))
    d = distances(nodes, moves)
    hits = sorted(((v, int(d[start, v])) for v in nodes
                   if v != start and d[start, v] != inf
                   and (depth is None or d[start, v] <= depth)),
                  key=lambda p: (p[1], p[0]))
    examinations = Counter()
    for u, v, row in moves:
        distance = d[start, u]
        if distance != inf and (depth is None or distance < depth):
            examinations[(row[0], row[1], row[2], u, v,
                          int(distance) + 1, evidence_id(row))] += 1
    return hits, examinations


def step_key(step):
    return (step.source_id, step.target_id, step.relation_type,
            step.traversed_from, step.traversed_to, step.depth, step.evidence_id)


def assert_walk(result, nodes, rows, start, direction, relations, depth):
    hits, expected = expected_frontier(nodes, rows, start, direction, relations, depth)
    assert result.start_node == start and result.direction.value == direction
    assert [(hit.node_id, hit.depth) for hit in result.hits] == hits
    assert result.visited_nodes == tuple(v for v, _ in hits)
    assert not result.truncated and result.stop_reason is None
    assert Counter(map(step_key, result.steps)) == expected
    assert result.examined_edges == sum(expected.values()) == len(result.steps)
    assert {e.evidence_id for e in result.evidence} == {key[-1] for key in expected}
    assert len(result.evidence) == len({e.evidence_id for e in result.evidence})
    row_by_id = {evidence_id(row): row for row in rows}
    for evidence in result.evidence:
        u, v, relation, line = row_by_id[evidence.evidence_id]
        assert (evidence.subject_id, evidence.object_id, evidence.predicate) == (u, v, relation)
        assert evidence.provenance == {"edge_attributes": {"weight": 1},
                                       "edge_metadata": {"line": line}}
        assert evidence.verification_status.value == "observed"
    for hit in result.hits:
        assert len(hit.path) == hit.depth
        current = start
        seen = {start}
        for index, step in enumerate(hit.path, 1):
            assert step.traversed_from == current and step.depth == index
            assert step_key(step) in expected
            current = step.traversed_to
            assert current not in seen
            seen.add(current)
        assert current == hit.node_id


@pytest.mark.parametrize("direction", DIRECTIONS)
@pytest.mark.parametrize("relations", FILTERS, ids=["all", "R", "S", "empty"])
@pytest.mark.parametrize("depth", DEPTHS, ids=["zero", "one", "two", "unbounded"])
def test_exhaustive_three_node_loop_free_labelled_family(direction, relations, depth, record_testsuite_property):
    # All 2^6 edge subsets for one fixed two-label assignment. This is not
    # all labelled multigraphs, all graph sizes or a statistical sample.
    checked = 0
    for mask in range(1 << len(ARCS)):
        rows = tuple(row for index, row in enumerate(ARCS) if mask & (1 << index))
        g = graph(NODES, rows)
        original = deepcopy(g.to_dict())
        engine = GraphTraversalEngine(g)
        for start in NODES:
            result = engine.walk(start, direction=direction, relation_types=relations, max_depth=depth)
            try:
                assert_walk(result, NODES, rows, start, direction, relations, depth)
            except AssertionError as exc:
                raise AssertionError(
                    f"mask={mask:06b}, start={start}, direction={direction}, "
                    f"relations={relations}, depth={depth}: {exc}"
                ) from exc
            checked += 1
        assert g.to_dict() == original
    assert checked == 192
    filter_name = "all" if relations is None else "-".join(relations) or "empty"
    depth_name = "unbounded" if depth is None else str(depth)
    record_testsuite_property(f"f2b5_finite_oracle_cell_{direction}_{filter_name}_{depth_name}", json.dumps({
        "direction": direction, "relations": relations, "depth": depth,
        "evaluations": checked, "graph_subsets": 64, "starts": list(NODES),
        "arc_universe": ARCS,
    }, sort_keys=True))


# Separate corpus adds exact duplicate occurrences, a distinguishable parallel
# occurrence, antiparallel edges, a self-loop, cycle and isolated node.
MULTI_NODES = ("a", "b", "c", "d", "isolated")
MULTI_ROWS = (
    ("a", "a", "R", 1), ("a", "b", "R", 2), ("a", "b", "R", 2),
    ("a", "b", "S", 3), ("b", "a", "R", 4), ("b", "c", "R", 5),
    ("c", "d", "S", 6), ("d", "b", "R", 7),
)


@pytest.mark.parametrize("direction", DIRECTIONS)
@pytest.mark.parametrize("relations", [None, ("R",), ()], ids=["all", "R", "empty"])
def test_multigraph_occurrence_frontier_oracle(direction, relations, record_testsuite_property):
    g = graph(MULTI_NODES, MULTI_ROWS)
    before = deepcopy(g.to_dict())
    checked = 0
    for start in MULTI_NODES:
        for depth in (1, 2, None):
            result = GraphTraversalEngine(g).walk(start, direction=direction,
                                                  relation_types=relations, max_depth=depth)
            assert_walk(result, MULTI_NODES, MULTI_ROWS, start, direction, relations, depth)
            checked += 1
    assert checked == 15 and g.to_dict() == before
    filter_name = "all" if relations is None else "-".join(relations) or "empty"
    record_testsuite_property(f"f2b5_multigraph_oracle_cell_{direction}_{filter_name}", json.dumps({
        "direction": direction, "relations": relations, "depths": [1, 2, None],
        "evaluations": checked, "nodes": MULTI_NODES, "rows": MULTI_ROWS,
    }, sort_keys=True))


def test_independent_min_plus_oracle_literal_chain_control():
    rows = (("a", "b", "R", 1), ("b", "c", "R", 2))
    d = distances(NODES, tuple(arcs(rows, "outgoing", ("R",))))
    assert d["a", "c"] == 2 and d["c", "a"] == inf and d["a", "a"] == 0
    backward = distances(NODES, tuple(arcs(rows, "incoming", ("R",))))
    assert backward["c", "a"] == 2 and backward["a", "c"] == inf
    hits, examined = expected_frontier(NODES, rows, "a", "outgoing", ("R",), 1)
    assert hits == [("b", 1)] and sum(examined.values()) == 1
    assert set(examined) == {("a", "b", "R", "a", "b", 1, evidence_id(rows[0]))}


@pytest.mark.parametrize("defect", ["wrong_distance", "lost_occurrence", "broken_witness",
                                    "wrong_provenance", "wrong_examined_count"])
def test_independent_oracle_rejects_controlled_computation_mutations(defect):
    result = GraphTraversalEngine(graph(MULTI_NODES, MULTI_ROWS)).walk("a", max_depth=1)
    assert_walk(result, MULTI_NODES, MULTI_ROWS, "a", "outgoing", None, 1)
    if defect == "wrong_distance":
        bad = replace(result, hits=(replace(result.hits[0], depth=2),))
    elif defect == "lost_occurrence":
        index = next(i for i, step in enumerate(result.steps)
                     if step.evidence_id == evidence_id(MULTI_ROWS[1]))
        bad = replace(result, steps=result.steps[:index] + result.steps[index + 1:],
                      examined_edges=result.examined_edges - 1)
    elif defect == "broken_witness":
        hit = result.hits[0]
        bad = replace(result, hits=(replace(hit, path=(replace(hit.path[0], traversed_from="isolated"),)),))
    elif defect == "wrong_provenance":
        record = result.evidence[0]
        bad = replace(result, evidence=(replace(record, provenance={"edge_metadata": {"line": 999}}),
                                       *result.evidence[1:]))
    else:
        assert defect == "wrong_examined_count"
        bad = replace(result, examined_edges=result.examined_edges + 1)
    with pytest.raises(AssertionError):
        assert_walk(bad, MULTI_NODES, MULTI_ROWS, "a", "outgoing", None, 1)


@pytest.mark.parametrize("backend", ["networkx", "scipy", "igraph"])
def test_native_adjacency_against_independent_oracle_without_reference_fallback(backend, monkeypatch,
                                                                         record_testsuite_property):
    # These three packages are mandatory in the existing dispatcher
    # requirements.txt. Absence is an explicit failure, not a skip/fallback.
    g = graph(MULTI_NODES, MULTI_ROWS)
    before_graph = deepcopy(g.to_dict())
    service = SemanticGraphAnalysisService(g, traversal_backend=backend, verify_backend_parity=False)
    native = service.engine.traversal_engine
    assert native.backend_name == backend

    def forbidden(*args, **kwargs):
        pytest.fail("native operation invoked reference adjacency construction/lookup")
    monkeypatch.setattr(GraphTraversalEngine, "_build_adjacency", forbidden)
    monkeypatch.setattr(GraphTraversalEngine, "_candidate_edges", forbidden)
    before = native.native_execution_counter_snapshot()
    assert before is not None
    calls = 0
    expected_lookups = expected_reads = 0
    for direction, relations, start, depth in product(
        DIRECTIONS, (None, ("R",), ()), ("a", "isolated"), (1, None)
    ):
        result = native.walk(start, direction=direction, relation_types=relations, max_depth=depth)
        assert_walk(result, MULTI_NODES, MULTI_ROWS, start, direction, relations, depth)
        d = distances(MULTI_NODES, tuple(arcs(MULTI_ROWS, direction, relations)))
        expanded = {v for v in MULTI_NODES if d[start, v] != inf
                    and (depth is None or d[start, v] < depth)}
        expected_lookups += len(expanded)
        # Native counters measure full local adjacency before relation filtering.
        expected_reads += sum(u in expanded for u, _, _ in arcs(MULTI_ROWS, direction, None))
        calls += 1
    after = native.native_execution_counter_snapshot()
    assert after is not None
    delta = {key: after[key] - before[key] for key in before}
    assert calls == 36
    assert delta["queries_attempted"] == delta["queries_succeeded"] == calls
    assert delta["queries_failed"] == delta["parity_failures"] == delta["parity_verified_queries"] == 0
    assert delta["native_adjacency_lookups"] == expected_lookups > 0
    assert delta["native_edge_occurrences_read"] == expected_reads > 0
    assert g.to_dict() == before_graph
    record_testsuite_property(f"f2b5_native_oracle_cell_{backend}", json.dumps({
        "backend": backend, "evaluations": calls, "counter_delta": delta,
        "expected_native_adjacency_lookups": expected_lookups,
        "expected_native_edge_occurrences_read": expected_reads,
        "reference_parity": False, "native_metadata": native.result_metadata(),
        "nodes": MULTI_NODES, "rows": MULTI_ROWS,
    }, sort_keys=True))


def execute(g, kind, constraints=None, *, source="a", sources=None, memory=None, query_id="q"):
    return SemanticGraphAnalysisService(g, memory=memory).analyze(
        GraphQuery(query_id, kind, [source] if sources is None else sources, constraints)
    )


def triples(records):
    return {(r.subject_id, r.predicate, r.object_id) for r in records}


@pytest.mark.parametrize("direction", DIRECTIONS)
@pytest.mark.parametrize("kind", ["structural", "dependency", "path"])
def test_public_analyzer_projection_against_independent_distances(kind, direction):
    # Distinct target paths, cycles, an irrelevant relation, and one isolated node.
    nodes = ("a", "b", "c", "d", "isolated")
    rows = (("a", "b", "R", 1), ("b", "c", "R", 2), ("a", "d", "S", 3),
            ("c", "a", "R", 4), ("d", "c", "R", 5))
    g = graph(nodes, rows)
    before = deepcopy(g.to_dict())
    relations = ("R",)
    depth = 1 if kind == "structural" else 2
    hits, examined = expected_frontier(nodes, rows, "a", direction, relations, depth)
    constraints = {"direction": direction, "relation_types": list(relations)}
    if kind != "structural":
        constraints["max_depth"] = depth
    if kind == "path":
        constraints["target_entity"] = "c"
    result = execute(g, kind, constraints)
    expected_ids = {key[-1] for key in examined}
    if kind != "path":
        assert result.discovered_entities == tuple(n for n, _ in hits)
        assert result.status is (AnalysisStatus.COMPLETED if hits else AnalysisStatus.NO_MATCH)
        assert {e.evidence_id for e in result.evidence} == expected_ids
        # The result projection groups repeated observations by edge/depth.
        assert {(o.evidence_ids[0], o.depth) for o in result.observations} == {
            (key[-1], key[-2]) for key in examined
        }
        if kind == "dependency":
            assert result.metadata["examined_edges"] == sum(examined.values())
            assert result.metadata["direct_discovery_count"] == sum(d == 1 for _, d in hits)
            assert result.metadata["transitive_discovery_count"] == sum(d > 1 for _, d in hits)
    else:
        length = dict(hits).get("c")
        assert result.discovered_entities == (("c",) if length is not None else ())
        assert result.status is (AnalysisStatus.COMPLETED if length is not None else AnalysisStatus.NO_MATCH)
        assert result.metadata["path_length"] == length
        assert len(result.observations) == (length or 0)
        current = "a"
        for index, obs in enumerate(result.observations, 1):
            assert obs.depth == index and obs.metadata["traversed_from"] == current
            assert obs.metadata["path_target"] == "c"
            step = (obs.subject_id, obs.object_id, obs.predicate, current,
                    obs.metadata["traversed_to"], index, obs.evidence_ids[0])
            assert step in examined
            current = obs.metadata["traversed_to"]
        if length is not None:
            assert current == "c"
        assert {e.evidence_id for e in result.evidence} == {
            eid for obs in result.observations for eid in obs.evidence_ids
        }
    assert g.to_dict() == before


@pytest.mark.parametrize("target,budget,status,discovered,path_length,examined", [
    ("b", 1, AnalysisStatus.COMPLETED, ("b",), 1, 1),
    ("c", 1, AnalysisStatus.INCOMPLETE, (), None, 1),
    ("d", 3, AnalysisStatus.COMPLETED, ("d",), 2, 3),
    ("e", 3, AnalysisStatus.INCOMPLETE, (), None, 3),
])
def test_path_witness_and_truncated_frontier_are_distinct(target, budget, status, discovered, path_length, examined):
    g = graph(("a", "b", "c", "d", "e"),
              (("a", "b", "R", 1), ("a", "c", "R", 2),
               ("b", "d", "R", 3), ("c", "e", "R", 4)))
    result = execute(g, "path", {"target_entity": target, "max_traversal_steps": budget})
    assert result.status is status and result.discovered_entities == discovered
    assert result.metadata["path_length"] == path_length
    assert result.metadata["truncated"] is True
    assert result.metadata["stop_reason"] == "max_traversal_steps"
    assert result.metadata["examined_edges"] == examined
    assert len(result.evidence) == len(result.observations) == (path_length or 0)


def test_depth_bounded_no_match_does_not_prove_global_absence():
    g = graph(("a", "b", "c"), (("a", "b", "R", 1), ("b", "c", "R", 2)))
    limited = execute(g, "path", {"target_entity": "c", "max_depth": 1})
    wide = execute(g, "path", {"target_entity": "c", "max_depth": 2})
    assert limited.status is AnalysisStatus.NO_MATCH and not limited.metadata["truncated"]
    assert limited.discovered_entities == () and limited.evidence == ()
    assert wide.status is AnalysisStatus.COMPLETED and wide.metadata["path_length"] == 2


def test_legacy_reflexive_path_and_self_loop_status_are_not_zero_length_reachability():
    g = graph(("a",), (("a", "a", "R", 1),))
    assert distances(("a",), tuple(arcs((("a", "a", "R", 1),), "outgoing", None)))["a", "a"] == 0
    result = execute(g, "path", {"target_entity": "a"})
    assert result.status is AnalysisStatus.NO_MATCH and result.metadata["path_length"] is None
    assert result.evidence == () and result.observations == ()
    structural = execute(g, "structural")
    assert structural.status is AnalysisStatus.NO_MATCH and structural.discovered_entities == ()
    assert triples(structural.evidence) == triples(structural.observations) == {("a", "R", "a")}


def test_visited_budget_examines_edge_before_refusing_new_node():
    rows = (("a", "b", "DEPENDS_ON", 1), ("a", "c", "DEPENDS_ON", 2))
    g = graph(("a", "b", "c"), rows)
    traversal = GraphTraversalEngine(g).walk("a", max_visited_nodes=1)
    assert traversal.truncated and traversal.stop_reason == "max_visited_nodes"
    assert traversal.visited_nodes == () and traversal.examined_edges == len(traversal.steps) == 1
    assert traversal.steps[0].traversed_to == "b"
    result = execute(g, "dependency", {"max_visited_nodes": 1})
    assert result.status is AnalysisStatus.INCOMPLETE and result.discovered_entities == ()
    assert triples(result.evidence) == triples(result.observations) == {("a", "DEPENDS_ON", "b")}
    path = execute(g, "path", {"target_entity": "b", "max_visited_nodes": 1})
    assert path.status is AnalysisStatus.INCOMPLETE and path.evidence == () and path.observations == ()


def test_legacy_exact_duplicate_occurrences_coalesce_content_evidence():
    row = ("a", "b", "R", 1)
    single = graph(("a", "b"), (row,))
    duplicate = graph(("a", "b"), (row, row))
    walk = GraphTraversalEngine(duplicate).walk("a")
    assert walk.examined_edges == len(walk.steps) == 2
    assert walk.steps[0] == walk.steps[1]
    assert len(walk.evidence) == 1 and walk.evidence[0].evidence_id == evidence_id(row)
    first, second = execute(single, "structural"), execute(duplicate, "structural")
    assert first.graph_fingerprint != second.graph_fingerprint and first.analysis_id != second.analysis_id
    assert first.discovered_entities == second.discovered_entities == ("b",)
    assert first.evidence == second.evidence and first.observations == second.observations
    distinct = execute(graph(("a", "b"), (row, ("a", "b", "R", 2))), "structural")
    assert len(distinct.evidence) == len(distinct.observations) == 2


def test_legacy_bidirectional_equal_depth_observations_coalesce_orientation():
    rows = (("a", "b", "R", 1), ("a", "c", "R", 2), ("b", "c", "R", 3))
    g = graph(("a", "b", "c"), rows)
    eid = evidence_id(rows[-1])
    walk = GraphTraversalEngine(g).walk("a", direction="both", max_depth=2)
    steps = [s for s in walk.steps if s.evidence_id == eid]
    assert [(s.traversed_from, s.traversed_to, s.depth) for s in steps] == [
        ("b", "c", 2), ("c", "b", 2)
    ]
    result = execute(g, "dependency", {"direction": "both", "relation_types": ["R"], "max_depth": 2})
    observations = [o for o in result.observations if o.evidence_ids == (eid,)]
    assert len(observations) == 1 and observations[0].depth == 2
    assert observations[0].metadata == {"traversed_from": "c", "traversed_to": "b"}
    assert result.discovered_entities == ("b", "c")


def test_diamond_tie_distinct_neighbors_stable_under_insertion_permutation():
    rows = (("a", "c", "R", 1), ("c", "d", "R", 2), ("a", "b", "R", 3), ("b", "d", "R", 4))
    first = execute(graph(("a", "b", "c", "d"), rows), "path", {"target_entity": "d"})
    second = execute(graph(("d", "c", "b", "a"), tuple(reversed(rows))), "path", {"target_entity": "d"})
    assert first.to_dict() == second.to_dict()
    assert first.metadata["path_length"] == 2
    assert [(o.metadata["traversed_from"], o.metadata["traversed_to"]) for o in first.observations] == [
        ("a", "b"), ("b", "d")
    ]


def test_legacy_parallel_equal_sort_key_path_witness_depends_on_insertion_order():
    # The two occurrences have the same endpoints/predicate but different
    # provenance. Graph identity ignores insertion order; stable adjacency sort
    # does not break this tie with an occurrence payload key.
    rows = (("a", "b", "R", 1), ("a", "b", "R", 2))
    first_graph = graph(("a", "b"), rows)
    second_graph = graph(("b", "a"), tuple(reversed(rows)))
    constraints = {"target_entity": "b"}
    first = execute(first_graph, "path", constraints)
    second = execute(second_graph, "path", constraints)
    assert first.status is second.status is AnalysisStatus.COMPLETED
    assert first.discovered_entities == second.discovered_entities == ("b",)
    assert first.metadata["path_length"] == second.metadata["path_length"] == 1
    assert first.graph_fingerprint == second.graph_fingerprint and first.analysis_id == second.analysis_id
    assert [e.evidence_id for e in first.evidence] == [evidence_id(rows[0])]
    assert [e.evidence_id for e in second.evidence] == [evidence_id(rows[1])]
    assert first.to_dict() != second.to_dict()
    memory = GraphAnalysisMemory()
    retained = execute(first_graph, "path", constraints, memory=memory)
    before = deepcopy(retained.to_dict())
    with pytest.raises(ValueError, match="Analysis identity collision"):
        execute(second_graph, "path", constraints, memory=memory)
    assert len(memory) == 1 and memory.get(retained.analysis_id).to_dict() == before


def path_vertices(path):
    assert path
    vertices = [path[0]["traversed_from"]]
    for step in path:
        assert step["traversed_from"] == vertices[-1]
        vertices.append(step["traversed_to"])
    return tuple(vertices)


def test_impact_ownership_and_shared_source_paths_with_legacy_observation_projection():
    nodes = ("file", "module", "peer", "consumer", "top", "isolated")
    rows = (("file", "module", "DEFINES", 1), ("consumer", "module", "DEPENDS_ON", 2),
            ("consumer", "peer", "DEPENDS_ON", 3), ("top", "consumer", "CALLS", 4))
    g = graph(nodes, rows)
    before = deepcopy(g.to_dict())
    result = execute(g, "impact", sources=["peer", "file"])
    assert result.status is AnalysisStatus.COMPLETED
    assert result.source_entities == ("file", "peer")
    assert result.discovered_entities == ("consumer", "top")
    metadata = result.metadata
    assert metadata["source_impact_counts"] == {"file": 2, "peer": 2}
    assert metadata["direct_impact_count"] == metadata["transitive_impact_count"] == 1
    assert metadata["shared_impact_count"] == 2
    candidates = {c["node_id"]: c for c in metadata["impact_candidates"]}
    expected = {
        "consumer": {"file": ("file", "module", "consumer"), "peer": ("peer", "consumer")},
        "top": {"file": ("file", "module", "consumer", "top"), "peer": ("peer", "consumer", "top")},
    }
    for node, source_paths in expected.items():
        candidate = candidates[node]
        assert candidate["affected_by"] == ["file", "peer"]
        assert candidate["affected_by_count"] == 2 and candidate["shared_change_impact"]
        assert {source: path_vertices(path) for source, path in candidate["paths_by_source"].items()} == source_paths
        assert candidate["total_path_length_by_source"] == {s: len(p) - 1 for s, p in source_paths.items()}
        assert candidate["impact_depth_by_source"] == {s: len(p) - (2 if s == "file" else 1)
                                                         for s, p in source_paths.items()}
        assert candidate["impact_seed"] == "peer"  # shorter representative path
        assert all(step["evidence_id"] in {e.evidence_id for e in result.evidence}
                   for path in candidate["paths_by_source"].values() for step in path)
    ownership_id = evidence_id(rows[0])
    assert metadata["ownership_evidence_ids"] == [ownership_id]
    assert ownership_id in {e.evidence_id for e in result.evidence}
    # Candidate evidence_ids are reverse dependency witnesses, not the full
    # ownership-prefixed path evidence; consumers must know the distinction.
    assert candidates["top"]["paths_by_source"]["file"][0]["evidence_id"] == ownership_id
    assert ownership_id not in candidates["top"]["evidence_ids"]
    shared_edge = evidence_id(rows[-1])
    observations = [o for o in result.observations if o.evidence_ids == (shared_edge,)]
    # Same depth and edge identity under two changed sources: current v1
    # observation ID omits source attribution; sorted first source survives.
    assert len(observations) == 1 and observations[0].depth == 2
    assert observations[0].metadata["changed_source"] == "file"
    assert candidates["top"]["paths_by_source"]["peer"][-1]["evidence_id"] == shared_edge
    assert candidates["top"]["paths_by_source"]["file"][-1]["evidence_id"] == shared_edge
    for flag in ("runtime_execution_proven", "severity_assessed", "semantic_correctness_assessed",
                 "automatic_approval_permitted", "authoritative_graph_mutation_permitted"):
        assert metadata[flag] is False
    assert execute(g, "impact", sources=["file", "peer"]).to_dict() == result.to_dict()
    assert g.to_dict() == before


def cycle_fixture():
    nodes = ("x", "a", "b", "c", "u", "v")
    rows = (("a", "x", "DEPENDS_ON", 1), ("b", "a", "IMPORTS", 2),
            ("a", "b", "DEPENDS_ON", 3), ("c", "x", "DEPENDS_ON", 4),
            ("c", "c", "IMPORTS", 5), ("u", "v", "DEPENDS_ON", 6), ("v", "u", "IMPORTS", 7))
    return nodes, rows


def independent_scc(nodes, rows):
    """Mutual finite reachability equivalence, not production Kosaraju."""
    local = tuple(row for row in rows if row[0] in nodes and row[1] in nodes
                  and row[2] in ("IMPORTS", "DEPENDS_ON"))
    d = distances(nodes, tuple(arcs(local, "outgoing", None)))
    groups = {frozenset(v for v in nodes if d[u, v] < inf and d[v, u] < inf) for u in nodes}
    return {group: tuple(row for row in local if row[0] in group and row[1] in group)
            for group in groups if len(group) > 1 or any(row[0] == row[1] and row[0] in group for row in local)}


def test_impact_induced_sccs_against_mutual_reachability_oracle():
    nodes, rows = cycle_fixture()
    g = graph(nodes, rows)
    result = execute(g, "impact", source="x")
    assert result.status is AnalysisStatus.COMPLETED
    assert result.discovered_entities == ("a", "c", "b")
    expected = independent_scc(("x", "a", "b", "c"), rows)
    assert set(expected) == {frozenset(("a", "b")), frozenset(("c",))}
    cycles = {frozenset(c["node_ids"]): c for c in result.metadata["dependency_cycles"]}
    assert set(cycles) == set(expected)
    for group, internal in expected.items():
        assert cycles[group]["edge_count"] == len(internal)
        assert set(cycles[group]["evidence_ids"]) == {evidence_id(row) for row in internal}
        assert set(cycles[group]["relation_types"]) == {row[2] for row in internal}
        assert cycles[group]["self_loop"] is any(row[0] == row[1] for row in internal)
    assert result.metadata["cycle_analysis_status"] == "complete"
    assert result.metadata["cycle_scan_edge_count"] == len(rows)
    assert result.metadata["dependency_cycle_count"] == 2
    assert all(c["interpretation"] == "observed_structural_dependency_cycle" for c in cycles.values())


@pytest.mark.parametrize("constant,limit,status", [
    ("MAX_CYCLE_NODES", 3, "incomplete_node_limit"),
    ("MAX_CYCLE_SCAN_EDGES", 6, "incomplete_edge_limit"),
])
def test_impact_cycle_limits_do_not_erase_discovered_candidates(constant, limit, status, monkeypatch):
    nodes, rows = cycle_fixture()
    g = graph(nodes, rows)
    monkeypatch.setattr(ImpactAnalyzer, constant, limit)
    result = execute(g, "impact", source="x")
    assert result.status is AnalysisStatus.INCOMPLETE
    assert result.discovered_entities == ("a", "c", "b")
    assert not result.metadata["truncated"]  # traversal itself completed
    assert result.metadata["cycle_analysis_status"] == status
    assert result.metadata["dependency_cycles"] == [] and result.metadata["cycle_scan_edge_count"] == 0
    assert any(r["code"] == "dependency_cycle_scan_incomplete" for r in result.metadata["risk_indicators"])


def test_impact_sorted_budget_allocation_at_child_boundary(monkeypatch):
    g = graph(("a", "b", "c"), ())
    service = SemanticGraphAnalysisService(g)
    analyzer = service.engine._analyzers[QueryType.IMPACT]
    actual = analyzer._analyze_single
    calls = []
    def observe(query):
        calls.append((query.source_entities, query.constraints["max_visited_nodes"],
                      query.constraints["max_traversal_steps"], query.query_id))
        return actual(query)
    monkeypatch.setattr(analyzer, "_analyze_single", observe)
    q = GraphQuery("budget", "impact", ["c", "a", "b"], {"max_visited_nodes": 8, "max_traversal_steps": 7})
    result = service.analyze(q)
    assert calls == [(("a",), 3, 3, "budget:a"), (("b",), 3, 2, "budget:b"), (("c",), 2, 2, "budget:c")]
    assert result.status is AnalysisStatus.NO_MATCH and result.metadata["examined_edges"] == 0
    assert result.metadata["per_source_visited_node_counts"] == {"a": 1, "b": 1, "c": 1}


def seam_graph():
    return graph(("a", "b", "c", "d"), (("a", "b", "DEPENDS_ON", 1), ("b", "c", "DEPENDS_ON", 2),
                                        ("d", "a", "DEPENDS_ON", 3)))


@pytest.mark.parametrize("kind,params,expected", [
    ("structural", {}, ("b",)), ("dependency", {"max_depth": 2}, ("b", "c")),
    ("path", {"target_entity": "c"}, ("c",)), ("impact", {}, ("d",)),
])
def test_current_analyzer_route_uses_owned_graph_traversal_context_and_publication(kind, params, expected, monkeypatch):
    g = seam_graph()
    original = deepcopy(g.to_dict())
    context = SemanticContext(relationship_vocabulary_version="fixture/v1")
    memory = GraphAnalysisMemory()
    service = SemanticGraphAnalysisService(g, semantic_context=context, memory=memory)
    engine = service.engine
    assert engine.graph is engine.traversal_engine.graph and engine.graph is not g
    assert engine.semantic_context is context
    assert set(engine._analyzers) == set(QueryType)
    events = []
    validate = engine_module.validate_query
    record = memory.record
    q = GraphQuery("route", kind, ["a"], params)

    def validate_spy(query, owned):
        assert query is q and owned is engine.graph
        events.append("validate")
        return validate(query, owned)
    monkeypatch.setattr(engine_module, "validate_query", validate_spy)

    def wrap(route, operation):
        def observe(query):
            assert query is q and route is q.query_type
            events.append("analyze")
            return operation(query)
        return observe
    for route, analyzer in engine._analyzers.items():
        assert analyzer.graph is engine.graph and analyzer.traversal is engine.traversal_engine
        monkeypatch.setattr(analyzer, "analyze", wrap(route, analyzer.analyze))

    def publish(result):
        assert result.semantic_context is context and result.discovered_entities == expected
        assert result.metadata["computation_backend"] == "python_reference_traversal"
        events.append("publish")
        return record(result)
    monkeypatch.setattr(memory, "record", publish)
    result = service.analyze(q)
    assert events == ["validate", "analyze", "publish"]
    assert len(memory) == 1 and ((detached := memory.get(result.analysis_id)) is not result and detached == result)
    assert g.to_dict() == engine.graph.to_dict() == original


def test_missing_analyzer_route_fails_closed_after_validation(monkeypatch):
    service = SemanticGraphAnalysisService(seam_graph())
    monkeypatch.delitem(service.engine._analyzers, QueryType.DEPENDENCY)
    with pytest.raises(GraphQueryValidationError):
        service.analyze(GraphQuery("missing", "dependency", ["absent"]))
    with pytest.raises(UnsupportedGraphQueryError, match="No G3 analyzer is registered"):
        service.analyze(GraphQuery("missing", "dependency", ["a"]))
    assert len(service.memory) == 0


def test_analyzer_exception_preserves_existing_memory(monkeypatch):
    service = SemanticGraphAnalysisService(seam_graph())
    retained = service.analyze(GraphQuery("keep", "structural", ["a"]))
    before = deepcopy(retained.to_dict())
    def fail(query):
        raise RuntimeError("controlled_analyzer_failure")
    monkeypatch.setattr(service.engine._analyzers[QueryType.DEPENDENCY], "analyze", fail)
    with pytest.raises(RuntimeError, match="controlled_analyzer_failure"):
        service.analyze(GraphQuery("bad", "dependency", ["a"]))
    assert len(service.memory) == 1 and service.memory.get(retained.analysis_id).to_dict() == before


@pytest.mark.parametrize("owner", ["caller", "owned"])
@pytest.mark.parametrize("boundary", ["before_analysis", "after_analysis", "before_publish"])
def test_snapshot_mutation_guards_at_each_execution_boundary(owner, boundary, monkeypatch):
    g = seam_graph()
    service = SemanticGraphAnalysisService(g)
    engine = service.engine
    prior = service.analyze(GraphQuery("keep", "structural", ["a"]))
    before = deepcopy(prior.to_dict())
    victim = g if owner == "caller" else engine.graph
    def mutate():
        victim.get_node("d").metadata["revision"] = 1
    if boundary == "before_analysis":
        mutate()
    elif boundary == "after_analysis":
        analyzer = engine._analyzers[QueryType.DEPENDENCY]
        actual = analyzer.analyze
        def analyze(query):
            result = actual(query)
            mutate()
            return result
        monkeypatch.setattr(analyzer, "analyze", analyze)
    else:
        actual = engine.traversal_engine.result_metadata
        def metadata():
            result = actual()
            mutate()
            return result
        monkeypatch.setattr(engine.traversal_engine, "result_metadata", metadata)
    expected = ("canonical_graph_changed:" if owner == "caller" else "canonical_snapshot_changed:") + boundary
    with pytest.raises(RuntimeError) as caught:
        service.analyze(GraphQuery("bad", "dependency", ["a"]))
    assert str(caught.value) == expected
    assert len(service.memory) == 1 and service.memory.get(prior.analysis_id).to_dict() == before


def test_injected_primitive_result_binding_is_not_independently_validated(monkeypatch):
    # Deliberately malformed private test double, NOT a real analyzer defect
    # or existing public injection capability. A future generalized seam
    # must validate primitive result/request/snapshot correspondence.
    g = seam_graph()
    before = deepcopy(g.to_dict())
    service = SemanticGraphAnalysisService(g)
    analyzer = service.engine._analyzers[QueryType.DEPENDENCY]
    actual = analyzer.analyze
    def wrong(query):
        return replace(actual(query), query_id="wrong-query", source_entities=("d",),
                       graph_fingerprint="graph:wrong-snapshot")
    monkeypatch.setattr(analyzer, "analyze", wrong)
    result = service.analyze(GraphQuery("intended", "dependency", ["a"]))
    assert result.query_id == "wrong-query" and result.source_entities == ("d",)
    assert result.graph_fingerprint == "graph:wrong-snapshot"
    assert result.discovered_entities == ("b",)
    assert len(service.memory) == 1 and ((detached := service.memory.get(result.analysis_id)) is not result and detached == result)
    assert g.to_dict() == before
