"""Read-only structural inspection of untrusted evidence bundles."""
from __future__ import annotations
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import re
from types import MappingProxyType
from typing import Any

EVIDENCE_BUNDLE_SCHEMA_VERSION = "ae-ledger/evidence-bundle/v1"
MAX_BUNDLE_BYTES = 1_000_000
MAX_SINGLE_ARTIFACT_BYTES = 25_000_000
MAX_TOTAL_ARTIFACT_BYTES = 100_000_000
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
GIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
ARTIFACT_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


class EvidenceBundleError(ValueError):
    """Evidence bundle bytes or attached artifact bytes violate the contract."""


@dataclass(frozen=True)
class EvidenceBundleInspection:
    """Structural result only; not a trust or authorization decision."""
    disposition: str
    bundle_sha256: str
    operation_id: str
    source_revision: str
    expected_ledger_commit_sha: str
    artifact_digests: Mapping[str, str]

    def __post_init__(self) -> None:
        object.__setattr__(self, "artifact_digests",
                           MappingProxyType(dict(self.artifact_digests)))


def canonical_evidence_json(value: Any) -> bytes:
    """Canonical UTF-8 JSON with sorted keys, compact separators, and LF."""
    try:
        return (json.dumps(value, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    except (TypeError, ValueError, OverflowError) as exc:
        raise EvidenceBundleError("bundle_not_canonicalizable") from exc


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceBundleError("duplicate_json_key")
        result[key] = value
    return result


def _strict_bundle(raw: bytes) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw or len(raw) > MAX_BUNDLE_BYTES:
        raise EvidenceBundleError("bundle_bytes_invalid_or_too_large")
    if raw.startswith(b"\xef\xbb\xbf"):
        raise EvidenceBundleError("bundle_bom_forbidden")
    try:
        value = json.loads(raw.decode("utf-8", errors="strict"),
                           object_pairs_hook=_pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(
                               EvidenceBundleError("nonfinite_json_number")))
    except EvidenceBundleError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise EvidenceBundleError("bundle_json_invalid") from exc
    if not isinstance(value, dict):
        raise EvidenceBundleError("bundle_root_must_be_object")
    if canonical_evidence_json(value) != raw:
        raise EvidenceBundleError("bundle_json_not_canonical")
    return value


def _obj(value: Any, fields: set[str], code: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        raise EvidenceBundleError(code)
    return value


def _text(value: Any, code: str, maximum: int = 256) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= maximum or value.strip() != value:
        raise EvidenceBundleError(code)
    return value


def _int(value: Any, code: str, minimum: int = 1) -> int:
    if type(value) is not int or value < minimum:
        raise EvidenceBundleError(code)
    return value


def _sha(value: Any, pattern: re.Pattern[str], code: str) -> str:
    if not isinstance(value, str) or pattern.fullmatch(value) is None:
        raise EvidenceBundleError(code)
    return value


def _id(value: Any, code: str) -> str:
    return _sha(value, ID_RE, code)


def _utc_epoch(value: Any) -> int:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise EvidenceBundleError("bundle_created_at_invalid")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise EvidenceBundleError("bundle_created_at_invalid") from exc
    if parsed.tzinfo != timezone.utc or parsed.microsecond:
        raise EvidenceBundleError("bundle_created_at_invalid")
    if parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
        raise EvidenceBundleError("bundle_created_at_invalid")
    return int(parsed.timestamp())


def _validate_shape(bundle: dict[str, Any]) -> list[dict[str, Any]]:
    _obj(bundle, {"schema_version", "repository", "source_revision", "workflow",
                  "validator", "policy", "approval", "ledger", "artifacts",
                  "created_at", "expires_at", "operation_id"}, "bundle_fields_invalid")
    if bundle["schema_version"] != EVIDENCE_BUNDLE_SCHEMA_VERSION:
        raise EvidenceBundleError("bundle_schema_version_unsupported")

    repo = _obj(bundle["repository"], {"full_name"}, "repository_fields_invalid")
    if not isinstance(repo["full_name"], str) or REPOSITORY_RE.fullmatch(repo["full_name"]) is None:
        raise EvidenceBundleError("repository_full_name_invalid")
    _sha(bundle["source_revision"], GIT_SHA_RE, "source_revision_invalid")

    wf = _obj(bundle["workflow"], {"workflow_id", "path", "run_id", "run_attempt",
              "event", "status", "conclusion"}, "workflow_fields_invalid")
    _int(wf["workflow_id"], "workflow_id_invalid")
    path = _text(wf["path"], "workflow_path_invalid", 512)
    if not path.startswith(".github/workflows/") or not path.endswith((".yml", ".yaml")):
        raise EvidenceBundleError("workflow_path_outside_workflows_directory")
    _int(wf["run_id"], "workflow_run_id_invalid")
    _int(wf["run_attempt"], "workflow_run_attempt_invalid")
    if not isinstance(wf["event"], str) or wf["event"] not in {"push", "workflow_dispatch"}:
        raise EvidenceBundleError("workflow_event_not_permitted")
    if wf["status"] != "completed" or wf["conclusion"] != "success":
        raise EvidenceBundleError("workflow_not_successfully_completed")

    val = _obj(bundle["validator"], {"implementation_revision", "schema_version"},
               "validator_fields_invalid")
    _sha(val["implementation_revision"], GIT_SHA_RE, "validator_revision_invalid")
    _text(val["schema_version"], "validator_schema_version_invalid", 128)

    policy = _obj(bundle["policy"], {"policy_id", "version", "sha256"}, "policy_fields_invalid")
    _id(policy["policy_id"], "policy_id_invalid")
    _text(policy["version"], "policy_version_invalid", 128)
    _sha(policy["sha256"], SHA256_RE, "policy_digest_invalid")

    approval = _obj(bundle["approval"], {"approval_id", "nonce", "record_sha256",
                    "expires_at", "signer_key_ids"}, "approval_fields_invalid")
    _id(approval["approval_id"], "approval_id_invalid")
    _id(approval["nonce"], "approval_nonce_invalid")
    _sha(approval["record_sha256"], SHA256_RE, "approval_record_digest_invalid")
    _int(approval["expires_at"], "approval_expiry_invalid")
    signer_ids = approval["signer_key_ids"]
    if (not isinstance(signer_ids, list) or not signer_ids
        or any(not isinstance(x, str) or not x or len(x) > 128 for x in signer_ids)
        or len(set(signer_ids)) != len(signer_ids)):
        raise EvidenceBundleError("approval_signer_key_ids_invalid")

    ledger = _obj(bundle["ledger"], {"expected_commit_sha", "expected_tip_digest"},
                  "ledger_fields_invalid")
    _sha(ledger["expected_commit_sha"], GIT_SHA_RE, "expected_ledger_commit_invalid")
    if ledger["expected_tip_digest"] is not None:
        _sha(ledger["expected_tip_digest"], SHA256_RE, "expected_ledger_tip_digest_invalid")

    created = _utc_epoch(bundle["created_at"])
    expires = _int(bundle["expires_at"], "bundle_expiry_invalid")
    if expires <= created:
        raise EvidenceBundleError("bundle_expiry_not_after_creation")
    _id(bundle["operation_id"], "operation_id_invalid")

    items = bundle["artifacts"]
    if not isinstance(items, list) or not items:
        raise EvidenceBundleError("bundle_artifacts_required")
    names: set[str] = set()
    ids: set[int] = set()
    declared_total = 0
    for raw_item in items:
        item = _obj(raw_item, {"artifact_id", "name", "sha256", "size", "kind", "media_type"},
                    "artifact_fields_invalid")
        artifact_id = _int(item["artifact_id"], "artifact_id_invalid")
        if artifact_id in ids:
            raise EvidenceBundleError("duplicate_artifact_id")
        ids.add(artifact_id)
        name = _text(item["name"], "artifact_name_invalid", 128)
        if ARTIFACT_NAME_RE.fullmatch(name) is None or name in names:
            raise EvidenceBundleError("artifact_name_invalid_or_duplicate")
        names.add(name)
        _sha(item["sha256"], SHA256_RE, "artifact_digest_invalid")
        size = _int(item["size"], "artifact_size_invalid", 0)
        if size > MAX_SINGLE_ARTIFACT_BYTES:
            raise EvidenceBundleError("artifact_exceeds_single_size_limit")
        declared_total += size
        if declared_total > MAX_TOTAL_ARTIFACT_BYTES:
            raise EvidenceBundleError("artifacts_exceed_total_size_limit")
        if not isinstance(item["kind"], str) or item["kind"] not in {
            "audit_report", "test_results", "approval_record", "policy_snapshot",
            "runner_attestation", "other"
        }:
            raise EvidenceBundleError("artifact_kind_invalid")
        _text(item["media_type"], "artifact_media_type_invalid", 128)
    return items


def inspect_evidence_bundle(raw_bundle: bytes,
                            artifact_bytes: Mapping[str, bytes]) -> EvidenceBundleInspection:
    """Check canonical structure and exact artifact bytes, but do not trust them.

    The result is STRUCTURALLY_VALID_UNTRUSTED. Workflow identity, trust roots,
    signer roles, approval validity, runner identity, and ledger tip must be
    authenticated independently by a later validation stage.
    """
    bundle = _strict_bundle(raw_bundle)
    declared = _validate_shape(bundle)
    if not isinstance(artifact_bytes, Mapping):
        raise EvidenceBundleError("artifact_bytes_must_be_mapping")
    expected = {item["name"] for item in declared}
    if set(artifact_bytes) != expected:
        raise EvidenceBundleError("artifact_set_does_not_match_manifest")
    digests: dict[str, str] = {}
    total = 0
    for item in declared:
        name, data = item["name"], artifact_bytes[item["name"]]
        if not isinstance(data, bytes):
            raise EvidenceBundleError("artifact_content_must_be_bytes")
        if len(data) != item["size"]:
            raise EvidenceBundleError("artifact_size_mismatch")
        if len(data) > MAX_SINGLE_ARTIFACT_BYTES:
            raise EvidenceBundleError("artifact_exceeds_single_size_limit")
        total += len(data)
        if total > MAX_TOTAL_ARTIFACT_BYTES:
            raise EvidenceBundleError("artifacts_exceed_total_size_limit")
        digest = hashlib.sha256(data).hexdigest()
        if digest != item["sha256"]:
            raise EvidenceBundleError("artifact_digest_mismatch")
        digests[name] = digest
    return EvidenceBundleInspection(
        disposition="STRUCTURALLY_VALID_UNTRUSTED",
        bundle_sha256=hashlib.sha256(raw_bundle).hexdigest(),
        operation_id=bundle["operation_id"],
        source_revision=bundle["source_revision"],
        expected_ledger_commit_sha=bundle["ledger"]["expected_commit_sha"],
        artifact_digests=digests,
    )
