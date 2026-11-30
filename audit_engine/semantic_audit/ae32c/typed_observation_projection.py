"""Detached projection of verified typed observations into the canonical SemanticGraph.

The projector is a pure boundary operation: it validates the source-bound input
envelope, builds a detached graph value, and returns a projection receipt. It
never mutates the supplied graph, source records, coverage plan, or evidence
bundle. Structural observations remain explicitly non-semantic.
"""
from __future__ import annotations

import copy
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from audit_engine.semantic_audit.ae32c.graph_canonicalization import (
    canonical_bytes, canonicalize_graph,
)
from audit_engine.semantic_audit.ae32c.projection_input import (
    PROJECTION_CONTRACT_VERSION, PROJECTION_POLICY,
    ProjectionInputEnvelopeError, canonical_digest,
    verify_projection_input_envelope,
)
from audit_engine.semantic_audit.core.semantic_graph import (
    SemanticEdge, SemanticGraph, SemanticNode,
)
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import EpistemicCoverageManifest
from audit_engine.semantic_audit.epistemic.rule_coverage import RuleCoveragePlan
from audit_engine.semantic_audit.epistemic.source_reader import SourceReader

PROJECTION_RESULT_SCHEMA = "ae32c/typed-observation-graph-projection-result/v1"
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class TypedObservationProjectionError(ValueError):
    """A typed-observation graph projection cannot be completed safely."""


@dataclass(frozen=True)
class TypedObservationProjection:
    """Detached graph result and its deterministic projection receipt."""

    graph: SemanticGraph
    manifest: Mapping[str, Any]


def _node_id(prefix: str, identity: Mapping[str, Any]) -> str:
    return prefix + ":" + canonical_digest(dict(identity))


def _node(node_id: str, entity_type: str, attributes: Mapping[str, Any]) -> dict[str, Any]:
    allowed = PROJECTION_POLICY["attribute_policy"].get(
        {
            "EvidenceObservation": "observation",
            "SourceOccurrence": "source_occurrence",
            "ExtractorCandidate": "candidate",
            "ExtractionOutcome": "outcome",
            "RuleObligation": "rule_obligation",
            "UnresolvedEvidenceGap": "unresolved_gap",
            "ProjectionSourceSnapshot": "source_snapshot",
        }.get(entity_type, ""),
        [],
    )
    if set(attributes) - set(allowed):
        raise TypedObservationProjectionError("projection_node_attribute_outside_policy")
    return {
        "id": node_id,
        "type": entity_type,
        "attributes": copy.deepcopy(dict(attributes)),
        "metadata": {},
    }


def _edge(source: str, target: str, relation: str) -> dict[str, Any]:
    if relation not in PROJECTION_POLICY["relations"]:
        raise TypedObservationProjectionError("projection_relation_outside_policy")
    if relation in PROJECTION_POLICY["prohibited_relations"]:
        raise TypedObservationProjectionError("projection_prohibited_relation")
    return {
        "source": source, "target": target, "relation": relation,
        "attributes": {}, "metadata": {},
    }


def _evidence_kind_for_obligation(obligation_id: str) -> str | None:
    parts = obligation_id.split(":")
    if len(parts) >= 4 and parts[0] == "rule" and parts[2] == "evidence":
        return ":".join(parts[3:])
    return None


def _obligation_node(plan: RuleCoveragePlan, obligation_id: str) -> dict[str, Any]:
    return _node(
        _node_id("rule-obligation", {
            "plan_sha256": plan.plan_sha256, "obligation_id": obligation_id,
        }),
        "RuleObligation",
        {"plan_sha256": plan.plan_sha256, "obligation_id": obligation_id},
    )


def _content_identity(graph: Mapping[str, Any], graph_schema_version: str) -> str:
    return canonical_digest({
        "graph_schema_version": graph_schema_version,
        "nodes": graph["nodes"],
        "edges": graph["edges"],
    })


def _build_desired_projection(
    *, base_graph: Mapping[str, Any], source_snapshot_id: str,
    plan: RuleCoveragePlan, inventory: Mapping[str, Any],
    execution_report: Mapping[str, Any], typed_observation_bundle: Mapping[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    base_nodes = {item["id"]: item for item in base_graph["nodes"]}
    candidate_records = inventory.get("extractor_candidates")
    outcome_records = execution_report.get("outcomes")
    observations = typed_observation_bundle.get("observations")
    unresolved = typed_observation_bundle.get("unresolved_evidence_kinds")
    if not all(isinstance(value, list) for value in (
        candidate_records, outcome_records, observations, unresolved,
    )):
        raise TypedObservationProjectionError("projection_input_collections_invalid")
    if inventory.get("source_snapshot_id") != source_snapshot_id:
        raise TypedObservationProjectionError("projection_inventory_source_snapshot_mismatch")

    candidate_by_id = {item.get("candidate_id"): item for item in candidate_records}
    outcome_by_candidate = {item.get("candidate_id"): item for item in outcome_records}
    if len(candidate_by_id) != len(candidate_records) or len(outcome_by_candidate) != len(outcome_records):
        raise TypedObservationProjectionError("projection_candidate_or_outcome_identity_ambiguous")

    expected_obligations = set(plan.expected_obligation_ids)
    desired_nodes: dict[str, dict[str, Any]] = {}
    desired_edges: dict[tuple[str, str, str], dict[str, Any]] = {}
    def add_node(record: dict[str, Any]) -> str:
        node_id = record["id"]
        existing = desired_nodes.get(node_id)
        if existing is not None and existing != record:
            raise TypedObservationProjectionError("projection_generated_node_identity_collision")
        desired_nodes[node_id] = record
        return node_id

    def add_edge(record: dict[str, Any]) -> None:
        key = (record["source"], record["target"], record["relation"])
        existing = desired_edges.get(key)
        if existing is not None and existing != record:
            raise TypedObservationProjectionError("projection_generated_edge_identity_collision")
        desired_edges[key] = record

    for observation in observations:
        if not isinstance(observation, Mapping):
            raise TypedObservationProjectionError("projection_observation_invalid")
        if observation.get("source_snapshot_id") != source_snapshot_id:
            raise TypedObservationProjectionError("projection_observation_source_snapshot_mismatch")
        if observation.get("status") != "STRUCTURALLY_OBSERVED" or observation.get(
            "semantic_acceptance"
        ) != "NOT_ESTABLISHED":
            raise TypedObservationProjectionError("projection_observation_epistemic_status_invalid")
        if observation.get("evidence_kind") not in PROJECTION_POLICY["accepted_observation_kinds"]:
            raise TypedObservationProjectionError("projection_observation_kind_not_supported")
        obligation_ids = observation.get("rule_obligation_ids")
        if not isinstance(obligation_ids, list) or not set(obligation_ids).issubset(expected_obligations):
            raise TypedObservationProjectionError("projection_observation_obligation_reference_invalid")

        payload = {key: value for key, value in observation.items() if key != "evidence_observation_id"}
        observation_digest = canonical_digest(payload)
        if observation.get("evidence_observation_id") != observation_digest:
            raise TypedObservationProjectionError("projection_observation_identity_mismatch")
        observation_id = add_node(_node(
            "evidence-observation:" + observation_digest,
            "EvidenceObservation",
            {key: copy.deepcopy(observation.get(key)) for key in PROJECTION_POLICY["attribute_policy"]["observation"]},
        ))

        source_path = observation.get("source_path")
        source_hash = observation.get("source_content_sha256")
        if not isinstance(source_path, str) or not source_path:
            raise TypedObservationProjectionError("projection_source_path_missing")
        if not isinstance(source_hash, str) or not _SHA256_RE.fullmatch(source_hash):
            raise TypedObservationProjectionError("projection_source_content_digest_invalid")

        file_id = "file:" + source_path
        file_node = base_nodes.get(file_id)
        if file_node is None:
            if observation.get("evidence_kind") != "scope_exclusion":
                raise TypedObservationProjectionError("projection_source_file_node_missing:" + source_path)
        else:
            attrs = file_node.get("attributes", {})
            # Canonical AE-32B file nodes encode the repository path in the
            # stable node ID (file:<path>); their attributes need not duplicate
            # that path. Bind the occurrence to that ID and the content digest.
            if file_node.get("id") != file_id or attrs.get("sha256") != source_hash:
                raise TypedObservationProjectionError("projection_source_file_identity_mismatch:" + source_path)
            line = observation.get("source_line")
            line_hash = observation.get("source_line_sha256")
            if line is not None and (
                not isinstance(line, int) or isinstance(line, bool) or line < 1
                or not isinstance(line_hash, str) or not _SHA256_RE.fullmatch(line_hash)
            ):
                raise TypedObservationProjectionError("projection_source_line_identity_invalid")
            if line is None and line_hash is not None:
                raise TypedObservationProjectionError("projection_source_line_hash_without_line")
            occurrence_identity = {
                "source_snapshot_id": source_snapshot_id,
                "evidence_observation_id": observation_digest,
                "source_path": source_path,
                "source_content_sha256": source_hash,
                "source_line": line,
                "source_line_sha256": line_hash,
            }
            occurrence_attributes = {
                key: value for key, value in occurrence_identity.items()
                if key != "evidence_observation_id"
            }
            occurrence_id = add_node(_node(
                _node_id("source-occurrence", occurrence_identity),
                "SourceOccurrence",
                occurrence_attributes,
            ))
            add_edge(_edge(observation_id, occurrence_id, "HAS_SOURCE_OCCURRENCE"))
            add_edge(_edge(occurrence_id, file_id, "LOCATED_AT"))

        candidate_id = observation.get("candidate_id")
        outcome_id = observation.get("outcome_id")
        if candidate_id is not None:
            candidate = candidate_by_id.get(candidate_id)
            outcome = outcome_by_candidate.get(candidate_id)
            if not isinstance(candidate, Mapping) or not isinstance(outcome, Mapping):
                raise TypedObservationProjectionError("projection_candidate_or_outcome_missing")
            if outcome.get("outcome_id") != outcome_id:
                raise TypedObservationProjectionError("projection_outcome_identity_mismatch")
            if (
                candidate.get("source_path") != source_path
                or candidate.get("source_content_sha256") != source_hash
                or candidate.get("extractor_id") != observation.get("extractor_id")
                or candidate.get("extractor_version") != observation.get("extractor_version")
            ):
                raise TypedObservationProjectionError("projection_candidate_source_binding_mismatch")
            if (
                outcome.get("source_snapshot_id") != source_snapshot_id
                or outcome.get("source_path") != source_path
                or outcome.get("source_content_sha256") != source_hash
                or outcome.get("extractor_id") != observation.get("extractor_id")
                or outcome.get("extractor_version") != observation.get("extractor_version")
            ):
                raise TypedObservationProjectionError("projection_outcome_source_binding_mismatch")
            candidate_node_id = add_node(_node(
                _node_id("extractor-candidate", {
                    "source_snapshot_id": source_snapshot_id,
                    "candidate_id": candidate_id,
                }),
                "ExtractorCandidate",
                {
                    "source_snapshot_id": source_snapshot_id,
                    "candidate_id": candidate_id,
                    "extractor_id": candidate.get("extractor_id"),
                    "extractor_version": candidate.get("extractor_version"),
                    "source_path": candidate.get("source_path"),
                    "source_content_sha256": candidate.get("source_content_sha256"),
                },
            ))
            outcome_node_id = add_node(_node(
                _node_id("extraction-outcome", {
                    "source_snapshot_id": source_snapshot_id,
                    "candidate_id": candidate_id,
                    "outcome_id": outcome_id,
                }),
                "ExtractionOutcome",
                {
                    "source_snapshot_id": source_snapshot_id,
                    "candidate_id": candidate_id,
                    "outcome_id": outcome_id,
                    "status": outcome.get("status"),
                    "diagnostic_code": outcome.get("diagnostic_code"),
                },
            ))
            add_edge(_edge(observation_id, candidate_node_id, "PRODUCED_FROM"))
            add_edge(_edge(observation_id, outcome_node_id, "EMITTED_BY"))
            add_edge(_edge(outcome_node_id, candidate_node_id, "PRODUCED_FROM"))
        elif outcome_id is not None:
            raise TypedObservationProjectionError("projection_outcome_without_candidate")

        for obligation_id in sorted(set(obligation_ids)):
            obligation_node_id = add_node(_obligation_node(plan, obligation_id))
            add_edge(_edge(observation_id, obligation_node_id, "RELEVANT_TO"))

    if unresolved:
        snapshot_node_id = add_node(_node(
            _node_id("projection-source-snapshot", {
                "source_snapshot_id": source_snapshot_id,
            }),
            "ProjectionSourceSnapshot",
            {"source_snapshot_id": source_snapshot_id},
        ))
    else:
        snapshot_node_id = ""

    for gap in unresolved:
        if not isinstance(gap, Mapping):
            raise TypedObservationProjectionError("projection_unresolved_gap_invalid")
        kind, status, reason = gap.get("evidence_kind"), gap.get("status"), gap.get("reason")
        if not all(isinstance(value, str) and value for value in (kind, status, reason)):
            raise TypedObservationProjectionError("projection_unresolved_gap_identity_invalid")
        gap_attrs = {
            "bundle_sha256": typed_observation_bundle.get("bundle_sha256"),
            "evidence_kind": kind, "status": status, "reason": reason,
        }
        gap_node_id = add_node(_node(
            _node_id("unresolved-evidence-gap", {
                "source_snapshot_id": source_snapshot_id, **gap_attrs,
            }),
            "UnresolvedEvidenceGap", gap_attrs,
        ))
        add_edge(_edge(snapshot_node_id, gap_node_id, "HAS_UNRESOLVED_EVIDENCE_GAP"))
        for obligation_id in sorted(
            item for item in expected_obligations
            if _evidence_kind_for_obligation(item) == kind
        ):
            obligation_node_id = add_node(_obligation_node(plan, obligation_id))
            add_edge(_edge(gap_node_id, obligation_node_id, "GAP_FOR"))

    # Validate that every emitted node and relation is inside the versioned policy.
    if desired_nodes and any(
        item["type"] not in PROJECTION_POLICY["node_types"] for item in desired_nodes.values()
    ):
        raise TypedObservationProjectionError("projection_node_type_outside_policy")
    if any(item["relation"] in PROJECTION_POLICY["prohibited_relations"] for item in desired_edges.values()):
        raise TypedObservationProjectionError("projection_prohibited_relation")
    counts = {
        "observations": sum(item["type"] == "EvidenceObservation" for item in desired_nodes.values()),
        "source_occurrences": sum(item["type"] == "SourceOccurrence" for item in desired_nodes.values()),
        "candidates": sum(item["type"] == "ExtractorCandidate" for item in desired_nodes.values()),
        "outcomes": sum(item["type"] == "ExtractionOutcome" for item in desired_nodes.values()),
        "rule_obligations": sum(item["type"] == "RuleObligation" for item in desired_nodes.values()),
        "unresolved_gaps": sum(item["type"] == "UnresolvedEvidenceGap" for item in desired_nodes.values()),
    }
    return list(desired_nodes.values()), list(desired_edges.values()), counts


def project_typed_observations(
    *, envelope: Mapping[str, Any], base_graph: Any,
    base_graph_manifest: Mapping[str, Any], source_manifest: Mapping[str, Any],
    claim: AssuranceClaim, plan: RuleCoveragePlan,
    coverage_manifest: EpistemicCoverageManifest,
    inventory: Mapping[str, Any], execution_report: Mapping[str, Any],
    typed_observation_bundle: Mapping[str, Any], source_reader: SourceReader,
) -> TypedObservationProjection:
    """Project verified structural observations into a detached canonical graph.

    The caller receives a new SemanticGraph. No supplied object is mutated.
    Replaying the same verified inputs produces byte-identical graph content.
    """
    try:
        verification = verify_projection_input_envelope(
            envelope, base_graph=base_graph,
            base_graph_manifest=base_graph_manifest,
            source_manifest=source_manifest, claim=claim, plan=plan,
            coverage_manifest=coverage_manifest, inventory=inventory,
            execution_report=execution_report,
            typed_observation_bundle=typed_observation_bundle,
            source_reader=source_reader,
        )
        canonical_base = canonicalize_graph(base_graph)
    except (ProjectionInputEnvelopeError, ValueError, TypeError) as exc:
        raise TypedObservationProjectionError("projection_input_verification_failed:" + str(exc)) from exc

    desired_nodes, desired_edges, counts = _build_desired_projection(
        base_graph=canonical_base,
        source_snapshot_id=source_manifest["source_snapshot_id"],
        plan=plan, inventory=inventory, execution_report=execution_report,
        typed_observation_bundle=typed_observation_bundle,
    )

    # Build a fully detached graph. Any collision or dangling relation fails
    # before a result is returned; the caller's base graph remains untouched.
    detached = SemanticGraph()
    for item in canonical_base["nodes"]:
        detached.add_node(SemanticNode(
            item["id"], item["type"], copy.deepcopy(item.get("attributes", {})),
            copy.deepcopy(item.get("metadata", {})),
        ))
    for item in canonical_base["edges"]:
        detached.add_edge(SemanticEdge(
            item["source"], item["target"], item["relation"],
            copy.deepcopy(item.get("attributes", {})),
            copy.deepcopy(item.get("metadata", {})),
        ))

    base_edge_by_identity: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for item in canonical_base["edges"]:
        base_edge_by_identity.setdefault(
            (item["source"], item["target"], item["relation"]), []
        ).append(item)

    added_node_count = 0
    for item in sorted(desired_nodes, key=lambda value: value["id"]):
        existing = next((node for node in canonical_base["nodes"] if node["id"] == item["id"]), None)
        if existing is not None:
            if existing != item:
                raise TypedObservationProjectionError("projection_existing_node_identity_collision")
            continue
        detached.add_node(SemanticNode(
            item["id"], item["type"], copy.deepcopy(item["attributes"]),
            copy.deepcopy(item["metadata"]),
        ))
        added_node_count += 1

    added_edge_count = 0
    for item in sorted(desired_edges, key=canonical_bytes):
        identity = (item["source"], item["target"], item["relation"])
        existing_edges = base_edge_by_identity.get(identity, [])
        if existing_edges:
            if len(existing_edges) != 1 or existing_edges[0] != item:
                raise TypedObservationProjectionError("projection_existing_edge_identity_collision")
            continue
        detached.add_edge(SemanticEdge(
            item["source"], item["target"], item["relation"],
            copy.deepcopy(item["attributes"]), copy.deepcopy(item["metadata"]),
        ))
        added_edge_count += 1

    projected = canonicalize_graph(detached)
    graph_schema_version = base_graph_manifest["builder"]["graph_schema_version"]
    projected_graph_sha = _content_identity(projected, graph_schema_version)
    base_graph_sha = base_graph_manifest["graph"]["content_sha256"]
    payload = {
        "schema": PROJECTION_RESULT_SCHEMA,
        "contract_version": PROJECTION_CONTRACT_VERSION,
        "projection_input_id": verification.projection_input_id,
        "source_snapshot_id": verification.source_snapshot_id,
        "base_graph_snapshot_id": verification.base_graph_snapshot_id,
        "base_graph_content_sha256": base_graph_sha,
        "projection_policy_sha256": verification.projection_policy_sha256,
        "projected_graph_content_sha256": projected_graph_sha,
        "delta": {
            "nodes_added": added_node_count,
            "edges_added": added_edge_count,
            **counts,
        },
        "epistemic_invariants": {
            "observation_status": "STRUCTURALLY_OBSERVED",
            "semantic_acceptance": "NOT_ESTABLISHED",
            "semantic_evidence_accepted_count": 0,
            "findings_created": 0,
            "rule_obligations_satisfied": False,
        },
        "preservation": {
            "base_graph_snapshot_id_preserved": True,
            "source_coverage_denominator_changed": False,
            "input_graph_mutated": False,
            "coverage_manifest_mutated": False,
            "typed_bundle_mutated": False,
            "publication_authorized": False,
        },
    }
    manifest = {**payload, "projection_id": canonical_digest(payload)}
    return TypedObservationProjection(graph=detached, manifest=manifest)
