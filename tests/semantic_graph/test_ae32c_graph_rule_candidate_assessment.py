from __future__ import annotations

import base64
import copy
import dataclasses
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import test_m7542_projection_input as projection_fixture
from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    install_prepared_ae32b_projection, prepare_ae32b_projection,
)
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    build_graph_rule_finding_candidates,
)
from audit_engine.semantic_audit.ae32c.graph_rule_candidate_assessment import (
    GraphRuleCandidateAssessmentError, assess_graph_rule_candidate,
    verify_signed_graph_rule_candidate_assessment,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import ASSESSMENT_SIGNATURE_DOMAIN
from audit_engine.decision_ledger.trust_config import canonical_trust_json
from test_ae32c_assessment_trust import NOW, _fixtures as assessment_trust_fixtures
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation, ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    build_rule_derived_coverage_manifest,
)


class GraphRuleCandidateAssessmentTests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()
        self.tools = RepositoryEvidenceTools(
            self.fixture.root,
            source_revision=self.fixture.source["source"]["commit_oid"],
            graph_backend="reference",
            source_provider=self.fixture.reader,
            defer_graph_service=True,
        )
        preparation = prepare_ae32b_projection(
            self.tools,
            source_manifest=self.fixture.source,
            source_reader=self.fixture.reader,
            claim=self.fixture.claim,
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
            python_runtime="3.11.test",
        )
        assessments = {
            obligation_id: CoverageObligation(
                obligation_id, ObligationDisposition.UNKNOWN,
                limitation="structural observation is not semantic acceptance",
            )
            for obligation_id in preparation.plan.expected_obligation_ids
        }
        coverage = build_rule_derived_coverage_manifest(
            self.fixture.claim, preparation.plan, assessments=assessments,
        )
        self.installation = install_prepared_ae32b_projection(
            preparation, coverage_manifest=coverage, scope_exclusions={},
        )
        self.candidate_set = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        self.candidate = self.candidate_set.candidates[0]

    def tearDown(self):
        self.tools.close()
        self.fixture.tearDown()

    def _assess(self, **overrides):
        args = {
            "candidate_set": self.candidate_set,
            "candidate_id": self.candidate["candidate_id"],
            "decision": "UNKNOWN",
            "assessor_id": "reviewer-001",
            "authority_id": "repository-audit-policy",
            "policy_version": "1.0.0",
            "policy_id": "assessment-policy-0001",
            "scope_id": self.candidate["scope_id"],
            "rationale": "Coverage is not complete for this rule's declared dimensions.",
            "unresolved_gaps": ("declared_source_coverage_incomplete",),
        }
        args.update(overrides)
        return assess_graph_rule_candidate(**args)

    def test_unknown_assessment_is_explicit_and_non_authoritative(self):
        ledger_before = copy.deepcopy(self.tools.graph_snapshot_v2_manifest["finding_ledger"])
        assessment = self._assess()
        self.assertEqual(assessment["decision"], "UNKNOWN")
        self.assertEqual(assessment["candidate_id"], self.candidate["candidate_id"])
        self.assertEqual(assessment["graph_snapshot_v2_id"], self.candidate["graph_snapshot_v2_id"])
        self.assertFalse(assessment["finding_created"])
        self.assertFalse(assessment["finding_ledger_mutated"])
        self.assertFalse(assessment["semantic_acceptance"])
        self.assertFalse(assessment["obligation_satisfied"])
        self.assertFalse(assessment["repair_authorized"])
        self.assertNotIn("finding_id", assessment)
        self.assertEqual(
            self.tools.graph_snapshot_v2_manifest["finding_ledger"], ledger_before,
        )

    def test_assessment_binds_exact_coverage_manifest_and_registry_receipt(self):
        evaluation = self.candidate_set.evaluation
        assessment = self._assess()
        for field in (
            "coverage_manifest_id",
            "coverage_manifest_sha256",
            "coverage_registry_id",
            "coverage_registry_sha256",
            "rule_coverage_plan_sha256",
        ):
            self.assertEqual(assessment[field], evaluation[field])
        self.assertEqual(len(assessment["coverage_manifest_sha256"]), 64)
        self.assertEqual(len(assessment["coverage_registry_sha256"]), 64)

    def test_confirmation_is_rejected_when_candidate_coverage_is_incomplete(self):
        evidence = self.candidate["source_references"][0]
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "confirmation_requires_complete_declared_scope|confirmation_requires_complete_source_coverage|confirmation_requires_complete_epistemic_coverage",
        ):
            self._assess(
                decision="CONFIRMED_WITHIN_DECLARED_SCOPE",
                rationale="Attempted confirmation.",
                evidence_refs=(evidence,),
                unresolved_gaps=(),
            )

    def test_disputed_assessment_requires_conflicting_evidence(self):
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "disputed_assessment_requires_conflicting_evidence",
        ):
            self._assess(decision="DISPUTED", unresolved_gaps=())
        assessment = self._assess(
            decision="DISPUTED",
            conflicting_evidence_refs=("counter-evidence:sha256:abc",),
            unresolved_gaps=(),
        )
        self.assertEqual(assessment["decision"], "DISPUTED")
        self.assertEqual(
            assessment["conflicting_evidence_refs"],
            ["counter-evidence:sha256:abc"],
        )

    def test_evidence_reference_must_be_bound_to_candidate(self):
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "assessment_evidence_not_bound_to_candidate",
        ):
            self._assess(
                decision="REJECTED",
                evidence_refs=({"path": "other.py", "source_sha256": "0" * 64},),
                unresolved_gaps=(),
            )

    def test_assessment_identity_is_deterministic_under_mapping_order(self):
        reference = self.candidate["source_references"][0]
        reversed_reference = {
            key: reference[key] for key in reversed(list(reference.keys()))
        }
        first = self._assess(
            decision="REJECTED",
            evidence_refs=(reference,),
            unresolved_gaps=(),
            rationale="The matched pattern is not relevant under the declared policy.",
        )
        second = self._assess(
            decision="REJECTED",
            evidence_refs=(reversed_reference,),
            unresolved_gaps=(),
            rationale="The matched pattern is not relevant under the declared policy.",
        )
        self.assertEqual(first["assessment_sha256"], second["assessment_sha256"])

    def test_candidate_set_rejects_rebound_coverage_manifest_scope(self):
        tampered_manifest = dataclasses.replace(
            self.candidate_set.coverage_manifest, scope_id="wider-scope",
        )
        tampered_set = dataclasses.replace(
            self.candidate_set, coverage_manifest=tampered_manifest,
        )
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "candidate_set_coverage_manifest_invalid",
        ):
            self._assess(candidate_set=tampered_set)

    def test_assessment_scope_must_equal_the_verified_claim_scope(self):
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "assessment_scope_mismatch_with_candidate_claim",
        ):
            self._assess(scope_id="wider-repository-scope")

    def test_signed_assessment_rejects_source_paths_outside_canonical_scope(self):
        private_key, trust, policy, policy_raw = assessment_trust_fixtures(
            scope_paths=["other"],
        )
        assessment = self._assess(
            assessor_id="assessor-0001",
            authority_id="authority-team-0001",
            policy_version="1",
            scope_id="scope:repo",
            policy_sha256=policy.digest,
            scope_definition_sha256=policy.scopes["scope:repo"].definition_sha256,
        )
        signature = private_key.sign(
            ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(assessment),
        )
        envelope = {
            "assessment": assessment,
            "signer_key_id": "assessor-key-0001",
            "signature_ed25519": base64.b64encode(signature).decode("ascii"),
        }
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "candidate_source_reference_outside_authorized_scope",
        ):
            verify_signed_graph_rule_candidate_assessment(
                self.candidate_set, envelope, policy_raw=policy_raw,
                trust_config=trust, now_epoch=NOW,
            )

    def test_confirmed_signed_assessment_requires_persisted_coverage_stores(self):
        private_key, trust, policy, policy_raw = assessment_trust_fixtures()
        complete_manifest = build_rule_derived_coverage_manifest(
            self.installation.claim, self.installation.plan,
            assessments={
                obligation_id: CoverageObligation(
                    obligation_id, ObligationDisposition.EVIDENCE_BOUND,
                    ("evidence:synthetic-unverified",),
                )
                for obligation_id in self.installation.plan.expected_obligation_ids
            },
        )
        installation = dataclasses.replace(
            self.installation, coverage_manifest=complete_manifest,
        )
        candidate_set = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=installation,
        )
        candidate = candidate_set.candidates[0]
        assessment = assess_graph_rule_candidate(
            candidate_set,
            candidate_id=candidate["candidate_id"],
            decision="CONFIRMED_WITHIN_DECLARED_SCOPE",
            assessor_id="assessor-0001",
            authority_id="authority-team-0001",
            policy_id=policy.policy_id,
            policy_version=policy.policy_version,
            policy_sha256=policy.digest,
            scope_id=candidate["scope_id"],
            scope_definition_sha256=policy.scopes[candidate["scope_id"]].definition_sha256,
            rationale="All declared obligations are represented; persisted evidence must still be verified.",
            evidence_refs=(candidate["source_references"][0],),
            unresolved_gaps=(),
        )
        signature = private_key.sign(
            ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(assessment),
        )
        envelope = {
            "assessment": assessment,
            "signer_key_id": "assessor-key-0001",
            "signature_ed25519": base64.b64encode(signature).decode("ascii"),
        }
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "assessment_persisted_coverage_stores_required",
        ):
            verify_signed_graph_rule_candidate_assessment(
                candidate_set, envelope, policy_raw=policy_raw,
                trust_config=trust, now_epoch=NOW,
            )

    def test_signed_assessment_consumer_binds_signature_to_exact_candidate_set(self):
        private_key, trust, policy, policy_raw = assessment_trust_fixtures()
        assessment = self._assess(
            assessor_id="assessor-0001",
            authority_id="authority-team-0001",
            policy_version="1",
            scope_id="scope:repo",
            policy_sha256=policy.digest,
            scope_definition_sha256=policy.scopes["scope:repo"].definition_sha256,
        )
        signature = private_key.sign(
            ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(assessment),
        )
        envelope = {
            "assessment": assessment,
            "signer_key_id": "assessor-key-0001",
            "signature_ed25519": base64.b64encode(signature).decode("ascii"),
        }
        receipt = verify_signed_graph_rule_candidate_assessment(
            self.candidate_set, envelope, policy_raw=policy_raw,
            trust_config=trust, now_epoch=NOW,
        )
        self.assertEqual(receipt.candidate_id, self.candidate["candidate_id"])
        self.assertEqual(receipt.candidate_set_sha256, self.candidate_set.candidate_set_sha256)
        self.assertEqual(receipt.rule_id, self.candidate["rule_id"])
        self.assertEqual(receipt.authorization.assessor_id, "assessor-0001")
        self.assertEqual(receipt.authorization.scope_id, "scope:repo")

    def test_signed_assessment_cannot_rebind_candidate_set_identity(self):
        private_key, trust, policy, policy_raw = assessment_trust_fixtures()
        assessment = self._assess(
            assessor_id="assessor-0001",
            authority_id="authority-team-0001",
            policy_version="1",
            scope_id="scope:repo",
            policy_sha256=policy.digest,
            scope_definition_sha256=policy.scopes["scope:repo"].definition_sha256,
        )
        assessment["candidate_set_sha256"] = "0" * 64
        payload = {key: value for key, value in assessment.items() if key != "assessment_sha256"}
        from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
        assessment["assessment_sha256"] = canonical_digest(payload)
        signature = private_key.sign(
            ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(assessment),
        )
        envelope = {
            "assessment": assessment,
            "signer_key_id": "assessor-key-0001",
            "signature_ed25519": base64.b64encode(signature).decode("ascii"),
        }
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError,
            "signed_assessment_does_not_match_candidate_set",
        ):
            verify_signed_graph_rule_candidate_assessment(
                self.candidate_set, envelope, policy_raw=policy_raw,
                trust_config=trust, now_epoch=NOW,
            )

    def test_tampered_candidate_set_digest_is_rejected(self):
        tampered = dataclasses.replace(
            self.candidate_set, candidate_set_sha256="0" * 64,
        )
        with self.assertRaisesRegex(
            GraphRuleCandidateAssessmentError, "candidate_set_digest_mismatch",
        ):
            assess_graph_rule_candidate(
                tampered,
                candidate_id=self.candidate["candidate_id"],
                decision="UNKNOWN",
                assessor_id="reviewer-001",
                authority_id="repository-audit-policy",
                policy_version="1.0.0",
                scope_id=self.candidate["scope_id"],
                rationale="Review required.",
                unresolved_gaps=("coverage_incomplete",),
            )


if __name__ == "__main__":
    unittest.main()
