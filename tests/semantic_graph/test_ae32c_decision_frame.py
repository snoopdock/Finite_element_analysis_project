from __future__ import annotations

import base64
import dataclasses
import tempfile
import unittest
from pathlib import Path

import test_m7542_projection_input as projection_fixture
from test_ae32c_assessment_trust import (
    NOW,
    _fixtures as assessment_trust_fixtures,
)
from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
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
    prepare_ae32b_projection,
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


class SourceCoverageBoundaryTests(unittest.TestCase):
    def test_only_exact_fully_represented_inventory_is_complete(self):
        from audit_engine.semantic_audit.ae32c.graph_rule_engine import _verified_source_status

        represented = {"path": "src/a.py", "status": "represented"}
        entries = [{"path": "src/a.py"}]
        coverage = dict(schema="ae32c/graph-coverage/v1", status="COMPLETE_WITH_DECLARED_EXCLUSIONS",
                        source_unit_count=1, represented_count=1, excluded_count=0,
                        unaccounted_count=0, source_units=[represented])
        self.assertEqual(_verified_source_status(coverage, entries), "COMPLETE")
        for delta in (
            dict(status="INCOMPLETE"), dict(schema="other"), dict(source_unit_count=True),
            dict(represented_count=0), dict(excluded_count=1), dict(unaccounted_count=1),
            dict(source_units=[]), dict(source_units=[dict(represented, status="excluded")]),
            dict(source_units=[represented, represented], represented_count=2, source_unit_count=2),
        ):
            with self.subTest(delta=delta):
                self.assertNotEqual(_verified_source_status(coverage | delta, entries), "COMPLETE")
        for bad in (None, [], [{"path": "src/b.py"}], entries * 2):
            self.assertNotEqual(_verified_source_status(coverage, bad), "COMPLETE")


class DecisionFrameTests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()
        self.addCleanup(self.fixture.tearDown)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)

        self.tools = RepositoryEvidenceTools(
            self.fixture.root,
            source_revision=self.fixture.source["source"]["commit_oid"],
            graph_backend="reference",
            source_provider=self.fixture.reader,
            defer_graph_service=True,
        )
        self.addCleanup(self.tools.close)

        self.preparation = prepare_ae32b_projection(
            self.tools,
            source_manifest=self.fixture.source,
            source_reader=self.fixture.reader,
            claim=self.fixture.claim,
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
            python_runtime="3.11.test",
        )

        self.assurance = AssuranceStore(root / "assurance.sqlite")
        self.epistemic = EpistemicStore(root / "epistemic.sqlite")
        self.addCleanup(self.assurance.close)
        self.addCleanup(self.epistemic.close)

        claim = self.fixture.claim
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
            for obligation_id in self.preparation.plan.expected_obligation_ids
        }
        complete_manifest = build_rule_derived_coverage_manifest(
            claim, self.preparation.plan,
            assessments=complete_obligations,
        )
        self.installation = install_prepared_ae32b_projection(
            self.preparation,
            coverage_manifest=complete_manifest,
            scope_exclusions={},
        )
        self.candidates = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools,
            installation=self.installation,
        )

        self.private_key, self.trust, self.policy, self.policy_raw = (
            assessment_trust_fixtures(scope_paths=["src"])
        )
        self.scope = self.policy.scopes["scope:repo"]
        self.source_scope_receipt = verify_source_scope_inventory(
            tools=self.tools,
            installation=self.installation,
            candidate_set=self.candidates,
            scope=self.scope,
            policy_id=self.policy.policy_id,
            policy_sha256=self.policy.digest,
        )

        self.candidate = self.candidates.candidates[0]
        self.assessment_record = assess_graph_rule_candidate(
            self.candidates,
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
        envelope = {
            "assessment": self.assessment_record,
            "signer_key_id": "assessor-key-0001",
            "signature_ed25519": base64.b64encode(signature).decode("ascii"),
        }
        self.assessment = verify_signed_graph_rule_candidate_assessment(
            self.candidates,
            envelope,
            policy_raw=self.policy_raw,
            trust_config=self.trust,
            now_epoch=NOW,
            assurance_store=self.assurance,
            epistemic_store=self.epistemic,
        )
        from audit_engine.semantic_audit.ae32c.admission_evaluator import (
            evaluate_candidate_admission,
        )
        self.admission = evaluate_candidate_admission(
            self.assessment,
            source_scope_receipt=self.source_scope_receipt,
            now_epoch=NOW,
        )

    def test_real_signed_persisted_admission_builds_canonical_decision_frame(self):
        self.assertEqual(self.admission.outcome, "ADMITTED_WITHIN_DECLARED_SCOPE")
        self.assertEqual(self.assessment.authorization.assessor_id, "assessor-0001")
        self.assertEqual(self.assessment.authorization.scope_id, self.scope.scope_id)

        candidate_set_before = canonical_digest({
            "sha256": self.candidates.candidate_set_sha256,
            "candidates": list(self.candidates.candidates),
            "evaluation": dict(self.candidates.evaluation),
        })
        receipt_before = canonical_digest(self.source_scope_receipt.payload())
        frame = build_decision_frame(
            self.admission, self.assessment, self.candidates,
            self.source_scope_receipt, now_epoch=NOW,
        )
        replayed = build_decision_frame(
            self.admission, self.assessment, self.candidates,
            self.source_scope_receipt, now_epoch=NOW,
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
                "sha256": self.candidates.candidate_set_sha256,
                "candidates": list(self.candidates.candidates),
                "evaluation": dict(self.candidates.evaluation),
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
                self.candidates,
                self.source_scope_receipt,
                now_epoch=NOW,
            )

        with self.assertRaisesRegex(
            DecisionFrameError, "assessment_authorization_not_current",
        ):
            build_decision_frame(
                self.admission,
                self.assessment,
                self.candidates,
                self.source_scope_receipt,
                now_epoch=self.assessment.authorization.policy_expires_at,
            )

        rebound = dataclasses.replace(
            self.candidates, candidate_set_sha256="0" * 64,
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
