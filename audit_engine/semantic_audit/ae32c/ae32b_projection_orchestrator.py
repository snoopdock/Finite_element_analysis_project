"""Explicit two-phase orchestration for installing verified AE-32C projections in AE-32B.

The preparation phase binds the caller's claim and rule selection to the exact
deferred AE-32B base graph. The installation phase requires an explicit
coverage assessment manifest and then performs extraction, projection,
independent verification, v2 snapshot construction and atomic installation.
"""
from __future__ import annotations

import copy
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from audit_engine.semantic_audit.ae32c.projection_input import (
    canonical_digest, build_projection_input_envelope,
)
from audit_engine.semantic_audit.ae32c.typed_observation_projection import (
    project_typed_observations,
)
from audit_engine.semantic_audit.ae32c.graph_snapshot_v2 import (
    build_graph_snapshot_v2,
)
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import EpistemicCoverageManifest
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    RuleCoveragePlan, derive_rule_coverage_plan,
)
from audit_engine.semantic_audit.epistemic.source_inventory import (
    build_source_extractor_inventory,
)
from audit_engine.semantic_audit.epistemic.extractor_execution import (
    build_extractor_execution_report,
)
from audit_engine.semantic_audit.epistemic.typed_evidence import (
    derive_typed_evidence_observations,
)
from audit_engine.semantic_audit.ae32c.lfs_payload_verifier import verify_lfs_payloads
from tools.ae32c_graph_snapshot import build_graph_snapshot, verify_graph_manifest


class AE32BProjectionOrchestrationError(ValueError):
    """The explicit AE-32B/AE-32C orchestration contract is not satisfied."""


@dataclass(frozen=True)
class AE32BProjectionPreparation:
    tools: Any
    base_graph: Any
    source_manifest: Mapping[str, Any]
    source_reader: Any
    claim: AssuranceClaim
    rule_ids: tuple[str, ...]
    python_runtime: str
    lfs_attestation: Mapping[str, Any]
    base_graph_manifest: Mapping[str, Any]
    plan: RuleCoveragePlan


@dataclass(frozen=True)
class AE32BProjectionInstallation:
    base_graph_manifest: Mapping[str, Any]
    plan: RuleCoveragePlan
    coverage_manifest: EpistemicCoverageManifest
    source_manifest: Mapping[str, Any]
    source_reader: Any
    claim: AssuranceClaim
    base_graph: Any
    envelope: Mapping[str, Any]
    inventory: Mapping[str, Any]
    execution_report: Mapping[str, Any]
    typed_observation_bundle: Mapping[str, Any]
    projection_manifest: Mapping[str, Any]
    v2_manifest: Mapping[str, Any]
    installation_verification: Mapping[str, Any]
    dossier: Mapping[str, Any]


def _require_deferred_tools(tools: Any) -> None:
    if (
        tools is None
        or getattr(tools, "_defer_graph_service", False) is not True
        or getattr(tools, "graph_service", None) is not None
        or getattr(tools, "graph_fingerprint", None) is not None
    ):
        raise AE32BProjectionOrchestrationError(
            "ae32b_tools_must_be_deferred_and_uninitialized"
        )


def prepare_ae32b_projection(
    tools: Any, *, source_manifest: Mapping[str, Any],
    source_reader: SourceReader, claim: AssuranceClaim,
    rule_ids: tuple[str, ...], python_runtime: str,
) -> AE32BProjectionPreparation:
    """Bind the claim and selected rules to the exact deferred AE-32B base graph.

    The caller must separately assess every derived obligation and create the
    EpistemicCoverageManifest before invoking the installation phase.
    """
    _require_deferred_tools(tools)
    if not isinstance(source_manifest, Mapping):
        raise AE32BProjectionOrchestrationError("source_manifest_invalid")
    if not isinstance(claim, AssuranceClaim):
        raise AE32BProjectionOrchestrationError("assurance_claim_invalid")
    if not isinstance(rule_ids, tuple) or not rule_ids:
        raise AE32BProjectionOrchestrationError("rule_ids_must_be_nonempty_tuple")
    if not isinstance(python_runtime, str) or not python_runtime.strip():
        raise AE32BProjectionOrchestrationError("python_runtime_required")
    source = source_manifest.get("source", {})
    commit_oid = source.get("commit_oid") if isinstance(source, Mapping) else None
    supplied_revision = getattr(tools, "source_revision", None)
    if supplied_revision is not None and supplied_revision != commit_oid:
        raise AE32BProjectionOrchestrationError("ae32b_source_revision_mismatch")
    if not isinstance(getattr(tools, "report", None), Mapping):
        raise AE32BProjectionOrchestrationError("ae32b_evidence_report_missing")
    if not isinstance(getattr(tools, "file_nodes", None), Mapping):
        raise AE32BProjectionOrchestrationError("ae32b_file_index_missing")
    if not isinstance(getattr(tools, "file_hashes", None), Mapping):
        raise AE32BProjectionOrchestrationError("ae32b_file_hash_index_missing")

    try:
        lfs_attestation = verify_lfs_payloads(source_reader)
        base_manifest = build_graph_snapshot(
            source_manifest=source_manifest,
            graph=tools.graph,
            evidence_report=tools.report,
            represented_paths=set(tools.file_nodes),
            file_hashes=dict(tools.file_hashes),
            python_runtime=python_runtime,
            lfs_attestation=lfs_attestation,
        )
        verify_graph_manifest(base_manifest)
        plan = derive_rule_coverage_plan(
            claim,
            source_snapshot_id=source_manifest["source_snapshot_id"],
            graph_snapshot_id=base_manifest["graph_snapshot_id"],
            rule_ids=rule_ids,
        )
    except Exception as exc:
        raise AE32BProjectionOrchestrationError(
            "ae32b_projection_preparation_failed:" + type(exc).__name__
        ) from exc

    return AE32BProjectionPreparation(
        tools=tools,
        base_graph=tools.graph,
        source_manifest=copy.deepcopy(dict(source_manifest)),
        source_reader=source_reader,
        claim=claim,
        rule_ids=tuple(rule_ids),
        python_runtime=python_runtime,
        lfs_attestation=copy.deepcopy(dict(lfs_attestation)),
        base_graph_manifest=copy.deepcopy(dict(base_manifest)),
        plan=plan,
    )


def install_prepared_ae32b_projection(
    preparation: AE32BProjectionPreparation, *,
    coverage_manifest: EpistemicCoverageManifest,
    scope_exclusions: Mapping[str, str] | None = None,
) -> AE32BProjectionInstallation:
    """Project, verify, rebind and atomically install a prepared v2 child graph."""
    if not isinstance(preparation, AE32BProjectionPreparation):
        raise AE32BProjectionOrchestrationError("projection_preparation_invalid")
    tools = preparation.tools
    _require_deferred_tools(tools)
    if tools.graph is not preparation.base_graph:
        raise AE32BProjectionOrchestrationError("ae32b_base_graph_object_changed")
    if not isinstance(coverage_manifest, EpistemicCoverageManifest):
        raise AE32BProjectionOrchestrationError("epistemic_coverage_manifest_required")
    if scope_exclusions is None:
        scope_exclusions = {}
    if not isinstance(scope_exclusions, Mapping):
        raise AE32BProjectionOrchestrationError("scope_exclusions_invalid")
    if any(
        not isinstance(path, str) or not path
        or not isinstance(reason, str) or not reason
        for path, reason in scope_exclusions.items()
    ):
        raise AE32BProjectionOrchestrationError("scope_exclusions_must_be_explicit_path_reason_pairs")

    try:
        inventory = build_source_extractor_inventory(
            preparation.source_manifest,
            scope_exclusions=dict(scope_exclusions),
        )
        execution_report = build_extractor_execution_report(
            preparation.source_manifest, inventory,
            source_reader=preparation.source_reader,
        )
        typed_bundle = derive_typed_evidence_observations(
            plan=preparation.plan,
            inventory=inventory,
            execution_report=execution_report,
            source_reader=preparation.source_reader,
        )
        projection_inputs = {
            "base_graph": preparation.base_graph,
            "base_graph_manifest": preparation.base_graph_manifest,
            "source_manifest": preparation.source_manifest,
            "claim": preparation.claim,
            "plan": preparation.plan,
            "coverage_manifest": coverage_manifest,
            "inventory": inventory,
            "execution_report": execution_report,
            "typed_observation_bundle": typed_bundle,
            "source_reader": preparation.source_reader,
        }
        envelope = build_projection_input_envelope(**projection_inputs)
        projection = project_typed_observations(
            envelope=envelope, **projection_inputs,
        )
        v2_manifest = build_graph_snapshot_v2(
            envelope=envelope,
            base_graph=preparation.base_graph,
            base_graph_manifest=preparation.base_graph_manifest,
            projected_graph=projection.graph,
            projection_manifest=projection.manifest,
            source_manifest=preparation.source_manifest,
            claim=preparation.claim,
            plan=preparation.plan,
            coverage_manifest=coverage_manifest,
            inventory=inventory,
            execution_report=execution_report,
            typed_observation_bundle=typed_bundle,
            source_reader=preparation.source_reader,
            evidence_report=tools.report,
        )
        installation_verification = tools.install_verified_graph_snapshot_v2(
            manifest=v2_manifest,
            envelope=envelope,
            base_graph_manifest=preparation.base_graph_manifest,
            projected_graph=projection.graph,
            projection_manifest=projection.manifest,
            source_manifest=preparation.source_manifest,
            claim=preparation.claim,
            plan=preparation.plan,
            coverage_manifest=coverage_manifest,
            inventory=inventory,
            execution_report=execution_report,
            typed_observation_bundle=typed_bundle,
            source_reader=preparation.source_reader,
        )
    except Exception as exc:
        raise AE32BProjectionOrchestrationError(
            "ae32b_verified_projection_installation_failed:" + type(exc).__name__
        ) from exc

    dossier_payload = {
        "schema": "ae32c/ae32b-projection-installation-dossier/v1",
        "source_snapshot_id": preparation.source_manifest["source_snapshot_id"],
        "base_graph_snapshot_id": preparation.base_graph_manifest["graph_snapshot_id"],
        "projection_input_id": envelope.get("projection_input_id"),
        "projection_id": projection.manifest.get("projection_id"),
        "projection_verification_id": installation_verification.get("verification_id"),
        "v2_graph_snapshot_id": v2_manifest.get("graph_snapshot_id"),
        "v2_manifest_sha256": v2_manifest.get("manifest_sha256"),
        "parent_finding_ledger_sha256": v2_manifest.get("parent", {}).get("finding_ledger_sha256"),
        "child_finding_ledger_sha256": v2_manifest.get("finding_ledger_sha256"),
        "final_graph_fingerprint": getattr(tools, "graph_fingerprint", None),
    }
    dossier = {
        **dossier_payload,
        "dossier_sha256": canonical_digest(dossier_payload),
    }
    return AE32BProjectionInstallation(
        base_graph_manifest=preparation.base_graph_manifest,
        plan=preparation.plan,
        coverage_manifest=coverage_manifest,
        source_manifest=preparation.source_manifest,
        source_reader=preparation.source_reader,
        claim=preparation.claim,
        base_graph=preparation.base_graph,
        envelope=envelope,
        inventory=inventory,
        execution_report=execution_report,
        typed_observation_bundle=typed_bundle,
        projection_manifest=projection.manifest,
        v2_manifest=v2_manifest,
        installation_verification=installation_verification,
        dossier=dossier,
    )
