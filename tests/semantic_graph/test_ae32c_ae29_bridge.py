from __future__ import annotations

import copy
import hashlib
import unittest

from audit_engine.semantic_audit.ae29.controller import RepositorySnapshot
from audit_engine.semantic_audit.ae29.ae32c_bridge import (
    AE32CBridgeError,
    build_ae32c_finding_handoff,
    verify_ae32c_finding_handoff,
)
from tools.ae32c_graph_snapshot import build_graph_snapshot, digest


def _fixture(rule_id: str = "AE32A-PROVIDER-PATH-DUPLICATION"):
    source_bytes = b"def call():\n    return transport()\n"
    readme_bytes = b"Repository fixture.\n"
    source_sha = hashlib.sha256(source_bytes).hexdigest()
    readme_sha = hashlib.sha256(readme_bytes).hexdigest()
    entries = [
        {
            "path": "README.md",
            "mode": "100644",
            "object_type": "blob",
            "git_object_oid": "a" * 40,
            "content_sha256": readme_sha,
            "materialization_kind": "regular_file",
        },
        {
            "path": "src/a.py",
            "mode": "100644",
            "object_type": "blob",
            "git_object_oid": "b" * 40,
            "content_sha256": source_sha,
            "materialization_kind": "regular_file",
        },
    ]
    inventory_sha = digest(entries)
    source = {
        "repository": "example/repository",
        "source_mode": "push",
        "commit_oid": "c" * 40,
        "commit_oid_algorithm": "sha1",
        "root_tree_oid": "d" * 40,
        "base_commit_oid": None,
        "head_commit_oid": None,
        "source_inventory_sha256": inventory_sha,
    }
    source_manifest = {
        "manifest_schema": "ae32c/source-snapshot-manifest/v1",
        "status": "VERIFIED",
        "source": source,
        "source_snapshot_id": digest(source),
        "source_inventory": {
            "schema": "ae32c/source-inventory/v1",
            "entry_count": len(entries),
            "entries": entries,
            "sha256": inventory_sha,
        },
        "materialization": {"worktree": {"clean": True}},
        "verification": {"status": "VERIFIED"},
    }
    source_manifest["manifest_sha256"] = digest(source_manifest)

    evidence_kind = (
        "llm_transport_call"
        if rule_id == "AE32A-PROVIDER-PATH-DUPLICATION"
        else "model_tool_protocol_indicator"
    )
    evidence = [{
        "path": "src/a.py",
        "line": 2,
        "kind": evidence_kind,
        "detail": "transport call evidence",
    }]
    if rule_id == "AE32A-NO-TOOL-LOOP":
        evidence.append({
            "path": "src/a.py",
            "line": 2,
            "kind": "tool_dispatch_indicator",
            "detail": "tool dispatch evidence",
        })
    evidence_report = {
        "audit": {"status": "complete", "scope_policy": {"test": "fixture"}},
        "source_manifest": [{
            "path": "src/a.py",
            "status": "included",
            "sha256": source_sha,
        }],
        "python_parse_issues": [],
        "scope_issues": [],
        "python_source_root_issues": [],
        "workflow_issues": [],
        "findings": [{
            "id": rule_id,
            "severity": "high",
            "title": "Fixture finding",
            "statement": "A source-bound fixture finding.",
            "limitation": "The fixture does not establish semantic truth.",
            "evidence": evidence,
        }],
    }
    graph = {
        "nodes": [{
            "id": "file:src/a.py",
            "kind": "file",
            "path": "src/a.py",
            "sha256": source_sha,
        }],
        "edges": [],
    }
    regular_inventory = [
        {
            "path": item["path"],
            "git_object_oid": item["git_object_oid"],
            "content_sha256": item["content_sha256"],
            "is_lfs_pointer": False,
        }
        for item in entries
    ]
    attestation_payload = {
        "schema": "ae32c/lfs-payload-verification/v2",
        "source_snapshot_id": source_manifest["source_snapshot_id"],
        "commit_oid": source["commit_oid"],
        "source_inventory_sha256": inventory_sha,
        "scan_complete": True,
        "regular_blob_inventory": regular_inventory,
        "scanned_regular_blob_count": len(regular_inventory),
        "pointer_count": 0,
        "records": [],
        "verified_payload_count": 0,
        "unverified_payload_count": 0,
        "object_store_mode": "NOT_SUPPLIED_NO_NETWORK",
        "status": "NOT_SUPPLIED",
        "lfs_payload_verified": False,
        "remote_payload_provenance_verified": False,
        "atomic_snapshot_established": False,
        "production_approval": False,
    }
    lfs_attestation = {
        **attestation_payload,
        "attestation_sha256": digest(attestation_payload),
    }
    graph_manifest = build_graph_snapshot(
        source_manifest=source_manifest,
        graph=graph,
        evidence_report=evidence_report,
        represented_paths={"src/a.py"},
        file_hashes={"src/a.py": source_sha},
        evidence_index_status="complete",
        lfs_attestation=lfs_attestation,
    )
    snapshot = RepositorySnapshot({"src/a.py": source_bytes})
    return source_manifest, graph_manifest, snapshot


class AE32CAE29BridgeTests(unittest.TestCase):
    def test_public_ae29_package_exports_deterministic_bridge(self):
        from audit_engine.semantic_audit import ae29

        self.assertEqual(ae29.AE32C_HANDOFF_SCHEMA, "ae29/ae32c-finding-handoff/v1")
        self.assertIs(ae29.build_ae32c_finding_handoff, build_ae32c_finding_handoff)
        self.assertIs(ae29.verify_ae32c_finding_handoff, verify_ae32c_finding_handoff)

    def test_handoff_binds_source_graph_ledger_and_ae29_projection(self):
        source, graph, snapshot = _fixture()
        finding_id = graph["finding_ledger"]["findings"][0]["finding_id"]

        result = build_ae32c_finding_handoff(source, graph, snapshot, [finding_id])
        handoff = result["handoff"]

        self.assertEqual(handoff["source"]["source_snapshot_id"], source["source_snapshot_id"])
        self.assertEqual(handoff["graph"]["graph_snapshot_id"], graph["graph_snapshot_id"])
        self.assertEqual(handoff["finding_ledger"]["ledger_sha256"], graph["finding_ledger_sha256"])
        self.assertEqual(handoff["ae29_projection"]["snapshot_sha256"], snapshot.snapshot_sha256)
        self.assertEqual(handoff["ae29_projection"]["snapshot_scope"], "BOUNDED_SUBSET_OF_VERIFIED_SOURCE_TREE")
        self.assertFalse(handoff["authority"]["repository_snapshot_completeness_established"])
        self.assertFalse(handoff["authority"]["semantic_truth_established"])
        self.assertFalse(handoff["authority"]["remediation_authorized"])
        self.assertEqual(result["ae29_audit_report"]["snapshot_sha256"], snapshot.snapshot_sha256)
        self.assertEqual(result["ae29_audit_report"]["findings"][0]["finding_id"], finding_id)

    def test_handoff_replays_from_primary_inputs_and_rejects_tampering(self):
        source, graph, snapshot = _fixture()
        finding_id = graph["finding_ledger"]["findings"][0]["finding_id"]
        result = build_ae32c_finding_handoff(source, graph, snapshot, [finding_id])

        verified = verify_ae32c_finding_handoff(
            source, graph, snapshot, result["handoff"], result["ae29_audit_report"]
        )
        self.assertTrue(verified["valid"])

        tampered = copy.deepcopy(result["handoff"])
        tampered["source"]["source_snapshot_id"] = "f" * 64
        with self.assertRaisesRegex(AE32CBridgeError, "handoff_digest_or_schema_invalid"):
            verify_ae32c_finding_handoff(
                source, graph, snapshot, tampered, result["ae29_audit_report"]
            )

    def test_handoff_rejects_source_manifest_that_does_not_match_graph_snapshot(self):
        source, graph, snapshot = _fixture()
        changed = copy.deepcopy(source)
        changed["source"]["commit_oid"] = "e" * 40
        changed["source_snapshot_id"] = digest(changed["source"])
        changed["manifest_sha256"] = digest({
            key: value for key, value in changed.items() if key != "manifest_sha256"
        })
        with self.assertRaisesRegex(
            AE32CBridgeError, "source_snapshot_identity_mismatch|source_commit_identity_mismatch"
        ):
            build_ae32c_finding_handoff(
                changed, graph, snapshot,
                [graph["finding_ledger"]["findings"][0]["finding_id"]],
            )

    def test_handoff_rejects_snapshot_bytes_that_differ_from_source_inventory(self):
        source, graph, _ = _fixture()
        changed = RepositorySnapshot({"src/a.py": b"changed bytes\n"})
        with self.assertRaisesRegex(AE32CBridgeError, "source_digest_mismatch"):
            build_ae32c_finding_handoff(
                source, graph, changed,
                [graph["finding_ledger"]["findings"][0]["finding_id"]],
            )

    def test_handoff_rejects_bounded_snapshot_missing_target_evidence(self):
        source, graph, _ = _fixture()
        readme = source["source_inventory"]["entries"][0]
        snapshot = RepositorySnapshot({"README.md": b"Repository fixture.\n"})
        finding_id = graph["finding_ledger"]["findings"][0]["finding_id"]
        self.assertEqual(readme["content_sha256"], hashlib.sha256(snapshot.files["README.md"]).hexdigest())
        with self.assertRaisesRegex(AE32CBridgeError, "ae29_snapshot_missing_finding_evidence"):
            build_ae32c_finding_handoff(source, graph, snapshot, [finding_id])

    def test_handoff_rejects_absence_finding_that_is_abstained(self):
        source, graph, snapshot = _fixture("AE32A-NO-TOOL-LOOP")
        finding = graph["finding_ledger"]["findings"][0]
        self.assertEqual(finding["claim_status"], "ABSTAIN")
        with self.assertRaisesRegex(AE32CBridgeError, "target_finding_not_evidence_bound"):
            build_ae32c_finding_handoff(source, graph, snapshot, [finding["finding_id"]])

    def test_handoff_rejects_unknown_or_duplicate_target_ids(self):
        source, graph, snapshot = _fixture()
        finding_id = graph["finding_ledger"]["findings"][0]["finding_id"]
        with self.assertRaisesRegex(AE32CBridgeError, "target_finding_not_in_ledger"):
            build_ae32c_finding_handoff(source, graph, snapshot, ["f" * 64])
        with self.assertRaisesRegex(AE32CBridgeError, "target_finding_ids_duplicate"):
            build_ae32c_finding_handoff(source, graph, snapshot, [finding_id, finding_id])

    def test_handoff_rejects_graph_manifest_tampering(self):
        source, graph, snapshot = _fixture()
        tampered = copy.deepcopy(graph)
        tampered["coverage_sha256"] = "f" * 64
        finding_id = graph["finding_ledger"]["findings"][0]["finding_id"]
        with self.assertRaisesRegex(AE32CBridgeError, "upstream_manifest_verification_failed"):
            build_ae32c_finding_handoff(source, tampered, snapshot, [finding_id])

    def test_handoff_rejects_snapshot_paths_outside_the_git_tree(self):
        source, graph, snapshot = _fixture()
        expanded = RepositorySnapshot({
            **snapshot.files,
            "uncommitted.py": b"not in the source tree\n",
        })
        finding_id = graph["finding_ledger"]["findings"][0]["finding_id"]
        with self.assertRaisesRegex(AE32CBridgeError, "snapshot_path_not_in_source_inventory"):
            build_ae32c_finding_handoff(source, graph, expanded, [finding_id])


if __name__ == "__main__":
    unittest.main()
