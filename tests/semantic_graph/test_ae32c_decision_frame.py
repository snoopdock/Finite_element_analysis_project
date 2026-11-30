from __future__ import annotations

import base64
import dataclasses
import tempfile
import unittest
from pathlib import Path

import test_ae32c_source_scope_inventory as source_scope_fixture
from test_ae32c_assessment_trust import (
    NOW,
    _fixtures as assessment_trust_fixtures,
)
from audit_engine.semantic_audit.epistemic import (
    AssuranceStore,
    AssertionPolarity,
    EpistemicStore,
    EvidenceAssertion,
    EvidenceRef,
    ProvenanceManifest,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation,
    ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    build_rule_derived_coverage_manifest,
)
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    install_prepared_ae32b_projection,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    ASSESSMENT_SIGNATURE_DOMAIN,
)
from audit_engine.semantic_audit.ae32c.decision_frame import (
    DecisionFrameError,
    build_decision_frame,
    verify_decision_frame,
)
from audit_engine.semantic_audit.ae32c.graph_rule_candidate_assessment import (
    GraphRuleCandidateAssessmentError,
    assess_graph_rule_candidate,
    verify_signed_graph_rule_candidate_assessment,
)
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    build_graph_rule_finding_candidates,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
    verify_source_scope_inventory,
)
from audit_engine.decision_ledger.trust_config import canonical_trust_json


class DecisionFrameTests(unittest.TestCase):
    def setUp(self):
        self.source = source_scope_fixture.SourceScopeInventoryTests()
        self.source.setUp()
        self.addCleanup(self.source.tearDown)

        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.assurance = AssuranceStore(root / "assurance.sqlite")
        self.epistemic = EpistemicStore(root / "epistemic.sqlite")
        self.addCleanup(self.assurance.close)
        self.addCleanup(self.epistemic.close)

        claim = self.source.fixture.claim
        self.assurance.record(claim)
        evidence_ref = EvidenceRef(
            "evidence:decision-frame",
            claim.source_snapshot_id,
            "decision-frame-test-producer",
            "decision-frame-inventory-v1",
            "2026-11-30T12:00:00Z",
            "a" * 64,
        )
        assertion = EvidenceAssertion(
            "assertion:decision-frame",
            claim.proposition_id,
            AssertionPolarity.SUPPORTS,
            (evidence_ref,),
            claim.scope_id,
            "decision-frame-inventory-v1",
            "2026-11-30T12:00:01Z",
        )
        self.epistemic.record_assertion(assertion)
        self.epistemic.record_assertion_dependencies(assertion)
        for node in (
            f"snapshot:{claim.source_snapshot_id}",
            "producer:decision-frame-test-producer",
            "method:decision-frame-inventory-v1",
            f"artifact-sha256:{'a' * 64}",
        ):
            self.epistemic.record_dependency_manifest(
                ProvenanceManifest(
                    f"manifest:{node}", node, (), "decision-frame-test-terminal-v1",
                )
            )

        complete_obligations = {
            obligation_id: CoverageObligation(
                obligation_id,
                ObligationDisposition.EVIDENCE_BOUND,
                ("evidence:decision-frame",),
            )
            for obligation_id in self.source.preparation.plan.expected_obligation_ids
        }
        complete_manifest = build_rule_derived_coverage_manifest(
            claim, self.source.preparation.plan,
            assessments=complete_obligations,
        )
        self.source.installation = install_prepared_ae32b_projection(
            self.source.preparation,
            coverage_manifest=complete_manifest,
            scope_exclusions={},
        )
        self.source.candidates = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.source.tools,
            installation=self.source.installation,
        )

        self.private_key, self.trust, self.policy, self.policy_raw = (
            assessment_trust_fixtures(scope_paths=["src"])
        )
        self.scope = self.policy.scopes["scope:repo"]
        self.source.scope = self.scope
        self.source_scope_receipt = verify_source_scope_inventory(
            tools=self.source.tools,
            installation=self.source.installation,
            candidate_set=self.source.candidates,
            scope=self.scope,
            policy_id=self.policy.policy_id,
            policy_sha256=self.policy.digest,
        )

        self.candidate = self.source.candidates.candidates[0]
        self.assessment_record = assess_graph_rule_candidate(
            self.source.candidates,
            candidate_id=self.candidate["candidate_id"],
            decision="CONFIRMED_WITHIN_DECLARED_SCOPE",
            assessor_id="assessor-0001",
            authority_id="authority-team-0001",
            policy_version="1",
            scope_id=self.scope.scope_id,
            policy_id=self.policy.policy_id,
            policy_sha256=self.policy.digest,
            scope_definition_sha256=self.scope.definition_sha256,
            rationale="Persisted source inventory evidence satisfies the declared test obligations.",
            evidence_refs=tuple(self.candidate["source_references"]),
            conflicting_evidence_refs=(),
            unresolved_gaps=(),
        )
        signature = self.private_key.sign(
            ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(self.assessment_record),
        )
        self.assessment_envelope = {
            "assessment": self.assessment_record,
            "signer_key_id": "assessor-key-0001",
            "signature_ed25519": base64.b64encode(signature).decode("ascii"),
        }
        self.assessment = verify_signed_graph_rule_candidate_assessment(
            self.source.candidates,
            self.assessment_envelope,
            policy_raw=self.policy_raw,
            trust_config=self.trust,
            now_epoch=NOW,
            assurance_store=self.assurance,
            epistemic_store=self.epistemic,
        )
        self.admission = self._evaluate_admission()

    def _evaluate_admission(self):
        from audit_engine.semantic_audit.ae32c.admission_evaluator import (
            evaluate_candidate_admission,
        )
        return evaluate_candidate_admission(
            self.assessment,
            source_scope_receipt=self.source_scope_receipt,
            now_epoch=NOW,
        )

    def test_real_signed_persisted_admission_builds_canonical_decision_frame(self):
        self.assertEqual(self.admission.outcome, "ADMITTED_WITHIN_DECLARED_SCOPE")
        self.assertTrue(self.assessment.authorization.signer_key_id)
        self.assertEqual(self.assessment.authorization.scope_id, self.scope.scope_id)

        candidate_set_before = canonical_digest({
            "sha256": self.source.candidates.candidate_set_sha256,
            "candidates": list(self.source.candidates.candidates),
            "evaluation": dict(self.source.candidates.evaluation),
        })
        receipt_before = canonical_digest(self.source_scope_receipt.payload())
        frame = build_decision_frame(
            self.admission,
            self.assessment,
            self.source.candidates,
            self.source_scope_receipt,
            now_epoch=NOW,
        )
        replayed = build_decision_frame(
            self.admission,
            self.assessment,
            self.source.candidates,
            self.source_scope_receipt,
            now_epoch=NOW,
        )
        self.assertTrue(verify_decision_frame(frame))
        self.assertEqual(frame.decision_frame_id, replayed.decision_frame_id)
        payload = frame.payload()
        self.assertEqual(payload["decision_objective"], "UNSPECIFIED")
        self.assertEqual(payload["candidate"]["candidate_id"], self.candidate["candidate_id"])
        self.assertEqual(payload["candidate"]["matched_node_ids"], self.candidate["node_ids"])
        self.assertEqual(payload["candidate"]["matched_edge_ids"], self.candidate["edge_ids"])
        self.assertEqual(payload["assessment"]["assessor_id"], "assessor-0001")
        self.assertEqual(payload["assessment"]["authority_id"], "authority-team-0001")
        self.assertEqual(payload["scope"]["include_paths"], ["src"])
        self.assertEqual(
            payload["provenance"]["source_commit_oid"],
            self.source_scope_receipt.commit_oid,
        )
        self.assertEqual(
            payload["provenance"]["source_scope_inventory_sha256"],
            self.source_scope_receipt.in_scope_inventory_sha256,
        )
        self.assertIn(
            "not an authoritative finding-ledger entry",
            payload["non_claims"][0].lower(),
        )
        self.assertEqual(
            candidate_set_before,
            canonical_digest({
                "sha256": self.source.candidates.candidate_set_sha256,
                "candidates": list(self.source.candidates.candidates),
                "evaluation": dict(self.source.candidates.evaluation),
            }),
        )
        self.assertEqual(
            receipt_before, canonical_digest(self.source_scope_receipt.payload()),
        )
        self.assertFalse(verify_decision_frame(dataclasses.replace(frame)))

    def test_frame_rejects_copied_admission_expired_authorization_and_candidate_rebinding(self):
        with self.assertRaisesRegex(
            DecisionFrameError, "evaluator_issued_admission_receipt_required",
        ):
            build_decision_frame(
                dataclasses.replace(self.admission),
                self.assessment,
                self.source.candidates,
                self.source_scope_receipt,
                now_epoch=NOW,
            )

        with self.assertRaisesRegex(
            DecisionFrameError, "assessment_authorization_not_current",
        ):
            build_decision_frame(
                self.admission,
                self.assessment,
                self.source.candidates,
                self.source_scope_receipt,
                now_epoch=self.assessment.authorization.policy_expires_at,
            )

        rebound = dataclasses.replace(
            self.source.candidates, candidate_set_sha256="0" * 64,
        )
        with self.assertRaisesRegex(
            DecisionFrameError, "candidate_set_verification_failed",
        ):
            build_decision_frame(
                self.admission,
                self.assessment,
                rebound,
                self.source_scope_receipt,
                now_epoch=NOW,
            )


if __name__ == "__main__":
    unittest.main()
