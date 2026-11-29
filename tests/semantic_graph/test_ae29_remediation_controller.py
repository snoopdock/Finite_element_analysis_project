from __future__ import annotations

import copy
import unittest

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29.remediation_decision import (
    evaluate_remediation_candidates,
    seal_candidate_space,
)
from audit_engine.semantic_audit.ae29.remediation_controller import (
    INTAKE_SCHEMA,
    RemediationIntakeError,
    evaluate_deterministic_remediation_intake,
    verify_deterministic_remediation_intake,
)
from test_ae32c_ae29_bridge import _fixture
from test_ae29_remediation_decision import _space


def _intake_inputs():
    from audit_engine.semantic_audit.ae29.ae32c_bridge import build_ae32c_finding_handoff

    source, graph, snapshot = _fixture()
    finding_id = graph["finding_ledger"]["findings"][0]["finding_id"]
    projected = build_ae32c_finding_handoff(source, graph, snapshot, [finding_id])
    handoff, audit = projected["handoff"], projected["ae29_audit_report"]

    base = _space()
    body = {key: copy.deepcopy(value) for key, value in base.items()
            if key != "candidate_space_sha256"}
    body.update({
        "handoff_sha256": handoff["handoff_sha256"],
        "source_snapshot_id": handoff["source"]["source_snapshot_id"],
        "graph_snapshot_id": handoff["graph"]["graph_snapshot_id"],
        "finding_ledger_sha256": handoff["finding_ledger"]["ledger_sha256"],
        "ae29_snapshot_sha256": snapshot.snapshot_sha256,
        "target_finding_ids": [finding_id],
    })
    for candidate in body["candidates"]:
        candidate["base_snapshot_sha256"] = snapshot.snapshot_sha256
        candidate["finding_ids"] = [finding_id]
        for action in candidate["actions"]:
            action["target_paths"] = ["src/a.py"]
            action["preconditions"] = [{"kind": "file_digest_matches", "path": "src/a.py"}]
            action["expected_postconditions"] = [{"kind": "file_content_changed", "path": "src/a.py"}]
        digest = sha(canonical(candidate["actions"]))
        candidate["operations_sha256"] = digest
        candidate["composition_check"]["action_manifest_sha256"] = digest
    space = seal_candidate_space(body)
    decision = evaluate_remediation_candidates(space, decision_rule="WEIGHTED_SUM")
    return source, graph, snapshot, handoff, audit, space, decision


class DeterministicRemediationControllerTests(unittest.TestCase):
    def _evaluate(self, values=None):
        source, graph, snapshot, handoff, audit, space, decision = values or _intake_inputs()
        return evaluate_deterministic_remediation_intake(
            source_manifest=source, graph_manifest=graph, snapshot=snapshot,
            handoff=handoff, ae29_audit_report=audit, candidate_space=space,
            decision=decision, decision_rule="WEIGHTED_SUM",
        )

    def test_consumes_verified_deterministic_handoff_without_relabeling_neural_handoff(self):
        result = self._evaluate()
        self.assertEqual(result["schema_version"], INTAKE_SCHEMA)
        self.assertEqual(result["handoff"]["schema_version"], "ae29/ae32c-finding-handoff/v1")
        self.assertNotIn("neural_handoff_sha256", result["handoff"])

    def test_replays_complete_handoff_candidate_and_decision_chain(self):
        values = _intake_inputs()
        result = self._evaluate(values)
        source, graph, snapshot, handoff, audit, space, decision = values
        verified = verify_deterministic_remediation_intake(
            source_manifest=source, graph_manifest=graph, snapshot=snapshot,
            handoff=handoff, ae29_audit_report=audit, candidate_space=space,
            decision=decision, intake=result, decision_rule="WEIGHTED_SUM",
        )
        self.assertTrue(verified["valid"])
        self.assertFalse(verified["repair_authorized"])

    def test_handoff_must_replay_from_primary_source_and_graph_inputs(self):
        values = list(_intake_inputs())
        values[3] = copy.deepcopy(values[3])
        values[3]["source"]["commit_oid"] = "f" * 40
        values[3]["handoff_sha256"] = sha(canonical({
            key: value for key, value in values[3].items() if key != "handoff_sha256"
        }))
        with self.assertRaisesRegex(RemediationIntakeError, "upstream_validation_failed"):
            self._evaluate(tuple(values))

    def test_stale_candidate_snapshot_is_rejected(self):
        values = list(_intake_inputs())
        body = {key: value for key, value in values[5].items()
                if key != "candidate_space_sha256"}
        body["ae29_snapshot_sha256"] = "f" * 64
        for candidate in body["candidates"]:
            candidate["base_snapshot_sha256"] = "f" * 64
        values[5] = seal_candidate_space(body)
        values[6] = evaluate_remediation_candidates(values[5], decision_rule="WEIGHTED_SUM")
        with self.assertRaisesRegex(RemediationIntakeError, "candidate_space_snapshot_stale"):
            self._evaluate(tuple(values))

    def test_incomplete_candidate_space_cannot_enter_controller_selection(self):
        values = list(_intake_inputs())
        body = {key: copy.deepcopy(value) for key, value in values[5].items()
                if key != "candidate_space_sha256"}
        body["generation"]["status"] = "INCOMPLETE"
        body["generation"]["exhaustive_within_declared_domain"] = False
        body["generation"]["completeness_basis"] = None
        body["generation"]["truncation_reasons"] = ["budget reached"]
        values[5] = seal_candidate_space(body)
        values[6] = evaluate_remediation_candidates(values[5], decision_rule="WEIGHTED_SUM")
        with self.assertRaisesRegex(RemediationIntakeError, "decision_does_not_select_unique_candidate"):
            self._evaluate(tuple(values))

    def test_selected_candidate_must_have_all_hard_constraints_satisfied(self):
        values = list(_intake_inputs())
        body = {key: copy.deepcopy(value) for key, value in values[5].items()
                if key != "candidate_space_sha256"}
        selected_id = values[6]["selected_candidate_id"]
        for candidate in body["candidates"]:
            if candidate["candidate_id"] == selected_id:
                candidate["hard_constraint_results"]["no-protected-path-regression"]["status"] = "UNKNOWN"
                candidate["hard_constraint_results"]["no-protected-path-regression"]["evidence_refs"] = []
        values[5] = seal_candidate_space(body)
        values[6] = evaluate_remediation_candidates(values[5], decision_rule="WEIGHTED_SUM")
        with self.assertRaisesRegex(RemediationIntakeError, "decision_does_not_select_unique_candidate"):
            self._evaluate(tuple(values))

    def test_action_target_must_be_inside_bounded_ae29_snapshot(self):
        values = list(_intake_inputs())
        body = {key: copy.deepcopy(value) for key, value in values[5].items()
                if key != "candidate_space_sha256"}
        for candidate in body["candidates"]:
            for action in candidate["actions"]:
                action["target_paths"] = ["outside.py"]
            digest = sha(canonical(candidate["actions"]))
            candidate["operations_sha256"] = digest
            candidate["composition_check"]["action_manifest_sha256"] = digest
        values[5] = seal_candidate_space(body)
        values[6] = evaluate_remediation_candidates(values[5], decision_rule="WEIGHTED_SUM")
        with self.assertRaisesRegex(RemediationIntakeError, "selected_candidate_target_outside_bounded_snapshot"):
            self._evaluate(tuple(values))

    def test_composition_receipt_is_not_misrepresented_as_independent_validation(self):
        result = self._evaluate()
        self.assertTrue(result["gates"]["composition_receipt_bound_and_reports_satisfied"])
        self.assertFalse(result["gates"]["composition_checker_independently_reexecuted"])
        self.assertEqual(
            result["controller_status"],
            "SELECTED_AWAITING_INDEPENDENT_COMPOSITION_VALIDATION_AND_HUMAN_APPROVAL",
        )

    def test_no_repair_or_repository_mutation_authority_is_granted(self):
        result = self._evaluate()
        self.assertFalse(result["authority"]["repair_authorized"])
        self.assertFalse(result["authority"]["repository_mutation_authorized"])
        self.assertFalse(result["authority"]["commit_or_merge_authorized"])
        self.assertFalse(result["authority"]["production_approval"])

    def test_intake_tampering_is_detected(self):
        values = _intake_inputs()
        result = self._evaluate(values)
        result["selected_candidate"]["target_paths"] = ["other.py"]
        source, graph, snapshot, handoff, audit, space, decision = values
        with self.assertRaisesRegex(RemediationIntakeError, "intake_digest_mismatch"):
            verify_deterministic_remediation_intake(
                source_manifest=source, graph_manifest=graph, snapshot=snapshot,
                handoff=handoff, ae29_audit_report=audit, candidate_space=space,
                decision=decision, intake=result, decision_rule="WEIGHTED_SUM",
            )

    def test_public_package_exports_controller_intake_contract(self):
        from audit_engine.semantic_audit import ae29
        self.assertEqual(ae29.REMEDIATION_INTAKE_SCHEMA, INTAKE_SCHEMA)
        self.assertIs(
            ae29.evaluate_deterministic_remediation_intake,
            evaluate_deterministic_remediation_intake,
        )
        self.assertIs(
            ae29.verify_deterministic_remediation_intake,
            verify_deterministic_remediation_intake,
        )


if __name__ == "__main__":
    unittest.main()
