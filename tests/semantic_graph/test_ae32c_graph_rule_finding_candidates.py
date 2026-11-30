from __future__ import annotations

import copy
import dataclasses
import unittest

import test_m7542_projection_input as projection_fixture
from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    install_prepared_ae32b_projection, prepare_ae32b_projection,
)
from audit_engine.semantic_audit.ae32c.graph_rule_engine import get_graph_rule_definition
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    GraphRuleCandidateError, _verify_evaluation_receipt,
    build_graph_rule_finding_candidates,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation, ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    build_rule_derived_coverage_manifest,
)


class GraphRuleFindingCandidateTests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()
        self.tools = RepositoryEvidenceTools(
            self.fixture.root,
            source_revision=self.fixture.source["source"]["commit_oid"],
            graph_backend="reference",
            source_provider=self.fixture.reader,
            defer_graph_service=True,
        )
        preparation = prepare_ae32b_projection(
            self.tools,
            source_manifest=self.fixture.source,
            source_reader=self.fixture.reader,
            claim=self.fixture.claim,
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
            python_runtime="3.11.test",
        )
        assessments = {
            obligation_id: CoverageObligation(
                obligation_id, ObligationDisposition.UNKNOWN,
                limitation="structural observation is not semantic acceptance",
            )
            for obligation_id in preparation.plan.expected_obligation_ids
        }
        coverage = build_rule_derived_coverage_manifest(
            self.fixture.claim, preparation.plan, assessments=assessments,
        )
        self.installation = install_prepared_ae32b_projection(
            preparation, coverage_manifest=coverage, scope_exclusions={},
        )

    def tearDown(self):
        self.tools.close()
        self.fixture.tearDown()

    def test_positive_match_becomes_non_authoritative_candidate(self):
        graph_before = copy.deepcopy(self.tools.graph.to_dict())
        manifest_before = copy.deepcopy(self.tools.graph_snapshot_v2_manifest)
        ledger_before = copy.deepcopy(self.tools.graph_snapshot_v2_manifest["finding_ledger"])
        result = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        self.assertEqual(result.status, "CANDIDATES_CREATED")
        self.assertEqual(len(result.candidates), 1)
        candidate = result.candidates[0]
        self.assertTrue(candidate["candidate_id"])
        self.assertTrue(candidate["match_id"])
        self.assertTrue(candidate["matched_subgraph_sha256"])
        self.assertTrue(candidate["source_references"])
        self.assertFalse(candidate["finding_created"])
        self.assertFalse(candidate["finding_ledger_mutated"])
        self.assertFalse(candidate["semantic_acceptance"])
        self.assertFalse(candidate["obligation_satisfied"])
        self.assertFalse(candidate["repair_authorized"])
        self.assertNotIn("finding_id", candidate)
        self.assertEqual(self.tools.graph.to_dict(), graph_before)
        self.assertEqual(self.tools.graph_snapshot_v2_manifest, manifest_before)
        self.assertEqual(self.tools.graph_snapshot_v2_manifest["finding_ledger"], ledger_before)

    def test_candidate_set_is_deterministic(self):
        first = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        second = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        self.assertEqual(first.candidates, second.candidates)
        self.assertEqual(first.candidate_set_sha256, second.candidate_set_sha256)

    def test_no_match_produces_no_candidate_and_no_satisfaction(self):
        rule = get_graph_rule_definition("AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE")
        no_match_rule = dataclasses.replace(
            rule,
            query={
                "node_patterns": [
                    {
                        "variable": "observation",
                        "entity_type": "EvidenceObservation",
                        "attributes": {"evidence_kind": "not-a-real-kind"},
                    },
                    *list(rule.query["node_patterns"])[1:],
                ],
                "edge_patterns": list(rule.query["edge_patterns"]),
            },
        )
        result = build_graph_rule_finding_candidates(
            rule_id=no_match_rule.rule_id,
            tools=self.tools, installation=self.installation,
            registry=(no_match_rule,),
        )
        self.assertEqual(result.candidates, ())
        self.assertIn(result.status, {
            "NO_CANDIDATES_WITHIN_DECLARED_SCOPE",
            "INCOMPLETE_NO_CANDIDATES",
        })
        self.assertEqual(result.evaluation["findings_created"], 0)
        self.assertEqual(result.evaluation["obligations_satisfied"], 0)

    def test_forged_evaluation_receipt_is_rejected(self):
        result = build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        forged = dict(result.evaluation)
        forged["status"] = "RULE_SATISFIED"
        with self.assertRaisesRegex(GraphRuleCandidateError, "evaluation_digest_mismatch"):
            _verify_evaluation_receipt(forged)

    def test_candidate_set_does_not_change_finding_ledger_identity(self):
        ledger_before = copy.deepcopy(self.tools.graph_snapshot_v2_manifest["finding_ledger"])
        build_graph_rule_finding_candidates(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        self.assertEqual(self.tools.graph_snapshot_v2_manifest["finding_ledger"], ledger_before)
        self.assertEqual(
            self.tools.graph_snapshot_v2_manifest["finding_ledger"]["ledger_sha256"],
            ledger_before["ledger_sha256"],
        )


if __name__ == "__main__":
    unittest.main()
