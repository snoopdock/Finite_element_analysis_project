"""M7.5.34: deterministic AE-32C remediation intake for the AE-29 controller.

This is a controller-consumption boundary, not a patch executor. It preserves
the AE-28 neural handoff contract and deliberately stops before authorization
or materialization of repository changes.
"""
from __future__ import annotations

import copy
from collections.abc import Mapping, Sequence
from typing import Any

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from .controller import IterativeAuditError, RepositorySnapshot, validate_audit_report
from .ae32c_bridge import verify_ae32c_finding_handoff
from .remediation_decision import (
    RemediationDecisionError,
    verify_remediation_decision,
)

INTAKE_SCHEMA = "ae29/deterministic-remediation-intake/v1"


class RemediationIntakeError(ValueError):
    """The deterministic handoff/decision chain is invalid or not consumable."""


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise RemediationIntakeError(code)


def _seal(record: Mapping[str, Any]) -> dict[str, Any]:
    body = copy.deepcopy(dict(record))
    body.pop("intake_sha256", None)
    body["intake_sha256"] = sha(canonical(body))
    return body


def evaluate_deterministic_remediation_intake(
    *,
    source_manifest: Mapping[str, Any],
    graph_manifest: Mapping[str, Any],
    snapshot: RepositorySnapshot,
    handoff: Mapping[str, Any],
    ae29_audit_report: Mapping[str, Any],
    candidate_space: Mapping[str, Any],
    decision: Mapping[str, Any],
    decision_rule: str,
    weight_scenarios: Sequence[Mapping[str, float]] = (),
) -> dict[str, Any]:
    """Verify and consume a deterministic candidate decision without mutation.

    A successful result means that one candidate is selected *within the
    declared complete candidate set*. It does not mean that its abstract action
    manifest has been translated into concrete AE-29 file operations, that the
    composition receipt has been independently re-executed, or that a repair
    has been approved.
    """
    # Detach caller-owned mutable envelopes before replay and comparison. The
    # snapshot itself is immutable-by-contract and stores immutable bytes.
    try:
        source_manifest = copy.deepcopy(dict(source_manifest))
        graph_manifest = copy.deepcopy(dict(graph_manifest))
        handoff = copy.deepcopy(dict(handoff))
        ae29_audit_report = copy.deepcopy(dict(ae29_audit_report))
        candidate_space = copy.deepcopy(dict(candidate_space))
        decision = copy.deepcopy(dict(decision))
        weight_scenarios = copy.deepcopy(list(weight_scenarios))
    except (TypeError, ValueError) as exc:
        raise RemediationIntakeError("controller_input_detachment_failed") from exc
    try:
        handoff_check = verify_ae32c_finding_handoff(
            source_manifest, graph_manifest, snapshot, handoff, ae29_audit_report
        )
        audit = validate_audit_report(snapshot, ae29_audit_report)
        decision_check = verify_remediation_decision(
            candidate_space,
            decision,
            decision_rule=decision_rule,
            weight_scenarios=weight_scenarios,
        )
    except (IterativeAuditError, RemediationDecisionError, KeyError, TypeError, ValueError) as exc:
        raise RemediationIntakeError("upstream_validation_failed:" + str(exc)) from exc

    _require(handoff.get("schema_version") == "ae29/ae32c-finding-handoff/v1",
             "deterministic_handoff_schema_mismatch")
    _require(candidate_space.get("handoff_sha256") == handoff.get("handoff_sha256"),
             "candidate_space_handoff_binding_mismatch")
    _require(candidate_space.get("source_snapshot_id") == handoff["source"]["source_snapshot_id"],
             "candidate_space_source_identity_mismatch")
    _require(candidate_space.get("graph_snapshot_id") == handoff["graph"]["graph_snapshot_id"],
             "candidate_space_graph_identity_mismatch")
    _require(candidate_space.get("finding_ledger_sha256") == handoff["finding_ledger"]["ledger_sha256"],
             "candidate_space_finding_ledger_mismatch")
    _require(candidate_space.get("ae29_snapshot_sha256") == snapshot.snapshot_sha256,
             "candidate_space_snapshot_stale")
    _require(audit["audit_sha256"] == handoff["ae29_projection"]["audit_sha256"],
             "ae29_audit_projection_binding_mismatch")
    target_ids = handoff["finding_ledger"]["target_finding_ids"]
    _require(candidate_space.get("target_finding_ids") == target_ids,
             "candidate_space_target_finding_set_mismatch")

    _require(decision_check["valid"] is True, "decision_replay_not_valid")
    _require(decision.get("decision_status") == "SELECTED_WITHIN_DECLARED_CANDIDATE_SET",
             "decision_does_not_select_unique_candidate")
    _require(decision.get("selected_candidate_id") is not None,
             "selected_candidate_missing")
    _require(decision.get("generation", {}).get("status") == "EXHAUSTIVE"
             and decision.get("generation", {}).get("exhaustive_within_declared_domain") is True,
             "candidate_set_not_declared_exhaustive")

    selected_id = decision["selected_candidate_id"]
    selected_rows = [item for item in candidate_space["candidates"]
                     if item.get("candidate_id") == selected_id]
    _require(len(selected_rows) == 1, "selected_candidate_not_unique_in_space")
    selected = selected_rows[0]
    _require(selected.get("base_snapshot_sha256") == snapshot.snapshot_sha256,
             "selected_candidate_snapshot_stale")
    _require(set(selected.get("finding_ids", [])) <= set(target_ids),
             "selected_candidate_targets_outside_handoff")
    # Every alternative used in the decision must be grounded in the same
    # bounded snapshot, not only the eventual winner. Otherwise an out-of-scope
    # alternative could distort the ranking while being impossible to inspect.
    _require(all(
        path in snapshot.files
        for candidate in candidate_space["candidates"]
        for action in candidate["actions"]
        for path in action["target_paths"]
    ), "candidate_target_outside_bounded_snapshot")
    _require(all(item.get("status") == "SATISFIED"
                 for item in selected["hard_constraint_results"].values()),
             "selected_candidate_hard_constraint_not_satisfied")
    _require(selected["composition_check"].get("status") == "SATISFIED",
             "selected_candidate_composition_not_satisfied")
    _require(not decision.get("unresolved_candidate_ids")
             and not decision.get("measurement_unresolved_candidate_ids"),
             "decision_contains_unresolved_candidates_or_measurements")

    # M7.5.33 accepts a bound composition receipt but does not execute its
    # checker. Do not upgrade that receipt into independent validation here.
    gates = {
        "ae32c_handoff_replayed": True,
        "ae29_projection_revalidated": True,
        "candidate_space_bound_to_handoff": True,
        "decision_replayed": True,
        "unique_selection_within_declared_complete_set": True,
        "selected_candidate_snapshot_current": True,
        "selected_candidate_targets_within_bounded_snapshot": True,
        "selected_candidate_hard_constraints_satisfied": True,
        "composition_receipt_bound_and_reports_satisfied": True,
        "composition_checker_independently_reexecuted": False,
        "concrete_repair_operations_materialized": False,
        "human_approval_record_verified": False,
        "repair_authorized": False,
        "repository_mutation_authorized": False,
    }
    payload = {
        "schema_version": INTAKE_SCHEMA,
        "intake_id": sha(canonical({
            "handoff_sha256": handoff["handoff_sha256"],
            "candidate_space_sha256": candidate_space["candidate_space_sha256"],
            "decision_sha256": decision["decision_sha256"],
            "selected_candidate_id": selected_id,
        }))[:32],
        "handoff": {
            "schema_version": handoff["schema_version"],
            "handoff_sha256": handoff["handoff_sha256"],
            "source_snapshot_id": handoff["source"]["source_snapshot_id"],
            "graph_snapshot_id": handoff["graph"]["graph_snapshot_id"],
            "finding_ledger_sha256": handoff["finding_ledger"]["ledger_sha256"],
            "ae29_snapshot_sha256": handoff["ae29_projection"]["snapshot_sha256"],
            "ae29_audit_sha256": audit["audit_sha256"],
            "target_finding_ids": copy.deepcopy(target_ids),
        },
        "candidate_space_sha256": candidate_space["candidate_space_sha256"],
        "decision_sha256": decision["decision_sha256"],
        "decision_status": decision["decision_status"],
        "decision_rule": decision_rule,
        "selected_candidate": {
            "candidate_id": selected_id,
            "base_snapshot_sha256": selected["base_snapshot_sha256"],
            "operations_sha256": selected["operations_sha256"],
            "finding_ids": copy.deepcopy(selected["finding_ids"]),
            "action_count": len(selected["actions"]),
            "target_paths": sorted({path for action in selected["actions"]
                                    for path in action["target_paths"]}),
            "composition_method_id": selected["composition_check"]["method_id"],
            "composition_method_version": selected["composition_check"]["method_version"],
        },
        "gates": gates,
        "controller_status": "SELECTED_AWAITING_INDEPENDENT_COMPOSITION_VALIDATION_AND_HUMAN_APPROVAL",
        "authority": {
            "candidate_selection_only": True,
            "repair_authorized": False,
            "repository_mutation_authorized": False,
            "commit_or_merge_authorized": False,
            "production_approval": False,
        },
        "handoff_verification": handoff_check,
        "decision_verification": decision_check,
    }
    return _seal(payload)


def verify_deterministic_remediation_intake(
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
    """Rebuild the controller intake from primary inputs and compare exactly."""
    _require(isinstance(intake, Mapping), "intake_record_invalid")
    supplied = copy.deepcopy(dict(intake))
    digest = supplied.pop("intake_sha256", None)
    _require(isinstance(digest, str) and digest == sha(canonical(supplied)),
             "intake_digest_mismatch")
    expected = evaluate_deterministic_remediation_intake(
        source_manifest=source_manifest,
        graph_manifest=graph_manifest,
        snapshot=snapshot,
        handoff=handoff,
        ae29_audit_report=ae29_audit_report,
        candidate_space=candidate_space,
        decision=decision,
        decision_rule=decision_rule,
        weight_scenarios=weight_scenarios,
    )
    _require(canonical(dict(intake)) == canonical(expected), "intake_replay_mismatch")
    return {
        "valid": True,
        "intake_sha256": expected["intake_sha256"],
        "intake_id": expected["intake_id"],
        "controller_status": expected["controller_status"],
        "repair_authorized": False,
        "repository_mutation_authorized": False,
    }
