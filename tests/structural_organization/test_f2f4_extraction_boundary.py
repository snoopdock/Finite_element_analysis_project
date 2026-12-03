"""F2f.4: paired legacy acceptance / prospective refusal; no runtime move."""
from dataclasses import fields
import importlib
import json

import pytest

import f2f3_experiment as witness
import f2f3_legacy_probe as old


def make_graph(nodes=("a", "b"), attributes=None):
    return old.MODEL.SemanticGraph(
        nodes=[old.MODEL.SemanticNode(n, "T") for n in nodes],
        edges=[old.MODEL.SemanticEdge("a", "b", "R", attributes or {})],
    )


def structural(graph, context=None):
    return old.ENGINE.GraphAnalysisEngine(graph, semantic_context=context).execute(
        old.QUERIES.GraphQuery("f2f4-boundary", "structural", ["a"]))


def disk_record(result, directory):
    path = old.WRITER.AnalysisArtifactSerializer.write_bundle(
        [result], directory / "legacy.json")
    return json.loads(path.read_text(encoding="utf-8"))["results"][0]


def test_legacy_context_domain_exceeds_experimental_registry(tmp_path):
    graph = make_graph()
    context = old.CONTEXT.SemanticContext(
        relationship_vocabulary_version="fixture-vocabulary/v2")
    result = structural(graph, context)
    wire = disk_record(result, tmp_path)
    assert result.semantic_context == context
    assert wire["semantic_context"] == context.to_dict()
    assert wire["semantic_context_fingerprint"] == context.fingerprint
    with pytest.raises(witness.Refusal, match="^context version$"):
        witness.capture(graph.to_dict(), context.to_dict())
    # Same graph with the exact admitted default context is supported.
    assert witness.capture(graph.to_dict(), witness.default_context())


def test_legacy_finite_float_payload_is_not_admitted_by_candidate(tmp_path):
    graph = make_graph(attributes={"coefficient": 1.25})
    result = structural(graph)
    wire = disk_record(result, tmp_path)
    assert wire["evidence"][0]["provenance"]["edge_attributes"]["coefficient"] == 1.25
    assert type(wire["evidence"][0]["provenance"]["edge_attributes"]["coefficient"]) is float
    with pytest.raises(witness.Refusal, match="^type$"):
        witness.capture(graph.to_dict(), witness.default_context())
    # This is preservation of a value, not numerical/scientific correctness.


def test_legacy_graph_capacity_exceeds_detached_fixture_ceiling():
    names = [str(i) for i in range(witness.MAX_NODES + 1)]
    graph = old.MODEL.SemanticGraph(
        nodes=[old.MODEL.SemanticNode(n, "T") for n in names],
        edges=[old.MODEL.SemanticEdge(a, b, "R") for a, b in zip(names, names[1:])])
    walk = old.TRAVERSAL.GraphTraversalEngine(graph).walk(
        names[0], max_depth=None)
    assert walk.visited_nodes == tuple(names[1:])
    assert walk.examined_edges == len(names) - 1
    assert walk.truncated is False
    with pytest.raises(witness.Refusal, match="^graph bound$"):
        witness.capture(graph.to_dict(), witness.default_context())


def test_legacy_wire_payload_exceeds_experimental_byte_ceiling(tmp_path):
    graph = make_graph(attributes={"note": "x" * 17000})
    result = structural(graph)
    wire = disk_record(result, tmp_path)
    assert wire["evidence"][0]["provenance"]["edge_attributes"]["note"] == "x" * 17000
    with pytest.raises(witness.Refusal, match="^size$"):
        witness.capture(graph.to_dict(), witness.default_context())


def test_existing_reference_and_networkx_share_audit_coupled_result():
    graph = make_graph()
    reference = old.TRAVERSAL.GraphTraversalEngine(graph)
    module = importlib.import_module(
        "audit_engine.semantic_audit.graph.backend.networkx_traversal")
    native = module.NetworkXGraphTraversalEngine(graph, verify_parity=True)
    expected = reference.walk("a")
    actual = native.walk("a")
    assert type(actual) is type(expected) is old.TRAVERSAL.TraversalResult
    assert actual == expected
    assert type(actual.steps[0]) is old.TRAVERSAL.TraversalStep
    assert type(actual.hits[0]) is old.TRAVERSAL.TraversalHit
    assert type(actual.evidence[0]) is old.EVIDENCE.EvidenceRecord
    assert actual.steps[0].evidence_id == actual.evidence[0].evidence_id
    assert actual.evidence[0].verification_status.value == "observed"
    assert "evidence_id" in {f.name for f in fields(type(actual.steps[0]))}
    assert "evidence" in {f.name for f in fields(type(actual))}
    counters = native.native_execution_counter_snapshot()
    assert counters["parity_verified_queries"] == 1
    assert counters["native_adjacency_lookups"] > 0
    assert counters["native_edge_occurrences_read"] > 0
    # This is legacy parity, not a native neutral witness or a proof of
    # occurrence completeness. Do not equate the two result contracts.
