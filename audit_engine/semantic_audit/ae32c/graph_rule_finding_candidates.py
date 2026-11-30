"""Materialize deterministic, non-authoritative candidates from positive graph-rule matches."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    AE32BProjectionInstallation,
)
from audit_engine.semantic_audit.ae32c.graph_rule_engine import (
    GRAPH_RULE_REGISTRY, GraphRuleDefinition, evaluate_graph_rule,
)
from audit_engine.semantic_audit.epistemic.assurance import AssuranceClaim
from audit_engine.semantic_audit.epistemic.coverage import EpistemicCoverageManifest
from audit_engine.semantic_audit.epistemic.rule_coverage import RuleCoveragePlan


class GraphRuleCandidateError(ValueError):
    """A graph-rule result cannot be materialized as a candidate safely."""


@dataclass(frozen=True)
class GraphRuleCandidateSet:
    evaluation: Mapping[str, Any]
    candidates: tuple[Mapping[str, Any], ...]
    status: str
    candidate_set_sha256: str
    claim: AssuranceClaim
    coverage_plan: RuleCoveragePlan
    coverage_manifest: EpistemicCoverageManifest


def _verify_evaluation_receipt(evaluation: Mapping[str, Any]) -> None:
    if evaluation.get("schema") != "ae32c/graph-rule-evaluation/v1":
        raise GraphRuleCandidateError("graph_rule_evaluation_schema_invalid")
    payload = {
        key: value for key, value in evaluation.items()
        if key != "evaluation_sha256"
    }
    if evaluation.get("evaluation_sha256") != canonical_digest(payload):
        raise GraphRuleCandidateError("graph_rule_evaluation_digest_mismatch")
    if (
        evaluation.get("claim_polarity") != "positive"
        or evaluation.get("negative_inference_permitted") is not False
        or evaluation.get("semantic_acceptance_count") != 0
        or evaluation.get("findings_created") != 0
        or evaluation.get("obligations_satisfied") != 0
    ):
        raise GraphRuleCandidateError("graph_rule_evaluation_authority_boundary_invalid")
    for field in (
        "coverage_manifest_id", "coverage_registry_id", "claim_id",
        "proposition_id", "subject_id", "scope_id",
    ):
        value = evaluation.get(field)
        if not isinstance(value, str) or not value.strip():
            raise GraphRuleCandidateError("graph_rule_evaluation_coverage_provenance_missing")
    for field in (
        "coverage_manifest_sha256", "coverage_registry_sha256",
        "rule_coverage_plan_sha256",
    ):
        value = evaluation.get(field)
        if (
            not isinstance(value, str) or len(value) != 64
            or any(character not in "0123456789abcdef" for character in value)
        ):
            raise GraphRuleCandidateError("graph_rule_evaluation_coverage_digest_invalid")


def _candidate_from_match(
    evaluation: Mapping[str, Any],
    rule: GraphRuleDefinition,
    match: Mapping[str, Any],
) -> dict[str, Any]:
    match_payload = {
        "bindings": match.get("bindings"),
        "node_ids": match.get("node_ids"),
        "edge_ids": match.get("edge_ids"),
        "subgraph_sha256": match.get("subgraph_sha256"),
    }
    if match.get("match_id") != canonical_digest(match_payload):
        raise GraphRuleCandidateError("graph_rule_match_identity_mismatch")
    status = (
        "CANDIDATE_WITHIN_DECLARED_SCOPE"
        if evaluation.get("status") == "MATCHES_FOUND_WITHIN_DECLARED_SCOPE"
        else "CANDIDATE_WITH_INCOMPLETE_COVERAGE"
    )
    payload = {
        "schema": "ae32c/graph-rule-finding-candidate/v1",
        "status": status,
        "candidate_id": None,
        "rule_id": rule.rule_id,
        "rule_version": rule.rule_version,
        "severity": rule.severity,
        "claim_polarity": "positive",
        "source_snapshot_id": evaluation["source_snapshot_id"],
        "claim_id": evaluation["claim_id"],
        "proposition_id": evaluation["proposition_id"],
        "subject_id": evaluation["subject_id"],
        "scope_id": evaluation["scope_id"],
        "base_graph_snapshot_id": evaluation["base_graph_snapshot_id"],
        "parent_graph_snapshot_id": evaluation.get("parent_graph_snapshot_id"),
        "graph_snapshot_v2_id": evaluation["graph_snapshot_v2_id"],
        "projection_verification_id": evaluation["projection_verification_id"],
        "rule_registry_sha256": evaluation["rule_registry_sha256"],
        "query_sha256": evaluation["query_sha256"],
        "evaluation_sha256": evaluation["evaluation_sha256"],
        "match_id": match["match_id"],
        "matched_subgraph_sha256": match["subgraph_sha256"],
        "bindings": dict(match["bindings"]),
        "node_ids": list(match["node_ids"]),
        "edge_ids": list(match["edge_ids"]),
        "source_references": [dict(row) for row in match.get("source_references", [])],
        "source_coverage_status": evaluation.get("source_coverage_status"),
        "required_evidence_kinds": list(rule.required_evidence_kinds),
        "required_coverage_dimensions": list(rule.required_coverage_dimensions),
        "finding_created": False,
        "finding_ledger_mutated": False,
        "semantic_acceptance": False,
        "obligation_satisfied": False,
        "repair_authorized": False,
        "limitations": [
            "This is a finding candidate, not an assessed or accepted finding.",
            "A positive graph match establishes represented structure only.",
            "Coverage gaps and unresolved evidence remain explicit.",
        ],
    }
    identity_payload = {
        key: value for key, value in payload.items()
        if key != "candidate_id"
    }
    payload["candidate_id"] = canonical_digest(identity_payload)
    return payload


def build_graph_rule_finding_candidates(
    *, rule_id: str, tools: Any,
    installation: AE32BProjectionInstallation,
    registry: tuple[GraphRuleDefinition, ...] = GRAPH_RULE_REGISTRY,
) -> GraphRuleCandidateSet:
    """Evaluate a rule and create non-authoritative candidate records for its matches."""
    evaluation = evaluate_graph_rule(
        rule_id=rule_id, tools=tools, installation=installation, registry=registry,
    )
    _verify_evaluation_receipt(evaluation)
    rule = next(row for row in registry if row.rule_id == rule_id)
    candidates = tuple(
        _candidate_from_match(evaluation, rule, match)
        for match in evaluation.get("matches", [])
    )
    if candidates:
        status = "CANDIDATES_CREATED"
    elif evaluation.get("status") == "NO_MATCH_WITHIN_DECLARED_SCOPE":
        status = "NO_CANDIDATES_WITHIN_DECLARED_SCOPE"
    else:
        status = "INCOMPLETE_NO_CANDIDATES"
    candidate_payload = {
        "schema": "ae32c/graph-rule-candidate-set/v1",
        "status": status,
        "rule_id": rule_id,
        "evaluation_sha256": evaluation["evaluation_sha256"],
        "candidate_ids": sorted(row["candidate_id"] for row in candidates),
    }
    return GraphRuleCandidateSet(
        evaluation=evaluation,
        candidates=candidates,
        status=status,
        candidate_set_sha256=canonical_digest(candidate_payload),
        claim=installation.claim,
        coverage_plan=installation.plan,
        coverage_manifest=installation.coverage_manifest,
    )
