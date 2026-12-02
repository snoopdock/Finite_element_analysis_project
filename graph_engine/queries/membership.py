"""Graph-relative membership, without consumer admission or replay policy."""
from __future__ import annotations

from typing import Iterable, Protocol


class _NodeMembership(Protocol):
    def has_node(self, node_id: str) -> bool: ...


def missing_node_ids(graph: _NodeMembership, node_ids: Iterable[str]) -> list[str]:
    """Return absent IDs in input order, retaining duplicates and exact spelling.

    Delegate each lookup to the supplied graph. No normalization, caching,
    sorting, resource policy, or snapshot-atomicity guarantee is introduced.
    Lookup and iteration exceptions propagate unchanged.
    """
    return [node_id for node_id in node_ids if not graph.has_node(node_id)]
