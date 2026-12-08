"""R4.2a: synchronous ownership, failure cleanup, and unchanged capture admission.

Injected faults establish control-flow behavior, not native runtime resource
removal. Actual graph-tool/SNAP installation qualification is a separate gate.
"""
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import engine as orchestration
from audit_engine.semantic_audit.graph.backend import adapter_traversal as native
from audit_engine.semantic_audit.graph.backend.backend_pipeline import BackendPipeline
from audit_engine.semantic_audit.graph.queries import GraphQuery


def graph():
    return SemanticGraph(nodes=[SemanticNode("a", "Module")], edges=[])


def emit(record, label, value):
    import json
    record("oi09_r4_2a_" + label, json.dumps(value, sort_keys=True))


@pytest.mark.parametrize("stage", ["loss_report", "result_construction"])
def test_pipeline_closes_after_acquisition(stage, record_testsuite_property):
    error = RuntimeError(stage)
    adapter = Mock()
    adapter.loss_report.return_value = {"lossless": True}
    selector = Mock()
    selector.select.return_value = "snap"
    factory = Mock()
    factory.create.return_value = adapter
    pipe = BackendPipeline(selector, factory)
    if stage == "loss_report":
        adapter.loss_report.side_effect = error
        fault = patch("audit_engine.semantic_audit.graph.backend.backend_pipeline.BackendExecutionResult")
    else:
        fault = patch("audit_engine.semantic_audit.graph.backend.backend_pipeline.BackendExecutionResult",
                      side_effect=error)
    with fault:
        with pytest.raises(RuntimeError) as caught:
            pipe.execute({}, SimpleNamespace(task_type="test"), preferred_backend="snap")
    assert caught.value is error
    adapter.close.assert_called_once_with()
    factory.create.assert_called_once()
    emit(record_testsuite_property, stage, {"close_calls": 1, "exception_identity": True})


@pytest.mark.parametrize("stage", ["export", "projection_audit"])
def test_native_traversal_constructor_closes_after_acquisition(stage, record_testsuite_property):
    error = RuntimeError(stage)
    adapter = Mock()
    adapter.export.return_value = object()
    adapter.is_isolated_worker = True
    registry = Mock()
    registry.get.return_value = {"capabilities": {"available": True, "semantic_traversal": True}}
    if stage == "export":
        adapter.export.side_effect = error
    with patch.object(native, "create_default_registry", return_value=registry), \
         patch.object(native.BackendPipeline, "execute", return_value=SimpleNamespace(output=adapter)), \
         patch.object(native.NativeAdapterGraphTraversalEngine, "_build_adjacency",
                      side_effect=error) as audit:
        with pytest.raises(RuntimeError) as caught:
            native.NativeAdapterGraphTraversalEngine(graph(), "snap")
    assert caught.value is error
    adapter.close.assert_called_once_with()
    assert audit.call_count == int(stage == "projection_audit")
    emit(record_testsuite_property, stage, {"close_calls": 1, "exception_identity": True})


def test_engine_constructor_closes_after_traversal_acquisition(record_testsuite_property):
    error = RuntimeError("analyzer")
    traversal = Mock()
    traversal.graph = graph()
    with patch.object(orchestration, "_create_traversal_engine", return_value=traversal), \
         patch.object(orchestration, "StructuralAnalyzer", side_effect=error):
        with pytest.raises(RuntimeError) as caught:
            orchestration.GraphAnalysisEngine(graph(), traversal_backend="snap")
    assert caught.value is error
    traversal.close.assert_called_once_with()
    emit(record_testsuite_property, "engine_constructor", {"close_calls": 1, "exception_identity": True})


@pytest.mark.parametrize("stage", ["success", "execution", "postcondition", "cleanup"])
def test_private_capture_owns_engine_for_entire_attempt(stage, record_testsuite_property):
    g = graph()
    q = GraphQuery("q", "structural", ["a"])
    error = RuntimeError(stage)
    actual_execute = orchestration.GraphAnalysisEngine.execute
    actual_close = orchestration.GraphAnalysisEngine.close
    acquired = []
    def execute(engine, query):
        acquired.append(engine)
        if stage == "execution":
            raise error
        result = actual_execute(engine, query)
        if stage == "postcondition":
            # Corrupt only metadata on the actual result after computation.
            result.metadata["computation_backend"] = "unexpected"
        return result
    def close(engine):
        actual_close(engine)
        if stage == "cleanup":
            raise error
    with patch.object(orchestration.GraphAnalysisEngine, "execute", autospec=True,
                      side_effect=execute), \
         patch.object(orchestration.GraphAnalysisEngine, "close", autospec=True,
                      side_effect=close) as cleanup:
        if stage == "success":
            cap = v2.capture_analysis(g, q)
            assert cap.receipt_sha256
        elif stage == "postcondition":
            with pytest.raises(v2.IntentCaptureError, match="^backend_scope$"):
                v2.capture_analysis(g, q)
        else:
            with pytest.raises(RuntimeError) as caught:
                v2.capture_analysis(g, q)
            assert caught.value is error
        assert len(acquired) == 1
        cleanup.assert_called_once_with(acquired[0])
    emit(record_testsuite_property, "capture_" + stage,
         {"close_calls": 1, "capture_returned": stage == "success", "publication": False})


def test_optional_capture_still_refused_before_construction(record_testsuite_property):
    with patch.dict("os.environ", {"AE32C_SNAP_WORKER_IMAGE": ""}), \
         patch("audit_engine.semantic_audit.graph.backend.optional_backend_support.backend_available", return_value=False), \
         patch.object(v2, "GraphAnalysisEngine", side_effect=AssertionError("unexpected engine")) as ctor:
        for backend in ("graph-tool", "snap"):
            with pytest.raises(v2.IntentCaptureError, match="^backend_scope$"):
                v2.capture_analysis(graph(), GraphQuery("q", "structural", ["a"]), backend=backend)
    assert ctor.call_count == 0
    emit(record_testsuite_property, "native_hold", {"engine_calls": 0, "activation": "hold"})
