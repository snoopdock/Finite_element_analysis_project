"""Immutable decision-frame construction from independently verified admission.

A frame is a bounded decision-analysis context. It is not a finding-ledger
entry, a semantic acceptance, a solver choice, or remediation authorization.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Mapping

from audit_engine.semantic_audit.ae32c.admission_evaluator import (
    AdmissionEvaluation,
    evaluate_candidate_admission,
    verify_admission_evaluation,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    canonical_trust_json,
    verify_assessment_authorization_capability,
)
from audit_engine.semantic_audit.ae32c.graph_rule_candidate_assessment import (
    GraphRuleCandidateAssessmentError,
    VerifiedGraphRuleCandidateAssessment,
    _verify_candidate_set,
    verify_graph_rule_candidate_assessment_capability,
)
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    GraphRuleCandidateSet,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
    VerifiedSourceScopeInventory,
    verify_source_scope_receipt,
)


class DecisionFrameError(ValueError):
    """The supplied admission context cannot produce a verified decision frame."""


_DECISION_FRAME_CAPABILITY = object()
_FRAME_NON_CLAIMS = (
    "This frame is not an authoritative finding-ledger entry.",
    "A positive graph match establishes represented structure, not semantic truth.",
    "This frame does not establish scientific or FEM model correctness.",
    "This frame does not select a solver or establish solver correctness.",
    "This frame does not approve remediation, generate a patch, or authorize source mutation.",
)


@dataclass(frozen=True)
class DecisionFrame:
    """Canonical immutable frame, issued only by build_decision_frame."""

    decision_frame_id: str
    canonical_payload_json: str
    _verification_capability: object = field(
        repr=False, compare=False, init=False, default=None,
    )

    def payload(self) -> dict[str, Any]:
        value = json.loads(self.canonical_payload_json)
        if not isinstance(value, dict):
            raise DecisionFrameError("decision_frame_payload_not_object")
        return value


def verify_decision_frame(frame: DecisionFrame) -> bool:
    if (
        not isinstance(frame, DecisionFrame)
        or frame._verification_capability is not _DECISION_FRAME_CAPABILITY
    ):
        return False
    try:
        payload = frame.payload()
    except (TypeError, ValueError, json.JSONDecodeError):
        return False
    canonical = canonical_trust_json(payload).decode("utf-8")
    return (
        canonical == frame.canonical_payload_json
        and payload.get("schema") == "ae32c/decision-frame/v1"
        and canonical_digest(payload) == frame.decision_frame_id
    )


def _assessment_payload(
    assessment: VerifiedGraphRuleCandidateAssessment,
) -> dict[str, Any]:
    raw = assessment.assessment_payload_json
    if not isinstance(raw, str) or not raw:
        raise DecisionFrameError("verified_signed_assessment_payload_missing")
    try:
        payload = json.loads(raw)
    except (TypeError, ValueError) as exc:
        raise DecisionFrameError("verified_signed_assessment_payload_invalid") from exc
    if not isinstance(payload, dict):
        raise DecisionFrameError("verified_signed_assessment_payload_invalid")
    if canonical_trust_json(payload).decode("utf-8") != raw:
        raise DecisionFrameError("verified_signed_assessment_payload_not_canonical")
    digest_payload = {key: value for key, value in payload.items() if key != "assessment_sha256"}
    if (
        payload.get("assessment_sha256") != assessment.assessment_sha256
        or canonical_digest(digest_payload) != assessment.assessment_sha256
        or payload.get("candidate_id") != assessment.candidate_id
        or payload.get("candidate_set_sha256") != assessment.candidate_set_sha256
        or payload.get("claim_id") != assessment.claim_id
        or payload.get("decision") != assessment.decision
        or payload.get("rule_id") != assessment.rule_id
        or payload.get("rule_version") != assessment.rule_version
        or payload.get("rule_registry_sha256") != assessment.rule_registry_sha256
        or payload.get("coverage_manifest_id") != assessment.coverage_manifest_id
        or payload.get("coverage_manifest_sha256") != assessment.coverage_manifest_sha256
        or payload.get("coverage_registry_id") != assessment.coverage_registry_id
        or payload.get("coverage_registry_sha256") != assessment.coverage_registry_sha256
        or payload.get("rule_coverage_plan_sha256") != assessment.rule_coverage_plan_sha256
        or payload.get("projection_verification_id") != assessment.projection_verification_id
        or payload.get("policy_id") != assessment.policy_id
        or payload.get("scope_id") != assessment.scope_id
        or payload.get("source_snapshot_id") != assessment.source_snapshot_id
        or payload.get("graph_snapshot_v2_id") != assessment.graph_snapshot_v2_id
    ):
        raise DecisionFrameError("verified_signed_assessment_payload_binding_mismatch")
    return payload


def build_decision_frame(
    admission: AdmissionEvaluation,
    assessment: VerifiedGraphRuleCandidateAssessment,
    candidate_set: GraphRuleCandidateSet,
    source_scope_receipt: VerifiedSourceScopeInventory,
    *,
    now_epoch: int,
) -> DecisionFrame:
    """Build a deterministic frame only from verifier-issued, current admission inputs.

    This function is pure: it does not persist, mutate, rank, optimize, or apply
    any alternative. It recomputes admission at the supplied current epoch and
    requires exact equality with the evaluator-issued admission receipt.
    """
    if not verify_admission_evaluation(admission):
        raise DecisionFrameError("evaluator_issued_admission_receipt_required")
    if admission.outcome != "ADMITTED_WITHIN_DECLARED_SCOPE":
        raise DecisionFrameError("decision_frame_requires_admitted_candidate")
    if (
        not isinstance(assessment, VerifiedGraphRuleCandidateAssessment)
        or not verify_graph_rule_candidate_assessment_capability(assessment)
    ):
        raise DecisionFrameError("signed_consumer_verified_assessment_required")
    if not verify_assessment_authorization_capability(
        assessment.authorization, now_epoch=now_epoch,
    ):
        raise DecisionFrameError("assessment_authorization_not_current")
    if not isinstance(candidate_set, GraphRuleCandidateSet):
        raise DecisionFrameError("verified_candidate_set_required")
    try:
        _verify_candidate_set(candidate_set)
    except GraphRuleCandidateAssessmentError as exc:
        raise DecisionFrameError("candidate_set_verification_failed") from exc
    if not verify_source_scope_receipt(source_scope_receipt):
        raise DecisionFrameError("verifier_issued_source_scope_receipt_required")

    expected_admission = evaluate_candidate_admission(
        assessment, source_scope_receipt=source_scope_receipt,
        now_epoch=now_epoch,
    )
    if expected_admission != admission:
        raise DecisionFrameError("admission_receipt_does_not_match_current_inputs")
    if (
        assessment.candidate_set_sha256 != candidate_set.candidate_set_sha256
        or assessment.claim_id != candidate_set.claim.claim_id
        or assessment.scope_id != candidate_set.claim.scope_id
        or assessment.source_snapshot_id != candidate_set.claim.source_snapshot_id
        or assessment.rule_coverage_plan_sha256 != candidate_set.coverage_plan.plan_sha256
    ):
        raise DecisionFrameError("assessment_candidate_set_binding_mismatch")

    matching = [
        row for row in candidate_set.candidates
        if row.get("candidate_id") == assessment.candidate_id
    ]
    if len(matching) != 1:
        raise DecisionFrameError("assessed_candidate_missing_or_ambiguous")
    candidate = matching[0]
    assessment_payload = _assessment_payload(assessment)
    auth = assessment.authorization
    if (
        assessment_payload.get("assessor_id") != auth.assessor_id
        or assessment_payload.get("authority_id") != auth.authority_id
        or assessment_payload.get("policy_id") != auth.policy_id
        or assessment_payload.get("policy_version") != auth.policy_version
        or assessment_payload.get("policy_sha256") != auth.policy_sha256
        or assessment_payload.get("scope_definition_sha256") != auth.scope_definition_sha256
        or assessment_payload.get("scope_id") != auth.scope_id
        or candidate.get("rule_id") != assessment.rule_id
        or candidate.get("rule_version") != assessment.rule_version
        or candidate.get("rule_registry_sha256") != assessment.rule_registry_sha256
        or candidate.get("claim_id") != assessment.claim_id
        or candidate.get("source_snapshot_id") != assessment.source_snapshot_id
        or candidate.get("graph_snapshot_v2_id") != assessment.graph_snapshot_v2_id
        or candidate.get("projection_verification_id") != assessment.projection_verification_id
        or candidate.get("matched_subgraph_sha256") != assessment_payload.get("matched_subgraph_sha256")
        or candidate.get("match_id") != assessment_payload.get("match_id")
        or candidate.get("evaluation_sha256") != assessment_payload.get("evaluation_sha256")
    ):
        raise DecisionFrameError("signed_assessment_candidate_authority_binding_mismatch")
    allowed_evidence = {
        canonical_digest(dict(row))
        for row in candidate.get("source_references", [])
        if isinstance(row, Mapping)
    }
    if any(
        not isinstance(row, Mapping) or canonical_digest(dict(row)) not in allowed_evidence
        for row in assessment_payload.get("evidence_refs", [])
    ):
        raise DecisionFrameError("signed_assessment_evidence_not_bound_to_candidate")
    if (
        source_scope_receipt.claim_id != assessment.claim_id
        or source_scope_receipt.candidate_set_sha256 != assessment.candidate_set_sha256
        or source_scope_receipt.scope_id != assessment.scope_id
        or source_scope_receipt.scope_version != auth.scope_version
        or source_scope_receipt.scope_definition_sha256 != auth.scope_definition_sha256
        or source_scope_receipt.policy_id != auth.policy_id
        or source_scope_receipt.policy_sha256 != auth.policy_sha256
        or source_scope_receipt.repository_id != auth.repository_id
        or source_scope_receipt.rule_coverage_plan_sha256 != assessment.rule_coverage_plan_sha256
    ):
        raise DecisionFrameError("source_scope_receipt_assessment_binding_mismatch")

    payload: dict[str, Any] = {
        "schema": "ae32c/decision-frame/v1",
        "admission": {
            "outcome": admission.outcome,
            "admission_sha256": admission.admission_sha256,
            "reason_codes": list(admission.reason_codes),
        },
        "candidate": {
            "candidate_id": candidate["candidate_id"],
            "candidate_set_sha256": candidate_set.candidate_set_sha256,
            "rule_id": candidate["rule_id"],
            "rule_version": candidate["rule_version"],
            "rule_registry_sha256": candidate["rule_registry_sha256"],
            "severity": candidate["severity"],
            "claim_polarity": candidate["claim_polarity"],
            "evaluation_sha256": candidate["evaluation_sha256"],
            "match_id": candidate["match_id"],
            "matched_subgraph_sha256": candidate["matched_subgraph_sha256"],
            "bindings": candidate["bindings"],
            "matched_node_ids": candidate["node_ids"],
            "matched_edge_ids": candidate["edge_ids"],
            "required_evidence_kinds": candidate["required_evidence_kinds"],
            "required_coverage_dimensions": candidate["required_coverage_dimensions"],
            "source_references": candidate["source_references"],
            "limitations": candidate["limitations"],
        },
        "assessment": {
            "assessment_sha256": assessment.assessment_sha256,
            "decision": assessment.decision,
            "rationale": assessment_payload.get("rationale"),
            "evidence_refs": assessment_payload.get("evidence_refs", []),
            "conflicting_evidence_refs": assessment_payload.get("conflicting_evidence_refs", []),
            "unresolved_gaps": assessment_payload.get("unresolved_gaps", []),
            "assessor_id": auth.assessor_id,
            "signer_key_id": auth.signer_key_id,
            "authority_id": auth.authority_id,
            "policy_id": auth.policy_id,
            "policy_version": auth.policy_version,
            "policy_sha256": auth.policy_sha256,
        },
        "claim": {
            "claim_id": assessment.claim_id,
            "proposition_id": candidate["proposition_id"],
            "subject_id": candidate["subject_id"],
            "polarity": candidate["claim_polarity"],
            "severity": candidate["severity"],
        },
        "scope": {
            "scope_id": auth.scope_id,
            "scope_version": auth.scope_version,
            "scope_definition_sha256": auth.scope_definition_sha256,
            "include_paths": list(auth.scope_include_paths),
            "exclude_paths": list(auth.scope_exclude_paths),
            "repository_id": auth.repository_id,
        },
        "provenance": {
            "candidate_set_sha256": assessment.candidate_set_sha256,
            "source_snapshot_id": assessment.source_snapshot_id,
            "source_commit_oid": source_scope_receipt.commit_oid,
            "source_root_tree_oid": source_scope_receipt.root_tree_oid,
            "source_inventory_sha256": source_scope_receipt.source_inventory_sha256,
            "graph_snapshot_v2_id": assessment.graph_snapshot_v2_id,
            "base_graph_snapshot_id": candidate["base_graph_snapshot_id"],
            "graph_manifest_sha256": source_scope_receipt.graph_manifest_sha256,
            "graph_content_sha256": source_scope_receipt.graph_content_sha256,
            "graph_coverage_sha256": source_scope_receipt.graph_coverage_sha256,
            "projection_verification_id": assessment.projection_verification_id,
            "rule_registry_sha256": assessment.rule_registry_sha256,
            "coverage_manifest_id": assessment.coverage_manifest_id,
            "coverage_manifest_sha256": assessment.coverage_manifest_sha256,
            "coverage_registry_id": assessment.coverage_registry_id,
            "coverage_registry_sha256": assessment.coverage_registry_sha256,
            "rule_coverage_plan_sha256": assessment.rule_coverage_plan_sha256,
            "extractor_inventory_sha256": source_scope_receipt.extractor_inventory_sha256,
            "execution_report_sha256": source_scope_receipt.execution_report_sha256,
            "typed_observation_bundle_sha256": source_scope_receipt.typed_observation_bundle_sha256,
            "source_scope_inventory_sha256": source_scope_receipt.in_scope_inventory_sha256,
            "source_scope_receipt_sha256": source_scope_receipt.receipt_sha256,
            "source_entry_count": source_scope_receipt.source_entry_count,
            "in_scope_source_count": source_scope_receipt.in_scope_source_count,
            "excluded_source_count": source_scope_receipt.excluded_source_count,
            "out_of_scope_source_count": source_scope_receipt.out_of_scope_source_count,
        },
        "limitations": {
            "candidate_limitations": list(candidate["limitations"]),
            "unresolved_gaps": list(assessment_payload.get("unresolved_gaps", [])),
            "conflicting_evidence_refs": list(assessment_payload.get("conflicting_evidence_refs", [])),
            "epistemic_coverage_status": admission.epistemic_coverage_status,
            "source_coverage_status": candidate.get("source_coverage_status"),
        },
        "decision_objective": "UNSPECIFIED",
        "non_claims": list(_FRAME_NON_CLAIMS),
    }
    canonical = canonical_trust_json(payload).decode("utf-8")
    frame = DecisionFrame(
        decision_frame_id=canonical_digest(payload),
        canonical_payload_json=canonical,
    )
    object.__setattr__(frame, "_verification_capability", _DECISION_FRAME_CAPABILITY)
    return frame
