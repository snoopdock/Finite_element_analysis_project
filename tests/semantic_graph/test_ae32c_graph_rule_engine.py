from __future__ import annotations

import copy
import dataclasses
import unittest

import test_m7542_projection_input as projection_fixture
from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    install_prepared_ae32b_projection, prepare_ae32b_projection,
)
from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonicalize_graph
from audit_engine.semantic_audit.ae32c.graph_rule_engine import (
    GRAPH_RULE_REGISTRY, GraphRuleEvaluationError, _match_positive_patterns,
    _validate_rule, evaluate_graph_rule, get_graph_rule_definition,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation, ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    build_rule_derived_coverage_manifest,
)


class GraphRuleEngineTests(unittest.TestCase):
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

    def test_positive_graph_pattern_returns_source_bound_match(self):
        before = copy.deepcopy(canonicalize_graph(self.tools.graph))
        result = evaluate_graph_rule(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools,
            installation=self.installation,
        )
        self.assertIn(result["status"], {
            "MATCHES_FOUND_WITHIN_DECLARED_SCOPE",
            "MATCHES_FOUND_WITH_INCOMPLETE_COVERAGE",
        })
        self.assertGreaterEqual(len(result["matches"]), 1)
        match = result["matches"][0]
        self.assertEqual(
            match["bindings"].keys(),
            {"observation", "occurrence", "source_file"},
        )
        self.assertTrue(match["node_ids"])
        self.assertTrue(match["edge_ids"])
        self.assertTrue(match["subgraph_sha256"])
        self.assertTrue(any(
            row["path"] == self.fixture.source["source_inventory"]["entries"][-1]["path"]
            for row in match["source_references"]
        ))
        self.assertFalse(result["negative_inference_permitted"])
        self.assertEqual(result["semantic_acceptance_count"], 0)
        self.assertEqual(result["findings_created"], 0)
        self.assertEqual(result["obligations_satisfied"], 0)
        self.assertEqual(canonicalize_graph(self.tools.graph), before)

    def test_result_is_byte_deterministic_under_node_and_edge_order_permutation(self):
        first = evaluate_graph_rule(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        self.tools.graph.nodes.reverse()
        self.tools.graph.edges.reverse()
        second = evaluate_graph_rule(
            rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
            tools=self.tools, installation=self.installation,
        )
        self.assertEqual(first, second)

    def test_missing_attribute_is_reported_as_unbound(self):
        rule = get_graph_rule_definition("AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE")
        records = {
            "nodes": [
                {"id": "obs:1", "type": "EvidenceObservation", "attributes": {}},
                {"id": "occ:1", "type": "SourceOccurrence", "attributes": {}},
                {"id": "file:src/a.py", "type": "PythonSourceFile", "attributes": {"sha256": "a" * 64}},
            ],
            "edges": [
                {"source": "obs:1", "target": "occ:1", "relation": "HAS_SOURCE_OCCURRENCE", "attributes": {}},
                {"source": "occ:1", "target": "file:src/a.py", "relation": "LOCATED_AT", "attributes": {}},
            ],
        }
        matches, unbound = _match_positive_patterns(records, rule)
        self.assertEqual(matches, [])
        self.assertTrue(any(
            row["node_id"] == "obs:1"
            and row["attribute"] == "evidence_kind"
            and row["state"] == "UNBOUND"
            for row in unbound
        ))

    def test_negative_or_unsupported_query_semantics_are_rejected(self):
        rule = get_graph_rule_definition("AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE")
        negative = dataclasses.replace(rule, claim_polarity="negative")
        with self.assertRaisesRegex(GraphRuleEvaluationError, "UNSUPPORTED_QUERY_SEMANTICS"):
            _validate_rule(negative)
        negation = dataclasses.replace(
            rule,
            query={**dict(rule.query), "negation": [{"relation": "IMPORTS"}]},
        )
        with self.assertRaisesRegex(GraphRuleEvaluationError, "UNSUPPORTED_QUERY_SEMANTICS"):
            _validate_rule(negation)

    def test_no_match_is_not_reported_as_rule_satisfaction(self):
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
        result = evaluate_graph_rule(
            rule_id=no_match_rule.rule_id,
            tools=self.tools,
            installation=self.installation,
            registry=(no_match_rule,),
        )
        self.assertEqual(result["matches"], [])
        self.assertIn(result["status"], {"NO_MATCH_WITHIN_DECLARED_SCOPE", "INCOMPLETE_NO_MATCH"})
        self.assertFalse(result["negative_inference_permitted"])
        self.assertEqual(result["obligations_satisfied"], 0)
        self.assertEqual(result["findings_created"], 0)

    def test_installed_graph_identity_mismatch_is_rejected(self):
        original = self.tools.graph_fingerprint
        try:
            self.tools.graph_fingerprint = "0" * 64
            with self.assertRaisesRegex(GraphRuleEvaluationError, "installed_graph_identity_mismatch"):
                evaluate_graph_rule(
                    rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
                    tools=self.tools,
                    installation=self.installation,
                )
        finally:
            self.tools.graph_fingerprint = original


if __name__ == "__main__":
    unittest.main()
