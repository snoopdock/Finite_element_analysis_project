from copy import deepcopy
from dataclasses import replace

import pytest

from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis import (
    AuditWorkingMemory,
    GraphAnalysisEngine,
    GraphAnalysisMemory,
    SemanticContext,
    AnalysisStatus,
)
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType


def test_service_routes_dependency_query(software_graph):
    memory = GraphAnalysisMemory()
    service = SemanticGraphAnalysisService(software_graph, memory=memory)
    result = service.analyze(GraphQuery("q", QueryType.DEPENDENCY, ["app.py"]))

    assert result.analysis_type.value == "dependency"
    assert len(memory) == 1
    assert memory.get(result.analysis_id) == result


def test_analysis_identity_is_deterministic(software_graph):
    first = SemanticGraphAnalysisService(software_graph).analyze(
        GraphQuery("stable-query", QueryType.DEPENDENCY, ["app.py"])
    )
    second = SemanticGraphAnalysisService(software_graph).analyze(
        GraphQuery("stable-query", QueryType.DEPENDENCY, ["app.py"])
    )
    assert first.analysis_id == second.analysis_id


def test_working_memory_detects_stale_results(software_graph):
    service = SemanticGraphAnalysisService(software_graph)
    result = service.analyze(GraphQuery("q", QueryType.DEPENDENCY, ["app.py"]))

    software_graph.edges[0].metadata["line"] = 77
    new_result = SemanticGraphAnalysisService(software_graph).analyze(
        GraphQuery("q-new", QueryType.DEPENDENCY, ["app.py"])
    )

    assert result.graph_fingerprint != new_result.graph_fingerprint
    assert service.memory.get(
        result.analysis_id,
        current_graph_fingerprint=new_result.graph_fingerprint,
    ) is None
    assert service.memory.stale_analysis_ids(new_result.graph_fingerprint) == (
        result.analysis_id,
    )
    assert service.memory.get(
        result.analysis_id,
        current_graph_fingerprint=new_result.graph_fingerprint,
        allow_stale=True,
    ) == result



def test_service_defaults_to_neutral_graph_analysis_memory(software_graph):
    service = SemanticGraphAnalysisService(software_graph)

    assert type(service.memory) is GraphAnalysisMemory
    assert service.engine.memory is service.memory


def test_engine_defaults_to_neutral_graph_analysis_memory(software_graph):
    engine = GraphAnalysisEngine(software_graph)

    assert type(engine.memory) is GraphAnalysisMemory


def test_audit_working_memory_name_is_compatibility_alias():
    assert AuditWorkingMemory is GraphAnalysisMemory



def test_graph_analysis_memory_is_idempotent_and_rejects_identity_collisions(software_graph):
    service = SemanticGraphAnalysisService(software_graph)
    result = service.analyze(GraphQuery("q", QueryType.DEPENDENCY, ["app.py"]))
    memory = GraphAnalysisMemory()

    memory.record(result)
    memory.record(result)
    assert len(memory) == 1

    conflicting = replace(result, metadata={**result.metadata, "conflict": True})
    with pytest.raises(ValueError, match="Analysis identity collision"):
        memory.record(conflicting)


# AE-46 S1.20A.3 Q01–Q03: characterize the existing v1 identity and
# task-local memory boundary before deciding any identity migration.
# These tests deliberately retain legacy collision rejection as a safety
# control. They are not acceptance of semantic-intent identity completeness.
@pytest.mark.parametrize(
    ("query_type", "first_discovered"),
    [
        (QueryType.DEPENDENCY, {"service.py"}),
        (QueryType.STRUCTURAL, {"service.py", "logging.info"}),
    ],
)
def test_q01a_reused_query_id_distinct_sources_collide_without_overwrite(
    software_graph, query_type, first_discovered
):
    first_query = GraphQuery("q01-reused", query_type, ["app.py"])
    second_query = GraphQuery("q01-reused", query_type, ["service.py"])
    assert first_query.to_dict() != second_query.to_dict()
    memory = GraphAnalysisMemory()
    service = SemanticGraphAnalysisService(software_graph, memory=memory)
    first = service.analyze(first_query)
    second = SemanticGraphAnalysisService(software_graph).analyze(second_query)
    assert first.status is second.status is AnalysisStatus.COMPLETED
    assert set(first.discovered_entities) == first_discovered
    assert second.discovered_entities == ("db.py",)
    assert first.source_entities == ("app.py",)
    assert second.source_entities == ("service.py",)
    assert first.observations != second.observations
    assert first.evidence != second.evidence
    assert first.parameters == second.parameters
    assert first.graph_fingerprint == second.graph_fingerprint
    assert first.semantic_context == second.semantic_context
    # The v1 identity omits source entities for these two query types.
    assert first.analysis_id == second.analysis_id

    original = deepcopy(first.to_dict())
    with pytest.raises(ValueError, match="Analysis identity collision"):
        service.analyze(second_query)
    assert len(memory) == 1
    assert memory.get(first.analysis_id).to_dict() == original
    assert service.analyze(first_query).to_dict() == original


def test_q01b_structural_absent_and_empty_relation_filter_share_legacy_id(
    software_graph
):
    all_relations = GraphQuery("q01-filter", QueryType.STRUCTURAL, ["app.py"])
    no_relations = GraphQuery(
        "q01-filter", QueryType.STRUCTURAL, ["app.py"], {"relation_types": []}
    )
    assert all_relations.to_dict() != no_relations.to_dict()
    service = SemanticGraphAnalysisService(software_graph)
    first = service.analyze(all_relations)
    second = SemanticGraphAnalysisService(software_graph).analyze(no_relations)
    # None means no filtering; an explicit empty filter matches no edges.
    assert first.status is AnalysisStatus.COMPLETED
    assert set(first.discovered_entities) == {"service.py", "logging.info"}
    assert len(first.evidence) == 2
    assert second.status is AnalysisStatus.NO_MATCH
    assert second.discovered_entities == ()
    assert second.observations == ()
    assert second.evidence == ()
    assert first.parameters == second.parameters
    assert first.parameters["relation_types"] == []
    assert first.graph_fingerprint == second.graph_fingerprint
    assert first.semantic_context == second.semantic_context
    assert first.analysis_id == second.analysis_id
    original = deepcopy(first.to_dict())
    with pytest.raises(ValueError, match="Analysis identity collision"):
        service.analyze(no_relations)
    assert len(service.memory) == 1
    assert service.memory.get(first.analysis_id).to_dict() == original


@pytest.mark.parametrize("backend", ["networkx", "scipy"])
def test_q02_equivalent_semantic_result_distinct_execution_metadata_collides(
    software_graph, backend
):
    request = GraphQuery("q02-backend", QueryType.DEPENDENCY, ["app.py"])
    memory = GraphAnalysisMemory()
    reference = SemanticGraphAnalysisService(software_graph, memory=memory)
    first = reference.analyze(request)
    native = SemanticGraphAnalysisService(
        software_graph, traversal_backend=backend, verify_backend_parity=True
    ).analyze(request)
    assert first.status is native.status is AnalysisStatus.COMPLETED
    assert first.discovered_entities == native.discovered_entities == ("service.py",)
    assert first.observations == native.observations
    assert first.evidence == native.evidence
    assert first.analysis_id == native.analysis_id
    first_payload, native_payload = first.to_dict(), native.to_dict()
    first_metadata = first_payload.pop("metadata")
    native_metadata = native_payload.pop("metadata")
    assert first_payload == native_payload
    assert first_metadata["computation_backend"] == "python_reference_traversal"
    assert native_metadata["computation_backend"] == backend
    assert "backend_analysis_execution" not in first_metadata
    measured = native_metadata["backend_analysis_execution"]
    assert measured["walks_attempted"] == measured["walks_succeeded"] == 1
    assert measured["parity_verified_walks"] == 1
    assert measured["native_adjacency_lookups"] == 1
    assert measured["native_edge_occurrences_read"] == 2

    original = deepcopy(first.to_dict())
    shared_native = SemanticGraphAnalysisService(
        software_graph, memory=memory, traversal_backend=backend,
        verify_backend_parity=True,
    )
    with pytest.raises(ValueError, match="Analysis identity collision"):
        shared_native.analyze(request)
    assert len(memory) == 1
    assert memory.get(first.analysis_id).to_dict() == original
    assert reference.analyze(request).to_dict() == original


def test_q03_context_only_change_coexists_but_memory_freshness_is_graph_only(
    software_graph
):
    request = GraphQuery("q03-context", QueryType.DEPENDENCY, ["app.py"])
    memory = GraphAnalysisMemory()
    old_context = SemanticContext(relationship_vocabulary_version="relations/v1")
    new_context = SemanticContext(relationship_vocabulary_version="relations/v2")
    first = SemanticGraphAnalysisService(
        software_graph, memory=memory, semantic_context=old_context,
    ).analyze(request)
    second = SemanticGraphAnalysisService(
        software_graph, memory=memory, semantic_context=new_context,
    ).analyze(request)
    assert first.graph_fingerprint == second.graph_fingerprint
    assert first.source_entities == second.source_entities
    assert first.parameters == second.parameters
    assert first.discovered_entities == second.discovered_entities == ("service.py",)
    assert first.evidence == second.evidence
    assert first.semantic_context == old_context
    assert second.semantic_context == new_context
    assert first.semantic_context.fingerprint != second.semantic_context.fingerprint
    assert first.analysis_id != second.analysis_id
    assert len(memory) == 2
    # Existing memory contract checks graph content, not interpretation
    # freshness. This retrieval is NOT current-context verification.
    assert memory.stale_analysis_ids(second.graph_fingerprint) == ()
    old_entry = memory.get(
        first.analysis_id, current_graph_fingerprint=second.graph_fingerprint,
    )
    assert old_entry == first
    assert old_entry.semantic_context.fingerprint != second.semantic_context.fingerprint
    assert memory.get(second.analysis_id) == second


def test_q06_context_aware_memory_retrieval_preserves_legacy_and_historical_access(
    software_graph
):
    memory = GraphAnalysisMemory()
    request = GraphQuery("q06-context", QueryType.DEPENDENCY, ["app.py"])
    context_a = SemanticContext(relationship_vocabulary_version="relations/v1")
    context_b = SemanticContext(relationship_vocabulary_version="relations/v2")
    first = SemanticGraphAnalysisService(
        software_graph, memory=memory, semantic_context=context_a,
    ).analyze(request)
    second = SemanticGraphAnalysisService(
        software_graph, memory=memory, semantic_context=context_b,
    ).analyze(request)
    graph_id = second.graph_fingerprint
    assert first.graph_fingerprint == graph_id
    assert first.analysis_id != second.analysis_id
    originals = {r.analysis_id: deepcopy(r.to_dict()) for r in (first, second)}

    # Graph-only freshness remains the original documented contract.
    assert memory.get(first.analysis_id, current_graph_fingerprint=graph_id) == first
    assert memory.stale_analysis_ids(graph_id) == ()
    # Explicit interpretation freshness, independent of topology.
    assert memory.get(
        first.analysis_id, current_semantic_context_fingerprint=context_b.fingerprint,
    ) is None
    assert memory.get(
        first.analysis_id, current_graph_fingerprint=graph_id,
        current_semantic_context_fingerprint=context_b.fingerprint,
    ) is None
    assert memory.get(
        second.analysis_id, current_graph_fingerprint=graph_id,
        current_semantic_context_fingerprint=context_b.fingerprint,
    ) == second
    assert memory.stale_analysis_ids(
        graph_id, semantic_context_fingerprint=context_b.fingerprint,
    ) == (first.analysis_id,)
    assert memory.stale_analysis_ids(
        graph_id, semantic_context_fingerprint=context_a.fingerprint,
    ) == (second.analysis_id,)
    # Explicit historical access does not mutate or remove the stale entry.
    assert memory.get(
        first.analysis_id, current_graph_fingerprint=graph_id,
        current_semantic_context_fingerprint=context_b.fingerprint, allow_stale=True,
    ) == first
    assert memory.get(
        "analysis:unknown", current_semantic_context_fingerprint=context_b.fingerprint,
        allow_stale=True,
    ) is None
    assert len(memory) == 2
    assert {key: memory.get(key).to_dict() for key in originals} == originals


def test_q06_graph_and_context_freshness_are_independent(software_graph):
    memory = GraphAnalysisMemory()
    request = GraphQuery("q06-graph", QueryType.DEPENDENCY, ["app.py"])
    old_context = SemanticContext(relationship_vocabulary_version="relations/v1")
    new_context = SemanticContext(relationship_vocabulary_version="relations/v2")
    first = SemanticGraphAnalysisService(
        software_graph, memory=memory, semantic_context=old_context,
    ).analyze(request)
    software_graph.edges[0].metadata["line"] = 77
    second = SemanticGraphAnalysisService(
        software_graph, memory=memory, semantic_context=old_context,
    ).analyze(request)
    third = SemanticGraphAnalysisService(
        software_graph, memory=memory, semantic_context=new_context,
    ).analyze(request)
    assert first.graph_fingerprint != second.graph_fingerprint == third.graph_fingerprint
    assert first.semantic_context == second.semantic_context != third.semantic_context
    assert len({first.analysis_id, second.analysis_id, third.analysis_id}) == 3
    graph_id = third.graph_fingerprint
    context_id = new_context.fingerprint
    assert memory.stale_analysis_ids(graph_id) == (first.analysis_id,)
    assert memory.stale_analysis_ids(
        graph_id, semantic_context_fingerprint=context_id,
    ) == tuple(sorted((first.analysis_id, second.analysis_id)))
    for stale in (first, second):
        assert memory.get(
            stale.analysis_id, current_graph_fingerprint=graph_id,
            current_semantic_context_fingerprint=context_id,
        ) is None
        assert memory.get(
            stale.analysis_id, current_graph_fingerprint=graph_id,
            current_semantic_context_fingerprint=context_id, allow_stale=True,
        ) == stale
    assert memory.get(
        third.analysis_id, current_graph_fingerprint=graph_id,
        current_semantic_context_fingerprint=context_id,
    ) == third
    # Context-only freshness must not imply graph freshness.
    assert memory.get(
        first.analysis_id, current_semantic_context_fingerprint=old_context.fingerprint,
    ) == first
    assert len(memory) == 3
