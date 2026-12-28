"""Deterministic positive-pattern graph-rule evaluation over the canonical SemanticGraph.

This v1 evaluator intentionally has no negation, aggregation, recursion, or
closed-world semantics. A missing match is never interpreted as a satisfied
rule or a repository-wide absence.
"""
from __future__ import annotations

import copy
import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    AE32BProjectionInstallation,
)
from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonicalize_graph
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.graph_snapshot_v2_verifier import (
    verify_graph_snapshot_v2,
)
from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint


GRAPH_RULE_EVALUATOR_VERSION = "ae32c/positive-graph-rule-evaluator/v1"
GRAPH_RULE_QUERY_LANGUAGE_VERSION = "ae32c/graph-pattern/v1"


class GraphRuleEvaluationError(ValueError):
    """The graph-rule registry, query, or verified graph context is invalid."""


@dataclass(frozen=True)
class GraphRuleDefinition:
    rule_id: str
    rule_version: str
    severity: str
    description: str
    claim_polarity: str
    query: Mapping[str, Any]
    required_evidence_kinds: tuple[str, ...]
    required_coverage_dimensions: tuple[str, ...]
    positive_dependencies: Mapping[str, tuple[str, ...]]

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "rule_version": self.rule_version,
            "severity": self.severity,
            "description": self.description,
            "claim_polarity": self.claim_polarity,
            "query_language_version": GRAPH_RULE_QUERY_LANGUAGE_VERSION,
            "query": copy.deepcopy(dict(self.query)),
            "required_evidence_kinds": list(self.required_evidence_kinds),
            "required_coverage_dimensions": list(self.required_coverage_dimensions),
            "positive_dependencies": {
                key: list(values) for key, values in self.positive_dependencies.items()
            },
            "negative_dependencies": [],
            "aggregate_dependencies": [],
            "recursive_dependencies": [],
            "global_dependencies": [],
            "closed_world_semantics": False,
        }


GRAPH_RULE_REGISTRY: tuple[GraphRuleDefinition, ...] = (
    GraphRuleDefinition(
        rule_id="AE32C-GRAPH-IMPORT-OBSERVATION-SOURCE-TRACE",
        rule_version="1.0.0",
        severity="INFO",
        description=(
            "Find a graph-import structural observation connected to its source "
            "occurrence and represented Python source file."
        ),
        claim_polarity="positive",
        query={
            "node_patterns": [
                {
                    "variable": "observation",
                    "entity_type": "EvidenceObservation",
                    "attributes": {"evidence_kind": "graph_import"},
                },
                {
                    "variable": "occurrence",
                    "entity_type": "SourceOccurrence",
                    "attributes": {},
                },
                {
                    "variable": "source_file",
                    "entity_type": "PythonSourceFile",
                    "attributes": {},
                },
            ],
            "edge_patterns": [
                {
                    "source": "observation",
                    "relation": "HAS_SOURCE_OCCURRENCE",
                    "target": "occurrence",
                },
                {
                    "source": "occurrence",
                    "relation": "LOCATED_AT",
                    "target": "source_file",
                },
            ],
        },
        required_evidence_kinds=("graph_import",),
        required_coverage_dimensions=("source_manifest", "python_ast"),
        positive_dependencies={
            "node_types": ("EvidenceObservation", "SourceOccurrence", "PythonSourceFile"),
            "relation_types": ("HAS_SOURCE_OCCURRENCE", "LOCATED_AT"),
            "attribute_keys": ("evidence_kind", "source_path", "source_content_sha256", "sha256"),
        },
    ),
)


def graph_rule_registry_digest(
    registry: tuple[GraphRuleDefinition, ...] = GRAPH_RULE_REGISTRY,
) -> str:
    return canonical_digest([rule.to_dict() for rule in sorted(registry, key=lambda row: row.rule_id)])


def get_graph_rule_definition(
    rule_id: str,
    registry: tuple[GraphRuleDefinition, ...] = GRAPH_RULE_REGISTRY,
) -> GraphRuleDefinition:
    matches = [rule for rule in registry if rule.rule_id == rule_id]
    if len(matches) != 1:
        raise GraphRuleEvaluationError("graph_rule_not_found_or_ambiguous")
    return matches[0]


def _validate_rule(rule: GraphRuleDefinition) -> None:
    if rule.claim_polarity != "positive":
        raise GraphRuleEvaluationError("UNSUPPORTED_QUERY_SEMANTICS:claim_polarity")
    query = rule.query
    if not isinstance(query, Mapping) or set(query) != {"node_patterns", "edge_patterns"}:
        raise GraphRuleEvaluationError("UNSUPPORTED_QUERY_SEMANTICS:query_shape")
    nodes = query.get("node_patterns")
    edges = query.get("edge_patterns")
    if not isinstance(nodes, (list, tuple)) or not nodes:
        raise GraphRuleEvaluationError("graph_rule_requires_node_patterns")
    if not isinstance(edges, (list, tuple)) or not edges:
        raise GraphRuleEvaluationError("graph_rule_requires_edge_patterns")
    variables: set[str] = set()
    for pattern in nodes:
        if not isinstance(pattern, Mapping) or set(pattern) != {"variable", "entity_type", "attributes"}:
            raise GraphRuleEvaluationError("UNSUPPORTED_QUERY_SEMANTICS:node_pattern")
        variable = pattern.get("variable")
        entity_type = pattern.get("entity_type")
        attributes = pattern.get("attributes")
        if not isinstance(variable, str) or not variable or variable in variables:
            raise GraphRuleEvaluationError("graph_rule_node_variable_invalid_or_duplicate")
        if not isinstance(entity_type, str) or not entity_type:
            raise GraphRuleEvaluationError("graph_rule_entity_type_invalid")
        if not isinstance(attributes, Mapping):
            raise GraphRuleEvaluationError("graph_rule_node_attributes_invalid")
        for key, value in attributes.items():
            if not isinstance(key, str) or not key:
                raise GraphRuleEvaluationError("graph_rule_attribute_key_invalid")
            if not (value is None or isinstance(value, (str, int, float, bool))):
                raise GraphRuleEvaluationError("UNSUPPORTED_QUERY_SEMANTICS:non_scalar_attribute_predicate")
            if isinstance(value, float) and not math.isfinite(value):
                raise GraphRuleEvaluationError("graph_rule_attribute_float_must_be_finite")
        variables.add(variable)
    for pattern in edges:
        if not isinstance(pattern, Mapping) or set(pattern) != {"source", "relation", "target"}:
            raise GraphRuleEvaluationError("UNSUPPORTED_QUERY_SEMANTICS:edge_pattern")
        source_variable = pattern.get("source")
        target_variable = pattern.get("target")
        if (
            not isinstance(source_variable, str) or source_variable not in variables
            or not isinstance(target_variable, str) or target_variable not in variables
        ):
            raise GraphRuleEvaluationError("graph_rule_edge_variable_unbound")
        if not isinstance(pattern.get("relation"), str) or not pattern["relation"]:
            raise GraphRuleEvaluationError("graph_rule_relation_invalid")


def _attribute_match(
    node: Mapping[str, Any],
    pattern: Mapping[str, Any],
    unbound: list[dict[str, str]],
) -> bool:
    attributes = node.get("attributes", {})
    for key, expected in pattern["attributes"].items():
        if key not in attributes:
            unbound.append({
                "node_id": str(node.get("id", "")),
                "variable": pattern["variable"],
                "attribute": key,
                "state": "UNBOUND",
            })
            return False
        if attributes[key] != expected:
            return False
    return True


def _match_positive_patterns(
    graph_records: Mapping[str, Any],
    rule: GraphRuleDefinition,
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    _validate_rule(rule)
    node_patterns = list(rule.query["node_patterns"])
    edge_patterns = list(rule.query["edge_patterns"])
    nodes = list(graph_records["nodes"])
    edges = list(graph_records["edges"])
    candidates: dict[str, list[Mapping[str, Any]]] = {}
    unbound: list[dict[str, str]] = []

    for pattern in node_patterns:
        rows = []
        for node in nodes:
            if node.get("type") != pattern["entity_type"]:
                continue
            if _attribute_match(node, pattern, unbound):
                rows.append(node)
        candidates[pattern["variable"]] = sorted(rows, key=lambda row: row["id"])

    matches_by_binding: dict[str, dict[str, Any]] = {}

    def visit(index: int, bindings: dict[str, Mapping[str, Any]]) -> None:
        if index == len(node_patterns):
            matched_edge_groups: list[list[Mapping[str, Any]]] = []
            for edge_pattern in edge_patterns:
                source_id = bindings[edge_pattern["source"]]["id"]
                target_id = bindings[edge_pattern["target"]]["id"]
                rows = [
                    edge for edge in edges
                    if edge.get("source") == source_id
                    and edge.get("target") == target_id
                    and edge.get("relation") == edge_pattern["relation"]
                ]
                if not rows:
                    return
                matched_edge_groups.append(rows)

            binding_ids = {
                variable: node["id"] for variable, node in sorted(bindings.items())
            }
            binding_key = canonical_digest(binding_ids)
            selected_edges = {
                canonical_digest(edge): edge
                for group in matched_edge_groups for edge in group
            }
            node_records = sorted(bindings.values(), key=lambda row: row["id"])
            existing = matches_by_binding.get(binding_key)
            if existing is None:
                matches_by_binding[binding_key] = {
                    "bindings": binding_ids,
                    "nodes": {row["id"]: row for row in node_records},
                    "edges": selected_edges,
                }
            else:
                existing["edges"].update(selected_edges)
            return

        pattern = node_patterns[index]
        variable = pattern["variable"]
        for candidate in candidates[variable]:
            bindings[variable] = candidate
            valid = True
            for edge_pattern in edge_patterns:
                source_var = edge_pattern["source"]
                target_var = edge_pattern["target"]
                if source_var in bindings and target_var in bindings:
                    if not any(
                        edge.get("source") == bindings[source_var]["id"]
                        and edge.get("target") == bindings[target_var]["id"]
                        and edge.get("relation") == edge_pattern["relation"]
                        for edge in edges
                    ):
                        valid = False
                        break
            if valid:
                visit(index + 1, bindings)
            bindings.pop(variable, None)

    visit(0, {})
    result: list[dict[str, Any]] = []
    for row in matches_by_binding.values():
        node_records = sorted(row["nodes"].values(), key=lambda item: item["id"])
        edge_records = sorted(row["edges"].values(), key=canonical_digest)
        node_ids = [item["id"] for item in node_records]
        edge_ids = [canonical_digest(item) for item in edge_records]
        source_references: dict[str, dict[str, Any]] = {}
        for node in node_records:
            attributes = node.get("attributes", {})
            path = attributes.get("source_path") or attributes.get("path")
            source_hash = (
                attributes.get("source_content_sha256")
                or attributes.get("source_sha256")
                or attributes.get("sha256")
            )
            if isinstance(path, str) and isinstance(source_hash, str):
                line = attributes.get("source_line", attributes.get("line"))
                reference = {
                    "path": path,
                    "source_sha256": source_hash,
                    "line": line if isinstance(line, int) else None,
                    "node_id": node["id"],
                }
                source_references[canonical_digest(reference)] = reference
        subgraph = {"nodes": node_records, "edges": edge_records}
        subgraph_sha256 = canonical_digest(subgraph)
        match_payload = {
            "bindings": row["bindings"],
            "node_ids": node_ids,
            "edge_ids": edge_ids,
            "subgraph_sha256": subgraph_sha256,
        }
        result.append({
            "match_id": canonical_digest(match_payload),
            "bindings": row["bindings"],
            "node_ids": node_ids,
            "edge_ids": edge_ids,
            "source_references": sorted(
                source_references.values(),
                key=lambda item: (item["path"], item["source_sha256"], item["line"] or 0, item["node_id"]),
            ),
            "subgraph_sha256": subgraph_sha256,
        })
    result.sort(key=lambda item: item["match_id"])
    unique_unbound = {
        canonical_digest(item): item for item in unbound
    }
    return result, sorted(unique_unbound.values(), key=lambda item: (
        item["node_id"], item["variable"], item["attribute"]
    ))


def _verified_source_status(coverage, entries):
    """Translate a verified v1 denominator only when every unit is represented."""
    status = coverage.get("status", "UNKNOWN")
    if status != "COMPLETE_WITH_DECLARED_EXCLUSIONS":
        return status
    fields = ("source_unit_count", "represented_count", "excluded_count", "unaccounted_count")
    if coverage.get("schema") != "ae32c/graph-coverage/v1" or any(
        type(coverage.get(key)) is not int for key in fields
    ):
        return status
    count, represented, excluded, unaccounted = (coverage[key] for key in fields)
    units = coverage.get("source_units")
    if (count < 1 or count != represented or excluded or unaccounted
            or not isinstance(units, list) or len(units) != count):
        return status
    paths = set()
    for unit in units:
        if not isinstance(unit, Mapping) or unit.get("status") != "represented":
            return status
        path = unit.get("path")
        if type(path) is not str or not path or path in paths:
            return status
        paths.add(path)
    if not isinstance(entries, list) or len(entries) != count:
        return status
    for entry in entries:
        if not isinstance(entry, Mapping) or type(entry.get("path")) is not str or entry["path"] not in paths:
            return status
        paths.remove(entry["path"])
    return "COMPLETE" if not paths else status


def evaluate_graph_rule(
    *, rule_id: str, tools: Any,
    installation: AE32BProjectionInstallation,
    registry: tuple[GraphRuleDefinition, ...] = GRAPH_RULE_REGISTRY,
) -> dict[str, Any]:
    """Evaluate one positive graph rule against an independently re-verified v2 graph."""
    rule = get_graph_rule_definition(rule_id, registry)
    _validate_rule(rule)
    if not isinstance(installation, AE32BProjectionInstallation):
        raise GraphRuleEvaluationError("verified_ae32b_installation_required")
    if (
        getattr(tools, "graph_service", None) is None
        or getattr(tools, "graph_snapshot_v2_manifest", None) != installation.v2_manifest
        or getattr(tools, "projection_verification", None) != installation.installation_verification
        or getattr(tools, "graph_fingerprint", None) != graph_fingerprint(tools.graph)
    ):
        raise GraphRuleEvaluationError("installed_graph_identity_mismatch")

    verification = verify_graph_snapshot_v2(
        manifest=installation.v2_manifest,
        envelope=installation.envelope,
        base_graph=installation.base_graph,
        base_graph_manifest=installation.base_graph_manifest,
        projected_graph=tools.graph,
        projection_manifest=installation.projection_manifest,
        source_manifest=installation.source_manifest,
        claim=installation.claim,
        plan=installation.plan,
        coverage_manifest=installation.coverage_manifest,
        inventory=installation.inventory,
        execution_report=installation.execution_report,
        typed_observation_bundle=installation.typed_observation_bundle,
        source_reader=installation.source_reader,
        evidence_report=tools.report,
    )
    if verification.manifest.get("verification_id") != installation.installation_verification.get("verification_id"):
        raise GraphRuleEvaluationError("installation_verification_receipt_mismatch")

    graph_records = canonicalize_graph(tools.graph)
    graph_schema_version = (installation.v2_manifest.get("identity") or {}).get("graph_schema_version")
    graph_content_sha256 = canonical_digest({
        "graph_schema_version": graph_schema_version,
        "nodes": graph_records["nodes"],
        "edges": graph_records["edges"],
    })
    expected_graph_sha256 = (installation.v2_manifest.get("graph") or {}).get("content_sha256")
    if graph_content_sha256 != expected_graph_sha256:
        raise GraphRuleEvaluationError("verified_graph_content_digest_mismatch")

    coverage_status = _verified_source_status(
        installation.v2_manifest.get("coverage") or {},
        installation.source_manifest.get("source_inventory", {}).get("entries"),
    )
    matches, unbound = _match_positive_patterns(graph_records, rule)
    if matches and coverage_status == "COMPLETE":
        status = "MATCHES_FOUND_WITHIN_DECLARED_SCOPE"
    elif matches:
        status = "MATCHES_FOUND_WITH_INCOMPLETE_COVERAGE"
    elif coverage_status == "COMPLETE":
        status = "NO_MATCH_WITHIN_DECLARED_SCOPE"
    else:
        status = "INCOMPLETE_NO_MATCH"

    query_sha256 = canonical_digest(rule.query)
    registry_sha256 = graph_rule_registry_digest(registry)
    result_payload = {
        "schema": "ae32c/graph-rule-evaluation/v1",
        "status": status,
        "rule_id": rule.rule_id,
        "rule_version": rule.rule_version,
        "severity": rule.severity,
        "claim_polarity": rule.claim_polarity,
        "required_evidence_kinds": list(rule.required_evidence_kinds),
        "required_coverage_dimensions": list(rule.required_coverage_dimensions),
        "positive_dependencies": {key: list(values) for key, values in rule.positive_dependencies.items()},
        "query_language_version": GRAPH_RULE_QUERY_LANGUAGE_VERSION,
        "evaluator_version": GRAPH_RULE_EVALUATOR_VERSION,
        "query_sha256": query_sha256,
        "rule_registry_sha256": registry_sha256,
        "source_snapshot_id": installation.source_manifest["source_snapshot_id"],
        "claim_id": installation.coverage_manifest.claim_id,
        "proposition_id": installation.coverage_manifest.proposition_id,
        "subject_id": installation.coverage_manifest.subject_id,
        "scope_id": installation.coverage_manifest.scope_id,
        "base_graph_snapshot_id": installation.base_graph_manifest["graph_snapshot_id"],
        "parent_graph_snapshot_id": (installation.v2_manifest.get("parent") or {}).get("graph_snapshot_id"),
        "graph_schema_version": graph_schema_version,
        "graph_snapshot_v2_id": installation.v2_manifest["graph_snapshot_id"],
        "projection_verification_id": installation.installation_verification["verification_id"],
        "graph_content_sha256": graph_content_sha256,
        "coverage_manifest_id": installation.coverage_manifest.manifest_id,
        "coverage_manifest_sha256": installation.coverage_manifest.manifest_sha256,
        "coverage_registry_id": installation.coverage_manifest.registry_id,
        "coverage_registry_sha256": installation.coverage_manifest.registry_sha256,
        "rule_coverage_plan_sha256": installation.plan.plan_sha256,
        "source_coverage_status": coverage_status,
        "matches": matches,
        "unbound_predicates": unbound,
        "negative_inference_permitted": False,
        "semantic_acceptance_count": 0,
        "findings_created": 0,
        "obligations_satisfied": 0,
        "limitations": [
            "Positive graph-pattern matches describe represented graph structure only.",
            "No-match results are not rule satisfaction or repository-wide absence.",
            "This evaluator does not validate scientific or domain truth.",
        ],
    }
    result = {
        **result_payload,
        "evaluation_sha256": canonical_digest(result_payload),
    }
    return result
