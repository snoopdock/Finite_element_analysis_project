"""Independent verifier for graph snapshot v2 and finding-ledger rebinding.

This module intentionally does not import the v2 builder. It independently
replays the verified projection, recomputes child identity and rebinds the
finding ledger from the original finding records.
"""
from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonicalize_graph
from audit_engine.semantic_audit.ae32c.projection_input import (
    PROJECTION_CONTRACT_VERSION, canonical_digest,
)
from audit_engine.semantic_audit.ae32c.typed_observation_projection_verifier import (
    verify_typed_observation_projection,
)
GRAPH_SNAPSHOT_V2_SCHEMA = "ae32c/graph-snapshot-manifest/v2"
GRAPH_SNAPSHOT_V2_IDENTITY_SCHEMA = "ae32c/graph-snapshot-identity/v2"
GRAPH_SNAPSHOT_V2_BUILDER = "ae32c/graph-snapshot-builder/v2"
GRAPH_SNAPSHOT_V2_CONTRACT = "ae32c/verified-projection-child-snapshot/v1"
FINDING_LEDGER_REBINDING_SCHEMA = "ae32c/finding-ledger-rebinding/v1"
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import EpistemicCoverageManifest
from audit_engine.semantic_audit.epistemic.rule_coverage import RuleCoveragePlan
from audit_engine.semantic_audit.epistemic.source_reader import SourceReader
from audit_engine.semantic_audit.ae32c.rule_contracts import (
    build_finding_ledger, rule_registry, verify_finding_ledger,
)
from tools.ae32c_graph_snapshot import verify_graph_manifest


class GraphSnapshotV2VerificationError(ValueError):
    """The v2 child snapshot or its finding-ledger lineage is invalid."""


@dataclass(frozen=True)
class GraphSnapshotV2Verification:
    manifest: Mapping[str, Any]


def _stable_ledger_records(ledger: Mapping[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            key: copy.deepcopy(value)
            for key, value in finding.items()
            if key not in {"finding_id", "graph_snapshot_id"}
        }
        for finding in ledger.get("findings", [])
    ]


def _content_digest(graph: Mapping[str, Any], graph_schema_version: str) -> str:
    return canonical_digest({
        "graph_schema_version": graph_schema_version,
        "nodes": graph["nodes"],
        "edges": graph["edges"],
    })


def verify_graph_snapshot_v2(
    *, manifest: Mapping[str, Any], envelope: Mapping[str, Any],
    base_graph: Any, base_graph_manifest: Mapping[str, Any],
    projected_graph: Any, projection_manifest: Mapping[str, Any],
    source_manifest: Mapping[str, Any], claim: AssuranceClaim,
    plan: RuleCoveragePlan, coverage_manifest: EpistemicCoverageManifest,
    inventory: Mapping[str, Any], execution_report: Mapping[str, Any],
    typed_observation_bundle: Mapping[str, Any], source_reader: SourceReader,
    evidence_report: Mapping[str, Any],
) -> GraphSnapshotV2Verification:
    """Independently verify the child snapshot, coverage, LFS and ledger lineage."""
    tracked = (
        manifest, envelope, base_graph, base_graph_manifest, projected_graph,
        projection_manifest, source_manifest, claim, plan, coverage_manifest,
        inventory, execution_report, typed_observation_bundle, evidence_report,
    )
    before = copy.deepcopy(tracked)
    try:
        verify_graph_manifest(dict(base_graph_manifest))
        projection_check = verify_typed_observation_projection(
            envelope=envelope, base_graph=base_graph,
            base_graph_manifest=base_graph_manifest,
            projected_graph=projected_graph,
            projection_manifest=projection_manifest,
            source_manifest=source_manifest, claim=claim, plan=plan,
            coverage_manifest=coverage_manifest, inventory=inventory,
            execution_report=execution_report,
            typed_observation_bundle=typed_observation_bundle,
            source_reader=source_reader,
        )
        projected = canonicalize_graph(projected_graph)
    except Exception as exc:
        raise GraphSnapshotV2VerificationError(
            "v2_parent_or_projection_replay_failed:" + type(exc).__name__
        ) from exc

    source_id = source_manifest.get("source_snapshot_id")
    if source_id != base_graph_manifest.get("source_snapshot_id"):
        raise GraphSnapshotV2VerificationError("v2_source_parent_binding_mismatch")
    parent_ledger = base_graph_manifest.get("finding_ledger")
    if not isinstance(parent_ledger, Mapping):
        raise GraphSnapshotV2VerificationError("v2_parent_ledger_missing")
    try:
        verify_finding_ledger(parent_ledger)
    except Exception as exc:
        raise GraphSnapshotV2VerificationError("v2_parent_ledger_invalid") from exc
    if (
        parent_ledger.get("source_snapshot_id") != source_id
        or parent_ledger.get("graph_snapshot_id") != base_graph_manifest.get("graph_snapshot_id")
    ):
        raise GraphSnapshotV2VerificationError("v2_parent_ledger_binding_mismatch")

    findings = evidence_report.get("findings")
    if not isinstance(findings, list):
        raise GraphSnapshotV2VerificationError("v2_original_findings_invalid")
    coverage = copy.deepcopy(base_graph_manifest.get("coverage"))
    coverage_sha = base_graph_manifest.get("coverage_sha256")
    if not isinstance(coverage, Mapping) or canonical_digest(coverage) != coverage_sha:
        raise GraphSnapshotV2VerificationError("v2_parent_coverage_invalid")
    lfs = copy.deepcopy(base_graph_manifest.get("lfs_attestation"))
    if not isinstance(lfs, Mapping):
        raise GraphSnapshotV2VerificationError("v2_parent_lfs_missing")
    if canonical_digest({key: value for key, value in lfs.items() if key != "attestation_sha256"}) != lfs.get("attestation_sha256"):
        raise GraphSnapshotV2VerificationError("v2_parent_lfs_digest_invalid")
    if coverage.get("lfs_payloads", {}).get("attestation_sha256") != lfs.get("attestation_sha256"):
        raise GraphSnapshotV2VerificationError("v2_lfs_coverage_binding_mismatch")

    schema_version = base_graph_manifest.get("builder", {}).get("graph_schema_version")
    if not isinstance(schema_version, str) or not schema_version:
        raise GraphSnapshotV2VerificationError("v2_graph_schema_missing")
    content_sha = _content_digest(projected, schema_version)
    builder = {
        "name": GRAPH_SNAPSHOT_V2_BUILDER,
        "projection_contract_version": GRAPH_SNAPSHOT_V2_CONTRACT,
        "graph_schema_version": schema_version,
        "parent_builder_descriptor_sha256": canonical_digest(base_graph_manifest["builder"]),
        "python_runtime": base_graph_manifest["builder"].get("python_runtime"),
    }
    source = source_manifest.get("source", {})
    identity = {
        "schema": GRAPH_SNAPSHOT_V2_IDENTITY_SCHEMA,
        "source_snapshot_id": source_id,
        "source_commit_oid": source.get("commit_oid"),
        "source_root_tree_oid": source.get("root_tree_oid"),
        "source_inventory_sha256": source_manifest.get("source_inventory", {}).get("sha256"),
        "builder": builder,
        "graph_schema_version": schema_version,
        "graph_content_sha256": content_sha,
        "coverage_sha256": coverage_sha,
        "lfs_attestation_sha256": lfs.get("attestation_sha256"),
        "parent_graph_snapshot_id": base_graph_manifest.get("graph_snapshot_id"),
        "parent_finding_ledger_sha256": parent_ledger.get("ledger_sha256"),
        "projection_input_id": projection_check.manifest.get("projection_input_id"),
        "projection_id": projection_check.manifest.get("projection_id"),
        "projection_verification_id": projection_check.manifest.get("verification_id"),
        "projection_contract_version": PROJECTION_CONTRACT_VERSION,
        "projection_policy_sha256": projection_manifest.get("projection_policy_sha256"),
    }
    child_snapshot_id = canonical_digest(identity)
    graph_ref = {
        "graph_snapshot_id": child_snapshot_id,
        "source_snapshot_id": source_id,
        "coverage": coverage,
    }
    try:
        child_ledger = build_finding_ledger(
            findings, source_manifest, graph_ref, projected, rule_registry(),
        )
        verify_finding_ledger(child_ledger)
    except Exception as exc:
        raise GraphSnapshotV2VerificationError("v2_child_ledger_replay_failed:" + type(exc).__name__) from exc

    if child_ledger.get("source_snapshot_id") != source_id or child_ledger.get("graph_snapshot_id") != child_snapshot_id:
        raise GraphSnapshotV2VerificationError("v2_child_ledger_binding_mismatch")
    if child_ledger.get("rule_registry_sha256") != parent_ledger.get("rule_registry_sha256"):
        raise GraphSnapshotV2VerificationError("v2_rule_registry_changed")
    if child_ledger.get("finding_count") != parent_ledger.get("finding_count"):
        raise GraphSnapshotV2VerificationError("v2_finding_count_changed")
    if _stable_ledger_records(child_ledger) != _stable_ledger_records(parent_ledger):
        raise GraphSnapshotV2VerificationError("v2_finding_records_changed")

    rebinding_payload = {
        "schema": FINDING_LEDGER_REBINDING_SCHEMA,
        "source_snapshot_id": source_id,
        "parent_graph_snapshot_id": base_graph_manifest.get("graph_snapshot_id"),
        "parent_finding_ledger_sha256": parent_ledger.get("ledger_sha256"),
        "child_graph_snapshot_id": child_snapshot_id,
        "child_finding_ledger_sha256": child_ledger.get("ledger_sha256"),
        "projection_id": projection_check.manifest.get("projection_id"),
        "projection_verification_id": projection_check.manifest.get("verification_id"),
        "reason": "verified_typed_observation_projection_changed_graph_content",
    }
    rebinding = {**rebinding_payload, "rebinding_id": canonical_digest(rebinding_payload)}
    expected = {
        "manifest_schema": GRAPH_SNAPSHOT_V2_SCHEMA,
        "status": "DERIVED_FROM_VERIFIED_BASE",
        "graph_snapshot_id": child_snapshot_id,
        "source_snapshot_id": source_id,
        "source": {
            "repository": source.get("repository"),
            "commit_oid": source.get("commit_oid"),
            "root_tree_oid": source.get("root_tree_oid"),
            "source_inventory_sha256": source_manifest.get("source_inventory", {}).get("sha256"),
        },
        "builder": builder,
        "graph": {
            "node_count": len(projected["nodes"]),
            "edge_count": len(projected["edges"]),
            "content_sha256": content_sha,
        },
        "coverage": coverage,
        "coverage_sha256": coverage_sha,
        "lfs_attestation": lfs,
        "identity": identity,
        "parent": {
            "graph_snapshot_id": base_graph_manifest.get("graph_snapshot_id"),
            "manifest_sha256": base_graph_manifest.get("manifest_sha256"),
            "finding_ledger_sha256": parent_ledger.get("ledger_sha256"),
        },
        "projection_verification": projection_check.manifest,
        "finding_ledger": child_ledger,
        "finding_ledger_sha256": child_ledger["ledger_sha256"],
        "rule_registry_sha256": child_ledger["rule_registry_sha256"],
        "finding_ledger_rebinding": rebinding,
        "authority": {
            "graph_is_derived_from_verified_source": True,
            "graph_is_canonical_repository_authority": False,
            "parent_graph_immutable": True,
            "source_coverage_denominator_preserved": True,
            "lfs_attestation_preserved": True,
            "finding_ledger_rebound": True,
            "semantic_acceptance_established": False,
            "publication_authorized": False,
            "persistence_authorized": False,
            "repair_authorized": False,
            "production_approval": False,
        },
    }
    expected["manifest_sha256"] = canonical_digest(expected)
    if not isinstance(manifest, Mapping) or dict(manifest) != expected:
        raise GraphSnapshotV2VerificationError("v2_manifest_semantic_replay_mismatch")

    if tuple(copy.deepcopy(tracked)) != before:
        raise GraphSnapshotV2VerificationError("v2_verification_input_mutation_detected")

    result_payload = {
        "schema": "ae32c/graph-snapshot-v2-verification/v1",
        "graph_snapshot_id": child_snapshot_id,
        "manifest_sha256": expected["manifest_sha256"],
        "parent_graph_snapshot_id": base_graph_manifest.get("graph_snapshot_id"),
        "parent_finding_ledger_sha256": parent_ledger.get("ledger_sha256"),
        "child_finding_ledger_sha256": child_ledger.get("ledger_sha256"),
        "projection_verification_id": projection_check.manifest.get("verification_id"),
        "coverage_sha256_preserved": True,
        "lfs_attestation_preserved": True,
        "finding_set_preserved": True,
        "semantic_acceptance_established": False,
        "publication_authorized": False,
    }
    return GraphSnapshotV2Verification(
        manifest={**result_payload, "verification_id": canonical_digest(result_payload)}
    )
