from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from dataclasses import replace

from tools.ae32c_source_snapshot_manifest import capture_manifest, verify_manifest
from tools.ae32c_graph_snapshot import build_graph_snapshot
from audit_engine.semantic_audit.ae32c.git_object_source import GitObjectSourceProvider
from audit_engine.semantic_audit.ae32c.lfs_payload_verifier import verify_lfs_payloads
from audit_engine.semantic_audit.ae32c.projection_input import (
    ProjectionInputEnvelopeError, build_projection_input_envelope,
    verify_projection_input_envelope,
)
from audit_engine.semantic_audit.ae32c.typed_observation_projection import (
    TypedObservationProjectionError, project_typed_observations,
)
from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonical_bytes
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation, ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.extractor_execution import (
    build_extractor_execution_report,
)
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    derive_rule_coverage_plan, build_rule_derived_coverage_manifest,
)
from audit_engine.semantic_audit.epistemic.source_inventory import (
    build_source_extractor_inventory,
)
from audit_engine.semantic_audit.epistemic.typed_evidence import (
    derive_typed_evidence_observations,
)


class ProjectionInputEnvelopeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "repo"
        self.root.mkdir()
        self._git("init")
        self._git("config", "user.email", "audit-test@example.invalid")
        self._git("config", "user.name", "Audit Test")
        (self.root / "src").mkdir()
        self.source_bytes = b"import networkx as nx\n"
        (self.root / "src" / "graph.py").write_bytes(self.source_bytes)
        self._git("add", ".")
        self._git("commit", "-m", "projection input fixture")

        manifest = capture_manifest(
            self.root, event_name="push", repository_name="test/repo",
            ref="refs/heads/test",
        )
        manifest_path = Path(self.tmp.name) / "source-manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        self.source = verify_manifest(self.root, manifest_path)
        self.reader = GitObjectSourceProvider(self.root, self.source)
        self.inventory = build_source_extractor_inventory(self.source)
        self.execution = build_extractor_execution_report(
            self.source, self.inventory, source_reader=self.reader,
        )
        self.claim = AssuranceClaim(
            "claim:projection", "prop:projection", "repository", "scope:repo",
            self.source["source_snapshot_id"], "structural projection fixture",
        )
        self.graph = {
            "nodes": [{
                "id": "file:src/graph.py", "type": "PythonSourceFile",
                "attributes": {"sha256": hashlib.sha256(self.source_bytes).hexdigest()},
                "metadata": {},
            }],
            "edges": [],
        }
        entry = self.source["source_inventory"]["entries"][0]
        evidence_report = {
            "audit": {"status": "complete", "scope_policy": {"extensions": [".py"]}},
            "source_manifest": [{
                "path": entry["path"], "status": "included",
                "sha256": entry["content_sha256"], "size": len(self.source_bytes),
            }],
            "python_parse_issues": [], "scope_issues": [],
            "python_source_root_issues": [], "workflow_issues": [], "findings": [],
        }
        self.lfs = verify_lfs_payloads(self.reader)
        self.base_manifest = build_graph_snapshot(
            source_manifest=self.source, graph=self.graph,
            evidence_report=evidence_report,
            represented_paths={"src/graph.py"},
            file_hashes={"src/graph.py": hashlib.sha256(self.source_bytes).hexdigest()},
            python_runtime="3.11.test", lfs_attestation=self.lfs,
        )
        self.plan = derive_rule_coverage_plan(
            self.claim, source_snapshot_id=self.source["source_snapshot_id"],
            graph_snapshot_id=self.base_manifest["graph_snapshot_id"],
            rule_ids=(rule_id,),
        )
        self.coverage_manifest = build_rule_derived_coverage_manifest(
            self.claim, self.plan,
            assessments={
                oid: CoverageObligation(
                    oid, ObligationDisposition.UNKNOWN,
                    limitation="structural observation is not semantic acceptance",
                )
                for oid in self.plan.expected_obligation_ids
            },
        )
        self.bundle = derive_typed_evidence_observations(
            plan=self.plan, inventory=self.inventory,
            execution_report=self.execution, source_reader=self.reader,
        )

    def tearDown(self):
        self.tmp.cleanup()

    def _git(self, *args):
        subprocess.run(
            ["git", *args], cwd=self.root, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )

    def _args(self):
        return {
            "base_graph": self.graph,
            "base_graph_manifest": self.base_manifest,
            "source_manifest": self.source,
            "claim": self.claim,
            "plan": self.plan,
            "coverage_manifest": self.coverage_manifest,
            "inventory": self.inventory,
            "execution_report": self.execution,
            "typed_observation_bundle": self.bundle,
            "source_reader": self.reader,
        }

    def test_build_and_verify_same_provider_envelope(self):
        envelope = build_projection_input_envelope(**self._args())
        verified = verify_projection_input_envelope(envelope, **self._args())
        self.assertEqual(verified.projection_input_id, envelope["projection_input_id"])
        self.assertEqual(
            verified.base_graph_snapshot_id,
            self.base_manifest["graph_snapshot_id"],
        )
        self.assertEqual(
            verified.base_graph_content_sha256,
            self.base_manifest["graph"]["content_sha256"],
        )
        self.assertEqual(
            envelope["base_graph"]["graph_snapshot_id"],
            self.plan.graph_snapshot_id,
        )
        self.assertTrue(verified.typed_bundle_replay["semantic_replay"])
        self.assertEqual(
            verified.source_reader_identity["consistency_class"],
            "IMMUTABLE_GIT_OBJECTS",
        )

    def test_envelope_digest_tampering_rejected(self):
        envelope = build_projection_input_envelope(**self._args())
        envelope["base_graph"]["base_graph_content_sha256"] = "f" * 64
        with self.assertRaisesRegex(ProjectionInputEnvelopeError, "envelope_digest_mismatch"):
            verify_projection_input_envelope(envelope, **self._args())

    def test_changed_graph_bytes_rejected_before_envelope_replay(self):
        envelope = build_projection_input_envelope(**self._args())
        changed = dict(self.graph)
        changed["nodes"] = [dict(self.graph["nodes"][0], attributes={"sha256": "f" * 64})]
        args = self._args()
        args["base_graph"] = changed
        with self.assertRaisesRegex(ProjectionInputEnvelopeError, "base_graph_content_digest_mismatch"):
            verify_projection_input_envelope(envelope, **args)

    def test_plan_must_be_rederived_from_claim_and_manifest(self):
        envelope = build_projection_input_envelope(**self._args())
        forged_plan = replace(self.plan, graph_snapshot_id="graph:forged")
        args = self._args()
        args["plan"] = forged_plan
        with self.assertRaisesRegex(ProjectionInputEnvelopeError, "rule_coverage_plan_verification_failed"):
            verify_projection_input_envelope(envelope, **args)

    def test_plan_graph_snapshot_id_must_match_base_graph_identity(self):
        wrong_plan = derive_rule_coverage_plan(
            self.claim, source_snapshot_id=self.source["source_snapshot_id"],
            graph_snapshot_id="graph:other-base",
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
        )
        wrong_manifest = build_rule_derived_coverage_manifest(
            self.claim, wrong_plan,
            assessments={
                oid: CoverageObligation(
                    oid, ObligationDisposition.UNKNOWN,
                    limitation="structural observation is not semantic acceptance",
                )
                for oid in wrong_plan.expected_obligation_ids
            },
        )
        wrong_bundle = derive_typed_evidence_observations(
            plan=wrong_plan, inventory=self.inventory,
            execution_report=self.execution, source_reader=self.reader,
        )
        args = self._args()
        args["plan"] = wrong_plan
        args["coverage_manifest"] = wrong_manifest
        args["typed_observation_bundle"] = wrong_bundle
        with self.assertRaisesRegex(
            ProjectionInputEnvelopeError, "rule_coverage_plan_graph_snapshot_mismatch"
        ):
            build_projection_input_envelope(**args)

    def _inputs_for_graph(
        self, graph, represented_paths, file_hashes,
        rule_id="AE32A-GRAPH-SERVICE-UNUSED",
    ):
        entry = self.source["source_inventory"]["entries"][0]
        evidence_report = {
            "audit": {"status": "complete", "scope_policy": {"extensions": [".py"]}},
            "source_manifest": [{
                "path": entry["path"], "status": "included",
                "sha256": entry["content_sha256"], "size": len(self.source_bytes),
            }],
            "python_parse_issues": [], "scope_issues": [],
            "python_source_root_issues": [], "workflow_issues": [], "findings": [],
        }
        manifest = build_graph_snapshot(
            source_manifest=self.source, graph=graph,
            evidence_report=evidence_report,
            represented_paths=represented_paths, file_hashes=file_hashes,
            python_runtime="3.11.test", lfs_attestation=self.lfs,
        )
        plan = derive_rule_coverage_plan(
            self.claim, source_snapshot_id=self.source["source_snapshot_id"],
            graph_snapshot_id=manifest["graph_snapshot_id"],
            rule_ids=("AE32A-GRAPH-SERVICE-UNUSED",),
        )
        coverage = build_rule_derived_coverage_manifest(
            self.claim, plan,
            assessments={
                oid: CoverageObligation(
                    oid, ObligationDisposition.UNKNOWN,
                    limitation="structural observation is not semantic acceptance",
                )
                for oid in plan.expected_obligation_ids
            },
        )
        bundle = derive_typed_evidence_observations(
            plan=plan, inventory=self.inventory,
            execution_report=self.execution, source_reader=self.reader,
        )
        args = {
            "base_graph": graph, "base_graph_manifest": manifest,
            "source_manifest": self.source, "claim": self.claim, "plan": plan,
            "coverage_manifest": coverage, "inventory": self.inventory,
            "execution_report": self.execution, "typed_observation_bundle": bundle,
            "source_reader": self.reader,
        }
        envelope = build_projection_input_envelope(**args)
        return envelope, args

    def test_projection_is_detached_deterministic_and_epistemically_restrained(self):
        envelope = build_projection_input_envelope(**self._args())
        before = canonical_bytes(self.graph)
        first = project_typed_observations(envelope=envelope, **self._args())
        second = project_typed_observations(envelope=envelope, **self._args())
        self.assertEqual(canonical_bytes(self.graph), before)
        self.assertEqual(canonical_bytes(first.graph.to_dict()), canonical_bytes(second.graph.to_dict()))
        self.assertEqual(first.manifest["projection_id"], second.manifest["projection_id"])
        self.assertEqual(
            first.manifest["base_graph_snapshot_id"],
            self.base_manifest["graph_snapshot_id"],
        )
        self.assertTrue(first.manifest["preservation"]["base_graph_snapshot_id_preserved"])
        self.assertFalse(first.manifest["preservation"]["source_coverage_denominator_changed"])
        self.assertFalse(first.manifest["preservation"]["input_graph_mutated"])
        self.assertFalse(first.manifest["preservation"]["publication_authorized"])
        self.assertEqual(first.manifest["epistemic_invariants"]["semantic_evidence_accepted_count"], 0)
        self.assertFalse(first.manifest["epistemic_invariants"]["rule_obligations_satisfied"])
        projected = first.graph.to_dict()
        node_types = [node["type"] for node in projected["nodes"]]
        self.assertIn("EvidenceObservation", node_types)
        self.assertIn("SourceOccurrence", node_types)
        self.assertIn("ExtractorCandidate", node_types)
        self.assertIn("ExtractionOutcome", node_types)
        self.assertTrue(any(edge["relation"] == "LOCATED_AT" for edge in projected["edges"]))
        self.assertFalse(any(edge["relation"] in {"SUPPORTS", "PROVES", "SATISFIES"} for edge in projected["edges"]))

    def test_unresolved_evidence_gap_is_projected_without_acceptance(self):
        envelope, args = self._inputs_for_graph(
            self.graph, {"src/graph.py"},
            {"src/graph.py": hashlib.sha256(self.source_bytes).hexdigest()},
            rule_id="AE32A-AE28-EXTERNAL-MODEL-INPUT",
        )
        self.assertEqual(args["typed_observation_bundle"]["observations"], [])
        projection = project_typed_observations(envelope=envelope, **args)
        graph = projection.graph.to_dict()
        node_types = [node["type"] for node in graph["nodes"]]
        relations = [edge["relation"] for edge in graph["edges"]]
        self.assertIn("UnresolvedEvidenceGap", node_types)
        self.assertIn("ProjectionSourceSnapshot", node_types)
        self.assertIn("RuleObligation", node_types)
        self.assertIn("HAS_UNRESOLVED_EVIDENCE_GAP", relations)
        self.assertIn("GAP_FOR", relations)
        self.assertEqual(
            projection.manifest["epistemic_invariants"]["semantic_evidence_accepted_count"], 0
        )
        self.assertFalse(projection.manifest["epistemic_invariants"]["rule_obligations_satisfied"])

    def test_projection_rejects_existing_observation_identity_collision_without_mutation(self):
        observation = self.bundle["observations"][0]
        collision_id = "evidence-observation:" + observation["evidence_observation_id"]
        graph = {
            "nodes": [
                *self.graph["nodes"],
                {"id": collision_id, "type": "WrongEntity", "attributes": {}, "metadata": {}},
            ],
            "edges": [],
        }
        envelope, args = self._inputs_for_graph(
            graph, {"src/graph.py"},
            {"src/graph.py": hashlib.sha256(self.source_bytes).hexdigest()},
        )
        before = canonical_bytes(graph)
        with self.assertRaisesRegex(
            TypedObservationProjectionError, "projection_existing_node_identity_collision"
        ):
            project_typed_observations(envelope=envelope, **args)
        self.assertEqual(canonical_bytes(graph), before)

    def test_projection_rejects_missing_file_node_without_inventing_one(self):
        graph = {"nodes": [], "edges": []}
        envelope, args = self._inputs_for_graph(graph, set(), {})
        before = canonical_bytes(graph)
        with self.assertRaisesRegex(
            TypedObservationProjectionError, "projection_source_file_node_missing"
        ):
            project_typed_observations(envelope=envelope, **args)
        self.assertEqual(canonical_bytes(graph), before)
        self.assertEqual(graph["nodes"], [])

    def test_worktree_or_non_git_reader_cannot_enter_projection_profile(self):
        envelope = build_projection_input_envelope(**self._args())
        original_reader = self.reader
        class WorktreeReader:
            def snapshot_identity(self):
                identity = original_reader.snapshot_identity()
                identity["consistency_class"] = "WORKTREE"
                identity["source_scope"] = "worktree"
                return identity
            def entry_metadata(self, path): return original_reader.entry_metadata(path)
            def read_entry(self, path): return original_reader.read_entry(path)
        args = self._args()
        args["source_reader"] = WorktreeReader()
        with self.assertRaisesRegex(ProjectionInputEnvelopeError, "source_reader_not_exact_immutable_git_object_provider"):
            verify_projection_input_envelope(envelope, **args)

    def test_top_level_builder_must_match_identity_builder(self):
        envelope = build_projection_input_envelope(**self._args())
        changed_manifest = json.loads(json.dumps(self.base_manifest))
        changed_manifest["builder"]["python_runtime"] = "3.12.other"
        payload = {k: v for k, v in changed_manifest.items() if k != "manifest_sha256"}
        from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonical_bytes
        changed_manifest["manifest_sha256"] = hashlib.sha256(canonical_bytes(payload)).hexdigest()
        args = self._args()
        args["base_graph_manifest"] = changed_manifest
        with self.assertRaisesRegex(ProjectionInputEnvelopeError, "base_graph_builder_descriptor_mismatch"):
            verify_projection_input_envelope(envelope, **args)

    def test_typed_bundle_cannot_claim_semantic_acceptance(self):
        envelope = build_projection_input_envelope(**self._args())
        changed_bundle = json.loads(json.dumps(self.bundle))
        changed_bundle["summary"]["semantic_evidence_accepted_count"] = 1
        payload = {k: v for k, v in changed_bundle.items() if k != "bundle_sha256"}
        from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonical_bytes
        changed_bundle["bundle_sha256"] = hashlib.sha256(canonical_bytes(payload)).hexdigest()
        args = self._args()
        args["typed_observation_bundle"] = changed_bundle
        with self.assertRaisesRegex(ProjectionInputEnvelopeError, "typed_bundle_semantic_acceptance_not_zero"):
            verify_projection_input_envelope(envelope, **args)


if __name__ == "__main__":
    unittest.main()
