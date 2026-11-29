from __future__ import annotations

import hashlib

import pytest

from audit_engine.decision_ledger.github_provenance import (
    GitHubProvenanceError,
    TrustedWorkflow,
    verify_github_provenance,
)


REPO = "snoopdock/Finite_element_analysis_project"
RUN_ID = 987654
REVISION = "a" * 40
WORKFLOW_BYTES = b"name: trusted workflow\n"
ARCHIVE = b"PK\x03\x04test artifact archive"


def fixture():
    workflow_digest = hashlib.sha256(WORKFLOW_BYTES).hexdigest()
    archive_digest = hashlib.sha256(ARCHIVE).hexdigest()
    bundle = {
        "repository": {"full_name": REPO},
        "source_revision": REVISION,
        "workflow": {
            "workflow_id": 12345,
            "path": ".github/workflows/audit.yml",
            "run_id": RUN_ID,
            "run_attempt": 2,
            "event": "workflow_dispatch",
            "status": "completed",
            "conclusion": "success",
        },
        "artifacts": [{
            "artifact_id": 456,
            "name": "audit-evidence",
            # P1 size/digest describe extracted payload, not this ZIP archive.
            "sha256": "c" * 64,
            "size": 17,
        }],
    }
    run = {
        "id": RUN_ID,
        "run_attempt": 2,
        "head_sha": REVISION,
        "head_branch": "stage1/section-uuids",
        "event": "workflow_dispatch",
        "status": "completed",
        "conclusion": "success",
        "path": ".github/workflows/audit.yml",
        "workflow_id": 12345,
        "repository": {"id": 1346375418, "full_name": REPO},
    }
    artifacts = [{
        "id": 456,
        "name": "audit-evidence",
        "size_in_bytes": len(ARCHIVE),
        "digest": "sha256:" + archive_digest,
        "expired": False,
        "workflow_run": {"id": RUN_ID},
    }]
    trusted = {
        12345: TrustedWorkflow(
            workflow_id=12345,
            path=".github/workflows/audit.yml",
            sha256=workflow_digest,
            branch="stage1/section-uuids",
        )
    }
    return bundle, run, artifacts, trusted


def verify(bundle, run, artifacts, trusted, archive=ARCHIVE):
    return verify_github_provenance(
        bundle,
        repository_id=1346375418,
        repository_full_name=REPO,
        trusted_workflows=trusted,
        run=run,
        artifacts=artifacts,
        workflow_file_bytes=WORKFLOW_BYTES,
        archive_bytes={456: archive},
    )


def test_verifies_independent_run_workflow_and_archive_provenance():
    bundle, run, artifacts, trusted = fixture()
    result = verify(bundle, run, artifacts, trusted)
    assert result.disposition == "GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED"
    assert result.run_id == RUN_ID
    assert result.source_revision == REVISION
    assert result.artifact_archive_digests[456] == hashlib.sha256(ARCHIVE).hexdigest()


@pytest.mark.parametrize("field,value", [
    ("id", RUN_ID + 1),
    ("run_attempt", 1),
    ("head_sha", "b" * 40),
    ("workflow_id", 12346),
    ("path", ".github/workflows/other.yml"),
    ("event", "pull_request"),
    ("status", "in_progress"),
    ("conclusion", "failure"),
])
def test_rejects_tampered_run_metadata(field, value):
    bundle, run, artifacts, trusted = fixture()
    run[field] = value
    with pytest.raises(GitHubProvenanceError, match="github_workflow_run_claim_mismatch"):
        verify(bundle, run, artifacts, trusted)


def test_rejects_wrong_repository_identity():
    bundle, run, artifacts, trusted = fixture()
    run["repository"]["id"] += 1
    with pytest.raises(GitHubProvenanceError, match="github_repository_id_mismatch"):
        verify(bundle, run, artifacts, trusted)


def test_rejects_workflow_file_digest_substitution():
    bundle, run, artifacts, trusted = fixture()
    with pytest.raises(GitHubProvenanceError, match="trusted_workflow_digest_mismatch"):
        verify_github_provenance(
            bundle, repository_id=1346375418, repository_full_name=REPO,
            trusted_workflows=trusted, run=run, artifacts=artifacts,
            workflow_file_bytes=b"changed workflow",
            archive_bytes={456: ARCHIVE},
        )


def test_rejects_workflow_not_in_external_allowlist():
    bundle, run, artifacts, _trusted = fixture()
    with pytest.raises(GitHubProvenanceError, match="workflow_not_in_external_allowlist"):
        verify(bundle, run, artifacts, {})


def test_rejects_missing_extra_or_replaced_artifact():
    bundle, run, artifacts, trusted = fixture()
    with pytest.raises(GitHubProvenanceError, match="github_artifact_set_mismatch"):
        verify(bundle, run, [], trusted)
    with pytest.raises(GitHubProvenanceError, match="github_artifact_set_mismatch"):
        verify(bundle, run, artifacts + [dict(artifacts[0], id=457)], trusted)
    changed = [dict(artifacts[0], name="substituted")]
    with pytest.raises(GitHubProvenanceError, match="github_artifact_name_mismatch"):
        verify(bundle, run, changed, trusted)


def test_rejects_expired_or_cross_run_artifact():
    bundle, run, artifacts, trusted = fixture()
    artifacts[0]["expired"] = True
    with pytest.raises(GitHubProvenanceError, match="github_artifact_run_or_expiry_invalid"):
        verify(bundle, run, artifacts, trusted)
    artifacts[0]["expired"] = False
    artifacts[0]["workflow_run"]["id"] = RUN_ID + 1
    with pytest.raises(GitHubProvenanceError, match="github_artifact_run_or_expiry_invalid"):
        verify(bundle, run, artifacts, trusted)


def test_checks_archive_size_and_digest_separately_from_payload():
    bundle, run, artifacts, trusted = fixture()
    artifacts[0]["size_in_bytes"] += 1
    with pytest.raises(GitHubProvenanceError, match="github_artifact_archive_size_mismatch"):
        verify(bundle, run, artifacts, trusted)
    artifacts[0]["size_in_bytes"] = len(ARCHIVE)
    artifacts[0]["digest"] = "sha256:" + "d" * 64
    with pytest.raises(GitHubProvenanceError, match="github_artifact_archive_digest_mismatch"):
        verify(bundle, run, artifacts, trusted)


def test_missing_archive_digest_is_not_inferred():
    bundle, run, artifacts, trusted = fixture()
    del artifacts[0]["digest"]
    with pytest.raises(GitHubProvenanceError, match="github_artifact_archive_digest_unavailable"):
        verify(bundle, run, artifacts, trusted)


def test_rejects_duplicate_artifact_ids_and_wrong_archive_set():
    bundle, run, artifacts, trusted = fixture()
    with pytest.raises(GitHubProvenanceError, match="github_artifact_id_duplicate"):
        verify(bundle, run, artifacts + artifacts, trusted)
    with pytest.raises(GitHubProvenanceError, match="artifact_archive_bytes_set_mismatch"):
        verify_github_provenance(
            bundle, repository_id=1346375418, repository_full_name=REPO,
            trusted_workflows=trusted, run=run, artifacts=artifacts,
            workflow_file_bytes=WORKFLOW_BYTES, archive_bytes={},
        )


class FakeResponse:
    status_code = 200
    url = "https://api.github.com/repos/" + REPO

    def __init__(self, *, payload=None, content=b""):
        self._payload = payload
        self.content = content

    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.headers = {}
        self.urls = []
        self.calls = []

    def get(self, url, **kwargs):
        self.urls.append(url)
        self.calls.append((url, kwargs))
        if not self.responses:
            raise AssertionError("unexpected HTTP request")
        return self.responses.pop(0)


def test_read_only_source_uses_fixed_repository_and_rejects_caller_urls():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    session = FakeSession([FakeResponse(payload={"id": RUN_ID})])
    source = GitHubReadOnlyEvidenceSource(repository=REPO, session=session)
    assert source.get_run(RUN_ID)["id"] == RUN_ID
    assert session.urls == [
        "https://api.github.com/repos/" + REPO + "/actions/runs/" + str(RUN_ID)
    ]
    with pytest.raises(GitHubProvenanceError, match="github_url_outside_fixed_source"):
        source._get("https://attacker.invalid/metadata")


def test_read_only_source_paginates_artifacts_and_checks_complete_count():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    page_one_items = [
        {"id": index + 1, "name": "artifact-" + str(index)}
        for index in range(100)
    ]
    session = FakeSession([
        FakeResponse(payload={"total_count": 100, "artifacts": page_one_items}),
        FakeResponse(payload={"total_count": 100, "artifacts": []}),
    ])
    source = GitHubReadOnlyEvidenceSource(repository=REPO, session=session)
    result = source.list_all_artifacts(RUN_ID)
    assert len(result) == 100
    assert "page=2" in session.urls[1]


def test_read_only_source_rejects_incomplete_or_truncated_pagination():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    page_one_items = [{"id": index + 1, "name": "artifact"} for index in range(100)]
    session = FakeSession([
        FakeResponse(payload={"total_count": 101, "artifacts": page_one_items}),
        FakeResponse(payload={"total_count": 101, "artifacts": []}),
    ])
    source = GitHubReadOnlyEvidenceSource(repository=REPO, session=session)
    with pytest.raises(GitHubProvenanceError, match="artifact_pagination_incomplete"):
        source.list_all_artifacts(RUN_ID)

    session = FakeSession([FakeResponse(payload={"total_count": 100, "artifacts": page_one_items})])
    source = GitHubReadOnlyEvidenceSource(repository=REPO, session=session, max_pages=1)
    with pytest.raises(GitHubProvenanceError, match="artifact_pagination_page_limit"):
        source.list_all_artifacts(RUN_ID)


def test_read_only_source_bounds_archive_downloads():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    session = FakeSession([FakeResponse(content=b"archive-too-large")])
    source = GitHubReadOnlyEvidenceSource(
        repository=REPO, session=session, max_archive_bytes=4
    )
    with pytest.raises(GitHubProvenanceError, match="artifact_archive_size_invalid"):
        source.download_artifact_archive(456)


def test_read_only_source_strips_injected_session_credentials():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    session = FakeSession([])
    session.headers["Authorization"] = "Bearer must-not-leak"
    session.auth = ("user", "password")
    GitHubReadOnlyEvidenceSource(repository=REPO, session=session)
    assert "Authorization" not in session.headers
    assert session.auth is None


def test_read_only_source_lists_successful_runs_for_fixed_workflow_and_branch():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    payload = {
        "workflow_runs": [
            {"id": RUN_ID, "workflow_id": 12345, "status": "completed",
             "conclusion": "success", "head_branch": "stage1/section-uuids"}
        ]
    }
    session = FakeSession([FakeResponse(payload=payload)])
    source = GitHubReadOnlyEvidenceSource(repository=REPO, session=session)
    runs = source.list_successful_workflow_runs(
        workflow_id=12345, branch="stage1/section-uuids", per_page=20
    )
    assert runs[0]["id"] == RUN_ID
    assert "workflows/12345/runs?branch=stage1/section-uuids&status=success&per_page=20" in session.urls[0]


def test_read_only_source_rejects_malformed_workflow_run_listing():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    session = FakeSession([FakeResponse(payload={"workflow_runs": "not-a-list"})])
    source = GitHubReadOnlyEvidenceSource(repository=REPO, session=session)
    with pytest.raises(GitHubProvenanceError, match="workflow_runs_response_invalid"):
        source.list_successful_workflow_runs(
            workflow_id=12345, branch="stage1/section-uuids"
        )


def test_read_only_token_is_scoped_to_github_api_not_raw_or_redirect_hosts():
    from audit_engine.decision_ledger.github_provenance import GitHubReadOnlyEvidenceSource

    session = FakeSession([
        FakeResponse(payload={"id": RUN_ID}),
        FakeResponse(content=b"workflow bytes"),
    ])
    source = GitHubReadOnlyEvidenceSource(
        repository=REPO, token="ephemeral-read-only-token", session=session
    )
    source.get_run(RUN_ID)
    source.get_workflow_bytes(
        revision=REVISION, path=".github/workflows/audit.yml"
    )
    assert session.calls[0][1]["headers"] == {
        "Authorization": "Bearer ephemeral-read-only-token"
    }
    assert session.calls[1][1]["headers"] is None
    assert "Authorization" not in session.headers
