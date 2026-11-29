from __future__ import annotations

import hashlib
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.decision_ledger.approval_consumption import (
    ApprovalConsumptionError, ApprovalOperationConflict, consume_approval,
)
from audit_engine.decision_ledger.ledger import (
    LedgerConflict, LedgerSnapshot, LedgerPolicy, TrustedSigner,
    LedgerAmbiguousOutcome, build_event, event_bytes, verify_snapshot,
)

NOW = 1_795_953_600
STAMP = "2026-11-29T12:00:00Z"
APPROVAL_ID = "approval-00001"
NONCE = "nonce-0000001"
APPROVAL_DIGEST = "a" * 64
OPERATION_ID = "operation-00001"
EVENT_ID = "consume-000001"
ACTOR = {"actor_id": "p4h-test", "actor_type": "system"}


class FakeGitStore:
    """Atomic expected-tip fake; no network, token or repository writes."""
    def __init__(self, snapshot):
        self.snapshot = snapshot
        self.lock = threading.Lock()
        self.before_append = None
        self.lose_response = False
        self.ambiguous_before_commit = False
        self.read_barrier = None
        self.read_count = 0
        self.parents = {}

    def is_descendant(self, ancestor, descendant):
        cursor = descendant
        seen = set()
        while cursor not in seen:
            if cursor == ancestor:
                return True
            seen.add(cursor)
            cursor = self.parents.get(cursor)
            if cursor is None:
                return False
        return False

    def read_snapshot(self):
        barrier = None
        with self.lock:
            self.read_count += 1
            if self.read_barrier is not None and self.read_count <= 2:
                barrier = self.read_barrier
            snap = self.snapshot
        if barrier is not None:
            barrier.wait(timeout=5)
        return snap

    def append(self, *, expected_commit_sha, event_path, event_bytes):
        with self.lock:
            hook, self.before_append = self.before_append, None
        if hook is not None:
            hook(self)
        if self.ambiguous_before_commit:
            self.ambiguous_before_commit = False
            raise LedgerAmbiguousOutcome("simulated_transport_timeout_before_ref_update")
        with self.lock:
            if self.snapshot.commit_sha != expected_commit_sha:
                raise LedgerConflict("fake_expected_tip_mismatch")
            if event_path in self.snapshot.records:
                raise LedgerConflict("fake_event_path_exists")
            records = dict(self.snapshot.records)
            records[event_path] = event_bytes
            next_sha = hashlib.sha1(
                (self.snapshot.commit_sha + event_path + event_bytes.decode()).encode()
            ).hexdigest()
            self.snapshot = LedgerSnapshot(next_sha, hashlib.sha1(next_sha.encode()).hexdigest(), records)
            self.parents[next_sha] = expected_commit_sha
            committed = next_sha
            lose = self.lose_response
            self.lose_response = False
        if lose:
            raise LedgerAmbiguousOutcome("simulated_response_lost_after_commit")
        return committed


def setup_store():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes_raw()
    policy = LedgerPolicy({
        "ledger-key": TrustedSigner(
            "ledger-key", public, NOW - 1000, NOW + 100_000,
            roles=frozenset({"ledger_approver"}),
        )
    })
    issued = build_event(
        event_id="issue-000001", event_type="approval_issued",
        recorded_at=STAMP, actor=ACTOR,
        payload={
            "approval_id": APPROVAL_ID, "nonce": NONCE,
            "approval_record_sha256": APPROVAL_DIGEST,
            "repair_sha256": "b" * 64, "base_snapshot_sha256": "c" * 64,
            "after_snapshot_sha256": "d" * 64,
            "approval_policy_sha256": "e" * 64,
            "expires_at": NOW + 3600,
        },
        previous_record_sha256=None, signing_keys={"ledger-key": private},
    )
    commit = "1" * 40
    snapshot = LedgerSnapshot(commit, "2" * 40, {"issue-000001.json": event_bytes(issued)})
    return FakeGitStore(snapshot), policy, private, commit


def invoke(store, policy, private, *, expected=None, operation=OPERATION_ID,
           event_id=EVENT_ID, approval=APPROVAL_ID, nonce=NONCE,
           digest=APPROVAL_DIGEST, clock=lambda: NOW, retries=2):
    if expected is None:
        expected = store.snapshot.commit_sha
    return consume_approval(
        store, expected_commit_sha=expected, approval_id=approval,
        nonce=nonce, approval_record_sha256=digest,
        operation_id=operation, event_id=event_id, actor=ACTOR,
        signing_keys={"ledger-key": private}, policy=policy,
        now_epoch=clock, recorded_at=lambda: STAMP, max_retries=retries,
    )


def append_revocation(store, private, policy):
    snap = store.snapshot
    state = verify_snapshot(snap, policy)
    event = build_event(
        event_id="revoke-000001", event_type="approval_revoked",
        recorded_at=STAMP, actor=ACTOR,
        payload={"approval_id": APPROVAL_ID, "reason": "concurrent revocation"},
        previous_record_sha256=state.tip_digest, signing_keys={"ledger-key": private},
    )
    records = dict(snap.records)
    records["revoke-000001.json"] = event_bytes(event)
    sha = hashlib.sha1((snap.commit_sha + "revocation").encode()).hexdigest()
    store.parents[sha] = snap.commit_sha
    store.snapshot = LedgerSnapshot(sha, hashlib.sha1(sha.encode()).hexdigest(), records)


def test_consumption_is_signed_and_explicitly_non_authorizing():
    store, policy, private, expected = setup_store()
    result = invoke(store, policy, private, expected=expected)
    state = verify_snapshot(store.snapshot, policy)
    assert result.approval_id == APPROVAL_ID
    assert result.operation_id == OPERATION_ID
    assert result.event_digest == state.tip_digest
    assert APPROVAL_ID in state.consumed_approvals
    assert OPERATION_ID in state.used_operation_ids
    assert result.execution_authorized is False
    assert result.repository_mutation_authorized is False


def test_stale_initial_expected_commit_requires_fresh_p4g_verification():
    store, policy, private, expected = setup_store()
    invoke(store, policy, private, expected=expected)
    with pytest.raises(ApprovalConsumptionError, match="stale_expected_commit_requires_reverification"):
        invoke(store, policy, private, expected=expected, operation="operation-00002",
               event_id="consume-000002")


def test_lost_response_recovers_exact_authoritative_event_without_duplicate():
    store, policy, private, _ = setup_store()
    store.lose_response = True
    result = invoke(store, policy, private)
    assert result.recovered_after_ambiguous_outcome is True
    assert result.idempotent_replay is False
    state = verify_snapshot(store.snapshot, policy)
    assert sum(e["event_type"] == "approval_consumed" for e in state.ordered_events) == 1


def test_known_success_retry_returns_original_event_receipt_even_with_original_stale_tip():
    store, policy, private, original_tip = setup_store()
    first = invoke(store, policy, private, expected=original_tip)
    second = invoke(store, policy, private, expected=original_tip,
                    event_id="consume-retry-001")
    assert second.idempotent_replay is True
    assert second.event_id == first.event_id
    assert second.event_digest == first.event_digest
    assert len([e for e in verify_snapshot(store.snapshot, policy).ordered_events
                if e["event_type"] == "approval_consumed"]) == 1


def test_operation_id_cannot_be_reused_with_different_payload():
    store, policy, private, _ = setup_store()
    invoke(store, policy, private)
    with pytest.raises(ApprovalOperationConflict, match="operation_id_reused"):
        invoke(store, policy, private, expected=store.snapshot.commit_sha,
               nonce="nonce-substituted", event_id="consume-000002")


def test_two_concurrent_consumers_have_exactly_one_winner():
    store, policy, private, expected = setup_store()
    store.read_barrier = threading.Barrier(2)
    def run(index):
        try:
            return invoke(store, policy, private, expected=expected,
                          operation=f"operation-{index:05d}",
                          event_id=f"consume-{index:06d}", retries=3)
        except Exception as exc:
            return exc
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(run, (1, 2)))
    successes = [r for r in results if not isinstance(r, Exception)]
    assert len(successes) == 1
    state = verify_snapshot(store.snapshot, policy)
    assert len([e for e in state.ordered_events if e["event_type"] == "approval_consumed"]) == 1
    assert APPROVAL_ID in state.consumed_approvals


def test_expiry_is_rechecked_between_verification_and_append():
    store, policy, private, _ = setup_store()
    ticks = iter((NOW + 3599, NOW + 3600))
    with pytest.raises(ApprovalConsumptionError, match="approval_expired_at_consumption_boundary"):
        invoke(store, policy, private, clock=lambda: next(ticks))


def test_revocation_winning_cas_race_blocks_consumption():
    store, policy, private, _ = setup_store()
    store.before_append = lambda target: append_revocation(target, private, policy)
    with pytest.raises(ApprovalConsumptionError, match="approval_revoked"):
        invoke(store, policy, private)
    state = verify_snapshot(store.snapshot, policy)
    assert APPROVAL_ID in state.revoked_approvals
    assert APPROVAL_ID not in state.consumed_approvals


def test_unrelated_append_conflict_reloads_and_rechecks_before_retry():
    store, policy, private, _ = setup_store()
    def unrelated(target):
        snap = target.snapshot
        state = verify_snapshot(snap, policy)
        event = build_event(
            event_id="policy-000001", event_type="trust_policy_changed",
            recorded_at=STAMP, actor=ACTOR,
            payload={"policy_id": "policy-test", "policy_sha256": "f" * 64,
                     "policy_version": "1"},
            previous_record_sha256=state.tip_digest,
            signing_keys={"ledger-key": private},
        )
        records = dict(snap.records)
        records["policy-000001.json"] = event_bytes(event)
        sha = hashlib.sha1((snap.commit_sha + "unrelated").encode()).hexdigest()
        target.parents[sha] = snap.commit_sha
        target.snapshot = LedgerSnapshot(sha, hashlib.sha1(sha.encode()).hexdigest(), records)
    store.before_append = unrelated
    result = invoke(store, policy, private, retries=2)
    state = verify_snapshot(store.snapshot, policy)
    assert result.approval_id == APPROVAL_ID
    assert len(state.ordered_events) == 3
    assert state.ordered_events[-1]["event_type"] == "approval_consumed"


def test_invalid_or_unreadable_authority_fails_closed():
    store, policy, private, _ = setup_store()
    def broken():
        raise OSError("network unavailable")
    store.read_snapshot = broken
    with pytest.raises(ApprovalConsumptionError, match="initial_authoritative_read_failed"):
        invoke(store, policy, private)


def test_ref_rewind_or_fork_during_cas_is_rejected():
    for mode in ("rewind", "fork"):
        store, policy, private, _ = setup_store()
        def substitute(target):
            original = target.snapshot
            if mode == "rewind":
                # A prior, truncated snapshot is not a descendant of the
                # P4-G-verified tip.
                sha = "0" * 40
                target.snapshot = LedgerSnapshot(sha, "3" * 40, {})
            else:
                # A different valid-looking chain rooted independently is
                # still not a Git descendant of the verified commit.
                event = build_event(
                    event_id="fork-root-001", event_type="trust_policy_changed",
                    recorded_at=STAMP, actor=ACTOR,
                    payload={"policy_id": "fork-policy", "policy_sha256": "f" * 64,
                             "policy_version": "1"},
                    previous_record_sha256=None,
                    signing_keys={"ledger-key": private},
                )
                records = {"fork-root-001.json": event_bytes(event)}
                sha = hashlib.sha1((original.commit_sha + "fork").encode()).hexdigest()
                target.snapshot = LedgerSnapshot(sha, hashlib.sha1(sha.encode()).hexdigest(), records)
        store.before_append = substitute
        with pytest.raises(ApprovalConsumptionError, match="ledger_ref_not_descendant_of_verified_tip"):
            invoke(store, policy, private)


def test_conflict_retry_budget_is_bounded():
    store, policy, private, _ = setup_store()
    attempts = {"count": 0}
    def always_conflict(**_kwargs):
        attempts["count"] += 1
        raise LedgerConflict("simulated_persistent_cas_conflict")
    store.append = always_conflict
    with pytest.raises(ApprovalConsumptionError, match="cas_conflict_retry_budget_exhausted"):
        invoke(store, policy, private, retries=2)
    assert attempts["count"] == 3


def test_ambiguous_precommit_response_retries_only_after_ref_recheck():
    store, policy, private, _ = setup_store()
    store.ambiguous_before_commit = True
    result = invoke(store, policy, private, retries=1)
    assert result.recovered_after_ambiguous_outcome is False
    state = verify_snapshot(store.snapshot, policy)
    assert len([e for e in state.ordered_events if e["event_type"] == "approval_consumed"]) == 1
