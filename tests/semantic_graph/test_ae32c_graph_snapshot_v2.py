from __future__ import annotations

import copy
import unittest

import test_m7542_projection_input as projection_fixture
from tools.ae32c_graph_snapshot import build_graph_snapshot
from audit_engine.semantic_audit.ae32c.projection_input import build_projection_input_envelope
from audit_engine.semantic_audit.ae32c.typed_observation_projection import project_typed_observations
from audit_engine.semantic_audit.ae32c.graph_snapshot_v2 import (
    GraphSnapshotV2Error, build_graph_snapshot_v2,
)
from audit_engine.semantic_audit.ae32c.graph_snapshot_v2_verifier import (
    GraphSnapshotV2VerificationError, verify_graph_snapshot_v2,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    derive_rule_coverage_plan, build_rule_derived_coverage_manifest,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation, ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.typed_evidence import derive_typed_evidence_observations


class GraphSnapshotV2Tests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()

    def tearDown(self):
        self.fixture.tearDown()

    def _case(self, findings=None):
        findings = list(findings or [])
        source = self.fixture.source
        graph = copy.deepcopy(self.fixture.graph)
        entry = source["source_inventory"]["entries"][0]
        evidence_report = {
            "audit": {"status": "complete", "scope_policy": {"extensions": [".py"]}},
            "source_manifest": [{
                "path": entry["path"], "status": "included",
                "sha256": entry["content_sha256"], "size": len(self.fixture.source_bytes),
            }],
            "python_parse_issues": [], "scope_issues": [],
            "python_source_root_issues": [], "workflow_issues": [],
            "findings": findings,
        }
        base_manifest = build_graph_snapshot(
            source_manifest=source, graph=graph, evidence_report=evidence_report,
            represented_paths={"src/graph.py"},
            file_hashes={"src/graph.py": entry["content_sha256"]},
            python_runtime="3.11.test", lfs_attestation=self.fixture.lfs,
        )
        plan = derive_rule_coverage_plan(
            self.fixture.claim, source_snapshot_id=source["source_snapshot_id"],
            graph_snapshot_id=base_manifest["graph_snapshot_id"],
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
        )
        coverage = build_rule_derived_coverage_manifest(
            self.fixture.claim, plan,
            assessments={
                oid: CoverageObligation(
                    oid, ObligationDisposition.UNKNOWN,
                    limitation="structural observation is not semantic acceptance",
                )
                for oid in plan.expected_obligation_ids
            },
        )
        bundle = derive_typed_evidence_observations(
            plan=plan, inventory=self.fixture.inventory,
            execution_report=self.fixture.execution, source_reader=self.fixture.reader,
        )
        args = {
            "base_graph": graph, "base_graph_manifest": base_manifest,
            "source_manifest": source, "claim": self.fixture.claim, "plan": plan,
            "coverage_manifest": coverage, "inventory": self.fixture.inventory,
            "execution_report": self.fixture.execution,
            "typed_observation_bundle": bundle, "source_reader": self.fixture.reader,
        }
        envelope = build_projection_input_envelope(**args)
        projection = project_typed_observations(envelope=envelope, **args)
        return evidence_report, args, envelope, projection

    def _build(self, evidence_report, args, envelope, projection):
        return build_graph_snapshot_v2(
            envelope=envelope, base_graph=args["base_graph"],
            base_graph_manifest=args["base_graph_manifest"],
            projected_graph=projection.graph,
            projection_manifest=projection.manifest,
            source_manifest=args["source_manifest"], claim=args["claim"],
            plan=args["plan"], coverage_manifest=args["coverage_manifest"],
            inventory=args["inventory"], execution_report=args["execution_report"],
            typed_observation_bundle=args["typed_observation_bundle"],
            source_reader=args["source_reader"], evidence_report=evidence_report,
        )

    def _verify(self, manifest, evidence_report, args, envelope, projection):
        return verify_graph_snapshot_v2(
            manifest=manifest, envelope=envelope,
            base_graph=args["base_graph"],
            base_graph_manifest=args["base_graph_manifest"],
            projected_graph=projection.graph,
            projection_manifest=projection.manifest,
            source_manifest=args["source_manifest"], claim=args["claim"],
            plan=args["plan"], coverage_manifest=args["coverage_manifest"],
            inventory=args["inventory"], execution_report=args["execution_report"],
            typed_observation_bundle=args["typed_observation_bundle"],
            source_reader=args["source_reader"], evidence_report=evidence_report,
        )

    def test_v2_child_snapshot_builds_and_independently_verifies(self):
        evidence, args, envelope, projection = self._case()
        parent_before = copy.deepcopy(args["base_graph_manifest"])
        child = self._build(evidence, args, envelope, projection)
        verified = self._verify(child, evidence, args, envelope, projection)
        self.assertNotEqual(child["graph_snapshot_id"], args["base_graph_manifest"]["graph_snapshot_id"])
        self.assertEqual(child["parent"]["graph_snapshot_id"], args["base_graph_manifest"]["graph_snapshot_id"])
        self.assertEqual(child["coverage"], args["base_graph_manifest"]["coverage"])
        self.assertEqual(child["lfs_attestation"], args["base_graph_manifest"]["lfs_attestation"])
        self.assertTrue(verified.manifest["coverage_sha256_preserved"])
        self.assertTrue(verified.manifest["lfs_attestation_preserved"])
        self.assertFalse(verified.manifest["semantic_acceptance_established"])
        self.assertEqual(args["base_graph_manifest"], parent_before)

    def test_v2_builder_and_verifier_are_deterministic(self):
        evidence, args, envelope, projection = self._case()
        first = self._build(evidence, args, envelope, projection)
        second = self._build(evidence, args, envelope, projection)
        self.assertEqual(first, second)
        self.assertEqual(
            self._verify(first, evidence, args, envelope, projection).manifest,
            self._verify(second, evidence, args, envelope, projection).manifest,
        )

    def test_nonempty_parent_findings_are_rebound_without_content_drift(self):
        finding = {
            "id": "AE32A-GRAPH-SERVICE-UNUSED",
            "severity": "MEDIUM",
            "title": "Graph service usage requires review",
            "statement": "A graph-library import was observed.",
            "limitation": "An import does not establish operational use.",
            "evidence": [],
        }
        evidence, args, envelope, projection = self._case([finding])
        child = self._build(evidence, args, envelope, projection)
        self.assertEqual(child["finding_ledger"]["finding_count"], 1)
        self.assertEqual(child["finding_ledger"]["findings"][0]["claim_status"], "ABSTAIN")
        self.assertNotEqual(
            child["finding_ledger"]["findings"][0]["finding_id"],
            args["base_graph_manifest"]["finding_ledger"]["findings"][0]["finding_id"],
        )
        self.assertEqual(
            child["finding_ledger_rebinding"]["parent_finding_ledger_sha256"],
            args["base_graph_manifest"]["finding_ledger_sha256"],
        )
        self._verify(child, evidence, args, envelope, projection)

    def test_forged_v2_identity_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["identity"]["graph_content_sha256"] = "f" * 64
        forged["manifest_sha256"] = "0" * 64
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)

    def test_coverage_denominator_change_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["coverage"]["source_unit_count"] += 1
        forged["coverage_sha256"] = "f" * 64
        forged["manifest_sha256"] = "0" * 64
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)

    def test_child_finding_ledger_tampering_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["finding_ledger"]["finding_count"] += 1
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)

    def test_parent_lineage_tampering_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["parent"]["graph_snapshot_id"] = "f" * 64
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)

    def test_builder_rejects_changed_source_coverage_denominator(self):
        evidence, args, envelope, projection = self._case()
        changed_parent = copy.deepcopy(args["base_graph_manifest"])
        changed_parent["coverage"]["source_unit_count"] += 1
        with self.assertRaises(GraphSnapshotV2Error):
            build_graph_snapshot_v2(
                envelope=envelope, base_graph=args["base_graph"],
                base_graph_manifest=changed_parent,
                projected_graph=projection.graph,
                projection_manifest=projection.manifest,
                source_manifest=args["source_manifest"], claim=args["claim"],
                plan=args["plan"], coverage_manifest=args["coverage_manifest"],
                inventory=args["inventory"], execution_report=args["execution_report"],
                typed_observation_bundle=args["typed_observation_bundle"],
                source_reader=args["source_reader"], evidence_report=evidence,
            )
    def test_lfs_attestation_tampering_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["lfs_attestation"]["status"] = "VERIFIED_LOCAL_PAYLOADS"
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)

    def test_v2_builder_does_not_mutate_inputs(self):
        evidence, args, envelope, projection = self._case()
        mutable = {
            "base_graph": args["base_graph"],
            "base_graph_manifest": args["base_graph_manifest"],
            "source_manifest": args["source_manifest"],
            "inventory": args["inventory"],
            "execution_report": args["execution_report"],
            "typed_observation_bundle": args["typed_observation_bundle"],
            "evidence_report": evidence,
            "projected_graph": projection.graph.to_dict(),
        }
        before = copy.deepcopy(mutable)
        self._build(evidence, args, envelope, projection)
        after = {
            "base_graph": args["base_graph"],
            "base_graph_manifest": args["base_graph_manifest"],
            "source_manifest": args["source_manifest"],
            "inventory": args["inventory"],
            "execution_report": args["execution_report"],
            "typed_observation_bundle": args["typed_observation_bundle"],
            "evidence_report": evidence,
            "projected_graph": projection.graph.to_dict(),
        }
        self.assertEqual(after, before)

    def test_v2_verifier_failure_preserves_inputs(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        before = copy.deepcopy({
            "base_graph": args["base_graph"],
            "base_graph_manifest": args["base_graph_manifest"],
            "source_manifest": args["source_manifest"],
            "inventory": args["inventory"],
            "execution_report": args["execution_report"],
            "typed_observation_bundle": args["typed_observation_bundle"],
            "evidence_report": evidence,
        })
        forged = copy.deepcopy(child)
        forged["finding_ledger_rebinding"]["reason"] = "forged"
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)
        after = {
            "base_graph": args["base_graph"],
            "base_graph_manifest": args["base_graph_manifest"],
            "source_manifest": args["source_manifest"],
            "inventory": args["inventory"],
            "execution_report": args["execution_report"],
            "typed_observation_bundle": args["typed_observation_bundle"],
            "evidence_report": evidence,
        }
        self.assertEqual(after, before)
    def test_evidence_finding_set_drift_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        changed_evidence = copy.deepcopy(evidence)
        changed_evidence["findings"].append({
            "id": "AE32A-GRAPH-SERVICE-UNUSED",
            "severity": "LOW", "title": "Injected finding",
            "statement": "A finding was injected after the parent snapshot.",
            "limitation": "Test-only adversarial record.", "evidence": [],
        })
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(child, changed_evidence, args, envelope, projection)

    def test_projection_verification_receipt_tampering_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["projection_verification"]["verification_id"] = "0" * 64
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)

    def test_recomputed_forged_parent_identity_is_rejected(self):
        from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["identity"]["parent_graph_snapshot_id"] = "f" * 64
        forged["graph_snapshot_id"] = canonical_digest(forged["identity"])
        forged["manifest_sha256"] = canonical_digest({
            key: value for key, value in forged.items() if key != "manifest_sha256"
        })
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)

    def test_finding_ledger_rebinding_record_tampering_is_rejected(self):
        evidence, args, envelope, projection = self._case()
        child = self._build(evidence, args, envelope, projection)
        forged = copy.deepcopy(child)
        forged["finding_ledger_rebinding"]["child_graph_snapshot_id"] = "f" * 64
        with self.assertRaises(GraphSnapshotV2VerificationError):
            self._verify(forged, evidence, args, envelope, projection)


if __name__ == "__main__":
    unittest.main()
