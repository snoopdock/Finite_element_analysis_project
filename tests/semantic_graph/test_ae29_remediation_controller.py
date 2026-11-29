from __future__ import annotations

import base64
import copy
import hashlib
import unittest

from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29.remediation_decision import (
    evaluate_remediation_candidates,
    seal_candidate_space,
)
from audit_engine.semantic_audit.ae29.remediation_compiler import (
    BYTE_REPLACE_OPERATOR,
    RemediationCompilationError,
    compile_deterministic_repair,
    execute_action_composition,
    verify_action_composition,
    verify_deterministic_repair_proposal,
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
            before = snapshot.files["src/a.py"]
            after = b"async def call():\\n    return transport()\\n"
            action["operator_id"] = BYTE_REPLACE_OPERATOR
            action["target_paths"] = ["src/a.py"]
            action["parameters"] = {
                "offset": 0,
                "expected_old_b64": base64.b64encode(b"def").decode("ascii"),
                "replacement_b64": base64.b64encode(b"async def").decode("ascii"),
                "expected_before_sha256": hashlib.sha256(before).hexdigest(),
                "expected_after_sha256": hashlib.sha256(after).hexdigest(),
            }
            action["preconditions"] = [{
                "kind": "file_digest_matches", "path": "src/a.py",
                "sha256": hashlib.sha256(before).hexdigest(),
            }]
            action["expected_postconditions"] = [{
                "kind": "file_digest_matches", "path": "src/a.py",
                "sha256": hashlib.sha256(after).hexdigest(),
            }]
        digest = sha(canonical(candidate["actions"]))
        candidate["operations_sha256"] = digest
        candidate["composition_check"]["action_manifest_sha256"] = digest
    body["generation"]["domain"]["operator_ids"] = [BYTE_REPLACE_OPERATOR]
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
        with self.assertRaisesRegex(RemediationIntakeError, "candidate_target_outside_bounded_snapshot"):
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



class DeterministicRepairCompilerTests(unittest.TestCase):
    def _values(self):
        return _intake_inputs()

    def _compile(self, values=None):
        source, graph, snapshot, handoff, audit, space, decision = values or self._values()
        intake = evaluate_deterministic_remediation_intake(
            source_manifest=source, graph_manifest=graph, snapshot=snapshot,
            handoff=handoff, ae29_audit_report=audit, candidate_space=space,
            decision=decision, decision_rule="WEIGHTED_SUM",
        )
        result = compile_deterministic_repair(
            source_manifest=source, graph_manifest=graph, snapshot=snapshot,
            handoff=handoff, ae29_audit_report=audit, candidate_space=space,
            decision=decision, intake=intake, decision_rule="WEIGHTED_SUM",
        )
        return values or (source, graph, snapshot, handoff, audit, space, decision), intake, result

    def test_independent_composition_checker_executes_action_and_postcondition(self):
        values, intake, result = self._compile()
        source, graph, snapshot, handoff, audit, space, decision = values
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        receipt = result["composition_receipt"]
        verified = verify_action_composition(
            snapshot, candidate["actions"], receipt,
            action_manifest_sha256=candidate["operations_sha256"],
        )
        self.assertTrue(verified["valid"])
        self.assertEqual(result["after_snapshot"].files["src/a.py"],
                         b"async def call():\\n    return transport()\\n")

    def test_composition_checker_rejects_manifest_digest_mismatch(self):
        _, _, snapshot, _, _, space, decision = self._values()
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        with self.assertRaisesRegex(RemediationCompilationError, "action_manifest_digest_mismatch"):
            execute_action_composition(snapshot, candidate["actions"], action_manifest_sha256="0" * 64)

    def test_composition_checker_rejects_unregistered_operator(self):
        _, _, snapshot, _, _, space, decision = self._values()
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        action = copy.deepcopy(candidate["actions"][0])
        action["operator_id"] = "unregistered-operator/v1"
        with self.assertRaisesRegex(RemediationCompilationError, "unsupported_action_operator"):
            execute_action_composition(snapshot, [action],
                                       action_manifest_sha256=sha(canonical([action])))

    def test_composition_checker_rejects_wrong_before_digest(self):
        _, _, snapshot, _, _, space, decision = self._values()
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        action = copy.deepcopy(candidate["actions"][0])
        action["parameters"]["expected_before_sha256"] = "0" * 64
        with self.assertRaisesRegex(RemediationCompilationError, "action_before_digest_mismatch"):
            execute_action_composition(snapshot, [action],
                                       action_manifest_sha256=sha(canonical([action])))

    def test_composition_checker_rejects_wrong_after_digest(self):
        _, _, snapshot, _, _, space, decision = self._values()
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        action = copy.deepcopy(candidate["actions"][0])
        action["parameters"]["expected_after_sha256"] = "0" * 64
        with self.assertRaisesRegex(RemediationCompilationError, "action_after_digest_mismatch"):
            execute_action_composition(snapshot, [action],
                                       action_manifest_sha256=sha(canonical([action])))

    def test_composition_executes_ordered_actions_against_intermediate_state(self):
        _, _, snapshot, _, _, space, decision = self._values()
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        first = copy.deepcopy(candidate["actions"][0])
        intermediate = b"async def call():\\n    return transport()\\n"
        final = b"async def call():\\n    return await transport()\\n"
        second = copy.deepcopy(first)
        second["action_id"] = "action-second"
        second["parameters"] = {
            "offset": intermediate.index(b"return transport"),
            "expected_old_b64": base64.b64encode(b"return transport()").decode("ascii"),
            "replacement_b64": base64.b64encode(b"return await transport()").decode("ascii"),
            "expected_before_sha256": hashlib.sha256(intermediate).hexdigest(),
            "expected_after_sha256": hashlib.sha256(final).hexdigest(),
        }
        second["preconditions"] = [{
            "kind": "file_digest_matches", "path": "src/a.py",
            "sha256": hashlib.sha256(intermediate).hexdigest(),
        }]
        second["expected_postconditions"] = [{
            "kind": "file_digest_matches", "path": "src/a.py",
            "sha256": hashlib.sha256(final).hexdigest(),
        }]
        actions = [first, second]
        digest = sha(canonical(actions))
        after, receipt = execute_action_composition(
            snapshot, actions, action_manifest_sha256=digest
        )
        self.assertEqual(after.files["src/a.py"], final)
        self.assertEqual(receipt["action_count"], 2)

    def test_tampered_composition_receipt_is_rejected(self):
        _, _, snapshot, _, _, space, decision = self._values()
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        _, receipt = execute_action_composition(
            snapshot, candidate["actions"],
            action_manifest_sha256=candidate["operations_sha256"],
        )
        receipt["output_snapshot_sha256"] = "0" * 64
        with self.assertRaisesRegex(RemediationCompilationError, "composition_receipt_replay_mismatch"):
            verify_action_composition(snapshot, candidate["actions"], receipt,
                                      action_manifest_sha256=candidate["operations_sha256"])

    def test_compiler_emits_distinct_deterministic_repair_schema_without_mutation(self):
        values, intake, result = self._compile()
        repair = result["repair_proposal"]
        self.assertEqual(repair["schema_version"], "ae29/deterministic-repair-proposal/v1")
        self.assertNotIn("neural_handoff_sha256", repair)
        self.assertEqual(repair["status"], "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY")
        self.assertEqual(repair["operations"][0]["op"], "write_file")
        self.assertNotEqual(result["after_snapshot"].snapshot_sha256,
                            values[2].snapshot_sha256)
        self.assertEqual(values[2].files["src/a.py"], b"def call():\\n    return transport()\\n")

    def test_repair_proposal_replays_from_primary_inputs(self):
        values, intake, result = self._compile()
        source, graph, snapshot, handoff, audit, space, decision = values
        verified = verify_deterministic_repair_proposal(
            source_manifest=source, graph_manifest=graph, snapshot=snapshot,
            handoff=handoff, ae29_audit_report=audit, candidate_space=space,
            decision=decision, intake=intake, repair_proposal=result["repair_proposal"],
            decision_rule="WEIGHTED_SUM",
        )
        self.assertTrue(verified["valid"])
        self.assertFalse(verified["repair_authorized"])

    def test_repair_proposal_tampering_is_rejected(self):
        values, intake, result = self._compile()
        source, graph, snapshot, handoff, audit, space, decision = values
        repair = copy.deepcopy(result["repair_proposal"])
        repair["operations"][0]["content_b64"] = base64.b64encode(b"malicious").decode("ascii")
        with self.assertRaisesRegex(RemediationCompilationError, "repair_proposal_digest_mismatch"):
            verify_deterministic_repair_proposal(
                source_manifest=source, graph_manifest=graph, snapshot=snapshot,
                handoff=handoff, ae29_audit_report=audit, candidate_space=space,
                decision=decision, intake=intake, repair_proposal=repair,
                decision_rule="WEIGHTED_SUM",
            )

    def test_repair_proposal_never_grants_authority_or_claims_human_approval(self):
        _, _, result = self._compile()
        repair = result["repair_proposal"]
        self.assertEqual(repair["approval"]["status"], "NOT_CONFIGURED")
        self.assertFalse(repair["authority"]["repair_authorized"])
        self.assertFalse(repair["authority"]["repository_mutation_authorized"])
        self.assertFalse(repair["authority"]["commit_or_merge_authorized"])
        self.assertFalse(repair["authority"]["production_approval"])

    def test_protected_paths_are_rejected_even_if_candidate_manifest_is_sealed(self):
        _, _, snapshot, _, _, space, decision = self._values()
        candidate = next(x for x in space["candidates"]
                         if x["candidate_id"] == decision["selected_candidate_id"])
        action = copy.deepcopy(candidate["actions"][0])
        action["target_paths"] = [".github/workflows/test.yml"]
        with self.assertRaisesRegex(RemediationCompilationError, "protected_path_rejected"):
            execute_action_composition(snapshot, [action],
                                       action_manifest_sha256=sha(canonical([action])))


if __name__ == "__main__":
    unittest.main()
