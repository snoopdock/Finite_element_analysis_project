"""Read-only GitHub Actions provenance checks for untrusted evidence bundles.

This module authenticates GitHub run/workflow/artifact-archive provenance only.
It does not validate approval signatures, signer roles, ledger state, or runner
identity and therefore never returns AUTHENTICATED/AUTHORIZED/WRITE_READY.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re
from typing import Any, Mapping

import requests

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GIT_SHA = re.compile(r"^[0-9a-f]{40}$")


class GitHubProvenanceError(ValueError):
    """Independent GitHub metadata or artifact bytes fail provenance checks."""


@dataclass(frozen=True)
class TrustedWorkflow:
    workflow_id: int
    path: str
    sha256: str
    branch: str

    def __post_init__(self) -> None:
        if type(self.workflow_id) is not int or self.workflow_id < 1:
            raise ValueError("trusted_workflow_id_invalid")
        if not isinstance(self.path, str) or not self.path.startswith(".github/workflows/"):
            raise ValueError("trusted_workflow_path_invalid")
        if not isinstance(self.sha256, str) or _SHA256.fullmatch(self.sha256) is None:
            raise ValueError("trusted_workflow_digest_invalid")
        if not isinstance(self.branch, str) or not self.branch:
            raise ValueError("trusted_workflow_branch_invalid")


@dataclass(frozen=True)
class GitHubProvenanceResult:
    disposition: str
    repository_id: int
    run_id: int
    run_attempt: int
    source_revision: str
    workflow_file_sha256: str
    artifact_archive_digests: Mapping[int, str]


class GitHubReadOnlyEvidenceSource:
    """Bounded read-only GitHub API client; never accepts caller-supplied URLs."""

    def __init__(
        self, *, repository: str, timeout: int = 20, max_pages: int = 20,
        max_archive_bytes: int = 100_000_000,
        token: str | None = None,
        session: requests.Session | None = None,
    ) -> None:
        if not isinstance(repository, str) or repository.count("/") != 1:
            raise ValueError("repository_must_be_owner_slash_name")
        if type(timeout) is not int or timeout < 1:
            raise ValueError("timeout_invalid")
        if type(max_pages) is not int or not 1 <= max_pages <= 100:
            raise ValueError("max_pages_invalid")
        if type(max_archive_bytes) is not int or max_archive_bytes < 1:
            raise ValueError("max_archive_bytes_invalid")
        self.repository = repository
        self.api = "https://api.github.com/repos/" + repository
        self.timeout = timeout
        self.max_pages = max_pages
        self.max_archive_bytes = max_archive_bytes
        if token is not None and (not isinstance(token, str) or not token.strip()):
            raise ValueError("github_token_invalid")
        self.token = token
        self.session = session or requests.Session()
        # This public-repository source is deliberately anonymous. Do not let
        # an injected Session smuggle credentials into API or redirect calls.
        self.session.auth = None
        self.session.headers.pop("Authorization", None)
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "AE-32C-read-only-provenance-validator",
        })

    def _get(self, url: str, *, binary: bool = False) -> Any:
        if not isinstance(url, str) or not (
            url == self.api or url.startswith(self.api + "/")
            or url.startswith("https://raw.githubusercontent.com/" + self.repository + "/")
        ):
            raise GitHubProvenanceError("github_url_outside_fixed_source")
        try:
            # GitHub Actions artifact downloads require an Actions-read token.
            # Attach it only to api.github.com requests; requests strips auth
            # when redirecting to the external artifact-storage host.
            headers = (
                {"Authorization": "Bearer " + self.token}
                if self.token is not None and url.startswith(self.api)
                else None
            )
            response = self.session.get(
                url, timeout=self.timeout, allow_redirects=True, headers=headers
            )
        except requests.RequestException as exc:
            raise GitHubProvenanceError("github_transport_failure") from exc
        if response.status_code != 200:
            raise GitHubProvenanceError("github_http_status_" + str(response.status_code))
        if binary:
            data = response.content
            if not isinstance(data, bytes) or not data or len(data) > self.max_archive_bytes:
                raise GitHubProvenanceError("artifact_archive_size_invalid")
            return data
        try:
            return response.json()
        except (ValueError, requests.RequestException) as exc:
            raise GitHubProvenanceError("github_json_response_invalid") from exc

    def get_run(self, run_id: int) -> Mapping[str, Any]:
        if type(run_id) is not int or run_id < 1:
            raise GitHubProvenanceError("run_id_invalid")
        value = self._get(self.api + "/actions/runs/" + str(run_id))
        if not isinstance(value, dict):
            raise GitHubProvenanceError("run_response_invalid")
        return value

    def list_successful_workflow_runs(
        self, *, workflow_id: int, branch: str, per_page: int = 20
    ) -> tuple[Mapping[str, Any], ...]:
        """Return a bounded first page of successful runs for a fixed workflow."""
        if type(workflow_id) is not int or workflow_id < 1:
            raise GitHubProvenanceError("workflow_id_invalid")
        if not isinstance(branch, str) or not branch or any(ch in branch for ch in "?#"):
            raise GitHubProvenanceError("workflow_branch_invalid")
        if type(per_page) is not int or not 1 <= per_page <= 100:
            raise GitHubProvenanceError("workflow_runs_page_size_invalid")
        from urllib.parse import quote
        url = (
            self.api + "/actions/workflows/" + str(workflow_id)
            + "/runs?branch=" + quote(branch, safe="/")
            + "&status=success&per_page=" + str(per_page)
        )
        page = self._get(url)
        if not isinstance(page, dict) or not isinstance(page.get("workflow_runs"), list):
            raise GitHubProvenanceError("workflow_runs_response_invalid")
        runs = page["workflow_runs"]
        if len(runs) > per_page or any(not isinstance(item, dict) for item in runs):
            raise GitHubProvenanceError("workflow_runs_entries_invalid")
        return tuple(runs)

    def list_all_artifacts(self, run_id: int) -> tuple[Mapping[str, Any], ...]:
        if type(run_id) is not int or run_id < 1:
            raise GitHubProvenanceError("run_id_invalid")
        url = self.api + "/actions/runs/" + str(run_id) + "/artifacts?per_page=100"
        seen: set[str] = set()
        artifacts: list[Mapping[str, Any]] = []
        for _ in range(self.max_pages):
            if url in seen:
                raise GitHubProvenanceError("artifact_pagination_loop")
            seen.add(url)
            page = self._get(url)
            if not isinstance(page, dict) or type(page.get("total_count")) is not int:
                raise GitHubProvenanceError("artifact_page_invalid")
            values = page.get("artifacts")
            if not isinstance(values, list) or any(not isinstance(x, dict) for x in values):
                raise GitHubProvenanceError("artifact_page_entries_invalid")
            artifacts.extend(values)
            if len(artifacts) > 10_000:
                raise GitHubProvenanceError("artifact_count_limit_exceeded")
            # The REST Link header is parsed by requests and represented in
            # response.links. Re-request the page to inspect that header would
            # be unsafe/inefficient, so this client uses explicit page numbers
            # and verifies total_count after the final page.
            if len(values) < 100:
                if len(artifacts) != page["total_count"]:
                    raise GitHubProvenanceError("artifact_pagination_incomplete")
                return tuple(artifacts)
            page_number = len(seen) + 1
            url = self.api + "/actions/runs/" + str(run_id) + "/artifacts?per_page=100&page=" + str(page_number)
        raise GitHubProvenanceError("artifact_pagination_page_limit")

    def get_workflow_bytes(self, *, revision: str, path: str) -> bytes:
        if not isinstance(revision, str) or _GIT_SHA.fullmatch(revision) is None:
            raise GitHubProvenanceError("workflow_revision_invalid")
        if (not isinstance(path, str) or not path.startswith(".github/workflows/")
                or ".." in path.split("/") or path.startswith("/")):
            raise GitHubProvenanceError("workflow_path_invalid")
        from urllib.parse import quote
        encoded = "/".join(quote(part, safe="") for part in path.split("/"))
        url = "https://raw.githubusercontent.com/" + self.repository + "/" + revision + "/" + encoded
        data = self._get(url, binary=True)
        return data

    def download_artifact_archive(self, artifact_id: int) -> bytes:
        if type(artifact_id) is not int or artifact_id < 1:
            raise GitHubProvenanceError("artifact_id_invalid")
        return self._get(
            self.api + "/actions/artifacts/" + str(artifact_id) + "/zip",
            binary=True,
        )


def verify_github_provenance(
    bundle: Mapping[str, Any], *,
    repository_id: int,
    repository_full_name: str,
    trusted_workflows: Mapping[int, TrustedWorkflow],
    run: Mapping[str, Any],
    artifacts: tuple[Mapping[str, Any], ...] | list[Mapping[str, Any]],
    workflow_file_bytes: bytes,
    archive_bytes: Mapping[int, bytes],
) -> GitHubProvenanceResult:
    """Compare untrusted bundle claims with independent GitHub metadata.

    The caller must obtain run/artifact metadata and workflow/archive bytes
    from GitHubReadOnlyEvidenceSource configured with trusted repository
    coordinates. Archive digests are distinct from P1 extracted-payload
    digests. Approval, ledger, and runner trust remain outside this result.
    """
    if type(repository_id) is not int or repository_id < 1:
        raise GitHubProvenanceError("trusted_repository_id_invalid")
    if not isinstance(repository_full_name, str) or not repository_full_name:
        raise GitHubProvenanceError("trusted_repository_name_invalid")
    if not isinstance(bundle, Mapping) or not isinstance(run, Mapping):
        raise GitHubProvenanceError("bundle_or_run_invalid")
    try:
        repo_claim = bundle["repository"]["full_name"]
        workflow_claim = bundle["workflow"]
        revision = bundle["source_revision"]
        run_id = workflow_claim["run_id"]
        attempt = workflow_claim["run_attempt"]
        manifest = bundle["artifacts"]
    except (KeyError, TypeError) as exc:
        raise GitHubProvenanceError("bundle_provenance_fields_missing") from exc
    if repo_claim != repository_full_name:
        raise GitHubProvenanceError("bundle_repository_mismatch")
    if run.get("repository", {}).get("id") != repository_id:
        raise GitHubProvenanceError("github_repository_id_mismatch")
    if run.get("repository", {}).get("full_name") != repository_full_name:
        raise GitHubProvenanceError("github_repository_name_mismatch")
    if (run.get("id") != run_id or run.get("run_attempt") != attempt
            or run.get("head_sha") != revision
            or run.get("event") != workflow_claim.get("event")
            or run.get("status") != "completed"
            or run.get("conclusion") != "success"
            or run.get("path") != workflow_claim.get("path")
            or run.get("workflow_id") != workflow_claim.get("workflow_id")):
        raise GitHubProvenanceError("github_workflow_run_claim_mismatch")
    if not isinstance(revision, str) or _GIT_SHA.fullmatch(revision) is None:
        raise GitHubProvenanceError("source_revision_invalid")
    trusted = trusted_workflows.get(run.get("workflow_id"))
    if not isinstance(trusted, TrustedWorkflow):
        raise GitHubProvenanceError("workflow_not_in_external_allowlist")
    if (trusted.workflow_id != run.get("workflow_id")
            or trusted.path != run.get("path")
            or trusted.branch != run.get("head_branch")):
        raise GitHubProvenanceError("trusted_workflow_identity_mismatch")
    if not isinstance(workflow_file_bytes, bytes) or not workflow_file_bytes:
        raise GitHubProvenanceError("workflow_file_bytes_missing")
    workflow_digest = hashlib.sha256(workflow_file_bytes).hexdigest()
    if workflow_digest != trusted.sha256:
        raise GitHubProvenanceError("trusted_workflow_digest_mismatch")

    if not isinstance(manifest, list) or not manifest:
        raise GitHubProvenanceError("bundle_artifact_manifest_invalid")
    if not isinstance(artifacts, (list, tuple)):
        raise GitHubProvenanceError("github_artifact_list_invalid")
    expected = {}
    for item in manifest:
        if not isinstance(item, Mapping):
            raise GitHubProvenanceError("bundle_artifact_entry_invalid")
        artifact_id, name = item.get("artifact_id"), item.get("name")
        if type(artifact_id) is not int or artifact_id < 1 or not isinstance(name, str):
            raise GitHubProvenanceError("bundle_artifact_identity_invalid")
        if artifact_id in expected:
            raise GitHubProvenanceError("bundle_artifact_id_duplicate")
        expected[artifact_id] = name
    actual = {}
    for item in artifacts:
        if not isinstance(item, Mapping):
            raise GitHubProvenanceError("github_artifact_entry_invalid")
        artifact_id, name = item.get("id"), item.get("name")
        if type(artifact_id) is not int or artifact_id < 1 or not isinstance(name, str):
            raise GitHubProvenanceError("github_artifact_identity_invalid")
        if artifact_id in actual:
            raise GitHubProvenanceError("github_artifact_id_duplicate")
        workflow_run = item.get("workflow_run")
        if (not isinstance(workflow_run, Mapping) or workflow_run.get("id") != run_id
                or item.get("expired") is not False):
            raise GitHubProvenanceError("github_artifact_run_or_expiry_invalid")
        actual[artifact_id] = (name, item)
    if set(actual) != set(expected):
        raise GitHubProvenanceError("github_artifact_set_mismatch")
    if set(archive_bytes) != set(expected):
        raise GitHubProvenanceError("artifact_archive_bytes_set_mismatch")

    archive_digests: dict[int, str] = {}
    for artifact_id, expected_name in expected.items():
        name, metadata = actual[artifact_id]
        if name != expected_name:
            raise GitHubProvenanceError("github_artifact_name_mismatch")
        archive = archive_bytes[artifact_id]
        if not isinstance(archive, bytes) or not archive:
            raise GitHubProvenanceError("artifact_archive_bytes_invalid")
        if type(metadata.get("size_in_bytes")) is not int or metadata["size_in_bytes"] != len(archive):
            raise GitHubProvenanceError("github_artifact_archive_size_mismatch")
        digest_claim = metadata.get("digest")
        if not isinstance(digest_claim, str) or not digest_claim.startswith("sha256:"):
            raise GitHubProvenanceError("github_artifact_archive_digest_unavailable")
        expected_digest = digest_claim[len("sha256:"):]
        actual_digest = hashlib.sha256(archive).hexdigest()
        if _SHA256.fullmatch(expected_digest) is None or expected_digest != actual_digest:
            raise GitHubProvenanceError("github_artifact_archive_digest_mismatch")
        archive_digests[artifact_id] = actual_digest

    return GitHubProvenanceResult(
        disposition="GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED",
        repository_id=repository_id,
        run_id=run_id,
        run_attempt=attempt,
        source_revision=revision,
        workflow_file_sha256=workflow_digest,
        artifact_archive_digests=archive_digests,
    )
