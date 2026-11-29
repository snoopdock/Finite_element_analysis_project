"""Strict, append-only decision-ledger core for AE-32C M7.5.38-A2.

The core is independent of GitHub and repository execution. It validates a
complete immutable snapshot, reconstructs approval state, and creates signed
canonical events. It never executes repairs or grants repository authority.
"""
from __future__ import annotations

import base64
import copy
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import re
from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, Protocol

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

SCHEMA_VERSION = "ae-ledger/event/v1"
SIGNATURE_DOMAIN = b"AE-LEDGER-EVENT-V1\0"
EVENT_TYPES = frozenset({
    "approval_issued", "approval_consumed", "approval_revoked",
    "runner_attestation_accepted", "trust_policy_changed",
})
ACTOR_TYPES = frozenset({"human", "github_workflow", "trusted_runner", "system"})
EVENT_FIELDS = frozenset({
    "schema_version", "event_id", "event_type", "recorded_at", "actor",
    "payload", "previous_record_sha256", "record_sha256", "signatures",
})
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
HEX_RE = re.compile(r"^[0-9a-f]{64}$")
GIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")


class LedgerError(ValueError):
    """Base class for malformed or unsafe ledger operations."""


class LedgerIntegrityError(LedgerError):
    """The supplied ledger snapshot is malformed or fails integrity checks."""


class LedgerPolicyError(LedgerError):
    """A requested state transition violates ledger policy."""


class LedgerConflict(LedgerError):
    """The target ref moved since the immutable snapshot was read."""


class LedgerAmbiguousOutcome(LedgerError):
    """A write outcome cannot be classified without re-reading authority."""


def canonical_json(value: Any) -> bytes:
    """Canonical UTF-8 JSON: sorted keys, compact separators, no NaN, final LF."""
    try:
        return (json.dumps(value, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    except (TypeError, ValueError, OverflowError) as exc:
        raise LedgerError("event_not_canonicalizable") from exc


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise LedgerIntegrityError("duplicate_json_key")
        result[key] = value
    return result


def _strict_json(raw: bytes) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw or raw.startswith(b"\xef\xbb\xbf"):
        raise LedgerIntegrityError("event_bytes_invalid")
    try:
        text = raw.decode("utf-8", errors="strict")
        value = json.loads(text, object_pairs_hook=_reject_duplicate_pairs,
                           parse_constant=lambda _x: (_ for _ in ()).throw(
                               LedgerIntegrityError("nonfinite_json_number")))
    except LedgerError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise LedgerIntegrityError("event_json_invalid") from exc
    if not isinstance(value, dict):
        raise LedgerIntegrityError("event_root_must_be_object")
    if canonical_json(value) != raw:
        raise LedgerIntegrityError("event_json_not_canonical")
    return value


def _valid_id(value: Any, code: str) -> str:
    if not isinstance(value, str) or ID_RE.fullmatch(value) is None:
        raise LedgerIntegrityError(code)
    return value


def _valid_digest(value: Any, code: str, *, nullable: bool = False) -> str | None:
    if nullable and value is None:
        return None
    if not isinstance(value, str) or HEX_RE.fullmatch(value) is None:
        raise LedgerIntegrityError(code)
    return value


def _timestamp_epoch(value: Any) -> int:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise LedgerIntegrityError("recorded_at_must_be_utc_zulu")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise LedgerIntegrityError("recorded_at_invalid") from exc
    if parsed.tzinfo != timezone.utc or parsed.microsecond:
        raise LedgerIntegrityError("recorded_at_not_canonical_utc_seconds")
    if parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
        raise LedgerIntegrityError("recorded_at_not_canonical")
    return int(parsed.timestamp())


def _digest_body(event: Mapping[str, Any]) -> dict[str, Any]:
    return {key: copy.deepcopy(value) for key, value in event.items()
            if key not in {"record_sha256", "signatures"}}


@dataclass(frozen=True)
class TrustedSigner:
    key_id: str
    public_key: bytes
    not_before: int
    not_after: int
    revoked: bool = False
    roles: frozenset[str] = frozenset()
    revoked_at: int | None = None

    def __post_init__(self) -> None:
        if not self.key_id or len(self.key_id) > 128:
            raise ValueError("invalid_trusted_signer_key_id")
        if not isinstance(self.public_key, bytes) or len(self.public_key) != 32:
            raise ValueError("invalid_trusted_signer_public_key")
        if type(self.not_before) is not int or type(self.not_after) is not int or self.not_before >= self.not_after:
            raise ValueError("invalid_trusted_signer_validity")
        if type(self.revoked) is not bool:
            raise ValueError("invalid_trusted_signer_revocation_state")
        if (not isinstance(self.roles, (set, frozenset, tuple, list))
                or any(not isinstance(role, str) or not role for role in self.roles)):
            raise ValueError("invalid_trusted_signer_roles")
        object.__setattr__(self, "roles", frozenset(self.roles))
        if self.revoked_at is not None and (
            type(self.revoked_at) is not int or self.revoked_at < self.not_before
        ):
            raise ValueError("invalid_trusted_signer_revoked_at")


@dataclass(frozen=True)
class LedgerPolicy:
    trusted_signers: Mapping[str, TrustedSigner]
    minimum_signatures: int = 1
    max_event_bytes: int = 1_000_000
    max_records: int = 100_000
    event_roles: Mapping[str, tuple[str, ...]] | None = None
    event_quorums: Mapping[str, int] | None = None

    def __post_init__(self) -> None:
        if type(self.minimum_signatures) is not int or self.minimum_signatures < 1:
            raise ValueError("minimum_signatures_must_be_positive")
        if type(self.max_event_bytes) is not int or self.max_event_bytes < 1024:
            raise ValueError("max_event_bytes_too_small")
        if type(self.max_records) is not int or self.max_records < 1:
            raise ValueError("max_records_must_be_positive")
        if not isinstance(self.trusted_signers, Mapping):
            raise ValueError("trusted_signers_must_be_mapping")
        detached = dict(self.trusted_signers)
        for key_id, signer in detached.items():
            if not isinstance(signer, TrustedSigner) or key_id != signer.key_id:
                raise ValueError("trusted_signer_key_mismatch")
        object.__setattr__(self, "trusted_signers", MappingProxyType(detached))
        if (self.event_roles is None) != (self.event_quorums is None):
            raise ValueError("event_role_policy_requires_roles_and_quorums")
        if self.event_roles is not None:
            roles = dict(self.event_roles)
            quorums = dict(self.event_quorums or {})
            if set(roles) != set(quorums) or not roles:
                raise ValueError("event_role_policy_event_set_mismatch")
            for event_type, allowed_roles in roles.items():
                if event_type not in EVENT_TYPES or not isinstance(allowed_roles, (tuple, list)) or not allowed_roles:
                    raise ValueError("event_role_policy_roles_invalid")
                if (any(not isinstance(role, str) or not role for role in allowed_roles)
                        or len(set(allowed_roles)) != len(allowed_roles)):
                    raise ValueError("event_role_policy_roles_invalid")
                quorum = quorums[event_type]
                if type(quorum) is not int or quorum < 1:
                    raise ValueError("event_role_policy_quorum_invalid")
                eligible = {
                    signer.key_id for signer in detached.values()
                    if signer.roles.intersection(allowed_roles)
                }
                if quorum > len(eligible):
                    raise ValueError("event_role_policy_quorum_unattainable")
            object.__setattr__(self, "event_roles", MappingProxyType(
                {event: tuple(roles_for_event) for event, roles_for_event in roles.items()}
            ))
            object.__setattr__(self, "event_quorums", MappingProxyType(quorums))


@dataclass(frozen=True)
class LedgerSnapshot:
    """Immutable view of the target ref at one commit."""
    commit_sha: str
    tree_sha: str
    records: Mapping[str, bytes] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if GIT_SHA_RE.fullmatch(self.commit_sha or "") is None:
            raise ValueError("snapshot_commit_sha_invalid")
        if GIT_SHA_RE.fullmatch(self.tree_sha or "") is None:
            raise ValueError("snapshot_tree_sha_invalid")
        detached = {str(path): bytes(raw) for path, raw in self.records.items()}
        object.__setattr__(self, "records", MappingProxyType(detached))


@dataclass(frozen=True)
class VerifiedLedger:
    snapshot: LedgerSnapshot
    ordered_events: tuple[dict[str, Any], ...]
    tip_digest: str | None
    issued_approvals: Mapping[str, dict[str, Any]]
    consumed_approvals: frozenset[str]
    revoked_approvals: frozenset[str]
    used_nonces: frozenset[str]
    used_operation_ids: frozenset[str]
    accepted_attestations: frozenset[str]
    changed_policies: Mapping[str, str]


def _validate_payload(event_type: str, payload: Any) -> None:
    if not isinstance(payload, dict):
        raise LedgerIntegrityError("event_payload_must_be_object")
    contracts = {
        "approval_issued": (
            {"approval_id", "nonce", "approval_record_sha256", "repair_sha256",
             "base_snapshot_sha256", "after_snapshot_sha256", "approval_policy_sha256", "expires_at"},
            {"approval_id", "nonce", "approval_record_sha256", "repair_sha256",
             "base_snapshot_sha256", "after_snapshot_sha256", "approval_policy_sha256", "expires_at"}),
        "approval_consumed": (
            {"approval_id", "nonce", "approval_record_sha256", "operation_id"},
            {"approval_id", "nonce", "approval_record_sha256", "operation_id"}),
        "approval_revoked": (
            {"approval_id", "reason"}, {"approval_id", "reason"}),
        "runner_attestation_accepted": (
            {"attestation_id", "attestation_sha256", "source_revision", "workflow_run_id",
             "runner_id", "runner_image_digest", "challenge_nonce", "workflow_id",
             "workflow_path", "workflow_sha", "workflow_sha256", "run_attempt", "job_id",
             "subject_sha256", "measurement_evidence_sha256", "attestor_key_id"},
            {"attestation_id", "attestation_sha256", "source_revision", "workflow_run_id",
             "runner_id", "runner_image_digest"}),
        "trust_policy_changed": (
            {"policy_id", "policy_sha256", "policy_version"},
            {"policy_id", "policy_sha256", "policy_version"}),
    }
    allowed, required = contracts[event_type]
    if set(payload) - allowed or not required <= set(payload):
        raise LedgerIntegrityError("event_payload_fields_invalid")
    if event_type in {"approval_issued", "approval_consumed", "approval_revoked"}:
        _valid_id(payload.get("approval_id"), "approval_id_invalid")
    if event_type == "approval_issued":
        _valid_id(payload.get("nonce"), "approval_nonce_invalid")
        for key in ("approval_record_sha256", "repair_sha256", "base_snapshot_sha256",
                    "after_snapshot_sha256", "approval_policy_sha256"):
            _valid_digest(payload.get(key), "approval_" + key + "_invalid")
        if type(payload.get("expires_at")) is not int or payload["expires_at"] <= 0:
            raise LedgerIntegrityError("approval_expiry_invalid")
    elif event_type == "approval_consumed":
        _valid_id(payload.get("nonce"), "approval_nonce_invalid")
        _valid_digest(payload.get("approval_record_sha256"), "approval_record_digest_invalid")
        _valid_id(payload.get("operation_id"), "operation_id_invalid")
    elif event_type == "approval_revoked":
        if not isinstance(payload.get("reason"), str) or not payload["reason"].strip() or len(payload["reason"]) > 1024:
            raise LedgerIntegrityError("approval_revocation_reason_invalid")
    elif event_type == "runner_attestation_accepted":
        _valid_id(payload.get("attestation_id"), "attestation_id_invalid")
        _valid_digest(payload.get("attestation_sha256"), "attestation_digest_invalid")
        if not isinstance(payload.get("source_revision"), str) or GIT_SHA_RE.fullmatch(payload["source_revision"]) is None:
            raise LedgerIntegrityError("attestation_source_revision_invalid")
        if not isinstance(payload.get("workflow_run_id"), str) or not payload["workflow_run_id"].isdigit():
            raise LedgerIntegrityError("attestation_workflow_run_id_invalid")
        _valid_id(payload.get("runner_id"), "attestation_runner_id_invalid")
        image = payload.get("runner_image_digest")
        if not isinstance(image, str) or re.fullmatch(r"sha256:[0-9a-f]{64}", image) is None:
            raise LedgerIntegrityError("attestation_image_digest_invalid")
        runner_binding_fields = {
            "challenge_nonce", "workflow_id", "workflow_path", "workflow_sha",
            "workflow_sha256", "run_attempt", "job_id", "subject_sha256",
            "measurement_evidence_sha256", "attestor_key_id",
        }
        present = runner_binding_fields.intersection(payload)
        if present and present != runner_binding_fields:
            raise LedgerIntegrityError("attestation_execution_binding_fields_incomplete")
        if present:
            _valid_digest(payload["challenge_nonce"], "attestation_challenge_nonce_invalid")
            if type(payload["workflow_id"]) is not int or payload["workflow_id"] < 1:
                raise LedgerIntegrityError("attestation_workflow_id_invalid")
            if (not isinstance(payload["workflow_path"], str)
                    or not payload["workflow_path"].startswith(".github/workflows/")):
                raise LedgerIntegrityError("attestation_workflow_path_invalid")
            if not isinstance(payload["workflow_sha"], str) or GIT_SHA_RE.fullmatch(payload["workflow_sha"]) is None:
                raise LedgerIntegrityError("attestation_workflow_sha_invalid")
            _valid_digest(payload["workflow_sha256"], "attestation_workflow_digest_invalid")
            if type(payload["run_attempt"]) is not int or payload["run_attempt"] < 1:
                raise LedgerIntegrityError("attestation_run_attempt_invalid")
            _valid_id(payload["job_id"], "attestation_job_id_invalid")
            _valid_digest(payload["subject_sha256"], "attestation_subject_digest_invalid")
            _valid_digest(payload["measurement_evidence_sha256"], "attestation_measurement_digest_invalid")
            _valid_id(payload["attestor_key_id"], "attestation_attestor_key_id_invalid")
    elif event_type == "trust_policy_changed":
        _valid_id(payload.get("policy_id"), "trust_policy_id_invalid")
        _valid_digest(payload.get("policy_sha256"), "trust_policy_digest_invalid")
        if not isinstance(payload.get("policy_version"), str) or not payload["policy_version"].strip():
            raise LedgerIntegrityError("trust_policy_version_invalid")


def _verify_event(event: dict[str, Any], policy: LedgerPolicy) -> tuple[str, int]:
    if set(event) != EVENT_FIELDS:
        raise LedgerIntegrityError("event_envelope_fields_invalid")
    if event.get("schema_version") != SCHEMA_VERSION:
        raise LedgerIntegrityError("event_schema_unsupported")
    _valid_id(event.get("event_id"), "event_id_invalid")
    event_type = event.get("event_type")
    if not isinstance(event_type, str) or event_type not in EVENT_TYPES:
        raise LedgerIntegrityError("event_type_unsupported")
    timestamp = _timestamp_epoch(event.get("recorded_at"))
    actor = event.get("actor")
    if (not isinstance(actor, dict) or set(actor) != {"actor_id", "actor_type"}
            or not isinstance(actor.get("actor_id"), str) or not actor["actor_id"].strip()
            or len(actor["actor_id"]) > 256
            or not isinstance(actor.get("actor_type"), str)
            or actor.get("actor_type") not in ACTOR_TYPES):
        raise LedgerIntegrityError("event_actor_invalid")
    _validate_payload(event_type, event.get("payload"))
    _valid_digest(event.get("previous_record_sha256"), "event_previous_digest_invalid", nullable=True)
    claimed = _valid_digest(event.get("record_sha256"), "event_digest_invalid")
    expected = sha256_hex(canonical_json(_digest_body(event)))
    if claimed != expected:
        raise LedgerIntegrityError("event_digest_mismatch")
    signatures = event.get("signatures")
    if not isinstance(signatures, list) or len(signatures) > 16:
        raise LedgerIntegrityError("event_signatures_invalid")
    valid_signers: set[str] = set()
    for signature in signatures:
        if not isinstance(signature, dict) or set(signature) != {"algorithm", "key_id", "signature"}:
            raise LedgerIntegrityError("event_signature_envelope_invalid")
        if signature.get("algorithm") != "Ed25519":
            raise LedgerIntegrityError("event_signature_algorithm_unsupported")
        key_id = signature.get("key_id")
        if not isinstance(key_id, str) or not key_id or key_id in valid_signers:
            raise LedgerIntegrityError("event_signature_key_id_invalid_or_duplicate")
        trusted = policy.trusted_signers.get(key_id)
        if trusted is None:
            raise LedgerIntegrityError("event_signer_not_trusted")
        if trusted.revoked or not (trusted.not_before <= timestamp < trusted.not_after):
            raise LedgerIntegrityError("event_signer_revoked_or_outside_validity")
        if trusted.revoked_at is not None and timestamp >= trusted.revoked_at:
            raise LedgerIntegrityError("event_signer_revoked_at_signing_time")
        if policy.event_roles is not None:
            allowed_roles = policy.event_roles.get(event_type)
            if allowed_roles is None:
                raise LedgerIntegrityError("event_role_policy_missing_for_event")
            if not trusted.roles.intersection(allowed_roles):
                raise LedgerIntegrityError("event_signer_role_not_authorized")
        encoded = signature.get("signature")
        if not isinstance(encoded, str):
            raise LedgerIntegrityError("event_signature_encoding_invalid")
        try:
            raw_signature = base64.b64decode(encoded, validate=True)
            if len(raw_signature) != 64 or base64.b64encode(raw_signature).decode("ascii") != encoded:
                raise ValueError("noncanonical signature")
            Ed25519PublicKey.from_public_bytes(trusted.public_key).verify(
                raw_signature, SIGNATURE_DOMAIN + bytes.fromhex(claimed))
        except (ValueError, InvalidSignature) as exc:
            raise LedgerIntegrityError("event_signature_invalid") from exc
        valid_signers.add(key_id)
    required_signatures = policy.minimum_signatures
    if policy.event_roles is not None:
        if policy.event_quorums is None or event_type not in policy.event_quorums:
            raise LedgerIntegrityError("event_signature_quorum_policy_missing")
        required_signatures = policy.event_quorums[event_type]
    if len(valid_signers) < required_signatures:
        raise LedgerIntegrityError("event_signature_quorum_not_met")
    return claimed, timestamp


def verify_snapshot(snapshot: LedgerSnapshot, policy: LedgerPolicy, *,
                    expected_tip_digest: str | None = None) -> VerifiedLedger:
    """Verify every record and reconstruct a single linear event history.

    expected_tip_digest is an optional independently retained checkpoint.
    Without one, a self-consistent but truncated final suffix cannot be
    distinguished from a legitimately older snapshot; Git history alone does
    not protect against an administrator who can rewrite the branch.
    """
    if expected_tip_digest is not None:
        _valid_digest(expected_tip_digest, "expected_tip_digest_invalid")
    if not isinstance(snapshot, LedgerSnapshot):
        raise LedgerIntegrityError("snapshot_type_invalid")
    if len(snapshot.records) > policy.max_records + 1:
        raise LedgerIntegrityError("ledger_record_count_limit_exceeded")
    by_digest: dict[str, tuple[str, dict[str, Any], int]] = {}
    event_ids: set[str] = set()
    for path, raw in snapshot.records.items():
        if path == "README.md":
            continue
        if not isinstance(path, str) or "/" in path or not path.endswith(".json"):
            raise LedgerIntegrityError("ledger_record_path_invalid")
        event_id_from_path = path[:-5]
        _valid_id(event_id_from_path, "ledger_record_filename_invalid")
        if len(raw) > policy.max_event_bytes:
            raise LedgerIntegrityError("ledger_event_size_limit_exceeded")
        event = _strict_json(raw)
        digest, timestamp = _verify_event(event, policy)
        if event["event_id"] != event_id_from_path:
            raise LedgerIntegrityError("ledger_filename_event_id_mismatch")
        if event["event_id"] in event_ids or digest in by_digest:
            raise LedgerIntegrityError("duplicate_event_id_or_digest")
        event_ids.add(event["event_id"])
        by_digest[digest] = (path, event, timestamp)

    if not by_digest:
        if expected_tip_digest is not None:
            raise LedgerIntegrityError("ledger_tip_checkpoint_mismatch")
        return VerifiedLedger(snapshot, (), None, {}, frozenset(), frozenset(), frozenset(), frozenset(), frozenset(), {})

    roots = [item for item in by_digest.values() if item[1]["previous_record_sha256"] is None]
    if len(roots) != 1:
        raise LedgerIntegrityError("ledger_must_have_exactly_one_root")
    children: dict[str, list[str]] = {}
    for digest, (_path, event, _timestamp) in by_digest.items():
        parent = event["previous_record_sha256"]
        if parent is not None:
            if parent not in by_digest:
                raise LedgerIntegrityError("ledger_predecessor_missing")
            children.setdefault(parent, []).append(digest)
    if any(len(items) > 1 for items in children.values()):
        raise LedgerIntegrityError("ledger_chain_fork_detected")

    root_digest = next(d for d, item in by_digest.items() if item[1]["previous_record_sha256"] is None)
    ordered: list[dict[str, Any]] = []
    visited: set[str] = set()
    cursor = root_digest
    while True:
        if cursor in visited:
            raise LedgerIntegrityError("ledger_cycle_detected")
        visited.add(cursor)
        _path, event, _timestamp = by_digest[cursor]
        ordered.append(copy.deepcopy(event))
        next_items = children.get(cursor, [])
        if not next_items:
            break
        cursor = next_items[0]
    if visited != set(by_digest):
        raise LedgerIntegrityError("ledger_disconnected_or_orphaned_records")

    issued: dict[str, dict[str, Any]] = {}
    consumed: set[str] = set()
    revoked: set[str] = set()
    nonces: set[str] = set()
    operation_ids: set[str] = set()
    attestations: set[str] = set()
    runner_challenge_nonces: set[str] = set()
    policies: dict[str, str] = {}
    for event in ordered:
        payload = event["payload"]
        event_type = event["event_type"]
        timestamp = _timestamp_epoch(event["recorded_at"])
        if event_type == "approval_issued":
            approval_id, nonce = payload["approval_id"], payload["nonce"]
            if approval_id in issued or nonce in nonces:
                raise LedgerPolicyError("approval_id_or_nonce_reused")
            if payload["expires_at"] <= timestamp:
                raise LedgerPolicyError("approval_already_expired_when_issued")
            issued[approval_id] = copy.deepcopy(payload)
            nonces.add(nonce)
        elif event_type == "approval_consumed":
            approval_id = payload["approval_id"]
            approval = issued.get(approval_id)
            if approval is None:
                raise LedgerPolicyError("approval_consumption_without_issue")
            if approval_id in consumed:
                raise LedgerPolicyError("approval_already_consumed")
            if approval_id in revoked:
                raise LedgerPolicyError("revoked_approval_cannot_be_consumed")
            if (payload["nonce"] != approval["nonce"]
                    or payload["approval_record_sha256"] != approval["approval_record_sha256"]):
                raise LedgerPolicyError("approval_consumption_binding_mismatch")
            if timestamp >= approval["expires_at"]:
                raise LedgerPolicyError("approval_expired_before_consumption")
            operation_id = payload["operation_id"]
            if operation_id in operation_ids:
                raise LedgerPolicyError("approval_consumption_operation_id_reused")
            operation_ids.add(operation_id)
            consumed.add(approval_id)
        elif event_type == "approval_revoked":
            approval_id = payload["approval_id"]
            if approval_id not in issued:
                raise LedgerPolicyError("revocation_without_issued_approval")
            if approval_id in revoked:
                raise LedgerPolicyError("approval_already_revoked")
            if approval_id in consumed:
                raise LedgerPolicyError("consumed_approval_cannot_be_revoked")
            revoked.add(approval_id)
        elif event_type == "runner_attestation_accepted":
            attestation_id = payload["attestation_id"]
            if attestation_id in attestations:
                raise LedgerPolicyError("runner_attestation_already_accepted")
            attestations.add(attestation_id)
            challenge_nonce = payload.get("challenge_nonce")
            if challenge_nonce is not None:
                if challenge_nonce in runner_challenge_nonces:
                    raise LedgerPolicyError("runner_attestation_challenge_reused")
                runner_challenge_nonces.add(challenge_nonce)
        elif event_type == "trust_policy_changed":
            policy_id, digest = payload["policy_id"], payload["policy_sha256"]
            if policy_id in policies and policies[policy_id] == digest:
                raise LedgerPolicyError("trust_policy_event_has_no_change")
            policies[policy_id] = digest

    tip_digest = next(d for d in by_digest if not children.get(d))
    if expected_tip_digest is not None and tip_digest != expected_tip_digest:
        raise LedgerIntegrityError("ledger_tip_checkpoint_mismatch")
    return VerifiedLedger(snapshot, tuple(ordered), tip_digest, MappingProxyType(copy.deepcopy(issued)),
                          frozenset(consumed), frozenset(revoked), frozenset(nonces),
                          frozenset(operation_ids), frozenset(attestations), MappingProxyType(dict(policies)))


def build_event(*, event_id: str, event_type: str, recorded_at: str,
                actor: Mapping[str, str], payload: Mapping[str, Any],
                previous_record_sha256: str | None,
                signing_keys: Mapping[str, Ed25519PrivateKey | bytes]) -> dict[str, Any]:
    """Build a canonical signed event. Trust is checked when the snapshot is verified."""
    _valid_id(event_id, "event_id_invalid")
    if not isinstance(event_type, str) or event_type not in EVENT_TYPES:
        raise LedgerError("event_type_unsupported")
    base = {
        "schema_version": SCHEMA_VERSION,
        "event_id": event_id,
        "event_type": event_type,
        "recorded_at": recorded_at,
        "actor": copy.deepcopy(dict(actor)),
        "payload": copy.deepcopy(dict(payload)),
        "previous_record_sha256": previous_record_sha256,
    }
    _timestamp_epoch(recorded_at)
    _validate_payload(event_type, base["payload"])
    if previous_record_sha256 is not None:
        _valid_digest(previous_record_sha256, "event_previous_digest_invalid")
    digest = sha256_hex(canonical_json(base))
    signatures = []
    for key_id, private_key in sorted(signing_keys.items()):
        if not isinstance(key_id, str) or not key_id:
            raise LedgerError("signing_key_id_invalid")
        if isinstance(private_key, bytes):
            private_key = Ed25519PrivateKey.from_private_bytes(private_key)
        if not isinstance(private_key, Ed25519PrivateKey):
            raise LedgerError("signing_private_key_invalid")
        signature = private_key.sign(SIGNATURE_DOMAIN + bytes.fromhex(digest))
        signatures.append({"algorithm": "Ed25519", "key_id": key_id,
                           "signature": base64.b64encode(signature).decode("ascii")})
    event = {**base, "record_sha256": digest, "signatures": signatures}
    canonical_json(event)
    return event


def event_bytes(event: Mapping[str, Any]) -> bytes:
    return canonical_json(dict(event))


class GitLedgerStore(Protocol):
    def read_snapshot(self) -> LedgerSnapshot: ...
    def is_descendant(self, ancestor_commit_sha: str, descendant_commit_sha: str) -> bool: ...
    def append(self, *, expected_commit_sha: str, event_path: str, event_bytes: bytes) -> str: ...


def append_event(store: GitLedgerStore, *, expected_commit_sha: str,
                 event: Mapping[str, Any], policy: LedgerPolicy) -> str:
    """Append once against the exact snapshot; caller must reload after conflicts."""
    snapshot = store.read_snapshot()
    verified = verify_snapshot(snapshot, policy)
    event_copy = copy.deepcopy(dict(event))
    digest, _timestamp = _verify_event(event_copy, policy)
    # Check idempotency against current authority before checking the caller's
    # old expected tip: a retry after a lost response must discover the event.
    path = event_copy["event_id"] + ".json"
    if path in snapshot.records:
        existing = _strict_json(snapshot.records[path])
        if existing == event_copy and any(item["record_sha256"] == digest
                                           for item in verified.ordered_events):
            return snapshot.commit_sha
        raise LedgerConflict("event_id_exists_with_different_content")
    if snapshot.commit_sha != expected_commit_sha:
        raise LedgerConflict("ledger_tip_changed_before_append")
    if event_copy["previous_record_sha256"] != verified.tip_digest:
        raise LedgerPolicyError("new_event_predecessor_is_not_current_tip")
    candidate_records = dict(snapshot.records)
    candidate_records[path] = event_bytes(event_copy)
    candidate = LedgerSnapshot(snapshot.commit_sha, snapshot.tree_sha, candidate_records)
    verify_snapshot(candidate, policy)
    committed_sha = store.append(expected_commit_sha=expected_commit_sha,
                                 event_path=path, event_bytes=event_bytes(event_copy))
    after = store.read_snapshot()
    after_verified = verify_snapshot(after, policy)
    if not any(item["record_sha256"] == digest for item in after_verified.ordered_events):
        raise LedgerAmbiguousOutcome("append_returned_without_authoritative_event")
    if committed_sha and after.commit_sha == expected_commit_sha:
        raise LedgerAmbiguousOutcome("branch_did_not_advance_after_append")
    return after.commit_sha
