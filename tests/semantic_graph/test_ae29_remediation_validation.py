from __future__ import annotations

import copy
import hashlib
import hmac
import unittest

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29.controller import make_audit_report, make_finding
from audit_engine.semantic_audit.ae29.remediation_compiler import compile_deterministic_repair
from audit_engine.semantic_audit.ae29.remediation_controller import evaluate_deterministic_remediation_intake
from audit_engine.semantic_audit.ae29.remediation_validation import (
    AFTER_STATE_VALIDATION_SCHEMA,
    APPROVAL_ALGORITHM,
    APPROVAL_POLICY_SCHEMA,
    APPROVAL_SCHEMA,
    RemediationValidationError,
    validate_predicted_after_state,
    verify_repair_approval,
)
from test_ae29_remediation_controller import _intake_inputs


class RemediationValidationTests(unittest.TestCase):
    def _compiled(self):
        values = _intake_inputs()
        source, graph, snapshot, handoff, audit, space, decision = values
        intake = evaluate_deterministic_remediation_intake(
            source_manifest=source, graph_manifest=graph, snapshot=snapshot,
            handoff=handoff, ae29_audit_report=audit, candidate_space=space,
            decision=decision, decision_rule="WEIGHTED_SUM",
        )
        compiled = compile_deterministic_repair(
            source_manifest=source, graph_manifest=graph, snapshot=snapshot,
            handoff=handoff, ae29_audit_report=audit, candidate_space=space,
            decision=decision, intake=intake, decision_rule="WEIGHTED_SUM",
        )
        return values, compiled

    def _post_audit(self, values, compiled, status="resolved"):
        source, graph, snapshot, handoff, audit, space, decision = values
        original = audit["findings"][0]
        evidence_paths = [item["path"] for item in original["evidence"]]
        finding = make_finding(
            compiled["after_snapshot"],
            finding_id=original["finding_id"],
            rule_id=original["rule_id"],
            category=original["category"],
            severity=original["severity"],
            title=original["title"],
            message="Post-repair disposition recorded for validation.",
            evidence_paths=evidence_paths,
            status=status,
        )
        return make_audit_report(
            compiled["after_snapshot"], [finding],
            auditor_id="m7536-test-auditor",
            auditor_version="1.0.0",
            run_sha256="b" * 64,
        )

    def _policy_and_approval(self, proposal, *, revoked=False, issued=2000, expires=2500):
        secret = b"test-only-approval-secret-material-32-bytes-minimum"
        policy_body = {
            "schema_version": APPROVAL_POLICY_SCHEMA,
            "policy_id": "repo-remediation-approval",
            "policy_version": "1.0.0",
            "algorithm": APPROVAL_ALGORITHM,
            "max_approval_lifetime_seconds": 3600,
            "signers": [{
                "key_id": "release-approver-01",
                "not_before": 1000,
                "not_after": 100000,
                "revoked": revoked,
            }],
        }
        policy = dict(policy_body)
        policy["policy_sha256"] = sha(canonical(policy_body))
        approval = {
            "schema_version": APPROVAL_SCHEMA,
            "approval_id": "approval-2026-0001",
            "repair_sha256": proposal["repair_sha256"],
            "base_snapshot_sha256": proposal["base_snapshot_sha256"],
            "after_snapshot_sha256": proposal["after_snapshot_sha256"],
            "policy_id": policy["policy_id"],
            "policy_version": policy["policy_version"],
            "signer_key_id": "release-approver-01",
            "issued_at": issued,
            "expires_at": expires,
            "nonce": "nonce-value-at-least-16",
        }
        approval["signature_hmac_sha256"] = hmac.new(
            secret, canonical(approval), hashlib.sha256
        ).hexdigest()
        return policy, {"release-approver-01": secret}, approval

    def test_absent_external_trust_configuration_fails_closed(self):
        values, compiled = self._compiled()
        result = verify_repair_approval(
            repair_proposal=compiled["repair_proposal"], approval_record=None,
            trusted_policy=None, trusted_keyring=None, expected_policy_sha256=None,
            now_epoch=2200,
        )
        self.assertEqual(result["status"], "NOT_CONFIGURED")
        self.assertFalse(result["approval_verified"])
        self.assertFalse(result["repository_mutation_authorized"])

    def test_valid_signature_is_verified_but_never_grants_mutation_authority(self):
        values, compiled = self._compiled()
        proposal = compiled["repair_proposal"]
        policy, keyring, approval = self._policy_and_approval(proposal)
        result = verify_repair_approval(
            repair_proposal=proposal, approval_record=approval,
            trusted_policy=policy, trusted_keyring=keyring,
            expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
        )
        self.assertEqual(result["status"], "CRYPTOGRAPHICALLY_VERIFIED")
        self.assertTrue(result["approval_verified"])
        self.assertFalse(result["repair_authorized"])
        self.assertFalse(result["repository_mutation_authorized"])

    def test_approval_cannot_supply_its_own_unpinned_policy(self):
        values, compiled = self._compiled()
        policy, keyring, approval = self._policy_and_approval(compiled["repair_proposal"])
        with self.assertRaisesRegex(RemediationValidationError, "trusted_policy_digest_not_pinned"):
            verify_repair_approval(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, trusted_keyring=keyring,
                expected_policy_sha256="f" * 64, now_epoch=2200,
            )

    def test_signature_tampering_is_rejected(self):
        values, compiled = self._compiled()
        policy, keyring, approval = self._policy_and_approval(compiled["repair_proposal"])
        approval["signature_hmac_sha256"] = "0" * 64
        with self.assertRaisesRegex(RemediationValidationError, "approval_signature_invalid"):
            verify_repair_approval(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, trusted_keyring=keyring,
                expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
            )

    def test_approval_is_bound_to_exact_repair_and_both_snapshots(self):
        values, compiled = self._compiled()
        policy, keyring, approval = self._policy_and_approval(compiled["repair_proposal"])
        altered = copy.deepcopy(compiled["repair_proposal"])
        altered["after_snapshot_sha256"] = "f" * 64
        altered["repair_sha256"] = sha(canonical({
            key: value for key, value in altered.items() if key != "repair_sha256"
        }))
        with self.assertRaisesRegex(RemediationValidationError, "approval_repair_binding_mismatch|approval_after_snapshot_binding_mismatch"):
            verify_repair_approval(
                repair_proposal=altered, approval_record=approval,
                trusted_policy=policy, trusted_keyring=keyring,
                expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
            )

    def test_revoked_signer_is_rejected(self):
        values, compiled = self._compiled()
        policy, keyring, approval = self._policy_and_approval(compiled["repair_proposal"], revoked=True)
        with self.assertRaisesRegex(RemediationValidationError, "approval_signer_revoked"):
            verify_repair_approval(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, trusted_keyring=keyring,
                expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
            )

    def test_expired_approval_is_rejected(self):
        values, compiled = self._compiled()
        policy, keyring, approval = self._policy_and_approval(
            compiled["repair_proposal"], issued=1000, expires=1500
        )
        with self.assertRaisesRegex(RemediationValidationError, "approval_expired_or_not_yet_valid"):
            verify_repair_approval(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, trusted_keyring=keyring,
                expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
            )

    def test_consumed_approval_id_is_rejected(self):
        values, compiled = self._compiled()
        policy, keyring, approval = self._policy_and_approval(compiled["repair_proposal"])
        with self.assertRaisesRegex(RemediationValidationError, "approval_record_already_consumed"):
            verify_repair_approval(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, trusted_keyring=keyring,
                expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
                consumed_approval_ids=[approval["approval_id"]],
            )

    def test_after_state_is_reconstructed_and_post_audit_is_bound(self):
        values, compiled = self._compiled()
        source, graph, snapshot, handoff, audit, space, decision = values
        report = self._post_audit(values, compiled)
        result = validate_predicted_after_state(
            base_snapshot=snapshot, repair_proposal=compiled["repair_proposal"],
            post_repair_audit_report=report,
        )
        self.assertEqual(result["validation"]["schema_version"], AFTER_STATE_VALIDATION_SCHEMA)
        self.assertEqual(
            result["after_snapshot"].snapshot_sha256,
            compiled["repair_proposal"]["after_snapshot_sha256"],
        )
        self.assertTrue(result["validation"]["byte_realization_verified"])
        self.assertTrue(result["validation"]["target_findings_explicitly_closed"])
        self.assertFalse(result["validation"]["auditor_execution_identity_trusted"])
        self.assertFalse(result["validation"]["semantic_postconditions_verified"])
        self.assertFalse(result["authority"]["repository_mutation_authorized"])

    def test_open_target_finding_fails_post_repair_validation(self):
        values, compiled = self._compiled()
        report = self._post_audit(values, compiled, status="open")
        with self.assertRaisesRegex(RemediationValidationError, "target_finding_not_resolved"):
            validate_predicted_after_state(
                base_snapshot=values[2], repair_proposal=compiled["repair_proposal"],
                post_repair_audit_report=report,
            )

    def test_suppressed_target_finding_is_not_treated_as_repaired(self):
        values, compiled = self._compiled()
        report = self._post_audit(values, compiled, status="suppressed")
        with self.assertRaisesRegex(RemediationValidationError, "target_finding_not_resolved"):
            validate_predicted_after_state(
                base_snapshot=values[2], repair_proposal=compiled["repair_proposal"],
                post_repair_audit_report=report,
            )

    def test_tampered_proposal_or_after_state_is_rejected(self):
        values, compiled = self._compiled()
        proposal = copy.deepcopy(compiled["repair_proposal"])
        proposal["operations"][0]["content_b64"] = "YXR0YWNr"
        report = self._post_audit(values, compiled)
        with self.assertRaisesRegex(RemediationValidationError, "repair_proposal_digest_mismatch"):
            validate_predicted_after_state(
                base_snapshot=values[2], repair_proposal=proposal,
                post_repair_audit_report=report,
            )

    def test_stale_base_snapshot_is_rejected(self):
        values, compiled = self._compiled()
        from audit_engine.semantic_audit.ae29.controller import RepositorySnapshot
        stale = RepositorySnapshot({**dict(values[2].files), "unrelated.txt": b"stale"})
        report = self._post_audit(values, compiled)
        with self.assertRaisesRegex(RemediationValidationError, "repair_proposal_base_snapshot_stale"):
            validate_predicted_after_state(
                base_snapshot=stale, repair_proposal=compiled["repair_proposal"],
                post_repair_audit_report=report,
            )


if __name__ == "__main__":
    unittest.main()
