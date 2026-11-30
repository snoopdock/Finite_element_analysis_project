from __future__ import annotations

import unittest
from types import SimpleNamespace

from audit_engine.semantic_audit.ae32c.investigator import (
    RepositoryInvestigator, InvestigationLimits, _BudgetStop, _EvidenceEntry, render_markdown_report,
)


class AE32CV2ProvenanceConsumerTests(unittest.TestCase):
    def _investigator(self, provenance):
        investigator = object.__new__(RepositoryInvestigator)
        investigator._source_provenance = dict(provenance)
        return investigator

    def test_v2_lineage_must_remain_constant_across_evidence_responses(self):
        provenance = {
            "source_manifest_sha256": "a" * 64,
            "graph_fingerprint": "b" * 64,
            "graph_projection_version": "ae32b/projection/v1",
            "graph_snapshot_v2_id": "c" * 64,
            "parent_graph_snapshot_id": "d" * 64,
            "projection_verification_id": "e" * 64,
        }
        investigator = self._investigator(provenance)
        investigator._check_provenance(SimpleNamespace(provenance=dict(provenance)))

        changed = dict(provenance)
        changed["projection_verification_id"] = "f" * 64
        with self.assertRaises(_BudgetStop):
            investigator._check_provenance(SimpleNamespace(provenance=changed))

    def test_unexpected_v2_lineage_is_rejected_for_v1_investigation(self):
        provenance = {
            "source_manifest_sha256": "a" * 64,
            "graph_fingerprint": "b" * 64,
            "graph_projection_version": "ae32b/projection/v1",
        }
        investigator = self._investigator(provenance)
        changed = dict(provenance)
        changed["graph_snapshot_v2_id"] = "c" * 64
        with self.assertRaises(_BudgetStop):
            investigator._check_provenance(SimpleNamespace(provenance=changed))
    def test_markdown_report_exposes_v2_snapshot_lineage(self):
        report = {
            "investigation_id": "test-investigation",
            "status": "complete",
            "stop_reason": "completed",
            "provider": {"name": "test", "model": "test-model"},
            "provenance": {
                "source_manifest_sha256": "a" * 64,
                "graph_fingerprint": "b" * 64,
                "graph_snapshot_v2_id": "c" * 64,
                "parent_graph_snapshot_id": "d" * 64,
                "projection_verification_id": "e" * 64,
            },
            "snapshot_check_status": "verified",
            "elapsed_seconds": 0.1,
            "problem_statement": "test",
        }
        rendered = render_markdown_report(report)
        self.assertIn("Graph snapshot v2 ID", rendered)
        self.assertIn("Parent graph snapshot ID", rendered)
        self.assertIn("Projection verification ID", rendered)
        self.assertIn("c" * 64, rendered)
        self.assertIn("e" * 64, rendered)

    def test_graph_neighbor_model_view_carries_v2_lineage(self):
        provenance = {
            "source_manifest_sha256": "a" * 64,
            "graph_fingerprint": "b" * 64,
            "graph_projection_version": "ae32b/projection/v1",
            "graph_snapshot_v2_id": "c" * 64,
            "parent_graph_snapshot_id": "d" * 64,
            "projection_verification_id": "e" * 64,
        }
        investigator = object.__new__(RepositoryInvestigator)
        investigator.limits = InvestigationLimits()
        entry = _EvidenceEntry(
            evidence_id="E0001", tool="graph_neighbors",
            arguments={"node": "evidence-observation:test", "direction": "outgoing"},
            status="ok", response_sha256="f" * 64, response_bytes=2,
            provenance=provenance,
            response={"schema_version": "test/v1", "tool": "graph_neighbors", "status": "ok", "result": {}},
            summary="graph query",
        )
        view = investigator._graph_neighbors_model_view(entry)
        self.assertIsNotNone(view)
        self.assertEqual(view["provenance"]["graph_snapshot_v2_id"], "c" * 64)
        self.assertEqual(view["provenance"]["projection_verification_id"], "e" * 64)
    def test_default_report_does_not_add_empty_v2_lineage(self):
        report = {
            "investigation_id": "test-investigation",
            "status": "complete",
            "stop_reason": "completed",
            "provider": {"name": "test", "model": "test-model"},
            "provenance": {
                "source_manifest_sha256": "a" * 64,
                "graph_fingerprint": "b" * 64,
            },
            "snapshot_check_status": "verified",
            "elapsed_seconds": 0.1,
            "problem_statement": "test",
        }
        rendered = render_markdown_report(report)
        self.assertNotIn("Graph snapshot v2 ID", rendered)
        self.assertNotIn("Projection verification ID", rendered)


if __name__ == "__main__":
    unittest.main()
