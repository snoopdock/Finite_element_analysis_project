from __future__ import annotations

import base64
import hashlib

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.decision_ledger.ledger import (
    LedgerIntegrityError, LedgerPolicyError, LedgerSnapshot, build_event, event_bytes,
)
from audit_engine.decision_ledger.role_verification import (
    RoleAwareVerificationError, append_trust_configured_approval_issue_git,
    build_role_aware_ledger_policy, consume_trust_configured_approval_once_git,
    verify_ed25519_repair_approval_with_trust_configuration,
    verify_role_aware_ledger_snapshot,
)
from audit_engine.decision_ledger.trust_config import (
    SCHEMA_VERSION, canonical_trust_json, load_trust_configuration,
)
from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29.remediation_trust import (
    APPROVAL_ED25519_POLICY_SCHEMA, APPROVAL_ED25519_SCHEMA, RemediationTrustError,
)

NOW = 1_795_946_400
RECORDED_AT = "2026-11-29T10:00:00Z"


def public_bytes(private):
    return private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def make_config(*, approval_private, ledger_private, outsider_private=None,
                approval_revoked_at=None, ledger_revoked_at=None,
                ledger_quorum=1, second_ledger_private=None):
    approval_public = public_bytes(approval_private)
    ledger_public = public_bytes(ledger_private)
    approval_signer = {
        "key_id": "approval-key-0001",
        "public_key_ed25519": base64.b64encode(approval_public).decode("ascii"),
        "roles": ["repair_approver"],
        "not_before": NOW - 600,
        "not_after": NOW + 7200,
        "revoked_at": approval_revoked_at,
    }
    ledger_signer = {
        "key_id": "ledger-key-0001",
        "public_key_ed25519": base64.b64encode(ledger_public).decode("ascii"),
        "roles": ["ledger_approver", "runner_attestor"],
        "not_before": NOW - 600,
        "not_after": NOW + 7200,
        "revoked_at": ledger_revoked_at,
    }
    signers = [approval_signer, ledger_signer]
    if second_ledger_private is not None:
        second_public = public_bytes(second_ledger_private)
        signers.append({
            "key_id": "ledger-key-0002",
            "public_key_ed25519": base64.b64encode(second_public).decode("ascii"),
            "roles": ["ledger_approver"],
            "not_before": NOW - 600,
            "not_after": NOW + 7200,
            "revoked_at": None,
        })
    policy_signers = [{
        "key_id": "approval-key-0001",
        "public_key_sha256": hashlib.sha256(approval_public).hexdigest(),
        "not_before": NOW - 600,
        "not_after": NOW + 7200,
        "revoked": False,
    }]
    if outsider_private is not None:
        outsider_public = public_bytes(outsider_private)
        signers.append({
            "key_id": "outsider-key-0001",
            "public_key_ed25519": base64.b64encode(outsider_public).decode("ascii"),
            "roles": ["ledger_approver"],
            "not_before": NOW - 600,
            "not_after": NOW + 7200,
            "revoked_at": None,
        })
        policy_signers.append({
            "key_id": "outsider-key-0001",
            "public_key_sha256": hashlib.sha256(outsider_public).hexdigest(),
            "not_before": NOW - 600,
            "not_after": NOW + 7200,
            "revoked": False,
        })
    policy_body = {
        "schema_version": APPROVAL_ED25519_POLICY_SCHEMA,
        "policy_id": "repair-policy-0001",
        "policy_version": "1",
        "algorithm": "Ed25519",
        "max_approval_lifetime_seconds": 3600,
        "signers": policy_signers,
    }
    policy_digest = sha(canonical(policy_body))
    roles = {
        "repair_approval": ["repair_approver"],
        "approval_issued": ["ledger_approver"],
        "approval_consumed": ["ledger_approver"],
        "approval_revoked": ["ledger_approver"],
        "runner_attestation_accepted": ["runner_attestor"],
        "trust_policy_changed": ["ledger_approver"],
    }
    quorums = {event: (ledger_quorum if event == "approval_issued" else 1)
               for event in roles}
    value = {
        "schema_version": SCHEMA_VERSION,
        "trust_config_id": "root-config-0001",
        "version": "1.0.0",
        "issued_at": "2026-01-01T00:00:00Z",
        "expires_at": "2028-01-01T00:00:00Z",
        "repository": {"id": 1346375418, "full_name": "snoopdock/Finite_element_analysis_project"},
        "workflows": [{
            "workflow_id": 434614366,
            "path": ".github/workflows/m7_5_38_a4_p2_evidence_producer.yml",
            "sha256": "a" * 64,
            "branch": "stage1/section-uuids",
        }],
        "policies": [{
            "policy_id": "repair-policy-0001", "version": "1", "sha256": policy_digest,
        }],
        "signers": signers,
        "event_roles": roles,
        "quorums": quorums,
        "ledger": {
            "repository": "snoopdock/Finite_element_analysis_project",
            "ref": "refs/heads/stage1/section-uuids-ledger",
            "checkpoint_commit_sha": "c" * 40,
            "checkpoint_tip_digest": "d" * 64,
        },
    }
    raw = canonical_trust_json(value)
    config = load_trust_configuration(
        raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW
    )
    return config, {**policy_body, "policy_sha256": policy_digest}, policy_digest


def approval_fixture(private, policy, now=NOW, signer_id="approval-key-0001"):
    proposal = {
        "schema_version": "ae29/deterministic-repair-proposal/v1",
        "status": "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY",
        "base_snapshot_sha256": "1" * 64,
        "after_snapshot_sha256": "2" * 64,
        "approval": {"status": "NOT_CONFIGURED"},
        "authority": {
            "repair_authorized": False,
            "repository_mutation_authorized": False,
            "commit_or_merge_authorized": False,
            "production_approval": False,
        },
    }
    proposal["repair_sha256"] = sha(canonical(proposal))
    body = {
        "schema_version": APPROVAL_ED25519_SCHEMA,
        "approval_id": "approval-real-0001",
        "repair_sha256": proposal["repair_sha256"],
        "base_snapshot_sha256": proposal["base_snapshot_sha256"],
        "after_snapshot_sha256": proposal["after_snapshot_sha256"],
        "policy_id": policy["policy_id"],
        "policy_version": policy["policy_version"],
        "signer_key_id": signer_id,
        "issued_at": now - 60,
        "expires_at": now + 1800,
        "nonce": "nonce-real-approval-000001",
    }
    signed = private.sign(b"AE29-REPAIR-APPROVAL-V1\\0" + canonical(body))
    return proposal, {**body, "signature_ed25519": base64.b64encode(signed).decode("ascii")}


def test_role_aware_ledger_accepts_correct_role_and_quorum():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, _, _ = make_config(approval_private=approval_key, ledger_private=ledger_key)
    policy = build_role_aware_ledger_policy(config, now_epoch=NOW)
    payload = {
        "approval_id": "approval-ledger-0001",
        "nonce": "nonce-ledger-000000001",
        "approval_record_sha256": "a" * 64,
        "repair_sha256": "b" * 64,
        "base_snapshot_sha256": "c" * 64,
        "after_snapshot_sha256": "d" * 64,
        "approval_policy_sha256": "e" * 64,
        "expires_at": NOW + 3600,
    }
    event = build_event(
        event_id="issue-event-0001", event_type="approval_issued",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "ledger-service", "actor_type": "system"},
        payload=payload, previous_record_sha256=None,
        signing_keys={"ledger-key-0001": ledger_key},
    )
    snapshot = LedgerSnapshot("1" * 40, "2" * 40,
                              {"issue-event-0001.json": event_bytes(event)})
    verified = verify_role_aware_ledger_snapshot(
        snapshot, config, now_epoch=NOW, expected_tip_digest=event["record_sha256"]
    )
    assert verified.tip_digest == event["record_sha256"]


def test_role_aware_ledger_rejects_signer_with_wrong_event_role():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, _, _ = make_config(approval_private=approval_key, ledger_private=ledger_key)
    payload = {
        "approval_id": "approval-ledger-0001",
        "nonce": "nonce-ledger-000000001",
        "approval_record_sha256": "a" * 64,
        "repair_sha256": "b" * 64,
        "base_snapshot_sha256": "c" * 64,
        "after_snapshot_sha256": "d" * 64,
        "approval_policy_sha256": "e" * 64,
        "expires_at": NOW + 3600,
    }
    event = build_event(
        event_id="issue-event-0001", event_type="approval_issued",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "approver", "actor_type": "human"},
        payload=payload, previous_record_sha256=None,
        signing_keys={"approval-key-0001": approval_key},
    )
    snapshot = LedgerSnapshot("1" * 40, "2" * 40,
                              {"issue-event-0001.json": event_bytes(event)})
    with pytest.raises(LedgerIntegrityError, match="event_signer_role_not_authorized"):
        verify_role_aware_ledger_snapshot(snapshot, config, now_epoch=NOW)


def test_role_aware_ledger_applies_revocation_at_signature_time():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    event_epoch = NOW - 100
    config, _, _ = make_config(
        approval_private=approval_key, ledger_private=ledger_key,
        ledger_revoked_at=event_epoch + 1,
    )
    payload = {
        "approval_id": "approval-ledger-0001",
        "nonce": "nonce-ledger-000000001",
        "approval_record_sha256": "a" * 64,
        "repair_sha256": "b" * 64,
        "base_snapshot_sha256": "c" * 64,
        "after_snapshot_sha256": "d" * 64,
        "approval_policy_sha256": "e" * 64,
        "expires_at": NOW + 3600,
    }
    from datetime import datetime, timezone
    recorded_at = datetime.fromtimestamp(event_epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    event = build_event(
        event_id="issue-event-0001", event_type="approval_issued",
        recorded_at=recorded_at,
        actor={"actor_id": "ledger-service", "actor_type": "system"},
        payload=payload, previous_record_sha256=None,
        signing_keys={"ledger-key-0001": ledger_key},
    )
    snapshot = LedgerSnapshot("1" * 40, "2" * 40,
                              {"issue-event-0001.json": event_bytes(event)})
    assert verify_role_aware_ledger_snapshot(snapshot, config, now_epoch=NOW).tip_digest == event["record_sha256"]


def test_role_aware_ledger_rejects_event_signed_after_revocation():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, _, _ = make_config(
        approval_private=approval_key, ledger_private=ledger_key,
        ledger_revoked_at=NOW - 1,
    )
    payload = {
        "approval_id": "approval-ledger-0001",
        "nonce": "nonce-ledger-000000001",
        "approval_record_sha256": "a" * 64,
        "repair_sha256": "b" * 64,
        "base_snapshot_sha256": "c" * 64,
        "after_snapshot_sha256": "d" * 64,
        "approval_policy_sha256": "e" * 64,
        "expires_at": NOW + 3600,
    }
    event = build_event(
        event_id="issue-event-0001", event_type="approval_issued",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "ledger-service", "actor_type": "system"},
        payload=payload, previous_record_sha256=None,
        signing_keys={"ledger-key-0001": ledger_key},
    )
    snapshot = LedgerSnapshot("1" * 40, "2" * 40,
                              {"issue-event-0001.json": event_bytes(event)})
    with pytest.raises(LedgerIntegrityError, match="event_signer_revoked_at_signing_time"):
        verify_role_aware_ledger_snapshot(snapshot, config, now_epoch=NOW)


def test_role_aware_ledger_rejects_insufficient_event_quorum():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    second_ledger_key = Ed25519PrivateKey.generate()
    config, _, _ = make_config(
        approval_private=approval_key, ledger_private=ledger_key,
        second_ledger_private=second_ledger_key, ledger_quorum=2,
    )
    payload = {
        "approval_id": "approval-ledger-0001",
        "nonce": "nonce-ledger-000000001",
        "approval_record_sha256": "a" * 64,
        "repair_sha256": "b" * 64,
        "base_snapshot_sha256": "c" * 64,
        "after_snapshot_sha256": "d" * 64,
        "approval_policy_sha256": "e" * 64,
        "expires_at": NOW + 3600,
    }
    event = build_event(
        event_id="issue-event-0001", event_type="approval_issued",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "ledger-service", "actor_type": "system"},
        payload=payload, previous_record_sha256=None,
        signing_keys={"ledger-key-0001": ledger_key},
    )
    snapshot = LedgerSnapshot("1" * 40, "2" * 40,
                              {"issue-event-0001.json": event_bytes(event)})
    with pytest.raises(LedgerIntegrityError, match="event_signature_quorum_not_met"):
        verify_role_aware_ledger_snapshot(snapshot, config, now_epoch=NOW)


def test_role_aware_ledger_accepts_sufficient_distinct_event_signatures():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    second_ledger_key = Ed25519PrivateKey.generate()
    config, _, _ = make_config(
        approval_private=approval_key, ledger_private=ledger_key,
        second_ledger_private=second_ledger_key, ledger_quorum=2,
    )
    payload = {
        "approval_id": "approval-ledger-0002",
        "nonce": "nonce-ledger-000000002",
        "approval_record_sha256": "a" * 64,
        "repair_sha256": "b" * 64,
        "base_snapshot_sha256": "c" * 64,
        "after_snapshot_sha256": "d" * 64,
        "approval_policy_sha256": "e" * 64,
        "expires_at": NOW + 3600,
    }
    event = build_event(
        event_id="issue-event-0002", event_type="approval_issued",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "ledger-service", "actor_type": "system"},
        payload=payload, previous_record_sha256=None,
        signing_keys={
            "ledger-key-0001": ledger_key,
            "ledger-key-0002": second_ledger_key,
        },
    )
    snapshot = LedgerSnapshot("3" * 40, "4" * 40,
                              {"issue-event-0002.json": event_bytes(event)})
    verified = verify_role_aware_ledger_snapshot(snapshot, config, now_epoch=NOW)
    assert len(verified.ordered_events) == 1


def test_runner_attestation_challenge_nonce_is_single_use_in_verified_ledger():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, _, _ = make_config(
        approval_private=approval_key, ledger_private=ledger_key,
    )
    nonce = "a" * 64
    common = {
        "attestation_sha256": "b" * 64,
        "source_revision": "c" * 40,
        "workflow_run_id": "123456789",
        "runner_id": "ephemeral-runner-0001",
        "runner_image_digest": "sha256:" + "d" * 64,
        "challenge_nonce": nonce,
        "workflow_id": 434614366,
        "workflow_path": ".github/workflows/audit.yml",
        "workflow_sha": "e" * 40,
        "workflow_sha256": "f" * 64,
        "run_attempt": 1,
        "job_id": "audit-job-0001",
        "subject_sha256": "1" * 64,
        "measurement_evidence_sha256": "2" * 64,
        "attestor_key_id": "attestor-key-0001",
    }
    first = build_event(
        event_id="runner-attestation-0001",
        event_type="runner_attestation_accepted",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "audit-engine", "actor_type": "system"},
        payload={"attestation_id": "attestation-0001", **common},
        previous_record_sha256=None,
        signing_keys={"ledger-key-0001": ledger_key},
    )
    second = build_event(
        event_id="runner-attestation-0002",
        event_type="runner_attestation_accepted",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "audit-engine", "actor_type": "system"},
        payload={"attestation_id": "attestation-0002", **common},
        previous_record_sha256=first["record_sha256"],
        signing_keys={"ledger-key-0001": ledger_key},
    )
    single_snapshot = LedgerSnapshot("3" * 40, "4" * 40, {
        "runner-attestation-0001.json": event_bytes(first),
    })
    single_verified = verify_role_aware_ledger_snapshot(
        single_snapshot, config, now_epoch=NOW)
    assert len(single_verified.ordered_events) == 1

    snapshot = LedgerSnapshot("5" * 40, "6" * 40, {
        "runner-attestation-0001.json": event_bytes(first),
        "runner-attestation-0002.json": event_bytes(second),
    })
    with pytest.raises(LedgerPolicyError, match="runner_attestation_challenge_reused"):
        verify_role_aware_ledger_snapshot(snapshot, config, now_epoch=NOW)


def test_approval_verifier_uses_external_root_and_policy_pin():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, policy, digest = make_config(
        approval_private=approval_key, ledger_private=ledger_key
    )
    proposal, approval = approval_fixture(approval_key, policy)
    result = verify_ed25519_repair_approval_with_trust_configuration(
        repair_proposal=proposal, approval_record=approval,
        trusted_policy=policy, expected_policy_sha256=digest,
        config=config, now_epoch=NOW,
    )
    assert result["signature_and_role_disposition"] == "SIGNATURE_AND_ROLE_VERIFIED"
    assert result["signer_role_verified"] is True
    assert result["repair_authorized"] is False
    assert result["repository_mutation_authorized"] is False


def test_approval_verifier_rejects_signer_without_approval_role():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    outsider_key = Ed25519PrivateKey.generate()
    config, policy, digest = make_config(
        approval_private=approval_key, ledger_private=ledger_key,
        outsider_private=outsider_key,
    )
    proposal, approval = approval_fixture(outsider_key, policy, signer_id="outsider-key-0001")
    with pytest.raises(RemediationTrustError, match="approval_signer_role_not_authorized"):
        verify_ed25519_repair_approval_with_trust_configuration(
            repair_proposal=proposal, approval_record=approval,
            trusted_policy=policy, expected_policy_sha256=digest,
            config=config, now_epoch=NOW,
        )


def test_approval_verifier_rejects_key_revoked_after_issue_before_use():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, policy, digest = make_config(
        approval_private=approval_key, ledger_private=ledger_key,
        approval_revoked_at=NOW - 30,
    )
    proposal, approval = approval_fixture(approval_key, policy)
    with pytest.raises(RemediationTrustError, match="approval_signer_revoked_or_expired_at_verification"):
        verify_ed25519_repair_approval_with_trust_configuration(
            repair_proposal=proposal, approval_record=approval,
            trusted_policy=policy, expected_policy_sha256=digest,
            config=config, now_epoch=NOW,
        )


def test_approval_verifier_rejects_external_policy_digest_mismatch():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, policy, digest = make_config(
        approval_private=approval_key, ledger_private=ledger_key
    )
    proposal, approval = approval_fixture(approval_key, policy)
    with pytest.raises(RemediationTrustError, match="approval_policy_not_in_external_trust_configuration"):
        verify_ed25519_repair_approval_with_trust_configuration(
            repair_proposal=proposal, approval_record=approval,
            trusted_policy=policy, expected_policy_sha256="f" * 64,
            config=config, now_epoch=NOW,
        )



class MemoryGitStore:
    def __init__(self):
        self.commit = "1" * 40
        self.tree = "2" * 40
        self.records = {}

    def read_snapshot(self):
        return LedgerSnapshot(self.commit, self.tree, dict(self.records))

    def append(self, *, expected_commit_sha, event_path, event_bytes):
        if expected_commit_sha != self.commit or event_path in self.records:
            from audit_engine.decision_ledger.ledger import LedgerConflict
            raise LedgerConflict("non_fast_forward_or_duplicate")
        self.records[event_path] = event_bytes
        digest = hashlib.sha256(event_bytes).hexdigest()
        self.commit = hashlib.sha1((self.commit + event_path + digest).encode()).hexdigest()
        self.tree = hashlib.sha1((self.tree + event_path + digest).encode()).hexdigest()
        return self.commit


def test_external_trust_roots_drive_git_issue_and_one_time_consumption():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, policy, digest = make_config(
        approval_private=approval_key, ledger_private=ledger_key
    )
    proposal, approval = approval_fixture(approval_key, policy)
    store = MemoryGitStore()
    signing_keys = {"ledger-key-0001": ledger_key}

    issue_commit = append_trust_configured_approval_issue_git(
        repair_proposal=proposal,
        approval_record=approval,
        trusted_policy=policy,
        expected_policy_sha256=digest,
        config=config,
        now_epoch=NOW,
        event_id="issue-event-0001",
        recorded_at=RECORDED_AT,
        actor={"actor_id": "approver", "actor_type": "human"},
        signing_keys=signing_keys,
        store=store,
        expected_commit_sha=store.read_snapshot().commit_sha,
    )
    assert issue_commit == store.read_snapshot().commit_sha

    issue_state = verify_role_aware_ledger_snapshot(
        store.read_snapshot(), config, now_epoch=NOW
    )
    result = consume_trust_configured_approval_once_git(
        repair_proposal=proposal,
        approval_record=approval,
        trusted_policy=policy,
        expected_policy_sha256=digest,
        config=config,
        now_epoch=NOW,
        operation_id="operation-0001",
        event_id="consume-event-0001",
        actor={"actor_id": "writer-workflow", "actor_type": "github_workflow"},
        signing_keys=signing_keys,
        store=store,
        expected_tip_digest=issue_state.tip_digest,
    )
    final_state = verify_role_aware_ledger_snapshot(
        store.read_snapshot(), config, now_epoch=NOW
    )
    assert final_state.consumed_approvals == frozenset({"approval-real-0001"})
    assert result["repository_mutation_authorized"] is False
    assert result["commit_or_merge_authorized"] is False


def test_role_aware_policy_rejects_expired_external_trust_configuration():
    approval_key = Ed25519PrivateKey.generate()
    ledger_key = Ed25519PrivateKey.generate()
    config, _, _ = make_config(
        approval_private=approval_key, ledger_private=ledger_key
    )
    with pytest.raises(
        RoleAwareVerificationError,
        match="trust_configuration_expired_or_not_yet_valid",
    ):
        build_role_aware_ledger_policy(config, now_epoch=config.expires_at)
