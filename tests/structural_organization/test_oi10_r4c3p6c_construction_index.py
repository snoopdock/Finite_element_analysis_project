"""P6c private construction-index refinement: structural and real-source parity.

This is not a timing competition, nor a change to public SemanticGraph
mutation semantics. The full M7.4 workload is separately qualified in CI.
"""
import copy
import json
from pathlib import Path
import shutil

import pytest

from audit_engine.semantic_audit.ae32b import evidence_tools as et
from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge, SemanticGraph, SemanticNode,
)


class CountingNodes(list):
    def __init__(self):
        super().__init__()
        self.visits = 0

    def __iter__(self):
        for node in super().__iter__():
            self.visits += 1
            yield node


@pytest.mark.parametrize("size", [16, 64, 256])
def test_construction_lookup_work_and_order(size, record_testsuite_property):
    linear = SemanticGraph(nodes=CountingNodes())
    indexed = et._ConstructionGraph()
    indexed.nodes = CountingNodes()  # empty, test-only traversal instrument
    for g in (linear, indexed):
        for i in range(size):
            g.add_node(SemanticNode(str(i), "Entity", {"i": i}))
        for i in range(size):
            for relation in ("A", "B"):
                g.add_edge(SemanticEdge(str(i), str((i + 1) % size), relation,
                                        metadata={"i": i}))
        assert g.get_node(str(size - 1)) is g.nodes[-1]
        assert g.get_node("missing") is None
        g.get_node("0").attributes["updated"] = True
    assert linear.nodes.visits >= size * (size - 1) // 2
    old_visits = linear.nodes.visits
    assert indexed.nodes.visits == 0
    published = indexed.finish()
    assert indexed.nodes.visits == size
    assert type(published) is SemanticGraph
    assert published.nodes is indexed.nodes and published.edges is indexed.edges
    assert published.to_dict() == linear.to_dict()
    record_testsuite_property("oi10_p6c_construction_work_" + str(size), json.dumps({
        "nodes": size, "edges": 2 * size, "linear_lookup_node_visits": old_visits,
        "indexed_lookup_node_visits": 0, "finish_validation_node_visits": size,
    }, sort_keys=True))


def test_validation_and_mutable_public_graph():
    linear = SemanticGraph()
    indexed = et._ConstructionGraph()
    rejected = []
    for g in (linear, indexed):
        g.add_node(SemanticNode("a", "Entity"))
        g.add_node(SemanticNode("b", "Entity"))
        g.add_edge(SemanticEdge("a", "a", "SELF"))
        g.add_edge(SemanticEdge("a", "b", "LINK"))
        g.add_edge(SemanticEdge("a", "b", "LINK"))
        original = copy.deepcopy(g.to_dict())
        messages = []
        operations = [
            lambda: g.add_node(SemanticNode("a", "Entity")),
            lambda: g.add_node(SemanticNode("", "Entity")),
            lambda: g.add_node(SemanticNode("c", "")),
            lambda: g.add_edge(SemanticEdge("a", "missing", "LINK")),
            lambda: g.add_edge(SemanticEdge("missing1", "missing2", "LINK")),
            lambda: g.add_edge(SemanticEdge("", "b", "LINK")),
            lambda: g.add_edge(SemanticEdge("a", "b", "")),
        ]
        for operation in operations:
            with pytest.raises(ValueError) as err:
                operation()
            messages.append(str(err.value))
            assert g.to_dict() == original
        rejected.append(messages)
    assert rejected[0] == rejected[1]
    result = indexed.finish()
    assert type(result) is SemanticGraph
    assert type(result.nodes) is list and type(result.edges) is list
    assert result.to_dict() == linear.to_dict()
    assert "_nodes_by_id" not in vars(result)
    # Preserve the historic public mutable model; no persistent index is
    # installed on it. Same-length replacement and ID mutation stay visible.
    result.nodes[0] = SemanticNode("c", "Entity")
    assert result.get_node("a") is None and result.get_node("c") is result.nodes[0]
    result.nodes[0].node_id = "renamed"
    assert result.get_node("c") is None and result.get_node("renamed") is result.nodes[0]
    result.nodes.append(SemanticNode("d", "Entity"))
    assert result.get_node("d") is result.nodes[-1]


@pytest.mark.parametrize("bypass", ["append", "rename", "replace"])
def test_finish_refuses_bypassed_membership(bypass):
    graph = et._ConstructionGraph()
    graph.add_node(SemanticNode("a", "Entity"))
    if bypass == "append":
        graph.nodes.append(SemanticNode("b", "Entity"))
    elif bypass == "rename":
        graph.nodes[0].node_id = "changed"
    else:
        graph.nodes[0] = SemanticNode("a", "Entity")
    with pytest.raises(ValueError, match="Construction graph node index diverged"):
        graph.finish()
    if bypass == "replace":
        # Equal length and matching object references are insufficient if
        # one list entry aliases another and silently loses an identity.
        graph = et._ConstructionGraph()
        graph.add_node(SemanticNode("a", "Entity"))
        graph.add_node(SemanticNode("b", "Entity"))
        graph.nodes[1] = graph.nodes[0]
        with pytest.raises(ValueError, match="Construction graph node index diverged"):
            graph.finish()


class LinearConstruction(SemanticGraph):
    """Old lookup and mutation methods; only the finalization seam is new."""
    def finish(self):
        return SemanticGraph(nodes=self.nodes, edges=self.edges)


def snapshot(root, backend):
    tools = et.RepositoryEvidenceTools(root, graph_backend=backend)
    try:
        assert type(tools.graph) is SemanticGraph
        assert type(tools.graph.nodes) is list and type(tools.graph.edges) is list
        assert "_nodes_by_id" not in vars(tools.graph)
        result = tools.invoke("graph_neighbors", {
            "node": "symbol:pipeline.extractor::extract",
            "direction": "incoming", "relation_types": ["CALLS"],
            "max_depth": 1, "max_results": 20,
        })
        assert result["status"] == "ok" and result["result"]["discovered_nodes"]
        return copy.deepcopy({
            "graph": tools.graph.to_dict(),
            "fingerprint": tools.graph_fingerprint,
            "metadata": tools.node_metadata,
            "call_stats": tools.call_graph_stats,
            "module_issues": tools.module_identity_issues,
            "source_hashes": tools.file_hashes,
            "query": result["result"],
        })
    finally:
        tools.close()


@pytest.mark.parametrize("backend", ["reference", "networkx"])
def test_real_source_construction_and_query_equivalence(backend, tmp_path, monkeypatch,
                                                       record_testsuite_property):
    fixture = (Path(__file__).resolve().parents[1] / "semantic_audit" /
               "fixtures" / "ae32c_provider_interface_incident")
    root = tmp_path / "source"
    shutil.copytree(fixture, root)
    before = {p.relative_to(root).as_posix(): p.read_bytes()
              for p in root.rglob("*") if p.is_file()}
    with monkeypatch.context() as mp:
        mp.setattr(et, "_ConstructionGraph", LinearConstruction)
        expected = snapshot(root, backend)
    actual = snapshot(root, backend)
    assert actual == expected
    assert actual["fingerprint"] and actual["graph"]["nodes"] and actual["graph"]["edges"]
    assert {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()} == before
    record_testsuite_property("oi10_p6c_source_equivalence_" + backend, json.dumps({
        "fingerprint": actual["fingerprint"], "nodes": len(actual["graph"]["nodes"]),
        "edges": len(actual["graph"]["edges"]), "exact_payload_and_query": True,
    }, sort_keys=True))
