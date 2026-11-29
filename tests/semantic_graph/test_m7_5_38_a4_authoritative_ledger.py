from __future__ import annotations

import base64
from dataclasses import replace
from cryptography.hazmat.primitives import serialization
from datetime import datetime, timezone

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.decision_ledger.ledger import build_event, event_bytes
from audit_engine.decision_ledger.trust_config import TrustConfiguration, TrustedKey
from audit_engine.decision_ledger.github_authority import (
    AuthoritativeLedgerError, GitHubLedgerReadSource, verify_authoritative_ledger,
)

NOW = 1_800_000_000
REPO = "snoopdock/Finite_element_analysis_project"
REPO_ID = 1346375418
CHECKPOINT = "1" * 40
CURRENT = "2" * 40
TREE_CHECKPOINT = "3" * 40
TREE_CURRENT = "4" * 40
BRANCH = "refs/heads/stage1/section-uuids-ledger"


def utc(epoch):
    return datetime.fromtimestamp(epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def make_events():
    private = Ed25519PrivateKey.generate()
    signer = "ledger-signer-0001"
    first = build_event(
        event_id="policy-event-0001", event_type="trust_policy_changed",
        recorded_at=utc(NOW - 200),
        actor={"actor_id": "deterministic-audit-engine", "actor_type": "system"},
        payload={"policy_id": "policy-0000001", "policy_sha256": "a" * 64,
                 "policy_version": "1"},
        previous_record_sha256=None, signing_keys={signer: private},
    )
    second = build_event(
        event_id="policy-event-0002", event_type="trust_policy_changed",
        recorded_at=utc(NOW - 100),
        actor={"actor_id": "deterministic-audit-engine", "actor_type": "system"},
        payload={"policy_id": "policy-0000001", "policy_sha256": "b" * 64,
                 "policy_version": "2"},
        previous_record_sha256=first["record_sha256"], signing_keys={signer: private},
    )
    return first, second


def config(first):
    key = Ed25519PrivateKey.generate()
    # The test event signer is supplied separately below by make_fixture.
    return TrustConfiguration(
        trust_config_id="trust-config-0001", version="1",
        digest="d" * 64, repository_id=REPO_ID, repository_full_name=REPO,
        workflows={}, policies={}, signers={
            "unused-key-0001": TrustedKey("unused-key-0001",
                key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw), frozenset({"ledger"}),
                1_700_000_000, 1_900_000_000, None)
        },
        event_roles={name: ("ledger",) for name in (
            "approval_issued", "approval_consumed", "approval_revoked",
            "runner_attestation_accepted", "trust_policy_changed", "repair_approval")},
        quorums={name: 1 for name in (
            "approval_issued", "approval_consumed", "approval_revoked",
            "runner_attestation_accepted", "trust_policy_changed", "repair_approval")},
        ledger_repository=REPO, ledger_ref=BRANCH,
        ledger_checkpoint_commit=CHECKPOINT,
        ledger_checkpoint_tip=first["record_sha256"],
        issued_at=1_700_000_000, expires_at=1_900_000_000,
    )


class Response:
    def __init__(self, payload, status=200):
        self._payload, self.status_code = payload, status
    def json(self):
        return self._payload


class FakeSession:
    def __init__(self, routes):
        self.routes = routes
        self.headers = {}
        self.auth = None
        self.calls = []
    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        route = self.routes.get(url)
        if route is None:
            return Response({}, 404)
        return route


def make_fixture(*, current_records=None, checkpoint_records=None):
    private = Ed25519PrivateKey.generate()
    signer = "ledger-signer-0001"
    first = build_event(
        event_id="policy-event-0001", event_type="trust_policy_changed",
        recorded_at=utc(NOW - 200),
        actor={"actor_id": "deterministic-audit-engine", "actor_type": "system"},
        payload={"policy_id": "policy-0000001", "policy_sha256": "a" * 64,
                 "policy_version": "1"},
        previous_record_sha256=None, signing_keys={signer: private},
    )
    second = build_event(
        event_id="policy-event-0002", event_type="trust_policy_changed",
        recorded_at=utc(NOW - 100),
        actor={"actor_id": "deterministic-audit-engine", "actor_type": "system"},
        payload={"policy_id": "policy-0000001", "policy_sha256": "b" * 64,
                 "policy_version": "2"},
        previous_record_sha256=first["record_sha256"], signing_keys={signer: private},
    )
    cfg = TrustConfiguration(
        trust_config_id="trust-config-0001", version="1", digest="d" * 64,
        repository_id=REPO_ID, repository_full_name=REPO,
        workflows={}, policies={}, signers={
            signer: TrustedKey(signer, private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw),
                frozenset({"ledger"}), 1_700_000_000, 1_900_000_000, None)
        },
        event_roles={name: ("ledger",) for name in (
            "approval_issued", "approval_consumed", "approval_revoked",
            "runner_attestation_accepted", "trust_policy_changed", "repair_approval")},
        quorums={name: 1 for name in (
            "approval_issued", "approval_consumed", "approval_revoked",
            "runner_attestation_accepted", "trust_policy_changed", "repair_approval")},
        ledger_repository=REPO, ledger_ref=BRANCH,
        ledger_checkpoint_commit=CHECKPOINT,
        ledger_checkpoint_tip=first["record_sha256"],
        issued_at=1_700_000_000, expires_at=1_900_000_000,
    )
    checkpoint_records = checkpoint_records if checkpoint_records is not None else {
        "policy-event-0001.json": event_bytes(first)}
    current_records = current_records if current_records is not None else {
        "policy-event-0001.json": event_bytes(first),
        "policy-event-0002.json": event_bytes(second)}
    routes = {}
    base = "https://api.github.com/repos/" + REPO
    routes[base] = Response({"id": REPO_ID, "full_name": REPO})
    routes[base + "/git/ref/heads/stage1/section-uuids-ledger"] = Response({
        "ref": BRANCH, "object": {"type": "commit", "sha": CURRENT}})
    blobs = {}
    def add_snapshot(commit_sha, tree_sha, records):
        entries = []
        for index, (path, raw) in enumerate(sorted(records.items()), 1):
            blob_sha = format(index, "040x")
            entries.append({"path": "audit_engine/decision_ledger/records/" + path,
                            "type": "blob", "sha": blob_sha, "size": len(raw)})
            blobs[blob_sha] = raw
        parents = ([{"sha": CHECKPOINT}] if commit_sha == CURRENT else [])
        routes[base + "/git/commits/" + commit_sha] = Response({
            "sha": commit_sha, "tree": {"sha": tree_sha}, "parents": parents})
        routes[base + "/git/trees/" + tree_sha + "?recursive=1"] = Response({
            "truncated": False, "tree": entries})
    add_snapshot(CHECKPOINT, TREE_CHECKPOINT, checkpoint_records)
    add_snapshot(CURRENT, TREE_CURRENT, current_records)
    for sha, raw in blobs.items():
        routes[base + "/git/blobs/" + sha] = Response({
            "encoding": "base64", "content": base64.b64encode(raw).decode("ascii")})
    routes[base + "/compare/" + CHECKPOINT + "..." + CURRENT + "?per_page=1"] = Response({
        "status": "ahead", "ahead_by": 1, "behind_by": 0,
        "merge_base_commit": {"sha": CHECKPOINT}})
    return cfg, FakeSession(routes), first, second, private


def test_accepts_exact_checkpoint_and_valid_git_descendant():
    cfg, session, first, second, private = make_fixture()
    result = verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)
    assert result.disposition == "AUTHORITATIVE_LEDGER_VERIFIED_CHECKPOINT_DESCENDANT"
    assert result.current_tip_digest == second["record_sha256"]
    assert result.checkpoint_event_count == 1
    assert result.current_event_count == 2
    assert result.descendant_commits == 1
    assert result.verified_at_epoch == NOW
    assert result.verified_ledger is not None
    assert result.verified_ledger.snapshot.commit_sha == CURRENT
    assert result.verified_ledger.tip_digest == second["record_sha256"]


def test_accepts_ref_at_checkpoint_commit():
    cfg, session, first, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    session.routes[base + "/git/ref/heads/stage1/section-uuids-ledger"] = Response({
        "ref": BRANCH, "object": {"type": "commit", "sha": CHECKPOINT}})
    result = verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)
    assert result.disposition == "AUTHORITATIVE_LEDGER_CHECKPOINT_CURRENT"
    assert result.current_commit_sha == CHECKPOINT
    assert result.verified_at_epoch == NOW
    assert result.verified_ledger is not None
    assert result.verified_ledger.snapshot.commit_sha == CHECKPOINT


def test_rejects_wrong_repository_numeric_or_name_identity():
    cfg, session, _, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    session.routes[base] = Response({"id": REPO_ID + 1, "full_name": REPO})
    with pytest.raises(AuthoritativeLedgerError, match="repository_identity_mismatch"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_substituted_ref_identity():
    cfg, session, _, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    session.routes[base + "/git/ref/heads/stage1/section-uuids-ledger"] = Response({
        "ref": "refs/heads/attacker-branch",
        "object": {"type": "commit", "sha": CURRENT}})
    with pytest.raises(AuthoritativeLedgerError, match="ref_identity_mismatch"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_moved_back_or_unreachable_git_ref():
    cfg, session, _, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    current_url = base + "/git/commits/" + CURRENT
    session.routes[current_url] = Response({
        "sha": CURRENT, "tree": {"sha": TREE_CURRENT}, "parents": []})
    with pytest.raises(AuthoritativeLedgerError, match="checkpoint_not_ancestor"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)
    other = "5" * 40
    session.routes[current_url] = Response({
        "sha": CURRENT, "tree": {"sha": TREE_CURRENT}, "parents": [{"sha": other}]})
    session.routes[base + "/git/commits/" + other] = Response({
        "sha": other, "tree": {"sha": "6" * 40}, "parents": []})
    with pytest.raises(AuthoritativeLedgerError, match="checkpoint_not_ancestor"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_accepts_checkpoint_on_a_non_first_merge_parent():
    cfg, session, _, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    session.routes[base + "/git/commits/" + CURRENT] = Response({
        "sha": CURRENT, "tree": {"sha": TREE_CURRENT},
        "parents": [{"sha": "5" * 40}, {"sha": CHECKPOINT}]})
    result = verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)
    assert result.descendant_commits == 1

def test_rejects_checkpoint_tip_digest_mismatch():
    cfg, session, _, _, _private = make_fixture()
    cfg = replace(cfg, ledger_checkpoint_tip="f" * 64)
    with pytest.raises(AuthoritativeLedgerError, match="event_chain_invalid"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_truncated_event_chain_missing_checkpoint_prefix():
    cfg, session, _, second, _private = make_fixture()
    raw = event_bytes(second)
    base = "https://api.github.com/repos/" + REPO
    # Replace the current tree with a syntactically present but predecessor-truncated event.
    session.routes[base + "/git/trees/" + TREE_CURRENT + "?recursive=1"] = Response({
        "truncated": False, "tree": [{
            "path": "audit_engine/decision_ledger/records/policy-event-0002.json",
            "type": "blob", "sha": "9" * 40, "size": len(raw)}]})
    session.routes[base + "/git/blobs/" + "9" * 40] = Response({
        "encoding": "base64", "content": base64.b64encode(raw).decode("ascii")})
    with pytest.raises(AuthoritativeLedgerError, match="event_chain_invalid"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_forked_ledger():
    cfg, session, first, second, private = make_fixture()
    # A second child of the checkpoint creates a branch in the hash chain.
    fork = build_event(
        event_id="policy-event-0003", event_type="trust_policy_changed",
        recorded_at=utc(NOW - 50),
        actor={"actor_id": "deterministic-audit-engine", "actor_type": "system"},
        payload={"policy_id": "policy-0000001", "policy_sha256": "c" * 64,
                 "policy_version": "3"},
        previous_record_sha256=first["record_sha256"],
        signing_keys={"ledger-signer-0001": private},
    )
    base = "https://api.github.com/repos/" + REPO
    fork_raw = event_bytes(fork)
    fork_sha = "5" * 40
    tree_url = base + "/git/trees/" + TREE_CURRENT + "?recursive=1"
    tree = session.routes[tree_url].json()
    tree["tree"].append({
        "path": "audit_engine/decision_ledger/records/policy-event-0003.json",
        "type": "blob", "sha": fork_sha, "size": len(fork_raw)})
    session.routes[tree_url] = Response(tree)
    session.routes[base + "/git/blobs/" + fork_sha] = Response({
        "encoding": "base64", "content": base64.b64encode(fork_raw).decode("ascii")})
    with pytest.raises(AuthoritativeLedgerError, match="event_chain_invalid"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_tampered_event_bytes():
    cfg, session, _, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    blob_url = base + "/git/blobs/" + format(1, "040x")
    original = base64.b64decode(session.routes[blob_url].json()["content"])
    tampered = bytes([original[0] ^ 1]) + original[1:]
    session.routes[blob_url] = Response({
        "encoding": "base64", "content": base64.b64encode(tampered).decode("ascii")})
    with pytest.raises(AuthoritativeLedgerError, match="event_chain_invalid"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_truncated_recursive_git_tree():
    cfg, session, _, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    session.routes[base + "/git/trees/" + TREE_CURRENT + "?recursive=1"] = Response({
        "truncated": True, "tree": []})
    with pytest.raises(AuthoritativeLedgerError, match="tree_truncated"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_missing_checkpoint_commit_and_api_errors():
    cfg, session, _, _, _private = make_fixture()
    base = "https://api.github.com/repos/" + REPO
    session.routes[base + "/git/commits/" + CHECKPOINT] = Response({}, 404)
    with pytest.raises(AuthoritativeLedgerError, match="object_not_found"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_rejects_separate_ledger_repository_without_numeric_identity_pin():
    cfg, session, _, _, _private = make_fixture()
    cfg = replace(cfg, ledger_repository="other-owner/ledger-repository")
    with pytest.raises(AuthoritativeLedgerError, match="numeric_identity_not_pinned"):
        verify_authoritative_ledger(cfg, now_epoch=NOW, session=session)


def test_read_source_enforces_api_call_bound_and_does_not_reuse_session_credentials():
    session = FakeSession({
        "https://api.github.com/repos/" + REPO:
            Response({"id": REPO_ID, "full_name": REPO})
    })
    session.headers["Authorization"] = "Bearer ambient-secret"
    session.auth = ("ambient", "secret")
    source = GitHubLedgerReadSource(
        repository=REPO, session=session, max_api_calls=1)
    source._get("")
    with pytest.raises(AuthoritativeLedgerError, match="api_call_limit_exceeded"):
        source._get("")
    assert "Authorization" not in session.headers
    assert session.auth is None
