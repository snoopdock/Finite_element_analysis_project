"""Fail-closed M7.5.50b admission evaluation.

This module maps an already verified assessment and, for positive admission,
an independently verified Git-object source-scope inventory receipt into an
explicit admission state. It does not build decision frames, select solvers,
or authorize repairs.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from audit_engine.semantic_audit.ae32c.assessment_trust import (
    VerifiedAssessmentAuthorization,
    verify_assessment_authorization_capability,
)
from audit_engine.semantic_audit.ae32c.graph_rule_candidate_assessment import (
    VerifiedGraphRuleCandidateAssessment,
    verify_graph_rule_candidate_assessment_capability,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    EpistemicCoverageResult,
    EpistemicCoverageStatus,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
    VerifiedSourceScopeInventory,
    verify_source_scope_receipt,
)


class AdmissionEvaluationError(ValueError):
    """The supplied verified-assessment receipt is structurally invalid."""


ADMISSION_OUTCOMES = frozenset({
    "ADMITTED_WITHIN_DECLARED_SCOPE",
    "HELD_DISPUTED",
    "HELD_UNKNOWN",
    "HELD_FOR_REVIEW",
    "REJECTED_BY_ASSESSMENT",
    "BLOCKED_PROVENANCE",
    "BLOCKED_SCOPE_OR_COVERAGE",
    "BLOCKED_POLICY",
    "UNASSESSED",
})


_ADMISSION_EVALUATION_CAPABILITY = object()


@dataclass(frozen=True)
class AdmissionEvaluation:
    outcome: str
    reason_codes: tuple[str, ...]
    candidate_id: str | None
    claim_id: str | None
    assessment_sha256: str | None
    candidate_set_sha256: str | None
    policy_id: str | None
    policy_sha256: str | None
    scope_id: str | None
    scope_definition_sha256: str | None
    source_snapshot_id: str | None
    graph_snapshot_v2_id: str | None
    coverage_manifest_id: str | None
    coverage_manifest_sha256: str | None
    coverage_registry_id: str | None
    coverage_registry_sha256: str | None
    rule_coverage_plan_sha256: str | None
    projection_verification_id: str | None
    epistemic_coverage_status: str | None
    source_scope_verified: bool
    source_scope_inventory_sha256: str | None
    source_scope_receipt_sha256: str | None
    admission_sha256: str
    _verification_capability: object = field(repr=False, compare=False, init=False, default=None)


def _admission_evaluation_payload(receipt: AdmissionEvaluation) -> dict[str, Any]:
    return {
        "schema": "ae32c/admission-evaluation/v1",
        "outcome": receipt.outcome,
        "reason_codes": list(receipt.reason_codes),
        "candidate_id": receipt.candidate_id,
        "claim_id": receipt.claim_id,
        "assessment_sha256": receipt.assessment_sha256,
        "candidate_set_sha256": receipt.candidate_set_sha256,
        "policy_id": receipt.policy_id,
        "policy_sha256": receipt.policy_sha256,
        "scope_id": receipt.scope_id,
        "scope_definition_sha256": receipt.scope_definition_sha256,
        "source_snapshot_id": receipt.source_snapshot_id,
        "graph_snapshot_v2_id": receipt.graph_snapshot_v2_id,
        "coverage_manifest_id": receipt.coverage_manifest_id,
        "coverage_manifest_sha256": receipt.coverage_manifest_sha256,
        "coverage_registry_id": receipt.coverage_registry_id,
        "coverage_registry_sha256": receipt.coverage_registry_sha256,
        "rule_coverage_plan_sha256": receipt.rule_coverage_plan_sha256,
        "projection_verification_id": receipt.projection_verification_id,
        "epistemic_coverage_status": receipt.epistemic_coverage_status,
        "source_scope_verified": receipt.source_scope_verified,
        "source_scope_inventory_sha256": receipt.source_scope_inventory_sha256,
        "source_scope_receipt_sha256": receipt.source_scope_receipt_sha256,
    }


def verify_admission_evaluation(receipt: AdmissionEvaluation) -> bool:
    """Accept only an evaluator-issued, internally consistent admission receipt."""
    if (
        not isinstance(receipt, AdmissionEvaluation)
        or receipt._verification_capability is not _ADMISSION_EVALUATION_CAPABILITY
        or receipt.outcome not in ADMISSION_OUTCOMES
    ):
        return False
    if receipt.outcome == "ADMITTED_WITHIN_DECLARED_SCOPE" and (
        receipt.source_scope_verified is not True
        or not receipt.source_scope_inventory_sha256
        or not receipt.source_scope_receipt_sha256
        or not receipt.assessment_sha256
        or not receipt.candidate_set_sha256
        or not receipt.policy_sha256
        or not receipt.scope_definition_sha256
    ):
        return False
    return canonical_digest(_admission_evaluation_payload(receipt)) == receipt.admission_sha256


def _receipt_payload(
    outcome: str,
    reason_codes: tuple[str, ...],
    assessment: VerifiedGraphRuleCandidateAssessment | None,
    source_scope_receipt: VerifiedSourceScopeInventory | None,
    source_scope_verified: bool,
) -> dict[str, Any]:
    authorization = (
        assessment.authorization
        if assessment is not None and isinstance(assessment.authorization, VerifiedAssessmentAuthorization)
        else None
    )
    coverage = (
        assessment.epistemic_coverage
        if assessment is not None and isinstance(assessment.epistemic_coverage, EpistemicCoverageResult)
        else None
    )
    return {
        "schema": "ae32c/admission-evaluation/v1",
        "outcome": outcome,
        "reason_codes": list(reason_codes),
        "candidate_id": assessment.candidate_id if assessment else None,
        "claim_id": assessment.claim_id if assessment else None,
        "assessment_sha256": assessment.assessment_sha256 if assessment else None,
        "candidate_set_sha256": assessment.candidate_set_sha256 if assessment else None,
        "policy_id": authorization.policy_id if authorization else None,
        "policy_sha256": authorization.policy_sha256 if authorization else None,
        "scope_id": assessment.scope_id if assessment else None,
        "scope_definition_sha256": authorization.scope_definition_sha256 if authorization else None,
        "source_snapshot_id": assessment.source_snapshot_id if assessment else None,
        "graph_snapshot_v2_id": assessment.graph_snapshot_v2_id if assessment else None,
        "coverage_manifest_id": assessment.coverage_manifest_id if assessment else None,
        "coverage_manifest_sha256": assessment.coverage_manifest_sha256 if assessment else None,
        "coverage_registry_id": assessment.coverage_registry_id if assessment else None,
        "coverage_registry_sha256": assessment.coverage_registry_sha256 if assessment else None,
        "rule_coverage_plan_sha256": assessment.rule_coverage_plan_sha256 if assessment else None,
        "projection_verification_id": assessment.projection_verification_id if assessment else None,
        "epistemic_coverage_status": coverage.status.value if coverage else None,
        "source_scope_verified": source_scope_verified,
        "source_scope_inventory_sha256": (
            source_scope_receipt.in_scope_inventory_sha256
            if source_scope_receipt is not None else None
        ),
        "source_scope_receipt_sha256": (
            source_scope_receipt.receipt_sha256
            if source_scope_receipt is not None else None
        ),
    }


def _verified_authorization_matches(
    assessment: VerifiedGraphRuleCandidateAssessment,
    *,
    now_epoch: int | None,
) -> bool:
    auth = assessment.authorization
    return (
        verify_graph_rule_candidate_assessment_capability(assessment)
        and verify_assessment_authorization_capability(auth, now_epoch=now_epoch)
        and auth.assessment_sha256 == assessment.assessment_sha256
        and auth.claim_id == assessment.claim_id
        and auth.policy_id == assessment.policy_id
        and auth.rule_id == assessment.rule_id
        and auth.rule_version == assessment.rule_version
        and auth.rule_registry_sha256 == assessment.rule_registry_sha256
        and auth.decision == assessment.decision
        and auth.scope_id == assessment.scope_id
        and bool(auth.policy_sha256)
        and bool(auth.scope_definition_sha256)
    )


def _source_scope_receipt_matches(
    assessment: VerifiedGraphRuleCandidateAssessment,
    receipt: VerifiedSourceScopeInventory | None,
) -> bool:
    if not isinstance(receipt, VerifiedSourceScopeInventory):
        return False
    if not verify_source_scope_receipt(receipt):
        return False
    auth = assessment.authorization
    return (
        receipt.source_snapshot_id == assessment.source_snapshot_id
        and receipt.claim_id == assessment.claim_id
        and receipt.candidate_set_sha256 == assessment.candidate_set_sha256
        and receipt.rule_id == assessment.rule_id
        and receipt.graph_snapshot_v2_id == assessment.graph_snapshot_v2_id
        and receipt.projection_verification_id == assessment.projection_verification_id
        and receipt.coverage_manifest_sha256 == assessment.coverage_manifest_sha256
        and receipt.rule_coverage_plan_sha256 == assessment.rule_coverage_plan_sha256
        and receipt.policy_id == auth.policy_id
        and receipt.policy_sha256 == auth.policy_sha256
        and receipt.scope_id == assessment.scope_id
        and receipt.scope_version == auth.scope_version
        and receipt.scope_definition_sha256 == auth.scope_definition_sha256
        and receipt.repository_id == auth.repository_id
        and receipt.source_scope_verified is True
    )


def evaluate_candidate_admission(
    assessment: VerifiedGraphRuleCandidateAssessment | None,
    *,
    source_scope_receipt: VerifiedSourceScopeInventory | None = None,
    now_epoch: int | None = None,
) -> AdmissionEvaluation:
    """Map a verified assessment to a fail-closed admission outcome.

    No caller-supplied booleans or free-form authority labels are accepted.
    The caller must supply the current epoch; missing, malformed or expired
    assessment/root-trust validity blocks admission. Positive admission is
    possible only when the exact verified Git source-scope inventory receipt
    matches the signed assessment and persisted coverage.
    """
    source_scope_verified = (
        isinstance(assessment, VerifiedGraphRuleCandidateAssessment)
        and _verified_authorization_matches(assessment, now_epoch=now_epoch)
        and _source_scope_receipt_matches(assessment, source_scope_receipt)
    )
    if assessment is None:
        outcome = "UNASSESSED"
        reasons = ("assessment_missing",)
    elif not isinstance(assessment, VerifiedGraphRuleCandidateAssessment):
        raise AdmissionEvaluationError("verified_candidate_assessment_required")
    elif not _verified_authorization_matches(assessment, now_epoch=now_epoch):
        outcome = "BLOCKED_PROVENANCE"
        reasons = ("verified_authorization_receipt_mismatch",)
    elif assessment.decision == "DISPUTED":
        outcome = "HELD_DISPUTED"
        reasons = ("assessment_disputed",)
    elif assessment.decision == "UNKNOWN":
        outcome = "HELD_UNKNOWN"
        reasons = ("assessment_unknown",)
    elif assessment.decision == "NEEDS_REVIEW":
        outcome = "HELD_FOR_REVIEW"
        reasons = ("assessment_requires_review",)
    elif assessment.decision == "REJECTED":
        outcome = "REJECTED_BY_ASSESSMENT"
        reasons = ("candidate_rejected_by_assessment",)
    elif assessment.decision == "CONFIRMED_WITHIN_DECLARED_SCOPE":
        coverage = assessment.epistemic_coverage
        if not isinstance(coverage, EpistemicCoverageResult):
            outcome = "BLOCKED_PROVENANCE"
            reasons = ("verified_epistemic_coverage_receipt_missing",)
        elif (
            coverage.claim_id != assessment.claim_id
            or coverage.manifest_sha256 != assessment.coverage_manifest_sha256
        ):
            outcome = "BLOCKED_PROVENANCE"
            reasons = ("epistemic_coverage_receipt_identity_mismatch",)
        elif (
            coverage.status is not EpistemicCoverageStatus.EVIDENCE_COMPLETE_WITHIN_DECLARED_MANIFEST
            or not coverage.ledger_consistent
        ):
            outcome = "BLOCKED_SCOPE_OR_COVERAGE"
            reasons = ("epistemic_coverage_incomplete_or_inconsistent",)
        elif source_scope_receipt is None:
            outcome = "BLOCKED_SCOPE_OR_COVERAGE"
            reasons = ("verified_source_scope_inventory_receipt_missing",)
        elif not source_scope_verified:
            outcome = "BLOCKED_PROVENANCE"
            reasons = ("verified_source_scope_inventory_receipt_mismatch",)
        else:
            outcome = "ADMITTED_WITHIN_DECLARED_SCOPE"
            reasons = ("epistemic_coverage_and_git_source_scope_verified",)
    else:
        outcome = "BLOCKED_POLICY"
        reasons = ("assessment_decision_not_in_policy_vocabulary",)

    payload = _receipt_payload(
        outcome, reasons, assessment,
        source_scope_receipt if source_scope_verified else None,
        source_scope_verified,
    )
    digest = canonical_digest(payload)
    receipt = AdmissionEvaluation(
        outcome=outcome,
        reason_codes=reasons,
        candidate_id=payload["candidate_id"],
        claim_id=payload["claim_id"],
        assessment_sha256=payload["assessment_sha256"],
        candidate_set_sha256=payload["candidate_set_sha256"],
        policy_id=payload["policy_id"],
        policy_sha256=payload["policy_sha256"],
        scope_id=payload["scope_id"],
        scope_definition_sha256=payload["scope_definition_sha256"],
        source_snapshot_id=payload["source_snapshot_id"],
        graph_snapshot_v2_id=payload["graph_snapshot_v2_id"],
        coverage_manifest_id=payload["coverage_manifest_id"],
        coverage_manifest_sha256=payload["coverage_manifest_sha256"],
        coverage_registry_id=payload["coverage_registry_id"],
        coverage_registry_sha256=payload["coverage_registry_sha256"],
        rule_coverage_plan_sha256=payload["rule_coverage_plan_sha256"],
        projection_verification_id=payload["projection_verification_id"],
        epistemic_coverage_status=payload["epistemic_coverage_status"],
        source_scope_verified=source_scope_verified,
        source_scope_inventory_sha256=payload["source_scope_inventory_sha256"],
        source_scope_receipt_sha256=payload["source_scope_receipt_sha256"],
        admission_sha256=digest,
    )
    object.__setattr__(
        receipt, "_verification_capability", _ADMISSION_EVALUATION_CAPABILITY,
    )
    return receipt
