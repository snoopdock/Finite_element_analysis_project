"""M7.5.35 deterministic composition checking and repair compilation.

The compiler supports only the explicitly versioned byte-span replacement
operator. It creates a snapshot-bound proposal; it never writes to a checkout.
"""
from __future__ import annotations

import base64
import copy
import hashlib
from collections.abc import Mapping, Sequence
from typing import Any

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from .controller import RepositorySnapshot
from .remediation_controller import (
    RemediationIntakeError,
    verify_deterministic_remediation_intake,
)

COMPOSITION_SCHEMA = "ae29/action-composition-receipt/v1"
REPAIR_SCHEMA = "ae29/deterministic-repair-proposal/v1"
BYTE_REPLACE_OPERATOR = "replace-bytes-span/v1"
CHECKER_ID = "ae29-sequential-action-composition-checker"
CHECKER_VERSION = "1.0.0"


class RemediationCompilationError(ValueError):
    """An abstract action cannot be independently checked or compiled."""


def _need(condition: bool, code: str) -> None:
    if not condition:
        raise RemediationCompilationError(code)


def _file_sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _seal(body: Mapping[str, Any], field: str) -> dict[str, Any]:
    result = copy.deepcopy(dict(body))
    result.pop(field, None)
    result[field] = sha(canonical(result))
    return result


def _decode(value: Any, label: str) -> bytes:
    _need(isinstance(value, str), label + "_not_base64_text")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (ValueError, TypeError) as exc:
        raise RemediationCompilationError(label + "_invalid_base64") from exc
    _need(base64.b64encode(decoded).decode("ascii") == value,
          label + "_noncanonical_base64")
    return decoded


def _apply_action(
    files: dict[str, bytes],
    action: Mapping[str, Any],
    *,
    index: int,
) -> dict[str, Any]:
    _need(isinstance(action, Mapping), "action_invalid")
    _need(action.get("operator_id") == BYTE_REPLACE_OPERATOR,
          "unsupported_action_operator:" + str(action.get("operator_id")))
    targets = action.get("target_paths")
    _need(isinstance(targets, list) and len(targets) == 1
          and isinstance(targets[0], str), "byte_replace_requires_one_target")
    path = targets[0]
    _need(path.split("/", 1)[0].casefold() not in {
        ".github", "validation", "validation-engine", "decision_memory", ".git"
    }, "protected_path_rejected:" + path)
    _need(path in files, "action_target_missing_from_snapshot:" + path)

    parameters = action.get("parameters")
    required_parameters = {
        "offset", "expected_old_b64", "replacement_b64",
        "expected_before_sha256", "expected_after_sha256",
    }
    _need(isinstance(parameters, Mapping)
          and set(parameters) == required_parameters, "byte_replace_parameters_invalid")
    offset = parameters["offset"]
    _need(type(offset) is int and offset >= 0, "byte_replace_offset_invalid")
    expected_old = _decode(parameters["expected_old_b64"], "expected_old")
    replacement = _decode(parameters["replacement_b64"], "replacement")
    _need(bool(expected_old), "byte_replace_expected_span_empty")
    _need(expected_old != replacement, "byte_replace_noop")
    before = files[path]
    before_digest = _file_sha(before)
    _need(parameters["expected_before_sha256"] == before_digest,
          "action_before_digest_mismatch:" + path)

    preconditions = action.get("preconditions")
    _need(isinstance(preconditions, list) and len(preconditions) == 1
          and isinstance(preconditions[0], Mapping)
          and dict(preconditions[0]) == {
              "kind": "file_digest_matches", "path": path, "sha256": before_digest
          }, "action_precondition_not_independently_satisfied:" + path)

    end = offset + len(expected_old)
    _need(end <= len(before) and before[offset:end] == expected_old,
          "action_expected_byte_span_mismatch:" + path)
    after = before[:offset] + replacement + before[end:]
    after_digest = _file_sha(after)
    _need(parameters["expected_after_sha256"] == after_digest,
          "action_after_digest_mismatch:" + path)

    postconditions = action.get("expected_postconditions")
    _need(isinstance(postconditions, list) and len(postconditions) == 1
          and isinstance(postconditions[0], Mapping)
          and dict(postconditions[0]) == {
              "kind": "file_digest_matches", "path": path, "sha256": after_digest
          }, "action_postcondition_not_satisfied:" + path)

    files[path] = after
    return {
        "index": index,
        "action_id": action.get("action_id"),
        "operator_id": BYTE_REPLACE_OPERATOR,
        "path": path,
        "before_sha256": before_digest,
        "after_sha256": after_digest,
        "offset": offset,
        "removed_bytes": len(expected_old),
        "inserted_bytes": len(replacement),
        "preconditions_satisfied": True,
        "postconditions_satisfied": True,
    }


def execute_action_composition(
    snapshot: RepositorySnapshot,
    actions: Sequence[Mapping[str, Any]],
    *,
    action_manifest_sha256: str,
) -> tuple[RepositorySnapshot, dict[str, Any]]:
    """Independently execute the bounded action sequence against a detached snapshot."""
    _need(isinstance(snapshot, RepositorySnapshot), "repository_snapshot_required")
    _need(isinstance(actions, Sequence) and not isinstance(actions, (str, bytes))
          and 0 < len(actions) <= 32, "action_sequence_invalid")
    _need(isinstance(action_manifest_sha256, str)
          and sha(canonical(list(actions))) == action_manifest_sha256,
          "action_manifest_digest_mismatch")
    staged = dict(snapshot.files)
    checks = []
    for index, action in enumerate(actions):
        checks.append(_apply_action(staged, action, index=index))
    after = RepositorySnapshot(staged)
    payload = {
        "schema_version": COMPOSITION_SCHEMA,
        "checker": {"id": CHECKER_ID, "version": CHECKER_VERSION},
        "input_snapshot_sha256": snapshot.snapshot_sha256,
        "action_manifest_sha256": action_manifest_sha256,
        "action_count": len(actions),
        "action_results": checks,
        "output_snapshot_sha256": after.snapshot_sha256,
        "changed_file_digests": [
            {"path": path, "before_sha256": _file_sha(snapshot.files[path]),
             "after_sha256": _file_sha(after.files[path])}
            for path in sorted(snapshot.files)
            if snapshot.files[path] != after.files[path]
        ],
        "authority": {
            "repository_checkout_mutated": False,
            "repair_authorized": False,
        },
    }
    return after, _seal(payload, "composition_sha256")


def verify_action_composition(
    snapshot: RepositorySnapshot,
    actions: Sequence[Mapping[str, Any]],
    receipt: Mapping[str, Any],
    *,
    action_manifest_sha256: str,
) -> dict[str, Any]:
    _need(isinstance(receipt, Mapping), "composition_receipt_invalid")
    # Independent replay path: deliberately does not call _apply_action or
    # execute_action_composition. It reconstructs each state transition again.
    _need(isinstance(actions, Sequence) and not isinstance(actions, (str, bytes))
          and 0 < len(actions) <= 32, "action_sequence_invalid")
    _need(sha(canonical(list(actions))) == action_manifest_sha256,
          "action_manifest_digest_mismatch")
    state = dict(snapshot.files)
    rows = []
    for index, action in enumerate(actions):
        _need(isinstance(action, Mapping)
              and action.get("operator_id") == BYTE_REPLACE_OPERATOR,
              "independent_checker_operator_rejected")
        targets = action.get("target_paths")
        _need(isinstance(targets, list) and len(targets) == 1,
              "independent_checker_target_cardinality")
        path = targets[0]
        _need(path.split("/", 1)[0].casefold() not in {
            ".github", "validation", "validation-engine", "decision_memory", ".git"
        }, "protected_path_rejected:" + path)
        _need(path in state, "action_target_missing_from_snapshot:" + path)
        p = action.get("parameters")
        _need(isinstance(p, Mapping), "independent_checker_parameters_invalid")
        before = state[path]
        before_hash = hashlib.sha256(before).hexdigest()
        _need(p.get("expected_before_sha256") == before_hash,
              "independent_checker_before_digest_mismatch")
        old = base64.b64decode(p.get("expected_old_b64", ""), validate=True)
        new_bytes = base64.b64decode(p.get("replacement_b64", ""), validate=True)
        offset = p.get("offset")
        _need(type(offset) is int and offset >= 0 and bool(old),
              "independent_checker_span_invalid")
        _need(offset + len(old) <= len(before)
              and before[offset:offset + len(old)] == old,
              "independent_checker_old_span_mismatch")
        updated = before[:offset] + new_bytes + before[offset + len(old):]
        updated_hash = hashlib.sha256(updated).hexdigest()
        _need(p.get("expected_after_sha256") == updated_hash,
              "independent_checker_after_digest_mismatch")
        pre = action.get("preconditions")
        post = action.get("expected_postconditions")
        _need(isinstance(pre, list) and len(pre) == 1
              and dict(pre[0]) == {
                  "kind": "file_digest_matches", "path": path, "sha256": before_hash
              }, "independent_checker_precondition_failed")
        _need(isinstance(post, list) and len(post) == 1
              and dict(post[0]) == {
                  "kind": "file_digest_matches", "path": path, "sha256": updated_hash
              }, "independent_checker_postcondition_failed")
        state[path] = updated
        rows.append({
            "index": index,
            "action_id": action.get("action_id"),
            "operator_id": BYTE_REPLACE_OPERATOR,
            "path": path,
            "before_sha256": before_hash,
            "after_sha256": updated_hash,
            "offset": offset,
            "removed_bytes": len(old),
            "inserted_bytes": len(new_bytes),
            "preconditions_satisfied": True,
            "postconditions_satisfied": True,
        })
    after = RepositorySnapshot(state)
    body = {
        "schema_version": COMPOSITION_SCHEMA,
        "checker": {"id": CHECKER_ID, "version": CHECKER_VERSION},
        "input_snapshot_sha256": snapshot.snapshot_sha256,
        "action_manifest_sha256": action_manifest_sha256,
        "action_count": len(actions),
        "action_results": rows,
        "output_snapshot_sha256": after.snapshot_sha256,
        "changed_file_digests": [
            {"path": path, "before_sha256": hashlib.sha256(snapshot.files[path]).hexdigest(),
             "after_sha256": hashlib.sha256(after.files[path]).hexdigest()}
            for path in sorted(snapshot.files)
            if snapshot.files[path] != after.files[path]
        ],
        "authority": {
            "repository_checkout_mutated": False,
            "repair_authorized": False,
        },
    }
    expected = _seal(body, "composition_sha256")
    _need(canonical(dict(receipt)) == canonical(expected),
          "composition_receipt_replay_mismatch")
    return {
        "valid": True,
        "composition_sha256": expected["composition_sha256"],
        "output_snapshot_sha256": after.snapshot_sha256,
        "checker_id": CHECKER_ID,
        "checker_version": CHECKER_VERSION,
    }


def compile_deterministic_repair(
    *,
    source_manifest: Mapping[str, Any],
    graph_manifest: Mapping[str, Any],
    snapshot: RepositorySnapshot,
    handoff: Mapping[str, Any],
    ae29_audit_report: Mapping[str, Any],
    candidate_space: Mapping[str, Any],
    decision: Mapping[str, Any],
    intake: Mapping[str, Any],
    decision_rule: str,
    weight_scenarios: Sequence[Mapping[str, float]] = (),
) -> dict[str, Any]:
    """Compile the selected typed action sequence into an unapplied repair proposal."""
    try:
        intake_check = verify_deterministic_remediation_intake(
            source_manifest=source_manifest,
            graph_manifest=graph_manifest,
            snapshot=snapshot,
            handoff=handoff,
            ae29_audit_report=ae29_audit_report,
            candidate_space=candidate_space,
            decision=decision,
            intake=intake,
            decision_rule=decision_rule,
            weight_scenarios=weight_scenarios,
        )
    except (RemediationIntakeError, KeyError, TypeError, ValueError) as exc:
        raise RemediationCompilationError("intake_verification_failed:" + str(exc)) from exc

    selected_id = decision["selected_candidate_id"]
    candidates = [item for item in candidate_space["candidates"]
                  if item.get("candidate_id") == selected_id]
    _need(len(candidates) == 1, "selected_candidate_not_unique")
    selected = candidates[0]
    _need(selected["base_snapshot_sha256"] == snapshot.snapshot_sha256,
          "selected_candidate_stale")
    actions = selected["actions"]
    after, composition = execute_action_composition(
        snapshot, actions, action_manifest_sha256=selected["operations_sha256"]
    )
    composition_check = verify_action_composition(
        snapshot, actions, composition,
        action_manifest_sha256=selected["operations_sha256"],
    )
    operations = []
    for path in sorted(snapshot.files):
        before = snapshot.files[path]
        result = after.files[path]
        if before == result:
            continue
        operations.append({
            "op": "write_file",
            "path": path,
            "before_sha256": _file_sha(before),
            "content_b64": base64.b64encode(result).decode("ascii"),
            "content_sha256": _file_sha(result),
            "after_sha256": _file_sha(result),
        })
    _need(bool(operations), "compiled_repair_has_no_file_changes")
    _need(len(operations) <= 200, "compiled_operation_budget_exceeded")
    payload = {
        "schema_version": REPAIR_SCHEMA,
        "repair_id": sha(canonical({
            "handoff_sha256": handoff["handoff_sha256"],
            "candidate_space_sha256": candidate_space["candidate_space_sha256"],
            "decision_sha256": decision["decision_sha256"],
            "candidate_id": selected_id,
            "base_snapshot_sha256": snapshot.snapshot_sha256,
        }))[:32],
        "handoff_sha256": handoff["handoff_sha256"],
        "source_snapshot_id": handoff["source"]["source_snapshot_id"],
        "graph_snapshot_id": handoff["graph"]["graph_snapshot_id"],
        "finding_ledger_sha256": handoff["finding_ledger"]["ledger_sha256"],
        "candidate_space_sha256": candidate_space["candidate_space_sha256"],
        "decision_sha256": decision["decision_sha256"],
        "intake_sha256": intake["intake_sha256"],
        "candidate_id": selected_id,
        "target_finding_ids": copy.deepcopy(selected["finding_ids"]),
        "base_snapshot_sha256": snapshot.snapshot_sha256,
        "operations": operations,
        "composition_sha256": composition["composition_sha256"],
        "composition_checker": {"id": CHECKER_ID, "version": CHECKER_VERSION},
        "after_snapshot_sha256": after.snapshot_sha256,
        "approval": {
            "status": "NOT_CONFIGURED",
            "approval_policy_id": None,
            "trusted_signer_key_id": None,
            "approval_record_sha256": None,
        },
        "status": "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY",
        "authority": {
            "repair_authorized": False,
            "repository_mutation_authorized": False,
            "commit_or_merge_authorized": False,
            "production_approval": False,
        },
    }
    return {
        "repair_proposal": _seal(payload, "repair_sha256"),
        "composition_receipt": composition,
        "composition_verification": composition_check,
        "after_snapshot": after,
        "intake_verification": intake_check,
    }


def verify_deterministic_repair_proposal(
    *,
    source_manifest: Mapping[str, Any],
    graph_manifest: Mapping[str, Any],
    snapshot: RepositorySnapshot,
    handoff: Mapping[str, Any],
    ae29_audit_report: Mapping[str, Any],
    candidate_space: Mapping[str, Any],
    decision: Mapping[str, Any],
    intake: Mapping[str, Any],
    repair_proposal: Mapping[str, Any],
    decision_rule: str,
    weight_scenarios: Sequence[Mapping[str, float]] = (),
) -> dict[str, Any]:
    _need(isinstance(repair_proposal, Mapping), "repair_proposal_invalid")
    supplied = copy.deepcopy(dict(repair_proposal))
    digest = supplied.pop("repair_sha256", None)
    _need(isinstance(digest, str) and digest == sha(canonical(supplied)),
          "repair_proposal_digest_mismatch")
    rebuilt = compile_deterministic_repair(
        source_manifest=source_manifest,
        graph_manifest=graph_manifest,
        snapshot=snapshot,
        handoff=handoff,
        ae29_audit_report=ae29_audit_report,
        candidate_space=candidate_space,
        decision=decision,
        intake=intake,
        decision_rule=decision_rule,
        weight_scenarios=weight_scenarios,
    )["repair_proposal"]
    _need(canonical(dict(repair_proposal)) == canonical(rebuilt),
          "repair_proposal_replay_mismatch")
    return {
        "valid": True,
        "repair_sha256": rebuilt["repair_sha256"],
        "base_snapshot_sha256": rebuilt["base_snapshot_sha256"],
        "after_snapshot_sha256": rebuilt["after_snapshot_sha256"],
        "composition_sha256": rebuilt["composition_sha256"],
        "status": rebuilt["status"],
        "repair_authorized": False,
        "repository_mutation_authorized": False,
    }
