from __future__ import annotations

import base64
from dataclasses import replace
import hashlib
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.decision_ledger.trust_config import (
    SCHEMA_VERSION, canonical_trust_json, load_trust_configuration,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    ASSESSMENT_ROLE, ASSESSMENT_SIGNATURE_DOMAIN, ASSESSMENT_TRUST_SCHEMA,
    AssessmentTrustError, load_assessment_trust_policy,
    verify_signed_assessment_authorization,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.graph_rule_engine import graph_rule_registry_digest

NOW = 1_800_000_000
REPOSITORY_ID = 1346375418
REPOSITORY = "snoopdock/Finite_element_analysis_project"
RULE_ID = "AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE"
RULE_VERSION = "1.0.0"
RULE_REGISTRY_SHA256 = graph_rule_registry_digest()


def _public_bytes(private_key):
    return private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def _policy_body(*, decision_values=None, scope_paths=None, exclude_paths=None, rule_registry_sha256=RULE_REGISTRY_SHA256):
    return {
        "schema_version": ASSESSMENT_TRUST_SCHEMA,
        "policy_id": "assessment-policy-0001",
        "policy_version": "1",
        "issued_at": "2026-01-01T00:00:00Z",
        "expires_at": "2028-01-01T00:00:00Z",
        "repository": {"id": REPOSITORY_ID, "full_name": REPOSITORY},
        "assessors": [{
            "assessor_id": "assessor-0001",
            "key_id": "assessor-key-0001",
            "authority_id": "authority-team-0001",
        }],
        "grants": [{
            "authority_id": "authority-team-0001",
            "rule_id": RULE_ID,
            "rule_version": RULE_VERSION,
            "rule_registry_sha256": rule_registry_sha256,
            "decisions": decision_values or [
                "CONFIRMED_WITHIN_DECLARED_SCOPE", "NEEDS_REVIEW", "UNKNOWN",
            ],
            "scope_ids": ["scope:repo"],
        }],
        "scopes": [{
            "scope_id": "scope:repo",
            "scope_version": "1",
            "repository_id": REPOSITORY_ID,
            "include_paths": scope_paths or ["src"],
            "exclude_paths": exclude_paths if exclude_paths is not None else [],
        }],
    }


def _fixtures(*, revoked_at=None, not_after=1_900_000_000, decision_values=None,
              scope_paths=None, exclude_paths=None, load_policy=True, signer_roles=None,
              rule_registry_sha256=RULE_REGISTRY_SHA256):
    private_key = Ed25519PrivateKey.from_private_bytes(b"k" * 32)
    public_key = _public_bytes(private_key)
    policy_raw = canonical_trust_json(_policy_body(
        decision_values=decision_values, scope_paths=scope_paths,
        exclude_paths=exclude_paths, rule_registry_sha256=rule_registry_sha256,
    ))
    trust_value = {
        "schema_version": SCHEMA_VERSION,
        "trust_config_id": "root-config-0001",
        "version": "1.0.0",
        "issued_at": "2026-01-01T00:00:00Z",
        "expires_at": "2028-01-01T00:00:00Z",
        "repository": {"id": REPOSITORY_ID, "full_name": REPOSITORY},
        "workflows": [{
            "workflow_id": 434614366,
            "path": ".github/workflows/m7_5_38_a4_p2_evidence_producer.yml",
            "sha256": "a" * 64,
            "branch": "stage1/section-uuids",
        }],
        "policies": [{
            "policy_id": "assessment-policy-0001",
            "version": "1",
            "sha256": hashlib.sha256(policy_raw).hexdigest(),
        }],
        "signers": [{
            "key_id": "assessor-key-0001",
            "public_key_ed25519": base64.b64encode(public_key).decode("ascii"),
            "roles": signer_roles or [ASSESSMENT_ROLE],
            "not_before": 1_700_000_000,
            "not_after": not_after,
            "revoked_at": revoked_at,
        }],
        "event_roles": {"approval_issued": signer_roles or [ASSESSMENT_ROLE]},
        "quorums": {"approval_issued": 1},
        "ledger": {
            "repository": REPOSITORY,
            "ref": "refs/heads/stage1/section-uuids-ledger",
            "checkpoint_commit_sha": "c" * 40,
            "checkpoint_tip_digest": "d" * 64,
        },
    }
    trust_raw = canonical_trust_json(trust_value)
    trust = load_trust_configuration(
        trust_raw, expected_sha256=hashlib.sha256(trust_raw).hexdigest(),
        now_epoch=NOW,
    )
    policy = (load_assessment_trust_policy(
        policy_raw, trust_config=trust, now_epoch=NOW,
    ) if load_policy else None)
    return private_key, trust, policy, policy_raw


def _envelope(private_key, policy, *, decision="CONFIRMED_WITHIN_DECLARED_SCOPE",
              scope_id="scope:repo", rule_id=RULE_ID, rule_version=RULE_VERSION):
    payload = {
        "schema": "ae32c/graph-rule-candidate-assessment/v1",
        "decision": decision,
        "candidate_id": "candidate-0001",
        "candidate_set_sha256": "1" * 64,
        "claim_id": "claim:demo",
        "proposition_id": "prop:demo",
        "subject_id": "repository",
        "policy_id": "assessment-policy-0001",
        "rule_id": rule_id,
        "rule_version": rule_version,
        "rule_registry_sha256": RULE_REGISTRY_SHA256,
        "assessor_id": "assessor-0001",
        "authority_id": "authority-team-0001",
        "policy_version": "1",
        "policy_sha256": policy.digest,
        "scope_id": scope_id,
        "scope_definition_sha256": (
            policy.scopes[scope_id].definition_sha256 if scope_id in policy.scopes else "0" * 64
        ),
        "source_snapshot_id": "source-snapshot-0001",
        "graph_snapshot_v2_id": "graph-snapshot-0001",
    }
    assessment = {**payload, "assessment_sha256": canonical_digest(payload)}
    signature = private_key.sign(
        ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(assessment),
    )
    return {
        "assessment": assessment,
        "signer_key_id": "assessor-key-0001",
        "signature_ed25519": base64.b64encode(signature).decode("ascii"),
    }


class AssessmentTrustTests(unittest.TestCase):
    def test_loads_policy_only_from_external_root_pin_and_resolves_scope(self):
        private_key, trust, policy, _ = _fixtures()
        self.assertEqual(policy.policy_id, "assessment-policy-0001")
        self.assertEqual(policy.scopes["scope:repo"].include_paths, ("src",))
        self.assertEqual(policy.scopes["scope:repo"].exclude_paths, ())
        self.assertTrue(policy.scopes["scope:repo"].definition_sha256)
        self.assertTrue(trust.signers["assessor-key-0001"].is_valid_for(ASSESSMENT_ROLE, NOW))

    def test_verifies_signed_assessment_authorization_receipt(self):
        private_key, trust, policy, _ = _fixtures()
        receipt = verify_signed_assessment_authorization(
            _envelope(private_key, policy), policy=policy, trust_config=trust, now_epoch=NOW,
        )
        self.assertEqual(receipt.assessor_id, "assessor-0001")
        self.assertEqual(receipt.signer_key_id, "assessor-key-0001")
        self.assertEqual(receipt.rule_id, RULE_ID)
        self.assertEqual(receipt.scope_id, "scope:repo")
        self.assertEqual(receipt.scope_definition_sha256, policy.scopes["scope:repo"].definition_sha256)
        self.assertTrue(receipt.assessment_sha256)
        self.assertEqual(receipt.policy_sha256, policy.digest)
        self.assertEqual(receipt.claim_id, "claim:demo")

    def test_signed_assessment_cannot_be_replayed_under_re_pinned_same_version_policy(self):
        private_key, _old_trust, old_policy, _ = _fixtures()
        envelope = _envelope(private_key, old_policy)
        _, new_trust, new_policy, _ = _fixtures(scope_paths=["other"])
        self.assertEqual(old_policy.policy_version, new_policy.policy_version)
        self.assertNotEqual(old_policy.digest, new_policy.digest)
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_policy_digest_mismatch"):
            verify_signed_assessment_authorization(
                envelope, policy=new_policy, trust_config=new_trust, now_epoch=NOW,
            )

    def test_rejects_policy_bytes_not_pinned_by_root_configuration(self):
        _, trust, _, _ = _fixtures()
        changed = canonical_trust_json(_policy_body(decision_values=["UNKNOWN"]))
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_policy_not_in_external_trust_configuration"):
            load_assessment_trust_policy(changed, trust_config=trust, now_epoch=NOW)

    def test_rejects_unpinned_graph_rule_registry_digest(self):
        _, trust, _, raw = _fixtures(
            rule_registry_sha256="f" * 64, load_policy=False,
        )
        with self.assertRaisesRegex(
            AssessmentTrustError, "assessment_grant_rule_registry_digest_mismatch",
        ):
            load_assessment_trust_policy(raw, trust_config=trust, now_epoch=NOW)

    def test_rejects_decisions_outside_exact_authority_grant(self):
        private_key, trust, policy, _ = _fixtures()
        for decision in ("REJECTED", "DISPUTED"):
            with self.subTest(decision=decision):
                with self.assertRaisesRegex(AssessmentTrustError, "assessment_decision_not_authorized"):
                    verify_signed_assessment_authorization(
                        _envelope(private_key, policy, decision=decision),
                        policy=policy, trust_config=trust, now_epoch=NOW,
                    )

    def test_rejects_unknown_scope_and_rule_version_outside_grant(self):
        private_key, trust, policy, _ = _fixtures()
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_scope_not_authorized"):
            verify_signed_assessment_authorization(
                _envelope(private_key, policy, scope_id="other-scope-0001"),
                policy=policy, trust_config=trust, now_epoch=NOW,
            )
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_rule_authority_grant_missing"):
            verify_signed_assessment_authorization(
                _envelope(private_key, policy, rule_version="9.9.9"),
                policy=policy, trust_config=trust, now_epoch=NOW,
            )

    def test_rejects_signer_substitution_and_signature_tampering(self):
        private_key, trust, policy, _ = _fixtures()
        envelope = _envelope(private_key, policy)
        envelope["signer_key_id"] = "different-key-0001"
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_signer_does_not_match_assessor"):
            verify_signed_assessment_authorization(
                envelope, policy=policy, trust_config=trust, now_epoch=NOW,
            )
        envelope = _envelope(private_key, policy)
        envelope["signature_ed25519"] = base64.b64encode(b"x" * 64).decode("ascii")
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_signature_verification_failed"):
            verify_signed_assessment_authorization(
                envelope, policy=policy, trust_config=trust, now_epoch=NOW,
            )

    def test_rejects_tampered_assessment_payload(self):
        private_key, trust, policy, _ = _fixtures()
        envelope = _envelope(private_key, policy)
        envelope["assessment"]["decision"] = "UNKNOWN"
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_payload_digest_mismatch"):
            verify_signed_assessment_authorization(
                envelope, policy=policy, trust_config=trust, now_epoch=NOW,
            )

    def test_rejects_revoked_or_expired_signer(self):
        private_key, trust, policy, _ = _fixtures(revoked_at=NOW - 1)
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_signer_not_currently_authorized"):
            verify_signed_assessment_authorization(
                _envelope(private_key, policy), policy=policy, trust_config=trust, now_epoch=NOW,
            )
        private_key, trust, policy, _ = _fixtures(not_after=NOW - 1)
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_signer_not_currently_authorized"):
            verify_signed_assessment_authorization(
                _envelope(private_key, policy), policy=policy, trust_config=trust, now_epoch=NOW,
            )

    def test_rejects_noncanonical_scope_path_sets(self):
        cases = [
            (["src/../tests"], ["src/generated"], "assessment_scope_include_path_invalid"),
            (["src", "src/nested"], ["src/generated"], "assessment_scope_include_paths_overlap"),
            (["src"], ["tests"], "assessment_scope_exclusion_outside_inclusion"),
        ]
        for includes, excludes, code in cases:
            with self.subTest(code=code):
                _, trust, _, raw = _fixtures(
                    scope_paths=includes, exclude_paths=excludes, load_policy=False,
                )
                with self.assertRaisesRegex(AssessmentTrustError, code):
                    load_assessment_trust_policy(raw, trust_config=trust, now_epoch=NOW)

    def test_rejects_signer_without_assessment_role(self):
        _, trust, _, raw = _fixtures(
            signer_roles=["ledger_approver"], load_policy=False,
        )
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_policy_signer_lacks_assessment_role"):
            load_assessment_trust_policy(raw, trust_config=trust, now_epoch=NOW)

    def test_rejects_unknown_assessor_and_authority_substitution(self):
        private_key, trust, policy, _ = _fixtures()
        envelope = _envelope(private_key, policy)
        payload = dict(envelope["assessment"])
        payload["assessor_id"] = "unknown-assessor-0001"
        payload["assessment_sha256"] = canonical_digest({
            key: value for key, value in payload.items() if key != "assessment_sha256"
        })
        envelope["assessment"] = payload
        envelope["signature_ed25519"] = base64.b64encode(private_key.sign(
            ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(payload),
        )).decode("ascii")
        with self.assertRaisesRegex(AssessmentTrustError, "assessment_assessor_or_authority_not_authorized"):
            verify_signed_assessment_authorization(
                envelope, policy=policy, trust_config=trust, now_epoch=NOW,
            )

    def test_verifier_reloads_policy_bytes_instead_of_trusting_mutable_object_fields(self):
        private_key, trust, policy, _ = _fixtures()
        forged = replace(policy, grants={})
        receipt = verify_signed_assessment_authorization(
            _envelope(private_key, policy), policy=forged, trust_config=trust, now_epoch=NOW,
        )
        self.assertEqual(receipt.authority_id, "authority-team-0001")


if __name__ == "__main__":
    unittest.main()
