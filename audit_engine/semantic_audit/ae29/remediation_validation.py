"""M7.5.36 fail-closed approval verification and predicted after-state validation.

This module verifies an externally provisioned HMAC approval policy and
reconstructs a deterministic repair proposal in memory. It never mutates a
checkout and never grants repository-mutation authority.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import hmac
import re
from collections.abc import Mapping, Sequence
from typing import Any

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from .controller import RepositorySnapshot, validate_audit_report

APPROVAL_POLICY_SCHEMA = "ae29/remediation-approval-policy/v1"
APPROVAL_SCHEMA = "ae29/deterministic-repair-approval/v1"
AFTER_STATE_VALIDATION_SCHEMA = "ae29/deterministic-repair-after-state-validation/v1"
APPROVAL_ALGORITHM = "HMAC-SHA256"
MAX_APPROVAL_LIFETIME_SECONDS = 24 * 60 * 60
_HEX = re.compile(r"^[0-9a-f]{64}$")
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$")


class RemediationValidationError(ValueError):
    """An approval, repair proposal, or predicted after-state is invalid."""


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise RemediationValidationError(code)


def _digest(value: Any, label: str) -> str:
    _require(isinstance(value, str) and _HEX.fullmatch(value) is not None,
             label + "_invalid")
    return value


def _id(value: Any, label: str) -> str:
    _require(isinstance(value, str) and _ID.fullmatch(value) is not None,
             label + "_invalid")
    return value


def _seal(body: Mapping[str, Any], field: str) -> dict[str, Any]:
    result = copy.deepcopy(dict(body))
    result.pop(field, None)
    result[field] = sha(canonical(result))
    return result


def _without(record: Mapping[str, Any], field: str) -> dict[str, Any]:
    result = copy.deepcopy(dict(record))
    result.pop(field, None)
    return result


def _require_unapproved_proposal(proposal: Mapping[str, Any]) -> None:
    approval = proposal.get("approval")
    authority = proposal.get("authority")
    _require(isinstance(approval, Mapping)
             and approval.get("status") == "NOT_CONFIGURED",
             "repair_proposal_approval_state_invalid")
    _require(isinstance(authority, Mapping)
             and authority.get("repair_authorized") is False
             and authority.get("repository_mutation_authorized") is False
             and authority.get("commit_or_merge_authorized") is False
             and authority.get("production_approval") is False,
             "repair_proposal_authority_state_invalid")


def _decode_canonical_b64(value: Any) -> bytes:
    _require(isinstance(value, str), "operation_content_not_base64_text")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as exc:
        raise RemediationValidationError("operation_content_invalid_base64") from exc
    _require(base64.b64encode(decoded).decode("ascii") == value,
             "operation_content_noncanonical_base64")
    return decoded


def verify_repair_approval(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any] | None,
    trusted_policy: Mapping[str, Any] | None,
    trusted_keyring: Mapping[str, bytes] | None,
    expected_policy_sha256: str | None,
    now_epoch: int,
    consumed_approval_ids: Sequence[str] = (),
) -> dict[str, Any]:
    """Verify a proposal-bound approval against deployment-pinned trust inputs.

    The policy digest must be pinned by deployment configuration outside the
    proposal and approval envelope. The keyring must likewise be injected from
    a protected secret store. Passing an approval's own key or policy as its
    trust source is not accepted as an implicit trust decision.
    """
    _require(isinstance(repair_proposal, Mapping), "repair_proposal_invalid")
    proposal_body = _without(repair_proposal, "repair_sha256")
    _require(repair_proposal.get("schema_version") == "ae29/deterministic-repair-proposal/v1"
             and repair_proposal.get("status") == "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY"
             and isinstance(repair_proposal.get("repair_sha256"), str)
             and sha(canonical(proposal_body)) == repair_proposal.get("repair_sha256"),
             "repair_proposal_digest_or_status_invalid")
    _require_unapproved_proposal(repair_proposal)
    if not trusted_policy or not trusted_keyring or not expected_policy_sha256:
        return {
            "status": "NOT_CONFIGURED",
            "approval_verified": False,
            "repair_authorized": False,
            "repository_mutation_authorized": False,
            "reason": "deployment_pinned_policy_and_keyring_required",
        }

    expected_policy_sha256 = _digest(expected_policy_sha256, "expected_policy_digest")
    policy = copy.deepcopy(dict(trusted_policy))
    supplied_policy_digest = policy.pop("policy_sha256", None)
    _require(supplied_policy_digest == expected_policy_sha256,
             "trusted_policy_digest_not_pinned")
    _require(sha(canonical(policy)) == supplied_policy_digest,
             "trusted_policy_digest_mismatch")
    _require(policy.get("schema_version") == APPROVAL_POLICY_SCHEMA,
             "trusted_policy_schema_mismatch")
    _require(_id(policy.get("policy_id"), "approval_policy_id"), "policy_invalid")
    _require(isinstance(policy.get("policy_version"), str)
             and bool(policy["policy_version"]), "approval_policy_version_invalid")
    _require(policy.get("algorithm") == APPROVAL_ALGORITHM,
             "approval_algorithm_unsupported")
    max_lifetime = policy.get("max_approval_lifetime_seconds")
    _require(type(max_lifetime) is int and 0 < max_lifetime <= MAX_APPROVAL_LIFETIME_SECONDS,
             "approval_policy_lifetime_invalid")
    _require(type(now_epoch) is int and now_epoch >= 0, "verification_time_invalid")

    signers = policy.get("signers")
    _require(isinstance(signers, list) and 0 < len(signers) <= 64,
             "approval_policy_signers_invalid")
    signer_index: dict[str, Mapping[str, Any]] = {}
    for signer in signers:
        _require(isinstance(signer, Mapping)
                 and set(signer) == {"key_id", "not_before", "not_after", "revoked"},
                 "approval_policy_signer_invalid")
        key_id = _id(signer.get("key_id"), "signer_key_id")
        _require(key_id not in signer_index, "approval_policy_duplicate_signer")
        _require(type(signer.get("not_before")) is int
                 and type(signer.get("not_after")) is int
                 and signer["not_before"] < signer["not_after"],
                 "approval_policy_signer_window_invalid")
        _require(type(signer.get("revoked")) is bool, "approval_policy_revocation_invalid")
        signer_index[key_id] = signer

    _require(isinstance(approval_record, Mapping), "approval_record_missing")
    approval = copy.deepcopy(dict(approval_record))
    required = {
        "schema_version", "approval_id", "repair_sha256", "base_snapshot_sha256",
        "after_snapshot_sha256", "policy_id", "policy_version", "signer_key_id",
        "issued_at", "expires_at", "nonce", "signature_hmac_sha256",
    }
    _require(set(approval) == required, "approval_record_envelope_invalid")
    signature = approval.pop("signature_hmac_sha256")
    _require(approval.get("schema_version") == APPROVAL_SCHEMA,
             "approval_record_schema_mismatch")
    approval_id = _id(approval.get("approval_id"), "approval_id")
    _require(approval_id not in set(consumed_approval_ids),
             "approval_record_already_consumed")
    _require(approval.get("repair_sha256") == repair_proposal.get("repair_sha256"),
             "approval_repair_binding_mismatch")
    _require(approval.get("base_snapshot_sha256") == repair_proposal.get("base_snapshot_sha256"),
             "approval_base_snapshot_binding_mismatch")
    _require(approval.get("after_snapshot_sha256") == repair_proposal.get("after_snapshot_sha256"),
             "approval_after_snapshot_binding_mismatch")
    _require(approval.get("policy_id") == policy["policy_id"]
             and approval.get("policy_version") == policy["policy_version"],
             "approval_policy_binding_mismatch")
    signer_id = _id(approval.get("signer_key_id"), "approval_signer_key_id")
    signer = signer_index.get(signer_id)
    _require(signer is not None, "approval_signer_not_trusted")
    _require(signer["revoked"] is False, "approval_signer_revoked")
    _require(type(approval.get("issued_at")) is int
             and type(approval.get("expires_at")) is int,
             "approval_time_window_invalid")
    issued, expires = approval["issued_at"], approval["expires_at"]
    _require(signer["not_before"] <= issued < expires <= signer["not_after"],
             "approval_outside_signer_validity")
    _require(0 < expires - issued <= max_lifetime,
             "approval_lifetime_exceeded")
    _require(issued <= now_epoch < expires, "approval_expired_or_not_yet_valid")
    nonce = approval.get("nonce")
    _require(isinstance(nonce, str) and len(nonce) >= 16 and len(nonce) <= 256,
             "approval_nonce_invalid")
    _require(isinstance(signature, str) and _HEX.fullmatch(signature) is not None,
             "approval_signature_encoding_invalid")

    secret = trusted_keyring.get(signer_id)
    _require(isinstance(secret, bytes) and len(secret) >= 32,
             "trusted_signer_secret_unavailable_or_weak")
    expected_signature = hmac.new(secret, canonical(approval), hashlib.sha256).hexdigest()
    _require(hmac.compare_digest(signature, expected_signature),
             "approval_signature_invalid")
    return {
        "status": "CRYPTOGRAPHICALLY_VERIFIED",
        "approval_verified": True,
        "approval_id": approval_id,
        "approval_policy_id": policy["policy_id"],
        "approval_policy_version": policy["policy_version"],
        "approval_policy_sha256": supplied_policy_digest,
        "signer_key_id": signer_id,
        "repair_sha256": approval["repair_sha256"],
        "base_snapshot_sha256": approval["base_snapshot_sha256"],
        "after_snapshot_sha256": approval["after_snapshot_sha256"],
        "replay_check": "NOT_PREVIOUSLY_CONSUMED_IN_SUPPLIED_LEDGER",
        "repair_authorized": False,
        "repository_mutation_authorized": False,
        "note": "Verification is not atomic nonce consumption and does not grant mutation authority.",
    }


def validate_predicted_after_state(
    *,
    base_snapshot: RepositorySnapshot,
    repair_proposal: Mapping[str, Any],
    post_repair_audit_report: Mapping[str, Any],
) -> dict[str, Any]:
    """Reconstruct a proposal's after-state and bind an explicit post-repair audit.

    This checks exact byte realization, snapshot identity, audit-report
    structure and explicit closure of every targeted finding. It does not
    authenticate the auditor runtime or prove semantic correctness.
    """
    _require(isinstance(base_snapshot, RepositorySnapshot), "base_snapshot_required")
    _require(isinstance(repair_proposal, Mapping), "repair_proposal_invalid")
    proposal = copy.deepcopy(dict(repair_proposal))
    supplied_digest = proposal.pop("repair_sha256", None)
    _require(isinstance(supplied_digest, str)
             and _HEX.fullmatch(supplied_digest) is not None
             and sha(canonical(proposal)) == supplied_digest,
             "repair_proposal_digest_mismatch")
    _require(proposal.get("schema_version") == "ae29/deterministic-repair-proposal/v1"
             and proposal.get("status") == "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY",
             "repair_proposal_schema_or_status_mismatch")
    _require_unapproved_proposal(proposal)
    _require(proposal.get("base_snapshot_sha256") == base_snapshot.snapshot_sha256,
             "repair_proposal_base_snapshot_stale")
    _digest(proposal.get("after_snapshot_sha256"), "expected_after_snapshot_digest")

    operations = proposal.get("operations")
    _require(isinstance(operations, list) and 0 < len(operations) <= 200,
             "repair_operations_invalid")
    staged = dict(base_snapshot.files)
    seen: set[str] = set()
    for operation in operations:
        _require(isinstance(operation, Mapping)
                 and set(operation) == {
                     "op", "path", "before_sha256", "content_b64",
                     "content_sha256", "after_sha256",
                 }, "repair_operation_envelope_invalid")
        _require(operation["op"] == "write_file", "repair_operation_unsupported")
        path = operation["path"]
        _require(isinstance(path, str) and path in staged and path not in seen,
                 "repair_operation_path_invalid_or_duplicate")
        _require(path.split("/", 1)[0].casefold() not in {
            ".github", "validation", "validation-engine", "decision_memory", ".git"
        }, "repair_operation_protected_path_rejected")
        seen.add(path)
        before_digest = hashlib.sha256(staged[path]).hexdigest()
        _require(operation["before_sha256"] == before_digest,
                 "repair_operation_before_digest_mismatch")
        content = _decode_canonical_b64(operation["content_b64"])
        content_digest = hashlib.sha256(content).hexdigest()
        _require(operation["content_sha256"] == content_digest
                 and operation["after_sha256"] == content_digest,
                 "repair_operation_after_digest_mismatch")
        staged[path] = content

    after_snapshot = RepositorySnapshot(staged)
    _require(after_snapshot.snapshot_sha256 == proposal["after_snapshot_sha256"],
             "predicted_after_snapshot_digest_mismatch")

    try:
        audit = validate_audit_report(after_snapshot, post_repair_audit_report)
    except (KeyError, TypeError, ValueError) as exc:
        raise RemediationValidationError("post_repair_audit_report_invalid:" + str(exc)) from exc

    target_ids = proposal.get("target_finding_ids")
    _require(isinstance(target_ids, list) and target_ids
             and all(isinstance(item, str) for item in target_ids)
             and len(target_ids) == len(set(target_ids)),
             "repair_target_finding_ids_invalid")
    rows = {item["finding_id"]: item for item in audit["findings"]}
    _require(len(rows) == len(audit["findings"]), "post_repair_audit_duplicate_finding")
    for finding_id in target_ids:
        _require(finding_id in rows, "target_finding_missing_explicit_disposition:" + finding_id)
        _require(rows[finding_id]["status"] == "resolved",
                 "target_finding_not_resolved:" + finding_id)

    payload = {
        "schema_version": AFTER_STATE_VALIDATION_SCHEMA,
        "repair_sha256": supplied_digest,
        "base_snapshot_sha256": base_snapshot.snapshot_sha256,
        "after_snapshot_sha256": after_snapshot.snapshot_sha256,
        "post_repair_audit_sha256": audit["audit_sha256"],
        "post_repair_auditor": copy.deepcopy(audit["auditor"]),
        "target_finding_ids": sorted(target_ids),
        "target_findings_explicitly_closed": True,
        "byte_realization_verified": True,
        "post_repair_audit_report_structurally_valid": True,
        "auditor_execution_identity_trusted": False,
        "semantic_postconditions_verified": False,
        "repair_authorized": False,
        "repository_mutation_authorized": False,
    }
    return {
        "validation": _seal(payload, "validation_sha256"),
        "after_snapshot": after_snapshot,
        "authority": {
            "repair_authorized": False,
            "repository_mutation_authorized": False,
            "commit_or_merge_authorized": False,
            "production_approval": False,
        },
    }
