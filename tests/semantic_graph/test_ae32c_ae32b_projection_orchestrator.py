from __future__ import annotations

import copy
import unittest

import test_m7542_projection_input as projection_fixture
from audit_engine.semantic_audit.ae32b.evidence_tools import RepositoryEvidenceTools
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    AE32BProjectionOrchestrationError,
    install_prepared_ae32b_projection,
    prepare_ae32b_projection,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation, ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    build_rule_derived_coverage_manifest,
)


class AE32BProjectionOrchestratorTests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()

    def tearDown(self):
        self.fixture.tearDown()

    def _tools(self, deferred=True):
        return RepositoryEvidenceTools(
            self.fixture.root,
            source_revision=self.fixture.source["source"]["commit_oid"],
            graph_backend="reference",
            source_provider=self.fixture.reader,
            defer_graph_service=deferred,
        )

    def _prepare(self, tools):
        return prepare_ae32b_projection(
            tools,
            source_manifest=self.fixture.source,
            source_reader=self.fixture.reader,
            claim=self.fixture.claim,
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
            python_runtime="3.11.test",
        )

    def _coverage(self, preparation):
        assessments = {
            obligation_id: CoverageObligation(
                obligation_id, ObligationDisposition.UNKNOWN,
                limitation="structural observation is not semantic acceptance",
            )
            for obligation_id in preparation.plan.expected_obligation_ids
        }
        return build_rule_derived_coverage_manifest(
            self.fixture.claim, preparation.plan, assessments=assessments,
        )

    def test_two_phase_orchestration_installs_verified_graph_and_dossier(self):
        tools = self._tools()
        try:
            source_before = copy.deepcopy(self.fixture.source)
            graph_before = copy.deepcopy(tools.graph.to_dict())
            preparation = self._prepare(tools)
            coverage = self._coverage(preparation)
            installation = install_prepared_ae32b_projection(
                preparation, coverage_manifest=coverage, scope_exclusions={},
            )
            self.assertIsNotNone(tools.graph_service)
            self.assertEqual(
                tools.graph_snapshot_v2_manifest["graph_snapshot_id"],
                installation.v2_manifest["graph_snapshot_id"],
            )
            self.assertEqual(
                installation.dossier["v2_graph_snapshot_id"],
                installation.v2_manifest["graph_snapshot_id"],
            )
            self.assertEqual(
                installation.dossier["final_graph_fingerprint"],
                tools.graph_fingerprint,
            )
            self.assertEqual(self.fixture.source, source_before)
            self.assertTrue(all(
                row["id"] in {node.node_id for node in tools.graph.nodes}
                for row in graph_before["nodes"]
            ))
            self.assertTrue(any(
                node.entity_type == "EvidenceObservation" for node in tools.graph.nodes
            ))
            self.assertEqual(
                installation.dossier["dossier_sha256"],
                canonical_digest({
                    key: value for key, value in installation.dossier.items()
                    if key != "dossier_sha256"
                }),
            )
        finally:
            tools.close()

    def test_installation_dossier_is_deterministic_across_replays(self):
        dossiers = []
        for _ in range(2):
            tools = self._tools()
            try:
                preparation = self._prepare(tools)
                coverage = self._coverage(preparation)
                installation = install_prepared_ae32b_projection(
                    preparation, coverage_manifest=coverage, scope_exclusions={},
                )
                dossiers.append(dict(installation.dossier))
            finally:
                tools.close()
        self.assertEqual(dossiers[0], dossiers[1])
    def test_orchestration_rejects_non_deferred_tools(self):
        tools = self._tools(deferred=False)
        try:
            with self.assertRaises(AE32BProjectionOrchestrationError):
                self._prepare(tools)
        finally:
            tools.close()

    def test_invalid_coverage_fails_without_partial_installation(self):
        tools = self._tools()
        try:
            preparation = self._prepare(tools)
            with self.assertRaises(AE32BProjectionOrchestrationError):
                install_prepared_ae32b_projection(
                    preparation, coverage_manifest=None, scope_exclusions={},
                )
            self.assertIsNone(tools.graph_service)
            self.assertIsNone(tools.graph_fingerprint)
            self.assertIsNone(tools.graph_snapshot_v2_manifest)
        finally:
            tools.close()

    def test_base_graph_object_replacement_after_preparation_is_rejected(self):
        tools = self._tools()
        try:
            preparation = self._prepare(tools)
            tools.graph = copy.deepcopy(tools.graph)
            coverage = self._coverage(preparation)
            with self.assertRaises(AE32BProjectionOrchestrationError):
                install_prepared_ae32b_projection(
                    preparation, coverage_manifest=coverage, scope_exclusions={},
                )
            self.assertIsNone(tools.graph_service)
            self.assertIsNone(tools.graph_fingerprint)
        finally:
            tools.close()

    def test_scope_exclusions_require_explicit_nonempty_reasons(self):
        tools = self._tools()
        try:
            preparation = self._prepare(tools)
            coverage = self._coverage(preparation)
            with self.assertRaises(AE32BProjectionOrchestrationError):
                install_prepared_ae32b_projection(
                    preparation, coverage_manifest=coverage,
                    scope_exclusions={"src/graph.py": ""},
                )
            self.assertIsNone(tools.graph_service)
        finally:
            tools.close()


if __name__ == "__main__":
    unittest.main()
