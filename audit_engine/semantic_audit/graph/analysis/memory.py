"""In-memory workspace for graph-analysis results.

The workspace is deliberately limited to task-local analysis artifacts. It does
not provide durable storage, audit policy, repository state, or lifecycle
management beyond graph-fingerprint and optional semantic-context staleness checks.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, fields, is_dataclass
from enum import Enum
from functools import lru_cache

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
        if existing is not None:
            if _same_content(existing.result, result):
                return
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


@lru_cache(maxsize=32)
def _field_names(record_type):
    return tuple(field.name for field in fields(record_type))


def _same_content(left, right):
    """Compare detached analysis records without exporting two mutable trees.

    Mapping order is immaterial. Sequence order, scalar types and the sign
    of zero are significant. Unknown payload classes cannot prove a retry.
    """
    kind = type(left)
    if kind is not type(right):
        return False
    if kind in (str, bool, int, type(None)) or isinstance(left, Enum):
        return left == right
    if kind is float:
        return left == right and left.hex() == right.hex()
    if kind is dict:
        if len(left) != len(right) or not all(type(k) is str for k in right):
            return False
        for key, value in left.items():
            if type(key) is not str or key not in right or not _same_content(value, right[key]):
                return False
        return True
    if kind in (list, tuple):
        if len(left) != len(right):
            return False
        for a, b in zip(left, right):
            if not _same_content(a, b):
                return False
        return True
    if is_dataclass(kind):
        for name in _field_names(kind):
            if not _same_content(getattr(left, name), getattr(right, name)):
                return False
        return True
    return False
