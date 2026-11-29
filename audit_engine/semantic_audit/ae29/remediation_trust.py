"""M7.5.37 trusted execution attestation and atomic approval consumption.

Trust inputs are supplied by deployment configuration. This module does not
provision keys, discover secrets, execute repairs, or mutate a repository.
"""
from __future__ import annotations

import base64
import copy
import hashlib
import os
from pathlib import Path
import re
import sqlite3
import stat
from collections.abc import Mapping
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from .remediation_validation import (
    RemediationValidationError,
    verify_repair_approval,
)

APPROVAL_ED25519_POLICY_SCHEMA = "ae29/remediation-ed25519-approval-policy/v1"
APPROVAL_ED25519_SCHEMA = "ae29/deterministic-repair-ed25519-approval/v1"
RUNNER_POLICY_SCHEMA = "ae29/validation-runner-policy/v1"
RUNNER_ATTESTATION_SCHEMA = "ae29/validation-runner-attestation/v1"
APPROVAL_CONSUMPTION_SCHEMA = "ae29/approval-consumption-receipt/v1"
LEDGER_SCHEMA_VERSION = "ae29-approval-ledger-v1"
MAX_ATTESTATION_LIFETIME_SECONDS = 24 * 60 * 60
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_GIT_SHA = re.compile(r"^[0-9a-f]{40}$")
_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$")


class RemediationTrustError(ValueError):
    """A trusted runner attestation or approval-consumption operation failed."""


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise RemediationTrustError(code)


def _decode_b64(value: Any, expected_size: int, code: str) -> bytes:
    _require(isinstance(value, str), code)
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as exc:
        raise RemediationTrustError(code) from exc
    _require(len(raw) == expected_size and base64.b64encode(raw).decode("ascii") == value, code)
    return raw


def _digest(value: Any, label: str) -> str:
    _require(isinstance(value, str) and _HEX64.fullmatch(value) is not None,
             label + "_invalid")
    return value


def _policy_body(policy: Mapping[str, Any], expected_digest: str, schema: str) -> dict[str, Any]:
    _require(isinstance(policy, Mapping), "trusted_policy_invalid")
    body = copy.deepcopy(dict(policy))
    supplied = body.pop("policy_sha256", None)
    _require(isinstance(expected_digest, str) and _HEX64.fullmatch(expected_digest) is not None,
             "trusted_policy_digest_pin_missing")
    _require(supplied == expected_digest, "trusted_policy_digest_not_pinned")
    _require(sha(canonical(body)) == supplied, "trusted_policy_digest_mismatch")
    _require(body.get("schema_version") == schema, "trusted_policy_schema_mismatch")
    _require(isinstance(body.get("policy_id"), str)
             and _SAFE_ID.fullmatch(body["policy_id"]) is not None,
             "trusted_policy_id_invalid")
    _require(isinstance(body.get("policy_version"), str) and body["policy_version"],
             "trusted_policy_version_invalid")
    return body


def verify_validation_runner_attestation(
    *,
    validation_result: Mapping[str, Any],
    attestation: Mapping[str, Any],
    trusted_policy: Mapping[str, Any] | None,
    expected_policy_sha256: str | None,
    trusted_public_keys: Mapping[str, bytes] | None,
    expected_source_revision: str,
    expected_workflow_run_id: str,
    expected_runner_image_digest: str,
    expected_test_evidence_sha256: str,
    expected_rule_registry_sha256: str,
    now_epoch: int,
) -> dict[str, Any]:
    """Verify a signed runner claim against pinned policy and run metadata."""
    _require(isinstance(validation_result, Mapping), "after_state_validation_result_required")
    validation = validation_result.get("validation")
    _require(isinstance(validation, Mapping), "after_state_validation_receipt_missing")
    _require(validation.get("byte_realization_verified") is True
             and validation.get("post_repair_audit_report_structurally_valid") is True
             and validation.get("target_findings_explicitly_closed") is True,
             "after_state_validation_receipt_not_acceptable")
    _require(validation.get("auditor_execution_identity_trusted") is False,
             "unexpected_prior_auditor_trust_claim")
    authority = validation_result.get("authority")
    _require(isinstance(authority, Mapping)
             and authority.get("repository_mutation_authorized") is False,
             "after_state_validation_authority_invalid")

    _require(isinstance(trusted_policy, Mapping) and isinstance(trusted_public_keys, Mapping)
             and expected_policy_sha256, "runner_trust_not_configured")
    policy = _policy_body(trusted_policy, expected_policy_sha256, RUNNER_POLICY_SCHEMA)
    _require(policy.get("algorithm") == "Ed25519", "runner_policy_algorithm_unsupported")
    max_lifetime = policy.get("max_attestation_lifetime_seconds")
    _require(type(max_lifetime) is int and 0 < max_lifetime <= MAX_ATTESTATION_LIFETIME_SECONDS,
             "runner_policy_lifetime_invalid")
    _require(type(now_epoch) is int and now_epoch >= 0, "verification_time_invalid")

    required = {
        "schema_version", "attestation_id", "signer_key_id", "runner_id",
        "issued_at", "expires_at", "source_revision", "workflow_run_id",
        "runner_image_digest", "repair_sha256", "base_snapshot_sha256",
        "after_snapshot_sha256", "post_repair_audit_sha256", "validation_sha256",
        "test_evidence_sha256", "rule_registry_sha256", "tests_status",
        "audit_status", "coverage_status", "semantic_postconditions_status",
        "signature_ed25519",
    }
    _require(isinstance(attestation, Mapping) and set(attestation) == required,
             "runner_attestation_envelope_invalid")
    body = copy.deepcopy(dict(attestation))
    signature = _decode_b64(body.pop("signature_ed25519"), 64,
                            "runner_attestation_signature_encoding_invalid")
    _require(body.get("schema_version") == RUNNER_ATTESTATION_SCHEMA,
             "runner_attestation_schema_mismatch")
    for field in ("attestation_id", "signer_key_id", "runner_id"):
        _require(isinstance(body.get(field), str) and _SAFE_ID.fullmatch(body[field]) is not None,
                 "runner_attestation_" + field + "_invalid")
    _require(type(body.get("issued_at")) is int and type(body.get("expires_at")) is int,
             "runner_attestation_time_invalid")
    issued, expires = body["issued_at"], body["expires_at"]
    _require(0 < expires - issued <= max_lifetime and issued <= now_epoch < expires,
             "runner_attestation_expired_or_invalid_window")
    _require(isinstance(body.get("source_revision"), str)
             and _GIT_SHA.fullmatch(body["source_revision"]) is not None,
             "runner_attestation_source_revision_invalid")
    _require(isinstance(body.get("workflow_run_id"), str)
             and body["workflow_run_id"].isdigit() and len(body["workflow_run_id"]) <= 24,
             "runner_attestation_workflow_run_id_invalid")
    _require(isinstance(body.get("runner_image_digest"), str)
             and re.fullmatch(r"sha256:[0-9a-f]{64}", body["runner_image_digest"]) is not None,
             "runner_attestation_image_digest_invalid")
    _require(isinstance(expected_source_revision, str)
             and body["source_revision"] == expected_source_revision
             and _GIT_SHA.fullmatch(expected_source_revision) is not None,
             "runner_attestation_source_revision_binding_mismatch")
    _require(isinstance(expected_workflow_run_id, str)
             and body["workflow_run_id"] == expected_workflow_run_id
             and expected_workflow_run_id.isdigit(),
             "runner_attestation_workflow_run_binding_mismatch")
    _require(body["runner_image_digest"] == expected_runner_image_digest,
             "runner_attestation_image_binding_mismatch")
    _require(body["test_evidence_sha256"] == expected_test_evidence_sha256
             and body["rule_registry_sha256"] == expected_rule_registry_sha256,
             "runner_attestation_test_or_rule_evidence_binding_mismatch")
    for field in (
        "repair_sha256", "base_snapshot_sha256", "after_snapshot_sha256",
        "post_repair_audit_sha256", "validation_sha256", "test_evidence_sha256",
        "rule_registry_sha256",
    ):
        _digest(body.get(field), "runner_attestation_" + field)

    _require(body["repair_sha256"] == validation.get("repair_sha256")
             and body["base_snapshot_sha256"] == validation.get("base_snapshot_sha256")
             and body["after_snapshot_sha256"] == validation.get("after_snapshot_sha256")
             and body["post_repair_audit_sha256"] == validation.get("post_repair_audit_sha256")
             and body["validation_sha256"] == validation.get("validation_sha256"),
             "runner_attestation_after_state_binding_mismatch")
    _require(body["tests_status"] == "passed"
             and body["audit_status"] == "passed"
             and body["coverage_status"] == "COMPLETE_WITH_DECLARED_EXCLUSIONS"
             and body["semantic_postconditions_status"] == "passed",
             "runner_attestation_execution_not_successful")

    signers = policy.get("signers")
    _require(isinstance(signers, list) and 0 < len(signers) <= 64,
             "runner_policy_signers_invalid")
    matches = [item for item in signers if isinstance(item, Mapping)
               and item.get("key_id") == body["signer_key_id"]]
    _require(len(matches) == 1, "runner_signer_not_allowlisted")
    signer = matches[0]
    _require(set(signer) == {"key_id", "runner_id", "public_key_sha256", "not_before", "not_after", "revoked"},
             "runner_policy_signer_invalid")
    _require(signer.get("runner_id") == body["runner_id"],
             "runner_identity_not_allowlisted")
    _require(type(signer.get("not_before")) is int and type(signer.get("not_after")) is int
             and signer["not_before"] <= issued < expires <= signer["not_after"],
             "runner_signer_validity_window_invalid")
    _require(signer.get("revoked") is False, "runner_signer_revoked")
    public_key = trusted_public_keys.get(body["signer_key_id"])
    _require(isinstance(public_key, bytes) and len(public_key) == 32,
             "trusted_runner_public_key_missing")
    _require(signer.get("public_key_sha256") == hashlib.sha256(public_key).hexdigest(),
             "trusted_runner_public_key_fingerprint_mismatch")
    try:
        Ed25519PublicKey.from_public_bytes(public_key).verify(
            signature, b"AE29-RUNNER-ATTESTATION-V1\\0" + canonical(body)
        )
    except (InvalidSignature, ValueError) as exc:
        raise RemediationTrustError("runner_attestation_signature_invalid") from exc

    payload = {
        "schema_version": "ae29/verified-runner-attestation/v1",
        "attestation_id": body["attestation_id"],
        "runner_id": body["runner_id"],
        "signer_key_id": body["signer_key_id"],
        "runner_policy_id": policy["policy_id"],
        "runner_policy_version": policy["policy_version"],
        "runner_policy_sha256": expected_policy_sha256,
        "source_revision": body["source_revision"],
        "workflow_run_id": body["workflow_run_id"],
        "runner_image_digest": body["runner_image_digest"],
        "repair_sha256": body["repair_sha256"],
        "base_snapshot_sha256": body["base_snapshot_sha256"],
        "after_snapshot_sha256": body["after_snapshot_sha256"],
        "post_repair_audit_sha256": body["post_repair_audit_sha256"],
        "validation_sha256": body["validation_sha256"],
        "test_evidence_sha256": body["test_evidence_sha256"],
        "rule_registry_sha256": body["rule_registry_sha256"],
        "tests_status": body["tests_status"],
        "audit_status": body["audit_status"],
        "coverage_status": body["coverage_status"],
        "semantic_postconditions_status": body["semantic_postconditions_status"],
        "signature_verified": True,
        "runner_execution_identity_trusted": True,
        "runner_attested_semantic_postconditions_passed": True,
        "semantic_correctness_proven": False,
        "repository_mutation_authorized": False,
    }
    payload["receipt_sha256"] = sha(canonical(payload))
    return payload


def _prepare_ledger(path: str | os.PathLike[str]) -> Path:
    db_path = Path(path)
    _require(db_path.is_absolute(), "approval_ledger_path_must_be_absolute")
    _require(db_path.parent.is_dir(), "approval_ledger_parent_missing")
    if not db_path.exists() and not db_path.is_symlink():
        flags = os.O_CREAT | os.O_EXCL | os.O_RDWR
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        try:
            fd = os.open(db_path, flags, 0o600)
        except FileExistsError:
            # A concurrent consumer created the database after our existence check.
            # Revalidate the winning file below rather than failing the operation.
            pass
        else:
            os.close(fd)
    _require(not db_path.is_symlink() and db_path.is_file(),
             "approval_ledger_must_be_regular_file")
    mode = stat.S_IMODE(db_path.stat().st_mode)
    _require(mode & 0o077 == 0, "approval_ledger_permissions_too_open")
    return db_path


def verify_ed25519_repair_approval(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any] | None,
    expected_policy_sha256: str | None,
    trusted_public_keys: Mapping[str, bytes] | None,
    now_epoch: int,
) -> dict[str, Any]:
    """Verify an asymmetric, proposal-bound approval using a pinned policy."""
    from .remediation_validation import _require_unapproved_proposal

    _require(isinstance(repair_proposal, Mapping), "repair_proposal_invalid")
    body_proposal = copy.deepcopy(dict(repair_proposal))
    proposal_digest = body_proposal.pop("repair_sha256", None)
    _require(repair_proposal.get("schema_version") == "ae29/deterministic-repair-proposal/v1"
             and repair_proposal.get("status") == "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY"
             and isinstance(proposal_digest, str)
             and sha(canonical(body_proposal)) == proposal_digest,
             "repair_proposal_digest_or_status_invalid")
    _require_unapproved_proposal(repair_proposal)
    _require(isinstance(trusted_policy, Mapping) and isinstance(trusted_public_keys, Mapping)
             and expected_policy_sha256, "approval_trust_not_configured")
    policy = _policy_body(
        trusted_policy, expected_policy_sha256, APPROVAL_ED25519_POLICY_SCHEMA
    )
    _require(policy.get("algorithm") == "Ed25519", "approval_policy_algorithm_unsupported")
    max_lifetime = policy.get("max_approval_lifetime_seconds")
    _require(type(max_lifetime) is int and 0 < max_lifetime <= MAX_ATTESTATION_LIFETIME_SECONDS,
             "approval_policy_lifetime_invalid")
    _require(type(now_epoch) is int and now_epoch >= 0, "verification_time_invalid")

    required = {
        "schema_version", "approval_id", "repair_sha256", "base_snapshot_sha256",
        "after_snapshot_sha256", "policy_id", "policy_version", "signer_key_id",
        "issued_at", "expires_at", "nonce", "signature_ed25519",
    }
    _require(isinstance(approval_record, Mapping) and set(approval_record) == required,
             "approval_record_envelope_invalid")
    approval = copy.deepcopy(dict(approval_record))
    signature = _decode_b64(approval.pop("signature_ed25519"), 64,
                            "approval_signature_encoding_invalid")
    _require(approval.get("schema_version") == APPROVAL_ED25519_SCHEMA,
             "approval_record_schema_mismatch")
    _require(isinstance(approval.get("approval_id"), str)
             and _SAFE_ID.fullmatch(approval["approval_id"]) is not None,
             "approval_id_invalid")
    _require(approval.get("repair_sha256") == repair_proposal.get("repair_sha256")
             and approval.get("base_snapshot_sha256") == repair_proposal.get("base_snapshot_sha256")
             and approval.get("after_snapshot_sha256") == repair_proposal.get("after_snapshot_sha256"),
             "approval_repair_or_snapshot_binding_mismatch")
    _require(approval.get("policy_id") == policy["policy_id"]
             and approval.get("policy_version") == policy["policy_version"],
             "approval_policy_binding_mismatch")
    signer_id = approval.get("signer_key_id")
    _require(isinstance(signer_id, str) and _SAFE_ID.fullmatch(signer_id) is not None,
             "approval_signer_key_id_invalid")
    _require(type(approval.get("issued_at")) is int and type(approval.get("expires_at")) is int,
             "approval_time_window_invalid")
    issued, expires = approval["issued_at"], approval["expires_at"]
    _require(0 < expires - issued <= max_lifetime and issued <= now_epoch < expires,
             "approval_expired_or_invalid_window")
    nonce = approval.get("nonce")
    _require(isinstance(nonce, str) and 16 <= len(nonce) <= 256,
             "approval_nonce_invalid")

    signers = policy.get("signers")
    _require(isinstance(signers, list) and 0 < len(signers) <= 64,
             "approval_policy_signers_invalid")
    matches = [item for item in signers if isinstance(item, Mapping)
               and item.get("key_id") == signer_id]
    _require(len(matches) == 1, "approval_signer_not_trusted")
    signer = matches[0]
    _require(set(signer) == {"key_id", "public_key_sha256", "not_before", "not_after", "revoked"},
             "approval_policy_signer_invalid")
    _require(type(signer.get("not_before")) is int and type(signer.get("not_after")) is int
             and signer["not_before"] <= issued < expires <= signer["not_after"],
             "approval_signer_validity_window_invalid")
    _require(signer.get("revoked") is False, "approval_signer_revoked")
    public_key = trusted_public_keys.get(signer_id)
    _require(isinstance(public_key, bytes) and len(public_key) == 32,
             "trusted_approval_public_key_missing")
    _require(signer.get("public_key_sha256") == hashlib.sha256(public_key).hexdigest(),
             "trusted_approval_public_key_fingerprint_mismatch")
    try:
        Ed25519PublicKey.from_public_bytes(public_key).verify(
            signature, b"AE29-REPAIR-APPROVAL-V1\\0" + canonical(approval)
        )
    except (InvalidSignature, ValueError) as exc:
        raise RemediationTrustError("approval_signature_invalid") from exc
    return {
        "status": "CRYPTOGRAPHICALLY_VERIFIED",
        "approval_verified": True,
        "approval_id": approval["approval_id"],
        "nonce": nonce,
        "expires_at": expires,
        "approval_record_sha256": sha(canonical(dict(approval_record))),
        "repair_sha256": approval["repair_sha256"],
        "base_snapshot_sha256": approval["base_snapshot_sha256"],
        "after_snapshot_sha256": approval["after_snapshot_sha256"],
        "approval_policy_id": policy["policy_id"],
        "approval_policy_version": policy["policy_version"],
        "approval_policy_sha256": expected_policy_sha256,
        "signer_key_id": signer_id,
        "repair_authorized": False,
        "repository_mutation_authorized": False,
    }


def _consume_verified_approval(
    *, verified: Mapping[str, Any], approval_id: str, nonce: str,
    approval_record_sha256: str, now_epoch: int,
    ledger_path: str | os.PathLike[str],
) -> dict[str, Any]:
    _require(verified.get("approval_verified") is True,
             "approval_not_cryptographically_verified")
    db_path = _prepare_ledger(ledger_path)
    receipt_body = {
        "schema_version": APPROVAL_CONSUMPTION_SCHEMA,
        "approval_id": approval_id,
        "approval_record_sha256": approval_record_sha256,
        "repair_sha256": verified["repair_sha256"],
        "base_snapshot_sha256": verified["base_snapshot_sha256"],
        "after_snapshot_sha256": verified["after_snapshot_sha256"],
        "approval_policy_sha256": verified["approval_policy_sha256"],
        "consumed_at": now_epoch,
        "ledger_schema_version": LEDGER_SCHEMA_VERSION,
        "repository_mutation_authorized": False,
    }
    try:
        with sqlite3.connect(str(db_path), timeout=10, isolation_level=None) as connection:
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS ledger_metadata (
                    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                    schema_version TEXT NOT NULL
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS approval_consumptions (
                    approval_id TEXT PRIMARY KEY,
                    nonce TEXT NOT NULL UNIQUE,
                    approval_record_sha256 TEXT NOT NULL,
                    repair_sha256 TEXT NOT NULL,
                    base_snapshot_sha256 TEXT NOT NULL,
                    after_snapshot_sha256 TEXT NOT NULL,
                    approval_policy_sha256 TEXT NOT NULL,
                    consumed_at INTEGER NOT NULL,
                    receipt_sha256 TEXT NOT NULL
                )
            """)
            connection.execute("BEGIN IMMEDIATE")
            connection.execute(
                "INSERT OR IGNORE INTO ledger_metadata (singleton, schema_version) VALUES (1, ?)",
                (LEDGER_SCHEMA_VERSION,),
            )
            row = connection.execute(
                "SELECT schema_version FROM ledger_metadata WHERE singleton = 1"
            ).fetchone()
            _require(row is not None and row[0] == LEDGER_SCHEMA_VERSION,
                     "approval_ledger_schema_version_mismatch")
            connection.execute(
                """INSERT INTO approval_consumptions (
                    approval_id, nonce, approval_record_sha256, repair_sha256,
                    base_snapshot_sha256, after_snapshot_sha256,
                    approval_policy_sha256, consumed_at, receipt_sha256
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    approval_id, nonce, receipt_body["approval_record_sha256"],
                    receipt_body["repair_sha256"], receipt_body["base_snapshot_sha256"],
                    receipt_body["after_snapshot_sha256"], receipt_body["approval_policy_sha256"],
                    now_epoch, sha(canonical(receipt_body)),
                ),
            )
            connection.execute("COMMIT")
    except sqlite3.IntegrityError as exc:
        raise RemediationTrustError("approval_id_or_nonce_already_consumed") from exc
    except sqlite3.Error as exc:
        raise RemediationTrustError("approval_ledger_transaction_failed") from exc

    receipt = copy.deepcopy(receipt_body)
    receipt["receipt_sha256"] = sha(canonical(receipt))
    return {
        "consumption_receipt": receipt,
        "approval_verification": copy.deepcopy(dict(verified)),
        "repair_authorized": False,
        "repository_mutation_authorized": False,
        "commit_or_merge_authorized": False,
    }


def consume_repair_approval_once(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any] | None,
    trusted_keyring: Mapping[str, bytes] | None,
    expected_policy_sha256: str | None,
    now_epoch: int,
    ledger_path: str | os.PathLike[str],
) -> dict[str, Any]:
    """Verify HMAC approval then atomically consume its ID and nonce in SQLite."""
    _require(isinstance(approval_record, Mapping), "approval_record_missing")
    verified = verify_repair_approval(
        repair_proposal=repair_proposal, approval_record=approval_record,
        trusted_policy=trusted_policy, trusted_keyring=trusted_keyring,
        expected_policy_sha256=expected_policy_sha256, now_epoch=now_epoch,
    )
    return _consume_verified_approval(
        verified=verified, approval_id=approval_record["approval_id"],
        nonce=approval_record["nonce"],
        approval_record_sha256=sha(canonical(dict(approval_record))),
        now_epoch=now_epoch, ledger_path=ledger_path,
    )


def consume_ed25519_repair_approval_once(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any] | None,
    expected_policy_sha256: str | None,
    trusted_public_keys: Mapping[str, bytes] | None,
    now_epoch: int,
    ledger_path: str | os.PathLike[str],
) -> dict[str, Any]:
    """Verify asymmetric approval then atomically consume its ID and nonce."""
    verified = verify_ed25519_repair_approval(
        repair_proposal=repair_proposal, approval_record=approval_record,
        trusted_policy=trusted_policy, expected_policy_sha256=expected_policy_sha256,
        trusted_public_keys=trusted_public_keys, now_epoch=now_epoch,
    )
    return _consume_verified_approval(
        verified=verified, approval_id=approval_record["approval_id"],
        nonce=approval_record["nonce"],
        approval_record_sha256=verified["approval_record_sha256"],
        now_epoch=now_epoch, ledger_path=ledger_path,
    )
