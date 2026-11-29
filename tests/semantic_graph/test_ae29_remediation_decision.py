from __future__ import annotations

import copy
import unittest

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29.remediation_decision import (
    CANDIDATE_SPACE_SCHEMA,
    RemediationDecisionError,
    evaluate_remediation_candidates,
    seal_candidate_space,
    verify_remediation_decision,
)


BASE = "a" * 64
HANDOFF = "b" * 64
SOURCE = "c" * 64
GRAPH = "d" * 64
LEDGER = "e" * 64


def _candidate(candidate_id, cost, reversibility, *, safety="SATISFIED",
               safety_refs=None, operations=None):
    actions = [{
        "action_id": "action-" + candidate_id,
        "operator_id": "replace-config-value",
        "target_paths": ["config/settings.yml"],
        "parameters": {"setting": "transport.mode", "value": "bounded"},
        "preconditions": [{"kind": "file_digest_matches", "path": "config/settings.yml"}],
        "expected_postconditions": [{"kind": "setting_equals", "path": "config/settings.yml",
                                    "key": "transport.mode", "value": "bounded"}],
    }]
    return {
        "candidate_id": candidate_id,
        "description": "Bounded fixture candidate " + candidate_id,
        "base_snapshot_sha256": BASE,
        "operations_sha256": operations or sha(canonical(actions)),
        "actions": actions,
        "composition_check": {
            "status": "SATISFIED",
            "action_manifest_sha256": sha(canonical(actions)),
            "method_id": "single-action-trivial",
            "method_version": "1.0.0",
            "checked_action_ids": ["action-" + candidate_id],
            "evidence_refs": ["composition:single-action-trivial"],
        },
        "finding_ids": ["finding-1"],
        "hard_constraint_results": {
            "no-protected-path-regression": {
                "status": safety,
                "evidence_refs": safety_refs if safety_refs is not None else ["check:" + candidate_id],
            }
        },
        "measurements": {
            "engineering_cost": cost,
            "reversibility": reversibility,
        },
    }


def _space(candidates=None, *, status="EXHAUSTIVE", unsupported=None, truncation=None):
    if candidates is None:
        candidates = [
            _candidate("repair-a", 20, 0.8),
            _candidate("repair-b", 10, 0.5),
        ]
    hard_constraints = [{
        "constraint_id": "no-protected-path-regression",
        "description": "Candidate must not alter protected paths or increase protected reachability.",
    }]
    policy_id = "fixture-remediation-policy"
    policy_version = "1.0.0"
    policy = {
        "policy_id": policy_id,
        "policy_version": policy_version,
        "hard_constraint_registry_sha256": sha(canonical({
            "policy_id": policy_id,
            "policy_version": policy_version,
            "hard_constraints": hard_constraints,
        })),
    }
    generation = {
        "generator_id": "fixture-catalogue",
        "generator_version": "1.0.0",
        "status": status,
        "domain": {
            "operator_ids": sorted({
                action["operator_id"] for candidate in candidates for action in candidate["actions"]
            }) or ["replace-config-value"],
            "parameter_bounds": {"target_count": [1, 2]},
            "max_composition_depth": max(
                [len(candidate["actions"]) for candidate in candidates] or [1]
            ),
            "max_candidates": 8,
        },
        "boundary_statement": "Only the declared one-step operator and bounded target domain are represented.",
        "enumerated_count": len(candidates),
        "exhaustive_within_declared_domain": status == "EXHAUSTIVE",
        "completeness_basis": "Finite target list enumerated by the fixture generator."
            if status == "EXHAUSTIVE" else None,
        "truncation_reasons": truncation or [],
        "unsupported_patterns": unsupported or [],
    }
    return seal_candidate_space({
        "schema_version": CANDIDATE_SPACE_SCHEMA,
        "decision_id": "decision-fixture-1",
        "handoff_sha256": HANDOFF,
        "source_snapshot_id": SOURCE,
        "graph_snapshot_id": GRAPH,
        "finding_ledger_sha256": LEDGER,
        "ae29_snapshot_sha256": BASE,
        "target_finding_ids": ["finding-1"],
        "policy": policy,
        "generation": generation,
        "hard_constraints": hard_constraints,
        "criteria": [
            {
                "criterion_id": "engineering_cost",
                "kind": "ratio",
                "direction": "MINIMIZE",
                "unit": "engineer-hours",
                "scale": {"minimum": 0, "maximum": 100, "normalization": "MIN_MAX_LINEAR"},
                "weight": 0.6,
            },
            {
                "criterion_id": "reversibility",
                "kind": "ordinal",
                "direction": "MAXIMIZE",
                "unit": "declared 0..1 ordinal scale",
                "scale": {"minimum": 0, "maximum": 1, "normalization": "MIN_MAX_LINEAR", "cardinality_basis": "Policy-approved equal-interval reversibility scale for this fixture."},
                "weight": 0.4,
            },
        ],
        "candidates": candidates,
    })


class RemediationDecisionTests(unittest.TestCase):
    def test_weighted_sum_selects_only_within_complete_declared_set(self):
        space = _space()
        result = evaluate_remediation_candidates(space, decision_rule="WEIGHTED_SUM")
        self.assertEqual(result["decision_status"], "SELECTED_WITHIN_DECLARED_CANDIDATE_SET")
        self.assertEqual(result["selected_candidate_id"], "repair-a")
        self.assertFalse(result["authority"]["repair_authorized"])
        self.assertFalse(result["authority"]["global_optimality_established"])
        self.assertEqual(result["source"]["handoff_sha256"], HANDOFF)

    def test_hard_constraint_failure_cannot_be_compensated_by_high_score(self):
        unsafe = _candidate("repair-z", 0, 1.0, safety="VIOLATED")
        result = evaluate_remediation_candidates(
            _space([_candidate("repair-a", 50, 0.5), unsafe]),
            decision_rule="WEIGHTED_SUM",
        )
        self.assertEqual(result["candidate_dispositions"]["repair-z"], "INFEASIBLE")
        self.assertNotIn("repair-z", result["feasible_candidate_ids"])
        self.assertEqual(result["selected_candidate_id"], "repair-a")

    def test_unknown_hard_constraint_requires_review_not_feasibility(self):
        unknown = _candidate("repair-u", 1, 1.0, safety="UNKNOWN", safety_refs=[])
        result = evaluate_remediation_candidates(_space([unknown]), decision_rule="PARETO")
        self.assertEqual(result["candidate_dispositions"]["repair-u"], "NEEDS_REVIEW")
        self.assertEqual(result["decision_status"], "NEEDS_REVIEW")
        self.assertIsNone(result["selected_candidate_id"])

    def test_unresolved_multi_action_composition_requires_review(self):
        candidate = _candidate("repair-c", 10, 0.8)
        candidate["actions"].append({
            "action_id": "action-secondary",
            "operator_id": "update-dependent-reference",
            "target_paths": ["src/client.py"],
            "parameters": {"reference": "transport.mode"},
            "preconditions": [{"kind": "reference_exists", "path": "src/client.py"}],
            "expected_postconditions": [{"kind": "reference_updated", "path": "src/client.py"}],
        })
        from audit_engine.semantic_audit.ae24.contracts import canonical, sha
        candidate["operations_sha256"] = sha(canonical(candidate["actions"]))
        candidate["composition_check"] = {
            "status": "UNKNOWN",
            "action_manifest_sha256": candidate["operations_sha256"],
            "method_id": "bounded-conflict-check",
            "method_version": "1.0.0",
            "checked_action_ids": sorted(a["action_id"] for a in candidate["actions"]),
            "evidence_refs": [],
        }
        result = evaluate_remediation_candidates(_space([candidate]), decision_rule="PARETO")
        self.assertEqual(result["decision_status"], "NEEDS_REVIEW")
        self.assertEqual(result["candidate_dispositions"]["repair-c"], "NEEDS_REVIEW")

    def test_action_manifest_digest_is_verified(self):
        candidate = _candidate("repair-d", 10, 0.8)
        candidate["actions"][0]["parameters"]["value"] = "different"
        with self.assertRaisesRegex(RemediationDecisionError, "candidate_operations_digest_mismatch"):
            evaluate_remediation_candidates(_space([candidate]), decision_rule="PARETO")

    def test_exhaustive_empty_candidate_space_reports_no_admissible_candidate(self):
        result = evaluate_remediation_candidates(_space([]), decision_rule="PARETO")
        self.assertEqual(result["generation"]["enumerated_count"], 0)
        self.assertEqual(result["decision_status"], "NO_ADMISSIBLE_CANDIDATE")
        self.assertEqual(result["feasible_candidate_ids"], [])

    def test_overlapping_measurement_intervals_do_not_force_weighted_winner(self):
        a = _candidate("repair-a", 10, 0.8)
        b = _candidate("repair-b", 20, 0.7)
        a["measurements"]["engineering_cost"] = {"lower": 5, "upper": 25}
        b["measurements"]["engineering_cost"] = {"lower": 8, "upper": 28}
        result = evaluate_remediation_candidates(
            _space([a, b]), decision_rule="WEIGHTED_SUM"
        )
        self.assertEqual(result["decision_status"], "INCOMPARABLE")
        self.assertIsNone(result["selected_candidate_id"])

    def test_no_admissible_candidate_is_a_valid_outcome(self):
        failed = _candidate("repair-x", 1, 1.0, safety="VIOLATED")
        result = evaluate_remediation_candidates(_space([failed]), decision_rule="PARETO")
        self.assertEqual(result["decision_status"], "NO_ADMISSIBLE_CANDIDATE")

    def test_incomplete_generation_never_claims_a_selection_or_global_optimum(self):
        result = evaluate_remediation_candidates(
            _space(status="INCOMPLETE", truncation=["candidate budget reached"]),
            decision_rule="WEIGHTED_SUM",
        )
        self.assertEqual(result["decision_status"], "CANDIDATE_SET_INCOMPLETE")
        self.assertIsNone(result["selected_candidate_id"])
        self.assertIsNotNone(result["best_candidate_within_explored_set"])
        self.assertFalse(result["generation"]["exhaustive_within_declared_domain"])

    def test_heuristic_generation_requires_explicit_unsupported_scope(self):
        result = evaluate_remediation_candidates(
            _space(status="HEURISTIC", unsupported=["multi-file coordinated edits"]),
            decision_rule="PARETO",
        )
        self.assertEqual(result["decision_status"], "CANDIDATE_SET_INCOMPLETE")

    def test_pareto_incomparable_candidates_are_not_forced_into_one_winner(self):
        candidates = [
            _candidate("repair-a", 10, 0.2),
            _candidate("repair-b", 30, 0.9),
        ]
        result = evaluate_remediation_candidates(_space(candidates), decision_rule="PARETO")
        self.assertEqual(result["decision_status"], "INCOMPARABLE")
        self.assertEqual(result["pareto_front_candidate_ids"], ["repair-a", "repair-b"])
        self.assertIsNone(result["selected_candidate_id"])

    def test_ae29_protected_paths_are_intrinsically_excluded(self):
        candidate = _candidate("repair-p", 0, 1.0)
        candidate["actions"][0]["target_paths"] = [".GitHub/workflows/critical.yml"]
        from audit_engine.semantic_audit.ae24.contracts import canonical, sha
        candidate["operations_sha256"] = sha(canonical(candidate["actions"]))
        candidate["composition_check"]["action_manifest_sha256"] = candidate["operations_sha256"]
        result = evaluate_remediation_candidates(_space([candidate]), decision_rule="WEIGHTED_SUM")
        self.assertEqual(result["candidate_dispositions"]["repair-p"], "INFEASIBLE")
        self.assertEqual(result["candidate_exclusion_reasons"]["repair-p"], ["AE29_PROTECTED_PATH"])
        self.assertEqual(result["decision_status"], "NO_ADMISSIBLE_CANDIDATE")

    def test_drive_qualified_target_paths_are_rejected(self):
        candidate = _candidate("repair-drive", 10, 0.8)
        candidate["actions"][0]["target_paths"] = ["C:/repo/config.yml"]
        from audit_engine.semantic_audit.ae24.contracts import canonical, sha
        candidate["operations_sha256"] = sha(canonical(candidate["actions"]))
        candidate["composition_check"]["action_manifest_sha256"] = candidate["operations_sha256"]
        with self.assertRaisesRegex(RemediationDecisionError, "candidate_action_targets_invalid"):
            evaluate_remediation_candidates(_space([candidate]), decision_rule="PARETO")

    def test_unknown_criterion_value_is_not_imputed_as_zero(self):
        candidate = _candidate("repair-a", None, 0.8)
        result = evaluate_remediation_candidates(_space([candidate]), decision_rule="WEIGHTED_SUM")
        self.assertEqual(result["decision_status"], "NEEDS_REVIEW")
        self.assertEqual(result["ranking"], [])
        self.assertIsNone(result["selected_candidate_id"])

    def test_unresolved_candidate_prevents_claiming_an_explored_set_winner(self):
        known = _candidate("repair-a", 10, 0.8)
        unknown = _candidate("repair-b", None, 0.9)
        result = evaluate_remediation_candidates(
            _space([known, unknown]), decision_rule="WEIGHTED_SUM"
        )
        self.assertEqual(result["decision_status"], "NEEDS_REVIEW")
        self.assertIsNone(result["best_candidate_within_explored_set"])
        self.assertIsNone(result["selected_candidate_id"])
        self.assertEqual(result["measurement_unresolved_candidate_ids"], ["repair-b"])

    def test_weight_sensitivity_reports_rank_reversal(self):
        space = _space([
            _candidate("repair-a", 10, 0.2),
            _candidate("repair-b", 30, 0.9),
        ])
        scenarios = [
            {"engineering_cost": 0.95, "reversibility": 0.05},
            {"engineering_cost": 0.05, "reversibility": 0.95},
        ]
        result = evaluate_remediation_candidates(
            space, decision_rule="WEIGHTED_SUM", weight_scenarios=scenarios
        )
        self.assertTrue(result["sensitivity"]["evaluated"])
        self.assertFalse(result["sensitivity"]["stable"])
        self.assertEqual(result["decision_status"], "NEEDS_REVIEW")
        self.assertIsNone(result["selected_candidate_id"])

    def test_weighted_sum_requires_explicit_weights(self):
        space = _space()
        body = copy.deepcopy({k: v for k, v in space.items() if k != "candidate_space_sha256"})
        body["criteria"][0].pop("weight")
        from audit_engine.semantic_audit.ae29.remediation_decision import _seal
        malformed = _seal(body, "candidate_space_sha256")
        with self.assertRaisesRegex(RemediationDecisionError, "criterion_weight_missing"):
            evaluate_remediation_candidates(malformed, decision_rule="WEIGHTED_SUM")

    def test_candidate_space_tampering_is_rejected(self):
        space = _space()
        tampered = copy.deepcopy(space)
        tampered["candidates"][0]["measurements"]["engineering_cost"] = 0
        with self.assertRaisesRegex(RemediationDecisionError, "candidate_space_digest_mismatch"):
            evaluate_remediation_candidates(tampered, decision_rule="PARETO")

    def test_decision_replay_detects_changed_record(self):
        space = _space()
        result = evaluate_remediation_candidates(space, decision_rule="WEIGHTED_SUM")
        self.assertTrue(verify_remediation_decision(
            space, result, decision_rule="WEIGHTED_SUM"
        )["valid"])
        tampered = copy.deepcopy(result)
        tampered["selected_candidate_id"] = "repair-a"
        with self.assertRaisesRegex(RemediationDecisionError, "decision_replay_mismatch"):
            verify_remediation_decision(space, tampered, decision_rule="WEIGHTED_SUM")

    def test_candidate_must_use_the_handoff_ae29_snapshot(self):
        candidate = _candidate("repair-a", 10, 0.8)
        candidate["base_snapshot_sha256"] = "f" * 64
        with self.assertRaisesRegex(RemediationDecisionError, "candidate_base_snapshot_mismatch"):
            evaluate_remediation_candidates(_space([candidate]), decision_rule="PARETO")

    def test_candidate_cannot_target_a_finding_outside_the_handoff(self):
        candidate = _candidate("repair-a", 10, 0.8)
        candidate["finding_ids"] = ["finding-not-in-handoff"]
        with self.assertRaisesRegex(
            RemediationDecisionError, "candidate_finding_ids_invalid_or_outside_handoff"
        ):
            evaluate_remediation_candidates(_space([candidate]), decision_rule="PARETO")

    def test_hard_constraint_policy_version_is_digest_bound(self):
        space = _space()
        body = copy.deepcopy({k: v for k, v in space.items() if k != "candidate_space_sha256"})
        body["policy"]["policy_version"] = "2.0.0"
        malformed = seal_candidate_space(body)
        with self.assertRaisesRegex(
            RemediationDecisionError, "hard_constraint_policy_digest_mismatch"
        ):
            evaluate_remediation_candidates(malformed, decision_rule="PARETO")

    def test_action_operator_must_be_in_declared_generator_domain(self):
        space = _space()
        body = copy.deepcopy({k: v for k, v in space.items() if k != "candidate_space_sha256"})
        body["generation"]["domain"]["operator_ids"] = ["different-operator"]
        malformed = seal_candidate_space(body)
        with self.assertRaisesRegex(
            RemediationDecisionError, "candidate_operator_outside_declared_domain"
        ):
            evaluate_remediation_candidates(malformed, decision_rule="PARETO")

    def test_candidate_count_cannot_exceed_declared_generator_bound(self):
        space = _space()
        body = copy.deepcopy({k: v for k, v in space.items() if k != "candidate_space_sha256"})
        body["generation"]["domain"]["max_candidates"] = 1
        malformed = seal_candidate_space(body)
        with self.assertRaisesRegex(
            RemediationDecisionError, "candidate_generator_bound_exceeded"
        ):
            evaluate_remediation_candidates(malformed, decision_rule="PARETO")

    def test_candidate_action_count_cannot_exceed_composition_depth(self):
        candidate = _candidate("repair-composed", 10, 0.8)
        candidate["actions"].append(copy.deepcopy(candidate["actions"][0]))
        candidate["actions"][1]["action_id"] = "action-secondary"
        from audit_engine.semantic_audit.ae24.contracts import canonical, sha
        candidate["operations_sha256"] = sha(canonical(candidate["actions"]))
        candidate["composition_check"]["action_manifest_sha256"] = candidate["operations_sha256"]
        candidate["composition_check"]["checked_action_ids"] = sorted(
            action["action_id"] for action in candidate["actions"]
        )
        space = _space([candidate])
        body = copy.deepcopy({k: v for k, v in space.items() if k != "candidate_space_sha256"})
        body["generation"]["domain"]["max_composition_depth"] = 1
        malformed = seal_candidate_space(body)
        with self.assertRaisesRegex(
            RemediationDecisionError, "candidate_actions_invalid_or_composition_bound_exceeded"
        ):
            evaluate_remediation_candidates(malformed, decision_rule="PARETO")

    def test_min_max_normalization_is_invariant_to_constant_unit_shift(self):
        original = _space()
        baseline = evaluate_remediation_candidates(original, decision_rule="WEIGHTED_SUM")
        body = copy.deepcopy({k: v for k, v in original.items() if k != "candidate_space_sha256"})
        cost = next(c for c in body["criteria"] if c["criterion_id"] == "engineering_cost")
        cost["scale"]["minimum"] += 10
        cost["scale"]["maximum"] += 10
        for candidate in body["candidates"]:
            candidate["measurements"]["engineering_cost"] += 10
        shifted = seal_candidate_space(body)
        shifted_result = evaluate_remediation_candidates(shifted, decision_rule="WEIGHTED_SUM")
        self.assertEqual(
            baseline["selected_candidate_id"], shifted_result["selected_candidate_id"]
        )
        self.assertEqual(
            baseline["ranking"][0]["score_lower"], shifted_result["ranking"][0]["score_lower"]
        )

    def test_declared_correlated_criteria_require_explicit_justification(self):
        space = _space()
        body = copy.deepcopy({k: v for k, v in space.items() if k != "candidate_space_sha256"})
        first = body["criteria"][0]
        first["correlation_group"] = "impact"
        second = copy.deepcopy(first)
        second["criterion_id"] = "impact_proxy_2"
        second["weight"] = 0.2
        body["criteria"].append(second)
        for candidate in body["candidates"]:
            candidate["measurements"]["impact_proxy_2"] = candidate["measurements"]["engineering_cost"]
        malformed = seal_candidate_space(body)
        with self.assertRaisesRegex(
            RemediationDecisionError, "criterion_correlation_not_addressed"
        ):
            evaluate_remediation_candidates(malformed, decision_rule="WEIGHTED_SUM")

    def test_duplicate_candidate_identity_is_rejected(self):
        candidate = _candidate("repair-a", 10, 0.5)
        with self.assertRaisesRegex(RemediationDecisionError, "candidate_id_duplicate"):
            evaluate_remediation_candidates(
                _space([candidate, copy.deepcopy(candidate)]), decision_rule="PARETO"
            )


if __name__ == "__main__":
    unittest.main()
