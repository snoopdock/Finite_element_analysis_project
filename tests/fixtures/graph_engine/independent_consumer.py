"""Test-only scientific evidence consumer of the neutral Graph Engine.

No audit imports, backend adapters, publication, or scientific truth claim.
The consumer supplies incidence selection and opaque domain-specific effects.
"""
import importlib
import json
import pkgutil
import sys
from pathlib import Path

from graph_engine.algorithms.bounded_traversal import PairBuilder, drive
from graph_engine.algorithms.strong_components import strongly_connected_components
from graph_engine.model.semantic_graph import SemanticEdge, SemanticGraph, SemanticNode
from graph_engine.model.versioned_snapshot import SnapshotRefusal, decode_graph, encode_working_graph
from graph_engine.queries.membership import missing_node_ids


NODES = ("A", "B", "C", "D", "E")
PAIRS = (("A", "B"), ("A", "B"), ("A", "A"), ("B", "C"),
         ("C", "B"), ("C", "D"), ("D", "D"))
RELATIONS = ("SUPPORTED_BY", "CITES", "SELF_REFERENCE", "DERIVED_FROM",
             "REPRODUCES", "USES_EQUATION", "SELF_REFERENCE")


def make_graph(nodes, pairs, relations, types):
    graph = SemanticGraph()
    for node, kind in zip(nodes, types):
        graph.add_node(SemanticNode(node, kind, {"source": [node]}, {"synthetic": True}))
    for ordinal, ((source, target), relation) in enumerate(zip(pairs, relations)):
        graph.add_edge(SemanticEdge(source, target, relation,
                                   {"ordinal": ordinal}, {"confidence": ordinal % 2}))
    return graph


def traverse(graph, root, effect, depth=None, steps=None, visited=None):
    if missing_node_ids(graph, [root]):
        raise ValueError("consumer rejects unknown root")
    # Index every occurrence, even parallel edges and self-loops.
    index = {n.node_id: PairBuilder() for n in graph.nodes}
    for ordinal, edge in enumerate(graph.edges):
        index[edge.source_id].append_indexed((edge, edge.target_id), ordinal)
    rows = {node: builder.finish() for node, builder in index.items()}
    return drive(root, depth, steps, visited, rows.__getitem__, effect)


def skeleton(state):
    return {
        "hits": [(h.node, h.depth, [e.incidence.token for e in h.path]) for h in state.hits],
        "steps": [e.incidence.token for e in state.steps],
        "visited": sorted(state.visited), "examined": state.examined,
        "stop": state.stop_reason,
    }


def expect_refusal(fn, kind):
    try:
        fn()
    except kind:
        return
    raise AssertionError("invalid input was admitted")


def closure(nodes, pairs):
    """Independent relational closure by whole-matrix Floyd-Warshall."""
    reach = {(a, b): a == b or (a, b) in pairs for a in nodes for b in nodes}
    for middle in nodes:
        reach = {(a, b): reach[a, b] or (reach[a, middle] and reach[middle, b])
                 for a in nodes for b in nodes}
    return reach


def distance_layers(nodes, pairs, root):
    """Whole-relation set expansion, independent of engine queue/effects."""
    reached = {root}
    distances = {}
    for depth in range(1, len(nodes)):
        layer = {b for a, b in pairs if a in reached} - reached
        distances.update({node: depth for node in layer})
        reached |= layer
    return distances


def normalized_components(graph):
    components = strongly_connected_components(sorted(n.node_id for n in graph.nodes),
                                                 graph.edges)
    flattened = [n for c in components for n in c]
    assert sorted(flattened) == sorted(n.node_id for n in graph.nodes)
    return {frozenset(c) for c in components}


def qualify():
    graph = make_graph(NODES, PAIRS, RELATIONS,
                       ("scientific_claim", "evidence_record", "dataset", "equation", "document"))
    alternate = make_graph(NODES, PAIRS, tuple("opaque:" + str(i) for i in range(len(PAIRS))),
                           tuple("arbitrary:" + n for n in NODES))
    original = encode_working_graph(graph)
    alternative_wire = encode_working_graph(alternate)
    assert original != alternative_wire
    votes = []
    def strict(pending, edge):
        outcome = edge.relation_type == "SUPPORTED_BY" and edge.metadata["confidence"] == 0
        value = ("strict-consumer-policy", outcome)
        votes.append((pending.token, value))
        return value

    def permissive(pending, edge):
        return ("permissive-consumer-policy", True, edge.relation_type)

    full = traverse(graph, "A", strict)
    relaxed = traverse(graph, "A", permissive)
    renamed = traverse(alternate, "A", permissive)
    expected = {"hits": [("B", 1, [0]), ("C", 2, [0, 3]), ("D", 3, [0, 3, 5])],
                "steps": list(range(7)), "visited": ["A", "B", "C", "D"],
                "examined": 7, "stop": None}
    assert skeleton(full) == skeleton(relaxed) == skeleton(renamed) == expected
    assert [s.value for s in full.steps] == [value for _, value in votes]
    assert [token for token, _ in votes] == list(range(7))
    assert [s.value[1] for s in full.steps] == [True, False, False, False, False, False, False]
    assert all(s.value[1] for s in relaxed.steps)
    assert full.hits[0].path[0].value is full.steps[0].value
    assert [s.value for s in relaxed.steps] != [s.value for s in renamed.steps]
    assert encode_working_graph(graph) == original
    assert encode_working_graph(alternate) == alternative_wire

    # Literal bounds, not derived from the implementation under test.
    controls = [
        ("depth_zero", "A", 0, None, None, [], [], ["A"], None),
        ("depth_one", "A", 1, None, None, [("B", 1, [0])], [0, 1, 2], ["A", "B"], None),
        ("steps_zero", "A", None, 0, None, [], [], ["A"], "max_traversal_steps"),
        ("steps_one", "A", None, 1, None, [("B", 1, [0])], [0], ["A", "B"], "max_traversal_steps"),
        ("steps_three", "A", None, 3, None, [("B", 1, [0])], [0, 1, 2], ["A", "B"], "max_traversal_steps"),
        ("steps_exact", "A", None, 7, None, expected["hits"], list(range(7)), expected["visited"], None),
        ("visited_one", "A", None, None, 1, [], [0], ["A"], "max_visited_nodes"),
        ("visited_two", "A", None, None, 2, [("B", 1, [0])], [0, 1, 2, 3], ["A", "B"], "max_visited_nodes"),
        ("isolated", "E", None, 0, 1, [], [], ["E"], None),
    ]
    for name, root, depth, steps, visited, hits, examined, seen, stop in controls:
        measured = traverse(graph, root, permissive, depth, steps, visited)
        assert skeleton(measured) == {"hits": hits, "steps": examined, "visited": seen,
                                      "examined": len(examined), "stop": stop}, name

    component_oracle = {frozenset(c) for c in (("A",), ("B", "C"), ("D",), ("E",))}
    assert normalized_components(graph) == normalized_components(alternate) == component_oracle
    assert missing_node_ids(graph, ["A", "absent", "D"]) == ["absent"]
    expect_refusal(lambda: traverse(graph, "absent", strict), ValueError)
    assert len(votes) == 7
    expect_refusal(lambda: graph.add_node(SemanticNode("A", "unrelated")), ValueError)
    expect_refusal(lambda: graph.add_edge(SemanticEdge("A", "absent", "UNKNOWN")), ValueError)
    assert encode_working_graph(graph) == original
    expect_refusal(lambda: decode_graph(original[:-1]), SnapshotRefusal)
    restored = decode_graph(original)
    assert encode_working_graph(restored) == original
    graph.nodes[0].attributes["source"].append("caller edit")
    assert encode_working_graph(graph) != original
    assert encode_working_graph(restored) == original
    assert skeleton(traverse(restored, "A", permissive)) == expected

    # All directed simple topologies on three vertices, including self-loops.
    nodes = ("x", "y", "z")
    possible = tuple((a, b) for a in nodes for b in nodes)
    walks = 0
    for mask in range(1 << len(possible)):
        pairs = tuple(pair for i, pair in enumerate(possible) if mask & (1 << i))
        g = make_graph(nodes, pairs, ("arbitrary",) * len(pairs), ("entity",) * len(nodes))
        reach = closure(nodes, pairs)
        components = {frozenset(b for b in nodes if reach[a, b] and reach[b, a]) for a in nodes}
        assert normalized_components(g) == components, mask
        for root in nodes:
            state = traverse(g, root, permissive)
            distances = distance_layers(nodes, pairs, root)
            assert {h.node: h.depth for h in state.hits} == distances, (mask, root)
            assert state.visited == {n for n in nodes if reach[root, n]}
            assert state.stop_reason is None
            expected_tokens = {i for i, (a, b) in enumerate(pairs) if reach[root, a]}
            assert {s.incidence.token for s in state.steps} == expected_tokens
            assert state.examined == len(state.steps) == len(expected_tokens)
            for hit in state.hits:
                current = root
                assert len(hit.path) == hit.depth
                for d, e in enumerate(hit.path, 1):
                    a, b = pairs[e.incidence.token]
                    assert (a, b, d) == (e.incidence.current, e.incidence.neighbor, e.incidence.depth)
                    assert current == a
                    current = b
                assert current == hit.node
            walks += 1
    return {"directed_topologies": 512, "independent_root_walks": walks,
            "literal_bound_cases": [row[0] for row in controls], "policy_invariant": True,
            "domain_relabeling_invariant": True, "snapshot_detached": True,
            "refusals": ["missing_root", "duplicate_node", "dangling_edge", "truncated_snapshot"],
            "scc_oracle": "mutual reachability", "distance_oracle": "relation layers",
            "literal_occurrence_tokens": expected["steps"]}


def main():
    # The caller runs under -I -S, with only the staged graph package and fixture.
    import graph_engine
    modules = sorted(m.name for m in pkgutil.walk_packages(graph_engine.__path__, "graph_engine."))
    for name in modules:
        importlib.import_module(name)
    receipt = qualify()
    receipt["imported_graph_modules"] = ["graph_engine", *modules]
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
