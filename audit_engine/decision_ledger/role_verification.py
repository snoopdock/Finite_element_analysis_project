"""Role-aware cryptographic verification using externally pinned trust inputs.

This module adapts an already-loaded TrustConfiguration to the existing AE-29
approval verifier and append-only ledger verifier. It never provisions trust,
executes repairs, or authorizes repository writes.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from audit_engine.decision_ledger.ledger import (
    EVENT_TYPES,
    LedgerPolicy,
    LedgerSnapshot,
    TrustedSigner,
    VerifiedLedger,
    verify_snapshot,
)
from audit_engine.semantic_audit.ae29.remediation_trust import (
    RemediationTrustError,
    verify_ed25519_repair_approval,
)
from .trust_config import TrustConfiguration, TrustConfigurationError


class RoleAwareVerificationError(ValueError):
    """Trust configuration cannot safely authorize the requested verification."""


def build_role_aware_ledger_policy(
    config: TrustConfiguration, *, now_epoch: int
) -> LedgerPolicy:
    """Build a current role-aware policy; every ledger event type must be covered."""
    if not isinstance(config, TrustConfiguration):
        raise RoleAwareVerificationError("pinned_trust_configuration_required")
    if (type(now_epoch) is not int
            or not config.issued_at <= now_epoch < config.expires_at):
        raise RoleAwareVerificationError("trust_configuration_expired_or_not_yet_valid")
    missing = EVENT_TYPES.difference(config.event_roles)
    extra = set(config.event_roles).difference(EVENT_TYPES | {"repair_approval"})
    if missing or extra:
        raise RoleAwareVerificationError("ledger_event_role_coverage_incomplete")
    missing_quorums = EVENT_TYPES.difference(config.quorums)
    if missing_quorums or set(config.quorums) != set(config.event_roles):
        raise RoleAwareVerificationError("ledger_event_quorum_coverage_incomplete")

    signers = {
        key_id: TrustedSigner(
            key_id=key.key_id,
            public_key=key.public_key,
            not_before=key.not_before,
            not_after=key.not_after,
            revoked=False,
            roles=key.roles,
            revoked_at=key.revoked_at,
        )
        for key_id, key in config.signers.items()
    }
    roles = {event: config.event_roles[event] for event in EVENT_TYPES}
    quorums = {event: config.quorums[event] for event in EVENT_TYPES}
    try:
        return LedgerPolicy(
            trusted_signers=signers,
            minimum_signatures=1,
            event_roles=roles,
            event_quorums=quorums,
        )
    except ValueError as exc:
        raise RoleAwareVerificationError("role_aware_ledger_policy_invalid") from exc


def verify_role_aware_ledger_snapshot(
    snapshot: LedgerSnapshot,
    config: TrustConfiguration,
    *,
    now_epoch: int,
    expected_tip_digest: str | None = None,
) -> VerifiedLedger:
    """Verify ledger signatures with event-specific roles, quorums and revocation.

    The expected tip is deliberately an explicit argument. This function does
    not silently treat the trust document's historical checkpoint as the
    current tip; checkpoint ancestry and freshness are a separate verification.
    """
    policy = build_role_aware_ledger_policy(config, now_epoch=now_epoch)
    return verify_snapshot(snapshot, policy, expected_tip_digest=expected_tip_digest)


def append_trust_configured_approval_issue_git(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any],
    expected_policy_sha256: str,
    config: TrustConfiguration,
    now_epoch: int,
    event_id: str,
    recorded_at: str,
    actor: Mapping[str, str],
    signing_keys: Mapping[str, Any],
    store: Any,
    expected_commit_sha: str,
) -> str:
    """Append an approval issue after verifying it against external trust roots."""
    verified = verify_ed25519_repair_approval_with_trust_configuration(
        repair_proposal=repair_proposal,
        approval_record=approval_record,
        trusted_policy=trusted_policy,
        expected_policy_sha256=expected_policy_sha256,
        config=config,
        now_epoch=now_epoch,
    )
    from audit_engine.semantic_audit.ae29.git_approval import (
        append_verified_approval_issue_git,
    )
    signer_id = verified["signer_key_id"]
    return append_verified_approval_issue_git(
        repair_proposal=repair_proposal,
        approval_record=approval_record,
        trusted_policy=trusted_policy,
        expected_policy_sha256=expected_policy_sha256,
        trusted_public_keys={signer_id: config.signers[signer_id].public_key},
        now_epoch=now_epoch,
        event_id=event_id,
        recorded_at=recorded_at,
        actor=actor,
        signing_keys=signing_keys,
        store=store,
        ledger_policy=build_role_aware_ledger_policy(config, now_epoch=now_epoch),
        expected_commit_sha=expected_commit_sha,
    )


def consume_trust_configured_approval_once_git(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any],
    expected_policy_sha256: str,
    config: TrustConfiguration,
    now_epoch: int,
    operation_id: str,
    event_id: str,
    actor: Mapping[str, str],
    signing_keys: Mapping[str, Any],
    store: Any,
    expected_tip_digest: str | None = None,
) -> dict[str, Any]:
    """Consume an approval only after external-root and signer-role verification."""
    verified = verify_ed25519_repair_approval_with_trust_configuration(
        repair_proposal=repair_proposal,
        approval_record=approval_record,
        trusted_policy=trusted_policy,
        expected_policy_sha256=expected_policy_sha256,
        config=config,
        now_epoch=now_epoch,
    )
    from audit_engine.semantic_audit.ae29.git_approval import (
        consume_ed25519_repair_approval_once_git,
    )
    signer_id = verified["signer_key_id"]
    return consume_ed25519_repair_approval_once_git(
        repair_proposal=repair_proposal,
        approval_record=approval_record,
        trusted_policy=trusted_policy,
        expected_policy_sha256=expected_policy_sha256,
        trusted_public_keys={signer_id: config.signers[signer_id].public_key},
        now_epoch=now_epoch,
        operation_id=operation_id,
        event_id=event_id,
        actor=actor,
        signing_keys=signing_keys,
        store=store,
        ledger_policy=build_role_aware_ledger_policy(config, now_epoch=now_epoch),
        expected_tip_digest=expected_tip_digest,
    )


def verify_ed25519_repair_approval_with_trust_configuration(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any],
    expected_policy_sha256: str,
    config: TrustConfiguration,
    now_epoch: int,
) -> dict[str, Any]:
    """Verify one AE-29 approval using only externally pinned signer material.

    The current AE-29 approval envelope contains one signer ID and one
    signature. Therefore its configured quorum must be exactly one. Multi-
    signer approval envelopes require a separately versioned AE-29 schema.
    """
    if not isinstance(config, TrustConfiguration):
        raise RoleAwareVerificationError("pinned_trust_configuration_required")
    if type(now_epoch) is not int or now_epoch < 0:
        raise RemediationTrustError("verification_time_invalid")
    if not config.issued_at <= now_epoch < config.expires_at:
        raise RoleAwareVerificationError("trust_configuration_expired_or_not_yet_valid")
    if not isinstance(approval_record, Mapping):
        raise RemediationTrustError("approval_record_envelope_invalid")
    if config.quorums.get("repair_approval") != 1:
        raise RoleAwareVerificationError("multi_signer_approval_envelope_not_supported")
    if "repair_approval" not in config.event_roles:
        raise RoleAwareVerificationError("repair_approval_role_policy_missing")

    signer_id = approval_record.get("signer_key_id")
    issued_at = approval_record.get("issued_at")
    expires_at = approval_record.get("expires_at")
    if not isinstance(signer_id, str) or type(issued_at) is not int or type(expires_at) is not int:
        raise RemediationTrustError("approval_signer_or_time_invalid")
    key = config.signers.get(signer_id)
    if key is None:
        raise RemediationTrustError("approval_signer_not_trusted")
    required_roles = config.event_roles["repair_approval"]
    eligible_roles = key.roles.intersection(required_roles)
    if not eligible_roles:
        raise RemediationTrustError("approval_signer_role_not_authorized")
    signer_role = sorted(eligible_roles)[0]
    if not key.is_valid_for(signer_role, issued_at):
        raise RemediationTrustError("approval_signer_invalid_at_issuance")
    if not key.is_valid_for(signer_role, now_epoch):
        raise RemediationTrustError("approval_signer_revoked_or_expired_at_verification")
    if not issued_at < expires_at <= key.not_after:
        raise RemediationTrustError("approval_signer_validity_window_invalid")

    policy_id = trusted_policy.get("policy_id") if isinstance(trusted_policy, Mapping) else None
    policy_version = trusted_policy.get("policy_version") if isinstance(trusted_policy, Mapping) else None
    pinned_policy = config.policies.get(policy_id) if isinstance(policy_id, str) else None
    if (pinned_policy is None or pinned_policy["version"] != policy_version
            or pinned_policy["sha256"] != expected_policy_sha256):
        raise RemediationTrustError("approval_policy_not_in_external_trust_configuration")

    policy_signers = trusted_policy.get("signers")
    matches = [
        item for item in policy_signers
        if isinstance(item, Mapping) and item.get("key_id") == signer_id
    ] if isinstance(policy_signers, list) else []
    if len(matches) != 1:
        raise RemediationTrustError("approval_policy_signer_not_unique")
    policy_signer = matches[0]
    import hashlib
    if (policy_signer.get("public_key_sha256") != hashlib.sha256(key.public_key).hexdigest()
            or policy_signer.get("not_before") != key.not_before
            or policy_signer.get("not_after") != key.not_after
            or policy_signer.get("revoked") is not False):
        raise RemediationTrustError("approval_policy_signer_differs_from_external_root")

    verified = verify_ed25519_repair_approval(
        repair_proposal=repair_proposal,
        approval_record=approval_record,
        trusted_policy=trusted_policy,
        expected_policy_sha256=expected_policy_sha256,
        trusted_public_keys={signer_id: key.public_key},
        now_epoch=now_epoch,
    )
    if (verified.get("approval_policy_id") != policy_id
            or verified.get("approval_policy_version") != policy_version
            or verified.get("approval_policy_sha256") != expected_policy_sha256
            or verified.get("signer_key_id") != signer_id):
        raise RemediationTrustError("approval_verification_binding_mismatch")
    result = dict(verified)
    result.update({
        "trust_configuration_id": config.trust_config_id,
        "trust_configuration_version": config.version,
        "trust_configuration_sha256": config.digest,
        "signer_role_verified": True,
        "signature_and_role_disposition": "SIGNATURE_AND_ROLE_VERIFIED",
        "repair_authorized": False,
        "repository_mutation_authorized": False,
    })
    return result
