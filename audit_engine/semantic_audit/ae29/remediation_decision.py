"""AE-29 M7.5.33: bounded, auditable remediation candidate decisions.

This module evaluates an explicitly supplied finite candidate space. It does
not generate source edits, prove that an external generator is complete,
authorize a repair, or apply a candidate to a repository snapshot.
"""
from __future__ import annotations

import copy
import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

from audit_engine.semantic_audit.ae24.contracts import canonical, sha

DECISION_SCHEMA = "ae29/remediation-decision/v1"
CANDIDATE_SPACE_SCHEMA = "ae29/remediation-candidate-space/v1"
GENERATOR_STATUSES = frozenset({"EXHAUSTIVE", "INCOMPLETE", "HEURISTIC"})
CRITERION_KINDS = frozenset({"ratio", "ordinal", "expert_judgment", "heuristic_proxy"})
DIRECTIONS = frozenset({"MAXIMIZE", "MINIMIZE"})
CONSTRAINT_STATES = frozenset({"SATISFIED", "VIOLATED", "UNKNOWN"})
DECISION_RULES = frozenset({"PARETO", "WEIGHTED_SUM"})
DIGEST = re.compile(r"^[0-9a-f]{64}$")
MAX_CANDIDATES = 256
MAX_CRITERIA = 32
MAX_CONSTRAINTS = 64
MAX_SCENARIOS = 64
MAX_CANONICAL_BYTES = 2_000_000


class RemediationDecisionError(ValueError):
    """Malformed, inconsistent, or out-of-budget decision input."""


def _need(condition: bool, message: str) -> None:
    if not condition:
        raise RemediationDecisionError(message)


def _text(value: Any, label: str, limit: int = 512) -> str:
    _need(isinstance(value, str) and bool(value.strip()) and value == value.strip()
          and len(value) <= limit, label + "_invalid")
    return value


def _digest(value: Any, label: str) -> str:
    _need(isinstance(value, str) and bool(DIGEST.fullmatch(value)), label + "_invalid")
    return value


def _number(value: Any, label: str) -> float:
    _need(not isinstance(value, bool) and isinstance(value, (int, float))
          and math.isfinite(float(value)), label + "_invalid")
    return float(value)


def _seal(body: Mapping[str, Any], field: str) -> dict[str, Any]:
    result = copy.deepcopy(dict(body))
    result.pop(field, None)
    result[field] = sha(canonical(result))
    return result


def _verify_seal(value: Mapping[str, Any], field: str, label: str) -> dict[str, Any]:
    _need(isinstance(value, Mapping), label + "_invalid")
    body = copy.deepcopy(dict(value))
    supplied = body.pop(field, None)
    _digest(supplied, label + "_digest")
    _need(sha(canonical(body)) == supplied, label + "_digest_mismatch")
    return body


def seal_candidate_space(candidate_space: Mapping[str, Any]) -> dict[str, Any]:
    """Seal a caller-generated candidate-space manifest.

    Sealing binds the declaration; it does not certify generator completeness.
    """
    _need(isinstance(candidate_space, Mapping), "candidate_space_invalid")
    body = copy.deepcopy(dict(candidate_space))
    _need(body.get("schema_version") == CANDIDATE_SPACE_SCHEMA,
          "candidate_space_schema_unsupported")
    return _seal(body, "candidate_space_sha256")


def _validate_candidate_space(space: Mapping[str, Any]) -> dict[str, Any]:
    body = _verify_seal(space, "candidate_space_sha256", "candidate_space")
    body["candidate_space_sha256"] = space["candidate_space_sha256"]
    _need(body.get("schema_version") == CANDIDATE_SPACE_SCHEMA,
          "candidate_space_schema_unsupported")
    for key in ("decision_id", "handoff_sha256", "source_snapshot_id",
                "graph_snapshot_id", "finding_ledger_sha256", "ae29_snapshot_sha256"):
        _text(body.get(key), key)
    for key in ("handoff_sha256", "source_snapshot_id", "graph_snapshot_id",
                "finding_ledger_sha256", "ae29_snapshot_sha256"):
        _digest(body[key], key)
    policy = body.get("policy")
    _need(isinstance(policy, Mapping), "decision_policy_invalid")
    for key in ("policy_id", "policy_version"):
        _text(policy.get(key), "decision_" + key)
    _digest(policy.get("hard_constraint_registry_sha256"), "hard_constraint_registry")
    target_finding_ids = body.get("target_finding_ids")
    _need(isinstance(target_finding_ids, list) and bool(target_finding_ids)
          and len(target_finding_ids) == len(set(target_finding_ids))
          and all(isinstance(x, str) and x for x in target_finding_ids),
          "target_finding_ids_invalid")

    generation = body.get("generation")
    _need(isinstance(generation, Mapping), "generation_manifest_invalid")
    _need(generation.get("status") in GENERATOR_STATUSES, "generation_status_invalid")
    for key in ("generator_id", "generator_version", "boundary_statement"):
        _text(generation.get(key), "generation_" + key)
    domain = generation.get("domain")
    _need(isinstance(domain, Mapping) and bool(domain), "candidate_domain_missing")
    operator_ids = domain.get("operator_ids")
    _need(isinstance(operator_ids, list) and bool(operator_ids)
          and len(operator_ids) == len(set(operator_ids))
          and all(isinstance(x, str) and x for x in operator_ids),
          "candidate_operator_domain_invalid")
    _need(isinstance(domain.get("parameter_bounds"), Mapping),
          "candidate_parameter_domain_invalid")
    max_depth = domain.get("max_composition_depth")
    max_candidates = domain.get("max_candidates")
    _need(type(max_depth) is int and 1 <= max_depth <= 32,
          "candidate_composition_bound_invalid")
    _need(type(max_candidates) is int and 1 <= max_candidates <= MAX_CANDIDATES,
          "candidate_count_bound_invalid")
    enumerated = generation.get("enumerated_count")
    candidates = body.get("candidates")
    _need(type(enumerated) is int and enumerated >= 0, "enumerated_count_invalid")
    _need(isinstance(candidates, list) and 0 <= len(candidates) <= MAX_CANDIDATES,
          "candidate_count_invalid")
    _need(enumerated == len(candidates), "enumerated_count_mismatch")
    _need(len(candidates) <= max_candidates, "candidate_generator_bound_exceeded")
    if generation["status"] == "EXHAUSTIVE":
        _need(generation.get("exhaustive_within_declared_domain") is True,
              "exhaustiveness_not_declared")
        _text(generation.get("completeness_basis"), "completeness_basis_missing")
        _need(not generation.get("truncation_reasons")
              and not generation.get("unsupported_patterns"),
              "exhaustive_generation_has_exclusions")
    else:
        _need(generation.get("exhaustive_within_declared_domain") is False,
              "incomplete_generation_must_not_claim_exhaustive")
        reasons = generation.get("truncation_reasons", [])
        unsupported = generation.get("unsupported_patterns", [])
        _need(isinstance(reasons, list) and isinstance(unsupported, list)
              and bool(reasons or unsupported), "incomplete_generation_reason_missing")

    criteria = body.get("criteria")
    constraints = body.get("hard_constraints")
    _need(isinstance(criteria, list) and 0 < len(criteria) <= MAX_CRITERIA,
          "criteria_invalid")
    _need(isinstance(constraints, list) and len(constraints) <= MAX_CONSTRAINTS,
          "hard_constraints_invalid")
    criterion_ids: set[str] = set()
    for criterion in criteria:
        _need(isinstance(criterion, Mapping), "criterion_invalid")
        cid = _text(criterion.get("criterion_id"), "criterion_id_invalid")
        _need(cid not in criterion_ids, "criterion_id_duplicate")
        criterion_ids.add(cid)
        _need(criterion.get("kind") in CRITERION_KINDS, "criterion_kind_invalid")
        _need(criterion.get("direction") in DIRECTIONS, "criterion_direction_invalid")
        _text(criterion.get("unit"), "criterion_unit_missing")
        scale = criterion.get("scale")
        _need(isinstance(scale, Mapping), "criterion_scale_missing")
        low = _number(scale.get("minimum"), "criterion_scale_minimum")
        high = _number(scale.get("maximum"), "criterion_scale_maximum")
        _need(low < high, "criterion_scale_not_increasing")
        _need(scale.get("normalization") == "MIN_MAX_LINEAR",
              "criterion_normalization_not_declared")
    correlation_groups: dict[str, list[Mapping[str, Any]]] = {}
    for criterion in criteria:
        group = criterion.get("correlation_group")
        if group is not None:
            group = _text(group, "criterion_correlation_group")
            correlation_groups.setdefault(group, []).append(criterion)
    for members in correlation_groups.values():
        if len(members) > 1:
            for criterion in members:
                _need(criterion.get("correlation_handling") == "EXPLICITLY_JUSTIFIED",
                      "criterion_correlation_not_addressed")
                _text(criterion.get("correlation_justification"),
                      "criterion_correlation_justification_missing")
    _need(policy["hard_constraint_registry_sha256"] == sha(canonical({
        "policy_id": policy["policy_id"],
        "policy_version": policy["policy_version"],
        "hard_constraints": constraints,
    })), "hard_constraint_policy_digest_mismatch")
    constraint_ids: set[str] = set()
    for constraint in constraints:
        _need(isinstance(constraint, Mapping), "hard_constraint_invalid")
        cid = _text(constraint.get("constraint_id"), "constraint_id_invalid")
        _need(cid not in constraint_ids, "hard_constraint_id_duplicate")
        constraint_ids.add(cid)
        _text(constraint.get("description"), "hard_constraint_description_missing")

    candidate_ids: set[str] = set()
    for candidate in candidates:
        _need(isinstance(candidate, Mapping), "candidate_invalid")
        cid = _text(candidate.get("candidate_id"), "candidate_id_invalid")
        _need(cid not in candidate_ids, "candidate_id_duplicate")
        candidate_ids.add(cid)
        _digest(candidate.get("base_snapshot_sha256"), "candidate_base_snapshot")
        _need(candidate["base_snapshot_sha256"] == body["ae29_snapshot_sha256"],
              "candidate_base_snapshot_mismatch")
        _digest(candidate.get("operations_sha256"), "candidate_operations")
        actions = candidate.get("actions")
        _need(isinstance(actions, list) and 0 < len(actions) <= max_depth,
              "candidate_actions_invalid_or_composition_bound_exceeded")
        action_ids: set[str] = set()
        for action in actions:
            _need(isinstance(action, Mapping), "candidate_action_invalid")
            action_id = _text(action.get("action_id"), "candidate_action_id")
            _need(action_id not in action_ids, "candidate_action_id_duplicate")
            action_ids.add(action_id)
            operator_id = _text(action.get("operator_id"), "candidate_operator_id")
            _need(operator_id in set(operator_ids), "candidate_operator_outside_declared_domain")
            targets = action.get("target_paths")
            _need(isinstance(targets, list) and bool(targets)
                  and all(
                      isinstance(x, str) and bool(x) and len(x) <= 512
                      and not x.startswith("/") and "\\" not in x
                      and "\x00" not in x
                      and all(part not in {"", ".", ".."} for part in x.split("/"))
                      and x.split("/", 1)[0] != ".git"
                      and ":" not in x.split("/", 1)[0]
                      for x in targets
                  ), "candidate_action_targets_invalid")
            _need(isinstance(action.get("parameters"), Mapping),
                  "candidate_action_parameters_invalid")
            _need(isinstance(action.get("preconditions"), list)
                  and bool(action["preconditions"])
                  and all(isinstance(x, Mapping) for x in action["preconditions"]),
                  "candidate_preconditions_missing")
            _need(isinstance(action.get("expected_postconditions"), list)
                  and bool(action["expected_postconditions"])
                  and all(isinstance(x, Mapping) for x in action["expected_postconditions"]),
                  "candidate_postconditions_missing")
        _need(sha(canonical(actions)) == candidate["operations_sha256"],
              "candidate_operations_digest_mismatch")
        composition = candidate.get("composition_check")
        _need(isinstance(composition, Mapping)
              and composition.get("status") in CONSTRAINT_STATES,
              "candidate_composition_check_invalid")
        _need(composition.get("action_manifest_sha256") == candidate["operations_sha256"],
              "candidate_composition_action_binding_mismatch")
        _text(composition.get("method_id"), "candidate_composition_method_missing")
        _text(composition.get("method_version"), "candidate_composition_version_missing")
        _need(composition.get("checked_action_ids") == sorted(action_ids),
              "candidate_composition_action_coverage_mismatch")
        composition_refs = composition.get("evidence_refs", [])
        _need(isinstance(composition_refs, list), "candidate_composition_evidence_invalid")
        if composition["status"] != "UNKNOWN":
            _need(bool(composition_refs), "candidate_composition_evidence_missing")
        finding_ids = candidate.get("finding_ids")
        _need(isinstance(finding_ids, list) and bool(finding_ids)
              and len(finding_ids) == len(set(finding_ids))
              and all(isinstance(x, str) and x for x in finding_ids)
              and set(finding_ids) <= set(target_finding_ids),
              "candidate_finding_ids_invalid_or_outside_handoff")
        states = candidate.get("hard_constraint_results")
        measurements = candidate.get("measurements")
        _need(isinstance(states, Mapping) and set(states) == constraint_ids,
              "candidate_constraint_coverage_mismatch")
        _need(isinstance(measurements, Mapping) and set(measurements) == criterion_ids,
              "candidate_criterion_coverage_mismatch")
        for constraint_id, result in states.items():
            _need(isinstance(result, Mapping)
                  and result.get("status") in CONSTRAINT_STATES,
                  "hard_constraint_result_invalid")
            refs = result.get("evidence_refs", [])
            _need(isinstance(refs, list), "hard_constraint_evidence_invalid")
            if result["status"] != "UNKNOWN":
                _need(bool(refs), "hard_constraint_evidence_missing")
        for criterion in criteria:
            value = measurements[criterion["criterion_id"]]
            if value is None or (isinstance(value, Mapping) and value.get("status") == "UNKNOWN"):
                continue
            scale = criterion["scale"]
            low, high = float(scale["minimum"]), float(scale["maximum"])
            if isinstance(value, Mapping):
                _need(set(value) == {"lower", "upper"}, "criterion_interval_invalid")
                a = _number(value["lower"], "criterion_interval_lower")
                b = _number(value["upper"], "criterion_interval_upper")
                _need(low <= a <= b <= high, "criterion_interval_out_of_scale")
            else:
                v = _number(value, "criterion_value")
                _need(low <= v <= high, "criterion_value_out_of_scale")
    _need(len(canonical(body)) <= MAX_CANONICAL_BYTES, "candidate_space_byte_budget_exceeded")
    return body


def _constraint_state(candidate: Mapping[str, Any]) -> str:
    protected_roots = {".github", "validation", "validation-engine", "decision_memory"}
    for action in candidate["actions"]:
        for path in action["target_paths"]:
            normalized = path.replace("\\", "/")
            if normalized.split("/", 1)[0].casefold() in protected_roots:
                return "INFEASIBLE"
    statuses = [item["status"] for item in candidate["hard_constraint_results"].values()]
    statuses.append(candidate["composition_check"]["status"])
    if "VIOLATED" in statuses:
        return "INFEASIBLE"
    if "UNKNOWN" in statuses:
        return "NEEDS_REVIEW"
    return "FEASIBLE"


def _normalized_interval(value: Any, criterion: Mapping[str, Any]) -> tuple[float, float] | None:
    if value is None or (isinstance(value, Mapping) and value.get("status") == "UNKNOWN"):
        return None
    scale = criterion["scale"]
    low, high = float(scale["minimum"]), float(scale["maximum"])
    if isinstance(value, Mapping):
        a, b = float(value["lower"]), float(value["upper"])
    else:
        a = b = float(value)
    a, b = (a - low) / (high - low), (b - low) / (high - low)
    if criterion["direction"] == "MINIMIZE":
        a, b = 1.0 - b, 1.0 - a
    return a, b


def _pareto_front(candidates: list[dict[str, Any]], criteria: list[dict[str, Any]]) -> list[str]:
    normalized = {
        c["candidate_id"]: [
            _normalized_interval(c["measurements"][k["criterion_id"]], k)
            for k in criteria
        ] for c in candidates
    }
    def dominates(a: str, b: str) -> bool:
        av, bv = normalized[a], normalized[b]
        if any(x is None or y is None for x, y in zip(av, bv)):
            return False
        no_worse = all(x[0] >= y[1] for x, y in zip(av, bv))
        strictly = any(x[0] > y[1] for x, y in zip(av, bv))
        return no_worse and strictly
    return sorted(
        cid for cid in normalized
        if not any(dominates(other, cid) for other in normalized if other != cid)
    )


def _weighted_score(candidate: Mapping[str, Any], criteria: list[dict[str, Any]]) -> tuple[float, float] | None:
    weights = [_number(c.get("weight"), "criterion_weight_missing") for c in criteria]
    _need(all(w >= 0 for w in weights) and sum(weights) > 0,
          "criterion_weights_invalid")
    total = sum(weights)
    score_low = score_high = 0.0
    for criterion, weight in zip(criteria, weights):
        interval = _normalized_interval(candidate["measurements"][criterion["criterion_id"]], criterion)
        if interval is None:
            return None
        score_low += (weight / total) * interval[0]
        score_high += (weight / total) * interval[1]
    return score_low, score_high


def evaluate_remediation_candidates(
    candidate_space: Mapping[str, Any],
    *,
    decision_rule: str,
    weight_scenarios: Sequence[Mapping[str, float]] = (),
) -> dict[str, Any]:
    """Evaluate candidates without applying them or granting repair authority.

    Pareto and weighted-sum are supported as alternative primary rules.
    Expected utility and minimax regret are intentionally not inferred from
    heuristic scores; they require explicit outcome/scenario probability and
    utility contracts that are not part of this v1 input schema.
    """
    _need(decision_rule in DECISION_RULES, "decision_rule_unsupported")
    space = _validate_candidate_space(candidate_space)
    criteria = [dict(c) for c in space["criteria"]]
    _need(isinstance(weight_scenarios, Sequence)
          and not isinstance(weight_scenarios, (str, bytes)),
          "weight_scenarios_invalid")
    _need(not weight_scenarios or decision_rule == "WEIGHTED_SUM",
          "weight_scenarios_require_weighted_sum")
    _need(len(weight_scenarios) <= MAX_SCENARIOS, "weight_scenario_budget_exceeded")
    for scenario in weight_scenarios:
        _need(isinstance(scenario, Mapping)
              and set(scenario) == {c["criterion_id"] for c in criteria},
              "weight_scenario_criteria_mismatch")
        values = [_number(scenario[c["criterion_id"]], "scenario_weight") for c in criteria]
        _need(all(x >= 0 for x in values) and sum(values) > 0,
              "scenario_weights_invalid")
    if decision_rule == "WEIGHTED_SUM":
        weights = [_number(c.get("weight"), "criterion_weight_missing") for c in criteria]
        _need(all(w >= 0 for w in weights) and sum(weights) > 0,
              "criterion_weights_invalid")
        for criterion in criteria:
            if criterion["kind"] == "ordinal":
                _text(criterion["scale"].get("cardinality_basis"),
                      "ordinal_cardinality_basis_missing")
    candidates = [dict(c) for c in space["candidates"]]
    feasible, unresolved = [], []
    dispositions = {}
    exclusion_reasons = {}
    for candidate in candidates:
        state = _constraint_state(candidate)
        dispositions[candidate["candidate_id"]] = state
        if state == "INFEASIBLE":
            protected_roots = {".github", "validation", "validation-engine", "decision_memory"}
            protected_paths = sorted({
                path for action in candidate["actions"] for path in action["target_paths"]
                if path.replace("\\", "/").split("/", 1)[0].casefold() in protected_roots
            })
            violated = sorted(
                key for key, value in candidate["hard_constraint_results"].items()
                if value["status"] == "VIOLATED"
            )
            reasons = []
            if protected_paths:
                reasons.append("AE29_PROTECTED_PATH")
            if violated:
                reasons.extend("HARD_CONSTRAINT:" + item for item in violated)
            exclusion_reasons[candidate["candidate_id"]] = reasons or ["COMPOSITION_CONSTRAINT_VIOLATED"]
        if state == "FEASIBLE":
            feasible.append(candidate)
        elif state == "NEEDS_REVIEW":
            unresolved.append(candidate)

    record: dict[str, Any] = {
        "schema_version": DECISION_SCHEMA,
        "decision_id": space["decision_id"],
        "candidate_space_sha256": space["candidate_space_sha256"],
        "decision_basis": {
            "policy": copy.deepcopy(space["policy"]),
            "criteria": copy.deepcopy(criteria),
            "hard_constraints": copy.deepcopy(space["hard_constraints"]),
            "target_finding_ids": copy.deepcopy(space["target_finding_ids"]),
            "candidates": [{
                "candidate_id": item["candidate_id"],
                "description": item.get("description"),
                "base_snapshot_sha256": item["base_snapshot_sha256"],
                "operations_sha256": item["operations_sha256"],
                "actions": copy.deepcopy(item["actions"]),
                "finding_ids": copy.deepcopy(item["finding_ids"]),
                "hard_constraint_results": copy.deepcopy(item["hard_constraint_results"]),
                "composition_check": copy.deepcopy(item["composition_check"]),
                "raw_measurements": copy.deepcopy(item["measurements"]),
            } for item in candidates],
        },
        "source": {
            "handoff_sha256": space["handoff_sha256"],
            "ae29_snapshot_sha256": space["ae29_snapshot_sha256"],
            "source_snapshot_id": space["source_snapshot_id"],
            "graph_snapshot_id": space["graph_snapshot_id"],
            "finding_ledger_sha256": space["finding_ledger_sha256"],
        },
        "generation": {
            "status": space["generation"]["status"],
            "generator_id": space["generation"]["generator_id"],
            "generator_version": space["generation"]["generator_version"],
            "declared_domain": copy.deepcopy(space["generation"]["domain"]),
            "completeness_basis": space["generation"].get("completeness_basis"),
            "unsupported_patterns": copy.deepcopy(space["generation"].get("unsupported_patterns", [])),
            "enumerated_count": len(candidates),
            "exhaustive_within_declared_domain":
                space["generation"]["status"] == "EXHAUSTIVE",
            "boundary_statement": space["generation"]["boundary_statement"],
            "truncation_reasons": copy.deepcopy(space["generation"].get("truncation_reasons", [])),
        },
        "decision_rule": decision_rule,
        "candidate_dispositions": dispositions,
        "candidate_exclusion_reasons": exclusion_reasons,
        "feasible_candidate_ids": sorted(c["candidate_id"] for c in feasible),
        "unresolved_candidate_ids": sorted(c["candidate_id"] for c in unresolved),
        "excluded_candidate_ids": sorted(cid for cid, state in dispositions.items() if state == "INFEASIBLE"),
        "ranking": [],
        "criterion_evaluations": {
            candidate["candidate_id"]: {
                criterion["criterion_id"]: _normalized_interval(
                    candidate["measurements"][criterion["criterion_id"]], criterion
                )
                for criterion in criteria
            } for candidate in feasible
        },
        "pareto_front_candidate_ids": [],
        "selected_candidate_id": None,
        "best_candidate_within_explored_set": None,
        "sensitivity": {
            "evaluated": bool(weight_scenarios),
            "weight_scenarios": [dict(item) for item in weight_scenarios],
            "winner_ids": [],
            "stable": None,
            "consistent_with_primary": None,
        },
        "decision_status": None,
        "authority": {
            "candidate_only": True,
            "repair_authorized": False,
            "repository_mutation_authorized": False,
            "global_optimality_established": False,
        },
    }

    sensitivity_requires_review = False
    if decision_rule == "PARETO":
        # Unknown measurements are preserved as review-required, never zero-filled.
        fully_measured = [
            c for c in feasible
            if all(_normalized_interval(c["measurements"][k["criterion_id"]], k) is not None
                   for k in criteria)
        ]
        front = _pareto_front(fully_measured, criteria)
        record["pareto_front_candidate_ids"] = front
        record["ranking"] = [{
            "candidate_id": cid,
            "rank": i + 1,
            "criterion_intervals": record["criterion_evaluations"][cid],
        } for i, cid in enumerate(front)]
        winner = front[0] if len(front) == 1 else None
    else:
        scored = []
        for candidate in feasible:
            score = _weighted_score(candidate, criteria)
            if score is not None:
                scored.append((candidate["candidate_id"], score[0], score[1]))
        scored.sort(key=lambda item: (-item[1], -item[2], item[0]))
        record["ranking"] = [
            {"candidate_id": cid, "score_lower": low, "score_upper": high, "rank": i + 1}
            for i, (cid, low, high) in enumerate(scored)
        ]
        winner = None
        if scored and (len(scored) == 1 or scored[0][1] > max(x[2] for x in scored[1:])):
            winner = scored[0][0]
        if weight_scenarios:
            scenario_winners = []
            for scenario in weight_scenarios:
                scenario_criteria = [dict(c, weight=scenario[c["criterion_id"]]) for c in criteria]
                scenario_scores = [
                    (c["candidate_id"], _weighted_score(c, scenario_criteria))
                    for c in feasible
                ]
                scenario_scores = [(cid, s) for cid, s in scenario_scores if s is not None]
                scenario_scores.sort(key=lambda item: (-item[1][0], -item[1][1], item[0]))
                if scenario_scores and (len(scenario_scores) == 1 or
                    scenario_scores[0][1][0] > max(x[1][1] for x in scenario_scores[1:])):
                    scenario_winners.append(scenario_scores[0][0])
                else:
                    scenario_winners.append(None)
            unique = set(scenario_winners)
            record["sensitivity"] = {
                "evaluated": True,
                "weight_scenarios": [dict(item) for item in weight_scenarios],
                "winner_ids": scenario_winners,
                "stable": len(unique) == 1 and None not in unique,
                "consistent_with_primary": (
                    len(unique) == 1 and None not in unique and scenario_winners[0] == winner
                ),
            }
            if (not record["sensitivity"]["stable"]
                    or (scenario_winners and scenario_winners[0] != winner)):
                winner = None
                sensitivity_requires_review = True

    generation_complete = space["generation"]["status"] == "EXHAUSTIVE"
    measurement_unresolved = sorted(
        candidate["candidate_id"] for candidate in feasible
        if any(
            value is None or (isinstance(value, Mapping) and value.get("status") == "UNKNOWN")
            for value in candidate["measurements"].values()
        )
    )
    any_unknown_measurement = bool(measurement_unresolved)
    record["measurement_unresolved_candidate_ids"] = measurement_unresolved
    if unresolved or any_unknown_measurement:
        winner = None
    record["best_candidate_within_explored_set"] = winner
    if not generation_complete:
        record["decision_status"] = "CANDIDATE_SET_INCOMPLETE"
    elif unresolved or any_unknown_measurement or sensitivity_requires_review:
        record["decision_status"] = "NEEDS_REVIEW"
    elif not feasible:
        record["decision_status"] = "NO_ADMISSIBLE_CANDIDATE"
    elif winner is None:
        record["decision_status"] = "INCOMPARABLE"
    else:
        record["decision_status"] = "SELECTED_WITHIN_DECLARED_CANDIDATE_SET"
        record["selected_candidate_id"] = winner
    record["decision_sha256"] = sha(canonical(record))
    return record


def verify_remediation_decision(
    candidate_space: Mapping[str, Any],
    decision: Mapping[str, Any],
    *,
    decision_rule: str,
    weight_scenarios: Sequence[Mapping[str, float]] = (),
) -> dict[str, Any]:
    """Replay the decision from the sealed candidate space and compare bytes."""
    expected = evaluate_remediation_candidates(
        candidate_space, decision_rule=decision_rule,
        weight_scenarios=weight_scenarios,
    )
    _need(isinstance(decision, Mapping), "decision_record_invalid")
    _need(canonical(dict(decision)) == canonical(expected), "decision_replay_mismatch")
    return {
        "valid": True,
        "decision_sha256": expected["decision_sha256"],
        "decision_status": expected["decision_status"],
        "global_optimality_established": False,
    }
