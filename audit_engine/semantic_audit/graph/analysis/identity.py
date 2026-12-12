"""Deterministic identities and fingerprints for graph analysis artifacts."""

from __future__ import annotations

import hashlib
import json
from itertools import groupby
from typing import Any

from graph_engine.model.edge_projection import project_edge_record

from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge,
    SemanticGraph,
)


def _canonical_json(payload: Any) -> str:
    return json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def deterministic_id(namespace: str, payload: Any, length: int = 20) -> str:
    digest = hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()
    return f"{namespace}:{digest[:length]}"


def edge_payload(edge: SemanticEdge) -> dict[str, Any]:
    return project_edge_record(edge)


def edge_fingerprint(edge: SemanticEdge) -> str:
    return deterministic_id("edge", edge_payload(edge), length=24)


def _sort_graph_records(records, prefix):
    """Preserve the legacy total key, encoding only tied primary keys.

    Every record is still encoded by the final canonical payload hash.
    For non-plain-string identity fields retain the legacy eager ordering;
    direct construction of the public mutable model need not validate IDs.
    """
    keyed = [(prefix(record), record) for record in records]
    if any(type(value) is not str for key, _ in keyed for value in key):
        return sorted(records, key=lambda record: (*prefix(record), _canonical_json(record)))

    keyed.sort(key=lambda pair: pair[0])
    ordered = []
    for _, group in groupby(keyed, key=lambda pair: pair[0]):
        rows = [record for _, record in group]
        if len(rows) > 1:
            rows.sort(key=_canonical_json)
        ordered.extend(rows)
    return ordered


def graph_fingerprint(graph: SemanticGraph) -> str:
    """Return a content fingerprint independent of insertion ordering."""

    payload = graph.to_dict()
    payload["nodes"] = _sort_graph_records(
        payload["nodes"], lambda value: (value["id"], value["type"]),
    )
    payload["edges"] = _sort_graph_records(
        payload["edges"], lambda value: (value["source"], value["target"], value["relation"]),
    )
    return deterministic_id("graph", payload, length=32)
