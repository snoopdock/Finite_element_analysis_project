"""Independent verifier-signed runner attestation validation.

This module verifies a DSSE envelope signed by an externally trusted attestor.
It does not collect TPM/Nitro/TEE evidence and does not trust claims emitted by
the audited GitHub Actions job itself. The attestor must independently validate
platform evidence before signing the statement.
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

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

TRUST_SCHEMA = "ae-ledger/runner-attestor-trust/v1"
STATEMENT_TYPE = "https://in-toto.io/Statement/v1"
PREDICATE_TYPE = "https://snoopdock.dev/attestations/runner-measurement/v1"
DSSE_PAYLOAD_TYPE = "application/vnd.in-toto+json"
HEX64 = re.compile(r"^[0-9a-f]{64}$")
MAX_TRUST_BYTES = 128_000
MAX_ENVELOPE_BYTES = 256_000
MAX_PAYLOAD_BYTES = 128_000
MAX_ATTESTATION_AGE = 86_400


class RunnerAttestationError(ValueError):
    """Runner attestation is missing, malformed, untrusted, or mismatched."""


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise RunnerAttestationError("duplicate_json_key")
        result[key] = value
    return result


def _canonical(value: Any) -> bytes:
    try:
        return (json.dumps(value, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    except (TypeError, ValueError, OverflowError) as exc:
        raise RunnerAttestationError("json_not_canonicalizable") from exc


def _parse_canonical(raw: bytes, *, maximum: int, code: str) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw or len(raw) > maximum or raw.startswith(b"\xef\xbb\xbf"):
        raise RunnerAttestationError(code)
    try:
        value = json.loads(raw.decode("utf-8", errors="strict"),
                           object_pairs_hook=_pairs,
                           parse_constant=lambda _: (_ for _ in ()).throw(
                               RunnerAttestationError("nonfinite_json_number")))
    except RunnerAttestationError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise RunnerAttestationError(code) from exc
    if not isinstance(value, dict) or _canonical(value) != raw:
        raise RunnerAttestationError(code + "_not_canonical")
    return value


def _text(value: Any, code: str, maximum: int = 256) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= maximum or value.strip() != value:
        raise RunnerAttestationError(code)
    return value


def _positive(value: Any, code: str) -> int:
    if type(value) is not int or value < 1:
        raise RunnerAttestationError(code)
    return value


def _digest(value: Any, code: str) -> str:
    if not isinstance(value, str) or HEX64.fullmatch(value) is None:
        raise RunnerAttestationError(code)
    return value


def _object(value: Any, fields: set[str], code: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        raise RunnerAttestationError(code)
    return value


def _epoch(value: Any, code: str) -> int:
    if type(value) is not int or value < 1:
        raise RunnerAttestationError(code)
    return value


def _pae(payload_type: str, payload: bytes) -> bytes:
    type_bytes = payload_type.encode("utf-8")
    return (b"DSSEv1 " + str(len(type_bytes)).encode("ascii") + b" "
            + type_bytes + b" " + str(len(payload)).encode("ascii") + b" " + payload)


@dataclass(frozen=True)
class RunnerAttestorKey:
    key_id: str
    public_key: bytes
    not_before: int
    not_after: int
    revoked_at: int | None


@dataclass(frozen=True)
class RunnerAttestorTrust:
    trust_config_id: str
    digest: str
    repository_id: int
    repository_full_name: str
    workflow_id: int
    workflow_path: str
    workflow_sha256: str
    workflow_ref: str
    runner_provider: str
    allowed_image_digests: frozenset[str]
    require_ephemeral: bool
    require_secure_boot: bool
    require_tpm_quote: bool
    require_image_measurement: bool
    max_attestation_age_seconds: int
    attestors: Mapping[str, RunnerAttestorKey]
    issued_at: int
    expires_at: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "attestors", MappingProxyType(dict(self.attestors)))


@dataclass(frozen=True)
class ExpectedRunnerExecution:
    repository_id: int
    repository_full_name: str
    workflow_id: int
    workflow_path: str
    workflow_ref: str
    workflow_sha: str
    run_id: int
    run_attempt: int
    job_id: str
    source_revision: str
    challenge_nonce: str
    subject_name: str
    subject_sha256: str


@dataclass(frozen=True)
class RunnerAttestationResult:
    disposition: str
    attestor_key_id: str
    trust_config_id: str
    trust_config_sha256: str
    attestation_id: str
    runner_provider: str
    runner_identity: str
    runner_image_digest: str
    measurement_evidence_sha256: str
    measurement_verifier_id: str
    measurement_verifier_version: str
    issued_at: int
    expires_at: int
    subject_name: str
    subject_sha256: str


def load_runner_attestor_trust(
    raw: bytes, *, expected_sha256: str, now_epoch: int
) -> RunnerAttestorTrust:
    """Load runner-attestor trust only when its digest is externally pinned."""
    if not isinstance(raw, bytes) or not raw or len(raw) > MAX_TRUST_BYTES:
        raise RunnerAttestationError("runner_trust_bytes_invalid")
    actual = hashlib.sha256(raw).hexdigest()
    if not isinstance(expected_sha256, str) or HEX64.fullmatch(expected_sha256) is None:
        raise RunnerAttestationError("runner_trust_digest_pin_invalid")
    if actual != expected_sha256:
        raise RunnerAttestationError("runner_trust_digest_pin_mismatch")
    value = _parse_canonical(raw, maximum=MAX_TRUST_BYTES, code="runner_trust_json_invalid")
    _object(value, {
        "schema_version", "trust_config_id", "issued_at", "expires_at",
        "repository", "workflow", "runner_policy", "attestors",
        "max_attestation_age_seconds",
    }, "runner_trust_fields_invalid")
    if value["schema_version"] != TRUST_SCHEMA:
        raise RunnerAttestationError("runner_trust_schema_unsupported")
    config_id = _text(value["trust_config_id"], "runner_trust_config_id_invalid", 128)
    issued = _epoch(value["issued_at"], "runner_trust_issued_at_invalid")
    expires = _epoch(value["expires_at"], "runner_trust_expires_at_invalid")
    if (type(now_epoch) is not int or not issued <= now_epoch < expires or expires <= issued):
        raise RunnerAttestationError("runner_trust_not_current")

    repository = _object(value["repository"], {"id", "full_name"}, "runner_trust_repository_invalid")
    repo_id = _positive(repository["id"], "runner_trust_repository_id_invalid")
    repo_name = _text(repository["full_name"], "runner_trust_repository_name_invalid")
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo_name) is None:
        raise RunnerAttestationError("runner_trust_repository_name_invalid")

    workflow = _object(value["workflow"], {"id", "path", "sha256", "ref"},
                       "runner_trust_workflow_invalid")
    workflow_id = _positive(workflow["id"], "runner_trust_workflow_id_invalid")
    workflow_path = _text(workflow["path"], "runner_trust_workflow_path_invalid", 512)
    if not workflow_path.startswith(".github/workflows/") or not workflow_path.endswith((".yml", ".yaml")):
        raise RunnerAttestationError("runner_trust_workflow_path_invalid")
    workflow_digest = _digest(workflow["sha256"], "runner_trust_workflow_digest_invalid")
    workflow_ref = _text(workflow["ref"], "runner_trust_workflow_ref_invalid", 256)

    policy = _object(value["runner_policy"], {
        "provider", "allowed_image_digests", "require_ephemeral",
        "require_secure_boot", "require_tpm_quote", "require_image_measurement",
    }, "runner_trust_policy_invalid")
    provider = _text(policy["provider"], "runner_provider_invalid", 128)
    digests = policy["allowed_image_digests"]
    if (not isinstance(digests, list) or not digests
            or any(not isinstance(item, str) or HEX64.fullmatch(item) is None for item in digests)
            or len(set(digests)) != len(digests)):
        raise RunnerAttestationError("runner_allowed_image_digests_invalid")
    for field in ("require_ephemeral", "require_secure_boot",
                  "require_tpm_quote", "require_image_measurement"):
        if type(policy[field]) is not bool:
            raise RunnerAttestationError("runner_policy_boolean_invalid")

    max_age = _positive(value["max_attestation_age_seconds"], "runner_max_attestation_age_invalid")
    if max_age > MAX_ATTESTATION_AGE:
        raise RunnerAttestationError("runner_max_attestation_age_exceeds_limit")
    raw_keys = value["attestors"]
    if not isinstance(raw_keys, list) or not raw_keys:
        raise RunnerAttestationError("runner_attestors_required")
    keys: dict[str, RunnerAttestorKey] = {}
    seen_public: set[bytes] = set()
    for item in raw_keys:
        item = _object(item, {
            "key_id", "public_key_ed25519", "not_before", "not_after", "revoked_at",
        }, "runner_attestor_key_invalid")
        key_id = _text(item["key_id"], "runner_attestor_key_id_invalid", 128)
        if key_id in keys:
            raise RunnerAttestationError("runner_attestor_key_duplicate")
        encoded = _text(item["public_key_ed25519"], "runner_attestor_public_key_invalid", 128)
        try:
            public = base64.b64decode(encoded, validate=True)
        except ValueError as exc:
            raise RunnerAttestationError("runner_attestor_public_key_invalid") from exc
        if len(public) != 32 or base64.b64encode(public).decode("ascii") != encoded or public in seen_public:
            raise RunnerAttestationError("runner_attestor_public_key_invalid_or_duplicate")
        seen_public.add(public)
        before = _epoch(item["not_before"], "runner_attestor_not_before_invalid")
        after = _epoch(item["not_after"], "runner_attestor_not_after_invalid")
        revoked = item["revoked_at"]
        if revoked is not None:
            revoked = _epoch(revoked, "runner_attestor_revoked_at_invalid")
        if before >= after or (revoked is not None and revoked < before):
            raise RunnerAttestationError("runner_attestor_validity_invalid")
        keys[key_id] = RunnerAttestorKey(key_id, public, before, after, revoked)

    return RunnerAttestorTrust(
        config_id, actual, repo_id, repo_name, workflow_id, workflow_path,
        workflow_digest, workflow_ref, provider, frozenset(digests),
        policy["require_ephemeral"], policy["require_secure_boot"],
        policy["require_tpm_quote"], policy["require_image_measurement"],
        max_age, keys, issued, expires,
    )


def verify_runner_attestation(
    envelope_bytes: bytes,
    trust: RunnerAttestorTrust,
    expected: ExpectedRunnerExecution,
    *,
    now_epoch: int,
) -> RunnerAttestationResult:
    """Verify one independent attestor signature and exact execution bindings.

    The trusted attestor is responsible for platform-specific quote validation.
    This verifier accepts only its signed, explicit VERIFIED claims and records
    the evidence digest; it does not pretend to verify a TPM/TEE quote itself.
    """
    if not isinstance(trust, RunnerAttestorTrust):
        raise RunnerAttestationError("externally_pinned_runner_trust_required")
    if not isinstance(expected, ExpectedRunnerExecution):
        raise RunnerAttestationError("expected_execution_context_required")
    if type(now_epoch) is not int or not trust.issued_at <= now_epoch < trust.expires_at:
        raise RunnerAttestationError("runner_trust_not_current")
    envelope = _parse_canonical(
        envelope_bytes, maximum=MAX_ENVELOPE_BYTES, code="runner_dsse_envelope_invalid"
    )
    _object(envelope, {"payloadType", "payload", "signatures"}, "runner_dsse_envelope_fields_invalid")
    if envelope["payloadType"] != DSSE_PAYLOAD_TYPE:
        raise RunnerAttestationError("runner_dsse_payload_type_invalid")
    try:
        payload = base64.b64decode(envelope["payload"], validate=True)
    except (ValueError, TypeError) as exc:
        raise RunnerAttestationError("runner_dsse_payload_invalid") from exc
    if (not isinstance(envelope["payload"], str)
            or base64.b64encode(payload).decode("ascii") != envelope["payload"]
            or not payload or len(payload) > MAX_PAYLOAD_BYTES):
        raise RunnerAttestationError("runner_dsse_payload_invalid")
    signatures = envelope["signatures"]
    if not isinstance(signatures, list) or len(signatures) != 1:
        raise RunnerAttestationError("runner_dsse_requires_one_designated_attestor")
    signature_item = _object(signatures[0], {"keyid", "sig"}, "runner_dsse_signature_invalid")
    key_id = _text(signature_item["keyid"], "runner_dsse_key_id_invalid", 128)
    key = trust.attestors.get(key_id)
    if key is None:
        raise RunnerAttestationError("runner_attestor_not_trusted")
    try:
        signature = base64.b64decode(signature_item["sig"], validate=True)
    except (ValueError, TypeError) as exc:
        raise RunnerAttestationError("runner_dsse_signature_encoding_invalid") from exc
    if not isinstance(signature_item["sig"], str) or base64.b64encode(signature).decode("ascii") != signature_item["sig"]:
        raise RunnerAttestationError("runner_dsse_signature_encoding_invalid")
    try:
        Ed25519PublicKey.from_public_bytes(key.public_key).verify(
            signature, _pae(DSSE_PAYLOAD_TYPE, payload)
        )
    except (InvalidSignature, ValueError) as exc:
        raise RunnerAttestationError("runner_dsse_signature_invalid") from exc

    statement = _parse_canonical(payload, maximum=MAX_PAYLOAD_BYTES,
                                 code="runner_attestation_statement_invalid")
    _object(statement, {"_type", "subject", "predicateType", "predicate"},
            "runner_attestation_statement_fields_invalid")
    if statement["_type"] != STATEMENT_TYPE or statement["predicateType"] != PREDICATE_TYPE:
        raise RunnerAttestationError("runner_attestation_statement_type_invalid")
    subjects = statement["subject"]
    if not isinstance(subjects, list) or len(subjects) != 1:
        raise RunnerAttestationError("runner_attestation_subject_invalid")
    subject = _object(subjects[0], {"name", "digest"}, "runner_attestation_subject_invalid")
    digest_obj = _object(subject["digest"], {"sha256"}, "runner_attestation_subject_digest_invalid")
    if (not isinstance(expected.subject_sha256, str)
            or HEX64.fullmatch(expected.subject_sha256) is None
            or not isinstance(expected.subject_name, str) or not expected.subject_name
            or subject["name"] != expected.subject_name
            or digest_obj["sha256"] != expected.subject_sha256
            or not isinstance(digest_obj["sha256"], str)
            or HEX64.fullmatch(digest_obj["sha256"]) is None):
        raise RunnerAttestationError("runner_attestation_subject_binding_mismatch")

    predicate_fields = {
        "attestation_id", "issued_at", "expires_at", "repository_id",
        "repository_full_name", "workflow_id", "workflow_path", "workflow_sha256",
        "workflow_ref", "workflow_sha", "run_id", "run_attempt", "job_id",
        "source_revision", "challenge_nonce", "runner_provider", "runner_identity",
        "runner_ephemeral", "runner_image_digest", "measurement_evidence_sha256",
        "measurement_verifier_id", "measurement_verifier_version",
        "measurement_verdict", "secure_boot_verified", "tpm_quote_verified",
        "image_measurement_verified", "nonce_bound",
    }
    p = _object(statement["predicate"], predicate_fields, "runner_attestation_predicate_invalid")
    attestation_id = _text(p["attestation_id"], "runner_attestation_id_invalid", 128)
    issued = _epoch(p["issued_at"], "runner_attestation_issued_at_invalid")
    expires = _epoch(p["expires_at"], "runner_attestation_expires_at_invalid")
    if (issued > now_epoch or expires <= now_epoch or expires <= issued
            or expires - issued > trust.max_attestation_age_seconds
            or now_epoch - issued > trust.max_attestation_age_seconds):
        raise RunnerAttestationError("runner_attestation_time_invalid")
    if not key.not_before <= issued < key.not_after or not key.not_before <= now_epoch < key.not_after:
        raise RunnerAttestationError("runner_attestor_key_outside_validity")
    if key.revoked_at is not None and now_epoch >= key.revoked_at:
        raise RunnerAttestationError("runner_attestor_key_revoked")

    expected_values = {
        "repository_id": expected.repository_id,
        "repository_full_name": expected.repository_full_name,
        "workflow_id": expected.workflow_id,
        "workflow_path": expected.workflow_path,
        "workflow_ref": expected.workflow_ref,
        "workflow_sha": expected.workflow_sha,
        "run_id": expected.run_id,
        "run_attempt": expected.run_attempt,
        "job_id": expected.job_id,
        "source_revision": expected.source_revision,
        "challenge_nonce": expected.challenge_nonce,
    }
    for field, value in expected_values.items():
        if p[field] != value:
            raise RunnerAttestationError("runner_attestation_execution_binding_mismatch")
    if (expected.repository_id != trust.repository_id
            or expected.repository_full_name != trust.repository_full_name
            or expected.workflow_id != trust.workflow_id
            or expected.workflow_path != trust.workflow_path
            or expected.workflow_ref != trust.workflow_ref):
        raise RunnerAttestationError("runner_execution_not_in_external_allowlist")
    if p["workflow_sha256"] != trust.workflow_sha256:
        raise RunnerAttestationError("runner_workflow_digest_not_trusted")
    if not isinstance(expected.workflow_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", expected.workflow_sha):
        raise RunnerAttestationError("runner_expected_workflow_revision_invalid")
    if not isinstance(expected.source_revision, str) or not re.fullmatch(r"[0-9a-f]{40}", expected.source_revision):
        raise RunnerAttestationError("runner_expected_source_revision_invalid")
    if not isinstance(expected.challenge_nonce, str) or HEX64.fullmatch(expected.challenge_nonce) is None:
        raise RunnerAttestationError("runner_challenge_nonce_invalid")
    if type(expected.run_id) is not int or expected.run_id < 1 or type(expected.run_attempt) is not int or expected.run_attempt < 1:
        raise RunnerAttestationError("runner_expected_run_identity_invalid")
    if type(expected.repository_id) is not int or expected.repository_id < 1 or type(expected.workflow_id) is not int or expected.workflow_id < 1:
        raise RunnerAttestationError("runner_expected_repository_or_workflow_invalid")
    if not isinstance(expected.job_id, str) or not expected.job_id:
        raise RunnerAttestationError("runner_expected_job_id_invalid")

    if p["runner_provider"] != trust.runner_provider:
        raise RunnerAttestationError("runner_provider_not_trusted")
    runner_identity = _text(p["runner_identity"], "runner_identity_invalid", 512)
    if type(p["runner_ephemeral"]) is not bool or (trust.require_ephemeral and not p["runner_ephemeral"]):
        raise RunnerAttestationError("runner_ephemeral_requirement_failed")
    image_digest = _digest(p["runner_image_digest"], "runner_image_digest_invalid")
    if image_digest not in trust.allowed_image_digests:
        raise RunnerAttestationError("runner_image_digest_not_allowlisted")
    evidence_digest = _digest(p["measurement_evidence_sha256"], "runner_measurement_evidence_digest_invalid")
    verifier_id = _text(p["measurement_verifier_id"], "runner_measurement_verifier_id_invalid", 128)
    verifier_version = _text(p["measurement_verifier_version"], "runner_measurement_verifier_version_invalid", 128)
    if p["measurement_verdict"] != "VERIFIED":
        raise RunnerAttestationError("runner_measurement_verdict_not_verified")
    for field, required in (
        ("secure_boot_verified", trust.require_secure_boot),
        ("tpm_quote_verified", trust.require_tpm_quote),
        ("image_measurement_verified", trust.require_image_measurement),
        ("nonce_bound", True),
    ):
        if type(p[field]) is not bool or (required and not p[field]):
            raise RunnerAttestationError("runner_measurement_claim_failed")
    return RunnerAttestationResult(
        "RUNNER_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED",
        key_id, trust.trust_config_id, trust.digest, attestation_id,
        trust.runner_provider, runner_identity, image_digest, evidence_digest,
        verifier_id, verifier_version, issued, expires,
        expected.subject_name, expected.subject_sha256,
    )
