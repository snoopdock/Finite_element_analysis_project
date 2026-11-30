"""Explicit human/policy assessment of non-authoritative graph-rule candidates."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    GraphRuleCandidateError, GraphRuleCandidateSet, _verify_evaluation_receipt,
)


class GraphRuleCandidateAssessmentError(ValueError):
    """A candidate assessment violates the explicit adjudication contract."""


_ALLOWED_DECISIONS = {
    "CONFIRMED_WITHIN_DECLARED_SCOPE",
    "DISPUTED",
    "UNKNOWN",
    "REJECTED",
    "NEEDS_REVIEW",
}


def _candidate_set_payload(candidate_set: GraphRuleCandidateSet) -> dict[str, Any]:
    evaluation = candidate_set.evaluation
    rule_id = evaluation.get("rule_id")
    candidate_ids = sorted(row.get("candidate_id") for row in candidate_set.candidates)
    return {
        "schema": "ae32c/graph-rule-candidate-set/v1",
        "status": candidate_set.status,
        "rule_id": rule_id,
        "evaluation_sha256": evaluation.get("evaluation_sha256"),
        "candidate_ids": candidate_ids,
    }


def _verify_candidate_set(candidate_set: GraphRuleCandidateSet) -> None:
    if not isinstance(candidate_set, GraphRuleCandidateSet):
        raise GraphRuleCandidateAssessmentError("candidate_set_required")
    try:
        _verify_evaluation_receipt(candidate_set.evaluation)
    except GraphRuleCandidateError as exc:
        raise GraphRuleCandidateAssessmentError(str(exc)) from exc
    if candidate_set.candidate_set_sha256 != canonical_digest(_candidate_set_payload(candidate_set)):
        raise GraphRuleCandidateAssessmentError("candidate_set_digest_mismatch")
    evaluation_match_ids = {
        row.get("match_id") for row in candidate_set.evaluation.get("matches", [])
    }
    for candidate in candidate_set.candidates:
        payload = {
            key: value for key, value in candidate.items()
            if key != "candidate_id"
        }
        if candidate.get("candidate_id") != canonical_digest(payload):
            raise GraphRuleCandidateAssessmentError("candidate_identity_mismatch")
        if candidate.get("evaluation_sha256") != candidate_set.evaluation.get("evaluation_sha256"):
            raise GraphRuleCandidateAssessmentError("candidate_evaluation_binding_mismatch")
        if candidate.get("match_id") not in evaluation_match_ids:
            raise GraphRuleCandidateAssessmentError("candidate_match_binding_mismatch")
        if (
            candidate.get("finding_created") is not False
            or candidate.get("finding_ledger_mutated") is not False
            or candidate.get("semantic_acceptance") is not False
            or candidate.get("obligation_satisfied") is not False
            or candidate.get("repair_authorized") is not False
        ):
            raise GraphRuleCandidateAssessmentError("candidate_authority_boundary_invalid")


def assess_graph_rule_candidate(
    candidate_set: GraphRuleCandidateSet, *,
    candidate_id: str,
    decision: str,
    assessor_id: str,
    authority_id: str,
    policy_version: str,
    scope_id: str,
    rationale: str,
    evidence_refs: tuple[Mapping[str, Any], ...] = (),
    conflicting_evidence_refs: tuple[str, ...] = (),
    unresolved_gaps: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Record an explicit assessment; never create or mutate an authoritative finding."""
    _verify_candidate_set(candidate_set)
    if not isinstance(decision, str) or decision not in _ALLOWED_DECISIONS:
        raise GraphRuleCandidateAssessmentError("assessment_decision_invalid")
    for value, error in (
        (candidate_id, "candidate_id_required"),
        (assessor_id, "assessor_id_required"),
        (authority_id, "assessment_authority_required"),
        (policy_version, "assessment_policy_version_required"),
        (scope_id, "assessment_scope_required"),
        (rationale, "assessment_rationale_required"),
    ):
        if not isinstance(value, str) or not value.strip():
            raise GraphRuleCandidateAssessmentError(error)

    candidates = [
        row for row in candidate_set.candidates
        if row.get("candidate_id") == candidate_id
    ]
    if len(candidates) != 1:
        raise GraphRuleCandidateAssessmentError("candidate_not_found_or_ambiguous")
    candidate = candidates[0]
    allowed_evidence = {
        canonical_digest(dict(row))
        for row in candidate.get("source_references", [])
    }
    supplied_evidence = []
    for row in evidence_refs:
        if not isinstance(row, Mapping):
            raise GraphRuleCandidateAssessmentError("assessment_evidence_reference_invalid")
        reference = dict(row)
        if canonical_digest(reference) not in allowed_evidence:
            raise GraphRuleCandidateAssessmentError("assessment_evidence_not_bound_to_candidate")
        supplied_evidence.append(reference)
    supplied_evidence.sort(key=canonical_digest)

    if any(not isinstance(value, str) or not value.strip() for value in conflicting_evidence_refs):
        raise GraphRuleCandidateAssessmentError("assessment_conflict_or_gap_reference_invalid")
    if any(not isinstance(value, str) or not value.strip() for value in unresolved_gaps):
        raise GraphRuleCandidateAssessmentError("assessment_conflict_or_gap_reference_invalid")
    conflicts = tuple(sorted(set(conflicting_evidence_refs)))
    gaps = tuple(sorted(set(unresolved_gaps)))

    if decision == "CONFIRMED_WITHIN_DECLARED_SCOPE":
        if candidate.get("status") != "CANDIDATE_WITHIN_DECLARED_SCOPE":
            raise GraphRuleCandidateAssessmentError("confirmation_requires_complete_declared_scope")
        if candidate.get("source_coverage_status") != "COMPLETE":
            raise GraphRuleCandidateAssessmentError("confirmation_requires_complete_source_coverage")
        if not supplied_evidence:
            raise GraphRuleCandidateAssessmentError("confirmation_requires_bound_source_evidence")
        if gaps:
            raise GraphRuleCandidateAssessmentError("confirmation_blocked_by_unresolved_evidence_gaps")
    elif decision == "DISPUTED" and not conflicts:
        raise GraphRuleCandidateAssessmentError("disputed_assessment_requires_conflicting_evidence")
    elif decision == "REJECTED" and not supplied_evidence and not conflicts:
        raise GraphRuleCandidateAssessmentError("rejection_requires_supporting_or_conflicting_evidence")
    elif decision == "UNKNOWN" and not gaps and not rationale.strip():
        raise GraphRuleCandidateAssessmentError("unknown_assessment_requires_limitation")

    payload = {
        "schema": "ae32c/graph-rule-candidate-assessment/v1",
        "decision": decision,
        "candidate_id": candidate_id,
        "candidate_set_sha256": candidate_set.candidate_set_sha256,
        "rule_id": candidate["rule_id"],
        "rule_version": candidate["rule_version"],
        "rule_registry_sha256": candidate["rule_registry_sha256"],
        "evaluation_sha256": candidate["evaluation_sha256"],
        "match_id": candidate["match_id"],
        "candidate_status": candidate["status"],
        "source_coverage_status": candidate.get("source_coverage_status"),
        "coverage_manifest_id": candidate_set.evaluation["coverage_manifest_id"],
        "coverage_manifest_sha256": candidate_set.evaluation["coverage_manifest_sha256"],
        "coverage_registry_id": candidate_set.evaluation["coverage_registry_id"],
        "coverage_registry_sha256": candidate_set.evaluation["coverage_registry_sha256"],
        "rule_coverage_plan_sha256": candidate_set.evaluation["rule_coverage_plan_sha256"],
        "required_evidence_kinds": list(candidate.get("required_evidence_kinds", [])),
        "required_coverage_dimensions": list(candidate.get("required_coverage_dimensions", [])),
        "source_references": [dict(row) for row in candidate.get("source_references", [])],
        "matched_subgraph_sha256": candidate["matched_subgraph_sha256"],
        "source_snapshot_id": candidate["source_snapshot_id"],
        "graph_snapshot_v2_id": candidate["graph_snapshot_v2_id"],
        "projection_verification_id": candidate["projection_verification_id"],
        "assessor_id": assessor_id,
        "authority_id": authority_id,
        "policy_version": policy_version,
        "scope_id": scope_id,
        "rationale": rationale,
        "evidence_refs": supplied_evidence,
        "conflicting_evidence_refs": list(conflicts),
        "unresolved_gaps": list(gaps),
        "finding_created": False,
        "finding_ledger_mutated": False,
        "semantic_acceptance": False,
        "obligation_satisfied": False,
        "repair_authorized": False,
    }
    return {
        **payload,
        "assessment_sha256": canonical_digest(payload),
    }
