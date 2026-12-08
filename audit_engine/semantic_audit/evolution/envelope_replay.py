"""Explicit fresh replay of approved envelope evidence, never automatic admission."""
from __future__ import annotations

from dataclasses import dataclass
import json

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from .envelope_catalog import EnvelopeEvidenceCatalog, EnvelopeEntry
from .ordered_admission import read_ordered
from .canonical_admission import read_canonical

SCHEMA = "semantic_envelope_replay/v1"


@dataclass(frozen=True)
class EnvelopeReplay:
    """Detached link and optional fresh successor bytes; no lifecycle authority."""
    status: str
    link_bytes: bytes
    successor_raw: bytes | None
    publication_authorized: bool = False
    reuse_authorized: bool = False
    producer_authenticated: bool = False
    planning_authorized: bool = False
    incremental_coverage_established: bool = False

    @property
    def link_sha256(self):
        return v2.sha256(self.link_bytes)

    @property
    def succeeded(self):
        return self.status == "replayed"


def _context(context):
    ordered.require(type(context) is v2.SemanticContext and
                    context.schema_version == "semantic_context/v1" and
                    context.analysis_contract_version == canonical.BASE_CONTEXT,
                    "replay_context_scope")


def _identity(entry):
    return {key: getattr(entry, key) for key in (
        "mode", "envelope_sha256", "source_binding_sha256", "computation_sha256",
        "receipt_sha256", "attempt_id", "analysis_alias", "result_sha256")}


def _predecessor_intent(entry):
    frame = json.loads(entry.raw)
    nested = frame["ordered_capture"] if entry.mode == "canonical" else frame
    cap = nested["capture"]
    intent = v2._wire(cap["intent"])
    _, plan = v2.read_intent(intent, cap["receipt"]["intent_envelope_sha256"])
    request = cap["intent"]["request"]
    # Preserve the original request, including omitted/defaulted fields.
    # read_intent's normalized query is deliberately not substituted here.
    query = v2.GraphQuery(request["query_id"], request["query_type"],
                          request["source_entities"], request["constraints"])
    ordered.require(v2.seal_intent(query) == intent, "replay_request_roundtrip")
    return query, plan, intent, cap["receipt"]["analysis_status"]


def replay_envelope(catalog, *, predecessor_sha256, mode, query, predecessor_graph,
                    predecessor_context, successor_graph, successor_context,
                    backend, producer_revision):
    """Check predecessor, then freshly execute the same policy and original intent.

    Backend and declared producer revision must match the admitted predecessor.
    The successor base semantic context is explicit. No arbitrary policy or
    cross-backend/version transport. Invalid scope raises OrderedBindingError;
    execution exceptions propagate, never becoming computational absence.
    """
    require = ordered.require
    require(type(catalog) is EnvelopeEvidenceCatalog, "replay_catalog_scope")
    _context(predecessor_context)
    _context(successor_context)
    before_args = dict(expected_sha256=predecessor_sha256, mode=mode,
                       graph=predecessor_graph, query=query,
                       semantic_context=predecessor_context, backend=backend,
                       producer_revision=producer_revision)
    prior = catalog.read(**before_args)
    restored, plan, intent, status = _predecessor_intent(prior)
    require(v2.seal_intent(query) == intent, "replay_request_changed")
    require(status in ("completed", "no_match"), "replay_predecessor_incomplete")
    next_args = dict(graph=successor_graph, query=restored,
                     semantic_context=successor_context, backend=backend,
                     producer_revision=producer_revision)
    # Validate the entire successor representation before reporting absence.
    scope = ordered.declared_binding(**next_args)
    scope_raw = v2._wire(scope)
    require(scope["intent_envelope_sha256"] == v2.sha256(intent) and
            scope["effective_intent_sha256"] == plan.intent_sha256, "replay_intent_scope")
    successor_raw = None
    successor = None
    if not successor_graph.has_node(plan.source):
        outcome = "source_absent"
    elif plan.target is not None and not successor_graph.has_node(plan.target):
        outcome = "target_absent"
    else:
        if prior.mode == "canonical":
            successor_raw = canonical.capture_canonical(**next_args)
            checked = read_canonical(successor_raw, expected_sha256=v2.sha256(successor_raw),
                                     **next_args)
            source, computation = checked.source_binding_sha256, checked.computation_sha256
            capture = checked.ordered.capture
        else:
            successor_raw = ordered.capture_ordered(**next_args)
            checked = read_ordered(successor_raw, expected_sha256=v2.sha256(successor_raw),
                                   **next_args)
            source = computation = checked.binding_sha256
            capture = checked.capture
        receipt = json.loads(capture.receipt_bytes)
        require(capture.intent_bytes == intent and receipt["intent_sha256"] == plan.intent_sha256,
                "replay_successor_intent")
        require(receipt["attempt_id"] != prior.attempt_id and
                checked.envelope_sha256 != prior.envelope_sha256 and
                capture.receipt_sha256 != prior.receipt_sha256, "replay_attempt_reused")
        require(source == v2.sha256(scope_raw), "replay_successor_scope")
        require(not checked.publication_authorized and not checked.reuse_authorized and
                not checked.producer_authenticated, "replay_successor_authority")
        require(receipt["analysis_status"] in ("completed", "no_match", "incomplete"),
                "replay_successor_status")
        successor = EnvelopeEntry(prior.mode, checked.envelope_sha256, source, computation,
                                  capture.receipt_sha256, receipt["attempt_id"],
                                  receipt["legacy_analysis_id"], receipt["result_sha256"],
                                  successor_raw)
        outcome = "incomplete" if receipt["analysis_status"] == "incomplete" else "replayed"
    # End-point guard of both sides, including the original supplied query.
    require(catalog.read(**before_args) == prior, "replay_predecessor_changed")
    require(v2.seal_intent(query) == intent and v2.seal_intent(restored) == intent,
            "replay_request_changed")
    require(v2._wire(ordered.declared_binding(**next_args)) == scope_raw,
            "replay_successor_scope_changed")
    link = v2._wire({"schema": SCHEMA, "mode": prior.mode, "status": outcome,
                     "predecessor": _identity(prior), "successor": (
                         _identity(successor) if successor is not None else None),
                     "successor_scope": scope,
                     "successor_scope_sha256": v2.sha256(scope_raw),
                     "intent_envelope_sha256": v2.sha256(intent),
                     "effective_intent_sha256": plan.intent_sha256,
                     "publication_authorized": False, "reuse_authorized": False,
                     "producer_authenticated": False, "planning_authorized": False,
                     "incremental_coverage_established": False})
    return EnvelopeReplay(outcome, link, successor_raw)
