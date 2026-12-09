"""R3e.3: explicitly anchored, non-executing successor dispatch preparation.

No legacy scheduler, capture, replay, verification, rule evaluation or publication.
A preparation record is a diagnostic projection, not an execution capability.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis.results import GraphAnalysisResult
from audit_engine.semantic_audit.verification.models import VerificationContext, VerificationObligation
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt
from audit_engine.semantic_audit.verification.verifier import VerifierDescriptor
from .envelope_admission import AUTHORITY_FLAGS, admit_envelope_request, build_admission_request
from .envelope_archive import read_archive
from .envelope_link import digest_text
from .ordered_admission import read_ordered
from .canonical_admission import read_canonical
from .intent_execution import _materialize
from .replay import ReplaySelectionMode

REQUEST_SCHEMA = "semantic_envelope_preparation_request/v1"
PREPARATION_SCHEMA = "semantic_envelope_preparation/v1"
POLICY = "bounded_policy_preserving_preparation/v1"
LIMIT = 16 * 1024 * 1024


class EnvelopePreparationError(ordered.OrderedBindingError):
    """Refused request or inconsistent correspondence."""


def _require(ok, reason):
    if not ok:
        raise EnvelopePreparationError(reason)


@dataclass(frozen=True)
class EnvelopePreparationRecord:
    request_bytes: bytes
    preparation_bytes: bytes
    publication_authorized: bool = field(default=False, init=False)
    reuse_authorized: bool = field(default=False, init=False)
    producer_authenticated: bool = field(default=False, init=False)
    planning_authorized: bool = field(default=False, init=False)
    incremental_coverage_established: bool = field(default=False, init=False)
    execution_authorized: bool = field(default=False, init=False)
    currentness_established: bool = field(default=False, init=False)

    @property
    def request_sha256(self):
        return v2.sha256(self.request_bytes)

    @property
    def preparation_sha256(self):
        return v2.sha256(self.preparation_bytes)

    def to_dict(self):
        return json.loads(self.preparation_bytes)


def _descriptor(descriptor, obligation):
    if obligation is None:
        _require(descriptor is None, "preparation_unexpected_verifier")
        return None
    _require(type(descriptor) is VerifierDescriptor, "preparation_descriptor_type")
    types = descriptor.supported_obligation_types
    _require(type(descriptor.verifier_id) is str and bool(descriptor.verifier_id.strip())
             and type(descriptor.version) is str and bool(descriptor.version.strip())
             and type(types) is tuple and bool(types)
             and all(type(t) is str and bool(t.strip()) for t in types)
             and len(types) == len(set(types)), "preparation_descriptor_shape")
    return {"verifier_id": descriptor.verifier_id, "version": descriptor.version,
            "supported_obligation_types": list(types)}


def build_preparation_request(*, expected_admission_request_sha256, expected_admission_sha256,
                              expected_successor_envelope_sha256, expected_successor_result_sha256,
                              descriptor=None, **admission_inputs):
    """Build a proposal, not independent approval or executable authority.

    The descriptor is an explicitly supplied value, not an authenticated
    registry entry. Its exact bytes are committed; runtime registry/version
    correspondence must be checked again at a separate execution boundary.
    """
    try:
        _require(digest_text(expected_admission_request_sha256)
                 and digest_text(expected_admission_sha256), "preparation_admission_anchor")
        _require((expected_successor_envelope_sha256 is None and expected_successor_result_sha256 is None)
                 or (digest_text(expected_successor_envelope_sha256)
                     and digest_text(expected_successor_result_sha256)), "preparation_successor_anchor")
        raw = build_admission_request(**admission_inputs)
        _require(v2.sha256(raw) == expected_admission_request_sha256, "preparation_admission_request")
        proposal = v2._wire({
            "schema": REQUEST_SCHEMA, "policy": POLICY,
            "admission_request_sha256": expected_admission_request_sha256,
            "admission_sha256": expected_admission_sha256,
            "archive_sha256": admission_inputs["expected_archive_sha256"],
            "link_sha256": admission_inputs["expected_link_sha256"],
            "predecessor_sha256": admission_inputs["expected_predecessor_sha256"],
            "requirements_sha256": admission_inputs["expected_requirements_sha256"],
            "successor_envelope_sha256": expected_successor_envelope_sha256,
            "successor_result_sha256": expected_successor_result_sha256,
            "selection_mode": json.loads(raw)["selection_mode"],
            "verifier_descriptor": _descriptor(descriptor, admission_inputs.get("obligation")),
            **{flag: False for flag in AUTHORITY_FLAGS},
        })
        _require(len(proposal) <= LIMIT, "preparation_request_size")
        return proposal
    except EnvelopePreparationError:
        raise
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError, UnicodeError) as exc:
        raise EnvelopePreparationError("preparation_request_invalid") from exc


def _successor(inputs, admitted):
    scope = {k: inputs[k] for k in ("mode", "query", "predecessor_graph", "predecessor_context",
              "successor_graph", "successor_context", "backend", "producer_revision")}
    anchors = {k: inputs[k] for k in ("expected_archive_sha256", "expected_link_sha256",
                                        "expected_predecessor_sha256")}
    checked = read_archive(inputs["archive_raw"], **anchors, **scope)
    link = json.loads(checked.transition.link_bytes)
    _require(link["successor"] == admitted["successor_descriptor"] and
             checked.transition.status == admitted["transition_status"], "preparation_link_binding")
    if checked.transition.successor_raw is None:
        _require(link["successor"] is None, "preparation_successor_binding")
        return None, None
    args = dict(graph=scope["successor_graph"], query=scope["query"],
                semantic_context=scope["successor_context"], backend=scope["backend"],
                producer_revision=scope["producer_revision"])
    raw = checked.transition.successor_raw
    expected = link["successor"]
    if scope["mode"] == "canonical":
        correspondence = read_canonical(raw, expected_sha256=expected["envelope_sha256"], **args)
        cap = correspondence.ordered.capture
        graph = canonical.normalize_graph(args["graph"])
        context = canonical.canonical_context(args["semantic_context"])
    else:
        correspondence = read_ordered(raw, expected_sha256=expected["envelope_sha256"], **args)
        cap = correspondence.capture
        graph, context = args["graph"], args["semantic_context"]
    result, _, _ = _materialize(cap, graph, context)
    _require(type(result) is GraphAnalysisResult and
             v2.sha256(v2._wire(result.to_dict())) == expected["result_sha256"] and
             v2._wire(result.to_dict()) == cap.result_bytes and
             result.status.value == admitted["successor_analysis_status"],
             "preparation_successor_binding")
    return result, graph


def _select(old, new, obligation, mode, graph):
    """Bounded selection only; no legacy rebase, fallback or receipt creation."""
    observations = {o.observation_id: o for o in new.observations}
    evidence = {e.evidence_id for e in new.evidence}
    if len(observations) != len(new.observations) or len(evidence) != len(new.evidence):
        return None, "successor_alias_collision"
    if mode is ReplaySelectionMode.EXACT_IDS:
        obs, ev = obligation.observation_ids, obligation.evidence_ids
        if not set(obs) <= set(observations) or not set(ev) <= evidence:
            return None, "exact_selection_absent"
    elif mode is ReplaySelectionMode.OBSERVATION_SEMANTICS:
        chosen = [o for o in old.observations if o.observation_id in obligation.observation_ids]
        _require(len(chosen) == 1, "preparation_historical_selection")
        signature = lambda o: (o.subject_id, o.predicate, o.object_id)
        matches = [o for o in new.observations if signature(o) == signature(chosen[0])]
        if not matches:
            return None, "semantic_selection_absent"
        if len(matches) != 1 or len(matches[0].evidence_ids) != 1:
            return None, "semantic_selection_ambiguous"
        obs, ev = (matches[0].observation_id,), tuple(matches[0].evidence_ids)
    elif mode is ReplaySelectionMode.ANALYSIS_SCOPE:
        obs = tuple(o.observation_id for o in new.observations)
        ev = tuple(e.evidence_id for e in new.evidence)
    else:
        raise EnvelopePreparationError("preparation_selection_mode")
    if not set(ev) <= evidence:
        return None, "successor_evidence_absent"
    try:
        candidate = VerificationObligation.from_analysis_result(
            new, obligation_type=obligation.obligation_type, observation_ids=obs,
            evidence_ids=ev, requested_verifier_ids=obligation.requested_verifier_ids,
            parameters=obligation.parameters)
        VerificationContext(new, graph).validate_obligation_binding(candidate)
    except ValueError:
        return None, "successor_obligation_binding"
    _require(candidate.obligation_type == obligation.obligation_type
             and candidate.requested_verifier_ids == obligation.requested_verifier_ids
             and v2._wire(dict(candidate.parameters)) == v2._wire(dict(obligation.parameters))
             and candidate.observation_ids == tuple(obs) and candidate.evidence_ids == tuple(ev),
             "preparation_selection_changed")
    return candidate, None


def prepare_envelope_dispatch(*, expected_preparation_request_sha256,
                              expected_admission_request_sha256, expected_admission_sha256,
                              expected_successor_envelope_sha256, expected_successor_result_sha256,
                              descriptor=None, **admission_inputs):
    """Reconstruct correspondence and prepare only a successor-bound candidate.

    All independent anchors are premises. No registry or verifier is invoked.
    Every submitted historical responsibility remains unresolved, including
    rows whose successor candidate has been prepared.
    """
    proposal = dict(expected_admission_request_sha256=expected_admission_request_sha256,
                    expected_admission_sha256=expected_admission_sha256,
                    expected_successor_envelope_sha256=expected_successor_envelope_sha256,
                    expected_successor_result_sha256=expected_successor_result_sha256,
                    descriptor=descriptor, **admission_inputs)
    _require(digest_text(expected_preparation_request_sha256), "preparation_request_anchor")
    request = build_preparation_request(**proposal)
    _require(v2.sha256(request) == expected_preparation_request_sha256, "preparation_request_digest")
    try:
        admission = admit_envelope_request(expected_request_sha256=expected_admission_request_sha256,
                                           **admission_inputs)
        _require(admission.admission_sha256 == expected_admission_sha256
                 and admission.request_sha256 == expected_admission_request_sha256,
                 "preparation_admission_digest")
        admitted = admission.to_dict()
        _require(all(getattr(admission, f) is False and admitted[f] is False for f in AUTHORITY_FLAGS),
                 "preparation_admission_authority")
        declared = admitted["successor_descriptor"]
        _require((None if declared is None else declared["envelope_sha256"]) ==
                 expected_successor_envelope_sha256 and
                 (None if declared is None else declared["result_sha256"]) ==
                 expected_successor_result_sha256, "preparation_successor_anchor_mismatch")
        successor, graph = _successor(admission_inputs, admitted)
        obligation = admission_inputs.get("obligation")
        candidate = None
        reason = None
        if successor is None:
            reason = admitted["transition_status"]
        elif successor.status.value != "completed":
            reason = "successor_" + successor.status.value
        elif obligation is not None:
            receipt = next(x for x in admission_inputs["artifacts"] if type(x) is VerificationReceipt)
            if descriptor.verifier_id not in obligation.requested_verifier_ids:
                reason = "verifier_not_requested"
            elif (descriptor.verifier_id, descriptor.version) != (receipt.verifier_id, receipt.verifier_version):
                # Initial policy preserves the historical selected verifier
                # and version even if other IDs were also requested.
                reason = "historical_verifier_mismatch"
            elif obligation.obligation_type not in descriptor.supported_obligation_types:
                reason = "verifier_obligation_unsupported"
            else:
                old = next(x for x in admission_inputs["artifacts"] if type(x) is GraphAnalysisResult)
                candidate, reason = _select(old, successor, obligation,
                                             admission_inputs["selection_mode"], graph)
        rows = []
        for row in admitted["requirements"]["requirements"]:
            kind = row["artifact_type"]
            if kind == "analysis":
                row_reason = (admitted["transition_status"] if successor is None else
                              "successor_" + successor.status.value if successor.status.value != "completed"
                              else None)
                status = "blocked" if row_reason else "successor_materialized"
            elif kind == "verification_receipt":
                row_reason = reason
                status = "blocked" if candidate is None else "obligation_prepared"
                _require(candidate is not None or row_reason is not None, "preparation_receipt_disposition")
            else:
                _require(kind == "finding", "preparation_artifact_kind")
                status, row_reason = "blocked", "fresh_receipt_and_rule_evaluation_required"
            rows.append({**row, "preparation_status": status, "preparation_reason": row_reason,
                         "responsibility_discharged": False})
        _require(build_preparation_request(**proposal) == request, "preparation_request_changed")
        value = v2._wire({
            "schema": PREPARATION_SCHEMA, "policy": POLICY,
            "request_sha256": expected_preparation_request_sha256,
            "admission_sha256": expected_admission_sha256,
            "admission_request_sha256": expected_admission_request_sha256,
            "transition_status": admitted["transition_status"],
            "successor_descriptor": declared,
            "successor_analysis_status": admitted["successor_analysis_status"],
            "successor_result": None if successor is None else successor.to_dict(),
            "selection_mode": json.loads(request)["selection_mode"],
            "verifier_descriptor": json.loads(request)["verifier_descriptor"],
            "descriptor_runtime_verified": False,
            "candidate_obligation": None if candidate is None else candidate.to_dict(),
            "candidate_obligation_sha256": None if candidate is None else v2.sha256(v2._wire(candidate.to_dict())),
            "disposition": ("blocked" if reason is not None else
                            "obligation_prepared" if candidate is not None else "analysis_materialized"),
            "block_reason": reason,
            "requirements": admitted["requirements"],
            "responsibilities": rows,
            "unresolved_artifact_ids": [row["artifact_id"] for row in rows],
            "downstream_provenance": "unqualified",
            **{flag: False for flag in AUTHORITY_FLAGS},
        })
        return EnvelopePreparationRecord(request, value)
    except EnvelopePreparationError:
        raise
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError, UnicodeError) as exc:
        raise EnvelopePreparationError("preparation_correspondence_invalid") from exc
