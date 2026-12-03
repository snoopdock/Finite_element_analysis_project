"""Shallow graph-edge record projection; no identity or admission policy."""
from __future__ import annotations

from typing import Any, Protocol


class _EdgeRecord(Protocol):
    source_id: str
    target_id: str
    relation_type: str
    attributes: dict[str, Any]
    metadata: dict[str, Any]


def project_edge_record(edge: _EdgeRecord) -> dict[str, Any]:
    """Return a fresh record in legacy field order, retaining nested references.

    Attribute access errors propagate unchanged. No validation, normalization,
    copying of nested values, hashing, or snapshot atomicity is implied.
    """
    return {
        "source": edge.source_id,
        "target": edge.target_id,
        "relation": edge.relation_type,
        "attributes": edge.attributes,
        "metadata": edge.metadata,
    }
