"""GitHub Git-object adapter for the AE-32C decision ledger.

The adapter stores immutable event blobs and advances a branch using a
non-force fast-forward update. It does not hold signing keys or decide policy.
"""
from __future__ import annotations

import base64
import hashlib
import re
import requests
from urllib.parse import quote

from .ledger import (
    LedgerAmbiguousOutcome, LedgerConflict, LedgerIntegrityError,
    LedgerSnapshot,
)


class GitHubGitStore:
    def __init__(self, *, repository: str, branch: str,
                 token: str, session: requests.Session | None = None,
                 api_url: str = "https://api.github.com", timeout: int = 20):
        if not isinstance(repository, str) or repository.count("/") != 1:
            raise ValueError("repository_must_be_owner_slash_name")
        if not isinstance(branch, str) or not branch or branch.startswith("/"):
            raise ValueError("branch_invalid")
        if not isinstance(token, str) or not token:
            raise ValueError("github_token_required")
        if type(timeout) is not int or timeout <= 0:
            raise ValueError("timeout_must_be_positive")
        self.repository = repository
        self.branch = branch
        self.base = api_url.rstrip("/") + "/repos/" + repository
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "Authorization": "Bearer " + token,
            "X-GitHub-Api-Version": "2022-11-28",
        })

    def _request(self, method: str, path: str, *, json_body=None):
        try:
            response = self.session.request(method, self.base + path,
                                            json=json_body, timeout=self.timeout)
        except requests.RequestException as exc:
            raise LedgerAmbiguousOutcome("github_transport_error") from exc
        if response.status_code >= 400:
            if response.status_code in (409, 422) and method == "PATCH":
                raise LedgerConflict("github_ref_update_rejected_as_non_fast_forward_or_conflict")
            if response.status_code == 404:
                raise LedgerIntegrityError("github_git_object_not_found")
            raise LedgerIntegrityError("github_api_error_" + str(response.status_code))
        try:
            return response.json()
        except ValueError as exc:
            raise LedgerIntegrityError("github_api_response_not_json") from exc

    def _read_ref(self) -> str:
        ref = "heads/" + quote(self.branch, safe="/")
        payload = self._request("GET", "/git/ref/" + ref)
        sha = payload.get("object", {}).get("sha")
        if not isinstance(sha, str) or re.fullmatch(r"[0-9a-f]{40}", sha) is None:
            raise LedgerIntegrityError("github_branch_ref_invalid")
        return sha

    def read_snapshot(self) -> LedgerSnapshot:
        commit_sha = self._read_ref()
        commit = self._request("GET", "/git/commits/" + commit_sha)
        tree_sha = commit.get("tree", {}).get("sha")
        if not isinstance(tree_sha, str) or len(tree_sha) != 40:
            raise LedgerIntegrityError("github_commit_tree_invalid")
        tree = self._request("GET", "/git/trees/" + tree_sha + "?recursive=1")
        if tree.get("truncated") is not False:
            raise LedgerIntegrityError("github_tree_response_truncated_or_unconfirmed")
        entries = tree.get("tree")
        if not isinstance(entries, list):
            raise LedgerIntegrityError("github_tree_entries_invalid")
        prefix = "audit_engine/decision_ledger/records/"
        records: dict[str, bytes] = {}
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
                raise LedgerIntegrityError("github_tree_entry_invalid")
            path = entry["path"]
            if not path.startswith(prefix):
                continue
            relative = path[len(prefix):]
            if not relative or "/" in relative:
                raise LedgerIntegrityError("ledger_record_directory_layout_invalid")
            if entry.get("type") != "blob" or not isinstance(entry.get("sha"), str):
                raise LedgerIntegrityError("ledger_record_tree_entry_invalid")
            blob = self._request("GET", "/git/blobs/" + entry["sha"])
            if (blob.get("encoding") != "base64"
                    or not isinstance(blob.get("content"), str)
                    or blob.get("sha") != entry["sha"]):
                raise LedgerIntegrityError("ledger_record_blob_encoding_or_identity_invalid")
            try:
                # GitHub's JSON representation may wrap base64 in whitespace.
                # Remove only ASCII whitespace, then require strict base64.
                encoded = re.sub(r"[\\t\\n\\r ]+", "", blob["content"])
                raw = base64.b64decode(encoded, validate=True)
            except (ValueError, TypeError) as exc:
                raise LedgerIntegrityError("ledger_record_blob_invalid") from exc
            git_blob_sha = hashlib.sha1(
                b"blob " + str(len(raw)).encode("ascii") + b"\\0" + raw
            ).hexdigest()
            if git_blob_sha != entry["sha"]:
                raise LedgerIntegrityError("ledger_record_blob_content_digest_mismatch")
            if relative in records:
                raise LedgerIntegrityError("duplicate_ledger_record_tree_path")
            records[relative] = raw
        return LedgerSnapshot(commit_sha, tree_sha, records)

    def is_descendant(self, ancestor_commit_sha: str,
                      descendant_commit_sha: str) -> bool:
        """Prove Git commit ancestry through GitHub's compare endpoint.

        A matching ledger event prefix alone is insufficient: a rewritten
        branch can preserve the prefix while no longer descending from the
        P4-G-verified commit. This read-only check rejects rewinds and forks.
        """
        for value in (ancestor_commit_sha, descendant_commit_sha):
            if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{40}", value) is None:
                raise LedgerIntegrityError("ancestry_commit_sha_invalid")
        if ancestor_commit_sha == descendant_commit_sha:
            return True
        comparison = self._request(
            "GET", "/compare/" + ancestor_commit_sha + "..." + descendant_commit_sha
        )
        base = comparison.get("base_commit")
        head = comparison.get("head_commit")
        merge_base = comparison.get("merge_base_commit")
        if (not isinstance(base, dict) or base.get("sha") != ancestor_commit_sha
                or not isinstance(head, dict) or head.get("sha") != descendant_commit_sha
                or not isinstance(merge_base, dict)):
            raise LedgerIntegrityError("github_commit_comparison_identity_mismatch")
        return (
            comparison.get("status") in {"ahead", "identical"}
            and merge_base.get("sha") == ancestor_commit_sha
        )

    def append(self, *, expected_commit_sha: str,
               event_path: str, event_bytes: bytes) -> str:
        if not isinstance(expected_commit_sha, str) or re.fullmatch(r"[0-9a-f]{40}", expected_commit_sha) is None:
            raise ValueError("expected_commit_sha_invalid")
        if not isinstance(event_path, str) or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}\.json", event_path) is None:
            raise ValueError("event_path_invalid")
        if not isinstance(event_bytes, bytes) or not event_bytes:
            raise ValueError("event_bytes_required")
        # Re-read immediately before creating objects. The commit's parent is
        # exactly this expected SHA; update_ref(force=False) enforces FF only.
        current = self._read_ref()
        if current != expected_commit_sha:
            raise LedgerConflict("ledger_tip_changed_before_git_object_creation")
        commit_data = self._request("GET", "/git/commits/" + expected_commit_sha)
        base_tree = commit_data.get("tree", {}).get("sha")
        if not isinstance(base_tree, str) or len(base_tree) != 40:
            raise LedgerIntegrityError("github_base_tree_invalid")
        blob = self._request("POST", "/git/blobs", json_body={
            "content": event_bytes.decode("utf-8"), "encoding": "utf-8"})
        blob_sha = blob.get("sha")
        if not isinstance(blob_sha, str) or len(blob_sha) != 40:
            raise LedgerIntegrityError("github_created_blob_invalid")
        path = "audit_engine/decision_ledger/records/" + event_path
        tree = self._request("POST", "/git/trees", json_body={
            "base_tree": base_tree,
            "tree": [{"path": path, "mode": "100644", "type": "blob", "sha": blob_sha}],
        })
        tree_sha = tree.get("sha")
        if not isinstance(tree_sha, str) or len(tree_sha) != 40:
            raise LedgerIntegrityError("github_created_tree_invalid")
        commit = self._request("POST", "/git/commits", json_body={
            "message": "ledger: append " + event_path,
            "tree": tree_sha,
            "parents": [expected_commit_sha],
        })
        new_commit = commit.get("sha")
        if not isinstance(new_commit, str) or len(new_commit) != 40:
            raise LedgerIntegrityError("github_created_commit_invalid")
        try:
            self._request("PATCH", "/git/refs/heads/" + quote(self.branch, safe="/"),
                          json_body={"sha": new_commit, "force": False})
        except LedgerAmbiguousOutcome:
            # A timeout may occur after GitHub accepted the ref update. Re-read
            # authority and classify only by exact event bytes at the new tip.
            after = self.read_snapshot()
            if after.records.get(event_path) == event_bytes:
                return after.commit_sha
            raise
        except LedgerConflict:
            raise
        after = self.read_snapshot()
        if after.records.get(event_path) != event_bytes:
            raise LedgerAmbiguousOutcome("github_ref_update_returned_but_event_not_visible")
        return after.commit_sha
