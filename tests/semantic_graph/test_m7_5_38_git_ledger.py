from __future__ import annotations

import base64
import copy
import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

import jsonschema
import pytest
import requests
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from audit_engine.decision_ledger.ledger import (
    LedgerConflict, LedgerIntegrityError, LedgerPolicy, LedgerPolicyError,
    LedgerSnapshot, TrustedSigner, append_event, build_event, canonical_json,
    event_bytes, verify_snapshot,
)
from audit_engine.decision_ledger.github_store import GitHubGitStore


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


class MemoryGitStore:
    """Test-only compare-and-swap model; never a production persistence layer."""
    def __init__(self):
        self.lock = threading.Lock()
        self.records = {"README.md": b"reserved\n"}
        self.commit = _sha(b"initial-commit")[:40]
        self.tree = _sha(b"initial-tree")[:40]
        self.barrier = None

    def read_snapshot(self):
        with self.lock:
            return LedgerSnapshot(self.commit, self.tree, dict(self.records))

    def append(self, *, expected_commit_sha, event_path, event_bytes):
        if self.barrier is not None:
            self.barrier.wait(timeout=5)
        with self.lock:
            if self.commit != expected_commit_sha:
                raise LedgerConflict("non_fast_forward")
            if event_path in self.records:
                raise LedgerConflict("path_already_exists")
            self.records[event_path] = event_bytes
            self.commit = _sha((self.commit + event_path + _sha(event_bytes)).encode())[:40]
            self.tree = _sha((self.tree + event_path + _sha(event_bytes)).encode())[:40]
            return self.commit


def _policy_and_key():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw)
    signer = TrustedSigner("unit-test-key", public, 1_700_000_000, 1_900_000_000)
    return LedgerPolicy({signer.key_id: signer}), {signer.key_id: private}


def _issue(policy, signing_keys):
    return build_event(
        event_id="event-issue-0001", event_type="approval_issued",
        recorded_at="2026-11-29T10:00:00Z",
        actor={"actor_id": "approver-01", "actor_type": "human"},
        payload={
            "approval_id": "approval-0001", "nonce": "nonce-00000001",
            "approval_record_sha256": "a" * 64, "repair_sha256": "b" * 64,
            "base_snapshot_sha256": "c" * 64, "after_snapshot_sha256": "d" * 64,
            "approval_policy_sha256": "e" * 64, "expires_at": 1_800_000_000,
        }, previous_record_sha256=None, signing_keys=signing_keys)


def _consume(signing_keys, previous):
    return build_event(
        event_id="event-consume-0001", event_type="approval_consumed",
        recorded_at="2026-11-29T10:01:00Z",
        actor={"actor_id": "writer-workflow", "actor_type": "github_workflow"},
        payload={"approval_id": "approval-0001", "nonce": "nonce-00000001",
                 "approval_record_sha256": "a" * 64, "operation_id": "operation-0001"},
        previous_record_sha256=previous, signing_keys=signing_keys)


def test_canonical_event_digest_and_signature_roundtrip():
    policy, keys = _policy_and_key()
    event = _issue(policy, keys)
    snapshot = LedgerSnapshot("1" * 40, "2" * 40, {event["event_id"] + ".json": event_bytes(event)})
    verified = verify_snapshot(snapshot, policy)
    assert verified.tip_digest == event["record_sha256"]
    assert verified.issued_approvals["approval-0001"]["nonce"] == "nonce-00000001"
    assert canonical_json(event).endswith(b"\n")


def test_rejects_duplicate_json_keys_even_when_last_value_is_valid():
    policy, keys = _policy_and_key()
    event = _issue(policy, keys)
    raw = event_bytes(event).replace(b'"event_id":"event-issue-0001",',
                                     b'"event_id":"event-issue-0001","event_id":"event-issue-0001",')
    with pytest.raises(LedgerIntegrityError, match="duplicate_json_key"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40,
            {event["event_id"] + ".json": raw}), policy)


def test_rejects_noncanonical_json_and_digest_tampering():
    policy, keys = _policy_and_key()
    event = _issue(policy, keys)
    pretty = json.dumps(event, indent=2).encode()
    with pytest.raises(LedgerIntegrityError, match="event_json_not_canonical"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40,
            {event["event_id"] + ".json": pretty}), policy)
    changed = copy.deepcopy(event)
    changed["payload"]["repair_sha256"] = "f" * 64
    with pytest.raises(LedgerIntegrityError, match="event_digest_mismatch"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40,
            {event["event_id"] + ".json": event_bytes(changed)}), policy)


def test_malformed_event_and_actor_enum_types_fail_closed():
    policy, keys = _policy_and_key()
    event = _issue(policy, keys)
    malformed = copy.deepcopy(event)
    malformed["event_type"] = []
    raw = canonical_json(malformed)
    with pytest.raises(LedgerIntegrityError, match="event_type_unsupported"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40,
            {event["event_id"] + ".json": raw}), policy)
    malformed = copy.deepcopy(event)
    malformed["actor"]["actor_type"] = []
    raw = canonical_json(malformed)
    with pytest.raises(LedgerIntegrityError, match="event_actor_invalid"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40,
            {event["event_id"] + ".json": raw}), policy)


def test_rejects_unknown_signer_and_invalid_signature():
    policy, keys = _policy_and_key()
    event = _issue(policy, keys)
    with pytest.raises(LedgerIntegrityError, match="event_signer_not_trusted"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40,
            {event["event_id"] + ".json": event_bytes(event)}), LedgerPolicy({}))
    bad = copy.deepcopy(event)
    bad["signatures"][0]["signature"] = "A" * 88
    with pytest.raises(LedgerIntegrityError):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40,
            {event["event_id"] + ".json": event_bytes(bad)}), policy)


def test_rejects_forked_predecessor_chain():
    policy, keys = _policy_and_key()
    first = _issue(policy, keys)
    events = [first]
    for event_id, stamp, digest in (
        ("event-second-0001", "2026-11-29T10:01:00Z", "f" * 64),
        ("event-third-0001", "2026-11-29T10:02:00Z", "1" * 64),
    ):
        events.append(build_event(event_id=event_id, event_type="trust_policy_changed",
            recorded_at=stamp, actor={"actor_id":"system","actor_type":"system"},
            payload={"policy_id":"policy-0001","policy_sha256":digest,"policy_version":"2"},
            previous_record_sha256=first["record_sha256"], signing_keys=keys))
    records = {e["event_id"] + ".json": event_bytes(e) for e in events}
    with pytest.raises(LedgerIntegrityError, match="ledger_chain_fork_detected"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40, records), policy)


def test_approval_consumption_is_single_use():
    policy, keys = _policy_and_key()
    first = _issue(policy, keys)
    consumed = _consume(keys, first["record_sha256"])
    records = {e["event_id"] + ".json": event_bytes(e) for e in (first, consumed)}
    verified = verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40, records), policy)
    assert verified.consumed_approvals == frozenset({"approval-0001"})
    replay = build_event(event_id="event-consume-0002", event_type="approval_consumed",
        recorded_at="2026-11-29T10:02:00Z", actor={"actor_id":"writer","actor_type":"github_workflow"},
        payload={"approval_id":"approval-0001","nonce":"nonce-00000001",
                 "approval_record_sha256":"a"*64,"operation_id":"operation-0002"},
        previous_record_sha256=consumed["record_sha256"], signing_keys=keys)
    records[replay["event_id"] + ".json"] = event_bytes(replay)
    with pytest.raises(LedgerPolicyError, match="approval_already_consumed"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40, records), policy)


def test_append_is_idempotent_after_lost_response():
    policy, keys = _policy_and_key()
    store = MemoryGitStore()
    before = store.read_snapshot()
    event = _issue(policy, keys)
    first_commit = append_event(store, expected_commit_sha=before.commit_sha, event=event, policy=policy)
    assert append_event(store, expected_commit_sha=before.commit_sha, event=event, policy=policy) == first_commit


def test_competing_consumers_get_exactly_one_commit_winner():
    policy, keys = _policy_and_key()
    store = MemoryGitStore()
    initial = store.read_snapshot()
    issue = _issue(policy, keys)
    append_event(store, expected_commit_sha=initial.commit_sha, event=issue, policy=policy)
    shared = store.read_snapshot()
    event_a = _consume(keys, issue["record_sha256"])
    event_b = build_event(event_id="event-consume-0002", event_type="approval_consumed",
        recorded_at="2026-11-29T10:01:01Z", actor={"actor_id":"writer-b","actor_type":"github_workflow"},
        payload={"approval_id":"approval-0001","nonce":"nonce-00000001",
                 "approval_record_sha256":"a"*64,"operation_id":"operation-0002"},
        previous_record_sha256=issue["record_sha256"], signing_keys=keys)
    store.barrier = threading.Barrier(2)
    def attempt(event):
        try:
            append_event(store, expected_commit_sha=shared.commit_sha, event=event, policy=policy)
            return "success"
        except LedgerConflict:
            return "conflict"
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, (event_a, event_b)))
    assert results.count("success") == 1
    assert results.count("conflict") == 1
    assert len(verify_snapshot(store.read_snapshot(), policy).ordered_events) == 2


def test_duplicate_approval_nonce_is_rejected():
    policy, keys = _policy_and_key()
    first = _issue(policy, keys)
    second = build_event(event_id="event-second-0001", event_type="approval_issued",
        recorded_at="2026-11-29T10:01:00Z", actor={"actor_id":"approver","actor_type":"human"},
        payload={"approval_id":"approval-0002","nonce":"nonce-00000001",
                 "approval_record_sha256":"1"*64,"repair_sha256":"2"*64,
                 "base_snapshot_sha256":"3"*64,"after_snapshot_sha256":"4"*64,
                 "approval_policy_sha256":"5"*64,"expires_at":1_800_000_000},
        previous_record_sha256=first["record_sha256"], signing_keys=keys)
    records = {e["event_id"] + ".json": event_bytes(e) for e in (first, second)}
    with pytest.raises(LedgerPolicyError, match="approval_id_or_nonce_reused"):
        verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40, records), policy)


def test_independent_tip_checkpoint_detects_deleted_final_event():
    from audit_engine.decision_ledger.ledger import LedgerIntegrityError
    policy, keys = _policy_and_key()
    first = _issue(policy, keys)
    second = build_event(event_id="event-policy-0001", event_type="trust_policy_changed",
        recorded_at="2026-11-29T10:01:00Z", actor={"actor_id":"system","actor_type":"system"},
        payload={"policy_id":"policy-0001","policy_sha256":"f"*64,"policy_version":"2"},
        previous_record_sha256=first["record_sha256"], signing_keys=keys)
    truncated = LedgerSnapshot("1" * 40, "2" * 40,
                               {first["event_id"] + ".json": event_bytes(first)})
    assert len(verify_snapshot(truncated, policy).ordered_events) == 1
    with pytest.raises(LedgerIntegrityError, match="ledger_tip_checkpoint_mismatch"):
        verify_snapshot(truncated, policy, expected_tip_digest=second["record_sha256"])


def test_record_order_comes_from_predecessor_digests():
    policy, keys = _policy_and_key()
    first = _issue(policy, keys)
    second = build_event(event_id="event-policy-0001", event_type="trust_policy_changed",
        recorded_at="2026-11-29T10:01:00Z", actor={"actor_id":"system","actor_type":"system"},
        payload={"policy_id":"policy-0001","policy_sha256":"f"*64,"policy_version":"2"},
        previous_record_sha256=first["record_sha256"], signing_keys=keys)
    records = {second["event_id"] + ".json": event_bytes(second),
               first["event_id"] + ".json": event_bytes(first)}
    verified = verify_snapshot(LedgerSnapshot("1" * 40, "2" * 40, records), policy)
    assert [item["event_id"] for item in verified.ordered_events] == [first["event_id"], second["event_id"]]


def test_snapshot_mapping_is_immutable():
    policy, keys = _policy_and_key()
    event = _issue(policy, keys)
    source = {event["event_id"] + ".json": event_bytes(event)}
    snapshot = LedgerSnapshot("1" * 40, "2" * 40, source)
    source.clear()
    with pytest.raises(TypeError):
        snapshot.records["other.json"] = b"{}"


def test_event_schema_rejects_unknown_payload_fields():
    policy, keys = _policy_and_key()
    event = _issue(policy, keys)
    schema_path = Path(__file__).resolve().parents[2] / "audit_engine" / "decision_ledger" / "schemas" / "ledger-event-v1.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    validator = jsonschema.Draft202012Validator(schema)
    assert validator.is_valid(event)
    invalid = copy.deepcopy(event)
    invalid["payload"]["unreviewed_authority"] = True
    assert not validator.is_valid(invalid)


class Response:
    def __init__(self, payload, status=200):
        self._payload = payload
        self.status_code = status

    def json(self):
        return self._payload


class FakeGitHubSession:
    def __init__(self):
        self.headers = {}
        self.ref = "a" * 40
        self.commits = {self.ref: {"tree": {"sha": "b" * 40}, "parents": []}}
        self.trees = {"b" * 40: []}
        self.blobs = {}
        self.calls = []
        self.timeout_after_patch = False
        self.other_ref_before_append = False
        self.truncated_value = False

    def request(self, method, url, json=None, timeout=None):
        path = urlsplit(url).path
        self.calls.append((method, path, json))
        if method == "GET" and "/git/ref/heads/" in path:
            if self.other_ref_before_append:
                self.ref = "c" * 40
                self.commits[self.ref] = {"tree": {"sha": "d" * 40}, "parents": []}
                self.trees["d" * 40] = []
                self.other_ref_before_append = False
            return Response({"object": {"sha": self.ref}})
        if method == "GET" and "/git/commits/" in path:
            return Response(self.commits[path.rsplit("/", 1)[-1]])
        if method == "GET" and "/git/trees/" in path:
            sha = path.rsplit("/", 1)[-1].split("?", 1)[0]
            return Response({"truncated": self.truncated_value, "tree": self.trees[sha]})
        if method == "GET" and "/git/blobs/" in path:
            sha = path.rsplit("/", 1)[-1]
            return Response({"sha": sha, "encoding": "base64",
                             "content": base64.b64encode(self.blobs[sha]).decode()})
        if method == "POST" and path.endswith("/git/blobs"):
            raw = json["content"].encode()
            sha = hashlib.sha1(
                b"blob " + str(len(raw)).encode("ascii") + b"\\0" + raw
            ).hexdigest()
            self.blobs[sha] = raw
            return Response({"sha": sha})
        if method == "POST" and path.endswith("/git/trees"):
            entries = list(self.trees[json["base_tree"]]) + list(json["tree"])
            sha = hashlib.sha1(repr(entries).encode()).hexdigest()
            self.trees[sha] = entries
            return Response({"sha": sha})
        if method == "POST" and path.endswith("/git/commits"):
            sha = hashlib.sha1((json["tree"] + json["parents"][0] + json["message"]).encode()).hexdigest()
            self.commits[sha] = {"tree": {"sha": json["tree"]},
                                 "parents": [{"sha": p} for p in json["parents"]]}
            self.last_commit_payload = json
            return Response({"sha": sha})
        if method == "PATCH" and "/git/refs/heads/" in path:
            assert json["force"] is False
            self.ref = json["sha"]
            if self.timeout_after_patch:
                self.timeout_after_patch = False
                raise requests.Timeout("response lost after server accepted update")
            return Response({"ref": "refs/heads/stage1/section-uuids"})
        raise AssertionError((method, path, json))


def _github_event():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw)
    signer = TrustedSigner("writer-key", public, 1_700_000_000, 1_900_000_000)
    policy = LedgerPolicy({"writer-key": signer})
    event = build_event(event_id="event-issue-0001", event_type="approval_issued",
        recorded_at="2026-11-29T10:00:00Z", actor={"actor_id":"approver","actor_type":"human"},
        payload={"approval_id":"approval-0001","nonce":"nonce-00000001",
                 "approval_record_sha256":"a"*64,"repair_sha256":"b"*64,
                 "base_snapshot_sha256":"c"*64,"after_snapshot_sha256":"d"*64,
                 "approval_policy_sha256":"e"*64,"expires_at":1_800_000_000},
        previous_record_sha256=None, signing_keys={"writer-key":private})
    return policy, event


def _github_store(session):
    return GitHubGitStore(repository="snoopdock/Finite_element_analysis_project",
        branch="stage1/section-uuids", token="test-token", session=session)


def test_github_adapter_uses_single_parent_and_nonforce_ref_update():
    policy, event = _github_event()
    session = FakeGitHubSession()
    store = _github_store(session)
    before = store.read_snapshot()
    result = store.append(expected_commit_sha=before.commit_sha,
                          event_path=event["event_id"] + ".json", event_bytes=event_bytes(event))
    after = store.read_snapshot()
    assert result == after.commit_sha
    assert after.records[event["event_id"] + ".json"] == event_bytes(event)
    assert session.last_commit_payload["parents"] == [before.commit_sha]
    patch = [call for call in session.calls if call[0] == "PATCH"][-1]
    assert patch[2]["force"] is False
    assert len(verify_snapshot(after, policy).ordered_events) == 1


def test_github_adapter_rereads_after_timeout_and_confirms_accepted_update():
    _, event = _github_event()
    session = FakeGitHubSession()
    session.timeout_after_patch = True
    store = _github_store(session)
    before = store.read_snapshot()
    result = store.append(expected_commit_sha=before.commit_sha,
                          event_path=event["event_id"] + ".json", event_bytes=event_bytes(event))
    assert result == session.ref
    assert event["event_id"] + ".json" in store.read_snapshot().records


def test_github_adapter_rejects_stale_parent_before_creating_objects():
    _, event = _github_event()
    session = FakeGitHubSession()
    session.other_ref_before_append = True
    store = _github_store(session)
    with pytest.raises(LedgerConflict, match="ledger_tip_changed_before_git_object_creation"):
        store.append(expected_commit_sha="a" * 40,
                     event_path=event["event_id"] + ".json", event_bytes=event_bytes(event))
    assert not any(call[0] == "POST" for call in session.calls)


def test_github_adapter_rejects_tree_response_without_confirmed_completeness():
    _, _ = _github_event()
    session = FakeGitHubSession()
    session.truncated_value = None
    store = _github_store(session)
    with pytest.raises(LedgerIntegrityError, match="github_tree_response_truncated_or_unconfirmed"):
        store.read_snapshot()
