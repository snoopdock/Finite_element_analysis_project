"""F2g.3-R4 finite independent semantic and metamorphic qualification.

No production checker or migration. The enumeration oracle intentionally does
not use either traversal implementation, the existing layer oracle, or a graph
library. Its domain here is <=6 vertices and exhaustive (possibly depth-limited)
walks without visit/step truncation. Exact event ordering is a different claim.
"""
from copy import deepcopy
import itertools
import json

import pytest

import test_f2g3_r3_evidence_bundle as r3

w, old = r3.w, r3.old


def fixture():
    # Fresh literal topology: cycle, two paths to d, mixed relations,
    # isolated target candidate e. Do not reuse mutable positional CASES.
    return {"nodes": [old.node(n) for n in "abcde"],
            "edges": [old.edge("a", "b", "R"), old.edge("a", "c", "S"),
                      old.edge("b", "d", "R"), old.edge("c", "d", "R"),
                      old.edge("d", "a", "R"), old.edge("c", "b", "S")]}


def allowed_arcs(graph, plan):
    # Explicit mathematical relation on ordered occurrence indices.
    selector = plan["relations"]
    permitted = None if selector["tag"] == "ALL" else set(selector["values"])
    arcs = set()
    for i, edge in enumerate(graph["edges"]):
        a, b = edge["source"], edge["target"]
        if permitted is not None and edge["relation"] not in permitted:
            continue
        if plan["direction"] in ("outgoing", "both"):
            arcs.add((a, b, i))
        if plan["direction"] in ("incoming", "both"):
            arcs.add((b, a, i))
    return arcs


def enumerate_distances(graph, plan):
    """Enumerate all simple vertex sequences; no queue, discovery or BFS state."""
    vertices = {n["id"] for n in graph["nodes"]}
    source = plan["source"]
    assert source in vertices and len(vertices) <= 6, "oracle domain"
    assert plan["visited"] == plan["steps"] == "UNBOUNDED", "oracle budget domain"
    bound = len(vertices)-1 if plan["depth"] == "UNBOUNDED" else min(
        plan["depth"], len(vertices)-1)
    pairs = {(a, b) for a, b, _ in allowed_arcs(graph, plan)}
    distances = {source: 0}
    for size in range(1, bound+1):
        for suffix in itertools.permutations(sorted(vertices-{source}), size):
            path = (source,)+suffix
            if all(pair in pairs for pair in zip(path, path[1:])):
                distances.setdefault(suffix[-1], size)
    return distances


def check_exhaustive_certificate(graph, plan, value):
    """Independent reachability/distance and path-closure checks.

    No claim to certify candidate sort/tie-break order from distances alone.
    """
    distances = enumerate_distances(graph, plan)
    source = plan["source"]
    assert value["termination"] == "EXHAUSTED", "exhaustive termination"
    hits = value["hits"]
    claimed = {h["node"]: h["depth"] for h in hits}
    assert len(claimed) == len(hits), "unique discoveries"
    assert claimed == {n: d for n, d in distances.items() if n != source}, "distances"
    assert value["visited_count"] == len(distances), "visited count"
    events = value["events"]
    assert value["examined_count"] == len(events), "examined count"
    arcs = allowed_arcs(graph, plan)
    for i, ev in enumerate(events):
        assert ev["ordinal"] == i, "event ordinal"
        assert (ev["from"], ev["to"], ev["occurrence"]) in arcs, "eligible occurrence"
    for hit in hits:
        path = hit["path"]
        assert len(path) == hit["depth"], "path length"
        current = source
        seen = {source}
        for depth, ordinal in enumerate(path, 1):
            assert type(ordinal) is int and 0 <= ordinal < len(events), "path ordinal"
            ev = events[ordinal]
            assert ev["from"] == current and ev["depth"] == depth, "path continuity"
            assert ev["disposition"] == "DISCOVERED" and ev["to"] not in seen, "parent discovery"
            current = ev["to"]
            seen.add(current)
        assert current == hit["node"], "path endpoint"
    # All eligible arcs from vertices strictly below the declared depth cap
    # must lead to a reached vertex at distance <= source distance + 1.
    for a, b, _ in arcs:
        if a in distances and (plan["depth"] == "UNBOUNDED" or distances[a] < plan["depth"]):
            assert b in distances and distances[b] <= distances[a]+1, "closure"
    target = plan["target"]
    assert value["target_outcome"] == (
        "NOT_REQUESTED" if target is None else "FOUND" if target in distances else "NOT_FOUND"
    ), "target outcome"
    return distances


def observe(graph, plan, kind="path"):
    runner = r3.R3Runner(r3.baseline.factories())
    outcome = runner.execute(graph, plan, kind, "r4")
    assert outcome.status == "completed", outcome
    bundle = runner.evidence("r4")
    assert r3.verify_bundle(bundle, r3.bundle_id(bundle), "r4", kind) == bundle.parts[4]
    # Use admitted bytes, but independent mathematical oracle uses caller fixture.
    value = w.opened(bundle.parts[3])
    return value, outcome.result, bundle


def evidence(value, result, bundle):
    return {"bundle_id": r3.bundle_id(bundle),
            "witness_id": json.loads(bundle.parts[5])["witness_id"],
            "snapshot_id": value["snapshot_id"], "plan_id": value["plan_id"],
            "distances": {h["node"]: h["depth"] for h in value["hits"]},
            "events": value["examined_count"], "visited": value["visited_count"],
            "termination": value["termination"], "target": value["target_outcome"],
            "analysis_status": result.status.value,
            "result_sha256": r3.sha(bundle.parts[4])}


@pytest.mark.parametrize("direction", ["outgoing", "incoming", "both"])
@pytest.mark.parametrize("selector", [None, ["R"], []], ids=["all", "R", "empty"])
@pytest.mark.parametrize("depth", [1, 2, "UNBOUNDED"], ids=["d1", "d2", "unbounded"])
def test_enumerated_distances_against_full_reader(direction, selector, depth, record_testsuite_property):
    graph = fixture()
    plan = old.plan(target="d", direction=direction, relations=selector, depth=depth)
    value, result, bundle = observe(graph, plan)
    distances = check_exhaustive_certificate(graph, plan, value)
    assert result.status.value == ("completed" if "d" in distances else "no_match")
    assert result.metadata["path_length"] == distances.get("d")
    tag = "all" if selector is None else "R" if selector else "empty"
    record_testsuite_property("f2g3_r4_cell_" + direction + "_" + tag + "_" + str(depth),
                             json.dumps(evidence(value, result, bundle), sort_keys=True))


@pytest.mark.parametrize("transformation", [
    "isolated_vertex", "rename_vertices", "duplicate_occurrence", "edge_permutation",
    "all_to_empty", "excluded_edge", "expand_relations",
])
def test_metamorphic_relations(transformation, record_testsuite_property):
    graph = fixture()
    plan = old.plan(target="d", depth="UNBOUNDED",
                    relations=["R"] if transformation in ("excluded_edge", "expand_relations") else None)
    other, other_plan = deepcopy(graph), deepcopy(plan)
    rename = None
    if transformation == "isolated_vertex":
        other["nodes"].append(old.node("f"))
    elif transformation == "rename_vertices":
        rename = dict(zip("abcde", "zyxwv"))
        for n in other["nodes"]:
            n["id"] = rename[n["id"]]
        for e in other["edges"]:
            e["source"], e["target"] = rename[e["source"]], rename[e["target"]]
        other_plan["source"], other_plan["target"] = rename["a"], rename["d"]
    elif transformation == "duplicate_occurrence":
        other["edges"].append(deepcopy(other["edges"][0]))
    elif transformation == "edge_permutation":
        other["edges"].reverse()
    elif transformation == "all_to_empty":
        other_plan["relations"] = {"tag": "SET", "values": []}
    elif transformation == "excluded_edge":
        other["edges"].append(old.edge("a", "e", "S"))
    elif transformation == "expand_relations":
        other_plan["relations"] = {"tag": "ALL"}
    a, ar, ab = observe(graph, plan)
    b, br, bb = observe(other, other_plan)
    da = check_exhaustive_certificate(graph, plan, a)
    db = check_exhaustive_certificate(other, other_plan, b)
    assert r3.bundle_id(ab) != r3.bundle_id(bb), "distinct bound instance"
    if transformation in ("all_to_empty", "expand_relations"):
        assert a["snapshot_id"] == b["snapshot_id"] and a["plan_id"] != b["plan_id"]
    elif transformation == "rename_vertices":
        assert a["snapshot_id"] != b["snapshot_id"] and a["plan_id"] != b["plan_id"]
    else:
        assert a["snapshot_id"] != b["snapshot_id"] and a["plan_id"] == b["plan_id"]
    if transformation == "rename_vertices":
        assert {rename[k]: v for k, v in da.items()} == db
    elif transformation == "all_to_empty":
        assert len(da) > 1 and db == {"a": 0}
        assert b["examined_count"] == 0 and b["target_outcome"] == "NOT_FOUND"
    elif transformation == "expand_relations":
        assert set(da) < set(db)
        assert all(db[k] <= v for k, v in da.items())
    else:
        assert da == db
        if transformation == "duplicate_occurrence":
            assert b["examined_count"] == a["examined_count"]+1
        else:
            assert b["examined_count"] == a["examined_count"]
    if transformation != "all_to_empty":
        assert ar.status.value == br.status.value == "completed"
        assert ar.metadata["path_length"] == br.metadata["path_length"]
    else:
        assert ar.status.value == "completed" and br.status.value == "no_match"
    record_testsuite_property("f2g3_r4_metamorphic_" + transformation,
                             json.dumps({"before": evidence(a, ar, ab),
                                         "after": evidence(b, br, bb)}, sort_keys=True))


@pytest.mark.parametrize("target,visited,steps,stop,outcome,status,event_count,visited_count,expected_events", [
    ("b", "UNBOUNDED", 1, "STEP_LIMIT", "FOUND", "completed", 1, 2, [(0, "DISCOVERED")]),
    ("c", "UNBOUNDED", 1, "STEP_LIMIT", "UNKNOWN", "incomplete", 1, 2, [(0, "DISCOVERED")]),
    ("c", "UNBOUNDED", 2, "EXHAUSTED", "FOUND", "completed", 2, 3,
     [(0, "DISCOVERED"), (1, "DISCOVERED")]),
    ("c", 1, "UNBOUNDED", "VISITED_LIMIT", "UNKNOWN", "incomplete", 1, 1,
     [(0, "VISITED_LIMIT_REFUSAL")]),
], ids=["found_before_limit", "unknown_at_limit", "exact_exhaustion", "visit_refusal"])
def test_literal_budget_boundaries(target, visited, steps, stop, outcome, status,
                                   event_count, visited_count, expected_events,
                                   record_testsuite_property):
    graph = {"nodes": [old.node(n) for n in "abc"],
             "edges": [old.edge("a", "b"), old.edge("b", "c")]}
    plan = old.plan(target=target, depth="UNBOUNDED", visited=visited, steps=steps)
    value, result, bundle = observe(graph, plan)
    assert (value["termination"], value["target_outcome"], result.status.value,
            value["examined_count"], value["visited_count"]) == (
                stop, outcome, status, event_count, visited_count)
    assert [(e["occurrence"], e["disposition"]) for e in value["events"]] == expected_events
    assert result.metadata["path_length"] == (
        1 if outcome == "FOUND" and target == "b" else 2 if outcome == "FOUND" else None)
    record_testsuite_property("f2g3_r4_budget_" + target + "_" + str(visited) + "_" + str(steps),
                             json.dumps(evidence(value, result, bundle), sort_keys=True))


@pytest.mark.parametrize("fault,reason", [
    ("omission", "distances"), ("distance", "distances"), ("parent", "eligible occurrence"),
])
def test_independent_checker_rejects_semantic_corruption(fault, reason):
    graph = {"nodes": [old.node(n) for n in "abc"],
             "edges": [old.edge("a", "b"), old.edge("b", "c")]}
    plan = old.plan(target="c", depth="UNBOUNDED")
    value, _, _ = observe(graph, plan)
    assert check_exhaustive_certificate(graph, plan, value) == {"a": 0, "b": 1, "c": 2}
    assert [(h["node"], h["depth"], h["path"]) for h in value["hits"]] == [
        ("b", 1, [0]), ("c", 2, [0, 1])]
    forged = deepcopy(value)
    if fault == "omission":
        forged["hits"].pop()
        forged["visited_count"] -= 1
    elif fault == "distance":
        forged["hits"][1]["depth"] = 1
    else:
        forged["events"][1]["occurrence"] = 0
    with pytest.raises(AssertionError, match="^" + reason):
        check_exhaustive_certificate(graph, plan, forged)
