"""Explicit human/policy assessment of non-authoritative graph-rule candidates."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from audit_engine.decision_ledger.trust_config import TrustConfiguration
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    VerifiedAssessmentAuthorization,
    canonical_trust_json,
    load_assessment_trust_policy, verify_signed_assessment_authorization,
)
from audit_engine.semantic_audit.ae32c.graph_rule_engine import (
    GraphRuleEvaluationError, get_graph_rule_definition, graph_rule_registry_digest,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import (
    EpistemicCoverageManifest, EpistemicCoverageResult,
    EpistemicCoverageStatus, ObligationDisposition, evaluate_epistemic_coverage,
)
from audit_engine.semantic_audit.epistemic.assurance_store import AssuranceStore
from audit_engine.semantic_audit.epistemic.store import EpistemicStore
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    RuleCoveragePlan, RuleCoverageDerivationError, verify_rule_derived_manifest,
)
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


_VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY = object()


@dataclass(frozen=True)
class VerifiedGraphRuleCandidateAssessment:
    """Candidate-bound signed assessment plus its separately verified authorization."""

    assessment_sha256: str
    candidate_id: str
    candidate_set_sha256: str
    claim_id: str
    policy_id: str
    rule_id: str
    rule_version: str
    rule_registry_sha256: str
    decision: str
    scope_id: str
    source_snapshot_id: str
    graph_snapshot_v2_id: str
    projection_verification_id: str
    coverage_manifest_id: str
    coverage_manifest_sha256: str
    coverage_registry_id: str
    coverage_registry_sha256: str
    rule_coverage_plan_sha256: str
    authorization: VerifiedAssessmentAuthorization
    epistemic_coverage: EpistemicCoverageResult | None = None
    assessment_payload_json: str = ""
    _verification_capability: object = field(repr=False, compare=False, init=False, default=None)


def verify_graph_rule_candidate_assessment_capability(
    assessment: VerifiedGraphRuleCandidateAssessment,
) -> bool:
    """Return true only for assessment objects issued by the signed consumer."""
    return (
        isinstance(assessment, VerifiedGraphRuleCandidateAssessment)
        and assessment._verification_capability
        is _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY
    )


def _verify_candidate_set(candidate_set: GraphRuleCandidateSet) -> None:
    if not isinstance(candidate_set, GraphRuleCandidateSet):
        raise GraphRuleCandidateAssessmentError("candidate_set_required")
    try:
        _verify_evaluation_receipt(candidate_set.evaluation)
    except GraphRuleCandidateError as exc:
        raise GraphRuleCandidateAssessmentError(str(exc)) from exc
    if candidate_set.candidate_set_sha256 != canonical_digest(_candidate_set_payload(candidate_set)):
        raise GraphRuleCandidateAssessmentError("candidate_set_digest_mismatch")
    evaluation = candidate_set.evaluation
    if (not isinstance(candidate_set.claim, AssuranceClaim)
            or not isinstance(candidate_set.coverage_plan, RuleCoveragePlan)
            or not isinstance(candidate_set.coverage_manifest, EpistemicCoverageManifest)):
        raise GraphRuleCandidateAssessmentError("candidate_set_coverage_context_missing")
    try:
        verify_rule_derived_manifest(
            candidate_set.claim, candidate_set.coverage_plan,
            candidate_set.coverage_manifest,
        )
    except RuleCoverageDerivationError as exc:
        raise GraphRuleCandidateAssessmentError("candidate_set_coverage_manifest_invalid") from exc
    claim = candidate_set.claim
    plan = candidate_set.coverage_plan
    manifest = candidate_set.coverage_manifest
    if (
        claim.claim_id != evaluation.get("claim_id")
        or claim.proposition_id != evaluation.get("proposition_id")
        or claim.subject_id != evaluation.get("subject_id")
        or claim.scope_id != evaluation.get("scope_id")
        or claim.source_snapshot_id != evaluation.get("source_snapshot_id")
        or manifest.claim_id != evaluation.get("claim_id")
        or manifest.proposition_id != evaluation.get("proposition_id")
        or manifest.subject_id != evaluation.get("subject_id")
        or manifest.scope_id != evaluation.get("scope_id")
        or manifest.source_snapshot_id != evaluation.get("source_snapshot_id")
        or manifest.manifest_id != "rule-derived:" + plan.plan_sha256
        or manifest.manifest_id != evaluation.get("coverage_manifest_id")
        or manifest.manifest_sha256 != evaluation.get("coverage_manifest_sha256")
        or manifest.registry_id != evaluation.get("coverage_registry_id")
        or manifest.registry_sha256 != evaluation.get("coverage_registry_sha256")
        or plan.plan_sha256 != evaluation.get("rule_coverage_plan_sha256")
        or plan.source_snapshot_id != evaluation.get("source_snapshot_id")
        or plan.graph_snapshot_id != evaluation.get("base_graph_snapshot_id")
    ):
        raise GraphRuleCandidateAssessmentError("candidate_set_claim_scope_coverage_binding_invalid")
    try:
        trusted_rule = get_graph_rule_definition(evaluation.get("rule_id"))
    except GraphRuleEvaluationError as exc:
        raise GraphRuleCandidateAssessmentError("candidate_rule_not_in_trusted_registry") from exc
    trusted_registry_sha256 = graph_rule_registry_digest()
    if (evaluation.get("rule_version") != trusted_rule.rule_version
            or evaluation.get("rule_registry_sha256") != trusted_registry_sha256):
        raise GraphRuleCandidateAssessmentError("candidate_rule_registry_binding_invalid")
    evaluation_match_ids = {
        row.get("match_id") for row in evaluation.get("matches", [])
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
        if (candidate.get("rule_id") != evaluation.get("rule_id")
                or candidate.get("rule_version") != evaluation.get("rule_version")
                or candidate.get("rule_registry_sha256") != evaluation.get("rule_registry_sha256")
                or candidate.get("claim_id") != evaluation.get("claim_id")
                or candidate.get("proposition_id") != evaluation.get("proposition_id")
                or candidate.get("subject_id") != evaluation.get("subject_id")
                or candidate.get("scope_id") != evaluation.get("scope_id")):
            raise GraphRuleCandidateAssessmentError("candidate_rule_registry_binding_invalid")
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
    policy_id: str | None = None,
    rationale: str,
    policy_sha256: str | None = None,
    scope_definition_sha256: str | None = None,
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
    if scope_id != candidate.get("scope_id"):
        raise GraphRuleCandidateAssessmentError("assessment_scope_mismatch_with_candidate_claim")
    if policy_id is not None and (not isinstance(policy_id, str) or not policy_id.strip()):
        raise GraphRuleCandidateAssessmentError("assessment_policy_id_required")
    for digest, code in (
        (policy_sha256, "assessment_policy_digest_invalid"),
        (scope_definition_sha256, "assessment_scope_definition_digest_invalid"),
    ):
        if digest is not None and (
            not isinstance(digest, str) or len(digest) != 64
            or any(character not in "0123456789abcdef" for character in digest)
        ):
            raise GraphRuleCandidateAssessmentError(code)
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
        manifest = candidate_set.coverage_manifest
        expected_obligations = set(manifest.expected_obligation_ids)
        supplied_obligations = {row.obligation_id for row in manifest.obligations}
        if (supplied_obligations != expected_obligations
                or any(row.disposition is not ObligationDisposition.EVIDENCE_BOUND
                       or not row.evidence_ids or row.gap_ids
                       for row in manifest.obligations)):
            raise GraphRuleCandidateAssessmentError("confirmation_requires_complete_epistemic_coverage")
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
        "claim_id": candidate["claim_id"],
        "proposition_id": candidate["proposition_id"],
        "subject_id": candidate["subject_id"],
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
        "policy_id": policy_id,
        "policy_version": policy_version,
        "policy_sha256": policy_sha256,
        "scope_definition_sha256": scope_definition_sha256,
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


def verify_signed_graph_rule_candidate_assessment(
    candidate_set: GraphRuleCandidateSet,
    envelope: Mapping[str, Any],
    *,
    policy_raw: bytes,
    trust_config: TrustConfiguration,
    now_epoch: int,
    assurance_store: AssuranceStore | None = None,
    epistemic_store: EpistemicStore | None = None,
) -> VerifiedGraphRuleCandidateAssessment:
    """Verify that a signed assessment is exactly the assessment of this candidate set.

    This is an authorization/identity receipt only. It is not a decision-frame
    admission and does not establish full source-inventory coverage, evidence
    existence/freshness, or semantic truth.
    """
    if not isinstance(envelope, Mapping) or set(envelope) != {
        "assessment", "signer_key_id", "signature_ed25519",
    }:
        raise GraphRuleCandidateAssessmentError("signed_assessment_envelope_invalid")
    assessment = envelope.get("assessment")
    if not isinstance(assessment, Mapping):
        raise GraphRuleCandidateAssessmentError("signed_assessment_payload_invalid")
    required = (
        "candidate_id", "decision", "assessor_id", "authority_id",
        "policy_id", "policy_version", "policy_sha256", "scope_id",
        "scope_definition_sha256", "rationale",
    )
    if any(not isinstance(assessment.get(key), str) or not assessment[key].strip()
           for key in required):
        raise GraphRuleCandidateAssessmentError("signed_assessment_payload_fields_invalid")
    if assessment["decision"] == "CONFIRMED_WITHIN_DECLARED_SCOPE" and (
        not isinstance(assurance_store, AssuranceStore)
        or not isinstance(epistemic_store, EpistemicStore)
    ):
        raise GraphRuleCandidateAssessmentError("assessment_persisted_coverage_stores_required")
    evidence_refs = assessment.get("evidence_refs", [])
    conflicting_refs = assessment.get("conflicting_evidence_refs", [])
    unresolved_gaps = assessment.get("unresolved_gaps", [])
    if not isinstance(evidence_refs, (list, tuple)):
        raise GraphRuleCandidateAssessmentError("signed_assessment_evidence_references_invalid")
    if not isinstance(conflicting_refs, (list, tuple)) or not isinstance(unresolved_gaps, (list, tuple)):
        raise GraphRuleCandidateAssessmentError("signed_assessment_gap_references_invalid")
    policy = load_assessment_trust_policy(
        policy_raw, trust_config=trust_config, now_epoch=now_epoch,
    )
    scope = policy.scopes.get(assessment["scope_id"])
    if scope is None:
        raise GraphRuleCandidateAssessmentError("candidate_scope_not_in_pinned_policy")
    expected = assess_graph_rule_candidate(
        candidate_set,
        candidate_id=assessment["candidate_id"],
        decision=assessment["decision"],
        assessor_id=assessment["assessor_id"],
        authority_id=assessment["authority_id"],
        policy_version=assessment["policy_version"],
        scope_id=assessment["scope_id"],
        policy_id=assessment["policy_id"],
        policy_sha256=policy.digest,
        scope_definition_sha256=scope.definition_sha256,
        rationale=assessment["rationale"],
        evidence_refs=tuple(evidence_refs),
        conflicting_evidence_refs=tuple(conflicting_refs),
        unresolved_gaps=tuple(unresolved_gaps),
    )
    if dict(assessment) != expected:
        raise GraphRuleCandidateAssessmentError("signed_assessment_does_not_match_candidate_set")
    for candidate_row in candidate_set.candidates:
        references = candidate_row.get("source_references", [])
        if not references or any(not scope.contains_path(ref.get("path")) for ref in references):
            raise GraphRuleCandidateAssessmentError("candidate_source_reference_outside_authorized_scope")
    authorization = verify_signed_assessment_authorization(
        envelope, policy=policy, trust_config=trust_config, now_epoch=now_epoch,
    )
    if authorization.assessment_sha256 != expected["assessment_sha256"]:
        raise GraphRuleCandidateAssessmentError("signed_assessment_authorization_digest_mismatch")
    epistemic_coverage = None
    if expected["decision"] == "CONFIRMED_WITHIN_DECLARED_SCOPE":
        if not isinstance(assurance_store, AssuranceStore) or not isinstance(epistemic_store, EpistemicStore):
            raise GraphRuleCandidateAssessmentError("assessment_persisted_coverage_stores_required")
        epistemic_coverage = evaluate_epistemic_coverage(
            expected["claim_id"], candidate_set.coverage_manifest,
            assurance_store, epistemic_store,
        )
        if (
            epistemic_coverage.status is not EpistemicCoverageStatus.EVIDENCE_COMPLETE_WITHIN_DECLARED_MANIFEST
            or not epistemic_coverage.ledger_consistent
        ):
            raise GraphRuleCandidateAssessmentError("assessment_epistemic_coverage_not_verified")
    verified_assessment = VerifiedGraphRuleCandidateAssessment(
        expected["assessment_sha256"], expected["candidate_id"],
        expected["candidate_set_sha256"], expected["claim_id"], expected["policy_id"], expected["rule_id"],
        expected["rule_version"], expected["rule_registry_sha256"],
        expected["decision"], expected["scope_id"], expected["source_snapshot_id"],
        expected["graph_snapshot_v2_id"], expected["projection_verification_id"],
        expected["coverage_manifest_id"], expected["coverage_manifest_sha256"],
        expected["coverage_registry_id"], expected["coverage_registry_sha256"],
        expected["rule_coverage_plan_sha256"], authorization, epistemic_coverage,
        assessment_payload_json=canonical_trust_json(expected).decode("utf-8"),
    )
    object.__setattr__(
        verified_assessment, "_verification_capability",
        _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
    )
    return verified_assessment
