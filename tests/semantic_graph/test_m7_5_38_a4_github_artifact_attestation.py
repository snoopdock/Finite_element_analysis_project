from __future__ import annotations

import hashlib
import json
import subprocess

import pytest

from audit_engine.decision_ledger.github_artifact_attestation import (
    ExpectedGitHubAttestation,
    GitHubArtifactAttestationError,
    verify_github_artifact_attestation,
)

REPO = "snoopdock/Finite_element_analysis_project"
WORKFLOW = REPO + "/.github/workflows/m7_5_38_a4_evidence_bundle_conformance.yml"
SOURCE = "a" * 40
REF = "refs/heads/stage1/section-uuids"
PAYLOAD = b'{"schema":"ae-a4-receipt/v1","result":"passed"}\n'
DIGEST = hashlib.sha256(PAYLOAD).hexdigest()


def expected(**changes):
    values = dict(
        repository=REPO,
        signer_workflow=WORKFLOW,
        source_digest=SOURCE,
        source_ref=REF,
        subject_sha256=DIGEST,
    )
    values.update(changes)
    return ExpectedGitHubAttestation(**values)


def verified_output(*, digest=DIGEST, predicate="https://slsa.dev/provenance/v1",
                    certificate=True, timestamps=True):
    result = {
        "signature": {"certificate": {"subjectAlternativeName": "https://github.com/" + REPO}},
        "verifiedTimestamps": [{"kind": "rekor"}] if timestamps else [],
        "statement": {
            "predicateType": predicate,
            "subject": [{"name": "a4-conformance-receipt.json", "digest": {"sha256": digest}}],
            "predicate": {},
        },
    }
    if not certificate:
        result["signature"] = {"certificate": {}}
    return json.dumps([{"verificationResult": result}])


def test_verifies_github_attestation_with_exact_policy_arguments(tmp_path):
    subject = tmp_path / "a4-conformance-receipt.json"
    subject.write_bytes(PAYLOAD)
    calls = []

    def fake_runner(command, **kwargs):
        calls.append((command, kwargs))
        if command[-1] == "version":
            return subprocess.CompletedProcess(command, 0, "gh version 2.105.0 (2026-11-17)", "")
        return subprocess.CompletedProcess(command, 0, verified_output(), "")

    result = verify_github_artifact_attestation(subject, expected(), runner=fake_runner)
    assert result.disposition == "GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED"
    assert result.subject_sha256 == DIGEST
    assert result.verified_attestation_count == 1
    command, kwargs = calls[1]
    assert command == [
        "gh", "attestation", "verify", str(subject.resolve()),
        "--repo", REPO, "--signer-workflow", WORKFLOW,
        "--source-digest", SOURCE, "--source-ref", REF,
        "--predicate-type", "https://slsa.dev/provenance/v1",
        "--cert-oidc-issuer", "https://token.actions.githubusercontent.com",
        "--deny-self-hosted-runners",
        "--format", "json",
    ]
    assert kwargs["shell"] is False
    assert kwargs["check"] is False
    assert calls[0][0] == ["gh", "version"]


def test_rejects_local_subject_digest_change_before_cli(tmp_path):
    subject = tmp_path / "receipt.json"
    subject.write_bytes(b"changed")
    called = False

    def fake_runner(*args, **kwargs):
        nonlocal called
        called = True

    with pytest.raises(GitHubArtifactAttestationError, match="local_subject_digest_mismatch"):
        verify_github_artifact_attestation(subject, expected(), runner=fake_runner)
    assert called is False


def test_rejects_nonzero_cli_exit(tmp_path):
    subject = tmp_path / "receipt.json"
    subject.write_bytes(PAYLOAD)

    def fake_runner(command, **kwargs):
        if command[-1] == "version":
            return subprocess.CompletedProcess(command, 0, "gh version 2.105.0", "")
        return subprocess.CompletedProcess(command, 1, "", "verification failed")

    with pytest.raises(GitHubArtifactAttestationError, match="cli_verification_failed"):
        verify_github_artifact_attestation(subject, expected(), runner=fake_runner)


@pytest.mark.parametrize("output,error", [
    ("not-json", "cli_json_invalid"),
    ("{}", "result_count_invalid"),
    ("[]", "result_count_invalid"),
    (verified_output(digest="b" * 64), "subject_digest_mismatch"),
    (verified_output(predicate="https://example.invalid/predicate"), "predicate_type_mismatch"),
    (verified_output(certificate=False), "verified_certificate_missing"),
    (verified_output(timestamps=False), "verified_timestamp_missing"),
])
def test_rejects_unusable_or_mismatched_cli_verification_output(tmp_path, output, error):
    subject = tmp_path / "receipt.json"
    subject.write_bytes(PAYLOAD)

    def fake_runner(command, **kwargs):
        if command[-1] == "version":
            return subprocess.CompletedProcess(command, 0, "gh version 2.105.0", "")
        return subprocess.CompletedProcess(command, 0, output, "")

    with pytest.raises(GitHubArtifactAttestationError, match=error):
        verify_github_artifact_attestation(subject, expected(), runner=fake_runner)


def test_rejects_symlink_subject(tmp_path):
    actual = tmp_path / "actual.json"
    actual.write_bytes(PAYLOAD)
    link = tmp_path / "linked.json"
    link.symlink_to(actual)
    with pytest.raises(GitHubArtifactAttestationError, match="subject_not_regular_file"):
        verify_github_artifact_attestation(link, expected(), runner=lambda *a, **k: None)


def test_rejects_duplicate_json_keys(tmp_path):
    subject = tmp_path / "receipt.json"
    subject.write_bytes(PAYLOAD)
    output = '[{"verificationResult":{},"verificationResult":{}}]'

    def fake_runner(command, **kwargs):
        if command[-1] == "version":
            return subprocess.CompletedProcess(command, 0, "gh version 2.105.0", "")
        return subprocess.CompletedProcess(command, 0, output, "")

    with pytest.raises(GitHubArtifactAttestationError, match="json_duplicate_key"):
        verify_github_artifact_attestation(subject, expected(), runner=fake_runner)


def test_rejects_invalid_expectation_and_timeout():
    with pytest.raises(ValueError, match="source_digest_invalid"):
        expected(source_digest="not-a-git-sha")
    with pytest.raises(GitHubArtifactAttestationError, match="timeout_invalid"):
        verify_github_artifact_attestation(
            "/missing", expected(), timeout_seconds=0, runner=lambda *a, **k: None
        )


def test_rejects_gh_cli_versions_with_known_signer_identity_policy_bugs(tmp_path):
    subject = tmp_path / "receipt.json"
    subject.write_bytes(PAYLOAD)
    calls = []

    def fake_runner(command, **kwargs):
        calls.append(command)
        return subprocess.CompletedProcess(command, 0, "gh version 2.101.0", "")

    with pytest.raises(GitHubArtifactAttestationError, match="cli_version_unsupported"):
        verify_github_artifact_attestation(subject, expected(), runner=fake_runner)
    assert calls == [["gh", "version"]]
