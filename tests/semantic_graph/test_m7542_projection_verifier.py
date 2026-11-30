from __future__ import annotations

import copy
import unittest

from test_m7542_projection_input import ProjectionInputEnvelopeTests
from audit_engine.semantic_audit.ae32c.projection_input import build_projection_input_envelope
from audit_engine.semantic_audit.ae32c.typed_observation_projection import project_typed_observations
from audit_engine.semantic_audit.ae32c.typed_observation_projection_verifier import (
    TypedObservationProjectionVerificationError,
    verify_typed_observation_projection,
)


class TypedObservationProjectionVerifierTests(unittest.TestCase):
    def setUp(self):
        self.fixture = ProjectionInputEnvelopeTests()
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


if __name__ == "__main__":
    unittest.main()
