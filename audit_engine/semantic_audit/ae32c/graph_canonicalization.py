"""Canonical, backend-independent serialization for semantic graph snapshots.

This module deliberately knows nothing about graph backends or snapshot manifests.
Its byte format is shared by graph-snapshot consumers and is version-sensitive.
"""
from __future__ import annotations

import json
from typing import Any


class GraphCanonicalizationError(ValueError):
    """A graph cannot be represented by the canonical snapshot contract."""


def canonical_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def canonicalize_graph(graph: Any) -> dict[str, Any]:
    raw = graph.to_dict() if hasattr(graph, "to_dict") else graph
    if not isinstance(raw, dict) or not isinstance(raw.get("nodes"), list) or not isinstance(raw.get("edges"), list):
        raise GraphCanonicalizationError("graph_serialization_invalid")
    nodes = sorted(raw["nodes"], key=lambda item: (str(item.get("id", "")), canonical_bytes(item)))
    edges = sorted(raw["edges"], key=canonical_bytes)
    node_ids = [item.get("id") for item in nodes]
    if any(not isinstance(item, str) or not item for item in node_ids):
        raise GraphCanonicalizationError("graph_node_identity_invalid")
    if len(node_ids) != len(set(node_ids)):
        raise GraphCanonicalizationError("graph_node_identity_duplicate")
    known = set(node_ids)
    for edge in edges:
        if edge.get("source") not in known or edge.get("target") not in known:
            raise GraphCanonicalizationError("graph_dangling_edge")
        if not isinstance(edge.get("relation"), str) or not edge["relation"]:
            raise GraphCanonicalizationError("graph_relation_invalid")
    return {"nodes": nodes, "edges": edges}
