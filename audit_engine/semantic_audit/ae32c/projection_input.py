"""Verified, source-bound input envelope for detached typed-observation projection.

This module validates inputs only. It does not mutate or project a graph.
"""
from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from audit_engine.semantic_audit.ae32c.graph_canonicalization import (
    GraphCanonicalizationError, canonical_bytes, canonicalize_graph,
)
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import EpistemicCoverageManifest
from audit_engine.semantic_audit.epistemic.extractor_execution import SOURCE_READER_SCHEMA
from audit_engine.semantic_audit.epistemic.rule_coverage import (
    RuleCoveragePlan, verify_rule_derived_manifest,
)
from audit_engine.semantic_audit.epistemic.source_reader import SourceReader
from audit_engine.semantic_audit.epistemic.typed_evidence import (
    SCHEMA as TYPED_BUNDLE_SCHEMA,
    verify_typed_evidence_observation_bundle,
)

ENVELOPE_SCHEMA = "ae32c/typed-observation-graph-projection-input/v1"
PROJECTION_CONTRACT_VERSION = "ae32c/typed-observation-graph-projection/v1"

# This is trusted deterministic policy, not caller- or model-selectable input.
PROJECTION_POLICY: dict[str, Any] = {
    "schema": "ae32c/typed-observation-projection-policy/v1",
    "policy_id": "ae32c-structural-observation-projection",
    "contract_version": PROJECTION_CONTRACT_VERSION,
    "supported_bundle_schemas": [TYPED_BUNDLE_SCHEMA],
    "supported_observation_schemas": ["ae32c/typed-evidence-observation/v1"],
    "accepted_observation_kinds": [
        "graph_import", "python_syntax_error", "scope_exclusion",
    ],
    "node_types": [
        "EvidenceObservation", "SourceOccurrence", "ExtractorCandidate",
        "ExtractionOutcome", "RuleObligation", "UnresolvedEvidenceGap",
        "ProjectionSourceSnapshot",
    ],
    "relations": [
        "HAS_SOURCE_OCCURRENCE", "LOCATED_AT", "PRODUCED_FROM",
        "EMITTED_BY", "RELEVANT_TO", "HAS_UNRESOLVED_EVIDENCE_GAP",
        "GAP_FOR",
    ],
    "prohibited_relations": [
        "SUPPORTS", "PROVES", "VERIFIED_BY", "SATISFIES",
        "ACCEPTED_AS_EVIDENCE",
    ],
    "epistemic_invariants": {
        "observation_status": "STRUCTURALLY_OBSERVED",
        "semantic_acceptance": "NOT_ESTABLISHED",
        "semantic_evidence_accepted_count": 0,
    },
    "identity": {
        "algorithm": "sha256",
        "encoding": "canonical-json-utf8-newline",
        "include_source_snapshot_id": True,
        "include_parent_record_identity": True,
        "truncated_ids_allowed": False,
    },
    "source_path_rules": {
        "represented_observation_requires_exact_file_node_and_content_sha256": True,
        "scope_exclusion_may_remain_unrepresented": True,
        "non_exclusion_without_file_node": "REJECT",
        "line_hash_must_replay_against_pinned_source_reader": True,
        "source_coverage_denominator_may_change": False,
    },
    "duplicate_policy": {
        "exact_replay": "IDEMPOTENT",
        "same_identity_different_content": "REJECT",
        "ambiguous_occurrence": "REJECT",
        "partial_graph_mutation": "FORBIDDEN",
    },
    "attribute_policy": {
        "observation": [
            "schema", "source_snapshot_id", "rule_obligation_ids", "evidence_kind",
            "producer_id", "producer_version", "extractor_id", "extractor_version",
            "candidate_id", "outcome_id", "source_path", "source_content_sha256",
            "source_line", "source_line_sha256", "observation_type",
            "structural_value", "status", "semantic_acceptance", "limitation",
            "evidence_observation_id",
        ],
        "source_occurrence": [
            "source_snapshot_id", "source_path", "source_content_sha256",
            "source_line", "source_line_sha256",
        ],
        "candidate": [
            "source_snapshot_id", "candidate_id", "extractor_id",
            "extractor_version", "source_path", "source_content_sha256",
        ],
        "outcome": [
            "source_snapshot_id", "candidate_id", "outcome_id", "status",
            "diagnostic_code",
        ],
        "rule_obligation": ["plan_sha256", "obligation_id"],
        "unresolved_gap": [
            "bundle_sha256", "evidence_kind", "status", "reason",
        ],
        "source_snapshot": ["source_snapshot_id"],
    },
}


class ProjectionInputEnvelopeError(ValueError):
    """A projection input envelope or one of its bound inputs is invalid."""


@dataclass(frozen=True)
class ProjectionInputVerification:
    projection_input_id: str
    source_snapshot_id: str
    base_graph_snapshot_id: str
    base_graph_content_sha256: str
    builder_descriptor_sha256: str
    typed_observation_bundle_sha256: str
    plan_sha256: str
    projection_policy_sha256: str
    source_reader_identity: Mapping[str, Any]
    typed_bundle_replay: Mapping[str, Any]


def canonical_digest(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def _require(condition: bool, code: str) -> None:
    if not condition:
        raise ProjectionInputEnvelopeError(code)


def _verified_source(source_manifest: Mapping[str, Any]) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
    if not isinstance(source_manifest, Mapping):
        raise ProjectionInputEnvelopeError("source_manifest_invalid")
    payload = {key: value for key, value in source_manifest.items() if key != "manifest_sha256"}
    _require(source_manifest.get("manifest_schema") == "ae32c/source-snapshot-manifest/v1",
             "source_manifest_schema_invalid")
    _require(source_manifest.get("status") == "VERIFIED"
             and isinstance(source_manifest.get("verification"), Mapping)
             and source_manifest["verification"].get("status") == "VERIFIED",
             "source_manifest_not_verified")
    _require(source_manifest.get("manifest_sha256") == canonical_digest(payload),
             "source_manifest_digest_mismatch")
    source = source_manifest.get("source")
    inventory = source_manifest.get("source_inventory")
    _require(isinstance(source, Mapping) and isinstance(inventory, Mapping),
             "source_manifest_identity_invalid")
    entries = inventory.get("entries")
    _require(isinstance(entries, list), "source_inventory_invalid")
    _require(inventory.get("entry_count") == len(entries)
             and inventory.get("sha256") == canonical_digest(entries),
             "source_inventory_digest_mismatch")
    _require(source.get("source_inventory_sha256") == inventory.get("sha256"),
             "source_inventory_source_binding_mismatch")
    _require(source_manifest.get("source_snapshot_id") == canonical_digest(source),
             "source_snapshot_identity_mismatch")
    _require(bool(source.get("commit_oid")) and bool(source.get("root_tree_oid")),
             "source_commit_or_tree_missing")
    return source, inventory


def _verified_base_graph(
    base_graph: Any, base_graph_manifest: Mapping[str, Any],
    source_manifest: Mapping[str, Any], source: Mapping[str, Any],
    source_inventory: Mapping[str, Any],
) -> tuple[dict[str, Any], str, dict[str, Any]]:
    # Reuse the v1 verifier so its coverage, LFS and finding-ledger checks remain authoritative.
    try:
        from tools.ae32c_graph_snapshot import (
            GRAPH_SCHEMA_VERSION, verify_graph_manifest,
        )
        verify_graph_manifest(dict(base_graph_manifest))
    except Exception as exc:
        raise ProjectionInputEnvelopeError(
            "base_graph_manifest_verification_failed:" + type(exc).__name__
        ) from exc

    try:
        canonical_graph = canonicalize_graph(base_graph)
    except GraphCanonicalizationError as exc:
        raise ProjectionInputEnvelopeError("base_graph_invalid:" + str(exc)) from exc

    builder = base_graph_manifest.get("builder")
    identity = base_graph_manifest.get("identity")
    graph_record = base_graph_manifest.get("graph")
    _require(isinstance(builder, Mapping) and isinstance(identity, Mapping)
             and isinstance(graph_record, Mapping), "base_graph_manifest_shape_invalid")
    _require(dict(builder) == identity.get("builder"),
             "base_graph_builder_descriptor_mismatch")
    required_builder_fields = {
        "name", "projection_contract_version", "graph_schema_version", "python_runtime",
    }
    _require(required_builder_fields.issubset(builder)
             and all(isinstance(builder.get(key), str) and builder.get(key)
                     for key in required_builder_fields),
             "base_graph_builder_descriptor_incomplete")
    _require(builder.get("graph_schema_version") == GRAPH_SCHEMA_VERSION,
             "base_graph_schema_version_mismatch")

    graph_payload = {
        "graph_schema_version": GRAPH_SCHEMA_VERSION,
        "nodes": canonical_graph["nodes"],
        "edges": canonical_graph["edges"],
    }
    graph_sha = canonical_digest(graph_payload)
    _require(graph_sha == graph_record.get("content_sha256")
             == identity.get("graph_content_sha256"),
             "base_graph_content_digest_mismatch")
    _require(graph_record.get("node_count") == len(canonical_graph["nodes"])
             and graph_record.get("edge_count") == len(canonical_graph["edges"]),
             "base_graph_count_mismatch")
    _require(base_graph_manifest.get("coverage_sha256") == identity.get("coverage_sha256"),
             "base_graph_coverage_identity_mismatch")
    _require(base_graph_manifest.get("lfs_attestation", {}).get("attestation_sha256")
             == identity.get("lfs_attestation_sha256"),
             "base_graph_lfs_identity_mismatch")
    base_source = base_graph_manifest.get("source", {})
    _require(base_graph_manifest.get("source_snapshot_id")
             == source_manifest.get("source_snapshot_id")
             and base_source.get("commit_oid") == source.get("commit_oid")
             and base_source.get("root_tree_oid") == source.get("root_tree_oid")
             and base_source.get("source_inventory_sha256") == source_inventory.get("sha256"),
             "base_graph_source_binding_mismatch")
    return canonical_graph, graph_sha, dict(builder)


def _validate_inputs(
    *, base_graph: Any, base_graph_manifest: Mapping[str, Any],
    source_manifest: Mapping[str, Any], claim: AssuranceClaim,
    plan: RuleCoveragePlan, coverage_manifest: EpistemicCoverageManifest,
    inventory: Mapping[str, Any], execution_report: Mapping[str, Any],
    typed_observation_bundle: Mapping[str, Any], source_reader: SourceReader,
) -> tuple[dict[str, Any], dict[str, Any], str, str, str, Mapping[str, Any], Mapping[str, Any]]:
    source, source_inventory = _verified_source(source_manifest)
    _require(isinstance(claim, AssuranceClaim) and isinstance(plan, RuleCoveragePlan),
             "claim_or_plan_type_invalid")
    _require(isinstance(coverage_manifest, EpistemicCoverageManifest),
             "coverage_manifest_type_invalid")
    _require(claim.source_snapshot_id == source_manifest.get("source_snapshot_id")
             == plan.source_snapshot_id
             == coverage_manifest.source_snapshot_id,
             "claim_plan_manifest_source_mismatch")
    try:
        verify_rule_derived_manifest(claim, plan, coverage_manifest)
    except Exception as exc:
        raise ProjectionInputEnvelopeError(
            "rule_coverage_plan_verification_failed:" + type(exc).__name__
        ) from exc

    _require(inventory.get("source_snapshot_id") == source_manifest.get("source_snapshot_id"),
             "inventory_source_snapshot_mismatch")
    _require(execution_report.get("source_snapshot_id") == source_manifest.get("source_snapshot_id"),
             "execution_source_snapshot_mismatch")
    _require(execution_report.get("inventory_sha256") == inventory.get("inventory_sha256"),
             "execution_inventory_binding_mismatch")
    _require(execution_report.get("schema") == SOURCE_READER_SCHEMA,
             "immutable_source_reader_execution_report_required")

    try:
        reader_identity = source_reader.snapshot_identity()
    except Exception as exc:
        raise ProjectionInputEnvelopeError("source_reader_identity_unavailable") from exc
    _require(isinstance(reader_identity, Mapping), "source_reader_identity_invalid")
    required_identity = {
        "schema": "ae32c/git-object-source/v1",
        "consistency_class": "IMMUTABLE_GIT_OBJECTS",
        "source_scope": "committed_tree_only",
        "source_snapshot_id": source_manifest.get("source_snapshot_id"),
        "commit_oid": source.get("commit_oid"),
        "root_tree_oid": source.get("root_tree_oid"),
        "object_hash_algorithm": source.get("commit_oid_algorithm"),
        "source_inventory_sha256": source_inventory.get("sha256"),
    }
    _require(all(reader_identity.get(key) == value for key, value in required_identity.items()),
             "source_reader_not_exact_immutable_git_object_provider")
    _require(execution_report.get("source_reader_identity") == dict(reader_identity),
             "execution_source_reader_identity_mismatch")

    canonical_graph, graph_sha, builder = _verified_base_graph(
        base_graph, base_graph_manifest, source_manifest, source, source_inventory,
    )
    _require(
        plan.graph_snapshot_id == base_graph_manifest.get("graph_snapshot_id"),
        "rule_coverage_plan_graph_snapshot_mismatch",
    )
    if typed_observation_bundle.get("schema") != TYPED_BUNDLE_SCHEMA:
        raise ProjectionInputEnvelopeError("typed_bundle_schema_invalid")
    observations = typed_observation_bundle.get("observations")
    _require(isinstance(observations, list), "typed_bundle_observations_invalid")
    expected_obligations = set(plan.expected_obligation_ids)
    for observation in observations:
        _require(isinstance(observation, Mapping)
                 and observation.get("schema") == "ae32c/typed-evidence-observation/v1",
                 "typed_observation_schema_invalid")
        _require(observation.get("evidence_kind") in PROJECTION_POLICY["accepted_observation_kinds"],
                 "typed_observation_kind_not_supported")
        _require(observation.get("status") == "STRUCTURALLY_OBSERVED"
                 and observation.get("semantic_acceptance") == "NOT_ESTABLISHED",
                 "typed_observation_epistemic_status_invalid")
        obligation_ids = observation.get("rule_obligation_ids")
        _require(isinstance(obligation_ids, list)
                 and set(obligation_ids).issubset(expected_obligations),
                 "typed_observation_references_unknown_obligation")
    summary = typed_observation_bundle.get("summary")
    _require(isinstance(summary, Mapping)
             and summary.get("semantic_evidence_accepted_count") == 0,
             "typed_bundle_semantic_acceptance_not_zero")

    try:
        replay = verify_typed_evidence_observation_bundle(
            typed_observation_bundle, plan=plan, source_manifest=source_manifest,
            inventory=inventory, execution_report=execution_report,
            source_reader=source_reader,
        )
    except Exception as exc:
        raise ProjectionInputEnvelopeError(
            "typed_bundle_semantic_replay_failed:" + type(exc).__name__
        ) from exc
    _require(replay.get("semantic_replay") is True
             and replay.get("semantic_evidence_accepted_count") == 0,
             "typed_bundle_semantic_replay_not_verified")
    return (canonical_graph, dict(reader_identity), graph_sha,
            builder["graph_schema_version"], builder["python_runtime"],
            dict(replay), builder)


def build_projection_input_envelope(
    *, base_graph: Any, base_graph_manifest: Mapping[str, Any],
    source_manifest: Mapping[str, Any], claim: AssuranceClaim,
    plan: RuleCoveragePlan, coverage_manifest: EpistemicCoverageManifest,
    inventory: Mapping[str, Any], execution_report: Mapping[str, Any],
    typed_observation_bundle: Mapping[str, Any], source_reader: SourceReader,
) -> dict[str, Any]:
    _validate_inputs(
        base_graph=base_graph, base_graph_manifest=base_graph_manifest,
        source_manifest=source_manifest, claim=claim, plan=plan,
        coverage_manifest=coverage_manifest, inventory=inventory,
        execution_report=execution_report,
        typed_observation_bundle=typed_observation_bundle,
        source_reader=source_reader,
    )
    source = source_manifest["source"]
    base_identity = base_graph_manifest["identity"]
    builder = dict(base_graph_manifest["builder"])
    policy_sha = canonical_digest(PROJECTION_POLICY)
    payload = {
        "schema": ENVELOPE_SCHEMA,
        "source": {
            "source_snapshot_id": source_manifest["source_snapshot_id"],
            "commit_oid": source["commit_oid"],
            "root_tree_oid": source["root_tree_oid"],
            "source_manifest_sha256": source_manifest["manifest_sha256"],
        },
        "base_graph": {
            "graph_snapshot_id": base_graph_manifest["graph_snapshot_id"],
            "graph_schema_version": builder["graph_schema_version"],
            "builder_descriptor": builder,
            "builder_descriptor_sha256": canonical_digest(builder),
            "base_graph_content_sha256": base_identity["graph_content_sha256"],
            "base_coverage_sha256": base_graph_manifest["coverage_sha256"],
            "lfs_attestation_sha256": base_graph_manifest["lfs_attestation"]["attestation_sha256"],
        },
        "typed_observation_bundle": {
            "schema": typed_observation_bundle["schema"],
            "bundle_sha256": typed_observation_bundle["bundle_sha256"],
            "plan_sha256": plan.plan_sha256,
            "inventory_sha256": inventory["inventory_sha256"],
            "execution_report_sha256": execution_report["report_sha256"],
        },
        "projection": {
            "contract_version": PROJECTION_CONTRACT_VERSION,
            "policy_id": PROJECTION_POLICY["policy_id"],
            "policy_sha256": policy_sha,
        },
    }
    return {**payload, "projection_input_id": canonical_digest(payload)}


def verify_projection_input_envelope(
    envelope: Mapping[str, Any], *,
    base_graph: Any, base_graph_manifest: Mapping[str, Any],
    source_manifest: Mapping[str, Any], claim: AssuranceClaim,
    plan: RuleCoveragePlan, coverage_manifest: EpistemicCoverageManifest,
    inventory: Mapping[str, Any], execution_report: Mapping[str, Any],
    typed_observation_bundle: Mapping[str, Any], source_reader: SourceReader,
) -> ProjectionInputVerification:
    if not isinstance(envelope, Mapping):
        raise ProjectionInputEnvelopeError("envelope_must_be_object")
    submitted = dict(envelope)
    _require(submitted.get("schema") == ENVELOPE_SCHEMA, "envelope_schema_invalid")
    submitted_payload = {key: value for key, value in submitted.items()
                         if key != "projection_input_id"}
    _require(submitted.get("projection_input_id") == canonical_digest(submitted_payload),
             "envelope_digest_mismatch")
    _validate_inputs(
        base_graph=base_graph, base_graph_manifest=base_graph_manifest,
        source_manifest=source_manifest, claim=claim, plan=plan,
        coverage_manifest=coverage_manifest, inventory=inventory,
        execution_report=execution_report,
        typed_observation_bundle=typed_observation_bundle,
        source_reader=source_reader,
    )
    expected = build_projection_input_envelope(
        base_graph=base_graph, base_graph_manifest=base_graph_manifest,
        source_manifest=source_manifest, claim=claim, plan=plan,
        coverage_manifest=coverage_manifest, inventory=inventory,
        execution_report=execution_report,
        typed_observation_bundle=typed_observation_bundle,
        source_reader=source_reader,
    )
    _require(dict(expected) == submitted, "envelope_semantic_replay_mismatch")
    return ProjectionInputVerification(
        projection_input_id=expected["projection_input_id"],
        source_snapshot_id=expected["source"]["source_snapshot_id"],
        base_graph_snapshot_id=expected["base_graph"]["graph_snapshot_id"],
        base_graph_content_sha256=expected["base_graph"]["base_graph_content_sha256"],
        builder_descriptor_sha256=expected["base_graph"]["builder_descriptor_sha256"],
        typed_observation_bundle_sha256=expected["typed_observation_bundle"]["bundle_sha256"],
        plan_sha256=expected["typed_observation_bundle"]["plan_sha256"],
        projection_policy_sha256=expected["projection"]["policy_sha256"],
        source_reader_identity=dict(source_reader.snapshot_identity()),
        typed_bundle_replay=verify_typed_evidence_observation_bundle(
            typed_observation_bundle, plan=plan, source_manifest=source_manifest,
            inventory=inventory, execution_report=execution_report,
            source_reader=source_reader,
        ),
    )
