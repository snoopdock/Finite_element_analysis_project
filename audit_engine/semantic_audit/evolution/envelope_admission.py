"""R3e.2: explicitly anchored, non-executing admission of one envelope chain.

A returned record is correspondence evidence, not a capability. Digest
approval and the supplied population are caller premises, not authentication.
No legacy plan conversion, graph computation, verification, rule evaluation,
memory write, or lifecycle transition is performed here.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json

from audit_engine.semantic_audit.findings.models import AuditFinding
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis.identity import deterministic_id
from audit_engine.semantic_audit.graph.analysis.results import GraphAnalysisResult
from audit_engine.semantic_audit.rules.models import SemanticAuditRule
from audit_engine.semantic_audit.verification.integrity import validate_receipt_identity
from audit_engine.semantic_audit.verification.models import VerificationContext, VerificationObligation
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt
from .envelope_archive import LIMIT as ARCHIVE_LIMIT, read_archive
from .envelope_link import FLAGS, digest_text
from .envelope_planning import assess_envelope_requirements
from .replay import ReplaySelectionMode

REQUEST_SCHEMA = "semantic_envelope_admission_request/v1"
ADMISSION_SCHEMA = "semantic_envelope_admission/v1"
POLICY = "bounded_envelope_chain_admission/v1"
MAX_REQUEST_BYTES = 16 * 1024 * 1024
AUTHORITY_FLAGS = (*FLAGS, "execution_authorized", "currentness_established")


class EnvelopeAdmissionError(ordered.OrderedBindingError):
    """Refused admission; no operational side effects or partial capability."""


def _require(condition, reason):
    if not condition:
        raise EnvelopeAdmissionError(reason)


@dataclass(frozen=True)
class EnvelopeAdmissionRecord:
    """Immutable historical admission projection, never a dispatchable plan."""

    request_bytes: bytes
    admission_bytes: bytes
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
    def admission_sha256(self):
        return v2.sha256(self.admission_bytes)

    def to_dict(self):
        return json.loads(self.admission_bytes)


def _chain(artifacts, obligation, rule, selection_mode, graph, context):
    _require(type(artifacts) in (tuple, list) and 1 <= len(artifacts) <= 3,
             "admission_population_scope")
    by_kind = {}
    ids = set()
    for item in artifacts:
        kind = type(item)
        _require(kind in (GraphAnalysisResult, VerificationReceipt, AuditFinding),
                 "admission_artifact_type")
        _require(kind not in by_kind, "admission_population_shape")
        key = (item.analysis_id if kind is GraphAnalysisResult else
               item.receipt_id if kind is VerificationReceipt else item.finding_id)
        _require(type(key) is str and bool(key.strip()) and key not in ids,
                 "admission_artifact_alias")
        ids.add(key)
        by_kind[kind] = item
    old = by_kind.get(GraphAnalysisResult)
    receipt = by_kind.get(VerificationReceipt)
    finding = by_kind.get(AuditFinding)
    _require(old is not None and old.semantic_context == context,
             "admission_analysis_scope")
    if receipt is None:
        _require(obligation is None and selection_mode is None and finding is None and rule is None,
                 "admission_chain_scope")
    else:
        _require(type(obligation) is VerificationObligation and
                 type(selection_mode) is ReplaySelectionMode, "admission_obligation_scope")
        _require(obligation.obligation_id not in ids, "admission_artifact_alias")
        try:
            VerificationContext(old, graph).validate_obligation_binding(obligation)
            validate_receipt_identity(receipt, obligation)
        except (ValueError, TypeError, AttributeError) as exc:
            raise EnvelopeAdmissionError("admission_obligation_binding") from exc
        allowed = obligation.requested_verifier_ids
        _require(bool(allowed) and len(allowed) == len(set(allowed)) and
                 all(type(x) is str and bool(x.strip()) for x in allowed) and
                 receipt.verifier_id in allowed and
                 type(receipt.verifier_version) is str and bool(receipt.verifier_version.strip()),
                 "admission_verifier_scope")
        _require(receipt.schema_version == "semantic_verification_receipt/v1" and
                 len(receipt.evidence_ids) == len(set(receipt.evidence_ids)),
                 "admission_receipt_shape")
        if selection_mode is ReplaySelectionMode.OBSERVATION_SEMANTICS:
            chosen = [o for o in old.observations if o.observation_id in obligation.observation_ids]
            _require(len(chosen) == 1 and len(chosen[0].evidence_ids) == 1 and
                     set(chosen[0].evidence_ids) == set(obligation.evidence_ids),
                     "admission_selection_scope")
        elif selection_mode is ReplaySelectionMode.ANALYSIS_SCOPE:
            _require(set(obligation.observation_ids) == {o.observation_id for o in old.observations} and
                     set(obligation.evidence_ids) == {e.evidence_id for e in old.evidence},
                     "admission_selection_scope")
        else:
            _require(selection_mode is ReplaySelectionMode.EXACT_IDS, "admission_selection_scope")
        if finding is None:
            _require(rule is None, "admission_rule_scope")
        else:
            _require(type(rule) is SemanticAuditRule, "admission_rule_scope")
            identity = {k: getattr(finding, k) for k in (
                "rule_id", "rule_version", "receipt_id", "obligation_id",
                "graph_fingerprint", "semantic_context_fingerprint")}
            _require(finding.schema_version == "semantic_audit_finding/v1" and
                     finding.finding_id == deterministic_id("finding", identity, length=24) and
                     (finding.rule_id, finding.rule_version) == (rule.rule_id, rule.version) and
                     finding.receipt_id == receipt.receipt_id and
                     finding.obligation_id == obligation.obligation_id and
                     finding.graph_fingerprint == receipt.graph_fingerprint and
                     finding.semantic_context_fingerprint == receipt.semantic_context_fingerprint and
                     finding.evidence_ids == receipt.evidence_ids and
                     rule.obligation_type == obligation.obligation_type and
                     (finding.title, finding.message, finding.severity) ==
                     (rule.title, rule.finding_message, rule.severity.value),
                     "admission_finding_binding")
    # Identity and declared linkage only; neither historical rule evaluation
    # nor receipt/finding provenance authentication is claimed.
    return tuple(x for x in (old, receipt, finding) if x is not None)


def build_admission_request(*, artifacts, obligation=None, rule=None, selection_mode=None,
                            archive_raw, expected_archive_sha256, expected_link_sha256,
                            expected_predecessor_sha256, expected_requirements_sha256,
                            mode, query, predecessor_graph, predecessor_context,
                            successor_graph, successor_context, backend, producer_revision):
    """Canonical proposal for independent approval, not approval itself."""
    try:
        _require(type(mode) is str and mode in ("ordered", "canonical"), "admission_mode")
        for ctx in (predecessor_context, successor_context):
            _require(type(ctx) is v2.SemanticContext and ctx.schema_version == "semantic_context/v1"
                     and ctx.analysis_contract_version == canonical.BASE_CONTEXT, "admission_context")
        _require(type(archive_raw) is bytes and len(archive_raw) <= ARCHIVE_LIMIT,
                 "admission_archive_shape")
        _require(all(digest_text(x) for x in (expected_archive_sha256, expected_link_sha256,
                 expected_predecessor_sha256, expected_requirements_sha256)), "admission_anchor_shape")
        _require(v2.sha256(archive_raw) == expected_archive_sha256, "admission_archive_digest")
        before = ordered.declared_binding(predecessor_graph, query, semantic_context=predecessor_context,
                                          backend=backend, producer_revision=producer_revision)
        after = ordered.declared_binding(successor_graph, query, semantic_context=successor_context,
                                         backend=backend, producer_revision=producer_revision)
        ctx = canonical.canonical_context(predecessor_context) if mode == "canonical" else predecessor_context
        chain = _chain(artifacts, obligation, rule, selection_mode, predecessor_graph, ctx)
        raw = v2._wire({
            "schema": REQUEST_SCHEMA, "policy": POLICY, "mode": mode,
            "predecessor_scope": before, "successor_scope": after,
            "intent_sha256": v2.sha256(v2.seal_intent(query)),
            "expected_archive_sha256": expected_archive_sha256,
            "expected_link_sha256": expected_link_sha256,
            "expected_predecessor_sha256": expected_predecessor_sha256,
            "expected_requirements_sha256": expected_requirements_sha256,
            "target_analysis_id": chain[0].analysis_id,
            "artifacts": [item.to_dict() for item in chain],
            "obligation": None if obligation is None else obligation.to_dict(),
            "rule": None if rule is None else rule.to_dict(),
            "selection_mode": None if selection_mode is None else selection_mode.value,
            **{flag: False for flag in AUTHORITY_FLAGS},
        })
        _require(len(raw) <= MAX_REQUEST_BYTES, "admission_request_size")
        return raw
    except EnvelopeAdmissionError:
        raise
    except (ValueError, TypeError, AttributeError, KeyError, RecursionError, UnicodeError) as exc:
        raise EnvelopeAdmissionError("admission_request_invalid") from exc


def admit_envelope_request(*, expected_request_sha256, artifacts, obligation=None, rule=None,
                           selection_mode=None, archive_raw, expected_archive_sha256,
                           expected_link_sha256, expected_predecessor_sha256,
                           expected_requirements_sha256, mode, query, predecessor_graph,
                           predecessor_context, successor_graph, successor_context,
                           backend, producer_revision):
    """Reconstruct approved request and requirements from raw evidence.

    All four content anchors and the request digest must be independently
    supplied. No caller-created checked dataclass or executable plan accepted.
    """
    scope = dict(mode=mode, query=query, predecessor_graph=predecessor_graph,
                 predecessor_context=predecessor_context, successor_graph=successor_graph,
                 successor_context=successor_context, backend=backend, producer_revision=producer_revision)
    anchors = dict(expected_archive_sha256=expected_archive_sha256,
                   expected_link_sha256=expected_link_sha256,
                   expected_predecessor_sha256=expected_predecessor_sha256)
    proposal = dict(artifacts=artifacts, obligation=obligation, rule=rule, selection_mode=selection_mode,
                    archive_raw=archive_raw, expected_requirements_sha256=expected_requirements_sha256,
                    **anchors, **scope)
    _require(digest_text(expected_request_sha256), "admission_request_anchor")
    request = build_admission_request(**proposal)
    _require(v2.sha256(request) == expected_request_sha256, "admission_request_digest")
    value = json.loads(request)
    try:
        checked = read_archive(archive_raw, **anchors, **scope)
        _require(all(getattr(checked, flag) is False for flag in FLAGS), "admission_archive_authority")
        link = json.loads(checked.transition.link_bytes)
        predecessor = json.loads(checked.transition.predecessor_raw)
        if mode == "canonical":
            predecessor = predecessor["ordered_capture"]
        prior = predecessor["capture"]["result"]
        _require(v2._wire(prior) == v2._wire(value["artifacts"][0]) and
                 link["predecessor"]["analysis_alias"] == value["target_analysis_id"],
                 "admission_historical_result")
        requirements = assess_envelope_requirements(
            artifacts=artifacts, target_analysis_id=value["target_analysis_id"],
            archive_raw=archive_raw, **anchors, **scope)
        required = requirements.to_dict()
        _require(requirements.requirement_sha256 == expected_requirements_sha256 and
                 v2.sha256(v2._wire(required)) == expected_requirements_sha256,
                 "admission_requirements_digest")
        _require(all(getattr(requirements, flag) is False and required[flag] is False
                     for flag in AUTHORITY_FLAGS), "admission_requirements_authority")
        _require(required["target_correspondence"] == "historical_correspondence" and
                 required["archive_sha256"] == expected_archive_sha256 and
                 required["transition_status"] == checked.transition.status and
                 required["predecessor_descriptor"] == link["predecessor"] and
                 required["predecessor_scope_sha256"] == v2.sha256(v2._wire(value["predecessor_scope"])) and
                 required["successor_scope_sha256"] == v2.sha256(v2._wire(value["successor_scope"])),
                 "admission_requirements_scope")
        ids = [x[key] for x, key in zip(value["artifacts"],
               ("analysis_id", "receipt_id", "finding_id"))]
        rows = required["requirements"]
        by_id = {row["artifact_id"]: row for row in rows}
        _require(len(rows) == len(by_id) == len(ids) and set(by_id) == set(ids),
                 "admission_requirements_population")
        for i, key in enumerate(ids):
            row = by_id[key]
            _require(row["artifact_sha256"] == v2.sha256(v2._wire(value["artifacts"][i])) and
                     row["prerequisite_artifact_ids"] == ([] if i == 0 else [ids[i-1]]) and
                     row["validity_floor"] in ("stale", "recheck_required"),
                     "admission_requirements_binding")
        _require(not required["unresolved_upstream_ids"], "admission_unresolved_prerequisite")
        successor_status = None
        if checked.transition.successor_raw is not None:
            successor = json.loads(checked.transition.successor_raw)
            if mode == "canonical":
                successor = successor["ordered_capture"]
            successor_status = successor["capture"]["result"]["status"]
        # Detect persistent mutation during correspondence checks. This is
        # not a concurrent mutation isolation or untrusted-process guarantee.
        _require(build_admission_request(**proposal) == request, "admission_request_changed")
        record = v2._wire({
            "schema": ADMISSION_SCHEMA, "policy": POLICY,
            "disposition": "admitted_historical_correspondence",
            "request_sha256": expected_request_sha256,
            "archive_sha256": expected_archive_sha256,
            "link_sha256": expected_link_sha256,
            "predecessor_sha256": expected_predecessor_sha256,
            "requirements_sha256": expected_requirements_sha256,
            "transition_status": checked.transition.status,
            "successor_analysis_status": successor_status,
            "predecessor_descriptor": link["predecessor"],
            "successor_descriptor": link["successor"],
            "requirements": required,
            "population_scope": "explicit_one_analysis_optional_receipt_and_finding",
            "downstream_provenance": "unqualified",
            **{flag: False for flag in AUTHORITY_FLAGS},
        })
        return EnvelopeAdmissionRecord(request, record)
    except EnvelopeAdmissionError:
        raise
    except (ValueError, TypeError, AttributeError, KeyError, IndexError, RecursionError, UnicodeError) as exc:
        raise EnvelopeAdmissionError("admission_correspondence_invalid") from exc
