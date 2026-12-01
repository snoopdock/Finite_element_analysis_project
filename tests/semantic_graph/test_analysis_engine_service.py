from dataclasses import replace

import pytest

from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis import (
    AuditWorkingMemory,
    GraphAnalysisEngine,
    GraphAnalysisMemory,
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
