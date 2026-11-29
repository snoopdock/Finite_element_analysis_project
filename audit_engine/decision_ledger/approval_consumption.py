"""P4-H atomic approval-consumption coordinator.

This is a bounded Git-CAS transaction coordinator, not a privileged writer.
The supplied store is an adapter; signing keys and policy are caller-owned.
Every retry reconstructs authoritative state and re-evaluates expiry,
revocation, consumption and operation-id bindings before attempting CAS.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from collections.abc import Callable, Mapping
from typing import Any

from .ledger import (
    GitLedgerStore, LedgerAmbiguousOutcome, LedgerConflict, LedgerPolicy,
    LedgerSnapshot, VerifiedLedger, append_event, build_event, verify_snapshot,
)

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
_DIGEST = re.compile(r"^[0-9a-f]{64}$")
_SHA = re.compile(r"^[0-9a-f]{40}$")


class ApprovalConsumptionError(ValueError):
    """Approval consumption failed closed."""


class ApprovalOperationConflict(ApprovalConsumptionError):
    """An operation ID was reused with a different immutable request."""


@dataclass(frozen=True)
class ApprovalConsumptionReceipt:
    """Immutable acknowledgement of one committed consumption event."""
    operation_id: str
    approval_id: str
    event_id: str
    event_digest: str
    observed_commit_sha: str
    recovered_after_ambiguous_outcome: bool
    idempotent_replay: bool = False
    execution_authorized: bool = False
    repository_mutation_authorized: bool = False


def _validate_request(*, approval_id: str, nonce: str,
                      approval_record_sha256: str, operation_id: str,
                      event_id: str, expected_commit_sha: str,
                      max_retries: int) -> None:
    for value, label in ((approval_id, "approval_id"),
                         (nonce, "nonce"), (operation_id, "operation_id"),
                         (event_id, "event_id")):
        if not isinstance(value, str) or _ID.fullmatch(value) is None:
            raise ApprovalConsumptionError(label + "_invalid")
    if not isinstance(approval_record_sha256, str) or _DIGEST.fullmatch(approval_record_sha256) is None:
        raise ApprovalConsumptionError("approval_record_digest_invalid")
    if not isinstance(expected_commit_sha, str) or _SHA.fullmatch(expected_commit_sha) is None:
        raise ApprovalConsumptionError("expected_commit_sha_invalid")
    if type(max_retries) is not int or not 0 <= max_retries <= 5:
        raise ApprovalConsumptionError("max_retries_out_of_range")


def _operation_event(state: VerifiedLedger, operation_id: str) -> dict[str, Any] | None:
    matches = [
        event for event in state.ordered_events
        if event["event_type"] == "approval_consumed"
        and event["payload"]["operation_id"] == operation_id
    ]
    if len(matches) > 1:
        raise ApprovalConsumptionError("authoritative_operation_id_not_unique")
    return matches[0] if matches else None


def _receipt(event: Mapping[str, Any], commit_sha: str, *,
             recovered: bool, replay: bool) -> ApprovalConsumptionReceipt:
    payload = event["payload"]
    return ApprovalConsumptionReceipt(
        operation_id=payload["operation_id"],
        approval_id=payload["approval_id"],
        event_id=event["event_id"],
        event_digest=event["record_sha256"],
        observed_commit_sha=commit_sha,
        recovered_after_ambiguous_outcome=recovered,
        idempotent_replay=replay,
    )


def consume_approval(
    store: GitLedgerStore, *,
    expected_commit_sha: str,
    approval_id: str,
    nonce: str,
    approval_record_sha256: str,
    operation_id: str,
    event_id: str,
    actor: Mapping[str, str],
    signing_keys: Mapping[str, Any],
    policy: LedgerPolicy,
    now_epoch: Callable[[], int],
    recorded_at: Callable[[], str],
    max_retries: int = 2,
) -> ApprovalConsumptionReceipt:
    """Consume exactly once with expected-tip CAS and ambiguity recovery.

    The caller must pass the commit SHA it independently verified in P4-G.
    A stale initial SHA is rejected. Retries are allowed only after this call
    began from that exact tip and a concurrent append caused a CAS conflict.
    An operation ID is an idempotency key: same request returns its original
    event receipt; changed approval/nonce/digest under that ID is rejected.
    """
    _validate_request(
        approval_id=approval_id, nonce=nonce,
        approval_record_sha256=approval_record_sha256,
        operation_id=operation_id, event_id=event_id,
        expected_commit_sha=expected_commit_sha, max_retries=max_retries,
    )
    if not isinstance(policy, LedgerPolicy):
        raise ApprovalConsumptionError("ledger_policy_required")
    if not isinstance(actor, Mapping) or set(actor) != {"actor_id", "actor_type"}:
        raise ApprovalConsumptionError("actor_shape_invalid")

    try:
        initial = store.read_snapshot()
        verified = verify_snapshot(initial, policy)
        # A retry may legitimately carry the original expected tip after a
        # prior successful append. Resolve the stable operation ID first;
        # only a genuinely new operation requires an exact current-tip match.
        prior = _operation_event(verified, operation_id)
        if prior is not None:
            p = prior["payload"]
            if (p["approval_id"] != approval_id or p["nonce"] != nonce
                    or p["approval_record_sha256"] != approval_record_sha256):
                raise ApprovalOperationConflict("operation_id_reused_with_different_payload")
            if initial.commit_sha != expected_commit_sha:
                ancestry = getattr(store, "is_descendant", None)
                if not callable(ancestry) or not ancestry(expected_commit_sha, initial.commit_sha):
                    raise ApprovalConsumptionError("ledger_ref_not_descendant_of_original_expected_tip")
            return _receipt(prior, initial.commit_sha, recovered=False, replay=True)
        if initial.commit_sha != expected_commit_sha:
            raise ApprovalConsumptionError("stale_expected_commit_requires_reverification")
    except (ApprovalConsumptionError, ApprovalOperationConflict):
        raise
    except Exception as exc:
        raise ApprovalConsumptionError("initial_authoritative_read_failed:" + type(exc).__name__) from exc

    expected_tip = expected_commit_sha
    anchor_state = verified
    last_conflict: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            snapshot = store.read_snapshot()
            if snapshot.commit_sha != expected_tip:
                ancestry = getattr(store, "is_descendant", None)
                if not callable(ancestry):
                    raise ApprovalConsumptionError("store_commit_ancestry_verifier_required")
                if not ancestry(expected_tip, snapshot.commit_sha):
                    raise ApprovalConsumptionError("ledger_ref_not_descendant_of_verified_tip")
                next_state = verify_snapshot(snapshot, policy)
                anchor_digests = [event["record_sha256"] for event in anchor_state.ordered_events]
                current_prefix = [
                    event["record_sha256"]
                    for event in next_state.ordered_events[:len(anchor_digests)]
                ]
                if current_prefix != anchor_digests:
                    raise ApprovalConsumptionError("ledger_event_prefix_changed_during_consumption")
                verified = next_state
                expected_tip = snapshot.commit_sha
                anchor_state = next_state
            else:
                verified = verify_snapshot(snapshot, policy)

            prior = _operation_event(verified, operation_id)
            if prior is not None:
                p = prior["payload"]
                if (p["approval_id"] != approval_id or p["nonce"] != nonce
                        or p["approval_record_sha256"] != approval_record_sha256):
                    raise ApprovalOperationConflict("operation_id_reused_with_different_payload")
                return _receipt(prior, snapshot.commit_sha, recovered=False, replay=True)

            if approval_id not in verified.issued_approvals:
                raise ApprovalConsumptionError("approval_not_issued")
            issued = verified.issued_approvals[approval_id]
            if issued.get("nonce") != nonce or issued.get("approval_record_sha256") != approval_record_sha256:
                raise ApprovalConsumptionError("approval_issuance_binding_mismatch")
            if approval_id in verified.consumed_approvals:
                raise ApprovalConsumptionError("approval_already_consumed")
            if approval_id in verified.revoked_approvals:
                raise ApprovalConsumptionError("approval_revoked")
            current_time = now_epoch()
            if type(current_time) is not int:
                raise ApprovalConsumptionError("clock_value_invalid")
            if current_time >= issued["expires_at"]:
                raise ApprovalConsumptionError("approval_expired_at_consumption_boundary")

            timestamp = recorded_at()
            # Re-read the clock after event construction inputs are prepared.
            # The signed event timestamp is the durable decision instant.
            current_time = now_epoch()
            if type(current_time) is not int or current_time >= issued["expires_at"]:
                raise ApprovalConsumptionError("approval_expired_at_consumption_boundary")
            event = build_event(
                event_id=event_id, event_type="approval_consumed",
                recorded_at=timestamp, actor=actor,
                payload={
                    "approval_id": approval_id, "nonce": nonce,
                    "approval_record_sha256": approval_record_sha256,
                    "operation_id": operation_id,
                },
                previous_record_sha256=verified.tip_digest,
                signing_keys=signing_keys,
            )
            # Ensure signed event time itself is not before issue or at/after
            # expiry; verify_snapshot enforces the expiry boundary as well.
            committed = append_event(
                store, expected_commit_sha=expected_tip,
                event=event, policy=policy,
            )
            return _receipt(event, committed, recovered=False, replay=False)

        except ApprovalOperationConflict:
            raise
        except ApprovalConsumptionError:
            raise
        except LedgerConflict as exc:
            last_conflict = exc
            if attempt >= max_retries:
                break
            # Next loop reads and reconstructs the new tip. It never blindly
            # resubmits the old event or assumes the conflict was harmless.
            continue
        except LedgerAmbiguousOutcome as exc:
            # A write may have committed even if the response was lost. Only
            # the authoritative ledger can classify the outcome.
            try:
                after = store.read_snapshot()
                after_state = verify_snapshot(after, policy)
                prior = _operation_event(after_state, operation_id)
                if prior is not None:
                    p = prior["payload"]
                    if (p["approval_id"] != approval_id or p["nonce"] != nonce
                            or p["approval_record_sha256"] != approval_record_sha256):
                        raise ApprovalOperationConflict("operation_id_reused_with_different_payload")
                    return _receipt(prior, after.commit_sha, recovered=True, replay=False)
            except ApprovalOperationConflict:
                raise
            except Exception as recovery_exc:
                raise ApprovalConsumptionError(
                    "ambiguous_outcome_authority_unavailable"
                ) from recovery_exc
            # Absence is not assumed to mean failure. A retry is safe only
            # after the authoritative ref is confirmed unchanged or a valid
            # descendant; the next iteration reconstructs state and rechecks
            # approval expiry, revocation and consumption before CAS.
            if after.commit_sha != expected_tip:
                ancestry = getattr(store, "is_descendant", None)
                if not callable(ancestry) or not ancestry(expected_tip, after.commit_sha):
                    raise ApprovalConsumptionError(
                        "ambiguous_outcome_ref_not_descendant_of_expected_tip"
                    ) from exc
            last_conflict = exc
            if attempt < max_retries:
                continue
            raise ApprovalConsumptionError("ambiguous_outcome_event_not_found") from exc
        except Exception as exc:
            raise ApprovalConsumptionError("consumption_failed_closed:" + type(exc).__name__) from exc

    raise ApprovalConsumptionError("cas_conflict_retry_budget_exhausted") from last_conflict
