"""Read-only verification of the configured authoritative Git ledger ref.

GitHub metadata is a retrieval mechanism, not a trust root. The external trust
configuration pins the repository/ref and checkpoint; this module proves that
the observed ref is the checkpoint or a Git descendant whose event chain
preserves the checkpoint's complete signed prefix. It grants no write authority.
"""
from __future__ import annotations

import base64
import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote

import requests

from .ledger import LedgerIntegrityError, LedgerSnapshot, VerifiedLedger
from .role_verification import verify_role_aware_ledger_snapshot
from .trust_config import TrustConfiguration

GIT_SHA = re.compile(r"^[0-9a-f]{40}$")
HEX = re.compile(r"^[0-9a-f]{64}$")
MAX_TREE_ENTRIES = 100_000
MAX_RECORD_BYTES = 1_000_000
MAX_TOTAL_RECORD_BYTES = 100_000_000
MAX_API_CALLS = 110_010
MAX_ANCESTRY_COMMITS = 10_000


class AuthoritativeLedgerError(ValueError):
    """The authoritative ref cannot be independently verified."""


@dataclass(frozen=True)
class AuthoritativeLedgerVerification:
    disposition: str
    repository: str
    repository_id: int
    ref: str
    checkpoint_commit_sha: str
    current_commit_sha: str
    checkpoint_tip_digest: str
    current_tip_digest: str
    checkpoint_event_count: int
    current_event_count: int
    descendant_commits: int
    verified_ledger: VerifiedLedger | None = None
    verified_at_epoch: int | None = None


class GitHubLedgerReadSource:
    """Fixed-origin, read-only GitHub Git API source with bounded retrieval."""

    def __init__(self, *, repository: str, token: str | None = None,
                 session: requests.Session | None = None,
                 api_url: str = "https://api.github.com",
                 timeout: int = 20, max_api_calls: int = MAX_API_CALLS):
        if (not isinstance(repository, str)
                or re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository) is None):
            raise ValueError("ledger_repository_invalid")
        if api_url != "https://api.github.com":
            raise ValueError("github_api_origin_must_be_fixed")
        if token is not None and (not isinstance(token, str) or not token):
            raise ValueError("github_read_token_invalid")
        if type(timeout) is not int or timeout < 1:
            raise ValueError("github_timeout_invalid")
        if type(max_api_calls) is not int or max_api_calls < 1:
            raise ValueError("github_api_call_limit_invalid")
        self.repository = repository
        self.base = api_url.rstrip("/") + "/repos/" + repository
        self.timeout = timeout
        self.max_api_calls = max_api_calls
        self.calls = 0
        self.session = session or requests.Session()
        # A caller-supplied session must not smuggle credentials to another host.
        self.session.headers.pop("Authorization", None)
        if hasattr(self.session, "auth"):
            self.session.auth = None
        self.headers = {"Authorization": "Bearer " + token} if token else {}

    def _get(self, path: str) -> dict[str, Any]:
        if not isinstance(path, str) or (path and not path.startswith("/")) or path.startswith("//"):
            raise AuthoritativeLedgerError("github_api_path_invalid")
        self.calls += 1
        if self.calls > self.max_api_calls:
            raise AuthoritativeLedgerError("github_api_call_limit_exceeded")
        try:
            response = self.session.get(
                self.base + path, headers=self.headers or None,
                timeout=self.timeout, allow_redirects=False,
            )
        except requests.RequestException as exc:
            raise AuthoritativeLedgerError("github_transport_error") from exc
        status = getattr(response, "status_code", None)
        if status != 200:
            if status == 404:
                raise AuthoritativeLedgerError("github_authoritative_object_not_found")
            raise AuthoritativeLedgerError("github_api_error_" + str(status))
        try:
            payload = response.json()
        except (ValueError, AttributeError) as exc:
            raise AuthoritativeLedgerError("github_api_response_invalid_json") from exc
        if not isinstance(payload, dict):
            raise AuthoritativeLedgerError("github_api_response_not_object")
        return payload

    def repository_identity(self) -> tuple[int, str]:
        payload = self._get("")
        repo_id, full_name = payload.get("id"), payload.get("full_name")
        if type(repo_id) is not int or repo_id < 1 or not isinstance(full_name, str):
            raise AuthoritativeLedgerError("github_repository_identity_invalid")
        return repo_id, full_name

    def resolve_branch(self, ref: str) -> str:
        prefix = "refs/heads/"
        if not isinstance(ref, str) or not ref.startswith(prefix):
            raise AuthoritativeLedgerError("ledger_ref_must_be_fully_qualified_branch")
        branch = ref[len(prefix):]
        if not branch or branch.startswith("/") or ".." in branch.split("/"):
            raise AuthoritativeLedgerError("ledger_branch_name_invalid")
        payload = self._get("/git/ref/heads/" + quote(branch, safe="/"))
        if payload.get("ref") != "refs/heads/" + branch:
            raise AuthoritativeLedgerError("github_ref_identity_mismatch")
        obj = payload.get("object")
        if not isinstance(obj, dict) or obj.get("type") != "commit":
            raise AuthoritativeLedgerError("ledger_ref_must_target_commit")
        sha = obj.get("sha")
        if not isinstance(sha, str) or GIT_SHA.fullmatch(sha) is None:
            raise AuthoritativeLedgerError("github_ref_commit_sha_invalid")
        return sha

    def read_snapshot(self, commit_sha: str) -> LedgerSnapshot:
        if not isinstance(commit_sha, str) or GIT_SHA.fullmatch(commit_sha) is None:
            raise AuthoritativeLedgerError("ledger_commit_sha_invalid")
        commit = self._get("/git/commits/" + commit_sha)
        if commit.get("sha") != commit_sha:
            raise AuthoritativeLedgerError("github_commit_identity_mismatch")
        tree_sha = commit.get("tree", {}).get("sha") if isinstance(commit.get("tree"), dict) else None
        if not isinstance(tree_sha, str) or GIT_SHA.fullmatch(tree_sha) is None:
            raise AuthoritativeLedgerError("github_commit_tree_invalid")
        tree = self._get("/git/trees/" + tree_sha + "?recursive=1")
        if tree.get("truncated") is not False:
            raise AuthoritativeLedgerError("github_tree_truncated_or_unconfirmed")
        entries = tree.get("tree")
        if not isinstance(entries, list) or len(entries) > MAX_TREE_ENTRIES:
            raise AuthoritativeLedgerError("github_tree_entries_invalid_or_over_limit")
        prefix = "audit_engine/decision_ledger/records/"
        records: dict[str, bytes] = {}
        total = 0
        for entry in entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
                raise AuthoritativeLedgerError("github_tree_entry_invalid")
            path = entry["path"]
            if not path.startswith(prefix):
                continue
            relative = path[len(prefix):]
            if (not relative or "/" in relative or entry.get("type") != "blob"
                    or not isinstance(entry.get("sha"), str)
                    or GIT_SHA.fullmatch(entry["sha"]) is None):
                raise AuthoritativeLedgerError("ledger_record_tree_entry_invalid")
            if relative in records:
                raise AuthoritativeLedgerError("duplicate_ledger_record_tree_path")
            declared_size = entry.get("size")
            if type(declared_size) is not int or not 0 <= declared_size <= MAX_RECORD_BYTES:
                raise AuthoritativeLedgerError("ledger_record_size_invalid_or_over_limit")
            blob = self._get("/git/blobs/" + entry["sha"])
            if blob.get("encoding") != "base64" or not isinstance(blob.get("content"), str):
                raise AuthoritativeLedgerError("ledger_record_blob_encoding_invalid")
            try:
                raw = base64.b64decode("".join(blob["content"].split()), validate=True)
            except (ValueError, TypeError) as exc:
                raise AuthoritativeLedgerError("ledger_record_blob_invalid") from exc
            if len(raw) != declared_size:
                raise AuthoritativeLedgerError("ledger_record_blob_size_mismatch")
            total += len(raw)
            if total > MAX_TOTAL_RECORD_BYTES:
                raise AuthoritativeLedgerError("ledger_record_total_size_exceeded")
            records[relative] = raw
        return LedgerSnapshot(commit_sha, tree_sha, records)

    def verify_ancestry(self, checkpoint: str, current: str) -> int:
        """Walk immutable commit parent links; do not infer ancestry from ref names."""
        if checkpoint == current:
            return 0
        pending: list[tuple[str, int]] = [(current, 0)]
        visited: set[str] = set()
        while pending:
            sha, depth = pending.pop(0)
            if sha in visited:
                continue
            visited.add(sha)
            if len(visited) > MAX_ANCESTRY_COMMITS:
                raise AuthoritativeLedgerError("ledger_commit_ancestry_limit_exceeded")
            commit = self._get("/git/commits/" + sha)
            if commit.get("sha") != sha:
                raise AuthoritativeLedgerError("github_ancestry_commit_identity_mismatch")
            parents = commit.get("parents")
            if not isinstance(parents, list):
                raise AuthoritativeLedgerError("github_commit_parent_list_invalid")
            parent_shas: list[str] = []
            for parent in parents:
                parent_sha = parent.get("sha") if isinstance(parent, dict) else None
                if not isinstance(parent_sha, str) or GIT_SHA.fullmatch(parent_sha) is None:
                    raise AuthoritativeLedgerError("github_commit_parent_sha_invalid")
                parent_shas.append(parent_sha)
            if checkpoint in parent_shas:
                return depth + 1
            for parent_sha in parent_shas:
                if parent_sha not in visited:
                    pending.append((parent_sha, depth + 1))
        raise AuthoritativeLedgerError("ledger_checkpoint_not_ancestor_of_current_ref")


def verify_authoritative_ledger(
    config: TrustConfiguration, *, now_epoch: int,
    token: str | None = None, session: requests.Session | None = None,
    api_url: str = "https://api.github.com",
) -> AuthoritativeLedgerVerification:
    """Verify repository/ref identity, checkpoint, descendant and signed event prefix.

    Current trust-config v1 binds one numeric repository identity. Until a
    future schema adds a separate ledger_repository_id, this verifier requires
    the ledger repository to be that same repository and fails closed otherwise.
    """
    if not isinstance(config, TrustConfiguration):
        raise AuthoritativeLedgerError("pinned_trust_configuration_required")
    if type(now_epoch) is not int or not config.issued_at <= now_epoch < config.expires_at:
        raise AuthoritativeLedgerError("trust_configuration_expired_or_not_yet_valid")
    if config.ledger_repository != config.repository_full_name:
        raise AuthoritativeLedgerError("ledger_repository_numeric_identity_not_pinned")
    source = GitHubLedgerReadSource(
        repository=config.ledger_repository, token=token, session=session,
        api_url=api_url,
    )
    repo_id, repo_name = source.repository_identity()
    if repo_id != config.repository_id or repo_name != config.ledger_repository:
        raise AuthoritativeLedgerError("github_authoritative_repository_identity_mismatch")

    current_commit = source.resolve_branch(config.ledger_ref)
    checkpoint_snapshot = source.read_snapshot(config.ledger_checkpoint_commit)
    current_snapshot = (
        checkpoint_snapshot if current_commit == config.ledger_checkpoint_commit
        else source.read_snapshot(current_commit)
    )
    try:
        checkpoint = verify_role_aware_ledger_snapshot(
            checkpoint_snapshot, config, now_epoch=now_epoch,
            expected_tip_digest=config.ledger_checkpoint_tip,
        )
        current = verify_role_aware_ledger_snapshot(
            current_snapshot, config, now_epoch=now_epoch,
        )
    except (LedgerIntegrityError, ValueError) as exc:
        raise AuthoritativeLedgerError("authoritative_ledger_event_chain_invalid") from exc

    if len(current.ordered_events) < len(checkpoint.ordered_events):
        raise AuthoritativeLedgerError("authoritative_ledger_checkpoint_prefix_truncated")
    checkpoint_digests = [event["record_sha256"] for event in checkpoint.ordered_events]
    current_prefix = [
        event["record_sha256"]
        for event in current.ordered_events[:len(checkpoint.ordered_events)]
    ]
    if current_prefix != checkpoint_digests:
        raise AuthoritativeLedgerError("authoritative_ledger_checkpoint_prefix_mismatch")
    if not current.ordered_events or current.tip_digest is None:
        raise AuthoritativeLedgerError("authoritative_ledger_empty_or_tip_missing")

    descendant_count = source.verify_ancestry(
        config.ledger_checkpoint_commit, current_commit
    )
    return AuthoritativeLedgerVerification(
        disposition=(
            "AUTHORITATIVE_LEDGER_CHECKPOINT_CURRENT"
            if current_commit == config.ledger_checkpoint_commit
            else "AUTHORITATIVE_LEDGER_VERIFIED_CHECKPOINT_DESCENDANT"
        ),
        repository=repo_name,
        repository_id=repo_id,
        ref=config.ledger_ref,
        checkpoint_commit_sha=config.ledger_checkpoint_commit,
        current_commit_sha=current_commit,
        checkpoint_tip_digest=config.ledger_checkpoint_tip,
        current_tip_digest=current.tip_digest,
        checkpoint_event_count=len(checkpoint.ordered_events),
        current_event_count=len(current.ordered_events),
        descendant_commits=descendant_count,
        verified_ledger=current,
        verified_at_epoch=now_epoch,
    )
