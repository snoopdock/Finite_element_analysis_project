"""Check a canonical capture against its exact original source and normalized scope."""
from __future__ import annotations

from dataclasses import dataclass
import json
import re

from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from .ordered_admission import OrderedCorrespondence, read_ordered


@dataclass(frozen=True)
class CanonicalCorrespondence:
    envelope_sha256: str
    source_binding_sha256: str
    computation_sha256: str
    computation_bytes: bytes
    ordered: OrderedCorrespondence
    publication_authorized: bool = False
    reuse_authorized: bool = False
    producer_authenticated: bool = False


def read_canonical(raw, *, expected_sha256, graph, query, semantic_context, backend, producer_revision):
    """Strict correspondence, not artifact reuse, replay, or lifecycle admission."""
    require = ordered.require
    require(type(raw) is bytes and len(raw) <= canonical.ENVELOPE_LIMIT, "canonical_envelope_size")
    require(type(expected_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", expected_sha256)
            is not None and v2.sha256(raw) == expected_sha256, "canonical_envelope_digest")
    try:
        value = json.loads(raw)
        encoded = v2._wire(value)
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise ordered.OrderedBindingError("canonical_envelope_json") from exc
    require(encoded == raw, "canonical_envelope_noncanonical")
    require(type(value) is dict and set(value) == {"schema", "source_binding",
            "source_binding_sha256", "computation", "computation_sha256", "ordered_capture",
            "ordered_capture_sha256", "publication_authorized", "reuse_authorized",
            "producer_authenticated"} and value["schema"] == canonical.SCHEMA, "canonical_envelope_schema")
    require(all(value[k] is False for k in ("publication_authorized", "reuse_authorized",
                                           "producer_authenticated")), "canonical_authority_claim")
    source, expected, normalized, context, computation = canonical._scope(
        graph, query, semantic_context, backend, producer_revision)
    source_raw = v2._wire(expected)
    computation_raw = v2._wire(computation)
    require(v2._wire(value["source_binding"]) == source_raw and
            value["source_binding_sha256"] == v2.sha256(source_raw), "canonical_source_binding")
    require(v2._wire(value["computation"]) == computation_raw and
            value["computation_sha256"] == v2.sha256(computation_raw), "canonical_computation_binding")
    nested = v2._wire(value["ordered_capture"])
    require(value["ordered_capture_sha256"] == v2.sha256(nested), "canonical_nested_digest")
    correspondence = read_ordered(nested, expected_sha256=value["ordered_capture_sha256"],
                                  graph=normalized, query=query, semantic_context=context,
                                  backend=backend, producer_revision=producer_revision)
    require(correspondence.binding_bytes == v2._wire(computation["binding"]),
            "canonical_nested_binding")
    require(ordered.ordered_graph_bytes(graph) == source, "canonical_source_changed")
    current = ordered.declared_binding(graph, query, semantic_context=semantic_context,
                                      backend=backend, producer_revision=producer_revision)
    require(v2._wire(current) == source_raw, "canonical_source_scope_changed")
    return CanonicalCorrespondence(expected_sha256, value["source_binding_sha256"],
                                   value["computation_sha256"], computation_raw, correspondence)
