
"""G3 semantic graph analysis orchestration."""

from __future__ import annotations

import copy
from dataclasses import replace

from graph_engine.model import snapshot_integrity as _snapshot_integrity

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType, validate_query

from .context import SemanticContext
from .dependency import DependencyAnalyzer
from .helpers import make_analysis_id
from .impact import ImpactAnalyzer
from .identity import graph_fingerprint
from .memory import GraphAnalysisMemory
from .path import PathAnalyzer
from .results import GraphAnalysisResult
from .structural import StructuralAnalyzer
from .traversal import GraphTraversalEngine


# P6f.4b: the outer consumer owns its legacy verifier binding and policy.
# Keep the neutral representation independent of audit and native libraries.
_P6F4B_FINGERPRINT = graph_fingerprint
_P6F4B_TO_DICT = SemanticGraph.to_dict
_P6F4B_IDENTITY_BINDINGS = tuple(
    (name, graph_fingerprint.__globals__[name])
    for name in ("_canonical_json", "_sort_graph_records", "deterministic_id", "json", "hashlib")
)
_P6F4B_JSON_DUMPS = graph_fingerprint.__globals__["json"].dumps
_P6F4B_SHA256 = graph_fingerprint.__globals__["hashlib"].sha256
_P6F4B_NEUTRAL_BINDINGS = tuple(
    (name, getattr(_snapshot_integrity, name))
    for name in ("plain_payload", "freeze_ordered", "equal_ordered",
                 "capture_witness", "matches_witness", "UNSUPPORTED")
)


def _p6f4b_bindings_current():
    return (graph_fingerprint is _P6F4B_FINGERPRINT
            and SemanticGraph.to_dict is _P6F4B_TO_DICT
            and all(_P6F4B_FINGERPRINT.__globals__.get(name) is original
                    for name, original in _P6F4B_IDENTITY_BINDINGS)
            and _P6F4B_FINGERPRINT.__globals__["json"].dumps is _P6F4B_JSON_DUMPS
            and _P6F4B_FINGERPRINT.__globals__["hashlib"].sha256 is _P6F4B_SHA256
            and all(getattr(_snapshot_integrity, name, None) is original
                    for name, original in _P6F4B_NEUTRAL_BINDINGS))


def _p6f4b_payload(graph):
    return _snapshot_integrity.plain_payload(graph, _P6F4B_TO_DICT)


def _p6f4b_capture(graph, expected):
    return _snapshot_integrity.capture_witness(
        graph, expected, bindings_current=_p6f4b_bindings_current,
        payload_of=_p6f4b_payload, freeze=_snapshot_integrity.freeze_ordered,
        equal=_snapshot_integrity.equal_ordered, fingerprint=graph_fingerprint,
    )


def _p6f4b_matches(graph, captured, expected):
    return _snapshot_integrity.matches_witness(
        graph, captured, expected, bindings_current=_p6f4b_bindings_current,
        payload_of=_p6f4b_payload, equal=_snapshot_integrity.equal_ordered,
    )


def _create_traversal_engine(
    graph: SemanticGraph,
    backend: str,
    *,
    verify_backend_parity: bool,
) -> GraphTraversalEngine:
    if backend == "reference":
        return GraphTraversalEngine(graph)
    if backend == "networkx":
        # Lazy import keeps the canonical semantic graph/query layer free of
        # eager third-party graph-library imports.
        from audit_engine.semantic_audit.graph.backend.networkx_traversal import (
            NetworkXGraphTraversalEngine,
        )
        return NetworkXGraphTraversalEngine(graph, verify_parity=verify_backend_parity)
    if backend in {"scipy", "igraph", "graph-tool", "snap"}:
        from audit_engine.semantic_audit.graph.backend.adapter_traversal import (
            NativeAdapterGraphTraversalEngine,
        )
        return NativeAdapterGraphTraversalEngine(
            graph, backend, verify_parity=verify_backend_parity,
        )
    raise ValueError(f"Unsupported semantic graph traversal backend: {backend!r}")


class UnsupportedGraphQueryError(ValueError):
    pass


class GraphAnalysisEngine:
    """Route validated semantic queries to bounded primitive analyzers."""

    def __init__(
        self,
        graph: SemanticGraph,
        *,
        memory: GraphAnalysisMemory | None = None,
        semantic_context: SemanticContext | None = None,
        traversal_backend: str = "reference",
        verify_backend_parity: bool = True,
    ) -> None:
        self._caller_graph = graph
        self._source_fingerprint = graph_fingerprint(graph)
        self.memory = memory if memory is not None else GraphAnalysisMemory()
        self.semantic_context = semantic_context or SemanticContext()
        self.traversal_backend = str(traversal_backend)

        # Native engines take ownership of a canonical copy while retaining
        # this original object as a mutation witness. The reference engine has
        # no such adapter boundary, so give it an explicit owned copy here.
        traversal_graph = copy.deepcopy(graph) if self.traversal_backend == "reference" else graph
        self.traversal_engine = _create_traversal_engine(
            traversal_graph,
            self.traversal_backend,
            verify_backend_parity=verify_backend_parity,
        )
        # All analyzers, query validation and traversal must read the same
        # canonical object. In particular, ImpactAnalyzer performs direct
        # node/edge scans in addition to invoking the traversal engine.
        try:
            self.graph = self.traversal_engine.graph
            self._analyzers = {
                QueryType.STRUCTURAL: StructuralAnalyzer(self.graph, traversal_engine=self.traversal_engine),
                QueryType.DEPENDENCY: DependencyAnalyzer(self.graph, traversal_engine=self.traversal_engine),
                QueryType.PATH: PathAnalyzer(self.graph, traversal_engine=self.traversal_engine),
                QueryType.IMPACT: ImpactAnalyzer(self.graph, traversal_engine=self.traversal_engine),
            }
            # Only after all legacy construction/admission operations succeed.
            # Capture is optional, not a new admission or verification boundary.
            self._p6f4b_witness = None
            try:
                self._p6f4b_witness = _p6f4b_capture(self._caller_graph, self._source_fingerprint)
            except Exception:
                # A failure of this additional optimization-only operation
                # cannot replace a legacy constructor outcome. All reached
                # guards still use the live original verifier on a miss.
                self._p6f4b_witness = None
        except BaseException:
            self.close()
            raise

    def close(self) -> None:
        """Release resources of the engine-owned traversal, if closable.

        This does not publish or alter any analysis record. Callers must not
        reuse a closed resource-owning traversal.
        """
        close = getattr(self.traversal_engine, "close", None)
        if callable(close):
            close()

    def _assert_snapshot_unchanged(self, boundary: str) -> None:
        captured = getattr(self, "_p6f4b_witness", None)
        if (not _p6f4b_matches(self.graph, captured, self._source_fingerprint)
                and graph_fingerprint(self.graph) != self._source_fingerprint):
            raise RuntimeError(f"canonical_snapshot_changed:{boundary}")
        if (not _p6f4b_matches(self._caller_graph, captured, self._source_fingerprint)
                and graph_fingerprint(self._caller_graph) != self._source_fingerprint):
            raise RuntimeError(f"canonical_graph_changed:{boundary}")

    def _analysis_execution_metadata(
        self,
        before: dict[str, int] | None,
        result: GraphAnalysisResult,
    ) -> dict | None:
        after = self.traversal_engine.native_execution_counter_snapshot()
        if before is None and after is None:
            return None
        if before is None or after is None or before.keys() != after.keys():
            raise RuntimeError("native_execution_counter_scope_changed")
        delta = {key: after[key] - before[key] for key in before}
        if any(value < 0 for value in delta.values()):
            raise RuntimeError("native_execution_counter_regressed")

        # Counts describe the executed walks, not a proof of semantic
        # completeness. A bounded walk can succeed and return partial evidence.
        # Neither projection audits nor reference parity work is counted as
        # native adjacency. This is a per-analysis delta, not a run identity.
        record = {
            "schema_version": "graph_analysis_execution/v1",
            "scope": "all_traversal_walks_in_analysis",
            "analysis_status": result.status.value,
            "walks_attempted": delta["queries_attempted"],
            "walks_succeeded": delta["queries_succeeded"],
            "walks_failed": delta["queries_failed"],
            "parity_verified_walks": delta["parity_verified_queries"],
            "parity_failures": delta["parity_failures"],
            "native_adjacency_lookups": delta["native_adjacency_lookups"],
            "native_edge_occurrences_read": delta["native_edge_occurrences_read"],
        }
        if "cycle_analysis_status" in result.metadata:
            # The existing impact analyzer computes SCCs by scanning canonical
            # edges, independently of native traversal. This is descriptive
            # scope/status, not a claim that the scan completed.
            record["canonical_cycle_scan"] = {
                "computation_backend": "python_canonical",
                "status": result.metadata["cycle_analysis_status"],
                "edge_count": result.metadata["cycle_scan_edge_count"],
            }
        return record

    def execute(self, query: GraphQuery) -> GraphAnalysisResult:
        """Execute one synchronous analysis; do not interleave engine calls."""
        self._assert_snapshot_unchanged("before_analysis")
        validate_query(query, self.graph)

        analyzer = self._analyzers.get(query.query_type)
        if analyzer is None:
            raise UnsupportedGraphQueryError(
                f"No G3 analyzer is registered for {query.query_type.value!r}."
            )

        counter_before = self.traversal_engine.native_execution_counter_snapshot()
        primitive_result = analyzer.analyze(query)
        self._assert_snapshot_unchanged("after_analysis")
        execution_metadata = self._analysis_execution_metadata(counter_before, primitive_result)
        result_metadata = dict(primitive_result.metadata)
        result_metadata.update(self.traversal_engine.result_metadata())
        if execution_metadata is not None:
            result_metadata["backend_analysis_execution"] = execution_metadata
        result = replace(
            primitive_result,
            metadata=result_metadata,
            semantic_context=self.semantic_context,
            analysis_id=make_analysis_id(
                analysis_type=primitive_result.analysis_type,
                query_id=primitive_result.query_id,
                graph_fingerprint=primitive_result.graph_fingerprint,
                parameters=primitive_result.parameters,
                semantic_context=self.semantic_context,
            ),
        )
        self._assert_snapshot_unchanged("before_publish")
        self.memory.record(result)
        return result
