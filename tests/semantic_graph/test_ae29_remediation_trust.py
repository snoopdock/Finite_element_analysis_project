from __future__ import annotations

import base64
import copy
import hashlib
import hmac
import os
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29.remediation_trust import (
    RUNNER_ATTESTATION_SCHEMA,
    RUNNER_POLICY_SCHEMA,
    RemediationTrustError,
    consume_repair_approval_once,
    consume_ed25519_repair_approval_once,
    verify_ed25519_repair_approval,
    APPROVAL_ED25519_POLICY_SCHEMA,
    APPROVAL_ED25519_SCHEMA,
    verify_validation_runner_attestation,
)
from audit_engine.semantic_audit.ae29.remediation_validation import (
    APPROVAL_ALGORITHM,
    APPROVAL_POLICY_SCHEMA,
    APPROVAL_SCHEMA,
    validate_predicted_after_state,
)
from test_ae29_remediation_controller import _intake_inputs
import test_ae29_remediation_validation as validation_test_helpers


class RemediationTrustTests(unittest.TestCase):
    def _fixtures(self):
        helper = validation_test_helpers.RemediationValidationTests()
        values, compiled = helper._compiled()
        report = helper._post_audit(values, compiled)
        validation = validate_predicted_after_state(
            base_snapshot=values[2],
            repair_proposal=compiled["repair_proposal"],
            post_repair_audit_report=report,
        )
        return helper, values, compiled, report, validation

    def _approval_inputs(self, helper, proposal):
        return helper._policy_and_approval(proposal)

    def _runner_inputs(self, validation):
        private = Ed25519PrivateKey.generate()
        public = private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        policy_body = {
            "schema_version": RUNNER_POLICY_SCHEMA,
            "policy_id": "trusted-ae29-validation-runners",
            "policy_version": "1.0.0",
            "algorithm": "Ed25519",
            "max_attestation_lifetime_seconds": 1800,
            "signers": [{
                "key_id": "runner-signing-key-01",
                "runner_id": "isolated-ae29-runner",
                "public_key_sha256": hashlib.sha256(public).hexdigest(),
                "not_before": 1000,
                "not_after": 100000,
                "revoked": False,
            }],
        }
        policy = dict(policy_body)
        policy["policy_sha256"] = sha(canonical(policy_body))
        v = validation["validation"]
        body = {
            "schema_version": RUNNER_ATTESTATION_SCHEMA,
            "attestation_id": "runner-attestation-2026-01",
            "signer_key_id": "runner-signing-key-01",
            "runner_id": "isolated-ae29-runner",
            "issued_at": 2000,
            "expires_at": 2600,
            "source_revision": "a" * 40,
            "workflow_run_id": "46300000000",
            "runner_image_digest": "sha256:" + "b" * 64,
            "repair_sha256": v["repair_sha256"],
            "base_snapshot_sha256": v["base_snapshot_sha256"],
            "after_snapshot_sha256": v["after_snapshot_sha256"],
            "post_repair_audit_sha256": v["post_repair_audit_sha256"],
            "validation_sha256": v["validation_sha256"],
            "test_evidence_sha256": "c" * 64,
            "rule_registry_sha256": "d" * 64,
            "tests_status": "passed",
            "audit_status": "passed",
            "coverage_status": "COMPLETE_WITH_DECLARED_EXCLUSIONS",
            "semantic_postconditions_status": "passed",
        }
        signature = private.sign(b"AE29-RUNNER-ATTESTATION-V1\\0" + canonical(body))
        attestation = dict(body)
        attestation["signature_ed25519"] = base64.b64encode(signature).decode("ascii")
        return policy, {"runner-signing-key-01": public}, attestation

    def _ed25519_approval_inputs(self, proposal):
        private = Ed25519PrivateKey.generate()
        public = private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        policy_body = {
            "schema_version": APPROVAL_ED25519_POLICY_SCHEMA,
            "policy_id": "trusted-remediation-approvers",
            "policy_version": "1.0.0",
            "algorithm": "Ed25519",
            "max_approval_lifetime_seconds": 3600,
            "signers": [{
                "key_id": "approval-signing-key-01",
                "public_key_sha256": hashlib.sha256(public).hexdigest(),
                "not_before": 1000,
                "not_after": 100000,
                "revoked": False,
            }],
        }
        policy = dict(policy_body)
        policy["policy_sha256"] = sha(canonical(policy_body))
        body = {
            "schema_version": APPROVAL_ED25519_SCHEMA,
            "approval_id": "approval-ed25519-2026-01",
            "repair_sha256": proposal["repair_sha256"],
            "base_snapshot_sha256": proposal["base_snapshot_sha256"],
            "after_snapshot_sha256": proposal["after_snapshot_sha256"],
            "policy_id": policy["policy_id"],
            "policy_version": policy["policy_version"],
            "signer_key_id": "approval-signing-key-01",
            "issued_at": 2000,
            "expires_at": 2600,
            "nonce": "ed25519-approval-nonce-001",
        }
        signature = private.sign(b"AE29-REPAIR-APPROVAL-V1\\0" + canonical(body))
        approval = dict(body)
        approval["signature_ed25519"] = base64.b64encode(signature).decode("ascii")
        return policy, {"approval-signing-key-01": public}, approval

    def test_ed25519_approval_verifies_with_pinned_external_public_key(self):
        _, _, compiled, _, _ = self._fixtures()
        policy, keys, approval = self._ed25519_approval_inputs(compiled["repair_proposal"])
        result = verify_ed25519_repair_approval(
            repair_proposal=compiled["repair_proposal"], approval_record=approval,
            trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
            trusted_public_keys=keys, now_epoch=2200,
        )
        self.assertTrue(result["approval_verified"])
        self.assertFalse(result["repository_mutation_authorized"])

    def test_ed25519_approval_public_key_must_match_policy_fingerprint(self):
        _, _, compiled, _, _ = self._fixtures()
        policy, keys, approval = self._ed25519_approval_inputs(compiled["repair_proposal"])
        wrong_private = Ed25519PrivateKey.generate()
        wrong_public = wrong_private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        with self.assertRaisesRegex(RemediationTrustError, "trusted_approval_public_key_fingerprint_mismatch"):
            verify_ed25519_repair_approval(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys={"approval-signing-key-01": wrong_public},
                now_epoch=2200,
            )

    def test_ed25519_approval_tampering_is_rejected(self):
        _, _, compiled, _, _ = self._fixtures()
        policy, keys, approval = self._ed25519_approval_inputs(compiled["repair_proposal"])
        approval["repair_sha256"] = "f" * 64
        with self.assertRaisesRegex(RemediationTrustError, "approval_repair_or_snapshot_binding_mismatch"):
            verify_ed25519_repair_approval(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys=keys, now_epoch=2200,
            )

    def test_ed25519_approval_consumption_is_atomic_and_one_time(self):
        _, _, compiled, _, _ = self._fixtures()
        policy, keys, approval = self._ed25519_approval_inputs(compiled["repair_proposal"])
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "ed25519-ledger.sqlite3")
            first = consume_ed25519_repair_approval_once(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys=keys, now_epoch=2200, ledger_path=path,
            )
            self.assertFalse(first["repository_mutation_authorized"])
            with self.assertRaisesRegex(RemediationTrustError, "approval_id_or_nonce_already_consumed"):
                consume_ed25519_repair_approval_once(
                    repair_proposal=compiled["repair_proposal"], approval_record=approval,
                    trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                    trusted_public_keys=keys, now_epoch=2200, ledger_path=path,
                )

    def test_signed_runner_attestation_verifies_and_binds_all_digests(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        result = verify_validation_runner_attestation(
            validation_result=validation, attestation=attestation,
            trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
            trusted_public_keys=keys,
            expected_source_revision="a" * 40,
            expected_workflow_run_id="46300000000",
            expected_runner_image_digest="sha256:" + "b" * 64,
            expected_test_evidence_sha256="c" * 64,
            expected_rule_registry_sha256="d" * 64,
            now_epoch=2200,
        )
        self.assertTrue(result["signature_verified"])
        self.assertTrue(result["runner_execution_identity_trusted"])
        self.assertTrue(result["runner_attested_semantic_postconditions_passed"])
        self.assertFalse(result["semantic_correctness_proven"])
        self.assertFalse(result["repository_mutation_authorized"])

    def test_runner_attestation_signature_tampering_is_rejected(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        attestation["signature_ed25519"] = base64.b64encode(bytes(64)).decode("ascii")
        with self.assertRaisesRegex(RemediationTrustError, "runner_attestation_signature_invalid"):
            verify_validation_runner_attestation(
                validation_result=validation, attestation=attestation,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys=keys,
            expected_source_revision="a" * 40,
            expected_workflow_run_id="46300000000",
            expected_runner_image_digest="sha256:" + "b" * 64,
            expected_test_evidence_sha256="c" * 64,
            expected_rule_registry_sha256="d" * 64,
            now_epoch=2200,
            )

    def test_unpinned_runner_policy_is_rejected(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        with self.assertRaisesRegex(RemediationTrustError, "trusted_policy_digest_not_pinned"):
            verify_validation_runner_attestation(
                validation_result=validation, attestation=attestation,
                trusted_policy=policy, expected_policy_sha256="f" * 64,
                trusted_public_keys=keys,
            expected_source_revision="a" * 40,
            expected_workflow_run_id="46300000000",
            expected_runner_image_digest="sha256:" + "b" * 64,
            expected_test_evidence_sha256="c" * 64,
            expected_rule_registry_sha256="d" * 64,
            now_epoch=2200,
            )

    def test_runner_id_and_signer_policy_must_match(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        attestation["runner_id"] = "untrusted-runner"
        private = Ed25519PrivateKey.generate()
        attestation["signature_ed25519"] = base64.b64encode(
            private.sign(b"AE29-RUNNER-ATTESTATION-V1\\\\0" + canonical({k: v for k, v in attestation.items()
                                    if k != "signature_ed25519"}))
        ).decode("ascii")
        with self.assertRaisesRegex(RemediationTrustError, "runner_identity_not_allowlisted"):
            verify_validation_runner_attestation(
                validation_result=validation, attestation=attestation,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys=keys,
            expected_source_revision="a" * 40,
            expected_workflow_run_id="46300000000",
            expected_runner_image_digest="sha256:" + "b" * 64,
            expected_test_evidence_sha256="c" * 64,
            expected_rule_registry_sha256="d" * 64,
            now_epoch=2200,
            )

    def test_runner_attestation_must_bind_exact_after_state(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        attestation["after_snapshot_sha256"] = "f" * 64
        with self.assertRaisesRegex(RemediationTrustError, "runner_attestation_after_state_binding_mismatch"):
            # Signature is checked after the after-state binding.
            verify_validation_runner_attestation(
                validation_result=validation, attestation=attestation,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys=keys,
            expected_source_revision="a" * 40,
            expected_workflow_run_id="46300000000",
            expected_runner_image_digest="sha256:" + "b" * 64,
            expected_test_evidence_sha256="c" * 64,
            expected_rule_registry_sha256="d" * 64,
            now_epoch=2200,
            )

    def test_runner_attestation_must_match_independent_source_and_run_metadata(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        with self.assertRaisesRegex(RemediationTrustError, "runner_attestation_source_revision_binding_mismatch"):
            verify_validation_runner_attestation(
                validation_result=validation, attestation=attestation,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys=keys,
                expected_source_revision="e" * 40,
                expected_workflow_run_id="46300000000",
                expected_runner_image_digest="sha256:" + "b" * 64,
                expected_test_evidence_sha256="c" * 64,
                expected_rule_registry_sha256="d" * 64,
                now_epoch=2200,
            )

    def test_runner_public_key_must_match_policy_fingerprint(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        wrong_private = Ed25519PrivateKey.generate()
        wrong_public = wrong_private.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
        with self.assertRaisesRegex(RemediationTrustError, "trusted_runner_public_key_fingerprint_mismatch"):
            verify_validation_runner_attestation(
                validation_result=validation, attestation=attestation,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys={"runner-signing-key-01": wrong_public},
                expected_source_revision="a" * 40,
                expected_workflow_run_id="46300000000",
                expected_runner_image_digest="sha256:" + "b" * 64,
                expected_test_evidence_sha256="c" * 64,
                expected_rule_registry_sha256="d" * 64,
                now_epoch=2200,
            )

    def test_incomplete_runner_coverage_is_rejected(self):
        _, _, _, _, validation = self._fixtures()
        policy, keys, attestation = self._runner_inputs(validation)
        attestation["coverage_status"] = "INCOMPLETE"
        with self.assertRaisesRegex(RemediationTrustError, "runner_attestation_execution_not_successful"):
            verify_validation_runner_attestation(
                validation_result=validation, attestation=attestation,
                trusted_policy=policy, expected_policy_sha256=policy["policy_sha256"],
                trusted_public_keys=keys,
            expected_source_revision="a" * 40,
            expected_workflow_run_id="46300000000",
            expected_runner_image_digest="sha256:" + "b" * 64,
            expected_test_evidence_sha256="c" * 64,
            expected_rule_registry_sha256="d" * 64,
            now_epoch=2200,
            )

    def test_approval_consumption_is_persistent_and_one_time(self):
        helper, _, compiled, _, _ = self._fixtures()
        policy, keyring, approval = self._approval_inputs(helper, compiled["repair_proposal"])
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "approval-ledger.sqlite3")
            first = consume_repair_approval_once(
                repair_proposal=compiled["repair_proposal"], approval_record=approval,
                trusted_policy=policy, trusted_keyring=keyring,
                expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
                ledger_path=path,
            )
            self.assertFalse(first["repository_mutation_authorized"])
            with self.assertRaisesRegex(RemediationTrustError, "approval_id_or_nonce_already_consumed"):
                consume_repair_approval_once(
                    repair_proposal=compiled["repair_proposal"], approval_record=approval,
                    trusted_policy=policy, trusted_keyring=keyring,
                    expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
                    ledger_path=path,
                )

    def test_concurrent_consumption_allows_exactly_one_winner(self):
        helper, _, compiled, _, _ = self._fixtures()
        policy, keyring, approval = self._approval_inputs(helper, compiled["repair_proposal"])
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "approval-ledger.sqlite3")
            def attempt():
                try:
                    consume_repair_approval_once(
                        repair_proposal=compiled["repair_proposal"], approval_record=approval,
                        trusted_policy=policy, trusted_keyring=keyring,
                        expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
                        ledger_path=path,
                    )
                    return "consumed"
                except RemediationTrustError as exc:
                    return str(exc)
            with ThreadPoolExecutor(max_workers=2) as pool:
                results = list(pool.map(lambda _: attempt(), range(2)))
            self.assertEqual(results.count("consumed"), 1)
            self.assertEqual(results.count("approval_id_or_nonce_already_consumed"), 1)

    def test_incompatible_ledger_schema_fails_closed(self):
        helper, _, compiled, _, _ = self._fixtures()
        policy, keyring, approval = self._approval_inputs(helper, compiled["repair_proposal"])
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "old-ledger.sqlite3")
            with sqlite3.connect(path) as connection:
                connection.execute("CREATE TABLE ledger_metadata (singleton INTEGER PRIMARY KEY, schema_version TEXT NOT NULL)")
                connection.execute("INSERT INTO ledger_metadata VALUES (1, 'future-ledger-schema')")
            os.chmod(path, 0o600)
            with self.assertRaisesRegex(RemediationTrustError, "approval_ledger_schema_version_mismatch"):
                consume_repair_approval_once(
                    repair_proposal=compiled["repair_proposal"], approval_record=approval,
                    trusted_policy=policy, trusted_keyring=keyring,
                    expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
                    ledger_path=path,
                )

    def test_ledger_requires_absolute_path_and_restrictive_permissions(self):
        helper, _, compiled, _, _ = self._fixtures()
        policy, keyring, approval = self._approval_inputs(helper, compiled["repair_proposal"])
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RemediationTrustError, "approval_ledger_path_must_be_absolute"):
                consume_repair_approval_once(
                    repair_proposal=compiled["repair_proposal"], approval_record=approval,
                    trusted_policy=policy, trusted_keyring=keyring,
                    expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
                    ledger_path="relative.sqlite3",
                )
            path = os.path.join(directory, "open.sqlite3")
            with open(path, "wb"):
                pass
            os.chmod(path, 0o644)
            with self.assertRaisesRegex(RemediationTrustError, "approval_ledger_permissions_too_open"):
                consume_repair_approval_once(
                    repair_proposal=compiled["repair_proposal"], approval_record=approval,
                    trusted_policy=policy, trusted_keyring=keyring,
                    expected_policy_sha256=policy["policy_sha256"], now_epoch=2200,
                    ledger_path=path,
                )


if __name__ == "__main__":
    unittest.main()
