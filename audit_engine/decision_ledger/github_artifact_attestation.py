"""GitHub-native artifact-attestation verification.

The GitHub CLI performs cryptographic Sigstore/certificate/transparency-log
verification. This adapter adds fail-closed policy checks around that result.
It verifies artifact provenance only; it does not attest runner hardware,
validate test truth, authorize execution, or grant repository-write authority.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from typing import Any, Callable, Mapping

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GIT_SHA = re.compile(r"^[0-9a-f]{40}$")
_MAX_OUTPUT_BYTES = 4_000_000
_MAX_SUBJECT_BYTES = 16_000_000
_MAX_ATTESTATIONS = 30
_DEFAULT_PREDICATE = "https://slsa.dev/provenance/v1"
_MIN_GH_CLI_VERSION = (2, 102, 0)


class GitHubArtifactAttestationError(ValueError):
    """GitHub artifact attestation is missing, invalid, or policy-mismatched."""


@dataclass(frozen=True)
class ExpectedGitHubAttestation:
    repository: str
    signer_workflow: str
    source_digest: str
    source_ref: str
    subject_sha256: str
    predicate_type: str = _DEFAULT_PREDICATE

    def __post_init__(self) -> None:
        if (not isinstance(self.repository, str)
                or re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", self.repository) is None):
            raise ValueError("github_attestation_repository_invalid")
        expected_prefix = self.repository + "/.github/workflows/"
        if (not isinstance(self.signer_workflow, str)
                or not self.signer_workflow.startswith(expected_prefix)
                or self.signer_workflow.endswith("/")
                or ".." in self.signer_workflow.split("/")):
            raise ValueError("github_attestation_signer_workflow_invalid")
        if not isinstance(self.source_digest, str) or _GIT_SHA.fullmatch(self.source_digest) is None:
            raise ValueError("github_attestation_source_digest_invalid")
        if (not isinstance(self.source_ref, str) or not self.source_ref
                or self.source_ref.strip() != self.source_ref
                or not self.source_ref.startswith(("refs/heads/", "refs/tags/"))):
            raise ValueError("github_attestation_source_ref_invalid")
        if not isinstance(self.subject_sha256, str) or _SHA256.fullmatch(self.subject_sha256) is None:
            raise ValueError("github_attestation_subject_digest_invalid")
        if (not isinstance(self.predicate_type, str) or not self.predicate_type
                or self.predicate_type.strip() != self.predicate_type):
            raise ValueError("github_attestation_predicate_type_invalid")


@dataclass(frozen=True)
class GitHubArtifactAttestationResult:
    disposition: str
    repository: str
    signer_workflow: str
    source_digest: str
    source_ref: str
    subject_sha256: str
    predicate_type: str
    verified_attestation_count: int


def _reject_duplicate_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise GitHubArtifactAttestationError("github_attestation_json_duplicate_key")
        value[key] = item
    return value


def _parse_verified_output(raw: str, expected: ExpectedGitHubAttestation) -> int:
    if not isinstance(raw, str) or not raw or len(raw.encode("utf-8")) > _MAX_OUTPUT_BYTES:
        raise GitHubArtifactAttestationError("github_attestation_cli_output_invalid")
    try:
        entries = json.loads(raw, object_pairs_hook=_reject_duplicate_pairs)
    except GitHubArtifactAttestationError:
        raise
    except (json.JSONDecodeError, UnicodeError, ValueError) as exc:
        raise GitHubArtifactAttestationError("github_attestation_cli_json_invalid") from exc
    if not isinstance(entries, list) or not 1 <= len(entries) <= _MAX_ATTESTATIONS:
        raise GitHubArtifactAttestationError("github_attestation_result_count_invalid")

    matching = 0
    for entry in entries:
        if not isinstance(entry, Mapping):
            raise GitHubArtifactAttestationError("github_attestation_result_entry_invalid")
        result = entry.get("verificationResult")
        if not isinstance(result, Mapping):
            raise GitHubArtifactAttestationError("github_attestation_verification_result_missing")
        signature = result.get("signature")
        certificate = signature.get("certificate") if isinstance(signature, Mapping) else None
        timestamps = result.get("verifiedTimestamps")
        statement = result.get("statement")
        if not isinstance(certificate, Mapping) or not certificate:
            raise GitHubArtifactAttestationError("github_attestation_verified_certificate_missing")
        if not isinstance(timestamps, list) or not timestamps:
            raise GitHubArtifactAttestationError("github_attestation_verified_timestamp_missing")
        if not isinstance(statement, Mapping):
            raise GitHubArtifactAttestationError("github_attestation_statement_missing")
        if statement.get("predicateType") != expected.predicate_type:
            raise GitHubArtifactAttestationError("github_attestation_predicate_type_mismatch")
        subjects = statement.get("subject")
        if not isinstance(subjects, list) or not subjects:
            raise GitHubArtifactAttestationError("github_attestation_subject_missing")
        found = False
        for subject in subjects:
            if not isinstance(subject, Mapping):
                continue
            digest = subject.get("digest")
            if isinstance(digest, Mapping) and digest.get("sha256") == expected.subject_sha256:
                found = True
                break
        if found:
            matching += 1
    if matching == 0:
        raise GitHubArtifactAttestationError("github_attestation_subject_digest_mismatch")
    return matching


def verify_github_artifact_attestation(
    subject_path: str | os.PathLike[str],
    expected: ExpectedGitHubAttestation,
    *,
    gh_executable: str = "gh",
    timeout_seconds: int = 90,
    runner: Callable[..., Any] = subprocess.run,
) -> GitHubArtifactAttestationResult:
    """Verify a local subject using GitHub CLI and enforce exact source policy.

    The CLI fetches attestations from GitHub's API (no offline bundle is passed),
    validates Sigstore material and certificate identity, and enforces repository,
    signer workflow, source commit, source ref, and predicate constraints.
    """
    if not isinstance(expected, ExpectedGitHubAttestation):
        raise GitHubArtifactAttestationError("github_attestation_expectation_invalid")
    if not isinstance(gh_executable, str) or not gh_executable.strip():
        raise GitHubArtifactAttestationError("github_attestation_cli_executable_invalid")
    if type(timeout_seconds) is not int or not 1 <= timeout_seconds <= 300:
        raise GitHubArtifactAttestationError("github_attestation_timeout_invalid")
    try:
        raw_path = Path(subject_path)
        info = raw_path.lstat()
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
            raise GitHubArtifactAttestationError("github_attestation_subject_not_regular_file")
        if info.st_size < 1 or info.st_size > _MAX_SUBJECT_BYTES:
            raise GitHubArtifactAttestationError("github_attestation_subject_size_invalid")
        path = raw_path.resolve(strict=True)
        with path.open("rb") as stream:
            payload = stream.read(_MAX_SUBJECT_BYTES + 1)
        if len(payload) > _MAX_SUBJECT_BYTES:
            raise GitHubArtifactAttestationError("github_attestation_subject_size_invalid")
        digest = hashlib.sha256(payload).hexdigest()
    except GitHubArtifactAttestationError:
        raise
    except (OSError, TypeError, ValueError) as exc:
        raise GitHubArtifactAttestationError("github_attestation_subject_unavailable") from exc
    if digest != expected.subject_sha256:
        raise GitHubArtifactAttestationError("github_attestation_local_subject_digest_mismatch")

    try:
        version_result = runner(
            [gh_executable, "version"], capture_output=True, text=True,
            timeout=timeout_seconds, check=False, shell=False,
        )
    except FileNotFoundError as exc:
        raise GitHubArtifactAttestationError("github_attestation_cli_not_found") from exc
    except subprocess.TimeoutExpired as exc:
        raise GitHubArtifactAttestationError("github_attestation_cli_timeout") from exc
    except OSError as exc:
        raise GitHubArtifactAttestationError("github_attestation_cli_execution_failed") from exc
    if getattr(version_result, "returncode", None) != 0:
        raise GitHubArtifactAttestationError("github_attestation_cli_version_query_failed")
    version_text = getattr(version_result, "stdout", "")
    version_match = re.search(r"\\bgh version (\\d+)\\.(\\d+)\\.(\\d+)", version_text)
    if version_match is None or tuple(map(int, version_match.groups())) < _MIN_GH_CLI_VERSION:
        raise GitHubArtifactAttestationError("github_attestation_cli_version_unsupported")

    command = [
        gh_executable, "attestation", "verify", str(path),
        "--repo", expected.repository,
        "--signer-workflow", expected.signer_workflow,
        "--source-digest", expected.source_digest,
        "--source-ref", expected.source_ref,
        "--predicate-type", expected.predicate_type,
        "--cert-oidc-issuer", "https://token.actions.githubusercontent.com",
        "--deny-self-hosted-runners",
        "--format", "json",
    ]
    try:
        completed = runner(
            command, capture_output=True, text=True, timeout=timeout_seconds,
            check=False, shell=False,
        )
    except FileNotFoundError as exc:
        raise GitHubArtifactAttestationError("github_attestation_cli_not_found") from exc
    except subprocess.TimeoutExpired as exc:
        raise GitHubArtifactAttestationError("github_attestation_cli_timeout") from exc
    except OSError as exc:
        raise GitHubArtifactAttestationError("github_attestation_cli_execution_failed") from exc
    if getattr(completed, "returncode", None) != 0:
        raise GitHubArtifactAttestationError("github_attestation_cli_verification_failed")
    stdout = getattr(completed, "stdout", None)
    count = _parse_verified_output(stdout, expected)
    return GitHubArtifactAttestationResult(
        disposition="GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED",
        repository=expected.repository,
        signer_workflow=expected.signer_workflow,
        source_digest=expected.source_digest,
        source_ref=expected.source_ref,
        subject_sha256=digest,
        predicate_type=expected.predicate_type,
        verified_attestation_count=count,
    )
