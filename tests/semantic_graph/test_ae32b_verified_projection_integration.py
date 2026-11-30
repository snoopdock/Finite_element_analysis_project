from __future__ import annotations

import copy
import json
import unittest

import test_m7542_projection_input as projection_fixture
from tools.ae32c_graph_snapshot import build_graph_snapshot
from audit_engine.semantic_audit.ae32b.evidence_tools import (
    EvidenceToolError, RepositoryEvidenceTools,
)
from audit_engine.semantic_audit.ae32c.investigator import RepositoryInvestigator
from audit_engine.semantic_audit.ae32c.lfs_payload_verifier import verify_lfs_payloads
from audit_engine.semantic_audit.ae32c.projection_input import build_projection_input_envelope
from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonicalize_graph
from audit_engine.semantic_audit.ae32c.typed_observation_projection import project_typed_observations
from audit_engine.semantic_audit.ae32c.graph_snapshot_v2 import build_graph_snapshot_v2
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    derive_rule_coverage_plan, build_rule_derived_coverage_manifest,
)
from audit_engine.semantic_audit.epistemic.coverage import (
    CoverageObligation, ObligationDisposition,
)
from audit_engine.semantic_audit.epistemic.typed_evidence import derive_typed_evidence_observations


class _ScriptedProvider:
    provider_name = "integration-test-provider"
    model = "integration-test-model"

    def __init__(self, responses):
        self.responses = list(responses)
        self.messages = []
        self.max_retries = 1
        self.usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0, "reported_cost_usd": 0.0}

    def chat(self, messages, temperature=0.2, max_tokens=None, model=None):
        self.messages.append([dict(message) for message in messages])
        if not self.responses:
            return None, "scripted response queue exhausted"
        self.usage["prompt_tokens"] += 20
        self.usage["completion_tokens"] += 10
        self.usage["total_tokens"] += 30
        return self.responses.pop(0), None

    def get_stats(self):
        return {"provider": self.provider_name, "model": self.model, "http_attempts": 0, "usage": dict(self.usage)}


def _tool_action(tool, arguments):
    return json.dumps({"action": "tool_call", "tool": tool, "arguments": arguments, "reason": "inspect the projected observation"})


def _final_action(evidence_id, source_path, source_sha256):
    source_reference = {
        "evidence_id": evidence_id, "path": source_path,
        "line": 1, "source_sha256": source_sha256,
    }
    return json.dumps({
        "action": "final",
        "diagnosis": {
            "summary": "The typed observation is connected to its source occurrence.",
            "root_cause": {
                "statement": "The graph query and direct source read confirm the structural source-occurrence relation.",
                "confidence": "medium", "evidence_refs": [evidence_id],
                "source_references": [source_reference],
            },
            "claims": [{
                "statement": "A typed structural observation has a source occurrence.",
                "kind": "observation", "confidence": "high",
                "evidence_refs": [evidence_id], "source_references": [source_reference],
            }],
            "proposed_corrective_action": "Inspect the source occurrence before making semantic conclusions.",
            "limitations": ["A structural observation does not establish semantic acceptance."],
            "next_steps": ["Review the referenced source lines."],
        },
    })


class AE32BVerifiedProjectionIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.fixture = projection_fixture.ProjectionInputEnvelopeTests()
        self.fixture.setUp()

    def tearDown(self):
        self.fixture.tearDown()

    def _base_tools(self, *, deferred):
        return RepositoryEvidenceTools(
            self.fixture.root,
            source_revision=self.fixture.source["source"]["commit_oid"],
            graph_backend="reference",
            source_provider=self.fixture.reader,
            defer_graph_service=deferred,
        )

    def _projection_context(self, tools):
        source = self.fixture.source
        lfs = verify_lfs_payloads(self.fixture.reader)
        base_manifest = build_graph_snapshot(
            source_manifest=source,
            graph=tools.graph,
            evidence_report=tools.report,
            represented_paths=set(tools.file_nodes),
            file_hashes=dict(tools.file_hashes),
            python_runtime="3.11.test",
            lfs_attestation=lfs,
        )
        plan = derive_rule_coverage_plan(
            self.fixture.claim,
            source_snapshot_id=source["source_snapshot_id"],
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
        inventory = self.fixture.inventory
        execution = self.fixture.execution
        bundle = derive_typed_evidence_observations(
            plan=plan, inventory=inventory, execution_report=execution,
            source_reader=self.fixture.reader,
        )
        args = {
            "base_graph": tools.graph,
            "base_graph_manifest": base_manifest,
            "source_manifest": source,
            "claim": self.fixture.claim,
            "plan": plan,
            "coverage_manifest": coverage,
            "inventory": inventory,
            "execution_report": execution,
            "typed_observation_bundle": bundle,
            "source_reader": self.fixture.reader,
        }
        envelope = build_projection_input_envelope(**args)
        projection = project_typed_observations(envelope=envelope, **args)
        child_manifest = build_graph_snapshot_v2(
            envelope=envelope,
            base_graph=tools.graph,
            base_graph_manifest=base_manifest,
            projected_graph=projection.graph,
            projection_manifest=projection.manifest,
            source_manifest=source,
            claim=self.fixture.claim,
            plan=plan,
            coverage_manifest=coverage,
            inventory=inventory,
            execution_report=execution,
            typed_observation_bundle=bundle,
            source_reader=self.fixture.reader,
            evidence_report=tools.report,
        )
        return {
            "manifest": child_manifest,
            "envelope": envelope,
            "base_graph_manifest": base_manifest,
            "projected_graph": projection.graph,
            "projection_manifest": projection.manifest,
            "source_manifest": source,
            "claim": self.fixture.claim,
            "plan": plan,
            "coverage_manifest": coverage,
            "inventory": inventory,
            "execution_report": execution,
            "typed_observation_bundle": bundle,
            "source_reader": self.fixture.reader,
        }

    def test_default_constructor_path_is_unchanged_and_service_ready(self):
        tools = self._base_tools(deferred=False)
        try:
            self.assertIsNotNone(tools.graph_service)
            self.assertIs(tools.graph_service.engine._caller_graph, tools.graph)
            self.assertIsNotNone(tools.graph_fingerprint)
            self.assertIsNone(tools.graph_snapshot_v2_manifest)
            summary = tools.invoke("repository_summary")
            self.assertEqual(summary["status"], "ok")
            self.assertNotIn("graph_snapshot_v2_id", summary["provenance"])
        finally:
            tools.close()

    def test_deferred_service_blocks_tool_use_until_verified_installation(self):
        tools = self._base_tools(deferred=True)
        try:
            self.assertIsNone(tools.graph_service)
            self.assertIsNone(tools.graph_fingerprint)
            response = tools.invoke("repository_summary")
            self.assertEqual(response["status"], "error")
            self.assertEqual(response["error"]["code"], "graph_service_not_initialized")
        finally:
            tools.close()

    def test_verified_projection_installs_before_fingerprint_and_query_service(self):
        tools = self._base_tools(deferred=True)
        try:
            base_graph_before = copy.deepcopy(canonicalize_graph(tools.graph))
            context = self._projection_context(tools)
            base_manifest_before = copy.deepcopy(context["base_graph_manifest"])
            verification = tools.install_verified_graph_snapshot_v2(**context)

            self.assertIsNotNone(tools.graph_service)
            self.assertEqual(tools.graph_fingerprint, tools._graph_fingerprint())
            self.assertEqual(tools.graph_snapshot_v2_manifest["graph_snapshot_id"], context["manifest"]["graph_snapshot_id"])
            self.assertEqual(tools.projection_verification["verification_id"], verification["verification_id"])
            self.assertEqual(context["base_graph_manifest"], base_manifest_before)
            projected_records = canonicalize_graph(context["projected_graph"])
            projected_node_ids = {row["id"] for row in projected_records["nodes"]}
            projected_edge_records = projected_records["edges"]
            self.assertTrue(all(row["id"] in projected_node_ids for row in base_graph_before["nodes"]))
            self.assertTrue(all(row in projected_records["nodes"] for row in base_graph_before["nodes"]))
            self.assertTrue(all(row in projected_edge_records for row in base_graph_before["edges"]))

            observation = next(
                node for node in tools.graph.nodes
                if node.entity_type == "EvidenceObservation"
            )
            self.assertIn(observation.node_id, tools.node_metadata)
            response = tools.invoke("graph_neighbors", {
                "node": observation.node_id,
                "direction": "outgoing",
                "max_depth": 1,
                "relation_types": ["HAS_SOURCE_OCCURRENCE"],
            })
            self.assertEqual(response["status"], "ok")
            self.assertTrue(response["result"]["discovered_nodes"])
            self.assertEqual(
                response["provenance"]["graph_snapshot_v2_id"],
                context["manifest"]["graph_snapshot_id"],
            )
            self.assertEqual(
                response["provenance"]["projection_verification_id"],
                verification["verification_id"],
            )
        finally:
            tools.close()

    def test_invalid_v2_manifest_fails_without_partial_installation(self):
        tools = self._base_tools(deferred=True)
        try:
            base_graph_object = tools.graph
            base_graph_before = copy.deepcopy(tools.graph.to_dict())
            context = self._projection_context(tools)
            context["manifest"] = copy.deepcopy(context["manifest"])
            context["manifest"]["graph_snapshot_id"] = "f" * 64
            with self.assertRaises(EvidenceToolError):
                tools.install_verified_graph_snapshot_v2(**context)
            self.assertIs(tools.graph, base_graph_object)
            self.assertEqual(tools.graph.to_dict(), base_graph_before)
            self.assertIsNone(tools.graph_service)
            self.assertIsNone(tools.graph_fingerprint)
            self.assertIsNone(tools.graph_snapshot_v2_manifest)
        finally:
            tools.close()
    def test_interactive_investigator_queries_v2_graph_end_to_end(self):
        tools = self._base_tools(deferred=True)
        try:
            context = self._projection_context(tools)
            tools.install_verified_graph_snapshot_v2(**context)
            observation = next(
                node for node in tools.graph.nodes
                if node.entity_type == "EvidenceObservation"
            )
            provider = _ScriptedProvider([
                _tool_action("graph_neighbors", {
                    "node": observation.node_id,
                    "direction": "outgoing",
                    "max_depth": 1,
                    "relation_types": ["HAS_SOURCE_OCCURRENCE"],
                }),
                _tool_action("read_source_file", {
                    "path": self.fixture.source["source_inventory"]["entries"][0]["path"],
                    "start_line": 1, "end_line": 1,
                }),
                _final_action(
                    "E0002",
                    self.fixture.source["source_inventory"]["entries"][0]["path"],
                    self.fixture.source["source_inventory"]["entries"][0]["content_sha256"],
                ),
            ])
            investigator = RepositoryInvestigator(
                self.fixture.root, provider, evidence_tools=tools,
                require_graph_interaction=True,
                required_graph_target=observation.node_id,
                required_graph_relation_types=("HAS_SOURCE_OCCURRENCE",),
                required_graph_direction="outgoing",
                id_factory=lambda: "m7545-v2-e2e-investigation",
            )
            report = investigator.run(
                "Inspect the typed observation and its source occurrence."
            )
            self.assertIsNotNone(report["diagnosis"], msg=json.dumps({
                "status": report.get("status"),
                "stop_reason": report.get("stop_reason"),
                "errors": report.get("errors"),
                "tool_trace": report.get("tool_trace"),
                "model_action_trace": report.get("model_action_trace"),
                "provider_calls": provider.calls if hasattr(provider, "calls") else len(provider.messages),
            }, default=str))
            self.assertEqual(report["snapshot_check_status"], "verified")
            self.assertEqual(
                report["provenance"]["graph_snapshot_v2_id"],
                context["manifest"]["graph_snapshot_id"],
            )
            self.assertEqual(
                report["provenance"]["projection_verification_id"],
                tools.projection_verification["verification_id"],
            )
            self.assertTrue(any(
                row.get("tool") == "graph_neighbors" and row.get("status") == "ok"
                for row in report["evidence_ledger"]
            ))
            self.assertTrue(any(
                row.get("tool") == "read_source_file" and row.get("status") == "ok"
                for row in report["evidence_ledger"]
            ))
            graph_coverage = report["graph_interaction_coverage"]
            self.assertEqual(graph_coverage["status"], "complete", msg=json.dumps(graph_coverage, default=str))
            self.assertTrue(graph_coverage["graph_follow_through_complete"])
            self.assertIn(
                self.fixture.source["source_inventory"]["entries"][0]["path"],
                graph_coverage["graph_derived_verified_read_paths"],
            )
            serialized_requests = json.dumps(provider.messages, sort_keys=True)
            self.assertIn(context["manifest"]["graph_snapshot_id"], serialized_requests)
        finally:
            tools.close()


if __name__ == "__main__":
    unittest.main()
