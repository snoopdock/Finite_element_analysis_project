"""F2b.4: query boundary characterization, not authorization of legacy flaws.

Literal fixtures and expected results are independent of implementation
constants. Cases named legacy characterize present behavior; normative
rejection/nonmutation controls remain separate. No runtime edits.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
import hashlib
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from graph_engine.contracts.traversal import TraversalDirection
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.queries import (
    GraphQuery, GraphQueryResult, GraphQueryValidationError, QueryType, validate_query,
)
from audit_engine.semantic_audit.graph.analysis import (
    AnalysisArtifactSerializer, AnalysisStatus, DependencyAnalyzer, GraphAnalysisMemory,
    GraphTraversalEngine, GraphTraversalError, ImpactAnalyzer, PathAnalyzer,
    SemanticContext, StructuralAnalyzer,
)
from audit_engine.semantic_audit.graph.analysis.helpers import (
    parse_direction, parse_max_depth, parse_relation_types,
)

ROOT = Path(__file__).resolve().parents[2]


def graph(nodes=("a", "b", "c", "d", "isolated"), edges=()):
    g = SemanticGraph()
    for node in nodes:
        g.add_node(SemanticNode(node, "Module"))
    for source, target, rel in edges:
        g.add_edge(SemanticEdge(source, target, rel, {"weight": 1}, {"line": 7}))
    return g


def mixed_graph():
    return graph(edges=[("a", "b", "DEPENDS_ON"), ("b", "c", "DEPENDS_ON"),
                        ("a", "c", "SUPPORTED_BY"), ("d", "a", "DEPENDS_ON")])


def run(g, kind, constraints=None, *, source="a", query_id="q", context=None):
    return SemanticGraphAnalysisService(g, semantic_context=context).analyze(
        GraphQuery(query_id, kind, [source], constraints)
    )


def reject(call, cls, message):
    with pytest.raises(cls) as caught:
        call()
    assert type(caught.value) is cls
    assert str(caught.value) == message
    return caught.value


@pytest.mark.parametrize("raw_id,raw_sources,expected_id,expected_sources", [
    ("  q  ", [" a ", "", "b", "a", "  "], "q", ("a", "b", "a")),
    (None, [None, 7, False], "None", ("None", "7", "False")),
    (0, "ab", "0", ("a", "b")),
    ("é", ["é", "e\u0301"], "é", ("é", "e\u0301")),
    ("q", None, "q", ()),
])
def test_legacy_constructor_normalization(raw_id, raw_sources, expected_id, expected_sources):
    q = GraphQuery(raw_id, "dependency", raw_sources)
    assert q.query_id == expected_id
    assert q.query_type is QueryType.DEPENDENCY
    assert q.source_entities == expected_sources
    assert q.constraints == {}
    assert q.to_dict() == {"query_id": expected_id, "query_type": "dependency",
                           "source_entities": list(expected_sources), "constraints": {}}


@pytest.mark.parametrize("query_id,kind,message,cause", [
    ("   ", "unknown", "GraphQuery.query_id must be a non-empty string.", None),
    ("q", "DEPENDENCY", "Unsupported query type: 'DEPENDENCY'", ValueError),
    ("q", None, "Unsupported query type: None", ValueError),
    ("q", "centrality", "Unsupported query type: 'centrality'", ValueError),
])
def test_constructor_failure_order_and_exception_chain(query_id, kind, message, cause):
    error = reject(lambda: GraphQuery(query_id, kind), ValueError, message)
    assert type(error.__cause__) is (cause or type(None))


def test_query_frozen_fields_but_shallow_constraints_and_projection():
    relations = ["DEPENDS_ON"]
    raw = {"relation_types": relations}
    sources = ["a"]
    q = GraphQuery("q", QueryType.DEPENDENCY, sources, raw)
    sources.append("b")
    raw["ignored"] = True
    assert q.source_entities == ("a",) and "ignored" not in q.constraints
    assert q.constraints is not raw and q.constraints["relation_types"] is relations
    with pytest.raises(FrozenInstanceError):
        q.query_id = "other"
    projected = q.to_dict()
    projected["source_entities"].append("c")
    projected["constraints"]["top"] = "only-projection"
    assert q.source_entities == ("a",) and "top" not in q.constraints
    projected["constraints"]["relation_types"].append("SUPPORTED_BY")
    assert q.constraints["relation_types"] == ["DEPENDS_ON", "SUPPORTED_BY"]
    q.constraints["max_depth"] = 2
    assert q.to_dict()["constraints"]["max_depth"] == 2
    with pytest.raises(TypeError):
        hash(q)  # frozen is not a hashable-value or deep-immutability contract


def test_query_result_defaults_projection_and_mutability_boundary():
    empty = GraphQueryResult("q")
    other = GraphQueryResult("q")
    assert empty.to_dict() == {"query_id": "q", "entities": [], "relationships": [], "provenance": {}}
    empty.provenance["x"] = 1
    assert other.provenance == {}
    provenance = {"nested": ["first"]}
    # Dataclass accepts non-tuple sequences and unnormalized IDs; no constructor validator.
    entities = ["a"]
    result = GraphQueryResult("  ", entities, "XY", provenance)
    assert result.entities is entities and result.provenance is provenance
    assert result.to_dict() == {"query_id": "  ", "entities": ["a"],
                               "relationships": ["X", "Y"], "provenance": {"nested": ["first"]}}
    projection = result.to_dict()
    projection["entities"].append("b")
    projection["provenance"]["top"] = 1
    assert entities == ["a"] and "top" not in provenance
    projection["provenance"]["nested"].append("second")
    assert provenance["nested"] == ["first", "second"]
    entities.append("c")
    assert result.to_dict()["entities"] == ["a", "c"]
    with pytest.raises(FrozenInstanceError):
        result.query_id = "changed"
    with pytest.raises(TypeError):
        hash(result)


def test_legacy_graph_query_whitespace_identity_mismatch():
    # Canonical graph accepts nonblank IDs verbatim; query strips them.
    g = graph((" a ", "b"))
    assert g.has_node(" a ") and not g.has_node("a")
    q = GraphQuery("q", "structural", [" a "])
    assert q.source_entities == ("a",)
    reject(lambda: validate_query(q, g), GraphQueryValidationError,
           "Query references semantic node(s) absent from the graph: 'a'")


@pytest.mark.parametrize("kind,sources,constraints,message", [
    ("path", [], {}, "A semantic graph query requires at least one source entity."),
    ("path", ["missing", "other", "missing"], {}, "Query references semantic node(s) absent from the graph: 'missing', 'other', 'missing'"),
    ("path", ["a", "b"], {}, "PATH queries require constraints['target_entity']."),
    ("path", ["a", "b"], {"target_entity": "missing"}, "PATH target is absent from the graph: 'missing'"),
    ("path", ["a"], {"target_entity": "   "}, "PATH queries require constraints['target_entity']."),
    ("impact", ["missing"] * 26, {}, "Query references semantic node(s) absent from the graph: " + ", ".join(["'missing'"] * 26)),
    ("impact", ["a"] * 26, {}, "IMPACT change sets are limited to 25 source entities."),
    ("impact", ["a", " a "], {"max_depth": 0}, "IMPACT change sets must not contain duplicate source entities."),
])
def test_generic_validation_precedence_and_no_publication(kind, sources, constraints, message, monkeypatch):
    g = mixed_graph()
    s = SemanticGraphAnalysisService(g)
    first = s.analyze(GraphQuery("keep", "structural", ["a"]))
    old = deepcopy(first.to_dict())
    snapshot = deepcopy(g.to_dict())
    q = GraphQuery("bad", kind, sources, constraints)
    reject(lambda: validate_query(q, g), GraphQueryValidationError, message)

    def forbidden(*args, **kwargs):
        pytest.fail("validation rejection reached traversal")
    monkeypatch.setattr(s.engine.traversal_engine, "walk", forbidden)
    reject(lambda: s.analyze(q), GraphQueryValidationError, message)
    assert len(s.memory) == 1 and s.memory.get(first.analysis_id).to_dict() == old
    assert g.to_dict() == snapshot


@pytest.mark.parametrize("kind,analyzer,constraints,message", [
    ("structural", StructuralAnalyzer, {"direction": "bad"}, "Structural analysis currently requires exactly one source entity."),
    ("dependency", DependencyAnalyzer, {"max_depth": -1}, "Dependency analysis currently requires exactly one source entity."),
    ("path", PathAnalyzer, {"target_entity": "c", "direction": "bad"}, "Path analysis currently requires exactly one source entity."),
])
def test_analyzer_cardinality_is_separate_from_generic_validation(kind, analyzer, constraints, message, monkeypatch):
    g = mixed_graph()
    q = GraphQuery("multi", kind, ["a", "b"], constraints)
    assert validate_query(q, g) is None
    s = SemanticGraphAnalysisService(g)
    def forbidden(*args, **kwargs):
        pytest.fail("cardinality rejection reached traversal")
    monkeypatch.setattr(s.engine.traversal_engine, "walk", forbidden)
    reject(lambda: s.analyze(q), ValueError, message)
    direct = analyzer(g)
    monkeypatch.setattr(direct.traversal, "walk", forbidden)
    reject(lambda: direct.analyze(q), ValueError, message)
    assert len(s.memory) == 0


@pytest.mark.parametrize("count", [1, 24, 25, 26])
def test_impact_cardinality_at_policy_boundary(count):
    nodes = tuple(f"n{i:02}" for i in range(26))
    g = graph(nodes)
    sources = tuple(reversed(nodes[:count]))
    q = GraphQuery("boundary", "impact", sources)
    service = SemanticGraphAnalysisService(g)
    direct = ImpactAnalyzer(g)
    if count == 26:
        reject(lambda: validate_query(q, g), GraphQueryValidationError,
               "IMPACT change sets are limited to 25 source entities.")
        reject(lambda: service.analyze(q), GraphQueryValidationError,
               "IMPACT change sets are limited to 25 source entities.")
        reject(lambda: direct.analyze(q), ValueError,
               "Impact change sets are limited to 25 source entities.")
        assert len(service.memory) == 0
    else:
        assert validate_query(q, g) is None
        result = service.analyze(q)
        primitive = direct.analyze(q)
        for value in (result, primitive):
            assert value.source_entities == nodes[:count]
            assert value.parameters["changed_sources"] == list(nodes[:count])
            assert value.status is AnalysisStatus.NO_MATCH
            assert value.discovered_entities == ()
            assert value.metadata["changed_source_count"] == count
            assert value.metadata["source_impact_counts"] == dict.fromkeys(nodes[:count], 0)
            assert value.metadata["cycle_analysis_status"] == "complete"
        assert len(service.memory) == 1
    assert not g.edges and tuple(n.node_id for n in g.nodes) == nodes


@pytest.mark.parametrize("sources,message", [
    ([], "Impact analysis requires at least one changed source entity."),
    (["a"] * 26, "Impact change sets are limited to 25 source entities."),
    (["a", " a "], "Impact change sets must not contain duplicate source entities."),
])
def test_direct_impact_retains_independent_policy_guard(sources, message, monkeypatch):
    direct = ImpactAnalyzer(mixed_graph())
    def forbidden(*args, **kwargs):
        pytest.fail("invalid impact set reached computation")
    monkeypatch.setattr(direct.traversal, "walk", forbidden)
    reject(lambda: direct.analyze(GraphQuery("bad", "impact", sources)), ValueError, message)


@pytest.mark.parametrize("raw_target,expected", [(None, "None"), (7, "7"), (" b ", "b")])
def test_legacy_path_coerces_target_including_none(raw_target, expected):
    g = graph(("a", "None", "7", "b"), [("a", expected, "DEPENDS_ON")])
    q = GraphQuery("target", "path", ["a"], {"target_entity": raw_target})
    assert validate_query(q, g) is None
    result = SemanticGraphAnalysisService(g).analyze(q)
    assert result.parameters["target_entity"] == expected
    assert result.discovered_entities == (expected,)
    assert result.status is AnalysisStatus.COMPLETED
    assert result.metadata["path_length"] == 1


@pytest.mark.parametrize("raw,expected,hits", [
    (None, "outgoing", ("b", "c")),
    ("", "outgoing", ("b", "c")),
    (False, "outgoing", ("b", "c")),
    ("incoming", "incoming", ("d",)),
    ("both", "both", ("b", "c", "d")),
])
def test_legacy_direction_coercion_with_graph_oracle(raw, expected, hits):
    g = mixed_graph()
    assert parse_direction(raw).value == expected
    result = run(g, "structural", {"direction": raw})
    assert result.parameters["direction"] == expected and result.discovered_entities == hits


@pytest.mark.parametrize("raw", [" outgoing ", "OUTGOING", TraversalDirection.OUTGOING, 1])
def test_legacy_direction_parser_rejects_noncanonical_truthy_inputs(raw):
    message = f"Unsupported traversal direction: {raw!r}"
    error = reject(lambda: parse_direction(raw), ValueError, message)
    assert isinstance(error.__cause__, ValueError)
    g = mixed_graph()
    s = SemanticGraphAnalysisService(g)
    reject(lambda: s.analyze(GraphQuery("bad", "structural", ["a"], {"direction": raw})),
           ValueError, message)
    assert len(s.memory) == 0
    if isinstance(raw, TraversalDirection):
        # The lower traversal interface accepts the very same enum object.
        assert GraphTraversalEngine(g).walk("a", direction=raw).visited_nodes == ("b", "c")


@pytest.mark.parametrize("raw,expected,hits", [
    (None, 1, ("b",)),
    ("unbounded", None, ("b", "c")),
    (False, 0, ()),
    (True, 1, ("b",)),
    (2.9, 2, ("b", "c")),
    (-0.9, 0, ()),
    (" 2 ", 2, ("b", "c")),
])
def test_legacy_depth_coercion_for_dependency(raw, expected, hits):
    assert parse_max_depth(raw, default=1) == expected
    result = run(mixed_graph(), "dependency", {"max_depth": raw})
    assert result.parameters["max_depth"] == expected
    assert result.discovered_entities == hits
    assert result.status is (AnalysisStatus.COMPLETED if hits else AnalysisStatus.NO_MATCH)


@pytest.mark.parametrize("raw,message", [
    (-1, "max_depth must be non-negative."),
    ("2.5", "Invalid max_depth: '2.5'"),
    (" unbounded ", "Invalid max_depth: ' unbounded '"),
    ([], "Invalid max_depth: []"),
])
def test_depth_parser_failure_no_publication(raw, message):
    reject(lambda: parse_max_depth(raw, 1), ValueError, message)
    s = SemanticGraphAnalysisService(mixed_graph())
    reject(lambda: s.analyze(GraphQuery("bad", "dependency", ["a"], {"max_depth": raw})),
           ValueError, message)
    assert len(s.memory) == 0


@pytest.mark.parametrize("raw,expected,hits", [
    (None, ["IMPORTS", "DEPENDS_ON"], ("b",)),
    ([], [], ()),
    (" DEPENDS_ON ", ["DEPENDS_ON"], ("b",)),
    ([" SUPPORTED_BY ", "", "SUPPORTED_BY", "DEPENDS_ON"], ["SUPPORTED_BY", "DEPENDS_ON"], ("b", "c")),
    ([None, 7, " "], ["None", "7"], ()),
    (["depends_on"], ["depends_on"], ()),
])
def test_relation_filter_normalization_and_exact_match(raw, expected, hits):
    assert parse_relation_types(raw, ("IMPORTS", "DEPENDS_ON")) == tuple(expected)
    result = run(mixed_graph(), "dependency", {"relation_types": raw})
    assert result.parameters["relation_types"] == expected
    assert result.discovered_entities == hits
    assert result.status is (AnalysisStatus.COMPLETED if hits else AnalysisStatus.NO_MATCH)


@pytest.mark.parametrize("key,message", [
    ("max_visited_nodes", "max_visited_nodes must be a positive integer or None."),
    ("max_traversal_steps", "max_steps must be a positive integer or None."),
])
@pytest.mark.parametrize("raw", [False, 0, -1, 1.5, "2"])
def test_reference_traversal_budget_type_boundary(key, message, raw):
    s = SemanticGraphAnalysisService(mixed_graph())
    reject(lambda: s.analyze(GraphQuery("bad", "dependency", ["a"], {key: raw})),
           GraphTraversalError, message)
    assert len(s.memory) == 0


@pytest.mark.parametrize("constraints,status,hits,reason", [
    ({"max_visited_nodes": 1}, AnalysisStatus.INCOMPLETE, (), "max_visited_nodes"),
    ({"max_visited_nodes": 2}, AnalysisStatus.INCOMPLETE, ("b",), "max_visited_nodes"),
    ({"max_visited_nodes": 3}, AnalysisStatus.COMPLETED, ("b", "c"), None),
    ({"max_traversal_steps": 1}, AnalysisStatus.INCOMPLETE, ("b",), "max_traversal_steps"),
    ({"max_traversal_steps": 2}, AnalysisStatus.COMPLETED, ("b", "c"), None),
    ({"max_visited_nodes": None, "max_traversal_steps": None}, AnalysisStatus.COMPLETED, ("b", "c"), None),
])
def test_resource_boundary_known_answers(constraints, status, hits, reason):
    g = graph(("a", "b", "c"), [("a", "b", "DEPENDS_ON"), ("a", "c", "DEPENDS_ON")])
    result = run(g, "dependency", constraints)
    assert result.status is status and result.discovered_entities == hits
    assert result.metadata["stop_reason"] == reason
    assert result.metadata["truncated"] is (status is AnalysisStatus.INCOMPLETE)
    assert result.metadata["visited_node_count"] == len(hits) + 1
    for key, raw in constraints.items():
        if raw is None:
            assert key not in result.parameters
        else:
            assert result.parameters[key] == raw


@pytest.mark.parametrize("constraints,message", [
    ({"max_visited_nodes": 1, "max_traversal_steps": 1, "max_depth": 0},
     "max_visited_nodes must be between source count and 2000 for a change set of 2."),
    ({"max_visited_nodes": 2001}, "max_visited_nodes must be between source count and 2000 for a change set of 2."),
    ({"max_visited_nodes": True}, "max_visited_nodes must be between source count and 2000 for a change set of 2."),
    ({"max_visited_nodes": None}, "max_visited_nodes must be between source count and 2000 for a change set of 2."),
    ({"max_traversal_steps": 1, "max_depth": 0}, "max_traversal_steps must be between source count and 10000 for a change set of 2."),
    ({"max_traversal_steps": 10001}, "max_traversal_steps must be between source count and 10000 for a change set of 2."),
    ({"max_traversal_steps": "2"}, "max_traversal_steps must be between source count and 10000 for a change set of 2."),
    ({"max_depth": False}, "max_depth must be an integer between 1 and 5."),
    ({"max_depth": 0}, "max_depth must be an integer between 1 and 5."),
    ({"max_depth": 6}, "max_depth must be an integer between 1 and 5."),
    ({"max_depth": "unbounded"}, "max_depth must be an integer between 1 and 5."),
    ({"max_depth": None}, "max_depth must be an integer between 1 and 5."),
    ({"relation_types": []}, "Impact analysis requires at least one relation type."),
])
def test_impact_policy_admission_order_and_no_publication(constraints, message, monkeypatch):
    g = graph(("a", "b"))
    q = GraphQuery("policy", "impact", ["a", "b"], constraints)
    assert validate_query(q, g) is None
    s = SemanticGraphAnalysisService(g)
    def forbidden(*args, **kwargs):
        pytest.fail("policy rejection reached traversal")
    monkeypatch.setattr(s.engine.traversal_engine, "walk", forbidden)
    reject(lambda: s.analyze(q), ValueError, message)
    assert len(s.memory) == 0


@pytest.mark.parametrize("constraints,status", [
    ({"max_visited_nodes": 2}, AnalysisStatus.INCOMPLETE),
    ({"max_visited_nodes": 2000}, AnalysisStatus.NO_MATCH),
    ({"max_traversal_steps": 2}, AnalysisStatus.NO_MATCH),
    ({"max_traversal_steps": 10000}, AnalysisStatus.NO_MATCH),
    ({"max_depth": 1}, AnalysisStatus.NO_MATCH),
    ({"max_depth": 5}, AnalysisStatus.NO_MATCH),
])
def test_impact_inclusive_policy_bounds_on_edgeless_graph(constraints, status):
    g = graph(("a", "b"))
    result = SemanticGraphAnalysisService(g).analyze(GraphQuery("policy", "impact", ["b", "a"], constraints))
    assert result.status is status and result.discovered_entities == ()
    assert result.source_entities == ("a", "b")
    assert result.metadata["cycle_analysis_status"] == "complete"
    for key, raw in constraints.items():
        assert result.parameters[key] == raw


def test_legacy_impact_depth_aggregate_identity_retains_raw_representation():
    g = graph(("a", "b", "c"), [("b", "a", "DEPENDS_ON"), ("c", "b", "DEPENDS_ON")])
    results = [run(g, "impact", {"max_depth": value}) for value in (2, "2", 2.9)]
    assert [r.parameters["max_depth"] for r in results] == [2, "2", 2.9]
    assert all(r.discovered_entities == ("b", "c") and r.status is AnalysisStatus.COMPLETED
               for r in results)
    assert all(r.observations == results[0].observations and r.evidence == results[0].evidence
               for r in results)
    assert len({r.analysis_id for r in results}) == 3


@pytest.mark.parametrize("kind,base,extra", [
    ("structural", {}, {"max_depth": -1, "max_visited_nodes": 0, "max_traversal_steps": 0}),
    ("dependency", {}, {"future_constraint": "unrecognized"}),
    ("path", {"target_entity": "b"}, {"future_constraint": "unrecognized"}),
    ("impact", {}, {"direction": "outgoing", "ownership_relation_types": [], "max_cycle_nodes": 0}),
])
def test_legacy_unconsumed_constraints_have_no_effect(kind, base, extra):
    g = mixed_graph()
    baseline = run(g, kind, base)
    amended = run(g, kind, {**base, **extra})
    assert baseline.to_dict() == amended.to_dict()
    assert GraphQuery("q", kind, ["a"], base).to_dict() != GraphQuery("q", kind, ["a"], {**base, **extra}).to_dict()


def test_legacy_json_readiness_not_enforced_on_query_or_lightweight_result():
    sentinel = object()
    g = mixed_graph()
    query = GraphQuery("q", "structural", ["a"], {"future_constraint": sentinel})
    light = GraphQueryResult("q", provenance={"value": sentinel})
    with pytest.raises(TypeError):
        json.dumps(query.to_dict(), allow_nan=False)
    with pytest.raises(TypeError):
        json.dumps(light.to_dict(), allow_nan=False)
    assert SemanticGraphAnalysisService(g).analyze(query).to_dict() == run(g, "structural").to_dict()
    # Python's default JSON encoder permits a nonstandard nonfinite token.
    bad = GraphQueryResult("q", provenance={"value": float("nan")})
    assert "NaN" in json.dumps(bad.to_dict())
    with pytest.raises(ValueError):
        json.dumps(bad.to_dict(), allow_nan=False)


def test_legacy_equivalent_filter_order_changes_identity_but_not_computation():
    g = mixed_graph()
    first = run(g, "dependency", {"relation_types": ["DEPENDS_ON", "SUPPORTED_BY"]})
    second = run(g, "dependency", {"relation_types": ["SUPPORTED_BY", "DEPENDS_ON"]})
    assert first.discovered_entities == second.discovered_entities == ("b", "c")
    assert first.observations == second.observations and first.evidence == second.evidence
    assert first.parameters["relation_types"] == list(reversed(second.parameters["relation_types"]))
    assert first.analysis_id != second.analysis_id


def test_query_nested_mutation_changes_future_computation_not_past_normalized_parameters():
    g = mixed_graph()
    service = SemanticGraphAnalysisService(g)
    relations = ["DEPENDS_ON"]
    query = GraphQuery("mutable", "dependency", ["a"], {"relation_types": relations})
    first = service.analyze(query)
    old_payload = deepcopy(first.to_dict())
    relations.append("SUPPORTED_BY")
    second = service.analyze(query)
    assert first.discovered_entities == ("b",)
    assert second.discovered_entities == ("b", "c")
    assert first.parameters["relation_types"] == ["DEPENDS_ON"]
    assert second.parameters["relation_types"] == ["DEPENDS_ON", "SUPPORTED_BY"]
    assert first.analysis_id != second.analysis_id
    assert len(service.memory) == 2 and service.memory.get(first.analysis_id).to_dict() == old_payload


def test_result_projection_mutation_preserves_published_memory_under_same_id():
    g = mixed_graph()
    s = SemanticGraphAnalysisService(g)
    q = GraphQuery("mutable-result", "dependency", ["a"], {"relation_types": ["DEPENDS_ON"]})
    first = s.analyze(q)
    original = deepcopy(first.to_dict())
    identity = first.analysis_id
    stored = s.memory.get(identity)
    assert stored is not first and stored.to_dict() == original
    projection = first.to_dict()
    projection["parameters"]["relation_types"].append("SUPPORTED_BY")
    assert first.parameters["relation_types"] == ["DEPENDS_ON"]
    assert s.memory.get(identity).to_dict() == original
    assert first.analysis_id == identity and first.discovered_entities == ("b",)
    assert s.analyze(q).to_dict() == original
    first.parameters["relation_types"].append("SUPPORTED_BY")
    reject(lambda: s.memory.record(first), ValueError,
           f"Analysis identity collision with different content: {identity}")
    assert len(s.memory) == 1 and s.memory.get(identity).to_dict() == original


def test_evidence_projection_is_detached_but_direct_provenance_remains_mutable():
    g = mixed_graph()
    s = SemanticGraphAnalysisService(g)
    q = GraphQuery("evidence", "dependency", ["a"])
    first = s.analyze(q)
    assert len(first.evidence) == 1
    evidence = first.evidence[0]
    identity = evidence.evidence_id
    exported = first.to_dict()
    exported["evidence"][0]["provenance"]["edge_metadata"]["line"] = 99
    assert evidence.provenance["edge_metadata"]["line"] == 7
    evidence.provenance["edge_metadata"]["line"] = 99
    assert evidence.evidence_id == identity
    assert s.memory.get(first.analysis_id).evidence[0].provenance["edge_metadata"]["line"] == 7
    assert s.analyze(q).evidence[0].provenance["edge_metadata"]["line"] == 7
    assert g.edges[0].metadata["line"] == 7
    reject(lambda: s.memory.record(first), ValueError,
           f"Analysis identity collision with different content: {first.analysis_id}")


# Independently calculated from literal JSON payloads using SHA-256, UTF-8,
# sorted keys, compact separators; not runtime-produced golden fixtures.
GOLDEN_CONTEXT = {
    "schema_version": "semantic_context/v1",
    "graph_schema_version": "semantic_graph/v1",
    "relationship_vocabulary_version": "open-vocabulary/v1",
    "projection_contract_version": None,
    "analysis_contract_version": "semantic_graph_analysis_contract/v2",
}
GOLDEN_CONTEXT_ID = "semantic-context:a2f883b7a6c870fe1a95ac29"
GOLDEN_GRAPH_ID = "graph:0a383f4bc66937cd839d80d818000198"
GOLDEN_EDGE_ID = "edge:f0c140a6fc0d9ba364b217d6"
GOLDEN_OBSERVATION_ID = "obs:7b93840caa8f32b655251662"
GOLDEN_ANALYSIS_ID = "analysis:c892788458c4cea9b179fb76"


def oracle_id(namespace, value, width):
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":"), allow_nan=False).encode("utf-8")
    return namespace + ":" + hashlib.sha256(encoded).hexdigest()[:width]


def test_fixed_v1_unicode_golden_bundle_and_independent_identity_preimage(tmp_path):
    edge = {"source": "a", "target": "b", "relation": "DEPENDS_ON",
            "attributes": {"weight": 1}, "metadata": {"line": 7}}
    graph_payload = {"nodes": [{"id": n, "type": "Module", "attributes": {}, "metadata": {}}
                               for n in ("a", "b")], "edges": [edge]}
    parameters = {"relation_types": ["IMPORTS", "DEPENDS_ON"], "direction": "outgoing", "max_depth": 1}
    observation_fields = {"subject_id": "a", "predicate": "DEPENDS_ON", "object_id": "b",
                          "evidence_ids": [GOLDEN_EDGE_ID], "depth": 1}
    assert oracle_id("semantic-context", GOLDEN_CONTEXT, 24) == GOLDEN_CONTEXT_ID
    assert oracle_id("graph", graph_payload, 32) == GOLDEN_GRAPH_ID
    assert oracle_id("edge", edge, 24) == GOLDEN_EDGE_ID
    assert oracle_id("obs", observation_fields, 24) == GOLDEN_OBSERVATION_ID
    identity_payload = {"analysis_type": "dependency", "query_id": "é",
                        "graph_fingerprint": GOLDEN_GRAPH_ID, "parameters": parameters,
                        "semantic_context_fingerprint": GOLDEN_CONTEXT_ID}
    assert oracle_id("analysis", identity_payload, 24) == GOLDEN_ANALYSIS_ID
    expected = {
        "schema_version": "semantic_graph_analysis/v1", "analysis_id": GOLDEN_ANALYSIS_ID,
        "query_id": "é", "analysis_type": "dependency", "status": "completed",
        "algorithm": "deterministic_breadth_first_search", "graph_fingerprint": GOLDEN_GRAPH_ID,
        "semantic_context": GOLDEN_CONTEXT, "semantic_context_fingerprint": GOLDEN_CONTEXT_ID,
        "source_entities": ["a"], "discovered_entities": ["b"],
        "observations": [{"observation_id": GOLDEN_OBSERVATION_ID, **observation_fields,
                          "metadata": {"traversed_from": "a", "traversed_to": "b"}}],
        "evidence": [{"evidence_id": GOLDEN_EDGE_ID, "subject_id": "a", "predicate": "DEPENDS_ON",
                      "object_id": "b", "verification_status": "observed", "source_kind": "semantic_edge",
                      "provenance": {"edge_attributes": {"weight": 1}, "edge_metadata": {"line": 7}}}],
        "verification_summary": {"observed": 1}, "parameters": parameters,
        "metadata": {
            "interpretation": "structural_dependency_observation", "truncated": False,
            "stop_reason": None, "examined_edges": 1, "visited_node_count": 2,
            "direct_discovery_count": 1, "transitive_discovery_count": 0, "max_observed_depth": 1,
            "computation_backend": "python_reference_traversal",
            "computation_algorithm": "deterministic_breadth_first_search",
            "backend_parity_status": "reference_implementation",
        },
    }
    g = graph(("a", "b"), [("a", "b", "DEPENDS_ON")])
    result = run(g, "dependency", query_id="é")
    assert g.to_dict() == graph_payload
    assert result.to_dict() == expected
    bundle = {"schema_version": "semantic_graph_analysis/v1", "result_count": 1, "results": [expected]}
    assert AnalysisArtifactSerializer.bundle_to_dict([result]) == bundle
    path = AnalysisArtifactSerializer.write_bundle([result], tmp_path / "out" / "result.json")
    assert "é" in path.read_text(encoding="utf-8")
    assert json.loads(path.read_text(encoding="utf-8")) == bundle
    schema = json.loads((ROOT / "docs/schemas/semantic_graph_analysis_schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(bundle)
    # Reorder the graph without altering the literal answer or identity.
    reordered = graph(("b", "a"), [("a", "b", "DEPENDS_ON")])
    assert run(reordered, "dependency", query_id="é").to_dict() == expected


@pytest.mark.parametrize("dimension", ["query_id", "relation_order", "graph", "context"])
def test_identity_positive_discrimination_controls(dimension):
    g = mixed_graph()
    constraints = {"relation_types": ["DEPENDS_ON", "SUPPORTED_BY"]}
    first = run(g, "dependency", constraints)
    other_graph, other_constraints = deepcopy(g), deepcopy(constraints)
    other_id, other_context = "q", None
    if dimension == "query_id":
        other_id = "different"
    elif dimension == "relation_order":
        other_constraints["relation_types"].reverse()
    elif dimension == "graph":
        other_graph.get_node("isolated").metadata["revision"] = 1
    else:
        other_context = SemanticContext(relationship_vocabulary_version="alternative/v1")
    second = run(other_graph, "dependency", other_constraints, query_id=other_id, context=other_context)
    assert first.analysis_id != second.analysis_id
    assert first.discovered_entities == second.discovered_entities == ("b", "c")
    assert first.evidence == second.evidence and first.observations == second.observations


def test_memory_freshness_uses_only_supplied_dimensions_and_rejects_conflict():
    g = mixed_graph()
    memory = GraphAnalysisMemory()
    old_context = SemanticContext()
    new_context = SemanticContext(relationship_vocabulary_version="other/v1")
    q = GraphQuery("fresh", "dependency", ["a"])
    old = SemanticGraphAnalysisService(g, memory=memory, semantic_context=old_context).analyze(q)
    new = SemanticGraphAnalysisService(g, memory=memory, semantic_context=new_context).analyze(q)
    assert len(memory) == 2 and old.analysis_id != new.analysis_id
    assert ((detached := memory.get(old.analysis_id, current_graph_fingerprint=new.graph_fingerprint)) is not old and detached == old)
    assert memory.get(old.analysis_id, current_semantic_context_fingerprint=new_context.fingerprint) is None
    assert memory.get(old.analysis_id, current_graph_fingerprint="other",
                      current_semantic_context_fingerprint=new_context.fingerprint) is None
    assert ((detached := memory.get(old.analysis_id, current_graph_fingerprint="other", allow_stale=True,
                      current_semantic_context_fingerprint=new_context.fingerprint)) is not old and detached == old)
    assert memory.stale_analysis_ids(new.graph_fingerprint,
                                     semantic_context_fingerprint=new_context.fingerprint) == (old.analysis_id,)
    stored = deepcopy(old.to_dict())
    conflict = replace(old, metadata={**old.metadata, "changed": True})
    reject(lambda: memory.record(conflict), ValueError,
           f"Analysis identity collision with different content: {old.analysis_id}")
    assert len(memory) == 2 and memory.get(old.analysis_id).to_dict() == stored
