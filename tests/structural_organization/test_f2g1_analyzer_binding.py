"""F2g.1 source-bound characterization; no proposed analyzer factory yet."""
from dataclasses import replace
import importlib
from unittest.mock import patch

import pytest

import f2f3_legacy_probe as old

engine_module = old.ENGINE
service_module = importlib.import_module("audit_engine.semantic_audit.graph.service")


def graph():
    return old.MODEL.SemanticGraph(
        nodes=[old.MODEL.SemanticNode(n, "T") for n in "abc"],
        edges=[old.MODEL.SemanticEdge("a", "b", "IMPORTS"),
               old.MODEL.SemanticEdge("b", "c", "IMPORTS")])


def query(kind="structural", source="a", name="binding", **constraints):
    return old.QUERIES.GraphQuery(name, kind, [source], constraints)


def test_constructor_owned_graph_shared_traversal_and_service_memory():
    g = graph()
    service = service_module.SemanticGraphAnalysisService(g)
    engine = service.engine
    assert engine.graph is engine.traversal_engine.graph
    assert engine.graph is not g
    assert engine.graph.to_dict() == g.to_dict()
    assert engine.memory is service.memory
    expected = {"structural": "StructuralAnalyzer", "dependency": "DependencyAnalyzer",
                "path": "PathAnalyzer", "impact": "ImpactAnalyzer"}
    assert {k.value: type(v).__name__ for k,v in engine._analyzers.items()} == expected
    for analyzer in engine._analyzers.values():
        assert analyzer.graph is engine.graph
        assert analyzer.traversal is engine.traversal_engine
    first = engine._analyzers.copy()
    result = service.analyze(query())
    assert result.discovered_entities == ("b",)
    assert ((detached := service.memory.get(result.analysis_id)) is not result and detached == result)
    assert all(engine._analyzers[k] is v for k,v in first.items())


def test_absent_route_and_invalid_query_fail_without_human_input():
    engine = engine_module.GraphAnalysisEngine(graph())
    route = old.QUERIES.QueryType.STRUCTURAL
    engine._analyzers.pop(route)
    # Scope: input() at these synchronous machine-only paths, not all I/O.
    with patch("builtins.input", side_effect=AssertionError("interactive prompt")), \
         patch.object(engine.traversal_engine, "walk", side_effect=AssertionError("unexpected walk")):
        with pytest.raises(engine_module.UnsupportedGraphQueryError, match="No G3 analyzer"):
            engine.execute(query())
        with pytest.raises(old.QUERIES.GraphQueryValidationError):
            engine.execute(query(source="missing"))
    assert len(engine.memory) == 0


def test_actual_analyzer_exception_stops_publication():
    engine = engine_module.GraphAnalysisEngine(graph())
    analyzer = engine._analyzers[old.QUERIES.QueryType.STRUCTURAL]
    with patch.object(analyzer, "analyze", side_effect=RuntimeError("fixture failure")) as call:
        with pytest.raises(RuntimeError, match="^fixture failure$"):
            engine.execute(query())
    call.assert_called_once()
    assert len(engine.memory) == 0
    assert engine.execute(query()).discovered_entities == ("b",)


def test_foreign_graph_result_injection_characterizes_current_gap():
    engine = engine_module.GraphAnalysisEngine(graph())
    foreign_graph = graph()
    foreign_graph.edges[0].attributes["other"] = 1
    request = query()
    foreign = engine_module.GraphAnalysisEngine(foreign_graph).execute(request)
    assert foreign.graph_fingerprint != old.IDENTITY.graph_fingerprint(engine.graph)
    analyzer = engine._analyzers[request.query_type]
    # Internal fault injection only; not a claim of public/external access.
    with patch.object(analyzer, "analyze", return_value=foreign):
        published = engine.execute(request)
    assert published.graph_fingerprint == foreign.graph_fingerprint
    assert ((detached := engine.memory.get(published.analysis_id)) is not published and detached == published)
    assert published.evidence == foreign.evidence


def test_foreign_query_identity_injection_characterizes_current_gap():
    engine = engine_module.GraphAnalysisEngine(graph())
    request = query()
    foreign = engine_module.GraphAnalysisEngine(graph()).execute(
        query(source="b", name="other-query"))
    analyzer = engine._analyzers[request.query_type]
    with patch.object(analyzer, "analyze", return_value=foreign):
        result = engine.execute(request)
    assert result.query_id == "other-query" and result.source_entities == ("b",)
    assert result.discovered_entities == ("c",)
    assert ((detached := engine.memory.get(result.analysis_id)) is not result and detached == result)


def test_context_change_during_analysis_characterizes_current_binding():
    first = old.CONTEXT.SemanticContext(relationship_vocabulary_version="relations/v1")
    second = old.CONTEXT.SemanticContext(relationship_vocabulary_version="relations/v2")
    engine = engine_module.GraphAnalysisEngine(graph(), semantic_context=first)
    request = query()
    analyzer = engine._analyzers[request.query_type]
    real = analyzer.analyze

    def change(q):
        result = real(q)
        engine.semantic_context = second
        return result

    with patch.object(analyzer, "analyze", side_effect=change):
        result = engine.execute(request)
    assert result.semantic_context is second
    assert ((detached := engine.memory.get(result.analysis_id)) is not result and detached == result)
    assert result.analysis_id != engine_module.GraphAnalysisEngine(
        graph(), semantic_context=first).execute(request).analysis_id


def test_graph_mutation_during_analysis_is_refused_before_publish():
    engine = engine_module.GraphAnalysisEngine(graph())
    request = query()
    analyzer = engine._analyzers[request.query_type]
    real = analyzer.analyze

    def change(q):
        result = real(q)
        engine.graph.edges[0].attributes["unexpected"] = True
        return result

    with patch.object(analyzer, "analyze", side_effect=change):
        with pytest.raises(RuntimeError, match="^canonical_snapshot_changed:after_analysis$"):
            engine.execute(request)
    assert len(engine.memory) == 0


def test_counter_scope_change_refused_before_publish():
    engine = engine_module.GraphAnalysisEngine(graph())
    with patch.object(engine.traversal_engine, "native_execution_counter_snapshot",
                      side_effect=[None, {"queries_attempted": 1}]):
        with pytest.raises(RuntimeError, match="^native_execution_counter_scope_changed$"):
            engine.execute(query())
    assert len(engine.memory) == 0
