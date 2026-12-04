"""Domain-neutral preparation of legacy traversal relation eligibility.

None selects all relations; a fresh mutable set selects exactly its members.
Preserve the historical evaluation order, including two string conversions
for a value whose first stripped conversion is nonempty.
"""

from __future__ import annotations

from typing import Iterable


def prepare_relation_types(relation_types: Iterable[str] | None) -> set[str] | None:
    """Prepare a selector at the caller's existing computation boundary."""
    normalized_relations = None
    if relation_types is not None:
        normalized_relations = {
            str(value).strip()
            for value in relation_types
            if str(value).strip()
        }
    return normalized_relations
