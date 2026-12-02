"""F2b.1: fixed normative oracles and three-way specification conformance.

This is not a full characterization, a replay qualification or a v2 migration.
Expected vocabularies and keys are intentionally independent of YAML, schema,
and production enums. No production code is changed by this intervention.
"""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
import json
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator

from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from graph_engine.contracts.traversal import TraversalDirection
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph as LegacyGraph
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.analysis.dependency import DependencyAnalyzer
from audit_engine.semantic_audit.graph.analysis.impact import ImpactAnalyzer
from audit_engine.semantic_audit.graph.analysis.models import (
    AnalysisType, AnalysisStatus, VerificationStatus,
)
from audit_engine.semantic_audit.graph.analysis.serialization import AnalysisArtifactSerializer
from audit_engine.semantic_audit.graph.queries import (
    GraphQuery, GraphQueryResult, GraphQueryValidationError, QueryType, validate_query,
)

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "specs/contracts/semantic_graph_analysis_contract.yaml"
SCHEMA = ROOT / "docs/schemas/semantic_graph_analysis_schema.json"

QUERY_TYPES = {"structural", "dependency", "path", "impact"}
ANALYSIS_TYPES = QUERY_TYPES | {"traversal", "centrality"}
STATUSES = {"completed", "no_match", "incomplete"}
EVIDENCE_STATES = {"proposed", "observed", "corroborated", "validated",
                   "rejected", "inconclusive", "stale"}
QUERY_KEYS = {"query_id", "query_type", "source_entities", "constraints"}
QUERY_RESULT_KEYS = {"query_id", "entities", "relationships", "provenance"}
BUNDLE_KEYS = {"schema_version", "result_count", "results"}
RESULT_KEYS = {
    "schema_version", "analysis_id", "query_id", "analysis_type", "status",
    "algorithm", "graph_fingerprint", "semantic_context", "semantic_context_fingerprint",
    "source_entities", "discovered_entities", "observations", "evidence",
    "verification_summary", "parameters", "metadata",
}
CONTEXT_KEYS = {
    "schema_version", "graph_schema_version", "relationship_vocabulary_version",
    "projection_contract_version", "analysis_contract_version",
}
OBSERVATION_KEYS = {"observation_id", "subject_id", "predicate", "object_id",
                    "evidence_ids", "depth", "metadata"}
EVIDENCE_KEYS = {"evidence_id", "subject_id", "predicate", "object_id",
                 "verification_status", "source_kind", "provenance"}
WIRE = "semantic_graph_analysis/v1"
INTERPRETATION = "semantic_graph_analysis_contract/v2"


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate YAML mapping keys instead of silently overriding them."""


def unique_mapping(loader, node):
    result = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if key in result:
            raise ValueError(f"duplicate specification key: {key!r}")
        result[key] = loader.construct_object(value_node)
    return result


UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, unique_mapping
)


def unique_json_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate schema key: {key!r}")
        result[key] = value
    return result


@pytest.fixture
def contract():
    return yaml.load(SPEC.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)


@pytest.fixture
def schema():
    return json.loads(SCHEMA.read_text(encoding="utf-8"), object_pairs_hook=unique_json_pairs)


def exact_list(values, expected):
    assert isinstance(values, list)
    assert len(values) == len(expected) and set(values) == expected


def assert_contract_surface(c, s):
    """Check independent expectations, not merely equality between documents."""
    assert c["version"] == 2 and c["documentation_revision"] == 1
    assert c["revision_record"]["interpretation_identifier"] == INTERPRETATION
    assert c["source_of_truth"]["graph"] == (
        "audit_engine.semantic_audit.core.semantic_graph.SemanticGraph"
    )
    assert c["source_of_truth"]["canonical_definition"] == (
        "graph_engine.model.semantic_graph.SemanticGraph"
    )
    assert c["semantic_context"]["schema_version"] == "semantic_context/v1"
    exact_list(c["semantic_context"]["required_fields"], {
        "graph_schema_version", "relationship_vocabulary_version", "analysis_contract_version",
    })
    exact_list(c["semantic_context"]["optional_fields"], {"projection_contract_version"})
    exact_list(c["semantic_context"]["serialized_required_fields"], CONTEXT_KEYS)
    exact_list(c["semantic_context"]["nullable_serialized_fields"], {"projection_contract_version"})
    q = c["query_contract"]
    exact_list(q["supported_types"], QUERY_TYPES)
    exact_list(q["required_fields"], QUERY_KEYS - {"constraints"})
    exact_list(q["serialized_required_fields"], QUERY_KEYS)
    assert q["constructor_defaults"] == {"source_entities": [], "constraints": {}}
    assert q["validation"]["generic_order"] == [
        "nonempty_sources", "all_sources_exist", "impact_count_then_uniqueness",
        "path_nonempty_target_then_target_exists",
    ]
    assert q["validation"]["path_target_constraint"] == "target_entity"
    assert q["validation"]["source_cardinality"] == {
        "structural": {"minimum": 1, "maximum": 1},
        "dependency": {"minimum": 1, "maximum": 1},
        "path": {"minimum": 1, "maximum": 1},
        "impact": {"minimum": 1, "maximum": 25, "unique": True},
    }
    qr = c["query_result_contract"]
    exact_list(qr["serialized_required_fields"], QUERY_RESULT_KEYS)
    assert qr["defaults"] == {"entities": [], "relationships": [], "provenance": {}}
    assert qr["interchangeable_with_analysis_result"] is False
    a = c["analysis_result_contract"]
    assert a["schema_version"] == WIRE
    assert a["schema_path"] == "docs/schemas/semantic_graph_analysis_schema.json"
    exact_list(a["supported_types"], ANALYSIS_TYPES)
    exact_list(a["statuses"], STATUSES)
    exact_list(a["required_fields"], RESULT_KEYS)
    exact_list(a["bundle_required_fields"], BUNDLE_KEYS)
    exact_list(a["observation_required_fields"], OBSERVATION_KEYS)
    exact_list(c["provenance"]["minimum_evidence_fields"], EVIDENCE_KEYS)
    exact_list(c["verification_boundary"]["statuses"], EVIDENCE_STATES)
    assert c["verification_boundary"]["current_graph_analysis_default"] == "observed"
    identity = a["identity"]
    exact_list(identity["engine_inputs"], {
        "analysis_type", "query_id", "graph_fingerprint", "parameters",
        "semantic_context_fingerprint",
    })
    assert identity["intent_injectivity_guaranteed"] is False
    assert identity["conflicting_memory_publication"] == "reject"
    assert set(c["primitive_analysis"]) == QUERY_TYPES
    p = c["primitive_analysis"]
    assert {k: (v["default_direction"], v["default_depth"], v["default_relationships"])
            for k, v in p.items()} == {
        "structural": ("outgoing", 1, None),
        "dependency": ("outgoing", 1, ["IMPORTS", "DEPENDS_ON"]),
        "path": ("outgoing", 10, None),
        "impact": ("incoming", 3, ["IMPORTS", "DEPENDS_ON", "CALLS", "INVOKES", "TESTS"]),
    }
    assert p["path"]["required_constraints"] == ["target_entity"]
    assert p["structural"]["recognized_constraints"] == ["direction", "relation_types"]
    assert p["dependency"]["recognized_constraints"] == [
        "direction", "relation_types", "max_depth", "max_visited_nodes", "max_traversal_steps"]
    assert p["path"]["recognized_constraints"] == [
        "target_entity", "direction", "relation_types", "max_depth",
        "max_visited_nodes", "max_traversal_steps"]
    i = p["impact"]
    assert i["recognized_constraints"] == [
        "relation_types", "max_depth", "max_visited_nodes", "max_traversal_steps"]
    assert i["ownership"] == "audit_policy"
    assert i["source_limit"] == 25 and i["additional_tool_selectors_limit"] == 24
    assert i["depth_range"] == [1, 5]
    assert i["ownership_relationships"] == ["IMPLEMENTS", "IMPLEMENTED_BY", "DEFINES", "MEMBER_OF"]
    assert i["cycle_relationships"] == ["IMPORTS", "DEPENDS_ON"]
    assert i["resource_policy"] == {
        "max_visited_nodes": {"default": 500, "minimum": "source_count", "maximum": 2000},
        "max_traversal_steps": {"default": 3000, "minimum": "source_count", "maximum": 10000},
        "max_cycle_nodes": 2000, "max_cycle_scan_edges": 50000,
        "allocation": "sorted_sources_integer_division_with_remainder",
    }
    assert i["empty_relation_filter"] == "rejected"
    assert i["deferred_policy_review"] == "OI-08"
    exact_list(c["shared_filter_semantics"]["directions"], {"outgoing", "incoming", "both"})
    assert c["shared_filter_semantics"]["explicit_empty"] == "match_no_edges_except_impact_rejects"
    exact_list(c["replay_boundary"]["query_reconstruction_supported_types"],
               {"structural", "dependency", "path"})
    exact_list(c["replay_boundary"]["query_reconstruction_rejected_types"],
               {"traversal", "centrality", "impact"})
    assert c["replay_boundary"]["reconstruction_is_lossless"] == "not_established"

    Draft202012Validator.check_schema(s)
    for obj, keys in [(s, BUNDLE_KEYS)] + [
        (s["$defs"][name], keys) for name, keys in (
            ("result", RESULT_KEYS), ("semantic_context", CONTEXT_KEYS),
            ("observation", OBSERVATION_KEYS), ("evidence", EVIDENCE_KEYS),
        )
    ]:
        exact_list(obj["required"], keys)
        assert set(obj["properties"]) == keys
        assert obj["additionalProperties"] is False
    result = s["$defs"]["result"]["properties"]
    assert s["properties"]["schema_version"]["const"] == WIRE
    assert result["schema_version"]["const"] == WIRE
    exact_list(result["analysis_type"]["enum"], ANALYSIS_TYPES)
    exact_list(result["status"]["enum"], STATUSES)
    exact_list(s["$defs"]["evidence"]["properties"]["verification_status"]["enum"],
               EVIDENCE_STATES)
    context = s["$defs"]["semantic_context"]["properties"]
    assert context["schema_version"]["const"] == "semantic_context/v1"
    exact_list(context["projection_contract_version"]["type"], {"string", "null"})


def test_f2b1_fixed_contract_and_schema_oracles(contract, schema):
    assert_contract_surface(contract, schema)
    assert LegacyGraph is SemanticGraph
    assert {e.value for e in QueryType} == QUERY_TYPES
    assert {e.value for e in AnalysisType} == ANALYSIS_TYPES
    assert {e.value for e in AnalysisStatus} == STATUSES
    assert {e.value for e in VerificationStatus} == EVIDENCE_STATES
    assert {e.value for e in TraversalDirection} == {"outgoing", "incoming", "both"}
    assert DependencyAnalyzer.DEFAULT_RELATION_TYPES == ("IMPORTS", "DEPENDS_ON")
    assert ImpactAnalyzer.DEFAULT_IMPACT_RELATIONS == ("IMPORTS", "DEPENDS_ON", "CALLS", "INVOKES", "TESTS")
    assert ImpactAnalyzer.OWNERSHIP_RELATIONS == ("IMPLEMENTS", "IMPLEMENTED_BY", "DEFINES", "MEMBER_OF")
    assert ImpactAnalyzer.CYCLE_RELATIONS == ("IMPORTS", "DEPENDS_ON")
    assert ImpactAnalyzer.MAX_CHANGE_SOURCES == 25
    assert ImpactAnalyzer.MAX_CYCLE_NODES == 2000
    assert ImpactAnalyzer.MAX_CYCLE_SCAN_EDGES == 50000


@pytest.mark.parametrize("defect", [
    "missing_impact", "duplicate_query_type", "missing_metadata",
    "matching_schema_and_spec_drift", "wire_version", "context_nullability",
    "promoted_evidence", "cap_change", "replay_overclaim",
])
def test_f2b1_contract_oracle_rejects_mutations(contract, schema, defect):
    c, s = deepcopy(contract), deepcopy(schema)
    if defect == "missing_impact":
        c["query_contract"]["supported_types"].remove("impact")
    elif defect == "duplicate_query_type":
        c["query_contract"]["supported_types"].append("impact")
    elif defect == "missing_metadata":
        c["analysis_result_contract"]["required_fields"].remove("metadata")
    elif defect == "matching_schema_and_spec_drift":
        c["analysis_result_contract"]["required_fields"].remove("metadata")
        s["$defs"]["result"]["required"].remove("metadata")
        del s["$defs"]["result"]["properties"]["metadata"]
    elif defect == "wire_version":
        c["analysis_result_contract"]["schema_version"] = "semantic_graph_analysis/v2"
    elif defect == "context_nullability":
        s["$defs"]["semantic_context"]["properties"]["projection_contract_version"]["type"] = "string"
    elif defect == "promoted_evidence":
        c["verification_boundary"]["current_graph_analysis_default"] = "validated"
    elif defect == "cap_change":
        c["primitive_analysis"]["impact"]["source_limit"] = 26
    elif defect == "replay_overclaim":
        c["replay_boundary"]["query_reconstruction_supported_types"].append("impact")
    with pytest.raises(AssertionError):
        assert_contract_surface(c, s)


def test_f2b1_duplicate_document_keys_rejected():
    with pytest.raises(ValueError, match="duplicate specification key"):
        yaml.load("version: 2\nversion: 3\n", Loader=UniqueKeyLoader)
    with pytest.raises(ValueError, match="duplicate schema key"):
        json.loads('{"version": 2, "version": 3}', object_pairs_hook=unique_json_pairs)


@pytest.fixture
def sample_graph():
    # Hand-specified known answers: a imports b, a supports c, d depends on a.
    g = SemanticGraph()
    for node in ("a", "b", "c", "d", "isolated"):
        g.add_node(SemanticNode(node, "Module"))
    for source, target, relation in (
        ("a", "b", "IMPORTS"), ("a", "c", "SUPPORTED_BY"), ("d", "a", "DEPENDS_ON"),
    ):
        g.add_edge(SemanticEdge(source, target, relation, {"weight": 1}, {"line": 7}))
    return g


def test_f2b1_query_and_context_projection():
    assert GraphQuery(" q ", "dependency", [" a ", "", "b", "a"], {"depth": 2}).to_dict() == {
        "query_id": "q", "query_type": "dependency",
        "source_entities": ["a", "b", "a"], "constraints": {"depth": 2},
    }
    assert GraphQuery("q", "structural").to_dict() == {
        "query_id": "q", "query_type": "structural", "source_entities": [], "constraints": {},
    }
    assert GraphQueryResult("q").to_dict() == {
        "query_id": "q", "entities": [], "relationships": [], "provenance": {},
    }
    assert GraphQueryResult("q", ("a",), ("R",), {"origin": "fixture"}).to_dict() == {
        "query_id": "q", "entities": ["a"], "relationships": ["R"],
        "provenance": {"origin": "fixture"},
    }
    assert SemanticContext().to_dict() == {
        "schema_version": "semantic_context/v1",
        "graph_schema_version": "semantic_graph/v1",
        "relationship_vocabulary_version": "open-vocabulary/v1",
        "projection_contract_version": None,
        "analysis_contract_version": INTERPRETATION,
    }


@pytest.mark.parametrize("kind,constraints,discovered,triples,depth,direction,relations", [
    ("structural", {}, ("b", "c"),
     {("a", "IMPORTS", "b"), ("a", "SUPPORTED_BY", "c")}, 1, "outgoing", []),
    ("dependency", {}, ("b",), {("a", "IMPORTS", "b")}, 1, "outgoing",
     ["IMPORTS", "DEPENDS_ON"]),
    ("path", {"target_entity": "c"}, ("c",), {("a", "SUPPORTED_BY", "c")},
     10, "outgoing", []),
    ("impact", {}, ("d",), {("d", "DEPENDS_ON", "a")}, 3, "incoming",
     ["IMPORTS", "DEPENDS_ON", "CALLS", "INVOKES", "TESTS"]),
])
def test_f2b1_runtime_known_answers_and_wire_schema(
    sample_graph, schema, kind, constraints, discovered, triples, depth, direction, relations,
):
    before = deepcopy(sample_graph.to_dict())
    service = SemanticGraphAnalysisService(sample_graph, traversal_backend="reference")
    result = service.analyze(GraphQuery("known-" + kind, kind, ["a"], constraints))
    payload = result.to_dict()
    assert set(payload) == RESULT_KEYS
    assert payload["schema_version"] == WIRE
    assert payload["analysis_type"] == kind and payload["status"] == "completed"
    assert payload["source_entities"] == ["a"]
    assert tuple(payload["discovered_entities"]) == discovered
    assert payload["parameters"]["direction"] == direction
    assert payload["parameters"]["max_depth"] == depth
    assert payload["parameters"]["relation_types"] == relations
    assert set(payload["semantic_context"]) == CONTEXT_KEYS
    assert payload["semantic_context"]["analysis_contract_version"] == INTERPRETATION
    assert payload["semantic_context"]["projection_contract_version"] is None
    assert payload["semantic_context_fingerprint"] == result.semantic_context.fingerprint
    assert {(e["subject_id"], e["predicate"], e["object_id"]) for e in payload["evidence"]} == triples
    assert len(payload["evidence"]) == len(triples)
    assert all(e["verification_status"] == "observed" for e in payload["evidence"])
    assert all(e["provenance"] == {
        "edge_attributes": {"weight": 1}, "edge_metadata": {"line": 7},
    } for e in payload["evidence"])
    ids = {e["evidence_id"] for e in payload["evidence"]}
    assert {(o["subject_id"], o["predicate"], o["object_id"]) for o in payload["observations"]} == triples
    assert all(o["evidence_ids"] and set(o["evidence_ids"]) <= ids for o in payload["observations"])
    assert payload["verification_summary"] == dict(Counter({"observed": len(triples)}))
    if kind == "impact":
        assert payload["parameters"]["max_visited_nodes"] == 500
        assert payload["parameters"]["max_traversal_steps"] == 3000
        assert payload["metadata"]["impact_candidates"][0]["affected_by"] == ["a"]
        assert payload["metadata"]["dependency_cycles"] == []
    bundle = AnalysisArtifactSerializer.bundle_to_dict([result])
    assert set(bundle) == BUNDLE_KEYS and bundle["result_count"] == 1
    assert bundle["results"] == [payload] and bundle["schema_version"] == WIRE
    Draft202012Validator(schema).validate(json.loads(json.dumps(bundle)))
    assert sample_graph.to_dict() == before
    assert len(service.memory) == 1 and service.memory.get(result.analysis_id) == result


@pytest.mark.parametrize("defect", [
    "missing_metadata", "missing_schema_version", "unknown_field", "wrong_version",
    "missing_nullable_context_key", "invalid_evidence_status", "invalid_analysis_type",
])
def test_f2b1_wire_schema_negative_controls(sample_graph, schema, defect):
    result = SemanticGraphAnalysisService(sample_graph).analyze(
        GraphQuery("schema-negative", "dependency", ["a"])
    )
    bundle = AnalysisArtifactSerializer.bundle_to_dict([result])
    validator = Draft202012Validator(schema)
    validator.validate(bundle)
    row = bundle["results"][0]
    if defect == "missing_metadata":
        del row["metadata"]
    elif defect == "missing_schema_version":
        del row["schema_version"]
    elif defect == "unknown_field":
        row["unexpected"] = True
    elif defect == "wrong_version":
        row["schema_version"] = "semantic_graph_analysis/v2"
    elif defect == "missing_nullable_context_key":
        del row["semantic_context"]["projection_contract_version"]
    elif defect == "invalid_evidence_status":
        row["evidence"][0]["verification_status"] = "proved"
    elif defect == "invalid_analysis_type":
        row["analysis_type"] = "unsupported"
    assert not validator.is_valid(bundle)


def test_f2b1_policy_and_filter_boundary(sample_graph):
    service = SemanticGraphAnalysisService(sample_graph)
    explicit = service.analyze(GraphQuery(
        "scientific-filter", "dependency", ["a"], {"relation_types": ["SUPPORTED_BY"]}
    ))
    assert explicit.discovered_entities == ("c",)
    empty = service.analyze(GraphQuery("empty-filter", "structural", ["a"], {"relation_types": []}))
    assert empty.status is AnalysisStatus.NO_MATCH and empty.discovered_entities == ()
    with pytest.raises(ValueError, match="Impact analysis requires at least one relation type"):
        service.analyze(GraphQuery("empty-impact", "impact", ["a"], {"relation_types": []}))
    with pytest.raises(GraphQueryValidationError, match="duplicate source entities"):
        validate_query(GraphQuery("duplicate", "impact", ["a", "a"]), sample_graph)
    assert len(service.memory) == 2
