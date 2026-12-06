"""Deterministic traversal over the canonical SemanticGraph.

This module is a small reference implementation.  It does not import any graph
backend.  Optimized backends may later implement the same semantic contract,
with this implementation serving as a correctness oracle for contract tests.
"""

from __future__ import annotations

from graph_engine.algorithms import bounded_traversal as _traversal_kernel

from collections import deque
from dataclasses import dataclass, field
from typing import Iterable

from graph_engine.contracts.selector_preparation import prepare_relation_types

from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge,
    SemanticGraph,
)

from .evidence import EvidenceRecord
from .identity import graph_fingerprint
from .models import TraversalDirection


@dataclass(frozen=True)
class TraversalStep:
    source_id: str
    target_id: str
    relation_type: str
    traversed_from: str
    traversed_to: str
    evidence_id: str
    depth: int

    def to_dict(self) -> dict[str, str]:
        return {
            "source_id": self.source_id,
            "target_id": self.target_id,
            "relation_type": self.relation_type,
            "traversed_from": self.traversed_from,
            "traversed_to": self.traversed_to,
            "evidence_id": self.evidence_id,
            "depth": self.depth,
        }


@dataclass(frozen=True)
class TraversalHit:
    node_id: str
    depth: int
    path: tuple[TraversalStep, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict:
        return {
            "node_id": self.node_id,
            "depth": self.depth,
            "path": [step.to_dict() for step in self.path],
        }


@dataclass(frozen=True)
class TraversalResult:
    start_node: str
    direction: TraversalDirection
    graph_fingerprint: str
    hits: tuple[TraversalHit, ...] = field(default_factory=tuple)
    steps: tuple[TraversalStep, ...] = field(default_factory=tuple)
    evidence: tuple[EvidenceRecord, ...] = field(default_factory=tuple)
    truncated: bool = False
    stop_reason: str | None = None
    examined_edges: int = 0

    @property
    def visited_nodes(self) -> tuple[str, ...]:
        return tuple(hit.node_id for hit in self.hits)


class GraphTraversalError(ValueError):
    pass


class GraphTraversalEngine:
    """Cycle-safe deterministic breadth-first traversal."""

    ALGORITHM = "deterministic_breadth_first_search"

    # Monotonic traversal counters only. Projection gauges, library-specific
    # diagnostics, and cumulative context-tool counters are deliberately absent.
    NATIVE_EXECUTION_COUNTER_KEYS = (
        "queries_attempted", "queries_succeeded", "queries_failed",
        "parity_verified_queries", "parity_failures",
        "native_adjacency_lookups", "native_edge_occurrences_read",
    )

    def __init__(self, graph: SemanticGraph):
        self.graph = graph

    @property
    def backend_name(self) -> str:
        """Stable identifier for the computation path used by this engine."""
        return "python_reference_traversal"

    def result_metadata(self) -> dict:
        """Backend facts attached to each semantic analysis result."""
        return {
            "computation_backend": self.backend_name,
            "computation_algorithm": self.ALGORITHM,
            "backend_parity_status": "reference_implementation",
        }

    def native_execution_counter_snapshot(self) -> dict[str, int] | None:
        """Return detached native traversal counters, or None if unmeasured.

        This lightweight hook must not execute graph operations or call the
        richer runtime report. Reference traversal does not measure these
        counters; absence is distinct from a measured zero.
        """
        return None

    def runtime_report(self) -> dict:
        """Static backend identity; concrete adapters may add execution counters."""
        return {
            "active_computation_backend": self.backend_name,
            "active_traversal_algorithm": self.ALGORITHM,
            "backend_library": None,
            "backend_library_version": None,
            "backend_projection_type": "canonical_semantic_graph",
            "backend_parity_mode": "reference",
            "backend_execution": {
                "queries_attempted": 0,
                "queries_succeeded": 0,
                "queries_failed": 0,
                "parity_verified_queries": 0,
                "parity_failures": 0,
                "total_examined_edges": 0,
                "total_visited_nodes": 0,
            },
        }

    def _build_adjacency(
        self,
    ) -> tuple[dict[str, list[SemanticEdge]], dict[str, list[SemanticEdge]]]:
        """Build the reference adjacency indexes from canonical semantic edges."""
        outgoing: dict[str, list[SemanticEdge]] = {}
        incoming: dict[str, list[SemanticEdge]] = {}
        for occurrence, edge in enumerate(self.graph.edges):
            outgoing.setdefault(edge.source_id, _unified_builder(self)).append_indexed(edge, occurrence)
            incoming.setdefault(edge.target_id, _unified_builder(self)).append_indexed(edge, occurrence)
        for values in (*outgoing.values(), *incoming.values()):
            values.sort(
                key=lambda edge: (
                    edge.target_id, edge.relation_type, edge.source_id,
                )
            )
        return _f2k6b_finish_map(outgoing), _f2k6b_finish_map(incoming)

    def _candidate_edges(
        self,
        node_id: str,
        *,
        direction: TraversalDirection,
        relation_types: set[str] | None,
        outgoing: dict[str, list[SemanticEdge]],
        incoming: dict[str, list[SemanticEdge]],
    ) -> list[tuple[SemanticEdge, str]]:
        candidates = _unified_builder(self)
        if direction in (TraversalDirection.OUTGOING, TraversalDirection.BOTH):
            rows = outgoing.get(node_id, [])
            for index, edge in enumerate(rows):
                if relation_types is None or edge.relation_type in relation_types:
                    candidates.append_indexed((edge, edge.target_id), _unified_token(self, rows, index))
        if direction in (TraversalDirection.INCOMING, TraversalDirection.BOTH):
            rows = incoming.get(node_id, [])
            for index, edge in enumerate(rows):
                if direction is TraversalDirection.BOTH and edge.source_id == node_id and edge.target_id == node_id:
                    continue
                if relation_types is None or edge.relation_type in relation_types:
                    candidates.append_indexed((edge, edge.source_id), _unified_token(self, rows, index))
        candidates.sort(
            key=lambda item: (
                item[1], item[0].relation_type, item[0].source_id,
                item[0].target_id,
            )
        )
        return _f2k6b_finish(candidates)

    def walk(
        self,
        start_node: str,
        *,
        direction: TraversalDirection = TraversalDirection.OUTGOING,
        relation_types: Iterable[str] | None = None,
        max_depth: int | None = 1,
        max_visited_nodes: int | None = None,
        max_steps: int | None = None,
    ) -> TraversalResult:
        # Normalize string inputs once at the public boundary. BOTH self-loop
        # de-duplication relies on enum identity; a raw string otherwise makes
        # the reference oracle disagree with native adapters that normalize it.
        if not isinstance(direction, TraversalDirection):
            try:
                direction = TraversalDirection(direction)
            except (TypeError, ValueError) as exc:
                raise GraphTraversalError(
                    "direction must be outgoing, incoming, or both."
                ) from exc
        if not self.graph.has_node(start_node):
            raise GraphTraversalError(
                f"Traversal start node is absent from graph: {start_node!r}"
            )
        if max_depth is not None and max_depth < 0:
            raise GraphTraversalError("max_depth must be non-negative or None.")
        if max_visited_nodes is not None and (
            isinstance(max_visited_nodes, bool) or not isinstance(max_visited_nodes, int) or max_visited_nodes < 1
        ):
            raise GraphTraversalError("max_visited_nodes must be a positive integer or None.")
        if max_steps is not None and (
            isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps < 1
        ):
            raise GraphTraversalError("max_steps must be a positive integer or None.")

        # Build the adjacency indexes once per walk. Concrete computation
        # adapters override this method while retaining the canonical result
        # and evidence contract below.
        outgoing, incoming = self._build_adjacency()

        normalized_relations = prepare_relation_types(relation_types)

        evidence_by_id: dict[str, EvidenceRecord] = {}

        def provider(current):
            rows = self._candidate_edges(
                current,
                direction=direction,
                relation_types=normalized_relations,
                outgoing=outgoing,
                incoming=incoming,
            )
            return _binding_admit(self, current, rows)

        def project(pending,edge):
            evidence = EvidenceRecord.from_edge(edge)
            evidence_by_id[evidence.evidence_id] = evidence
            return TraversalStep(
                source_id=edge.source_id,
                target_id=edge.target_id,
                relation_type=edge.relation_type,
                traversed_from=pending.current,
                traversed_to=pending.neighbor,
                evidence_id=evidence.evidence_id,
                depth=pending.depth,
            )

        state = _traversal_kernel.drive(start_node,max_depth,max_steps,max_visited_nodes,provider,project)
        hits = tuple(TraversalHit(node_id=hit.node,depth=hit.depth,
                      path=tuple(exam.value for exam in hit.path)) for hit in state.hits)
        steps = tuple(exam.value for exam in state.steps)
        evidence = tuple(
            evidence_by_id[key]
            for key in sorted(evidence_by_id)
        )

        return TraversalResult(
            start_node=start_node,
            direction=direction,
            graph_fingerprint=graph_fingerprint(self.graph),
            hits=hits,
            steps=steps,
            evidence=evidence,
            truncated=state.stopped,
            stop_reason=state.stop_reason,
            examined_edges=state.examined,
        )


import inspect
BINDINGS = ("walk", "_build_adjacency", "_candidate_edges", "context_edges",
            "__getattribute__", "__getattr__")
MISSING = object()

class BindingPolicy:
    """Static identity of selected effective bindings, not wrapper claims.

    Capture the test candidate's installed class bodies once. No user callback
    or descriptor is evaluated to classify the known ordinary receivers.
    Recheck at each construction decision and at the provider return.
    """
    def __init__(self):
        self.expected={}

    def register(self, cls):
        if cls in self.expected:
            raise RuntimeError("duplicate receiver registration")
        self.expected[cls] = {name: inspect.getattr_static(cls, name, MISSING)
                              for name in BINDINGS}

    def __call__(self,receiver):
        cls=type(receiver)
        if not any(cls is known for known in self.expected):
            return False
        # Exact known classes have ordinary instance dictionaries. Never
        # classify unknown subclasses by inspecting their custom attributes.
        if any(name in object.__getattribute__(receiver,"__dict__") for name in BINDINGS):
            return False
        for owner in cls.__mro__:
            if owner not in self.expected:
                continue
            for name,expected in self.expected[owner].items():
                if inspect.getattr_static(owner,name,MISSING) is not expected:
                    return False
        return True


_binding_policy = BindingPolicy()
_binding_policy.register(GraphTraversalEngine)
_f2k6b_finish = _traversal_kernel.finish
_f2k6b_finish_map = _traversal_kernel.finish_map

def _unified_builder(receiver):
    if _binding_policy(receiver):
        return _traversal_kernel.PairBuilder()
    return _traversal_kernel.LegacyBuilder()

def _unified_token(receiver, rows, index):
    return _traversal_kernel.paired_token(rows, index) if _binding_policy(receiver) else None

def _binding_admit(receiver, current, rows):
    if type(rows) is _traversal_kernel.SealedRows and not _binding_policy(receiver):
        return list(rows)
    return rows
