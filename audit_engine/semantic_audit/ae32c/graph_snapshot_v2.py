"""Opt-in graph snapshot v2 builder for independently verified projections.

The v1 snapshot builder remains untouched. This module creates a detached
child snapshot whose identity binds the v1 parent, the projected graph and the
independent M7.5.42v verification result.
"""
from __future__ import annotations

import copy
from collections.abc import Mapping
from typing import Any

from audit_engine.semantic_audit.ae32c.graph_canonicalization import (
    canonicalize_graph,
)
from audit_engine.semantic_audit.ae32c.projection_input import (
    PROJECTION_CONTRACT_VERSION, canonical_digest,
)
from audit_engine.semantic_audit.ae32c.typed_observation_projection_verifier import (
    verify_typed_observation_projection,
)
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import EpistemicCoverageManifest
from audit_engine.semantic_audit.epistemic.rule_coverage import RuleCoveragePlan
from audit_engine.semantic_audit.epistemic.source_reader import SourceReader
from audit_engine.semantic_audit.ae32c.rule_contracts import (
    build_finding_ledger, rule_registry, verify_finding_ledger,
)
from tools.ae32c_graph_snapshot import verify_graph_manifest

GRAPH_SNAPSHOT_V2_SCHEMA = "ae32c/graph-snapshot-manifest/v2"
GRAPH_SNAPSHOT_V2_IDENTITY_SCHEMA = "ae32c/graph-snapshot-identity/v2"
GRAPH_SNAPSHOT_V2_BUILDER = "ae32c/graph-snapshot-builder/v2"
GRAPH_SNAPSHOT_V2_CONTRACT = "ae32c/verified-projection-child-snapshot/v1"
FINDING_LEDGER_REBINDING_SCHEMA = "ae32c/finding-ledger-rebinding/v1"


class GraphSnapshotV2Error(ValueError):
    """A projected child graph snapshot cannot be constructed safely."""


def _stable_findings(ledger: Mapping[str, Any]) -> list[dict[str, Any]]:
    stable = []
    for finding in ledger.get("findings", []):
        stable.append({
            key: copy.deepcopy(value)
            for key, value in finding.items()
            if key not in {"finding_id", "graph_snapshot_id"}
        })
    return stable


def _graph_content_digest(graph: Mapping[str, Any], graph_schema_version: str) -> str:
    return canonical_digest({
        "graph_schema_version": graph_schema_version,
        "nodes": graph["nodes"],
        "edges": graph["edges"],
    })


def build_graph_snapshot_v2(
    *, envelope: Mapping[str, Any], base_graph: Any,
    base_graph_manifest: Mapping[str, Any], projected_graph: Any,
    projection_manifest: Mapping[str, Any], source_manifest: Mapping[str, Any],
    claim: AssuranceClaim, plan: RuleCoveragePlan,
    coverage_manifest: EpistemicCoverageManifest,
    inventory: Mapping[str, Any], execution_report: Mapping[str, Any],
    typed_observation_bundle: Mapping[str, Any], source_reader: SourceReader,
    evidence_report: Mapping[str, Any],
) -> dict[str, Any]:
    """Build a v2 child snapshot after independently verifying its graph delta.

    Coverage and LFS attestations are inherited byte-for-byte from the v1
    parent. The source denominator is not recomputed or modified here.
    """
    try:
        verify_graph_manifest(dict(base_graph_manifest))
        verification = verify_typed_observation_projection(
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
        canonical_projected = canonicalize_graph(projected_graph)
    except Exception as exc:
        raise GraphSnapshotV2Error("v2_parent_or_projection_verification_failed:" + type(exc).__name__) from exc

    source_id = source_manifest.get("source_snapshot_id")
    if source_id != base_graph_manifest.get("source_snapshot_id"):
        raise GraphSnapshotV2Error("v2_source_snapshot_parent_mismatch")
    parent_ledger = base_graph_manifest.get("finding_ledger")
    if not isinstance(parent_ledger, Mapping):
        raise GraphSnapshotV2Error("v2_parent_finding_ledger_missing")
    try:
        verify_finding_ledger(parent_ledger)
    except Exception as exc:
        raise GraphSnapshotV2Error("v2_parent_finding_ledger_invalid") from exc
    if (
        parent_ledger.get("source_snapshot_id") != source_id
        or parent_ledger.get("graph_snapshot_id") != base_graph_manifest.get("graph_snapshot_id")
    ):
        raise GraphSnapshotV2Error("v2_parent_finding_ledger_binding_mismatch")

    findings = evidence_report.get("findings")
    if not isinstance(findings, list):
        raise GraphSnapshotV2Error("v2_original_finding_records_invalid")

    parent_coverage = copy.deepcopy(base_graph_manifest.get("coverage"))
    parent_coverage_sha = base_graph_manifest.get("coverage_sha256")
    if not isinstance(parent_coverage, Mapping) or canonical_digest(parent_coverage) != parent_coverage_sha:
        raise GraphSnapshotV2Error("v2_parent_coverage_digest_invalid")
    parent_lfs = copy.deepcopy(base_graph_manifest.get("lfs_attestation"))
    if not isinstance(parent_lfs, Mapping):
        raise GraphSnapshotV2Error("v2_parent_lfs_attestation_missing")
    if canonical_digest({k: v for k, v in parent_lfs.items() if k != "attestation_sha256"}) != parent_lfs.get("attestation_sha256"):
        raise GraphSnapshotV2Error("v2_parent_lfs_attestation_digest_invalid")
    coverage_lfs = parent_coverage.get("lfs_payloads", {})
    if coverage_lfs.get("attestation_sha256") != parent_lfs.get("attestation_sha256"):
        raise GraphSnapshotV2Error("v2_parent_lfs_coverage_binding_mismatch")

    graph_schema_version = base_graph_manifest.get("builder", {}).get("graph_schema_version")
    if not isinstance(graph_schema_version, str) or not graph_schema_version:
        raise GraphSnapshotV2Error("v2_graph_schema_version_missing")
    projected_content_sha = _graph_content_digest(canonical_projected, graph_schema_version)
    builder = {
        "name": GRAPH_SNAPSHOT_V2_BUILDER,
        "projection_contract_version": GRAPH_SNAPSHOT_V2_CONTRACT,
        "graph_schema_version": graph_schema_version,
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
        "graph_schema_version": graph_schema_version,
        "graph_content_sha256": projected_content_sha,
        "coverage_sha256": parent_coverage_sha,
        "lfs_attestation_sha256": parent_lfs.get("attestation_sha256"),
        "parent_graph_snapshot_id": base_graph_manifest.get("graph_snapshot_id"),
        "parent_finding_ledger_sha256": parent_ledger.get("ledger_sha256"),
        "projection_input_id": verification.manifest.get("projection_input_id"),
        "projection_id": verification.manifest.get("projection_id"),
        "projection_verification_id": verification.manifest.get("verification_id"),
        "projection_contract_version": PROJECTION_CONTRACT_VERSION,
        "projection_policy_sha256": projection_manifest.get("projection_policy_sha256"),
    }
    graph_snapshot_id = canonical_digest(identity)
    graph_ref = {
        "graph_snapshot_id": graph_snapshot_id,
        "source_snapshot_id": source_id,
        "coverage": parent_coverage,
    }
    try:
        child_ledger = build_finding_ledger(
            findings, source_manifest, graph_ref, canonical_projected, rule_registry(),
        )
        verify_finding_ledger(child_ledger)
    except Exception as exc:
        raise GraphSnapshotV2Error("v2_child_finding_ledger_build_failed:" + type(exc).__name__) from exc

    if child_ledger.get("source_snapshot_id") != source_id or child_ledger.get("graph_snapshot_id") != graph_snapshot_id:
        raise GraphSnapshotV2Error("v2_child_finding_ledger_binding_mismatch")
    if child_ledger.get("rule_registry_sha256") != parent_ledger.get("rule_registry_sha256"):
        raise GraphSnapshotV2Error("v2_finding_ledger_registry_changed")
    if child_ledger.get("finding_count") != parent_ledger.get("finding_count"):
        raise GraphSnapshotV2Error("v2_finding_set_changed")
    if _stable_findings(child_ledger) != _stable_findings(parent_ledger):
        raise GraphSnapshotV2Error("v2_finding_content_changed_during_rebinding")

    rebinding_payload = {
        "schema": FINDING_LEDGER_REBINDING_SCHEMA,
        "source_snapshot_id": source_id,
        "parent_graph_snapshot_id": base_graph_manifest.get("graph_snapshot_id"),
        "parent_finding_ledger_sha256": parent_ledger.get("ledger_sha256"),
        "child_graph_snapshot_id": graph_snapshot_id,
        "child_finding_ledger_sha256": child_ledger.get("ledger_sha256"),
        "projection_id": verification.manifest.get("projection_id"),
        "projection_verification_id": verification.manifest.get("verification_id"),
        "reason": "verified_typed_observation_projection_changed_graph_content",
    }
    rebinding = {**rebinding_payload, "rebinding_id": canonical_digest(rebinding_payload)}

    result = {
        "manifest_schema": GRAPH_SNAPSHOT_V2_SCHEMA,
        "status": "DERIVED_FROM_VERIFIED_BASE",
        "graph_snapshot_id": graph_snapshot_id,
        "source_snapshot_id": source_id,
        "source": {
            "repository": source.get("repository"),
            "commit_oid": source.get("commit_oid"),
            "root_tree_oid": source.get("root_tree_oid"),
            "source_inventory_sha256": source_manifest.get("source_inventory", {}).get("sha256"),
        },
        "builder": builder,
        "graph": {
            "node_count": len(canonical_projected["nodes"]),
            "edge_count": len(canonical_projected["edges"]),
            "content_sha256": projected_content_sha,
        },
        "coverage": parent_coverage,
        "coverage_sha256": parent_coverage_sha,
        "lfs_attestation": parent_lfs,
        "identity": identity,
        "parent": {
            "graph_snapshot_id": base_graph_manifest.get("graph_snapshot_id"),
            "manifest_sha256": base_graph_manifest.get("manifest_sha256"),
            "finding_ledger_sha256": parent_ledger.get("ledger_sha256"),
        },
        "projection_verification": verification.manifest,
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
    result["manifest_sha256"] = canonical_digest(result)
    return result
