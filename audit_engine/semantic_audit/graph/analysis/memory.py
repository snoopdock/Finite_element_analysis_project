"""In-memory workspace for graph-analysis results.

The workspace is deliberately limited to task-local analysis artifacts. It does
not provide durable storage, audit policy, repository state, or lifecycle
management beyond graph-fingerprint and optional semantic-context staleness checks.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass

from .results import GraphAnalysisResult


@dataclass(frozen=True)
class AnalysisMemoryEntry:
    """One privately owned analysis result retained by the workspace."""

    result: GraphAnalysisResult

    def is_stale_for(
        self,
        graph_fingerprint: str | None,
        *,
        semantic_context_fingerprint: str | None = None,
    ) -> bool:
        """Compare only the explicitly supplied freshness dimensions."""
        return (
            graph_fingerprint is not None
            and self.result.graph_fingerprint != graph_fingerprint
        ) or (
            semantic_context_fingerprint is not None
            and self.result.semantic_context.fingerprint != semantic_context_fingerprint
        )


class GraphAnalysisMemory:
    """In-memory registry of traceable graph-analysis results."""

    def __init__(self) -> None:
        self._entries: dict[str, AnalysisMemoryEntry] = {}

    def record(self, result: GraphAnalysisResult) -> None:
        """Store a result, rejecting conflicting content for an existing ID."""
        # Frozen records can contain mutable provenance, parameters and metadata.
        # Compare and publish the same detached value. A failed copy or conflict
        # must leave the previous entry untouched.
        result = deepcopy(result)
        existing = self._entries.get(result.analysis_id)
        if existing is not None and existing.result.to_dict() != result.to_dict():
            raise ValueError(
                f"Analysis identity collision with different content: {result.analysis_id}"
            )
        self._entries[result.analysis_id] = AnalysisMemoryEntry(result=result)

    def get(
        self,
        analysis_id: str,
        *,
        current_graph_fingerprint: str | None = None,
        allow_stale: bool = False,
        current_semantic_context_fingerprint: str | None = None,
    ) -> GraphAnalysisResult | None:
        """Return a detached result unless a supplied freshness dimension differs.

        Omitting context retains legacy graph-only retrieval. Supplying both
        fingerprints requires both to match; allow_stale explicitly bypasses
        both checks for historical inspection, not verification or admission.
        """
        entry = self._entries.get(analysis_id)
        if entry is None:
            return None
        if not allow_stale and entry.is_stale_for(
            current_graph_fingerprint,
            semantic_context_fingerprint=current_semantic_context_fingerprint,
        ):
            return None
        return deepcopy(entry.result)

    def stale_analysis_ids(
        self,
        graph_fingerprint: str,
        *,
        semantic_context_fingerprint: str | None = None,
    ) -> tuple[str, ...]:
        """Return sorted IDs differing from either supplied fingerprint."""
        return tuple(
            sorted(
                analysis_id
                for analysis_id, entry in self._entries.items()
                if entry.is_stale_for(
                    graph_fingerprint,
                    semantic_context_fingerprint=semantic_context_fingerprint,
                )
            )
        )

    def __len__(self) -> int:
        return len(self._entries)


# Compatibility alias for the former Audit Engine-specific public name.
# The canonical implementation and ownership are GraphAnalysisMemory.
AuditWorkingMemory = GraphAnalysisMemory
