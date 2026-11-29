"""Git-backed AE-29 approval issue and one-time consumption adapter.

This adapter deliberately leaves the existing SQLite path intact. It verifies
AE-29 approval records with the existing cryptographic verifier, then records
issuance/consumption in the M7.5.38 append-only Git ledger. It never executes
repairs or grants repository mutation authority.
"""
from __future__ import annotations

from datetime import datetime, timezone
import copy
from typing import Any, Mapping

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from audit_engine.decision_ledger.ledger import (
    GitLedgerStore,
    LedgerPolicy,
    LedgerSnapshot,
    VerifiedLedger,
    append_event,
    build_event,
    verify_snapshot,
    event_bytes,
)
from .remediation_trust import (
    RemediationTrustError,
    verify_ed25519_repair_approval,
)


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise RemediationTrustError(code)


def _receipt_from_event(event: Mapping[str, Any], commit_sha: str, issue: Mapping[str, Any], verified: Mapping[str, Any]) -> dict[str, Any]:
    payload = event["payload"]
    receipt_body = {
        "schema_version": "ae29/approval-consumption-receipt/v1",
        "approval_id": payload["approval_id"],
        "approval_record_sha256": payload["approval_record_sha256"],
        "repair_sha256": issue["repair_sha256"],
        "base_snapshot_sha256": issue["base_snapshot_sha256"],
        "after_snapshot_sha256": issue["after_snapshot_sha256"],
        "approval_policy_sha256": issue["approval_policy_sha256"],
        "consumed_at": int(datetime.fromisoformat(event["recorded_at"].replace("Z", "+00:00")).timestamp()),
        "ledger_schema_version": "ae29-approval-ledger-v1",
        "repository_mutation_authorized": False,
    }
    import hashlib
    import json
    receipt = dict(receipt_body)
    receipt["receipt_sha256"] = hashlib.sha256(
        (json.dumps(receipt_body, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")
    ).hexdigest()
    return {
        "consumption_receipt": receipt,
        "approval_verification": copy.deepcopy(dict(verified)),
        "ledger_receipt": {
            "event_id": event["event_id"],
            "event_sha256": event["record_sha256"],
            "commit_sha": commit_sha,
        },
        "repair_authorized": False,
        "repository_mutation_authorized": False,
        "commit_or_merge_authorized": False,
    }


def append_verified_approval_issue_git(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any] | None,
    expected_policy_sha256: str | None,
    trusted_public_keys: Mapping[str, bytes] | None,
    now_epoch: int,
    event_id: str,
    recorded_at: str,
    actor: Mapping[str, str],
    signing_keys: Mapping[str, Ed25519PrivateKey | bytes],
    store: GitLedgerStore,
    ledger_policy: LedgerPolicy,
    expected_commit_sha: str,
) -> str:
    """Verify an AE-29 signature and append its approval issuance event."""
    verified_approval = verify_ed25519_repair_approval(
        repair_proposal=repair_proposal, approval_record=approval_record,
        trusted_policy=trusted_policy, expected_policy_sha256=expected_policy_sha256,
        trusted_public_keys=trusted_public_keys, now_epoch=now_epoch,
    )
    _require(recorded_at == datetime.fromtimestamp(now_epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "git_approval_issue_recorded_at_mismatch")
    _require(verified_approval.get("approval_verified") is True
             and verified_approval.get("repair_authorized") is False
             and verified_approval.get("repository_mutation_authorized") is False,
             "git_approval_issue_requires_verified_non_authorizing_approval")
    payload = {
        "approval_id": verified_approval["approval_id"],
        "nonce": verified_approval["nonce"],
        "approval_record_sha256": verified_approval["approval_record_sha256"],
        "repair_sha256": verified_approval["repair_sha256"],
        "base_snapshot_sha256": verified_approval["base_snapshot_sha256"],
        "after_snapshot_sha256": verified_approval["after_snapshot_sha256"],
        "approval_policy_sha256": verified_approval["approval_policy_sha256"],
        "expires_at": verified_approval["expires_at"],
    }
    snapshot = store.read_snapshot()
    state = verify_snapshot(snapshot, ledger_policy)
    for prior in state.ordered_events:
        if prior["event_id"] == event_id:
            _require(prior["event_type"] == "approval_issued"
                     and prior["payload"] == payload,
                     "git_approval_issue_event_id_reused_with_different_binding")
            return snapshot.commit_sha
    _require(verified_approval["approval_id"] not in state.issued_approvals,
             "git_approval_already_issued")
    _require(snapshot.commit_sha == expected_commit_sha,
             "git_approval_issue_expected_commit_mismatch")
    event = build_event(
        event_id=event_id, event_type="approval_issued", recorded_at=recorded_at,
        actor=actor, payload=payload, previous_record_sha256=state.tip_digest,
        signing_keys=signing_keys,
    )
    return append_event(store, expected_commit_sha=expected_commit_sha,
                        event=event, policy=ledger_policy)


def consume_ed25519_repair_approval_once_git(
    *,
    repair_proposal: Mapping[str, Any],
    approval_record: Mapping[str, Any],
    trusted_policy: Mapping[str, Any] | None,
    expected_policy_sha256: str | None,
    trusted_public_keys: Mapping[str, bytes] | None,
    now_epoch: int,
    operation_id: str,
    event_id: str,
    actor: Mapping[str, str],
    signing_keys: Mapping[str, Ed25519PrivateKey | bytes],
    store: GitLedgerStore,
    ledger_policy: LedgerPolicy,
    expected_tip_digest: str | None = None,
) -> dict[str, Any]:
    """Verify and persist one-time approval consumption in the Git ledger.

    A repeated call for the same operation is idempotent only when the
    already-authoritative event has exactly the same approval bindings.
    Competing consumers race on one expected commit; the Git ref CAS permits
    one winner and returns a conflict to the loser.
    """
    verified = verify_ed25519_repair_approval(
        repair_proposal=repair_proposal, approval_record=approval_record,
        trusted_policy=trusted_policy, expected_policy_sha256=expected_policy_sha256,
        trusted_public_keys=trusted_public_keys, now_epoch=now_epoch,
    )
    _require(isinstance(operation_id, str) and operation_id.strip(),
             "git_approval_operation_id_required")
    _require(isinstance(event_id, str) and event_id.strip(),
             "git_approval_event_id_required")
    snapshot = store.read_snapshot()
    state: VerifiedLedger = verify_snapshot(
        snapshot, ledger_policy, expected_tip_digest=expected_tip_digest
    )
    approval_id = verified["approval_id"]
    approval_digest = verified["approval_record_sha256"]
    issue = state.issued_approvals.get(approval_id)
    _require(issue is not None, "git_approval_issue_event_missing")
    expected_bindings = {
        "nonce": verified["nonce"],
        "approval_record_sha256": approval_digest,
        "repair_sha256": verified["repair_sha256"],
        "base_snapshot_sha256": verified["base_snapshot_sha256"],
        "after_snapshot_sha256": verified["after_snapshot_sha256"],
        "approval_policy_sha256": verified["approval_policy_sha256"],
    }
    _require(all(issue.get(key) == value for key, value in expected_bindings.items()),
             "git_approval_issue_binding_mismatch")

    # Idempotent recovery is checked before the consumed-state rejection.
    for prior in state.ordered_events:
        if (prior["event_type"] == "approval_consumed"
                and prior["payload"].get("operation_id") == operation_id):
            _require(prior["payload"] == {
                "approval_id": approval_id,
                "nonce": verified["nonce"],
                "approval_record_sha256": approval_digest,
                "operation_id": operation_id,
            }, "git_approval_operation_id_reused_with_different_binding")
            return _receipt_from_event(prior, snapshot.commit_sha, issue, verified)

    _require(approval_id not in state.consumed_approvals,
             "approval_id_or_nonce_already_consumed")
    _require(approval_id not in state.revoked_approvals,
             "approval_revoked")
    _require(issue["expires_at"] > now_epoch, "approval_expired_before_consumption")
    timestamp = datetime.fromtimestamp(now_epoch, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "approval_id": approval_id,
        "nonce": verified["nonce"],
        "approval_record_sha256": approval_digest,
        "operation_id": operation_id,
    }
    event = build_event(
        event_id=event_id, event_type="approval_consumed", recorded_at=timestamp,
        actor=actor, payload=payload, previous_record_sha256=state.tip_digest,
        signing_keys=signing_keys,
    )
    candidate_records = dict(snapshot.records)
    candidate_records[event_id + ".json"] = event_bytes(event)
    candidate = LedgerSnapshot(snapshot.commit_sha, snapshot.tree_sha, candidate_records)
    verify_snapshot(candidate, ledger_policy, expected_tip_digest=event["record_sha256"])
    commit_sha = append_event(
        store, expected_commit_sha=snapshot.commit_sha, event=event, policy=ledger_policy
    )
    return _receipt_from_event(event, commit_sha, issue, verified)
