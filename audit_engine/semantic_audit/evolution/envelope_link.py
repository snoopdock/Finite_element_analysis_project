"""Independent correspondence reader for R3d.2 links; never executes a computation."""
from __future__ import annotations

from dataclasses import dataclass
import json
import re

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from .ordered_admission import read_ordered
from .canonical_admission import read_canonical

LINK_SCHEMA = "semantic_envelope_replay/v1"
LINK_LIMIT = 65536
FLAGS = ("publication_authorized", "reuse_authorized", "producer_authenticated",
         "planning_authorized", "incremental_coverage_established")


def digest_text(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def canonical_object(raw, limit, reason):
    ordered.require(type(raw) is bytes and len(raw) <= limit, reason + "_size")
    try:
        value = json.loads(raw)
        encoded = v2._wire(value)
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise ordered.OrderedBindingError(reason + "_json") from exc
    ordered.require(type(value) is dict and encoded == raw, reason + "_noncanonical")
    return value


@dataclass(frozen=True)
class VerifiedReplayLink:
    link_bytes: bytes
    predecessor_raw: bytes
    successor_raw: bytes | None
    status: str
    publication_authorized: bool = False
    reuse_authorized: bool = False
    producer_authenticated: bool = False
    planning_authorized: bool = False
    incremental_coverage_established: bool = False

    @property
    def link_sha256(self):
        return v2.sha256(self.link_bytes)


def _descriptor(raw, digest, mode, args):
    """Derive identity from strict envelope readers, not from link declarations."""
    if mode == "ordered":
        checked = read_ordered(raw, expected_sha256=digest, **args)
        source = computation = checked.binding_sha256
        capture = checked.capture
    else:
        checked = read_canonical(raw, expected_sha256=digest, **args)
        source, computation = checked.source_binding_sha256, checked.computation_sha256
        capture = checked.ordered.capture
    receipt = json.loads(capture.receipt_bytes)
    identity = {"mode": mode, "envelope_sha256": checked.envelope_sha256,
                "source_binding_sha256": source, "computation_sha256": computation,
                "receipt_sha256": capture.receipt_sha256, "attempt_id": receipt["attempt_id"],
                "analysis_alias": receipt["legacy_analysis_id"],
                "result_sha256": v2.sha256(capture.result_bytes)}
    ordered.require(not checked.publication_authorized and not checked.reuse_authorized
                    and not checked.producer_authenticated, "link_envelope_authority")
    return identity, capture.intent_bytes, receipt["analysis_status"]


def read_replay_link(link_raw, *, expected_link_sha256, predecessor_raw,
                     expected_predecessor_sha256, successor_raw, mode, query,
                     predecessor_graph, predecessor_context, successor_graph,
                     successor_context, backend, producer_revision):
    """External link and predecessor digest approvals are premises, not attestation.

    Reconstruct expected link bytes without calling replay, capture, or a
    planner. A self-consistent successor is bound by the approved link digest;
    this does not independently approve the successor as a lifecycle artifact.
    """
    require = ordered.require
    value = canonical_object(link_raw, LINK_LIMIT, "link")
    require(digest_text(expected_link_sha256) and v2.sha256(link_raw) == expected_link_sha256,
            "link_digest")
    require(digest_text(expected_predecessor_sha256), "link_predecessor_digest")
    require(type(mode) is str and mode in ("ordered", "canonical"), "link_mode")
    for ctx in (predecessor_context, successor_context):
        require(type(ctx) is v2.SemanticContext and ctx.schema_version == "semantic_context/v1"
                and ctx.analysis_contract_version == canonical.BASE_CONTEXT, "link_context_scope")
    require(set(value) == {"schema", "mode", "status", "predecessor", "successor",
                           "successor_scope", "successor_scope_sha256",
                           "intent_envelope_sha256", "effective_intent_sha256", *FLAGS}
            and value["schema"] == LINK_SCHEMA, "link_schema")
    require(value["mode"] == mode, "link_mode")
    require(all(value[k] is False for k in FLAGS), "link_authority")
    before = dict(graph=predecessor_graph, query=query, semantic_context=predecessor_context,
                  backend=backend, producer_revision=producer_revision)
    after = dict(graph=successor_graph, query=query, semantic_context=successor_context,
                 backend=backend, producer_revision=producer_revision)
    before_scope = v2._wire(ordered.declared_binding(**before))
    after_scope = ordered.declared_binding(**after)
    after_bytes = v2._wire(after_scope)
    intent = v2.seal_intent(query)
    _, plan = v2.read_intent(intent, v2.sha256(intent))
    prior, original, status = _descriptor(predecessor_raw, expected_predecessor_sha256, mode, before)
    require(original == intent and status in ("completed", "no_match"), "link_predecessor_intent_status")
    require(prior["source_binding_sha256"] == v2.sha256(before_scope), "link_predecessor_scope")
    require(v2._wire(value["predecessor"]) == v2._wire(prior), "link_predecessor_identity")
    successor = None
    if not successor_graph.has_node(plan.source):
        outcome = "source_absent"
    elif plan.target is not None and not successor_graph.has_node(plan.target):
        outcome = "target_absent"
    else:
        require(type(successor_raw) is bytes, "link_missing_successor")
        declared = value["successor"]
        require(type(declared) is dict and digest_text(declared.get("envelope_sha256")),
                "link_successor_identity")
        successor, actual_intent, actual_status = _descriptor(
            successor_raw, declared["envelope_sha256"], mode, after)
        require(actual_intent == intent and actual_status in ("completed", "no_match", "incomplete"),
                "link_successor_intent_status")
        require(successor["source_binding_sha256"] == v2.sha256(after_bytes), "link_successor_scope")
        require(all(successor[k] != prior[k] for k in ("attempt_id", "envelope_sha256", "receipt_sha256")),
                "link_attempt_reused")
        outcome = "incomplete" if actual_status == "incomplete" else "replayed"
    if successor is None:
        require(successor_raw is None and value["successor"] is None, "link_unexpected_successor")
    require(v2._wire(ordered.declared_binding(**before)) == before_scope and
            v2._wire(ordered.declared_binding(**after)) == after_bytes and
            v2.seal_intent(query) == intent, "link_scope_changed")
    expected = {"schema": LINK_SCHEMA, "mode": mode, "status": outcome, "predecessor": prior,
                "successor": successor, "successor_scope": after_scope,
                "successor_scope_sha256": v2.sha256(after_bytes),
                "intent_envelope_sha256": v2.sha256(intent),
                "effective_intent_sha256": plan.intent_sha256,
                **{k: False for k in FLAGS}}
    require(v2._wire(expected) == link_raw, "link_correspondence")
    return VerifiedReplayLink(link_raw, predecessor_raw, successor_raw, outcome)
