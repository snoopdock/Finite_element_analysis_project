from __future__ import annotations

import dataclasses
import unittest

import test_ae32c_source_scope_inventory as source_scope_fixture
from audit_engine.semantic_audit.ae32c.admission_evaluator import evaluate_candidate_admission
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    VerifiedAssessmentAuthorization,
    canonical_trust_json,
    _VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY,
)
from audit_engine.semantic_audit.ae32c.decision_frame import (
    DecisionFrameError,
    build_decision_frame,
    verify_decision_frame,
)
from audit_engine.semantic_audit.ae32c.graph_rule_candidate_assessment import (
    VerifiedGraphRuleCandidateAssessment,
    _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.epistemic.coverage import (
    EpistemicCoverageResult,
    EpistemicCoverageStatus,
)


class DecisionFrameTests(unittest.TestCase):
    def setUp(self):
        self.source = source_scope_fixture.SourceScopeInventoryTests()
        self.source.setUp()
        self.addCleanup(self.source.tearDown)

    def test_decision_frame_is_canonical_bounded_and_side_effect_free(self):
        receipt = self.source._verify()
        candidate = self.source.candidates.candidates[0]
        decision = "CONFIRMED_WITHIN_DECLARED_SCOPE"
        assessment_payload = {
            "schema": "ae32c/graph-rule-candidate-assessment/v1",
            "decision": decision,
            "candidate_id": candidate["candidate_id"],
            "candidate_set_sha256": receipt.candidate_set_sha256,
            "claim_id": candidate["claim_id"],
            "proposition_id": candidate["proposition_id"],
            "subject_id": candidate["subject_id"],
            "rule_id": candidate["rule_id"],
            "rule_version": candidate["rule_version"],
            "rule_registry_sha256": candidate["rule_registry_sha256"],
            "evaluation_sha256": candidate["evaluation_sha256"],
            "match_id": candidate["match_id"],
            "candidate_status": candidate["status"],
            "source_coverage_status": candidate["source_coverage_status"],
            "coverage_manifest_id": self.source.candidates.evaluation["coverage_manifest_id"],
            "coverage_manifest_sha256": self.source.candidates.evaluation["coverage_manifest_sha256"],
            "coverage_registry_id": self.source.candidates.evaluation["coverage_registry_id"],
            "coverage_registry_sha256": self.source.candidates.evaluation["coverage_registry_sha256"],
            "rule_coverage_plan_sha256": self.source.installation.plan.plan_sha256,
            "required_evidence_kinds": candidate["required_evidence_kinds"],
            "required_coverage_dimensions": candidate["required_coverage_dimensions"],
            "source_references": candidate["source_references"],
            "matched_subgraph_sha256": candidate["matched_subgraph_sha256"],
            "source_snapshot_id": candidate["source_snapshot_id"],
            "graph_snapshot_v2_id": candidate["graph_snapshot_v2_id"],
            "projection_verification_id": candidate["projection_verification_id"],
            "assessor_id": "assessor-test",
            "authority_id": "authority-test",
            "policy_id": receipt.policy_id,
            "policy_version": "1",
            "policy_sha256": receipt.policy_sha256,
            "scope_definition_sha256": receipt.scope_definition_sha256,
            "scope_id": receipt.scope_id,
            "rationale": "Test-only verified assessment fixture",
            "evidence_refs": candidate["source_references"],
            "conflicting_evidence_refs": [],
            "unresolved_gaps": [],
            "finding_created": False,
            "finding_ledger_mutated": False,
            "semantic_acceptance": False,
            "obligation_satisfied": False,
            "repair_authorized": False,
        }
        assessment_payload["assessment_sha256"] = canonical_digest(assessment_payload)
        authorization = VerifiedAssessmentAuthorization(
            assessment_sha256=assessment_payload["assessment_sha256"],
            claim_id=receipt.claim_id,
            policy_id=receipt.policy_id,
            policy_version="1",
            policy_sha256=receipt.policy_sha256,
            assessor_id="assessor-test",
            signer_key_id="signer-test",
            authority_id="authority-test",
            rule_id=receipt.rule_id,
            rule_version=candidate["rule_version"],
            rule_registry_sha256=candidate["rule_registry_sha256"],
            decision=decision,
            scope_id=receipt.scope_id,
            scope_version=self.source.scope.scope_version,
            scope_definition_sha256=receipt.scope_definition_sha256,
            scope_include_paths=self.source.scope.include_paths,
            scope_exclude_paths=self.source.scope.exclude_paths,
            repository_id=receipt.repository_id,
            verified_at=100,
            policy_expires_at=200,
            trust_configuration_expires_at=300,
        )
        object.__setattr__(
            authorization, "_verification_capability",
            _VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY,
        )
        assessment = VerifiedGraphRuleCandidateAssessment(
            assessment_sha256=assessment_payload["assessment_sha256"],
            candidate_id=candidate["candidate_id"],
            candidate_set_sha256=receipt.candidate_set_sha256,
            claim_id=receipt.claim_id,
            policy_id=receipt.policy_id,
            rule_id=receipt.rule_id,
            rule_version=candidate["rule_version"],
            rule_registry_sha256=candidate["rule_registry_sha256"],
            decision=decision,
            scope_id=receipt.scope_id,
            source_snapshot_id=receipt.source_snapshot_id,
            graph_snapshot_v2_id=receipt.graph_snapshot_v2_id,
            projection_verification_id=receipt.projection_verification_id,
            coverage_manifest_id=self.source.candidates.evaluation["coverage_manifest_id"],
            coverage_manifest_sha256=receipt.coverage_manifest_sha256,
            coverage_registry_id=self.source.candidates.evaluation["coverage_registry_id"],
            coverage_registry_sha256=self.source.candidates.evaluation["coverage_registry_sha256"],
            rule_coverage_plan_sha256=receipt.rule_coverage_plan_sha256,
            authorization=authorization,
            epistemic_coverage=EpistemicCoverageResult(
                claim_id=receipt.claim_id,
                status=EpistemicCoverageStatus.EVIDENCE_COMPLETE_WITHIN_DECLARED_MANIFEST,
                manifest_sha256=receipt.coverage_manifest_sha256,
                expected_obligation_ids=("obligation:test",),
                missing_obligation_ids=(),
                unresolved_obligation_ids=(),
                contested_obligation_ids=(),
                freshness_results=(("evidence:test", "FRESH"),),
                reasons=(),
                ledger_consistent=True,
            ),
            assessment_payload_json=canonical_trust_json(assessment_payload).decode("utf-8"),
        )
        object.__setattr__(
            assessment, "_verification_capability",
            _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
        )
        admission = evaluate_candidate_admission(
            assessment, source_scope_receipt=receipt, now_epoch=150,
        )
        self.assertEqual(admission.outcome, "ADMITTED_WITHIN_DECLARED_SCOPE")

        candidate_set_before = canonical_digest({
            "sha256": self.source.candidates.candidate_set_sha256,
            "candidates": list(self.source.candidates.candidates),
            "evaluation": dict(self.source.candidates.evaluation),
        })
        receipt_before = canonical_digest(receipt.payload())
        frame = build_decision_frame(
            admission, assessment, self.source.candidates, receipt, now_epoch=150,
        )
        replayed_frame = build_decision_frame(
            admission, assessment, self.source.candidates, receipt, now_epoch=150,
        )
        self.assertEqual(frame.decision_frame_id, replayed_frame.decision_frame_id)
        self.assertTrue(verify_decision_frame(frame))
        payload = frame.payload()
        self.assertEqual(payload["decision_objective"], "UNSPECIFIED")
        self.assertEqual(payload["candidate"]["candidate_id"], candidate["candidate_id"])
        self.assertEqual(payload["candidate"]["matched_node_ids"], candidate["node_ids"])
        self.assertEqual(payload["candidate"]["matched_edge_ids"], candidate["edge_ids"])
        self.assertEqual(payload["scope"]["include_paths"], list(self.source.scope.include_paths))
        self.assertEqual(payload["provenance"]["source_scope_inventory_sha256"], receipt.in_scope_inventory_sha256)
        self.assertEqual(payload["provenance"]["source_commit_oid"], receipt.commit_oid)
        self.assertEqual(payload["provenance"]["graph_manifest_sha256"], receipt.graph_manifest_sha256)
        self.assertEqual(payload["provenance"]["execution_report_sha256"], receipt.execution_report_sha256)
        self.assertIn("not an authoritative finding-ledger entry", payload["non_claims"][0].lower())
        self.assertEqual(
            candidate_set_before,
            canonical_digest({
                "sha256": self.source.candidates.candidate_set_sha256,
                "candidates": list(self.source.candidates.candidates),
                "evaluation": dict(self.source.candidates.evaluation),
            }),
        )
        self.assertEqual(receipt_before, canonical_digest(receipt.payload()))
        self.assertFalse(verify_decision_frame(dataclasses.replace(frame)))

        with self.assertRaisesRegex(DecisionFrameError, "evaluator_issued_admission_receipt_required"):
            build_decision_frame(
                dataclasses.replace(admission), assessment, self.source.candidates,
                receipt, now_epoch=150,
            )
        with self.assertRaisesRegex(DecisionFrameError, "assessment_authorization_not_current"):
            build_decision_frame(
                admission, assessment, self.source.candidates, receipt, now_epoch=200,
            )

        rebound_candidates = dataclasses.replace(
            self.source.candidates, candidate_set_sha256="0" * 64,
        )
        with self.assertRaisesRegex(DecisionFrameError, "candidate_set_verification_failed"):
            build_decision_frame(
                admission, assessment, rebound_candidates, receipt, now_epoch=150,
            )


if __name__ == "__main__":
    unittest.main()
