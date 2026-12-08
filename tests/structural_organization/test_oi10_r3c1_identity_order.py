"""R3c.1: finite metamorphic characterization, not an identity repair."""
import copy
import json

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticEdge
from audit_engine.semantic_audit.graph.analysis.memory import GraphAnalysisMemory
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.queries import GraphQuery

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3b_frontier_transition as r3b

BACKENDS = ("reference", "networkx")
OPS = ("path", "dependency", "structural", "impact")
CONTRASTS = ("attributes", "metadata", "duplicates", "endpoints", "nodes")


def pair(kind):
    left = r1.graph([])
    for value in (1, 2):
        target = "b" if kind == "endpoints" and value == 2 else "c"
        attributes = {"variant": value} if kind in ("attributes", "nodes") else {}
        metadata = {"variant": value} if kind == "metadata" else {}
        left.add_edge(SemanticEdge("a", target, r1.I, attributes, metadata))
    right = copy.deepcopy(left)
    if kind == "nodes":
        right.nodes.reverse()
    else:
        right.edges.reverse()
    assert r3b.snapshot(left) == r3b.snapshot(right)
    assert (left.to_dict() == right.to_dict()) is (kind == "duplicates")
    return left, right


def query(op, name, limited=False):
    constraints = {"relation_types": [r1.I]}
    if op != "impact":
        constraints["direction"] = "outgoing"
    if op != "structural":
        constraints["max_depth"] = 1
    if op == "path":
        constraints["target_entity"] = "c"
    if limited:
        constraints["max_traversal_steps"] = 1
    return GraphQuery("oi10-r3c1-" + name, op, ["c" if op == "impact" else "a"], constraints)


def run(g, q, backend):
    return r1.fresh(g, q, backend)


def same_identity(old, new):
    assert old.graph_fingerprint == new.graph_fingerprint
    assert old.analysis_id == new.analysis_id
    assert old.semantic_context == new.semantic_context


def variant(result, kind):
    field = "edge_attributes" if kind == "attributes" else "edge_metadata"
    return [e.provenance[field]["variant"] for e in result.evidence]


def emit(record, name, old, new, **extra):
    record("oi10_r3c1_" + name, json.dumps({
        "same_graph_identity": old.graph_fingerprint == new.graph_fingerprint,
        "same_analysis_identity": old.analysis_id == new.analysis_id,
        "projection_equal": r3b.projection(old) == r3b.projection(new),
        "old": old.to_dict(), "new": new.to_dict(),
        "planning_authorized": False, **extra}, sort_keys=True))


@pytest.mark.parametrize("backend", BACKENDS)
@pytest.mark.parametrize("op", OPS)
@pytest.mark.parametrize("kind", CONTRASTS)
def test_permuted_graph_operation(kind, op, backend, record_testsuite_property):
    left, right = pair(kind)
    q = query(op, kind + "-" + op)
    old, new = (run(g, q, backend) for g in (left, right))
    same_identity(old, new)
    expected_nodes = {"a"} if op == "impact" else (
        {"b", "c"} if kind == "endpoints" and op != "path" else {"c"})
    for result in (old, new):
        assert result.status.value == "completed"
        assert set(result.discovered_entities) == expected_nodes
    different = kind in ("attributes", "metadata") and op in ("path", "impact")
    assert (r3b.projection(old) != r3b.projection(new)) is different
    if kind in ("attributes", "metadata"):
        if op == "path":
            assert variant(old, kind) == [1]
            assert variant(new, kind) == [2]
            assert old.metadata["path_length"] == new.metadata["path_length"] == 1
        else:
            assert sorted(variant(old, kind)) == sorted(variant(new, kind)) == [1, 2]
            assert old.to_dict()["evidence"] == new.to_dict()["evidence"]
        if op == "impact":
            assert old.metadata["impact_candidates"][0]["path"] != new.metadata["impact_candidates"][0]["path"]
    emit(record_testsuite_property, kind + "_" + op + "_" + backend, old, new,
         expected_projection_difference=different)


@pytest.mark.parametrize("backend", BACKENDS)
@pytest.mark.parametrize("op", ("path", "dependency"))
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_one_step_budget(kind, op, backend, record_testsuite_property):
    left, right = pair(kind)
    q = query(op, kind + "-" + op + "-budget", limited=True)
    old, new = (run(g, q, backend) for g in (left, right))
    same_identity(old, new)
    for result in (old, new):
        assert result.status.value == ("completed" if op == "path" else "incomplete")
        assert result.metadata["truncated"] is True
        assert result.metadata["stop_reason"] == "max_traversal_steps"
        assert result.metadata["examined_edges"] == 1
        assert set(result.discovered_entities) == {"c"}
    assert variant(old, kind) == [1]
    assert variant(new, kind) == [2]
    assert r3b.projection(old) != r3b.projection(new)
    emit(record_testsuite_property, "budget_" + kind + "_" + op + "_" + backend, old, new)


@pytest.mark.parametrize("backend", BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_memory_freshness_and_conflict(kind, backend, record_testsuite_property):
    left, right = pair(kind)
    q = query("path", kind + "-memory")
    old, new = (run(g, q, backend) for g in (left, right))
    same_identity(old, new)
    assert variant(old, kind) == [1] and variant(new, kind) == [2]
    memory = GraphAnalysisMemory()
    memory.record(old)
    freshness = {"current_graph_fingerprint": new.graph_fingerprint,
                 "current_semantic_context_fingerprint": new.semantic_context.fingerprint}
    assert memory.get(new.analysis_id, **freshness).to_dict() == old.to_dict()
    assert memory.stale_analysis_ids(new.graph_fingerprint,
        semantic_context_fingerprint=new.semantic_context.fingerprint) == ()
    with pytest.raises(ValueError, match="Analysis identity collision"):
        memory.record(new)
    assert len(memory) == 1
    assert memory.get(new.analysis_id, **freshness).to_dict() == old.to_dict()
    emit(record_testsuite_property, "memory_" + kind + "_" + backend, old, new,
         historical_lookup_accepted=True, conflicting_record_refused=True)


@pytest.mark.parametrize("owner", ("caller", "engine"))
def test_reference_order_mutation_guard(owner, record_testsuite_property):
    left, _ = pair("attributes")
    q = query("path", "mutation-" + owner)
    baseline = run(left, q, "reference")
    service = SemanticGraphAnalysisService(left, semantic_context=r1.CTX,
                                          traversal_backend="reference")
    try:
        assert service.engine.graph is not left
        (left if owner == "caller" else service.engine.graph).edges.reverse()
        actual = service.analyze(q)
        same_identity(baseline, actual)
        assert variant(baseline, "attributes") == [1]
        assert variant(actual, "attributes") == ([1] if owner == "caller" else [2])
        assert (r3b.projection(baseline) == r3b.projection(actual)) is (owner == "caller")
        emit(record_testsuite_property, "mutation_" + owner, baseline, actual,
             mutation_guard_accepted=True, owner=owner)
    finally:
        service.engine.close()
