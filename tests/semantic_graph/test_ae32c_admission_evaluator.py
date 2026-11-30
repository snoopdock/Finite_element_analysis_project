import dataclasses
import unittest

from audit_engine.semantic_audit.ae32c.admission_evaluator import (
    AdmissionEvaluationError, evaluate_candidate_admission,
    verify_admission_evaluation, _ADMISSION_EVALUATION_CAPABILITY,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    VerifiedAssessmentAuthorization,
    _VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY,
)
from audit_engine.semantic_audit.ae32c.graph_rule_candidate_assessment import (
    VerifiedGraphRuleCandidateAssessment,
    _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    EpistemicCoverageResult, EpistemicCoverageStatus,
)


def _assessment(decision, *, coverage=None, authorization_overrides=None):
    values = {
        "assessment_sha256": "a" * 64,
        "claim_id": "claim:sample",
        "policy_id": "assessment-policy-0001",
        "policy_version": "1",
        "policy_sha256": "b" * 64,
        "signer_key_id": "assessor-key-0001",
        "assessor_id": "assessor-0001",
        "authority_id": "authority-team-0001",
        "rule_id": "AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
        "rule_version": "1.0.0",
        "rule_registry_sha256": "c" * 64,
        "decision": decision,
        "scope_id": "scope:repo",
        "scope_version": "1",
        "scope_definition_sha256": "d" * 64,
        "scope_include_paths": ("src",),
        "scope_exclude_paths": (),
        "repository_id": 123,
        "verified_at": 100,
        "policy_expires_at": 200,
        "trust_configuration_expires_at": 300,
    }
    values.update(authorization_overrides or {})
    authorization = VerifiedAssessmentAuthorization(**values)
    object.__setattr__(
        authorization, "_verification_capability",
        _VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY,
    )
    verified = VerifiedGraphRuleCandidateAssessment(
        assessment_sha256="a" * 64,
        candidate_id="candidate:sample",
        candidate_set_sha256="e" * 64,
        claim_id="claim:sample",
        policy_id="assessment-policy-0001",
        rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
        rule_version="1.0.0",
        rule_registry_sha256="c" * 64,
        decision=decision,
        scope_id="scope:repo",
        source_snapshot_id="source:snapshot:sample",
        graph_snapshot_v2_id="graph:v2:sample",
        projection_verification_id="projection:verified:sample",
        coverage_manifest_id="coverage:manifest:sample",
        coverage_manifest_sha256="f" * 64,
        coverage_registry_id="coverage:registry:sample",
        coverage_registry_sha256="1" * 64,
        rule_coverage_plan_sha256="2" * 64,
        authorization=authorization,
        epistemic_coverage=coverage,
    )
    object.__setattr__(
        verified, "_verification_capability",
        _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
    )
    return verified


def _complete_coverage():
    return EpistemicCoverageResult(
        claim_id="claim:sample",
        status=EpistemicCoverageStatus.EVIDENCE_COMPLETE_WITHIN_DECLARED_MANIFEST,
        manifest_sha256="f" * 64,
        expected_obligation_ids=("obligation:1",),
        missing_obligation_ids=(),
        unresolved_obligation_ids=(),
        contested_obligation_ids=(),
        freshness_results=(("evidence:1", "FRESH"),),
        reasons=(),
        ledger_consistent=True,
    )


def _evaluate(assessment, *, now_epoch=150, **kwargs):
    return evaluate_candidate_admission(assessment, now_epoch=now_epoch, **kwargs)


class AdmissionEvaluatorTests(unittest.TestCase):
    def test_missing_assessment_is_unassessed(self):
        result = _evaluate(None)
        self.assertEqual(result.outcome, "UNASSESSED")
        self.assertEqual(result.reason_codes, ("assessment_missing",))

    def test_decision_states_map_to_non_admission_outcomes(self):
        cases = (
            ("UNKNOWN", "HELD_UNKNOWN"),
            ("DISPUTED", "HELD_DISPUTED"),
            ("NEEDS_REVIEW", "HELD_FOR_REVIEW"),
            ("REJECTED", "REJECTED_BY_ASSESSMENT"),
        )
        for decision, expected in cases:
            with self.subTest(decision=decision):
                result = _evaluate(_assessment(decision))
                self.assertEqual(result.outcome, expected)
                self.assertFalse(result.source_scope_verified)

    def test_confirmation_without_epistemic_receipt_is_blocked(self):
        result = _evaluate(
            _assessment("CONFIRMED_WITHIN_DECLARED_SCOPE"),
        )
        self.assertEqual(result.outcome, "BLOCKED_PROVENANCE")
        self.assertIn("verified_epistemic_coverage_receipt_missing", result.reason_codes)

    def test_confirmation_with_complete_coverage_still_waits_for_source_scope_receipt(self):
        result = _evaluate(
            _assessment("CONFIRMED_WITHIN_DECLARED_SCOPE", coverage=_complete_coverage()),
        )
        self.assertEqual(result.outcome, "BLOCKED_SCOPE_OR_COVERAGE")
        self.assertIn("verified_source_scope_inventory_receipt_missing", result.reason_codes)
        self.assertFalse(result.source_scope_verified)

    def test_coverage_receipt_must_bind_exact_claim_and_manifest(self):
        mismatched = dataclasses.replace(
            _complete_coverage(), manifest_sha256="0" * 64,
        )
        result = _evaluate(
            _assessment("CONFIRMED_WITHIN_DECLARED_SCOPE", coverage=mismatched),
        )
        self.assertEqual(result.outcome, "BLOCKED_PROVENANCE")
        self.assertIn("epistemic_coverage_receipt_identity_mismatch", result.reason_codes)

    def test_incomplete_or_inconsistent_coverage_is_blocked(self):
        incomplete = dataclasses.replace(
            _complete_coverage(),
            status=EpistemicCoverageStatus.INCOMPLETE,
            ledger_consistent=False,
        )
        result = _evaluate(
            _assessment("CONFIRMED_WITHIN_DECLARED_SCOPE", coverage=incomplete),
        )
        self.assertEqual(result.outcome, "BLOCKED_SCOPE_OR_COVERAGE")
        self.assertIn("epistemic_coverage_incomplete_or_inconsistent", result.reason_codes)

    def test_caller_constructed_authorization_without_verifier_capability_is_blocked(self):
        assessment = _assessment("UNKNOWN")
        forged_authorization = dataclasses.replace(assessment.authorization)
        forged = dataclasses.replace(assessment, authorization=forged_authorization)
        object.__setattr__(
            forged, "_verification_capability",
            _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
        )
        result = _evaluate(forged)
        self.assertEqual(result.outcome, "BLOCKED_PROVENANCE")
        self.assertIn("verified_authorization_receipt_mismatch", result.reason_codes)

    def test_caller_constructed_candidate_assessment_without_signed_consumer_capability_is_blocked(self):
        assessment = _assessment("UNKNOWN")
        forged = dataclasses.replace(assessment)
        result = _evaluate(forged)
        self.assertEqual(result.outcome, "BLOCKED_PROVENANCE")
        self.assertIn("verified_authorization_receipt_mismatch", result.reason_codes)

    def test_expired_assessment_policy_or_root_trust_blocks_admission(self):
        assessment = _assessment("UNKNOWN")
        expired = _evaluate(assessment, now_epoch=200)
        self.assertEqual(expired.outcome, "BLOCKED_PROVENANCE")
        self.assertIn("verified_authorization_receipt_mismatch", expired.reason_codes)

    def test_missing_current_time_blocks_admission(self):
        assessment = _assessment("UNKNOWN")
        result = evaluate_candidate_admission(assessment)
        self.assertEqual(result.outcome, "BLOCKED_PROVENANCE")
        self.assertIn("verified_authorization_receipt_mismatch", result.reason_codes)

    def test_authorization_receipt_mismatch_blocks_provenance(self):
        assessment = _assessment(
            "UNKNOWN", authorization_overrides={"scope_id": "scope:other"},
        )
        result = _evaluate(assessment)
        self.assertEqual(result.outcome, "BLOCKED_PROVENANCE")
        self.assertIn("verified_authorization_receipt_mismatch", result.reason_codes)

    def test_malformed_nested_receipts_fail_closed_without_serialization_error(self):
        assessment = dataclasses.replace(
            _assessment("CONFIRMED_WITHIN_DECLARED_SCOPE"),
            epistemic_coverage={"status": "complete"},
        )
        object.__setattr__(
            assessment, "_verification_capability",
            _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
        )
        result = _evaluate(assessment)
        self.assertEqual(result.outcome, "BLOCKED_PROVENANCE")
        self.assertIsNone(result.epistemic_coverage_status)

    def test_admission_receipt_requires_evaluator_capability_and_exact_digest(self):
        assessment = _assessment("UNKNOWN")
        receipt = _evaluate(assessment)
        self.assertTrue(verify_admission_evaluation(receipt))

        forged = dataclasses.replace(receipt)
        self.assertFalse(verify_admission_evaluation(forged))

        tampered = dataclasses.replace(receipt, outcome="ADMITTED_WITHIN_DECLARED_SCOPE")
        object.__setattr__(tampered, "_verification_capability", _ADMISSION_EVALUATION_CAPABILITY)
        self.assertFalse(verify_admission_evaluation(tampered))

    def test_receipt_digest_is_deterministic(self):
        assessment = _assessment("UNKNOWN")
        first = _evaluate(assessment)
        second = _evaluate(assessment)
        self.assertEqual(first.admission_sha256, second.admission_sha256)
        self.assertEqual(first, second)

    def test_evaluator_rejects_unverified_input_type(self):
        with self.assertRaisesRegex(
            AdmissionEvaluationError, "verified_candidate_assessment_required",
        ):
            _evaluate({"decision": "CONFIRMED_WITHIN_DECLARED_SCOPE"})

    def test_positive_admission_requires_a_matching_source_scope_receipt(self):
        self.assertNotEqual(
            _evaluate(
                _assessment("CONFIRMED_WITHIN_DECLARED_SCOPE", coverage=_complete_coverage()),
            ).outcome,
            "ADMITTED_WITHIN_DECLARED_SCOPE",
        )


if __name__ == "__main__":
    unittest.main()
