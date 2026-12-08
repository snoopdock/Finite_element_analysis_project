"""Explicit ordered-capture correspondence reader, not lifecycle admission."""
from __future__ import annotations

from dataclasses import dataclass
import json
import re

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from .intent_replay import CaptureAdmissionError, read_bundle


@dataclass(frozen=True)
class OrderedCorrespondence:
    envelope_sha256: str
    binding_sha256: str
    binding_bytes: bytes
    capture: v2.AnalysisCapture
    publication_authorized: bool = False
    reuse_authorized: bool = False
    producer_authenticated: bool = False


def read_ordered(raw, *, expected_sha256, graph, query, semantic_context, backend, producer_revision):
    """Check correspondence against independent digest and expected inputs.

    This does not admit a result to working memory, replay or a planner.
    """
    require = ordered.require
    require(type(raw) is bytes and len(raw) <= ordered.ENVELOPE_LIMIT, "envelope_size")
    require(type(expected_sha256) is str and re.fullmatch(r"[0-9a-f]{64}", expected_sha256)
            is not None and v2.sha256(raw) == expected_sha256, "envelope_digest")
    try:
        value = json.loads(raw)
        canonical = v2._wire(value)
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise ordered.OrderedBindingError("envelope_json") from exc
    require(canonical == raw, "envelope_noncanonical")
    require(type(value) is dict and set(value) == {"schema", "binding", "binding_sha256",
            "capture", "publication_authorized", "reuse_authorized", "producer_authenticated"} and
            value["schema"] == ordered.SCHEMA, "envelope_schema")
    require(all(value[k] is False for k in ("publication_authorized", "reuse_authorized",
                                          "producer_authenticated")), "authority_claim")
    expected = ordered.declared_binding(graph, query, semantic_context=semantic_context,
                                        backend=backend, producer_revision=producer_revision)
    binding_raw = v2._wire(value["binding"])
    require(binding_raw == v2._wire(expected) and
            value["binding_sha256"] == v2.sha256(binding_raw), "execution_binding")
    nested = value["capture"]
    require(type(nested) is dict and type(nested.get("receipt")) is dict, "nested_capture")
    receipt = nested["receipt"]
    try:
        cap = read_bundle(v2._wire(nested), expected_receipt_sha256=v2.sha256(v2._wire(receipt)),
                          predecessor_graph=graph, predecessor_context=semantic_context)
    except CaptureAdmissionError as exc:
        raise ordered.OrderedBindingError("nested_capture:" + str(exc)) from exc
    require(cap.intent_bytes == v2.seal_intent(query) and
            receipt["intent_envelope_sha256"] == expected["intent_envelope_sha256"] and
            receipt["intent_sha256"] == expected["effective_intent_sha256"] and
            receipt["context_sha256"] == expected["context_sha256"] and
            receipt["backend"] == expected["backend"] and receipt["python"] == expected["python"],
            "nested_execution_binding")
    return OrderedCorrespondence(expected_sha256, value["binding_sha256"], binding_raw, cap)
