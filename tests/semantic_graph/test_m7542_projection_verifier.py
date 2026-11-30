from __future__ import annotations

import copy
import unittest

import test_m7542_projection_input as projection_fixture
from audit_engine.semantic_audit.ae32c.projection_input import build_projection_input_envelope
from audit_engine.semantic_audit.ae32c.typed_observation_projection import project_typed_observations
from audit_engine.semantic_audit.ae32c.typed_observation_projection_verifier import (
    TypedObservationProjectionVerificationError,
    verify_typed_observation_projection,
)


class TypedObservationProjectionVerifierTests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()
        self.args = self.fixture._args()
        self.envelope = build_projection_input_envelope(**self.args)
        self.projection = project_typed_observations(
            envelope=self.envelope, **self.args,
        )

    def tearDown(self):
        self.fixture.tearDown()

    def _verify(self, *, projected_graph=None, projection_manifest=None):
        return verify_typed_observation_projection(
            envelope=self.envelope,
            base_graph=self.args["base_graph"],
            base_graph_manifest=self.args["base_graph_manifest"],
            projected_graph=(
                self.projection.graph if projected_graph is None else projected_graph
            ),
            projection_manifest=(
                self.projection.manifest
                if projection_manifest is None else projection_manifest
            ),
            source_manifest=self.args["source_manifest"],
            claim=self.args["claim"],
            plan=self.args["plan"],
            coverage_manifest=self.args["coverage_manifest"],
            inventory=self.args["inventory"],
            execution_report=self.args["execution_report"],
            typed_observation_bundle=self.args["typed_observation_bundle"],
            source_reader=self.args["source_reader"],
        )

    def test_exact_projection_is_independently_accepted_and_deterministic(self):
        first = self._verify()
        second = self._verify()
        self.assertEqual(first.manifest, second.manifest)
        self.assertTrue(first.manifest["base_graph_preserved"])
        self.assertFalse(first.manifest["semantic_acceptance_established"])
        self.assertFalse(first.manifest["publication_authorized"])
        self.assertGreater(first.manifest["verified_nodes_added"], 0)

    def test_forged_receipt_count_is_rejected_after_graph_comparison(self):
        forged = copy.deepcopy(dict(self.projection.manifest))
        forged["delta"]["nodes_added"] += 1
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_projection_receipt_mismatch",
        ):
            self._verify(projection_manifest=forged)

    def test_unexpected_node_with_correct_original_receipt_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        changed["nodes"].append({
            "id": "forged:unexplained",
            "type": "EvidenceObservation",
            "attributes": {},
            "metadata": {},
        })
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_node_delta_mismatch",
        ):
            self._verify(projected_graph=changed)

    def test_mutated_base_node_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        changed["nodes"][0]["attributes"]["sha256"] = "f" * 64
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_base_node_deleted_or_mutated",
        ):
            self._verify(projected_graph=changed)

    def test_missing_expected_observation_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        changed["nodes"] = [
            node for node in changed["nodes"]
            if node["type"] != "EvidenceObservation"
        ]
        changed["edges"] = [
            edge for edge in changed["edges"]
            if edge["source"] not in {
                node["id"] for node in self.projection.graph.to_dict()["nodes"]
                if node["type"] == "EvidenceObservation"
            }
        ]
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)
    def test_unexpected_edge_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        file_id = "file:src/graph.py"
        changed["edges"].append({
            "source": file_id, "target": file_id, "relation": "CALLS",
            "attributes": {}, "metadata": {},
        })
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_edge_delta_mismatch",
        ):
            self._verify(projected_graph=changed)

    def test_semantic_acceptance_promotion_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        observation = next(
            node for node in changed["nodes"]
            if node["type"] == "EvidenceObservation"
        )
        observation["attributes"]["semantic_acceptance"] = "ACCEPTED"
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_duplicate_node_identity_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        changed["nodes"].append(copy.deepcopy(changed["nodes"][0]))
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_inputs_remain_unchanged_after_verification(self):
        mutable_inputs = {
            key: self.args[key] for key in (
                "base_graph", "base_graph_manifest", "source_manifest",
                "inventory", "execution_report", "typed_observation_bundle",
            )
        }
        before = copy.deepcopy(mutable_inputs)
        self._verify()
        after = {key: self.args[key] for key in mutable_inputs}
        self.assertEqual(after, before)
    def test_missing_extractor_candidate_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        removed = {
            node["id"] for node in changed["nodes"]
            if node["type"] == "ExtractorCandidate"
        }
        changed["nodes"] = [node for node in changed["nodes"] if node["id"] not in removed]
        changed["edges"] = [
            edge for edge in changed["edges"]
            if edge["source"] not in removed and edge["target"] not in removed
        ]
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_missing_extraction_outcome_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        removed = {
            node["id"] for node in changed["nodes"]
            if node["type"] == "ExtractionOutcome"
        }
        changed["nodes"] = [node for node in changed["nodes"] if node["id"] not in removed]
        changed["edges"] = [
            edge for edge in changed["edges"]
            if edge["source"] not in removed and edge["target"] not in removed
        ]
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_missing_rule_obligation_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        removed = {
            node["id"] for node in changed["nodes"]
            if node["type"] == "RuleObligation"
        }
        changed["nodes"] = [node for node in changed["nodes"] if node["id"] not in removed]
        changed["edges"] = [
            edge for edge in changed["edges"]
            if edge["source"] not in removed and edge["target"] not in removed
        ]
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_forged_projection_identity_is_rejected(self):
        forged = copy.deepcopy(dict(self.projection.manifest))
        forged["projection_id"] = "0" * 64
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_projection_receipt_mismatch",
        ):
            self._verify(projection_manifest=forged)
    def _projection_with_base_edge(self):
        graph = copy.deepcopy(self.args["base_graph"])
        graph["nodes"].append({
            "id": "anchor:sentinel", "type": "TestAnchor",
            "attributes": {}, "metadata": {},
        })
        graph["edges"].append({
            "source": "file:src/graph.py", "target": "anchor:sentinel",
            "relation": "CALLS", "attributes": {"origin": "fixture"},
            "metadata": {},
        })
        digest = self.fixture.source["source_inventory"]["entries"][0]["content_sha256"]
        envelope, args = self.fixture._inputs_for_graph(
            graph, {"src/graph.py"}, {"src/graph.py": digest},
        )
        projection = project_typed_observations(envelope=envelope, **args)
        return envelope, args, projection

    def _verify_alternate(self, envelope, args, projection, projected_graph):
        return verify_typed_observation_projection(
            envelope=envelope, base_graph=args["base_graph"],
            base_graph_manifest=args["base_graph_manifest"],
            projected_graph=projected_graph, projection_manifest=projection.manifest,
            source_manifest=args["source_manifest"], claim=args["claim"],
            plan=args["plan"], coverage_manifest=args["coverage_manifest"],
            inventory=args["inventory"], execution_report=args["execution_report"],
            typed_observation_bundle=args["typed_observation_bundle"],
            source_reader=args["source_reader"],
        )

    def test_deleted_base_edge_is_rejected(self):
        envelope, args, projection = self._projection_with_base_edge()
        changed = copy.deepcopy(projection.graph.to_dict())
        changed["edges"] = [edge for edge in changed["edges"] if edge["relation"] != "CALLS"]
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_base_edge_deleted",
        ):
            self._verify_alternate(envelope, args, projection, changed)

    def test_mutated_base_edge_is_rejected(self):
        envelope, args, projection = self._projection_with_base_edge()
        changed = copy.deepcopy(projection.graph.to_dict())
        edge = next(edge for edge in changed["edges"] if edge["relation"] == "CALLS")
        edge["attributes"]["origin"] = "tampered"
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_base_edge_deleted",
        ):
            self._verify_alternate(envelope, args, projection, changed)

    def test_source_occurrence_digest_tampering_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        occurrence = next(
            node for node in changed["nodes"]
            if node["type"] == "SourceOccurrence"
        )
        occurrence["attributes"]["source_content_sha256"] = "f" * 64
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)
    def test_duplicate_projected_edge_identity_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        edge = next(
            edge for edge in changed["edges"]
            if edge["relation"] == "HAS_SOURCE_OCCURRENCE"
        )
        changed["edges"].append(copy.deepcopy(edge))
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_edge_delta_mismatch",
        ):
            self._verify(projected_graph=changed)

    def test_extraction_outcome_cross_binding_tampering_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        outcome = next(
            node for node in changed["nodes"]
            if node["type"] == "ExtractionOutcome"
        )
        outcome["attributes"]["candidate_id"] = "different-candidate"
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_base_edge_metadata_mutation_is_rejected(self):
        envelope, args, projection = self._projection_with_base_edge()
        changed = copy.deepcopy(projection.graph.to_dict())
        edge = next(edge for edge in changed["edges"] if edge["relation"] == "CALLS")
        edge["metadata"]["provenance"] = "tampered"
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_base_edge_deleted",
        ):
            self._verify_alternate(envelope, args, projection, changed)
    def test_prohibited_truth_relation_injection_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        observation = next(
            node["id"] for node in changed["nodes"]
            if node["type"] == "EvidenceObservation"
        )
        changed["edges"].append({
            "source": observation, "target": "file:src/graph.py",
            "relation": "SUPPORTS", "attributes": {}, "metadata": {},
        })
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_candidate_provenance_tampering_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        candidate = next(
            node for node in changed["nodes"]
            if node["type"] == "ExtractorCandidate"
        )
        candidate["attributes"]["source_path"] = "src/other.py"
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_base_snapshot_receipt_rebinding_is_rejected(self):
        forged = copy.deepcopy(dict(self.projection.manifest))
        forged["base_graph_snapshot_id"] = "f" * 64
        payload = {key: value for key, value in forged.items() if key != "projection_id"}
        from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
        forged["projection_id"] = canonical_digest(payload)
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_projection_receipt_mismatch",
        ):
            self._verify(projection_manifest=forged)
    def test_excluded_source_file_node_fabrication_is_rejected(self):
        from tools.ae32c_graph_snapshot import build_graph_snapshot
        from audit_engine.semantic_audit.epistemic.source_inventory import build_source_extractor_inventory
        from audit_engine.semantic_audit.epistemic.extractor_execution import build_extractor_execution_report
        from audit_engine.semantic_audit.epistemic.rule_coverage import (
            derive_rule_coverage_plan, build_rule_derived_coverage_manifest,
        )
        from audit_engine.semantic_audit.epistemic.coverage import (
            CoverageObligation, ObligationDisposition,
        )
        from audit_engine.semantic_audit.epistemic.typed_evidence import derive_typed_evidence_observations

        source = self.fixture.source
        reader = self.fixture.reader
        inventory = build_source_extractor_inventory(
            source, scope_exclusions={"src/graph.py": "explicit test exclusion"},
        )
        execution = build_extractor_execution_report(source, inventory, source_reader=reader)
        graph = {"nodes": [], "edges": []}
        entry = source["source_inventory"]["entries"][0]
        evidence_report = {
            "audit": {"status": "complete", "scope_policy": {"extensions": [".py"]}},
            "source_manifest": [{
                "path": entry["path"], "status": "declared_excluded",
                "sha256": entry["content_sha256"], "size": len(self.fixture.source_bytes),
            }],
            "python_parse_issues": [], "scope_issues": [],
            "python_source_root_issues": [], "workflow_issues": [], "findings": [],
        }
        base_manifest = build_graph_snapshot(
            source_manifest=source, graph=graph, evidence_report=evidence_report,
            represented_paths=set(), file_hashes={}, python_runtime="3.11.test",
            lfs_attestation=self.fixture.lfs,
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
                    limitation="declared exclusion is not semantic acceptance",
                ) for oid in plan.expected_obligation_ids
            },
        )
        bundle = derive_typed_evidence_observations(
            plan=plan, inventory=inventory, execution_report=execution, source_reader=reader,
        )
        args = {
            "base_graph": graph, "base_graph_manifest": base_manifest,
            "source_manifest": source, "claim": self.fixture.claim, "plan": plan,
            "coverage_manifest": coverage, "inventory": inventory,
            "execution_report": execution, "typed_observation_bundle": bundle,
            "source_reader": reader,
        }
        envelope = build_projection_input_envelope(**args)
        projection = project_typed_observations(envelope=envelope, **args)
        self.assertFalse(any(node["id"] == "file:src/graph.py" for node in projection.graph.to_dict()["nodes"]))
        forged_graph = projection.graph.to_dict()
        forged_graph["nodes"].append({
            "id": "file:src/graph.py", "type": "PythonSourceFile",
            "attributes": {"sha256": entry["content_sha256"]}, "metadata": {},
        })
        with self.assertRaisesRegex(
            TypedObservationProjectionVerificationError,
            "verifier_node_delta_mismatch",
        ):
            verify_typed_observation_projection(
                envelope=envelope, base_graph=graph, base_graph_manifest=base_manifest,
                projected_graph=forged_graph, projection_manifest=projection.manifest,
                source_manifest=source, claim=self.fixture.claim, plan=plan,
                coverage_manifest=coverage, inventory=inventory,
                execution_report=execution, typed_observation_bundle=bundle,
                source_reader=reader,
            )
    def test_exact_existing_observation_node_is_reused_idempotently(self):
        from audit_engine.semantic_audit.ae32c.projection_input import PROJECTION_POLICY
        observation = self.args["typed_observation_bundle"]["observations"][0]
        attributes = {
            key: copy.deepcopy(observation.get(key))
            for key in PROJECTION_POLICY["attribute_policy"]["observation"]
        }
        graph = copy.deepcopy(self.args["base_graph"])
        observation_node_id = "evidence-observation:" + observation["evidence_observation_id"]
        graph["nodes"].append({
            "id": observation_node_id, "type": "EvidenceObservation",
            "attributes": attributes, "metadata": {},
        })
        source_hash = self.fixture.source["source_inventory"]["entries"][0]["content_sha256"]
        envelope, args = self.fixture._inputs_for_graph(
            graph, {"src/graph.py"}, {"src/graph.py": source_hash},
        )
        projection = project_typed_observations(envelope=envelope, **args)
        graph_nodes = projection.graph.to_dict()["nodes"]
        self.assertEqual(sum(node["id"] == observation_node_id for node in graph_nodes), 1)
        result = verify_typed_observation_projection(
            envelope=envelope, base_graph=graph, base_graph_manifest=args["base_graph_manifest"],
            projected_graph=projection.graph, projection_manifest=projection.manifest,
            source_manifest=args["source_manifest"], claim=args["claim"], plan=args["plan"],
            coverage_manifest=args["coverage_manifest"], inventory=args["inventory"],
            execution_report=args["execution_report"],
            typed_observation_bundle=args["typed_observation_bundle"],
            source_reader=args["source_reader"],
        )
        self.assertTrue(result.manifest["base_graph_preserved"])

    def test_source_coverage_denominator_tampering_is_rejected(self):
        changed_manifest = copy.deepcopy(self.args["base_graph_manifest"])
        changed_manifest["coverage"]["source_unit_count"] += 1
        with self.assertRaises(TypedObservationProjectionVerificationError):
            verify_typed_observation_projection(
                envelope=self.envelope, base_graph=self.args["base_graph"],
                base_graph_manifest=changed_manifest, projected_graph=self.projection.graph,
                projection_manifest=self.projection.manifest,
                source_manifest=self.args["source_manifest"], claim=self.args["claim"],
                plan=self.args["plan"], coverage_manifest=self.args["coverage_manifest"],
                inventory=self.args["inventory"], execution_report=self.args["execution_report"],
                typed_observation_bundle=self.args["typed_observation_bundle"],
                source_reader=self.args["source_reader"],
            )
    def test_unresolved_gap_projection_is_verified_and_gap_removal_rejected(self):
        source_hash = self.fixture.source["source_inventory"]["entries"][0]["content_sha256"]
        envelope, args = self.fixture._inputs_for_graph(
            self.args["base_graph"], {"src/graph.py"},
            {"src/graph.py": source_hash},
            rule_id="AE32A-AE28-EXTERNAL-MODEL-INPUT",
        )
        self.assertEqual(args["typed_observation_bundle"]["observations"], [])
        projection = project_typed_observations(envelope=envelope, **args)
        accepted = verify_typed_observation_projection(
            envelope=envelope, base_graph=args["base_graph"],
            base_graph_manifest=args["base_graph_manifest"],
            projected_graph=projection.graph, projection_manifest=projection.manifest,
            source_manifest=args["source_manifest"], claim=args["claim"], plan=args["plan"],
            coverage_manifest=args["coverage_manifest"], inventory=args["inventory"],
            execution_report=args["execution_report"],
            typed_observation_bundle=args["typed_observation_bundle"],
            source_reader=args["source_reader"],
        )
        self.assertFalse(accepted.manifest["semantic_acceptance_established"])
        changed = copy.deepcopy(projection.graph.to_dict())
        removed = {
            node["id"] for node in changed["nodes"]
            if node["type"] in {"UnresolvedEvidenceGap", "ProjectionSourceSnapshot"}
        }
        changed["nodes"] = [node for node in changed["nodes"] if node["id"] not in removed]
        changed["edges"] = [
            edge for edge in changed["edges"]
            if edge["source"] not in removed and edge["target"] not in removed
        ]
        with self.assertRaises(TypedObservationProjectionVerificationError):
            verify_typed_observation_projection(
                envelope=envelope, base_graph=args["base_graph"],
                base_graph_manifest=args["base_graph_manifest"],
                projected_graph=changed, projection_manifest=projection.manifest,
                source_manifest=args["source_manifest"], claim=args["claim"], plan=args["plan"],
                coverage_manifest=args["coverage_manifest"], inventory=args["inventory"],
                execution_report=args["execution_report"],
                typed_observation_bundle=args["typed_observation_bundle"],
                source_reader=args["source_reader"],
            )

    def test_finding_node_injection_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        changed["nodes"].append({
            "id": "finding:forged", "type": "Finding",
            "attributes": {"status": "OPEN"}, "metadata": {},
        })
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_rule_obligation_satisfaction_injection_is_rejected(self):
        changed = copy.deepcopy(self.projection.graph.to_dict())
        obligation = next(
            node for node in changed["nodes"]
            if node["type"] == "RuleObligation"
        )
        obligation["attributes"]["status"] = "SATISFIED"
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)

    def test_failed_verification_preserves_mutable_inputs(self):
        mutable_inputs = {
            key: self.args[key] for key in (
                "base_graph", "base_graph_manifest", "source_manifest",
                "inventory", "execution_report", "typed_observation_bundle",
            )
        }
        before = copy.deepcopy(mutable_inputs)
        changed = copy.deepcopy(self.projection.graph.to_dict())
        changed["nodes"].append({
            "id": "forged:failure", "type": "Unexpected",
            "attributes": {}, "metadata": {},
        })
        with self.assertRaises(TypedObservationProjectionVerificationError):
            self._verify(projected_graph=changed)
        after = {key: self.args[key] for key in mutable_inputs}
        self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
