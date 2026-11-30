from __future__ import annotations

import dataclasses
import hashlib
import unittest

import test_m7542_projection_input as projection_fixture
from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    install_prepared_ae32b_projection,
    prepare_ae32b_projection,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    CanonicalAssessmentScope,
    VerifiedAssessmentAuthorization,
    canonical_trust_json,
    _VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY,
)
from audit_engine.semantic_audit.ae32c.admission_evaluator import (
    evaluate_candidate_admission,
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
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation,
    EpistemicCoverageResult,
    EpistemicCoverageStatus,
    ObligationDisposition,
)
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    build_graph_rule_finding_candidates,
)
from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
    SourceScopeInventoryError,
    verify_source_scope_inventory,
    verify_source_scope_receipt,
    _SOURCE_SCOPE_VERIFICATION_CAPABILITY,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    build_rule_derived_coverage_manifest,
)


def _scope(scope_id, include_paths, exclude_paths=()):
    payload = {
        "scope_id": scope_id,
        "scope_version": "1",
        "repository_id": 12345,
        "include_paths": list(include_paths),
        "exclude_paths": list(exclude_paths),
    }
    digest = hashlib.sha256(canonical_trust_json(payload)).hexdigest()
    return CanonicalAssessmentScope(
        scope_id, "1", 12345, tuple(include_paths), tuple(exclude_paths), digest,
    )


class SourceScopeInventoryTests(unittest.TestCase):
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
        self.preparation = preparation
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
        self.candidates = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools,
            installation=self.installation,
        )
        self.scope = _scope(self.fixture.claim.scope_id, ("src",))

    def tearDown(self):
        self.tools.close()
        self.fixture.tearDown()

    def _verify(self, *, scope=None, installation=None, candidates=None):
        return verify_source_scope_inventory(
            tools=self.tools,
            installation=installation or self.installation,
            candidate_set=candidates or self.candidates,
            scope=scope or self.scope,
            policy_id="assessment-policy-test",
            policy_sha256="a" * 64,
        )

    def test_exact_git_inventory_and_base_child_graph_nodes_reconcile(self):
        receipt = self._verify()
        self.assertTrue(receipt.source_scope_verified)
        self.assertEqual(receipt.source_snapshot_id, self.fixture.source["source_snapshot_id"])
        self.assertEqual(receipt.source_entry_count, 1)
        self.assertEqual(receipt.in_scope_source_count, 1)
        self.assertEqual(receipt.excluded_source_count, 0)
        self.assertEqual(receipt.out_of_scope_source_count, 0)
        self.assertEqual(receipt.source_units[0][0], "src/graph.py")
        self.assertEqual(receipt.scope_id, self.fixture.claim.scope_id)
        self.assertEqual(receipt.candidate_set_sha256, self.candidates.candidate_set_sha256)

    def test_scope_must_equal_the_verified_claim_scope(self):
        wrong_scope = _scope("scope:other", ("src",))
        with self.assertRaisesRegex(
            SourceScopeInventoryError, "claim_scope_does_not_match_canonical_scope",
        ):
            self._verify(scope=wrong_scope)

    def test_scope_without_source_units_cannot_be_verified(self):
        empty_scope = _scope(self.fixture.claim.scope_id, ("docs",))
        with self.assertRaisesRegex(
            SourceScopeInventoryError, "canonical_scope_contains_no_source_units",
        ):
            self._verify(scope=empty_scope)

    def test_in_scope_file_missing_from_base_graph_fails_closed(self):
        changed_base = {
            "nodes": [],
            "edges": [],
        }
        changed_installation = dataclasses.replace(
            self.installation, base_graph=changed_base,
        )
        with self.assertRaises(SourceScopeInventoryError):
            self._verify(installation=changed_installation)

    def test_candidate_set_from_another_scope_or_snapshot_is_rejected(self):
        changed_candidates = dataclasses.replace(
            self.candidates,
            candidate_set_sha256="f" * 64,
        )
        with self.assertRaisesRegex(
            SourceScopeInventoryError, "candidate_set_identity_invalid",
        ):
            self._verify(candidates=changed_candidates)

    def test_mutated_git_object_identity_fails_closed(self):
        entry = self.installation.source_reader.entries["src/graph.py"]
        entry["git_object_oid"] = "0" * len(entry["git_object_oid"])
        with self.assertRaisesRegex(
            SourceScopeInventoryError, "source_extractor_evidence_replay_failed",
        ):
            self._verify()

    def test_path_aliases_and_windows_device_names_are_rejected(self):
        from audit_engine.semantic_audit.ae32c.source_scope_inventory import (
            _validate_portable_path,
        )
        for path in (
            "src/trailing.", "src/trailing ", "src/CON.txt", "src/a:b.py",
            "src/e\u0301.py",
        ):
            with self.subTest(path=path):
                with self.assertRaises(SourceScopeInventoryError):
                    _validate_portable_path(path)

    
    def test_caller_constructed_receipt_cannot_claim_verifier_execution(self):
        receipt = self._verify()
        forged = dataclasses.replace(receipt, receipt_sha256="")
        forged = dataclasses.replace(
            forged, receipt_sha256=canonical_digest(forged.payload()),
        )
        self.assertFalse(verify_source_scope_receipt(forged))

    def test_receipt_rehash_cannot_hide_source_unit_inventory_tampering(self):
        receipt = self._verify()
        original = receipt.source_units[0]
        changed = ("src/other.py",) + original[1:]
        tampered = dataclasses.replace(
            receipt, source_units=(changed,), receipt_sha256="",
        )
        tampered = dataclasses.replace(
            tampered, receipt_sha256=canonical_digest(tampered.payload()),
        )
        object.__setattr__(
            tampered, "_verification_capability",
            _SOURCE_SCOPE_VERIFICATION_CAPABILITY,
        )
        self.assertFalse(verify_source_scope_receipt(tampered))

    def test_verified_scope_receipt_unlocks_only_matching_confirmed_assessment(self):
        receipt = self._verify()
        evaluation = self.candidates.evaluation
        assessment_sha256 = "9" * 64
        decision = "CONFIRMED_WITHIN_DECLARED_SCOPE"
        authorization = VerifiedAssessmentAuthorization(
            assessment_sha256=assessment_sha256,
            claim_id=receipt.claim_id,
            policy_id=receipt.policy_id,
            policy_version="1",
            policy_sha256=receipt.policy_sha256,
            assessor_id="assessor-test",
            signer_key_id="signer-test",
            authority_id="authority-test",
            rule_id=receipt.rule_id,
            rule_version=evaluation["rule_version"],
            rule_registry_sha256=evaluation["rule_registry_sha256"],
            decision=decision,
            scope_id=receipt.scope_id,
            scope_version=receipt.scope_version,
            scope_definition_sha256=receipt.scope_definition_sha256,
            scope_include_paths=("src",),
            scope_exclude_paths=(),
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
            assessment_sha256=assessment_sha256,
            candidate_id="candidate:test",
            candidate_set_sha256=receipt.candidate_set_sha256,
            claim_id=receipt.claim_id,
            policy_id=receipt.policy_id,
            rule_id=receipt.rule_id,
            rule_version=evaluation["rule_version"],
            rule_registry_sha256=evaluation["rule_registry_sha256"],
            decision=decision,
            scope_id=receipt.scope_id,
            source_snapshot_id=receipt.source_snapshot_id,
            graph_snapshot_v2_id=receipt.graph_snapshot_v2_id,
            projection_verification_id=receipt.projection_verification_id,
            coverage_manifest_id=evaluation["coverage_manifest_id"],
            coverage_manifest_sha256=receipt.coverage_manifest_sha256,
            coverage_registry_id=evaluation["coverage_registry_id"],
            coverage_registry_sha256=evaluation["coverage_registry_sha256"],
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
        )
        object.__setattr__(
            assessment, "_verification_capability",
            _VERIFIED_GRAPH_RULE_ASSESSMENT_CAPABILITY,
        )
        admitted = evaluate_candidate_admission(
            assessment, source_scope_receipt=receipt, now_epoch=150,
        )
        self.assertEqual(admitted.outcome, "ADMITTED_WITHIN_DECLARED_SCOPE")
        self.assertTrue(admitted.source_scope_verified)
        self.assertEqual(
            admitted.source_scope_inventory_sha256,
            receipt.in_scope_inventory_sha256,
        )

        tampered_receipt = dataclasses.replace(
            receipt, scope_definition_sha256="0" * 64,
        )
        object.__setattr__(
            tampered_receipt, "_verification_capability",
            _SOURCE_SCOPE_VERIFICATION_CAPABILITY,
        )
        blocked = evaluate_candidate_admission(
            assessment, source_scope_receipt=tampered_receipt, now_epoch=150,
        )
        self.assertEqual(blocked.outcome, "BLOCKED_PROVENANCE")
        self.assertFalse(blocked.source_scope_verified)

        changed_scope_payload = {
            "schema": "ae32c/canonical-source-scope-inventory/v1",
            "source_snapshot_id": receipt.source_snapshot_id,
            "source_inventory_sha256": receipt.source_inventory_sha256,
            "scope_id": receipt.scope_id,
            "scope_version": "2",
            "scope_definition_sha256": receipt.scope_definition_sha256,
            "counts": {
                "source_entry_count": receipt.source_entry_count,
                "in_scope_source_count": receipt.in_scope_source_count,
                "excluded_source_count": receipt.excluded_source_count,
                "out_of_scope_source_count": receipt.out_of_scope_source_count,
            },
            "source_units": [list(row) for row in receipt.source_units],
        }
        changed_scope = dataclasses.replace(
            receipt,
            scope_version="2",
            in_scope_inventory_sha256=canonical_digest(changed_scope_payload),
            receipt_sha256="",
        )
        changed_scope = dataclasses.replace(
            changed_scope,
            receipt_sha256=canonical_digest(changed_scope.payload()),
        )
        object.__setattr__(
            changed_scope, "_verification_capability",
            _SOURCE_SCOPE_VERIFICATION_CAPABILITY,
        )
        self.assertTrue(verify_source_scope_receipt(changed_scope))
        blocked_scope_version = evaluate_candidate_admission(
            assessment, source_scope_receipt=changed_scope, now_epoch=150,
        )
        self.assertEqual(blocked_scope_version.outcome, "BLOCKED_PROVENANCE")

        mismatched_plan = dataclasses.replace(
            receipt, rule_coverage_plan_sha256="0" * 64, receipt_sha256="",
        )
        mismatched_plan = dataclasses.replace(
            mismatched_plan,
            receipt_sha256=canonical_digest(mismatched_plan.payload()),
        )
        object.__setattr__(
            mismatched_plan, "_verification_capability",
            _SOURCE_SCOPE_VERIFICATION_CAPABILITY,
        )
        blocked_plan = evaluate_candidate_admission(
            assessment, source_scope_receipt=mismatched_plan, now_epoch=150,
        )
        self.assertEqual(blocked_plan.outcome, "BLOCKED_PROVENANCE")
        self.assertFalse(blocked_plan.source_scope_verified)




if __name__ == "__main__":
    unittest.main()
