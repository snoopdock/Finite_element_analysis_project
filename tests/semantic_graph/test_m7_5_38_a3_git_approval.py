from __future__ import annotations

import base64
import hashlib
import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.decision_ledger.ledger import (
    LedgerConflict, LedgerPolicy, LedgerSnapshot, TrustedSigner, verify_snapshot,
)
from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29 import (
    RemediationTrustError,
    append_verified_approval_issue_git,
    consume_ed25519_repair_approval_once,
    consume_ed25519_repair_approval_once_git,
)
import audit_engine.semantic_audit.ae29.git_approval as git_approval
from audit_engine.semantic_audit.ae29.remediation_trust import (
    APPROVAL_ED25519_POLICY_SCHEMA, APPROVAL_ED25519_SCHEMA,
    verify_ed25519_repair_approval,
)


NOW = 1_795_946_400
EXPIRES = 1_800_000_000


class MemoryGitStore:
    """Shared durable-state test double with compare-and-swap append semantics."""

    def __init__(self, shared=None):
        self.shared = shared or {
            "commit": "1" * 40,
            "tree": "2" * 40,
            "records": {},
            "lock": threading.Lock(),
            "barrier": None,
        }

    def read_snapshot(self):
        with self.shared["lock"]:
            return LedgerSnapshot(self.shared["commit"], self.shared["tree"],
                                  dict(self.shared["records"]))

    def append(self, *, expected_commit_sha, event_path, event_bytes):
        barrier = self.shared.get("barrier")
        if barrier is not None:
            barrier.wait(timeout=5)
        with self.shared["lock"]:
            if self.shared["commit"] != expected_commit_sha:
                raise LedgerConflict("non_fast_forward")
            if event_path in self.shared["records"]:
                raise LedgerConflict("path_already_exists")
            self.shared["records"][event_path] = event_bytes
            next_commit = hashlib.sha1(
                (self.shared["commit"] + event_path + hashlib.sha256(event_bytes).hexdigest()).encode()
            ).hexdigest()
            self.shared["commit"] = next_commit
            self.shared["tree"] = hashlib.sha1(
                (self.shared["tree"] + event_path + hashlib.sha256(event_bytes).hexdigest()).encode()
            ).hexdigest()
            return next_commit


@pytest.fixture
def setup_ledger(monkeypatch):
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw
    )
    policy = LedgerPolicy({
        "ledger-key": TrustedSigner("ledger-key", public, 1_700_000_000, 1_900_000_000)
    })
    signing = {"ledger-key": private}
    store = MemoryGitStore()
    verified = {
        "approval_verified": True,
        "approval_id": "approval-0001",
        "nonce": "nonce-000000000001",
        "expires_at": EXPIRES,
        "approval_record_sha256": "a" * 64,
        "repair_sha256": "b" * 64,
        "base_snapshot_sha256": "c" * 64,
        "after_snapshot_sha256": "d" * 64,
        "approval_policy_sha256": "e" * 64,
        "repair_authorized": False,
        "repository_mutation_authorized": False,
    }
    monkeypatch.setattr(git_approval, "verify_ed25519_repair_approval",
                        lambda **_kwargs: dict(verified))
    issue_commit = append_verified_approval_issue_git(
        repair_proposal={"fixture": "proposal"},
        approval_record={"fixture": "approval"},
        trusted_policy={"fixture": "policy"},
        expected_policy_sha256="f" * 64,
        trusted_public_keys={"fixture": b"\\0" * 32},
        now_epoch=NOW,
        event_id="issue-event-0001",
        recorded_at="2026-11-29T10:00:00Z",
        actor={"actor_id": "approver", "actor_type": "human"},
        signing_keys=signing, store=store, ledger_policy=policy,
        expected_commit_sha=store.read_snapshot().commit_sha,
    )
    return {
        "store": store, "policy": policy, "signing": signing,
        "verified": verified, "issue_commit": issue_commit,
    }


def _consume(env, *, operation_id="operation-0001", event_id="consume-event-0001"):
    return consume_ed25519_repair_approval_once_git(
        repair_proposal={"fixture": "proposal"},
        approval_record={"fixture": "approval"},
        trusted_policy={"fixture": "policy"},
        expected_policy_sha256="f" * 64,
        trusted_public_keys={"fixture": b"\0" * 32},
        now_epoch=NOW,
        operation_id=operation_id,
        event_id=event_id,
        actor={"actor_id": "writer-workflow", "actor_type": "github_workflow"},
        signing_keys=env["signing"],
        store=env["store"],
        ledger_policy=env["policy"],
    )


def test_git_approval_consumption_is_persistent_across_store_instances(setup_ledger):
    env = setup_ledger
    first = _consume(env)
    reopened = MemoryGitStore(env["store"].shared)
    verified = verify_snapshot(reopened.read_snapshot(), env["policy"])
    assert "approval-0001" in verified.consumed_approvals
    assert first["repository_mutation_authorized"] is False
    assert first["commit_or_merge_authorized"] is False
    assert first["ledger_receipt"]["commit_sha"] == reopened.read_snapshot().commit_sha


def test_same_operation_recovers_idempotently_after_lost_response(setup_ledger):
    env = setup_ledger
    first = _consume(env)
    before = env["store"].read_snapshot().commit_sha
    second = _consume(env)
    assert second == first
    assert env["store"].read_snapshot().commit_sha == before


def test_consumed_approval_cannot_be_resurrected_by_new_operation(setup_ledger):
    env = setup_ledger
    _consume(env)
    with pytest.raises(RemediationTrustError, match="approval_id_or_nonce_already_consumed"):
        _consume(env, operation_id="operation-0002", event_id="consume-event-0002")
    assert len(verify_snapshot(env["store"].read_snapshot(), env["policy"]).ordered_events) == 2


def test_competing_git_consumers_have_exactly_one_winner(setup_ledger):
    env = setup_ledger
    env["store"].shared["barrier"] = threading.Barrier(2)

    def attempt(index):
        try:
            return _consume(
                env,
                operation_id=f"operation-000{index}",
                event_id=f"consume-event-000{index}",
            )
        except LedgerConflict:
            return "conflict"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, (1, 2)))
    assert sum(result != "conflict" for result in results) == 1
    assert results.count("conflict") == 1
    state = verify_snapshot(env["store"].read_snapshot(), env["policy"])
    assert state.consumed_approvals == frozenset({"approval-0001"})
    assert len(state.ordered_events) == 2


def test_issue_and_consumption_bind_exact_approval_digest(setup_ledger):
    env = setup_ledger
    issue = verify_snapshot(env["store"].read_snapshot(), env["policy"]).issued_approvals["approval-0001"]
    assert issue["approval_record_sha256"] == env["verified"]["approval_record_sha256"]
    assert issue["expires_at"] == EXPIRES
    result = _consume(env)
    assert result["consumption_receipt"]["approval_record_sha256"] == "a" * 64
    assert result["consumption_receipt"]["repository_mutation_authorized"] is False
    assert result["approval_verification"]["approval_verified"] is True


def test_existing_sqlite_approval_consumption_api_remains_available():
    # A3 adds a parallel Git-backed path; it does not replace the AE-29 API.
    assert callable(consume_ed25519_repair_approval_once)


def test_approval_issue_retry_is_idempotent(setup_ledger):
    env = setup_ledger
    result = append_verified_approval_issue_git(
        repair_proposal={"fixture": "proposal"},
        approval_record={"fixture": "approval"},
        trusted_policy={"fixture": "policy"},
        expected_policy_sha256="f" * 64,
        trusted_public_keys={"fixture": b"\\0" * 32},
        now_epoch=NOW,
        event_id="issue-event-0001",
        recorded_at="2026-11-29T10:00:00Z",
        actor={"actor_id": "approver", "actor_type": "human"},
        signing_keys=env["signing"], store=env["store"],
        ledger_policy=env["policy"], expected_commit_sha="1" * 40,
    )
    assert result == env["issue_commit"]
    assert len(verify_snapshot(env["store"].read_snapshot(), env["policy"]).ordered_events) == 1


def test_issue_timestamp_must_match_verification_time(setup_ledger):
    env = setup_ledger
    with pytest.raises(RemediationTrustError, match="git_approval_issue_recorded_at_mismatch"):
        append_verified_approval_issue_git(
            repair_proposal={"fixture": "proposal"},
            approval_record={"fixture": "approval"},
            trusted_policy={"fixture": "policy"},
            expected_policy_sha256="f" * 64,
            trusted_public_keys={"fixture": b"\\\\0" * 32},
            now_epoch=NOW,
            event_id="issue-event-0002",
            recorded_at="2026-11-29T09:59:59Z",
            actor={"actor_id": "approver", "actor_type": "human"},
            signing_keys=env["signing"], store=env["store"],
            ledger_policy=env["policy"],
            expected_commit_sha=env["store"].read_snapshot().commit_sha,
        )


def test_real_ed25519_approval_flows_through_git_issue_and_consumption(setup_ledger, monkeypatch):
    env = setup_ledger
    monkeypatch.setattr(git_approval, "verify_ed25519_repair_approval",
                        verify_ed25519_repair_approval)

    approval_private = Ed25519PrivateKey.generate()
    approval_public = approval_private.public_key().public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw
    )
    proposal = {
        "schema_version": "ae29/deterministic-repair-proposal/v1",
        "status": "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY",
        "base_snapshot_sha256": "1" * 64,
        "after_snapshot_sha256": "2" * 64,
        "approval": {"status": "NOT_CONFIGURED"},
        "authority": {
            "repair_authorized": False,
            "repository_mutation_authorized": False,
            "commit_or_merge_authorized": False,
            "production_approval": False,
        },
    }
    proposal["repair_sha256"] = sha(canonical(proposal))
    policy_body = {
        "schema_version": APPROVAL_ED25519_POLICY_SCHEMA,
        "policy_id": "approval-policy-a3",
        "policy_version": "1",
        "algorithm": "Ed25519",
        "max_approval_lifetime_seconds": 3600,
        "signers": [{
            "key_id": "approver-key-a3",
            "public_key_sha256": hashlib.sha256(approval_public).hexdigest(),
            "not_before": NOW - 600,
            "not_after": NOW + 7200,
            "revoked": False,
        }],
    }
    policy_digest = sha(canonical(policy_body))
    policy = {**policy_body, "policy_sha256": policy_digest}
    approval_body = {
        "schema_version": APPROVAL_ED25519_SCHEMA,
        "approval_id": "approval-real-a3",
        "repair_sha256": proposal["repair_sha256"],
        "base_snapshot_sha256": proposal["base_snapshot_sha256"],
        "after_snapshot_sha256": proposal["after_snapshot_sha256"],
        "policy_id": policy_body["policy_id"],
        "policy_version": policy_body["policy_version"],
        "signer_key_id": "approver-key-a3",
        "issued_at": NOW - 60,
        "expires_at": NOW + 1800,
        "nonce": "nonce-real-a3-000001",
    }
    signature = approval_private.sign(
        b"AE29-REPAIR-APPROVAL-V1\\\\0" + canonical(approval_body)
    )
    approval_record = {
        **approval_body,
        "signature_ed25519": base64.b64encode(signature).decode("ascii"),
    }
    trusted_keys = {"approver-key-a3": approval_public}
    common = {
        "repair_proposal": proposal,
        "approval_record": approval_record,
        "trusted_policy": policy,
        "expected_policy_sha256": policy_digest,
        "trusted_public_keys": trusted_keys,
        "now_epoch": NOW,
    }
    append_verified_approval_issue_git(
        **common,
        event_id="issue-real-event-a3",
        recorded_at="2026-11-29T10:00:00Z",
        actor={"actor_id": "approver", "actor_type": "human"},
        signing_keys=env["signing"], store=env["store"],
        ledger_policy=env["policy"],
        expected_commit_sha=env["store"].read_snapshot().commit_sha,
    )
    result = consume_ed25519_repair_approval_once_git(
        **common,
        operation_id="operation-real-a3",
        event_id="consume-real-event-a3",
        actor={"actor_id": "writer-workflow", "actor_type": "github_workflow"},
        signing_keys=env["signing"], store=env["store"],
        ledger_policy=env["policy"],
    )
    assert result["approval_verification"]["approval_verified"] is True
    assert result["consumption_receipt"]["approval_id"] == "approval-real-a3"
    assert result["repository_mutation_authorized"] is False
