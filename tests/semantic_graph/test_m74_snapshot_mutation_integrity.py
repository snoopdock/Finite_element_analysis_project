"""M7.4-G4 cross-backend snapshot and mutation-integrity tests.

These tests target the canonical-graph authority boundary. They do not claim
that synthetic fixtures qualify repository-file side effects or all concurrent
mutation schedules; those remain separately identified limits in the G4 record.
"""
from __future__ import annotations

import copy
import os
from dataclasses import replace
from importlib.util import find_spec

import pytest

import audit_engine.semantic_audit.graph.backend.adapter_traversal as adapter_traversal_module
import audit_engine.semantic_audit.graph.backend.networkx_traversal as networkx_traversal_module
from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge,
    SemanticGraph,
    SemanticNode,
)
from audit_engine.semantic_audit.graph.analysis import TraversalDirection
from audit_engine.semantic_audit.graph.backend.adapter_traversal import (
    NativeAdapterGraphTraversalEngine,
)
from audit_engine.semantic_audit.graph.backend.networkx_traversal import (
    NetworkXGraphTraversalEngine,
)
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType


BACKENDS = ("networkx", "scipy", "igraph", "graph-tool", "snap")
MODULES = {
    "networkx": "networkx",
    "scipy": "scipy",
    "igraph": "igraph",
    "graph-tool": "graph_tool",
}


@pytest.fixture(scope="module", autouse=True)
def _validate_backend_target():
    selected = os.environ.get("AE32C_M74_BACKEND")
    if selected is not None and selected not in BACKENDS:
        pytest.fail(f"unknown AE32C_M74_BACKEND target: {selected!r}")


def _require_backend(backend: str) -> None:
    selected = os.environ.get("AE32C_M74_BACKEND")
    if selected is not None and selected != backend:
        pytest.skip(f"workflow job targets {selected}, not {backend}")

    if backend == "snap":
        image = os.environ.get("AE32C_SNAP_WORKER_IMAGE")
        image_id = os.environ.get("AE32C_SNAP_WORKER_IMAGE_ID")
        if not image:
            if selected == backend:
                pytest.fail("G4 SNAP tests require AE32C_SNAP_WORKER_IMAGE")
            pytest.skip("G4 SNAP tests require the isolated worker environment")
        if not image_id or not image_id.startswith("sha256:"):
            pytest.fail("G4 SNAP tests require an immutable worker image ID")
        return

    try:
        available = find_spec(MODULES[backend]) is not None
    except (ImportError, ValueError):
        available = False
    if not available:
        if selected == backend:
            pytest.fail(f"configured G4 backend {backend!r} is not importable")
        pytest.skip(f"optional backend {backend!r} is not installed")


def _integrity_graph() -> SemanticGraph:
    graph = SemanticGraph()
    graph.add_node(SemanticNode(
        "A", "Module",
        {"nested": {"version": 1, "tags": ["canonical"]}},
        {"source": {"path": "src/a.py", "sha256": "a" * 64}},
    ))
    graph.add_node(SemanticNode(
        "B", "Module",
        {"nested": {"version": 1}},
        {"source": {"path": "src/b.py", "sha256": "b" * 64}},
    ))
    graph.add_node(SemanticNode(
        "C", "Module",
        {"nested": {"version": 1}},
        {"source": {"path": "src/c.py", "sha256": "c" * 64}},
    ))
    graph.add_edge(SemanticEdge(
        "A", "B", "IMPORTS",
        {"nested": {"occurrence": 1, "tags": ["first"]}},
        {"source": "src/a.py", "line": 10},
    ))
    graph.add_edge(SemanticEdge(
        "A", "B", "IMPORTS",
        {"nested": {"occurrence": 2, "tags": ["parallel"]}},
        {"source": "src/a.py", "line": 11},
    ))
    graph.add_edge(SemanticEdge(
        "B", "C", "DEPENDS_ON",
        {"nested": {"occurrence": 3}},
        {"source": "src/b.py", "line": 20},
    ))
    graph.add_edge(SemanticEdge(
        "C", "C", "SELF",
        {"nested": {"occurrence": 4}},
        {"source": "src/c.py", "line": 30},
    ))
    return graph


def _engine(graph: SemanticGraph, backend: str, *, verify_parity: bool = False):
    service = SemanticGraphAnalysisService(
        graph,
        traversal_backend=backend,
        verify_backend_parity=verify_parity,
    )
    engine = service.engine.traversal_engine
    if backend == "networkx":
        assert isinstance(engine, NetworkXGraphTraversalEngine)
    else:
        assert isinstance(engine, NativeAdapterGraphTraversalEngine)
    return engine


def _value(record, field: str):
    return getattr(record, field) if hasattr(record, field) else record[field]


def _node_id(record: object) -> str:
    return getattr(record, "node_id") if hasattr(record, "node_id") else record["id"]


def _close_worker(engine, backend: str) -> None:
    if backend == "snap":
        engine.adapter.close()


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_evidence_provenance_is_detached_from_graph_and_serialized_copies(backend):
    """Nested evidence payloads must not alias graph state or serialized output."""
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    try:
        result = engine.walk("A", direction="outgoing", max_depth=1)
        record = next(
            item for item in result.evidence
            if item.provenance["edge_attributes"]["nested"]["occurrence"] == 1
        )
        canonical_edge = next(
            edge for edge in engine.graph.edges
            if edge.attributes["nested"]["occurrence"] == 1
        )

        # A later canonical-graph mutation must not rewrite returned evidence.
        canonical_edge.attributes["nested"]["occurrence"] = 101
        assert record.provenance["edge_attributes"]["nested"]["occurrence"] == 1

        # Mutating the returned evidence must not flow back into the graph.
        record.provenance["edge_attributes"]["nested"]["occurrence"] = 202
        assert canonical_edge.attributes["nested"]["occurrence"] == 101

        # Serialization must also return an independent nested structure.
        serialized = record.to_dict()
        serialized["provenance"]["edge_attributes"]["nested"]["occurrence"] = 303
        assert record.provenance["edge_attributes"]["nested"]["occurrence"] == 202
        assert graph.edges[0].attributes["nested"]["occurrence"] == 1
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_analysis_engine_and_all_analyzers_share_one_owned_snapshot(backend):
    _require_backend(backend)
    graph = _integrity_graph()
    service = SemanticGraphAnalysisService(
        graph, traversal_backend=backend, verify_backend_parity=False,
    )
    analysis_engine = service.engine
    try:
        assert analysis_engine.graph is analysis_engine.traversal_engine.graph
        assert analysis_engine.graph is not graph
        assert all(
            analyzer.graph is analysis_engine.graph
            for analyzer in analysis_engine._analyzers.values()
        )
    finally:
        _close_worker(analysis_engine.traversal_engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_analysis_orchestrator_rejects_caller_mutation_after_analysis(backend, monkeypatch):
    """The orchestration postflight covers direct analyzer graph reads too."""
    _require_backend(backend)
    graph = _integrity_graph()
    service = SemanticGraphAnalysisService(
        graph, traversal_backend=backend, verify_backend_parity=False,
    )
    analysis_engine = service.engine
    analyzer = analysis_engine._analyzers[QueryType.IMPACT]
    original_analyze = analyzer.analyze
    mutation_applied = False

    def mutate_caller_after_analysis(query):
        nonlocal mutation_applied
        result = original_analyze(query)
        graph.nodes[2].metadata["source"]["sha256"] = "d" * 64
        mutation_applied = True
        return result

    monkeypatch.setattr(analyzer, "analyze", mutate_caller_after_analysis)
    query = GraphQuery(
        query_id="g4-orchestrator-source-binding",
        query_type=QueryType.IMPACT,
        source_entities=("A",),
    )
    try:
        with pytest.raises(RuntimeError, match="canonical_graph_changed:after_analysis"):
            analysis_engine.execute(query)
        assert mutation_applied is True
        assert analysis_engine.graph.nodes[2].metadata["source"]["sha256"] == "c" * 64
    finally:
        _close_worker(analysis_engine.traversal_engine, backend)


def test_g4_reference_analysis_engine_uses_one_owned_snapshot():
    graph = _integrity_graph()
    service = SemanticGraphAnalysisService(
        graph, traversal_backend="reference", verify_backend_parity=False,
    )
    analysis_engine = service.engine
    assert analysis_engine.graph is analysis_engine.traversal_engine.graph
    assert analysis_engine.graph is not graph
    assert all(
        analyzer.graph is analysis_engine.graph
        for analyzer in analysis_engine._analyzers.values()
    )


def test_g4_reference_analysis_orchestrator_rejects_caller_mutation_after_analysis(monkeypatch):
    graph = _integrity_graph()
    service = SemanticGraphAnalysisService(
        graph, traversal_backend="reference", verify_backend_parity=False,
    )
    analysis_engine = service.engine
    analyzer = analysis_engine._analyzers[QueryType.IMPACT]
    original_analyze = analyzer.analyze

    def mutate_caller_after_analysis(query):
        result = original_analyze(query)
        graph.nodes[2].metadata["source"]["sha256"] = "d" * 64
        return result

    monkeypatch.setattr(analyzer, "analyze", mutate_caller_after_analysis)
    query = GraphQuery(
        query_id="g4-reference-orchestrator-source-binding",
        query_type=QueryType.IMPACT,
        source_entities=("A",),
    )
    with pytest.raises(RuntimeError, match="canonical_graph_changed:after_analysis"):
        analysis_engine.execute(query)
    assert analysis_engine.graph.nodes[2].metadata["source"]["sha256"] == "c" * 64


def _tamper_off_path_native_graph(engine, backend: str, marker: str) -> bool:
    """Mutate the native C -> C self-loop, outside the query rooted at A."""
    if backend == "networkx":
        matches = [
            data for source, target, _key, data in engine.native_graph.edges(
                keys=True, data=True,
            ) if source == "C" and target == "C"
        ]
        assert len(matches) == 1
        matches[0]["relation"] = marker
        return True
    if backend == "scipy":
        occurrence = next(
            index for index, item in enumerate(engine.adapter.metadata["edges"])
            if item["source"] == "C" and item["target"] == "C"
        )
        engine.adapter.relations[occurrence]["relation"] = marker
        engine.adapter.metadata["edges"][occurrence]["relation"] = marker
        return True
    if backend == "igraph":
        native = engine.native_graph
        edge = next(
            item for item in native.es
            if native.vs[item.source]["semantic_id"] == "C"
            and native.vs[item.target]["semantic_id"] == "C"
        )
        edge["relation"] = marker
        return True
    if backend == "graph-tool":
        native = engine.native_graph
        vp, ep = native.vertex_properties, native.edge_properties
        edge = next(
            item for item in native.edges()
            if vp["semantic_id"][item.source()] == "C"
            and vp["semantic_id"][item.target()] == "C"
        )
        ep["relation"][edge] = marker
        return True
    return False


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_projection_snapshot_is_deeply_isolated_and_stale_canonical_fails_closed(backend):
    _require_backend(backend)
    graph = _integrity_graph()
    original = copy.deepcopy(graph.to_dict())
    engine = _engine(graph, backend)
    try:
        assert graph.to_dict() == original

        adapter = engine.adapter
        initial_nodes = tuple(adapter.iter_native_nodes())
        initial_edges = tuple(adapter.iter_adjacent_edge_occurrences(
            "A", TraversalDirection.OUTGOING,
        ))
        assert len(initial_nodes) == 3
        assert len(initial_edges) == 2
        node_a = next(item for item in initial_nodes if _node_id(item) == "A")
        assert _value(node_a, "attributes")["nested"]["version"] == 1
        assert {_value(item, "attributes")["nested"]["occurrence"] for item in initial_edges} == {1, 2}

        # Mutate nested caller-owned data after projection construction.
        graph.nodes[0].attributes["nested"]["version"] = 2
        graph.nodes[0].attributes["nested"]["tags"].append("caller-mutation")
        graph.edges[0].attributes["nested"]["tags"].append("caller-mutation")

        snapshot_nodes = tuple(adapter.iter_native_nodes())
        snapshot_edges = tuple(adapter.iter_adjacent_edge_occurrences(
            "A", TraversalDirection.OUTGOING,
        ))
        snapshot_a = next(item for item in snapshot_nodes if _node_id(item) == "A")
        assert _value(snapshot_a, "attributes")["nested"]["version"] == 1
        assert "caller-mutation" not in _value(snapshot_a, "attributes")["nested"]["tags"]
        assert "caller-mutation" not in _value(snapshot_edges[0], "attributes")["nested"]["tags"]

        with pytest.raises(RuntimeError, match="canonical_graph_changed"):
            engine.walk("A", direction="outgoing", max_depth=1)
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_engine_owned_canonical_snapshot_mutation_fails_closed(backend):
    """The guard must inspect the engine-owned snapshot without recursion."""
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    try:
        engine.graph.nodes[2].metadata["source"]["sha256"] = "e" * 64
        with pytest.raises(RuntimeError, match="canonical_snapshot_changed"):
            engine.walk("A", direction="outgoing", max_depth=1)
        assert engine.runtime_report()["backend_execution"]["queries_failed"] == 1
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_canonical_mutation_during_native_adjacency_query_fails_closed(backend, monkeypatch):
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    try:
        adapter = engine.adapter
        native_adjacency = adapter.iter_adjacent_edge_occurrences
        mutation_applied = False

        def mutate_canonical_after_native_read(node_id, direction):
            nonlocal mutation_applied
            records = tuple(native_adjacency(node_id, direction))
            if node_id == "A" and not mutation_applied:
                # Mutate an unreached node: the guard must be graph-wide, not
                # merely a check of the current node's local payload.
                graph.nodes[2].metadata["source"]["sha256"] = "f" * 64
                mutation_applied = True
            return records

        monkeypatch.setattr(
            adapter, "iter_adjacent_edge_occurrences",
            mutate_canonical_after_native_read,
        )
        with pytest.raises(RuntimeError, match="canonical_graph_changed_during"):
            engine.walk("A", direction="outgoing", max_depth=1)
        assert mutation_applied is True
        assert engine.runtime_report()["backend_execution"]["queries_failed"] == 1
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_corrupted_local_edge_occurrence_payload_fails_closed(backend, monkeypatch):
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    try:
        adapter = engine.adapter
        native_adjacency = adapter.iter_adjacent_edge_occurrences

        def corrupt_one_occurrence(node_id, direction):
            records = tuple(native_adjacency(node_id, direction))
            if node_id == "A" and records:
                records = (
                    replace(records[0], metadata={"source": "tampered", "line": -1}),
                    *records[1:],
                )
            return records

        monkeypatch.setattr(
            adapter, "iter_adjacent_edge_occurrences", corrupt_one_occurrence,
        )
        with pytest.raises(RuntimeError, match="semantic.*mismatch"):
            engine.walk("A", direction="outgoing", max_depth=1)
        assert engine.runtime_report()["backend_execution"]["queries_failed"] == 1
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_missing_native_occurrence_is_rejected_by_reference_parity(backend, monkeypatch):
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=True)
    try:
        monkeypatch.setattr(
            engine.adapter, "iter_adjacent_edge_occurrences",
            lambda node_id, direction: (),
        )
        with pytest.raises(RuntimeError, match="parity_mismatch"):
            engine.walk("A", direction="outgoing", max_depth=1)
        assert engine.runtime_report()["backend_execution"]["queries_failed"] == 1
        assert engine.runtime_report()["backend_execution"]["parity_failures"] == 1
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_repeated_queries_and_fresh_projection_reconstruction_are_stable(backend):
    _require_backend(backend)
    graph = _integrity_graph()
    canonical_before = copy.deepcopy(graph.to_dict())
    engine = _engine(graph, backend, verify_parity=True)
    reconstructed = None
    try:
        first = engine.walk("A", direction="outgoing", max_depth=2)
        second = engine.walk("A", direction="outgoing", max_depth=2)
        assert first == second
        assert engine.runtime_report()["backend_execution"]["queries_succeeded"] == 2

        reconstructed = _engine(graph, backend, verify_parity=True)
        third = reconstructed.walk("A", direction="outgoing", max_depth=2)
        assert third == first
        assert graph.to_dict() == canonical_before

        if backend == "snap":
            engine.adapter.close()
            with pytest.raises(RuntimeError, match="snap_worker_process_not_running"):
                engine.walk("A", direction="outgoing", max_depth=2)
    finally:
        if reconstructed is not None:
            _close_worker(reconstructed, backend)
        _close_worker(engine, backend)



@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_off_neighborhood_native_projection_corruption_fails_before_bounded_query(backend, monkeypatch):
    """A corrupt edge outside A's one-hop neighborhood must still be detected."""
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    try:
        mutated_native_graph = _tamper_off_path_native_graph(
            engine, backend, "TAMPERED_OFF_PATH",
        )
        if not mutated_native_graph:
            # SNAP's worker graph is intentionally not exported to the host.
            # Corrupt the fresh full-audit response returned by the worker.
            adapter = engine.adapter
            native_iter = adapter.iter_native_edges

            def corrupted_full_projection():
                records = [dict(item) for item in native_iter()]
                off_path = next(
                    item for item in records
                    if item["source"] == "C" and item["target"] == "C"
                )
                off_path["relation"] = "TAMPERED_OFF_PATH"
                return iter(records)

            monkeypatch.setattr(adapter, "iter_native_edges", corrupted_full_projection)

        with pytest.raises(RuntimeError, match="semantic.*mismatch"):
            engine.walk("A", direction="outgoing", max_depth=1)
        assert engine.runtime_report()["backend_execution"]["queries_failed"] == 1
        assert engine.runtime_report()["backend_execution"]["queries_succeeded"] == 0
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_off_neighborhood_native_mutation_during_query_fails_postflight(backend, monkeypatch):
    """A projection mutation after local adjacency must be caught by postflight."""
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    try:
        adapter = engine.adapter
        native_adjacency = adapter.iter_adjacent_edge_occurrences
        mutation_applied = False

        def mutate_native_after_local_read(node_id, direction):
            nonlocal mutation_applied
            records = tuple(native_adjacency(node_id, direction))
            if node_id == "A" and not mutation_applied:
                mutation_applied = _tamper_off_path_native_graph(
                    engine, backend, "TAMPERED_DURING_QUERY",
                )
                if backend == "snap":
                    # The test mutates the fresh audit response below; the
                    # opaque worker graph itself is never exposed to the host.
                    mutation_applied = True
            return records

        if backend == "snap":
            # The worker is intentionally opaque. Tamper with its fresh audit
            # response only after the query has performed native adjacency.
            native_iter = adapter.iter_native_edges

            def corrupted_postflight_projection():
                records = [dict(item) for item in native_iter()]
                if mutation_applied:
                    off_path = next(
                        item for item in records
                        if item["source"] == "C" and item["target"] == "C"
                    )
                    off_path["relation"] = "TAMPERED_DURING_QUERY"
                return iter(records)

            monkeypatch.setattr(adapter, "iter_native_edges", corrupted_postflight_projection)
        monkeypatch.setattr(
            adapter, "iter_adjacent_edge_occurrences", mutate_native_after_local_read,
        )

        with pytest.raises(RuntimeError, match="semantic.*mismatch"):
            engine.walk("A", direction="outgoing", max_depth=1)
        assert mutation_applied is True
        assert engine.runtime_report()["backend_execution"]["queries_failed"] == 1
        assert engine.runtime_report()["backend_execution"]["queries_succeeded"] == 0
    finally:
        _close_worker(engine, backend)



@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_snap_worker_projection_audit_is_refreshed_before_and_after_query(backend, monkeypatch):
    _require_backend(backend)
    if backend != "snap":
        pytest.skip("fresh worker audit RPC is SNAP-specific")
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    try:
        adapter = engine.adapter
        original_request = adapter._request
        audit_calls = []

        def track_audit_requests(operation, *args, **kwargs):
            if operation == "audit":
                audit_calls.append(operation)
            return original_request(operation, *args, **kwargs)

        monkeypatch.setattr(adapter, "_request", track_audit_requests)
        engine.walk("A", direction="outgoing", max_depth=1)
        assert len(audit_calls) == 2
        assert engine.runtime_report()["backend_execution"]["queries_succeeded"] == 1
    finally:
        _close_worker(engine, backend)


@pytest.mark.parametrize("backend", BACKENDS)
def test_g4_caller_mutation_after_final_postflight_cannot_change_pinned_query_result(
    backend, monkeypatch,
):
    """A late caller edit cannot rewrite a result already bound to the engine snapshot."""
    _require_backend(backend)
    graph = _integrity_graph()
    engine = _engine(graph, backend, verify_parity=False)
    module = (
        networkx_traversal_module
        if backend == "networkx" else adapter_traversal_module
    )
    try:
        original_fingerprint = module.graph_fingerprint
        baseline_caller_checks = 0

        def count_source_checks(candidate):
            nonlocal baseline_caller_checks
            digest = original_fingerprint(candidate)
            if candidate is graph:
                baseline_caller_checks += 1
            return digest

        monkeypatch.setattr(module, "graph_fingerprint", count_source_checks)
        expected = engine.walk("A", direction="outgoing", max_depth=2)
        assert baseline_caller_checks > 0

        caller_checks = 0
        mutation_applied = False

        def mutate_after_final_source_check(candidate):
            nonlocal caller_checks, mutation_applied
            digest = original_fingerprint(candidate)
            if candidate is graph:
                caller_checks += 1
                # Derive the boundary from an observed dry run rather than
                # assuming a fixed number of checks across engine classes.
                if caller_checks == baseline_caller_checks and not mutation_applied:
                    graph.nodes[2].metadata["source"]["sha256"] = "f" * 64
                    graph.edges[0].attributes["nested"]["occurrence"] = 99
                    mutation_applied = True
            return digest

        monkeypatch.setattr(
            module, "graph_fingerprint", mutate_after_final_source_check,
        )
        result = engine.walk("A", direction="outgoing", max_depth=2)

        assert mutation_applied is True
        assert caller_checks == baseline_caller_checks
        assert result == expected
        # The result remains valid for the private, pinned snapshot. The
        # changed caller object invalidates the next query.
        with pytest.raises(RuntimeError, match="canonical_graph_changed"):
            engine.walk("A", direction="outgoing", max_depth=2)
    finally:
        _close_worker(engine, backend)
