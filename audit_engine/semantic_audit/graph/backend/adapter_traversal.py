"""Deterministic traversal over non-NetworkX native graph adapters.

The selected native library supplies its own projection/adjacency representation.
AE-32 retains traversal ordering, bounds, evidence construction and semantic
interpretation. Every query is compared with the pure-Python reference engine.
"""
from __future__ import annotations

from graph_engine.algorithms import bounded_traversal as _traversal_kernel
from graph_engine.model import snapshot_integrity as _snapshot_integrity

from collections import defaultdict
from importlib import metadata as importlib_metadata
from typing import Any

from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge, SemanticGraph, SemanticNode,
)
from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection
from audit_engine.semantic_audit.graph.analysis.traversal import (
    GraphTraversalEngine, TraversalResult,
)
from audit_engine.semantic_audit.graph.backend.backend_factory import BackendFactory
from audit_engine.semantic_audit.graph.backend.backend_pipeline import BackendPipeline
from audit_engine.semantic_audit.graph.backend.backend_selector import BackendSelectionPolicy
from audit_engine.semantic_audit.graph.backend.capability_registry import create_default_registry
from audit_engine.semantic_audit.graph.backend.execution_context import BackendExecutionContext
from audit_engine.semantic_audit.graph.backend.optional_backend_support import (
    BackendUnavailableError, make_projection, projection_equal,
)


# P6f.4c: the general native consumer retains its own live verifier authority.
# Keep the neutral representation independent of audit and native libraries.
_P6F4C_FINGERPRINT = graph_fingerprint
_P6F4C_TO_DICT = SemanticGraph.to_dict
_P6F4C_IDENTITY_BINDINGS = tuple(
    (name, graph_fingerprint.__globals__[name])
    for name in ("_canonical_json", "_sort_graph_records", "deterministic_id", "json", "hashlib")
)
_P6F4C_JSON_DUMPS = graph_fingerprint.__globals__["json"].dumps
_P6F4C_SHA256 = graph_fingerprint.__globals__["hashlib"].sha256
_P6F4C_NEUTRAL_BINDINGS = tuple(
    (name, getattr(_snapshot_integrity, name))
    for name in ("plain_payload", "freeze_ordered", "equal_ordered",
                 "capture_witness", "matches_witness", "UNSUPPORTED")
)


def _p6f4c_bindings_current():
    return (graph_fingerprint is _P6F4C_FINGERPRINT
            and SemanticGraph.to_dict is _P6F4C_TO_DICT
            and all(_P6F4C_FINGERPRINT.__globals__.get(name) is original
                    for name, original in _P6F4C_IDENTITY_BINDINGS)
            and _P6F4C_FINGERPRINT.__globals__["json"].dumps is _P6F4C_JSON_DUMPS
            and _P6F4C_FINGERPRINT.__globals__["hashlib"].sha256 is _P6F4C_SHA256
            and all(getattr(_snapshot_integrity, name, None) is original
                    for name, original in _P6F4C_NEUTRAL_BINDINGS))


def _p6f4c_payload(graph):
    return _snapshot_integrity.plain_payload(graph, _P6F4C_TO_DICT)


def _p6f4c_capture(graph, expected):
    return _snapshot_integrity.capture_witness(
        graph, expected, bindings_current=_p6f4c_bindings_current,
        payload_of=_p6f4c_payload, freeze=_snapshot_integrity.freeze_ordered,
        equal=_snapshot_integrity.equal_ordered, fingerprint=graph_fingerprint,
    )


def _p6f4c_matches(graph, captured, expected):
    if captured is None:
        return False
    try:
        return _snapshot_integrity.matches_witness(
            graph, captured, expected, bindings_current=_p6f4c_bindings_current,
            payload_of=_p6f4c_payload, equal=_snapshot_integrity.equal_ordered,
        )
    except Exception:
        # An optimization-only failure is a miss. The caller still executes
        # the original live verifier, outside this exception boundary.
        return False


class NativeAdapterProjectionError(RuntimeError):
    """A native projection no longer matches its canonical SemanticGraph."""


class NativeAdapterParityError(RuntimeError):
    """A native adapter traversal disagreed with the reference traversal."""


_DISTRIBUTIONS = {
    "scipy": "scipy",
    "igraph": "igraph",
    "graph-tool": "graph-tool-base",
    "snap": "snap-stanford",
}
_PROJECTION_TYPES = {
    "scipy": "scipy.sparse.csr_matrix",
    "igraph": "igraph.Graph",
    "graph-tool": "graph_tool.Graph",
    "snap": "snap.TNEANet (isolated CPython 3.9 worker)",
}


def _clone_validated_graph(graph: SemanticGraph) -> SemanticGraph:
    projection = make_projection(graph)
    nodes = [
        SemanticNode(item["id"], item["type"], item["attributes"], item["metadata"])
        for item in projection.nodes
    ]
    edges = [
        SemanticEdge(
            item["source"], item["target"], item["relation"],
            item["attributes"], item["metadata"],
        )
        for item in projection.edges
    ]
    return SemanticGraph(nodes=nodes, edges=edges)


def _library_version(name: str, adapter: Any) -> str | None:
    try:
        if name == "snap" and getattr(adapter, "is_isolated_worker", False):
            return str(adapter.worker_info.get("snap_version", "unknown"))
        return importlib_metadata.version(_DISTRIBUTIONS[name])
    except importlib_metadata.PackageNotFoundError:
        module = {
            "scipy": "scipy",
            "igraph": "igraph",
            "graph-tool": "graph_tool",
            "snap": "snap",
        }[name]
        imported = __import__(module)
        value = getattr(imported, "__version__", None)
        return str(value) if value is not None else None


class NativeAdapterGraphTraversalEngine(GraphTraversalEngine):
    """Use an explicitly selected native adapter for semantic graph queries."""

    SUPPORTED_BACKENDS = frozenset({"scipy", "igraph", "graph-tool", "snap"})

    def __init__(
        self,
        graph: SemanticGraph,
        backend_name: str,
        *,
        verify_parity: bool = True,
    ) -> None:
        if backend_name not in self.SUPPORTED_BACKENDS:
            raise ValueError(f"Unsupported native adapter traversal backend: {backend_name!r}")
        # Pin the engine to an owned canonical snapshot. The caller's graph is
        # retained only as a mutation witness: edits to it invalidate subsequent
        # queries, but cannot change a query already executing against this copy.
        self._caller_graph = graph
        self._source_fingerprint = graph_fingerprint(graph)
        canonical_snapshot = _clone_validated_graph(graph)
        super().__init__(canonical_snapshot)
        self._backend_name = backend_name
        self.verify_parity = bool(verify_parity)
        projection_graph = _clone_validated_graph(canonical_snapshot)

        registry = create_default_registry()
        capabilities = registry.get(backend_name)["capabilities"]
        if not capabilities.get("available", False):
            raise BackendUnavailableError(
                f"Graph backend {backend_name!r} is not installed or discoverable."
            )
        if not capabilities.get("semantic_traversal", False):
            raise BackendUnavailableError(
                f"Graph backend {backend_name!r} is not approved for semantic traversal."
            )

        pipeline = BackendPipeline(BackendSelectionPolicy(registry), BackendFactory())
        self.backend_execution = pipeline.execute(
            {"available": True, "semantic_traversal": True},
            BackendExecutionContext(
                projection_graph,
                task_type="ae32b_semantic_traversal",
                preserve_metadata=True,
                provenance_tracking=True,
                validation_mode=True,
            ),
            preferred_backend=backend_name,
        )
        self.adapter = self.backend_execution.output
        try:
            self.native_graph = self.adapter.export()
            self._uses_native_local_adjacency = (
                backend_name in {"scipy", "igraph", "graph-tool"}
                or bool(getattr(self.adapter, "is_isolated_worker", False))
            )
            # Edge evidence must be pinned to the same owned snapshot as traversal.
            self._edge_occurrences = tuple(self.graph.edges)
            self._projection_validated = False
            self._projection_node_count = 0
            self._projection_edge_occurrence_count = 0
            self._last_query_native_metrics = {
                "native_adjacency_lookups": 0,
                "native_edge_occurrences_read": 0,
            }
            self._metrics = {
                "queries_attempted": 0,
                "queries_succeeded": 0,
                "queries_failed": 0,
                "parity_verified_queries": 0,
                "parity_failures": 0,
                "total_examined_edges": 0,
                "total_visited_nodes": 0,
                "native_projection_reads": 0,
                "native_adjacency_lookups": 0,
                "native_edge_occurrences_read": 0,
            }
            # Fail during construction if the native projection is already corrupt.
            # The complete audit is repeated before and after every bounded query.
            self._build_adjacency()
            # Preserve the complete legacy initial projection audit (including
            # both live source guards) before attempting the optional capture.
            self._p6f4c_witness = None
            try:
                self._p6f4c_witness = _p6f4c_capture(self._caller_graph, self._source_fingerprint)
            except Exception:
                self._p6f4c_witness = None
        except BaseException:
            # Projection/export failure after adapter acquisition must close
            # external resources synchronously, not wait for finalization.
            self.close()
            raise

    def close(self) -> None:
        """Release owned adapter resources where the adapter exposes close."""
        close = getattr(self.adapter, "close", None)
        if callable(close):
            close()

    @property
    def backend_name(self) -> str:
        return self._backend_name

    def _assert_source_unchanged(self, error_code: str) -> None:
        # The traversal and reference engine use the private pinned copy.
        # Also inspect the original caller-owned object at operation boundaries
        # so a changed source cannot silently seed a later query.
        captured = getattr(self, "_p6f4c_witness", None)
        if (not _p6f4c_matches(self.graph, captured, self._source_fingerprint)
                and graph_fingerprint(self.graph) != self._source_fingerprint):
            raise NativeAdapterProjectionError("canonical_snapshot_changed")
        if (not _p6f4c_matches(self._caller_graph, captured, self._source_fingerprint)
                and graph_fingerprint(self._caller_graph) != self._source_fingerprint):
            raise NativeAdapterProjectionError(error_code)

    def _build_adjacency(self):
        self._assert_source_unchanged("canonical_graph_changed_after_native_projection")
        # Revalidate the complete native projection at every query boundary.
        # Native local adjacency remains the traversal mechanism; this full
        # audit is an integrity preflight, not a Python adjacency fallback.
        refresh_audit = getattr(self.adapter, "refresh_native_audit", None)
        if callable(refresh_audit):
            refresh_audit()

        expected_nodes = {
            node.node_id: {
                "id": node.node_id,
                "type": node.entity_type,
                "attributes": node.attributes,
                "metadata": node.metadata,
            }
            for node in self.graph.nodes
        }
        native_nodes = list(self.adapter.iter_native_nodes())
        observed_nodes = {}
        for item in native_nodes:
            if not isinstance(item, dict):
                raise NativeAdapterProjectionError("native_node_payload_invalid")
            ident = item.get("id")
            if not isinstance(ident, str) or ident in observed_nodes:
                raise NativeAdapterProjectionError("native_node_identity_invalid_or_duplicate")
            observed_nodes[ident] = item
        if not projection_equal(observed_nodes, expected_nodes):
            raise NativeAdapterProjectionError("native_node_projection_semantic_mismatch")

        # Native-adjacency backends need a complete audit, not a duplicate
        # Python adjacency index. Keep the latter only for a non-native path.
        outgoing = defaultdict(lambda: _unified_builder(self)) if not self._uses_native_local_adjacency else None
        incoming = defaultdict(lambda: _unified_builder(self)) if not self._uses_native_local_adjacency else None
        seen: set[int] = set()
        native_edges = list(self.adapter.iter_native_edges())
        self._metrics["native_projection_reads"] += len(native_nodes) + len(native_edges)

        for item in native_edges:
            if not isinstance(item, dict):
                raise NativeAdapterProjectionError("native_edge_payload_invalid")
            occurrence = item.get("occurrence")
            if type(occurrence) is not int or not 0 <= occurrence < len(self._edge_occurrences):
                raise NativeAdapterProjectionError("native_edge_occurrence_invalid")
            if occurrence in seen:
                raise NativeAdapterProjectionError("native_edge_occurrence_duplicate")
            seen.add(occurrence)
            edge = self._edge_occurrences[occurrence]
            if (
                item.get("source") != edge.source_id
                or item.get("target") != edge.target_id
                or item.get("relation") != edge.relation_type
                or not projection_equal(item.get("attributes"), edge.attributes)
                or not projection_equal(item.get("metadata"), edge.metadata)
            ):
                raise NativeAdapterProjectionError("native_edge_projection_semantic_mismatch")
            if outgoing is not None and incoming is not None:
                outgoing[edge.source_id].append_indexed(edge, occurrence)
                incoming[edge.target_id].append_indexed(edge, occurrence)

        if len(seen) != len(self._edge_occurrences):
            raise NativeAdapterProjectionError("native_edge_projection_occurrence_count_mismatch")
        self._assert_source_unchanged("canonical_graph_changed_during_native_projection_read")
        self._projection_node_count = len(native_nodes)
        self._projection_edge_occurrence_count = len(seen)
        if self._uses_native_local_adjacency:
            self._projection_validated = True
            return {}, {}
        return _f2k6b_finish_map(outgoing or {}), _f2k6b_finish_map(incoming or {})

    def _candidate_edges(
        self,
        node_id: str,
        *,
        direction,
        relation_types: set[str] | None,
        outgoing: dict[str, list[SemanticEdge]],
        incoming: dict[str, list[SemanticEdge]],
    ):
        if not self._uses_native_local_adjacency:
            return super()._candidate_edges(
                node_id, direction=direction, relation_types=relation_types,
                outgoing=outgoing, incoming=incoming,
            )
        if isinstance(direction, str):
            direction = TraversalDirection(direction)
        self._metrics["native_adjacency_lookups"] += 1
        try:
            records = self.adapter.iter_adjacent_edge_occurrences(node_id, direction)
        except ValueError as exc:
            raise NativeAdapterProjectionError(str(exc)) from exc
        self._metrics["native_edge_occurrences_read"] += len(records)
        candidates = _unified_builder(self)
        seen = set()
        for record in records:
            occurrence = record.occurrence_id
            if type(occurrence) is not int or not 0 <= occurrence < len(self._edge_occurrences):
                raise NativeAdapterProjectionError(f"{self._backend_name}_native_edge_occurrence_invalid")
            if occurrence in seen:
                raise NativeAdapterProjectionError(f"{self._backend_name}_native_edge_occurrence_duplicate")
            seen.add(occurrence)
            edge = self._edge_occurrences[occurrence]
            if (
                record.source_id != edge.source_id
                or record.target_id != edge.target_id
                or record.relation_type != edge.relation_type
                or not projection_equal(record.attributes, edge.attributes)
                or not projection_equal(record.metadata, edge.metadata)
            ):
                raise NativeAdapterProjectionError(f"{self._backend_name}_native_edge_occurrence_semantic_mismatch")
            if relation_types is not None and edge.relation_type not in relation_types:
                continue
            neighbor = edge.target_id if edge.source_id == node_id else edge.source_id
            candidates.append_indexed((edge, neighbor), occurrence)
        candidates.sort(key=lambda item: (
            item[1], item[0].relation_type, item[0].source_id, item[0].target_id,
        ))
        return _f2k6b_finish(candidates)

    def walk(self, *args: Any, **kwargs: Any) -> TraversalResult:
        self._metrics["queries_attempted"] += 1
        native_lookups_before = self._metrics["native_adjacency_lookups"]
        native_occurrences_before = self._metrics["native_edge_occurrences_read"]
        try:
            self._assert_source_unchanged("canonical_graph_changed_before_native_query")
            result = super().walk(*args, **kwargs)
            self._assert_source_unchanged("canonical_graph_changed_during_native_query")
            if self.verify_parity:
                reference = GraphTraversalEngine(self.graph).walk(*args, **kwargs)
                self._assert_source_unchanged("canonical_graph_changed_during_reference_check")
                if result != reference:
                    self._metrics["parity_failures"] += 1
                    raise NativeAdapterParityError(
                        f"{self._backend_name}_reference_traversal_parity_mismatch"
                    )
                self._metrics["parity_verified_queries"] += 1
            # Re-audit after traversal and parity comparison so corruption
            # outside the visited neighborhood cannot be silently accepted.
            self._build_adjacency()
            self._assert_source_unchanged("canonical_graph_changed_after_native_query")
            self._last_query_native_metrics = {
                "native_adjacency_lookups": (
                    self._metrics["native_adjacency_lookups"] - native_lookups_before
                ),
                "native_edge_occurrences_read": (
                    self._metrics["native_edge_occurrences_read"] - native_occurrences_before
                ),
            }
            self._metrics["queries_succeeded"] += 1
            self._metrics["total_examined_edges"] += result.examined_edges
            self._metrics["total_visited_nodes"] += len(result.visited_nodes) + 1
            return result
        except Exception:
            self._metrics["queries_failed"] += 1
            raise

    def native_execution_counter_snapshot(self) -> dict[str, int] | None:
        if not self._uses_native_local_adjacency:
            return None
        return {key: self._metrics[key] for key in self.NATIVE_EXECUTION_COUNTER_KEYS}

    def result_metadata(self) -> dict:
        metadata = {
            "computation_backend": self._backend_name,
            "computation_algorithm": self.ALGORITHM,
            "backend_library": self._backend_name,
            "backend_library_version": _library_version(self._backend_name, self.adapter),
            "backend_projection_type": _PROJECTION_TYPES[self._backend_name],
            "backend_parity_status": (
                "verified_against_reference_per_query"
                if self.verify_parity else "not_checked"
            ),
            "backend_projection_fingerprint": self._source_fingerprint,
            "backend_loss_assessment": self.backend_execution.loss_assessment.to_dict(),
            "backend_semantic_query_preservation": (
                "exact_via_canonical_edge_side_channels"
                if self._backend_name == "scipy"
                else "native_projection_verified_against_canonical_semantic_graph"
            ),
        }
        if self._uses_native_local_adjacency:
            metadata["backend_native_query_mode"] = {
                "scipy": "scipy_csr_csc_adjacency",
                "igraph": "igraph_incident_edge_ids",
                "graph-tool": "graph_tool_vertex_edge_iterators",
                "snap": "snap_isolated_worker_tneanet_edge_ids",
            }[self._backend_name]
            metadata["backend_native_query_metrics"] = dict(self._last_query_native_metrics)
        return metadata

    def runtime_report(self) -> dict:
        return {
            "active_computation_backend": self._backend_name,
            "active_traversal_algorithm": self.ALGORITHM,
            "backend_library": self._backend_name,
            "backend_library_version": _library_version(self._backend_name, self.adapter),
            "backend_projection_type": _PROJECTION_TYPES[self._backend_name],
            "backend_projection_fingerprint": self._source_fingerprint,
            "backend_worker_info": (
                dict(self.adapter.worker_info)
                if getattr(self.adapter, "is_isolated_worker", False) else None
            ),
            "backend_native_query_mode": {
                "scipy": "scipy_csr_csc_adjacency",
                "igraph": "igraph_incident_edge_ids",
                "graph-tool": "graph_tool_vertex_edge_iterators",
                "snap": "snap_isolated_worker_tneanet_edge_ids",
            }.get(self._backend_name, "canonical_python_adjacency_fallback"),
            "backend_parity_mode": (
                "strict_per_query_reference_comparison"
                if self.verify_parity else "disabled"
            ),
            "backend_pipeline": self.backend_execution.summary(),
            "backend_pipeline_provenance": [
                item.to_dict() for item in self.backend_execution.provenance_records
            ],
            "backend_pipeline_transformations": [
                item.to_dict() for item in self.backend_execution.transformation_records
            ],
            "backend_loss_assessment": self.backend_execution.loss_assessment.to_dict(),
            "backend_semantic_query_preservation": (
                "exact_via_canonical_edge_side_channels"
                if self._backend_name == "scipy"
                else "native_projection_verified_against_canonical_semantic_graph"
            ),
            "projection_node_count": (
                self._projection_node_count
                if self._uses_native_local_adjacency
                else len(list(self.adapter.iter_native_nodes()))
            ),
            "projection_edge_occurrence_count": (
                self._projection_edge_occurrence_count
                if self._uses_native_local_adjacency
                else len(list(self.adapter.iter_native_edges()))
            ),
            "native_adjacency": (
                self.adapter.native_adjacency_report()
                if self._uses_native_local_adjacency else None
            ),
            "backend_execution": dict(self._metrics),
        }

from audit_engine.semantic_audit.graph.analysis.traversal import (
    _binding_policy, _unified_builder, _unified_token, _f2k6b_finish,
    _f2k6b_finish_map,
)
_binding_policy.register(NativeAdapterGraphTraversalEngine)
