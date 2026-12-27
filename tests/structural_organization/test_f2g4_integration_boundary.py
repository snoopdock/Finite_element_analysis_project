"""F2g.4: adjudicate integration using actual legacy consumers and R3.

No new production API or claimed remediation. These are paired scope controls,
not evidence that the legacy behavior is the desired future behavior.
"""
import json
from unittest.mock import patch

import pytest

import test_f2g3_r3_evidence_bundle as candidate

w, old = candidate.w, candidate.old


def fixture():
    return {"nodes": [old.node(n) for n in "abc"],
            "edges": [old.edge("a", "b", "IMPORTS"), old.edge("b", "c", "IMPORTS")]}


def engine(graph, **kwargs):
    return old.ENGINE.GraphAnalysisEngine(
        old.old_graph(w.capture(graph, w.default_context())), **kwargs)


def request(name, source="a", kind="structural", **constraints):
    return old.QUERIES.GraphQuery(name, kind, [source], constraints)


def record(record_testsuite_property, name, value):
    record_testsuite_property("f2g4_boundary_" + name, json.dumps(value, sort_keys=True))


def test_arbitrary_public_request_id_is_not_candidate_run_id(record_testsuite_property):
    graph = fixture()
    legacy = engine(graph)
    q1, q2 = request("caller-one"), request("caller-two")
    a, b = legacy.execute(q1), legacy.execute(q2)
    assert a.discovered_entities == b.discovered_entities == ("b",)
    assert a.query_id == "caller-one" and b.query_id == "caller-two"
    assert a.analysis_id != b.analysis_id and len(legacy.memory) == 2
    runner = candidate.R3Runner(candidate.baseline.factories())
    c = runner.execute(graph, old.plan(), "structural", "caller-one")
    assert c.status == "completed", c
    assert c.result.query_id == "detached-fixture-structural"
    assert c.result.query_id != a.query_id
    bundle = runner.evidence("caller-one")
    assert json.loads(bundle.parts[5])["run"] == "caller-one"
    # Exact legacy request/result + recomputed receipt/manifest are not a
    # supported candidate instance; no implicit public identity conversion.
    parts = list(bundle.parts)
    parts[0] = candidate.wire(q1.to_dict())
    parts[4] = candidate.wire(a.to_dict())
    receipt = json.loads(parts[5])
    receipt["legacy_projection_sha256"] = candidate.sha(parts[4])
    parts[5] = candidate.wire(receipt)
    forged = candidate.seal(tuple(parts))
    with pytest.raises(w.Refusal, match="^request correspondence$"):
        candidate.verify_bundle(forged, candidate.bundle_id(forged), "caller-one", "structural")
    record(record_testsuite_property, "request", {
        "legacy_query_ids": [a.query_id, b.query_id], "candidate_query_id": c.result.query_id,
        "distinct_legacy_analysis_ids": a.analysis_id != b.analysis_id,
        "candidate_bundle": candidate.bundle_id(bundle), "rehashed_request": "refused"})


def test_legacy_analysis_collision_and_candidate_run_records_are_distinct(record_testsuite_property):
    graph = fixture()
    legacy = engine(graph)
    first = legacy.execute(request("same", "a"))
    other = engine(graph).execute(request("same", "b"))
    assert first.analysis_id == other.analysis_id
    assert first.source_entities != other.source_entities
    assert first.discovered_entities == ("b",) and other.discovered_entities == ("c",)
    with pytest.raises(ValueError, match="Analysis identity collision"):
        legacy.execute(request("same", "b"))
    assert len(legacy.memory) == 1 and ((detached := legacy.memory.get(first.analysis_id)) is not first and detached == first)
    runner = candidate.R3Runner(candidate.baseline.factories())
    c1 = runner.execute(graph, old.plan(source="a"), "structural", "one")
    c2 = runner.execute(graph, old.plan(source="b"), "structural", "two")
    assert c1.status == c2.status == "completed"
    assert c1.result.analysis_id == c2.result.analysis_id
    assert c1.result.discovered_entities == ("b",) and c2.result.discovered_entities == ("c",)
    assert len(runner) == 2
    ids = [candidate.bundle_id(runner.evidence(n)) for n in ("one", "two")]
    assert ids[0] != ids[1]
    record(record_testsuite_property, "memory_identity", {
        "legacy_collision": True, "candidate_same_analysis_id": True,
        "candidate_bundle_ids": ids, "legacy_records": 1, "candidate_records": 2})


def test_retention_admission_is_not_legacy_memory_policy(record_testsuite_property):
    graph = fixture()
    legacy = engine(graph)
    runner = candidate.R3Runner(candidate.baseline.factories())
    for i in range(candidate.MAX_RECORDS):
        token = "run-" + str(i)
        assert legacy.execute(request(token)).discovered_entities == ("b",)
        assert runner.execute(graph, old.plan(), "structural", token).status == "completed"
    assert legacy.execute(request("overflow")).discovered_entities == ("b",)
    refused = runner.execute(graph, old.plan(), "structural", "overflow")
    assert (refused.status, refused.reason) == ("refused", "retention limit")
    assert len(legacy.memory) == candidate.MAX_RECORDS+1
    assert len(runner) == candidate.MAX_RECORDS and runner.evidence("overflow") is None
    record(record_testsuite_property, "retention", {
        "legacy_records": len(legacy.memory), "candidate_records": len(runner),
        "overflow": refused.reason})


def test_persistent_legacy_instrumentation_and_fresh_binding_differ(record_testsuite_property):
    graph = fixture()
    legacy = engine(graph)
    route = old.QUERIES.QueryType.STRUCTURAL
    analyzer = legacy._analyzers[route]
    with patch.object(analyzer, "analyze", wraps=analyzer.analyze) as spy:
        a = legacy.execute(request("one"))
        b = legacy.execute(request("two"))
    assert spy.call_count == 2 and legacy._analyzers[route] is analyzer
    assert a.discovered_entities == b.discovered_entities == ("b",)
    seen = []
    def factory(scope):
        value = candidate.actual_factory("structural")(scope)
        seen.append((scope, value))
        return value
    runner = candidate.R3Runner({"structural": factory})
    assert runner.execute(graph, old.plan(), "structural", "one").status == "completed"
    assert runner.execute(graph, old.plan(), "structural", "two").status == "completed"
    assert len(seen) == 2 and seen[0][1] is not seen[1][1]
    assert seen[0][0].traversal is not seen[1][0].traversal
    assert seen[0][0].graph is not seen[1][0].graph
    record(record_testsuite_property, "binding_lifetime", {
        "legacy_same_instance_calls": spy.call_count, "candidate_distinct_instances": len(seen)})


def test_actual_impact_multiple_walks_and_cycle_policy_not_candidate_scope(record_testsuite_property):
    graph = fixture()
    legacy = engine(graph)
    q = old.QUERIES.GraphQuery("change-set", "impact", ["b", "a"])
    with patch.object(legacy.traversal_engine, "walk", wraps=legacy.traversal_engine.walk) as spy:
        result = legacy.execute(q)
    assert result.analysis_type.value == "impact" and result.source_entities == ("a", "b")
    assert spy.call_count >= 4
    assert "cycle_analysis_status" in result.metadata
    assert "ownership_relation_types" in result.parameters
    runner = candidate.R3Runner(candidate.baseline.factories())
    outcome = runner.execute(graph, old.plan(), "impact", "impact")
    assert (outcome.status, outcome.reason) == ("refused", "projection scope")
    assert len(runner) == 0
    record(record_testsuite_property, "impact", {
        "legacy_sources": list(result.source_entities), "legacy_walk_calls": spy.call_count,
        "cycle_status": result.metadata["cycle_analysis_status"], "candidate": outcome.reason})


def test_actual_native_telemetry_not_reference_receipt(record_testsuite_property):
    graph = fixture()
    plan = old.plan()
    q = old.query_for("structural", plan)
    native = engine(graph, traversal_backend="networkx", verify_backend_parity=True)
    actual = native.execute(q)
    runner = candidate.R3Runner(candidate.baseline.factories())
    reference = runner.execute(graph, plan, "structural", "native")
    assert reference.status == "completed", reference
    assert actual.discovered_entities == reference.result.discovered_entities == ("b",)
    assert actual.evidence == reference.result.evidence
    assert actual.metadata["computation_backend"] == "networkx"
    counters = actual.metadata["backend_analysis_execution"]
    assert counters["walks_attempted"] == counters["walks_succeeded"] == counters["parity_verified_walks"] == 1
    assert counters["native_adjacency_lookups"] > 0 and counters["native_edge_occurrences_read"] > 0
    bundle = runner.evidence("native")
    assert json.loads(bundle.parts[5])["native_counters"] is None
    assert "backend_analysis_execution" not in reference.result.metadata
    parts = list(bundle.parts)
    parts[4] = candidate.wire(actual.to_dict())
    receipt = json.loads(parts[5])
    receipt["legacy_projection_sha256"] = candidate.sha(parts[4])
    parts[5] = candidate.wire(receipt)
    forged = candidate.seal(tuple(parts))
    with pytest.raises(w.Refusal, match="^result correspondence$"):
        candidate.verify_bundle(forged, candidate.bundle_id(forged), "native", "structural")
    record(record_testsuite_property, "native", {
        "legacy_backend": actual.metadata["computation_backend"],
        "legacy_counters": counters, "reference_counters": None, "native_projection_substitution": "refused"})


def test_alternate_context_legacy_publication_but_candidate_refusal(record_testsuite_property):
    graph = fixture()
    context = old.CONTEXT.SemanticContext(relationship_vocabulary_version="fixture-vocabulary/v2")
    legacy = engine(graph, semantic_context=context)
    actual = legacy.execute(request("context"))
    assert actual.semantic_context is context
    assert ((detached := legacy.memory.get(actual.analysis_id, current_semantic_context_fingerprint=context.fingerprint)) is not actual and detached == actual)
    runner = candidate.R3Runner(candidate.baseline.factories())
    outcome = runner.execute(graph, old.plan(), "structural", "context", context.to_dict())
    assert (outcome.status, outcome.reason) == ("refused", "context version")
    assert len(runner) == 0
    record(record_testsuite_property, "context", {
        "legacy_context": context.to_dict(), "candidate": outcome.reason})
