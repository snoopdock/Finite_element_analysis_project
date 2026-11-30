from __future__ import annotations

import base64
from dataclasses import replace
import hashlib

import pytest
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

NOW = 1_800_000_000
REPOSITORY_ID = 1346375418
REPOSITORY = "snoopdock/Finite_element_analysis_project"
RULE_ID = "AE32A-NO-TOOL-LOOP"
RULE_VERSION = "1.0.0"


def _public_bytes(private_key):
    return private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def _policy_body(*, decision_values=None, scope_paths=None):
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
            "decisions": decision_values or [
                "CONFIRMED_WITHIN_DECLARED_SCOPE", "NEEDS_REVIEW", "UNKNOWN",
            ],
            "scope_ids": ["source-scope-0001"],
        }],
        "scopes": [{
            "scope_id": "source-scope-0001",
            "scope_version": "1",
            "repository_id": REPOSITORY_ID,
            "include_paths": scope_paths or ["audit_engine"],
            "exclude_paths": ["audit_engine/generated"],
        }],
    }


def _fixtures(*, revoked_at=None, not_after=1_900_000_000, decision_values=None,
              scope_paths=None, load_policy=True):
    private_key = Ed25519PrivateKey.from_private_bytes(b"k" * 32)
    public_key = _public_bytes(private_key)
    policy_raw = canonical_trust_json(_policy_body(
        decision_values=decision_values, scope_paths=scope_paths,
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
            "roles": [ASSESSMENT_ROLE],
            "not_before": 1_700_000_000,
            "not_after": not_after,
            "revoked_at": revoked_at,
        }],
        "event_roles": {"approval_issued": [ASSESSMENT_ROLE]},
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


def _envelope(private_key, *, decision="CONFIRMED_WITHIN_DECLARED_SCOPE",
              scope_id="source-scope-0001", rule_id=RULE_ID, rule_version=RULE_VERSION):
    payload = {
        "schema": "ae32c/graph-rule-candidate-assessment/v1",
        "decision": decision,
        "candidate_id": "candidate-0001",
        "candidate_set_sha256": "1" * 64,
        "rule_id": rule_id,
        "rule_version": rule_version,
        "assessor_id": "assessor-0001",
        "authority_id": "authority-team-0001",
        "policy_version": "1",
        "scope_id": scope_id,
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


def test_loads_policy_only_from_external_root_pin_and_resolves_canonical_scope():
    private_key, trust, policy, _ = _fixtures()
    assert policy.policy_id == "assessment-policy-0001"
    assert policy.scopes["source-scope-0001"].include_paths == ("audit_engine",)
    assert policy.scopes["source-scope-0001"].exclude_paths == ("audit_engine/generated",)
    assert policy.scopes["source-scope-0001"].definition_sha256
    assert trust.signers["assessor-key-0001"].is_valid_for(ASSESSMENT_ROLE, NOW)


def test_verifies_signed_assessment_and_returns_non_admission_authorization_receipt():
    private_key, trust, policy, _ = _fixtures()
    receipt = verify_signed_assessment_authorization(
        _envelope(private_key), policy=policy, trust_config=trust, now_epoch=NOW,
    )
    assert receipt.assessor_id == "assessor-0001"
    assert receipt.signer_key_id == "assessor-key-0001"
    assert receipt.rule_id == RULE_ID
    assert receipt.scope_id == "source-scope-0001"
    assert receipt.scope_definition_sha256 == policy.scopes["source-scope-0001"].definition_sha256
    assert receipt.assessment_sha256


def test_rejects_policy_bytes_not_pinned_by_external_trust_configuration():
    _, trust, _, _ = _fixtures()
    changed = canonical_trust_json(_policy_body(decision_values=["UNKNOWN"]))
    with pytest.raises(AssessmentTrustError, match="assessment_policy_not_in_external_trust_configuration"):
        load_assessment_trust_policy(changed, trust_config=trust, now_epoch=NOW)


@pytest.mark.parametrize("decision,code", [
    ("REJECTED", "assessment_decision_not_authorized"),
    ("DISPUTED", "assessment_decision_not_authorized"),
])
def test_rejects_decision_outside_exact_authority_grant(decision, code):
    private_key, trust, policy, _ = _fixtures()
    with pytest.raises(AssessmentTrustError, match=code):
        verify_signed_assessment_authorization(
            _envelope(private_key, decision=decision),
            policy=policy, trust_config=trust, now_epoch=NOW,
        )


def test_rejects_unknown_scope_and_rule_version_outside_grant():
    private_key, trust, policy, _ = _fixtures()
    with pytest.raises(AssessmentTrustError, match="assessment_scope_not_authorized"):
        verify_signed_assessment_authorization(
            _envelope(private_key, scope_id="other-scope-0001"),
            policy=policy, trust_config=trust, now_epoch=NOW,
        )
    with pytest.raises(AssessmentTrustError, match="assessment_rule_authority_grant_missing"):
        verify_signed_assessment_authorization(
            _envelope(private_key, rule_version="9.9.9"),
            policy=policy, trust_config=trust, now_epoch=NOW,
        )


def test_rejects_signer_substitution_and_signature_tampering():
    private_key, trust, policy, _ = _fixtures()
    envelope = _envelope(private_key)
    envelope["signer_key_id"] = "different-key-0001"
    with pytest.raises(AssessmentTrustError, match="assessment_signer_does_not_match_assessor"):
        verify_signed_assessment_authorization(
            envelope, policy=policy, trust_config=trust, now_epoch=NOW,
        )
    envelope = _envelope(private_key)
    envelope["signature_ed25519"] = base64.b64encode(b"x" * 64).decode("ascii")
    with pytest.raises(AssessmentTrustError, match="assessment_signature_verification_failed"):
        verify_signed_assessment_authorization(
            envelope, policy=policy, trust_config=trust, now_epoch=NOW,
        )


def test_rejects_tampered_assessment_even_when_signature_is_unchanged():
    private_key, trust, policy, _ = _fixtures()
    envelope = _envelope(private_key)
    envelope["assessment"]["decision"] = "UNKNOWN"
    with pytest.raises(AssessmentTrustError, match="assessment_payload_digest_mismatch"):
        verify_signed_assessment_authorization(
            envelope, policy=policy, trust_config=trust, now_epoch=NOW,
        )


def test_rejects_revoked_or_expired_assessment_signer():
    private_key, trust, policy, _ = _fixtures(revoked_at=NOW - 1)
    with pytest.raises(AssessmentTrustError, match="assessment_signer_not_currently_authorized"):
        verify_signed_assessment_authorization(
            _envelope(private_key), policy=policy, trust_config=trust, now_epoch=NOW,
        )


def test_rejects_scope_path_traversal_overlap_and_outside_exclusion():
    for paths, code in [
        (["audit_engine/../tests"], "assessment_scope_include_path_invalid"),
        (["audit_engine", "audit_engine/semantic_audit"], "assessment_scope_include_paths_overlap"),
    ]:
        _, trust, _, raw = _fixtures(scope_paths=paths, load_policy=False)
        with pytest.raises(AssessmentTrustError, match=code):
            load_assessment_trust_policy(raw, trust_config=trust, now_epoch=NOW)
        with pytest.raises(AssessmentTrustError, match=code):
            load_assessment_trust_policy(raw, trust_config=trust, now_epoch=NOW)


def test_verifier_reloads_policy_bytes_instead_of_trusting_mutable_object_fields():
    private_key, trust, policy, _ = _fixtures()
    forged = replace(policy, grants={})
    receipt = verify_signed_assessment_authorization(
        _envelope(private_key), policy=forged, trust_config=trust, now_epoch=NOW,
    )
    assert receipt.authority_id == "authority-team-0001"
