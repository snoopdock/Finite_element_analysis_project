from __future__ import annotations

import base64
import hashlib

import pytest

from audit_engine.decision_ledger.github_store import GitHubGitStore
from audit_engine.decision_ledger.ledger import LedgerIntegrityError


def git_blob_sha(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\\0" + raw).hexdigest()


class Response:
    status_code = 200

    def __init__(self, payload):
        self.payload = payload

    def json(self):
        return self.payload


class Session:
    def __init__(self, responses):
        self.responses = list(responses)
        self.headers = {}
        self.calls = []

    def request(self, method, url, *, json=None, timeout=None):
        self.calls.append((method, url, json, timeout))
        if not self.responses:
            raise AssertionError("unexpected_http_request")
        return Response(self.responses.pop(0))


def store_with(responses):
    session = Session(responses)
    return GitHubGitStore(
        repository="owner/repository", branch="stage1/section-uuids",
        token="read-only-test-token", session=session,
    ), session


def test_read_snapshot_verifies_git_blob_sha_and_preserves_readme():
    readme = b"# ledger directory\\n"
    blob_sha = git_blob_sha(readme)
    store, session = store_with([
        {"object": {"sha": "1" * 40}},
        {"tree": {"sha": "2" * 40}},
        {"truncated": False, "tree": [
            {"path": "audit_engine/decision_ledger/records/README.md",
             "type": "blob", "sha": blob_sha},
        ]},
        {"sha": blob_sha, "encoding": "base64",
         "content": base64.encodebytes(readme).decode("ascii")},
    ])
    snapshot = store.read_snapshot()
    assert snapshot.commit_sha == "1" * 40
    assert snapshot.tree_sha == "2" * 40
    assert snapshot.records == {"README.md": readme}
    assert all(call[0] == "GET" for call in session.calls)
    assert session.responses == []


def test_read_snapshot_rejects_blob_sha_identity_substitution():
    readme = b"# ledger directory\\n"
    expected = git_blob_sha(readme)
    store, _ = store_with([
        {"object": {"sha": "1" * 40}},
        {"tree": {"sha": "2" * 40}},
        {"truncated": False, "tree": [
            {"path": "audit_engine/decision_ledger/records/README.md",
             "type": "blob", "sha": expected},
        ]},
        {"sha": "f" * 40, "encoding": "base64",
         "content": base64.b64encode(readme).decode("ascii")},
    ])
    with pytest.raises(LedgerIntegrityError, match="identity_invalid"):
        store.read_snapshot()


def test_read_snapshot_rejects_blob_content_digest_mismatch():
    expected_bytes = b"trusted"
    substituted_bytes = b"substituted"
    expected = git_blob_sha(expected_bytes)
    store, _ = store_with([
        {"object": {"sha": "1" * 40}},
        {"tree": {"sha": "2" * 40}},
        {"truncated": False, "tree": [
            {"path": "audit_engine/decision_ledger/records/README.md",
             "type": "blob", "sha": expected},
        ]},
        {"sha": expected, "encoding": "base64",
         "content": base64.b64encode(substituted_bytes).decode("ascii")},
    ])
    with pytest.raises(LedgerIntegrityError, match="content_digest_mismatch"):
        store.read_snapshot()


def test_read_snapshot_rejects_invalid_base64_even_if_sha_field_matches():
    raw = b"not actually base64"
    expected = git_blob_sha(raw)
    store, _ = store_with([
        {"object": {"sha": "1" * 40}},
        {"tree": {"sha": "2" * 40}},
        {"truncated": False, "tree": [
            {"path": "audit_engine/decision_ledger/records/README.md",
             "type": "blob", "sha": expected},
        ]},
        {"sha": expected, "encoding": "base64", "content": "%%%invalid%%%"},
    ])
    with pytest.raises(LedgerIntegrityError, match="blob_invalid"):
        store.read_snapshot()


def test_read_snapshot_fails_closed_on_truncated_recursive_tree():
    store, _ = store_with([
        {"object": {"sha": "1" * 40}},
        {"tree": {"sha": "2" * 40}},
        {"truncated": True, "tree": []},
    ])
    with pytest.raises(LedgerIntegrityError, match="truncated"):
        store.read_snapshot()


def test_compare_endpoint_proves_exact_commit_ancestry():
    ancestor, descendant = "1" * 40, "2" * 40
    store, session = store_with([{
        "status": "ahead",
        "base_commit": {"sha": ancestor},
        "head_commit": {"sha": descendant},
        "merge_base_commit": {"sha": ancestor},
    }])
    assert store.is_descendant(ancestor, descendant) is True
    assert session.calls[0][0] == "GET"
    assert "/compare/" + ancestor + "..." + descendant in session.calls[0][1]


def test_compare_endpoint_rejects_unrelated_or_rewritten_history():
    ancestor, descendant = "1" * 40, "2" * 40
    store, _ = store_with([{
        "status": "diverged",
        "base_commit": {"sha": ancestor},
        "head_commit": {"sha": descendant},
        "merge_base_commit": {"sha": "3" * 40},
    }])
    assert store.is_descendant(ancestor, descendant) is False


def test_compare_endpoint_rejects_identity_substitution():
    ancestor, descendant = "1" * 40, "2" * 40
    store, _ = store_with([{
        "status": "ahead",
        "base_commit": {"sha": "4" * 40},
        "head_commit": {"sha": descendant},
        "merge_base_commit": {"sha": ancestor},
    }])
    with pytest.raises(LedgerIntegrityError, match="identity_mismatch"):
        store.is_descendant(ancestor, descendant)


def test_same_commit_ancestry_is_local_and_needs_no_api_call():
    commit = "1" * 40
    store, session = store_with([])
    assert store.is_descendant(commit, commit) is True
    assert session.calls == []
