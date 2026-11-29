"""Strict loader for externally pinned AE-32C trust configuration.

This validates trust inputs; it does not authenticate approvals or authorize writes.
The expected SHA-256 must come from deployment-controlled configuration, never a bundle.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
from types import MappingProxyType
from typing import Any, Mapping

SCHEMA_VERSION = "ae-ledger/trust-configuration/v1"
MAX_TRUST_BYTES = 256_000
HEX = re.compile(r"^[0-9a-f]{64}$")
GIT_SHA = re.compile(r"^[0-9a-f]{40}$")
ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
KNOWN_LEDGER_EVENTS = frozenset({
    "approval_issued", "approval_consumed", "approval_revoked",
    "runner_attestation_accepted", "trust_policy_changed",
})


class TrustConfigurationError(ValueError):
    """Malformed, unpinned, expired, or internally inconsistent trust config."""


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for key, value in pairs:
        if key in out:
            raise TrustConfigurationError("trust_duplicate_json_key")
        out[key] = value
    return out


def canonical_trust_json(value: Any) -> bytes:
    try:
        return (json.dumps(value, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    except (TypeError, ValueError, OverflowError) as exc:
        raise TrustConfigurationError("trust_not_canonicalizable") from exc


def _object(value: Any, fields: set[str], code: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        raise TrustConfigurationError(code)
    return value


def _text(value: Any, code: str, limit: int = 256) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= limit or value.strip() != value:
        raise TrustConfigurationError(code)
    return value


def _positive(value: Any, code: str) -> int:
    if type(value) is not int or value < 1:
        raise TrustConfigurationError(code)
    return value


def _digest(value: Any, code: str) -> str:
    if not isinstance(value, str) or HEX.fullmatch(value) is None:
        raise TrustConfigurationError(code)
    return value


def _timestamp(value: Any, code: str) -> int:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise TrustConfigurationError(code)
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise TrustConfigurationError(code) from exc
    if (parsed.tzinfo != timezone.utc or parsed.microsecond
            or parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value):
        raise TrustConfigurationError(code)
    return int(parsed.timestamp())


@dataclass(frozen=True)
class TrustedKey:
    key_id: str
    public_key: bytes
    roles: frozenset[str]
    not_before: int
    not_after: int
    revoked_at: int | None

    def is_valid_for(self, role: str, at_epoch: int) -> bool:
        return (role in self.roles and self.not_before <= at_epoch < self.not_after
                and (self.revoked_at is None or at_epoch < self.revoked_at))


@dataclass(frozen=True)
class TrustConfiguration:
    trust_config_id: str
    version: str
    digest: str
    repository_id: int
    repository_full_name: str
    workflows: Mapping[int, Mapping[str, str]]
    policies: Mapping[str, Mapping[str, str]]
    signers: Mapping[str, TrustedKey]
    event_roles: Mapping[str, tuple[str, ...]]
    quorums: Mapping[str, int]
    ledger_repository: str
    ledger_ref: str
    ledger_checkpoint_commit: str
    ledger_checkpoint_tip: str
    issued_at: int
    expires_at: int

    def __post_init__(self) -> None:
        for name in ("workflows", "policies", "signers", "event_roles", "quorums"):
            object.__setattr__(self, name, MappingProxyType(dict(getattr(self, name))))

    def eligible_signers(self, role: str, at_epoch: int) -> tuple[TrustedKey, ...]:
        return tuple(key for key in self.signers.values()
                     if key.is_valid_for(role, at_epoch))


def load_trust_configuration(
    raw: bytes, *, expected_sha256: str, now_epoch: int
) -> TrustConfiguration:
    """Load only when bytes match a separately provisioned digest pin."""
    if (not isinstance(raw, bytes) or not raw or len(raw) > MAX_TRUST_BYTES
            or raw.startswith(bytes((239, 187, 191)))):
        raise TrustConfigurationError("trust_bytes_invalid_or_too_large")
    if not isinstance(expected_sha256, str) or HEX.fullmatch(expected_sha256) is None:
        raise TrustConfigurationError("external_trust_digest_pin_invalid")
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected_sha256:
        raise TrustConfigurationError("external_trust_digest_pin_mismatch")
    try:
        value = json.loads(
            raw.decode("utf-8", errors="strict"),
            object_pairs_hook=_pairs,
            parse_constant=lambda _x: (_ for _ in ()).throw(
                TrustConfigurationError("trust_nonfinite_number")),
        )
    except TrustConfigurationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise TrustConfigurationError("trust_json_invalid") from exc
    if not isinstance(value, dict) or canonical_trust_json(value) != raw:
        raise TrustConfigurationError("trust_json_not_canonical")
    _object(value, {
        "schema_version", "trust_config_id", "version", "issued_at", "expires_at",
        "repository", "workflows", "policies", "signers", "event_roles", "quorums",
        "ledger",
    }, "trust_fields_invalid")
    if value["schema_version"] != SCHEMA_VERSION:
        raise TrustConfigurationError("trust_schema_version_unsupported")
    config_id = _text(value["trust_config_id"], "trust_config_id_invalid", 128)
    if ID.fullmatch(config_id) is None:
        raise TrustConfigurationError("trust_config_id_invalid")
    version = _text(value["version"], "trust_version_invalid", 64)
    issued = _timestamp(value["issued_at"], "trust_issued_at_invalid")
    expires = _timestamp(value["expires_at"], "trust_expires_at_invalid")
    if (expires <= issued or type(now_epoch) is not int
            or not issued <= now_epoch < expires):
        raise TrustConfigurationError("trust_configuration_not_current")

    repo = _object(value["repository"], {"id", "full_name"},
                   "trust_repository_fields_invalid")
    repo_id = _positive(repo["id"], "trust_repository_id_invalid")
    repo_name = _text(repo["full_name"], "trust_repository_name_invalid", 256)
    if repo_name.count("/") != 1:
        raise TrustConfigurationError("trust_repository_name_invalid")

    workflows: dict[int, Mapping[str, str]] = {}
    if not isinstance(value["workflows"], list) or not value["workflows"]:
        raise TrustConfigurationError("trust_workflows_required")
    for item in value["workflows"]:
        item = _object(item, {"workflow_id", "path", "sha256", "branch"},
                       "trust_workflow_fields_invalid")
        wid = _positive(item["workflow_id"], "trust_workflow_id_invalid")
        path = _text(item["path"], "trust_workflow_path_invalid", 512)
        if (not path.startswith(".github/workflows/")
                or not path.endswith((".yml", ".yaml")) or wid in workflows):
            raise TrustConfigurationError("trust_workflow_identity_invalid_or_duplicate")
        workflows[wid] = MappingProxyType({
            "path": path,
            "sha256": _digest(item["sha256"], "trust_workflow_digest_invalid"),
            "branch": _text(item["branch"], "trust_workflow_branch_invalid", 256),
        })

    policies: dict[str, Mapping[str, str]] = {}
    if not isinstance(value["policies"], list) or not value["policies"]:
        raise TrustConfigurationError("trust_policies_required")
    for item in value["policies"]:
        item = _object(item, {"policy_id", "version", "sha256"},
                       "trust_policy_fields_invalid")
        pid = _text(item["policy_id"], "trust_policy_id_invalid", 128)
        if ID.fullmatch(pid) is None or pid in policies:
            raise TrustConfigurationError("trust_policy_id_invalid_or_duplicate")
        policies[pid] = MappingProxyType({
            "version": _text(item["version"], "trust_policy_version_invalid", 64),
            "sha256": _digest(item["sha256"], "trust_policy_digest_invalid"),
        })

    signers: dict[str, TrustedKey] = {}
    public_key_fingerprints: set[bytes] = set()
    if not isinstance(value["signers"], list) or not value["signers"]:
        raise TrustConfigurationError("trust_signers_required")
    for item in value["signers"]:
        item = _object(item, {
            "key_id", "public_key_ed25519", "roles", "not_before", "not_after",
            "revoked_at",
        }, "trust_signer_fields_invalid")
        kid = _text(item["key_id"], "trust_signer_key_id_invalid", 128)
        if ID.fullmatch(kid) is None or kid in signers:
            raise TrustConfigurationError("trust_signer_key_id_invalid_or_duplicate")
        encoded = _text(item["public_key_ed25519"],
                        "trust_signer_public_key_invalid", 128)
        try:
            public_key = base64.b64decode(encoded, validate=True)
        except ValueError as exc:
            raise TrustConfigurationError("trust_signer_public_key_invalid") from exc
        if (len(public_key) != 32
                or base64.b64encode(public_key).decode("ascii") != encoded):
            raise TrustConfigurationError("trust_signer_public_key_invalid")
        if public_key in public_key_fingerprints:
            raise TrustConfigurationError("trust_signer_public_key_duplicate")
        public_key_fingerprints.add(public_key)
        roles = item["roles"]
        if (not isinstance(roles, list) or not roles
                or any(not isinstance(role, str) or not role or len(role) > 128
                       for role in roles)
                or len(set(roles)) != len(roles)):
            raise TrustConfigurationError("trust_signer_roles_invalid")
        before = _positive(item["not_before"], "trust_signer_not_before_invalid")
        after = _positive(item["not_after"], "trust_signer_not_after_invalid")
        revoked = item["revoked_at"]
        if revoked is not None:
            revoked = _positive(revoked, "trust_signer_revoked_at_invalid")
        if before >= after or (revoked is not None and revoked < before):
            raise TrustConfigurationError("trust_signer_validity_invalid")
        signers[kid] = TrustedKey(
            kid, public_key, frozenset(roles), before, after, revoked
        )

    roles_value = value["event_roles"]
    if not isinstance(roles_value, dict) or not roles_value:
        raise TrustConfigurationError("trust_event_roles_required")
    event_roles: dict[str, tuple[str, ...]] = {}
    for event, roles in roles_value.items():
        if event not in KNOWN_LEDGER_EVENTS and event != "repair_approval":
            raise TrustConfigurationError("trust_event_role_name_invalid")
        if (not isinstance(roles, list) or not roles
                or any(not isinstance(role, str) or not role for role in roles)
                or len(set(roles)) != len(roles)):
            raise TrustConfigurationError("trust_event_role_list_invalid")
        event_roles[event] = tuple(roles)
        if not any(role in key.roles for role in roles for key in signers.values()):
            raise TrustConfigurationError("trust_event_role_has_no_signer")

    quorum_values = value["quorums"]
    if not isinstance(quorum_values, dict) or set(quorum_values) != set(event_roles):
        raise TrustConfigurationError("trust_quorum_event_set_mismatch")
    quorums: dict[str, int] = {}
    for event, quorum in quorum_values.items():
        quorum = _positive(quorum, "trust_quorum_invalid")
        possible = {
            key.key_id for key in signers.values()
            if key.roles.intersection(event_roles[event])
        }
        if quorum > len(possible):
            raise TrustConfigurationError("trust_quorum_unattainable")
        quorums[event] = quorum

    ledger = _object(value["ledger"], {
        "repository", "ref", "checkpoint_commit_sha", "checkpoint_tip_digest",
    }, "trust_ledger_fields_invalid")
    ledger_repo = _text(ledger["repository"], "trust_ledger_repository_invalid", 256)
    if ledger_repo.count("/") != 1:
        raise TrustConfigurationError("trust_ledger_repository_invalid")
    ledger_ref = _text(ledger["ref"], "trust_ledger_ref_invalid", 256)
    commit = ledger["checkpoint_commit_sha"]
    tip = _digest(ledger["checkpoint_tip_digest"], "trust_ledger_checkpoint_tip_invalid")
    if not isinstance(commit, str) or GIT_SHA.fullmatch(commit) is None:
        raise TrustConfigurationError("trust_ledger_checkpoint_commit_invalid")

    return TrustConfiguration(
        config_id, version, actual, repo_id, repo_name, workflows, policies,
        signers, event_roles, quorums, ledger_repo, ledger_ref, commit, tip,
        issued, expires,
    )
