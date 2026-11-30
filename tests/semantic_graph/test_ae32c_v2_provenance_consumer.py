from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path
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
    def test_snapshot_verification_detects_v2_manifest_mutation(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "src.py"
            source.write_text("value = 1\n", encoding="utf-8")
            digest = hashlib.sha256(source.read_bytes()).hexdigest()
            rows = {"src.py": {"size": source.stat().st_size, "sha256": digest}}
            v2_manifest = {
                "graph_snapshot_id": "c" * 64,
                "manifest_sha256": "d" * 64,
                "parent": {"graph_snapshot_id": "e" * 64},
            }
            verification = {"verification_id": "f" * 64}
            tools = SimpleNamespace(
                root=root, manifest_rows=rows, file_hashes={"src.py": digest},
                manifest_sha256="a" * 64, graph_fingerprint=None, graph=None,
                graph_snapshot_v2_manifest=v2_manifest,
                projection_verification=verification,
            )
            investigator = object.__new__(RepositoryInvestigator)
            investigator.evidence_tools = tools
            investigator.limits = InvestigationLimits()
            investigator._expected_manifest_sha256 = "a" * 64
            investigator._expected_graph_fingerprint = None
            investigator._expected_graph_snapshot_v2_id = "c" * 64
            investigator._expected_graph_snapshot_v2_manifest_sha256 = "d" * 64
            investigator._expected_parent_graph_snapshot_id = "e" * 64
            investigator._expected_projection_verification_id = "f" * 64
            investigator._expected_manifest_rows = rows
            investigator._expected_file_hashes = {"src.py": digest}
            investigator._snapshot_check_status = "not_checked"
            self.assertEqual(investigator._verify_snapshot(), (True, "ok"))
            v2_manifest["graph_snapshot_id"] = "0" * 64
            self.assertEqual(investigator._verify_snapshot(), (False, "graph_snapshot_v2_changed"))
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
