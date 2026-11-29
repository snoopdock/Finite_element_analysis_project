from __future__ import annotations

import base64
import hashlib
import json

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.decision_ledger.runner_attestation import (
    DSSE_PAYLOAD_TYPE, PREDICATE_TYPE, STATEMENT_TYPE,
    ExpectedRunnerExecution, RunnerAttestationError,
    load_runner_attestor_trust, verify_runner_attestation,
)

NOW = 1_800_000_000
REPO = "snoopdock/Finite_element_analysis_project"
REPO_ID = 1346375418
WORKFLOW_ID = 434614366
WORKFLOW_PATH = ".github/workflows/m7_5_38_a4_evidence_bundle_conformance.yml"
WORKFLOW_SHA = "a" * 40
SOURCE_SHA = "b" * 40
RUN_ID = 987654321
RUN_ATTEMPT = 2
JOB_ID = "evidence-structure"
NONCE = "c" * 64
SUBJECT_NAME = "a4-evidence-bundle.zip"
SUBJECT_DIGEST = "d" * 64
IMAGE_DIGEST = "e" * 64
EVIDENCE_DIGEST = "f" * 64
KEY_ID = "independent-attestor-key-0001"


def canonical(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False,
                       separators=(",", ":"), allow_nan=False) + "\n").encode()


def pae(payload_type, payload):
    t = payload_type.encode()
    return b"DSSEv1 " + str(len(t)).encode() + b" " + t + b" " + str(len(payload)).encode() + b" " + payload


def fixture():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    trust_value = {
        "schema_version": "ae-ledger/runner-attestor-trust/v1",
        "trust_config_id": "runner-trust-config-0001",
        "issued_at": NOW - 1000,
        "expires_at": NOW + 10000,
        "repository": {"id": REPO_ID, "full_name": REPO},
        "workflow": {
            "id": WORKFLOW_ID, "path": WORKFLOW_PATH,
            "sha256": hashlib.sha256(b"trusted workflow bytes").hexdigest(),
            "ref": "refs/heads/stage1/section-uuids",
        },
        "runner_policy": {
            "provider": "trusted-ephemeral-vm-provider",
            "allowed_image_digests": [IMAGE_DIGEST],
            "require_ephemeral": True,
            "require_secure_boot": True,
            "require_tpm_quote": True,
            "require_image_measurement": True,
        },
        "attestors": [{
            "key_id": KEY_ID,
            "public_key_ed25519": base64.b64encode(public).decode(),
            "not_before": NOW - 2000,
            "not_after": NOW + 20000,
            "revoked_at": None,
        }],
        "max_attestation_age_seconds": 3600,
    }
    trust_raw = canonical(trust_value)
    trust = load_runner_attestor_trust(
        trust_raw, expected_sha256=hashlib.sha256(trust_raw).hexdigest(),
        now_epoch=NOW)
    expected = ExpectedRunnerExecution(
        repository_id=REPO_ID, repository_full_name=REPO,
        workflow_id=WORKFLOW_ID, workflow_path=WORKFLOW_PATH,
        workflow_ref="refs/heads/stage1/section-uuids",
        workflow_sha=WORKFLOW_SHA, run_id=RUN_ID, run_attempt=RUN_ATTEMPT,
        job_id=JOB_ID, source_revision=SOURCE_SHA, challenge_nonce=NONCE,
        subject_name=SUBJECT_NAME, subject_sha256=SUBJECT_DIGEST,
    )
    predicate = {
        "attestation_id": "runner-attestation-0001",
        "issued_at": NOW - 30,
        "expires_at": NOW + 300,
        "repository_id": REPO_ID,
        "repository_full_name": REPO,
        "workflow_id": WORKFLOW_ID,
        "workflow_path": WORKFLOW_PATH,
        "workflow_sha256": trust.workflow_sha256,
        "workflow_ref": expected.workflow_ref,
        "workflow_sha": WORKFLOW_SHA,
        "run_id": RUN_ID,
        "run_attempt": RUN_ATTEMPT,
        "job_id": JOB_ID,
        "source_revision": SOURCE_SHA,
        "challenge_nonce": NONCE,
        "runner_provider": "trusted-ephemeral-vm-provider",
        "runner_identity": "vm-instance-7f3a",
        "runner_ephemeral": True,
        "runner_image_digest": IMAGE_DIGEST,
        "measurement_evidence_sha256": EVIDENCE_DIGEST,
        "measurement_verifier_id": "remote-attestation-verifier",
        "measurement_verifier_version": "3.2.1",
        "measurement_verdict": "VERIFIED",
        "secure_boot_verified": True,
        "tpm_quote_verified": True,
        "image_measurement_verified": True,
        "nonce_bound": True,
    }
    statement = {
        "_type": STATEMENT_TYPE,
        "subject": [{"name": SUBJECT_NAME, "digest": {"sha256": SUBJECT_DIGEST}}],
        "predicateType": PREDICATE_TYPE,
        "predicate": predicate,
    }
    return private, trust_raw, trust, expected, statement


def envelope(private, statement):
    payload = canonical(statement)
    signature = private.sign(pae(DSSE_PAYLOAD_TYPE, payload))
    return canonical({
        "payloadType": DSSE_PAYLOAD_TYPE,
        "payload": base64.b64encode(payload).decode(),
        "signatures": [{"keyid": KEY_ID, "sig": base64.b64encode(signature).decode()}],
    })


def verify(private, trust, expected, statement, now=NOW):
    return verify_runner_attestation(
        envelope(private, statement), trust, expected, now_epoch=now)


def test_verifies_independent_attestor_and_exact_execution_binding():
    private, _, trust, expected, statement = fixture()
    result = verify(private, trust, expected, statement)
    assert result.disposition == "RUNNER_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED"
    assert result.attestor_key_id == KEY_ID
    assert result.runner_image_digest == IMAGE_DIGEST
    assert result.subject_sha256 == SUBJECT_DIGEST


def test_rejects_wrong_attestor_signature():
    private, _, trust, expected, statement = fixture()
    impostor = Ed25519PrivateKey.generate()
    with pytest.raises(RunnerAttestationError, match="signature_invalid"):
        verify_runner_attestation(envelope(impostor, statement), trust, expected, now_epoch=NOW)


def test_rejects_untrusted_attestor_key_id():
    private, _, trust, expected, statement = fixture()
    raw = envelope(private, statement)
    value = json.loads(raw)
    value["signatures"][0]["keyid"] = "untrusted-key-0001"
    # The payload signature remains valid but the signer is not externally pinned.
    raw = canonical(value)
    with pytest.raises(RunnerAttestationError, match="attestor_not_trusted"):
        verify_runner_attestation(raw, trust, expected, now_epoch=NOW)


@pytest.mark.parametrize("field,value", [
    ("repository_id", REPO_ID + 1),
    ("workflow_id", WORKFLOW_ID + 1),
    ("workflow_path", ".github/workflows/untrusted.yml"),
    ("workflow_sha", "9" * 40),
    ("run_id", RUN_ID + 1),
    ("run_attempt", RUN_ATTEMPT + 1),
    ("job_id", "another-job"),
    ("source_revision", "8" * 40),
    ("challenge_nonce", "7" * 64),
])
def test_rejects_execution_context_substitution(field, value):
    private, _, trust, expected, statement = fixture()
    statement["predicate"][field] = value
    with pytest.raises(RunnerAttestationError, match="execution_binding_mismatch"):
        verify(private, trust, expected, statement)


def test_rejects_replay_against_different_expected_nonce():
    private, _, trust, expected, statement = fixture()
    from dataclasses import replace
    other = replace(expected, challenge_nonce="9" * 64)
    with pytest.raises(RunnerAttestationError, match="execution_binding_mismatch"):
        verify_runner_attestation(envelope(private, statement), trust, other, now_epoch=NOW)


def test_rejects_wrong_artifact_subject_or_digest():
    private, _, trust, expected, statement = fixture()
    statement["subject"][0]["digest"]["sha256"] = "9" * 64
    with pytest.raises(RunnerAttestationError, match="subject_binding_mismatch"):
        verify(private, trust, expected, statement)


@pytest.mark.parametrize("field,value,match", [
    ("runner_provider", "untrusted-provider", "runner_provider_not_trusted"),
    ("runner_image_digest", "9" * 64, "runner_image_digest_not_allowlisted"),
    ("runner_ephemeral", False, "runner_ephemeral_requirement_failed"),
    ("secure_boot_verified", False, "runner_measurement_claim_failed"),
    ("tpm_quote_verified", False, "runner_measurement_claim_failed"),
    ("image_measurement_verified", False, "runner_measurement_claim_failed"),
    ("measurement_verdict", "UNVERIFIED", "runner_measurement_verdict_not_verified"),
    ("nonce_bound", False, "runner_measurement_claim_failed"),
])
def test_rejects_untrusted_or_unverified_runner_measurements(field, value, match):
    private, _, trust, expected, statement = fixture()
    statement["predicate"][field] = value
    with pytest.raises(RunnerAttestationError, match=match):
        # Re-sign to test semantic rejection, not merely signature rejection.
        verify_runner_attestation(envelope(private, statement), trust, expected, now_epoch=NOW)


def test_rejects_expired_or_over_age_attestation():
    private, _, trust, expected, statement = fixture()
    statement["predicate"]["issued_at"] = NOW - 4000
    statement["predicate"]["expires_at"] = NOW + 100
    with pytest.raises(RunnerAttestationError, match="time_invalid"):
        verify(private, trust, expected, statement)


def test_rejects_revoked_attestor():
    private, trust_raw, trust, expected, statement = fixture()
    value = json.loads(trust_raw)
    value["attestors"][0]["revoked_at"] = NOW - 1
    raw = canonical(value)
    revoked = load_runner_attestor_trust(
        raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)
    with pytest.raises(RunnerAttestationError, match="key_revoked"):
        verify(private, revoked, expected, statement)


def test_rejects_tampered_or_unpinned_trust_configuration():
    _, trust_raw, _, _, _ = fixture()
    with pytest.raises(RunnerAttestationError, match="digest_pin_mismatch"):
        load_runner_attestor_trust(
            trust_raw, expected_sha256="0" * 64, now_epoch=NOW)


def test_rejects_noncanonical_envelope_and_multiple_signatures():
    private, _, trust, expected, statement = fixture()
    valid = json.loads(envelope(private, statement))
    multiple = dict(valid)
    multiple["signatures"] = valid["signatures"] * 2
    with pytest.raises(RunnerAttestationError, match="requires_one_designated_attestor"):
        verify_runner_attestation(canonical(multiple), trust, expected, now_epoch=NOW)
    noncanonical = json.dumps(valid).encode()
    with pytest.raises(RunnerAttestationError, match="not_canonical"):
        verify_runner_attestation(noncanonical, trust, expected, now_epoch=NOW)


def test_expired_external_runner_trust_fails_closed():
    _, trust_raw, _, _, _ = fixture()
    value = json.loads(trust_raw)
    value["expires_at"] = NOW
    raw = canonical(value)
    with pytest.raises(RunnerAttestationError, match="not_current"):
        load_runner_attestor_trust(
            raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)
