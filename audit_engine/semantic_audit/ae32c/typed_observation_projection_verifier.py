"""Independent verification of detached typed-observation graph deltas.

This module deliberately does not import the projection implementation. It
replays the verified input envelope, independently derives the expected graph
records, compares the complete graph delta, and checks the projector receipt
only after graph comparison succeeds.
"""
from __future__ import annotations

import copy
from collections import Counter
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
VERIFICATION_SCHEMA = "ae32c/typed-observation-projection-verification/v1"


class TypedObservationProjectionVerificationError(ValueError):
    """The submitted graph delta or its projection receipt is invalid."""


@dataclass(frozen=True)
class TypedObservationProjectionVerification:
    """Deterministic independent verification result."""

    manifest: Mapping[str, Any]


def _identity(prefix: str, payload: Mapping[str, Any]) -> str:
    return prefix + ":" + canonical_digest(dict(payload))


def _record_node(node_id: str, entity_type: str, attributes: Mapping[str, Any]) -> dict[str, Any]:
    return {
        "id": node_id,
        "type": entity_type,
        "attributes": copy.deepcopy(dict(attributes)),
        "metadata": {},
    }


def _record_edge(source: str, target: str, relation: str) -> dict[str, Any]:
    if relation not in PROJECTION_POLICY["relations"]:
        raise TypedObservationProjectionVerificationError("verifier_relation_outside_policy")
    if relation in PROJECTION_POLICY["prohibited_relations"]:
        raise TypedObservationProjectionVerificationError("verifier_prohibited_relation")
    return {
        "source": source, "target": target, "relation": relation,
        "attributes": {}, "metadata": {},
    }


def _obligation_record(plan: RuleCoveragePlan, obligation_id: str) -> dict[str, Any]:
    key = {
        "plan_sha256": plan.plan_sha256,
        "obligation_id": obligation_id,
    }
    return _record_node(
        _identity("rule-obligation", key),
        "RuleObligation",
        key,
    )


def _kind_from_obligation(obligation_id: str) -> str | None:
    parts = obligation_id.split(":")
    if len(parts) >= 4 and parts[0] == "rule" and parts[2] == "evidence":
        return ":".join(parts[3:])
    return None


def _derive_expected_delta(
    *, base_graph: Mapping[str, Any], source_snapshot_id: str,
    plan: RuleCoveragePlan, inventory: Mapping[str, Any],
    execution_report: Mapping[str, Any], bundle: Mapping[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[bytes, dict[str, Any]], dict[str, int]]:
    """Independently reconstruct records from verified source evidence."""
    candidates = inventory.get("extractor_candidates")
    outcomes = execution_report.get("outcomes")
    observations = bundle.get("observations")
    gaps = bundle.get("unresolved_evidence_kinds")
    if not all(isinstance(value, list) for value in (candidates, outcomes, observations, gaps)):
        raise TypedObservationProjectionVerificationError("verifier_input_collections_invalid")
    if inventory.get("source_snapshot_id") != source_snapshot_id:
        raise TypedObservationProjectionVerificationError("verifier_inventory_snapshot_mismatch")

    candidate_index = {}
    for item in candidates:
        if not isinstance(item, Mapping) or not isinstance(item.get("candidate_id"), str):
            raise TypedObservationProjectionVerificationError("verifier_candidate_record_invalid")
        key = item["candidate_id"]
        if key in candidate_index:
            raise TypedObservationProjectionVerificationError("verifier_candidate_identity_ambiguous")
        candidate_index[key] = item

    outcome_index = {}
    for item in outcomes:
        if not isinstance(item, Mapping) or not isinstance(item.get("candidate_id"), str):
            raise TypedObservationProjectionVerificationError("verifier_outcome_record_invalid")
        key = item["candidate_id"]
        if key in outcome_index:
            raise TypedObservationProjectionVerificationError("verifier_outcome_identity_ambiguous")
        outcome_index[key] = item

    base_by_id = {node["id"]: node for node in base_graph["nodes"]}
    obligation_universe = set(plan.expected_obligation_ids)
    nodes: dict[str, dict[str, Any]] = {}
    edges: dict[bytes, dict[str, Any]] = {}

    def add_node(record: dict[str, Any]) -> str:
        node_id = record["id"]
        previous = nodes.get(node_id)
        if previous is not None and previous != record:
            raise TypedObservationProjectionVerificationError("verifier_derived_node_collision")
        nodes[node_id] = record
        return node_id

    def add_edge(record: dict[str, Any]) -> None:
        key = canonical_bytes(record)
        edges[key] = record

    observation_keys = set(PROJECTION_POLICY["attribute_policy"]["observation"])
    for observation in observations:
        if not isinstance(observation, Mapping):
            raise TypedObservationProjectionVerificationError("verifier_observation_invalid")
        if observation.get("source_snapshot_id") != source_snapshot_id:
            raise TypedObservationProjectionVerificationError("verifier_observation_snapshot_mismatch")
        if observation.get("schema") not in PROJECTION_POLICY["supported_observation_schemas"]:
            raise TypedObservationProjectionVerificationError("verifier_observation_schema_invalid")
        if observation.get("status") != "STRUCTURALLY_OBSERVED" or observation.get("semantic_acceptance") != "NOT_ESTABLISHED":
            raise TypedObservationProjectionVerificationError("verifier_observation_epistemic_state_invalid")
        if observation.get("evidence_kind") not in PROJECTION_POLICY["accepted_observation_kinds"]:
            raise TypedObservationProjectionVerificationError("verifier_observation_kind_invalid")

        obligation_ids = observation.get("rule_obligation_ids")
        if not isinstance(obligation_ids, list) or not set(obligation_ids).issubset(obligation_universe):
            raise TypedObservationProjectionVerificationError("verifier_obligation_reference_invalid")

        identity_payload = {key: value for key, value in observation.items() if key != "evidence_observation_id"}
        observation_digest = canonical_digest(identity_payload)
        if observation.get("evidence_observation_id") != observation_digest:
            raise TypedObservationProjectionVerificationError("verifier_observation_digest_mismatch")
        observation_node_id = add_node(_record_node(
            "evidence-observation:" + observation_digest,
            "EvidenceObservation",
            {key: copy.deepcopy(observation.get(key)) for key in observation_keys},
        ))

        path = observation.get("source_path")
        content_sha = observation.get("source_content_sha256")
        if not isinstance(path, str) or not path or not isinstance(content_sha, str) or len(content_sha) != 64:
            raise TypedObservationProjectionVerificationError("verifier_source_locator_invalid")

        file_node_id = "file:" + path
        base_file = base_by_id.get(file_node_id)
        if base_file is None:
            if observation.get("evidence_kind") != "scope_exclusion":
                raise TypedObservationProjectionVerificationError("verifier_non_exclusion_file_node_missing")
        else:
            if base_file.get("id") != file_node_id or base_file.get("attributes", {}).get("sha256") != content_sha:
                raise TypedObservationProjectionVerificationError("verifier_file_node_source_binding_mismatch")

            line = observation.get("source_line")
            line_sha = observation.get("source_line_sha256")
            if line is not None and (
                not isinstance(line, int) or isinstance(line, bool) or line < 1
                or not isinstance(line_sha, str) or len(line_sha) != 64
            ):
                raise TypedObservationProjectionVerificationError("verifier_source_line_binding_invalid")
            if line is None and line_sha is not None:
                raise TypedObservationProjectionVerificationError("verifier_source_line_hash_without_line")

            occurrence_identity = {
                "source_snapshot_id": source_snapshot_id,
                "evidence_observation_id": observation_digest,
                "source_path": path,
                "source_content_sha256": content_sha,
                "source_line": line,
                "source_line_sha256": line_sha,
            }
            occurrence_node_id = add_node(_record_node(
                _identity("source-occurrence", occurrence_identity),
                "SourceOccurrence",
                {key: value for key, value in occurrence_identity.items() if key != "evidence_observation_id"},
            ))
            add_edge(_record_edge(observation_node_id, occurrence_node_id, "HAS_SOURCE_OCCURRENCE"))
            add_edge(_record_edge(occurrence_node_id, file_node_id, "LOCATED_AT"))

        candidate_id = observation.get("candidate_id")
        outcome_id = observation.get("outcome_id")
        if candidate_id is None:
            if outcome_id is not None:
                raise TypedObservationProjectionVerificationError("verifier_outcome_without_candidate")
        else:
            candidate = candidate_index.get(candidate_id)
            outcome = outcome_index.get(candidate_id)
            if candidate is None or outcome is None:
                raise TypedObservationProjectionVerificationError("verifier_candidate_outcome_pair_missing")
            if outcome.get("outcome_id") != outcome_id:
                raise TypedObservationProjectionVerificationError("verifier_outcome_id_mismatch")
            candidate_binding = (
                candidate.get("source_path") == path
                and candidate.get("source_content_sha256") == content_sha
                and candidate.get("extractor_id") == observation.get("extractor_id")
                and candidate.get("extractor_version") == observation.get("extractor_version")
            )
            outcome_binding = (
                outcome.get("source_snapshot_id") == source_snapshot_id
                and outcome.get("source_path") == path
                and outcome.get("source_content_sha256") == content_sha
                and outcome.get("extractor_id") == observation.get("extractor_id")
                and outcome.get("extractor_version") == observation.get("extractor_version")
            )
            if not candidate_binding or not outcome_binding:
                raise TypedObservationProjectionVerificationError("verifier_candidate_outcome_source_binding_mismatch")

            candidate_key = {"source_snapshot_id": source_snapshot_id, "candidate_id": candidate_id}
            candidate_node_id = add_node(_record_node(
                _identity("extractor-candidate", candidate_key),
                "ExtractorCandidate",
                {
                    **candidate_key,
                    "extractor_id": candidate.get("extractor_id"),
                    "extractor_version": candidate.get("extractor_version"),
                    "source_path": candidate.get("source_path"),
                    "source_content_sha256": candidate.get("source_content_sha256"),
                },
            ))
            outcome_key = {
                "source_snapshot_id": source_snapshot_id,
                "candidate_id": candidate_id,
                "outcome_id": outcome_id,
            }
            outcome_node_id = add_node(_record_node(
                _identity("extraction-outcome", outcome_key),
                "ExtractionOutcome",
                {
                    **outcome_key,
                    "status": outcome.get("status"),
                    "diagnostic_code": outcome.get("diagnostic_code"),
                },
            ))
            add_edge(_record_edge(observation_node_id, candidate_node_id, "PRODUCED_FROM"))
            add_edge(_record_edge(observation_node_id, outcome_node_id, "EMITTED_BY"))
            add_edge(_record_edge(outcome_node_id, candidate_node_id, "PRODUCED_FROM"))

        for obligation_id in sorted(set(obligation_ids)):
            obligation = _obligation_record(plan, obligation_id)
            obligation_node_id = add_node(obligation)
            add_edge(_record_edge(observation_node_id, obligation_node_id, "RELEVANT_TO"))

    snapshot_node_id = ""
    if gaps:
        snapshot_node_id = add_node(_record_node(
            _identity("projection-source-snapshot", {"source_snapshot_id": source_snapshot_id}),
            "ProjectionSourceSnapshot",
            {"source_snapshot_id": source_snapshot_id},
        ))

    for gap in gaps:
        if not isinstance(gap, Mapping):
            raise TypedObservationProjectionVerificationError("verifier_gap_record_invalid")
        kind, state, reason = gap.get("evidence_kind"), gap.get("status"), gap.get("reason")
        if not all(isinstance(value, str) and value for value in (kind, state, reason)):
            raise TypedObservationProjectionVerificationError("verifier_gap_identity_invalid")
        attributes = {
            "bundle_sha256": bundle.get("bundle_sha256"),
            "evidence_kind": kind,
            "status": state,
            "reason": reason,
        }
        gap_identity = {"source_snapshot_id": source_snapshot_id, **attributes}
        gap_node_id = add_node(_record_node(
            _identity("unresolved-evidence-gap", gap_identity),
            "UnresolvedEvidenceGap",
            attributes,
        ))
        add_edge(_record_edge(snapshot_node_id, gap_node_id, "HAS_UNRESOLVED_EVIDENCE_GAP"))
        relevant = sorted(
            obligation_id for obligation_id in obligation_universe
            if _kind_from_obligation(obligation_id) == kind
        )
        for obligation_id in relevant:
            obligation_node_id = add_node(_obligation_record(plan, obligation_id))
            add_edge(_record_edge(gap_node_id, obligation_node_id, "GAP_FOR"))

    for record in nodes.values():
        if record["type"] not in PROJECTION_POLICY["node_types"]:
            raise TypedObservationProjectionVerificationError("verifier_node_type_outside_policy")
        allowed_key = {
            "EvidenceObservation": "observation",
            "SourceOccurrence": "source_occurrence",
            "ExtractorCandidate": "candidate",
            "ExtractionOutcome": "outcome",
            "RuleObligation": "rule_obligation",
            "UnresolvedEvidenceGap": "unresolved_gap",
            "ProjectionSourceSnapshot": "source_snapshot",
        }[record["type"]]
        if set(record["attributes"]) - set(PROJECTION_POLICY["attribute_policy"][allowed_key]):
            raise TypedObservationProjectionVerificationError("verifier_node_attributes_outside_policy")

    counts = {
        "observations": sum(row["type"] == "EvidenceObservation" for row in nodes.values()),
        "source_occurrences": sum(row["type"] == "SourceOccurrence" for row in nodes.values()),
        "candidates": sum(row["type"] == "ExtractorCandidate" for row in nodes.values()),
        "outcomes": sum(row["type"] == "ExtractionOutcome" for row in nodes.values()),
        "rule_obligations": sum(row["type"] == "RuleObligation" for row in nodes.values()),
        "unresolved_gaps": sum(row["type"] == "UnresolvedEvidenceGap" for row in nodes.values()),
    }
    return nodes, edges, counts


def _multiset_delta(base_records: list[dict[str, Any]], projected_records: list[dict[str, Any]]) -> tuple[Counter, Counter]:
    base = Counter(canonical_bytes(row) for row in base_records)
    projected = Counter(canonical_bytes(row) for row in projected_records)
    return projected - base, base - projected


def verify_typed_observation_projection(
    *, envelope: Mapping[str, Any], base_graph: Any,
    base_graph_manifest: Mapping[str, Any], projected_graph: Any,
    projection_manifest: Mapping[str, Any], source_manifest: Mapping[str, Any],
    claim: AssuranceClaim, plan: RuleCoveragePlan,
    coverage_manifest: EpistemicCoverageManifest,
    inventory: Mapping[str, Any], execution_report: Mapping[str, Any],
    typed_observation_bundle: Mapping[str, Any], source_reader: SourceReader,
) -> TypedObservationProjectionVerification:
    """Verify graph additions independently; receipt claims are checked last."""
    tracked = (
        envelope, base_graph, base_graph_manifest, projected_graph, source_manifest,
        claim, plan, coverage_manifest, inventory, execution_report,
        typed_observation_bundle, projection_manifest,
    )
    before = copy.deepcopy(tracked)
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
        base = canonicalize_graph(base_graph)
        projected = canonicalize_graph(projected_graph)
    except (ProjectionInputEnvelopeError, ValueError, TypeError, KeyError) as exc:
        raise TypedObservationProjectionVerificationError(
            "verifier_input_or_graph_invalid:" + str(exc)
        ) from exc

    expected_nodes, expected_edges, category_counts = _derive_expected_delta(
        base_graph=base,
        source_snapshot_id=verification.source_snapshot_id,
        plan=plan, inventory=inventory, execution_report=execution_report,
        bundle=typed_observation_bundle,
    )

    base_nodes = {item["id"]: item for item in base["nodes"]}
    projected_nodes = {item["id"]: item for item in projected["nodes"]}
    for node_id, original in base_nodes.items():
        if projected_nodes.get(node_id) != original:
            raise TypedObservationProjectionVerificationError("verifier_base_node_deleted_or_mutated")
    for node_id, record in expected_nodes.items():
        original = base_nodes.get(node_id)
        if original is not None and original != record:
            raise TypedObservationProjectionVerificationError("verifier_existing_node_identity_collision")

    added_nodes = {
        node_id: record for node_id, record in projected_nodes.items()
        if node_id not in base_nodes
    }
    expected_added_nodes = {
        node_id: record for node_id, record in expected_nodes.items()
        if node_id not in base_nodes
    }
    if added_nodes != expected_added_nodes:
        raise TypedObservationProjectionVerificationError("verifier_node_delta_mismatch")

    actual_added_edges, deleted_edges = _multiset_delta(base["edges"], projected["edges"])
    if deleted_edges:
        raise TypedObservationProjectionVerificationError("verifier_base_edge_deleted")
    base_edges_by_identity = {}
    for edge in base["edges"]:
        edge_identity = (edge["source"], edge["target"], edge["relation"])
        base_edges_by_identity.setdefault(edge_identity, []).append(edge)
    for record in expected_edges.values():
        edge_identity = (record["source"], record["target"], record["relation"])
        existing = base_edges_by_identity.get(edge_identity, [])
        if existing and (len(existing) != 1 or existing[0] != record):
            raise TypedObservationProjectionVerificationError("verifier_existing_edge_identity_collision")
    expected_edge_records = {
        key: record for key, record in expected_edges.items()
        if not any(canonical_bytes(record) == canonical_bytes(edge) for edge in base["edges"])
    }
    expected_edge_counter = Counter(expected_edge_records.keys())
    if actual_added_edges != expected_edge_counter:
        raise TypedObservationProjectionVerificationError("verifier_edge_delta_mismatch")

    # The graph delta is now independently established. Only now inspect receipt claims.
    schema_version = base_graph_manifest["builder"]["graph_schema_version"]
    projected_digest = canonical_digest({
        "graph_schema_version": schema_version,
        "nodes": projected["nodes"],
        "edges": projected["edges"],
    })
    base_digest = base_graph_manifest["graph"]["content_sha256"]
    expected_payload = {
        "schema": PROJECTION_RESULT_SCHEMA,
        "contract_version": PROJECTION_CONTRACT_VERSION,
        "projection_input_id": verification.projection_input_id,
        "source_snapshot_id": verification.source_snapshot_id,
        "base_graph_snapshot_id": verification.base_graph_snapshot_id,
        "base_graph_content_sha256": base_digest,
        "projection_policy_sha256": verification.projection_policy_sha256,
        "projected_graph_content_sha256": projected_digest,
        "delta": {
            "nodes_added": len(added_nodes),
            "edges_added": sum(actual_added_edges.values()),
            **category_counts,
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
    expected_manifest = {**expected_payload, "projection_id": canonical_digest(expected_payload)}
    if not isinstance(projection_manifest, Mapping) or dict(projection_manifest) != expected_manifest:
        raise TypedObservationProjectionVerificationError("verifier_projection_receipt_mismatch")

    if tuple(copy.deepcopy(tracked)) != before:
        raise TypedObservationProjectionVerificationError("verifier_input_mutation_detected")

    result_payload = {
        "schema": VERIFICATION_SCHEMA,
        "projection_id": expected_manifest["projection_id"],
        "projection_input_id": verification.projection_input_id,
        "base_graph_snapshot_id": verification.base_graph_snapshot_id,
        "projected_graph_content_sha256": projected_digest,
        "verified_nodes_added": len(added_nodes),
        "verified_edges_added": sum(actual_added_edges.values()),
        "verified_entity_counts": category_counts,
        "base_graph_preserved": True,
        "semantic_acceptance_established": False,
        "findings_created": 0,
        "publication_authorized": False,
    }
    return TypedObservationProjectionVerification(
        manifest={**result_payload, "verification_id": canonical_digest(result_payload)}
    )
