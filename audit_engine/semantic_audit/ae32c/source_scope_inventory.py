"""Git-object-backed verification of canonical assessment source scope.

This verifier reconciles the complete committed-tree inventory with the
externally pinned scope, the source/extractor evidence chain and the exact
base/child graph snapshots. It is a structural completeness receipt, not a
claim that extracted observations are semantically true.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, Mapping

from audit_engine.semantic_audit.ae32c.ae32b_projection_orchestrator import (
    AE32BProjectionInstallation,
)
from audit_engine.semantic_audit.ae32c.assessment_trust import (
    CanonicalAssessmentScope,
    canonical_trust_json,
)
from audit_engine.semantic_audit.ae32c.graph_canonicalization import canonicalize_graph
from audit_engine.semantic_audit.ae32c.graph_snapshot_v2_verifier import (
    verify_graph_snapshot_v2,
)
from audit_engine.semantic_audit.ae32c.git_object_source import (
    GitObjectSourceError,
    GitObjectSourceProvider,
)
from audit_engine.semantic_audit.ae32c.graph_rule_finding_candidates import (
    GraphRuleCandidateSet,
)
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.epistemic.extractor_execution import (
    verify_extractor_execution_report,
)
from audit_engine.semantic_audit.epistemic.source_inventory import (
    verify_source_extractor_inventory,
)
from audit_engine.semantic_audit.epistemic.typed_evidence import (
    verify_typed_evidence_observation_bundle,
)


class SourceScopeInventoryError(ValueError):
    """The committed source inventory cannot be proven complete in scope."""


_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_LFS_PREFIX = b"version https://git-lfs.github.com/spec/v1\n"
_WINDOWS_RESERVED = frozenset({
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
})
# In-process capability: a digest commits receipt content but does not prove
# that the verifier actually executed. Only the verifier attaches this seal.
_SOURCE_SCOPE_VERIFICATION_CAPABILITY = object()


@dataclass(frozen=True)
class VerifiedSourceScopeInventory:
    schema: str
    source_snapshot_id: str
    commit_oid: str
    root_tree_oid: str
    source_inventory_sha256: str
    source_entry_count: int
    in_scope_source_count: int
    excluded_source_count: int
    out_of_scope_source_count: int
    in_scope_inventory_sha256: str
    policy_id: str
    policy_sha256: str
    scope_id: str
    scope_version: str
    scope_definition_sha256: str
    repository_id: int
    claim_id: str
    candidate_set_sha256: str
    rule_id: str
    rule_coverage_plan_sha256: str
    coverage_manifest_sha256: str
    extractor_inventory_sha256: str
    execution_report_sha256: str
    typed_observation_bundle_sha256: str
    base_graph_snapshot_id: str
    graph_snapshot_v2_id: str
    graph_manifest_sha256: str
    graph_content_sha256: str
    graph_coverage_sha256: str
    projection_verification_id: str
    source_units: tuple[tuple[str, str, str, str, str, str], ...]
    source_scope_verified: bool
    receipt_sha256: str
    _verification_capability: object = field(repr=False, compare=False, init=False, default=None)

    def payload(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "source_snapshot_id": self.source_snapshot_id,
            "commit_oid": self.commit_oid,
            "root_tree_oid": self.root_tree_oid,
            "source_inventory_sha256": self.source_inventory_sha256,
            "source_entry_count": self.source_entry_count,
            "in_scope_source_count": self.in_scope_source_count,
            "excluded_source_count": self.excluded_source_count,
            "out_of_scope_source_count": self.out_of_scope_source_count,
            "in_scope_inventory_sha256": self.in_scope_inventory_sha256,
            "policy_id": self.policy_id,
            "policy_sha256": self.policy_sha256,
            "scope_id": self.scope_id,
            "scope_version": self.scope_version,
            "scope_definition_sha256": self.scope_definition_sha256,
            "repository_id": self.repository_id,
            "claim_id": self.claim_id,
            "candidate_set_sha256": self.candidate_set_sha256,
            "rule_id": self.rule_id,
            "rule_coverage_plan_sha256": self.rule_coverage_plan_sha256,
            "coverage_manifest_sha256": self.coverage_manifest_sha256,
            "extractor_inventory_sha256": self.extractor_inventory_sha256,
            "execution_report_sha256": self.execution_report_sha256,
            "typed_observation_bundle_sha256": self.typed_observation_bundle_sha256,
            "base_graph_snapshot_id": self.base_graph_snapshot_id,
            "graph_snapshot_v2_id": self.graph_snapshot_v2_id,
            "graph_manifest_sha256": self.graph_manifest_sha256,
            "graph_content_sha256": self.graph_content_sha256,
            "graph_coverage_sha256": self.graph_coverage_sha256,
            "projection_verification_id": self.projection_verification_id,
            "source_units": [list(row) for row in self.source_units],
            "source_scope_verified": self.source_scope_verified,
        }


def _within(path: str, root: str) -> bool:
    return path == root or path.startswith(root + "/")


def _path_alias_key(path: str) -> tuple[str, str]:
    normalized = unicodedata.normalize("NFC", path)
    return normalized, normalized.casefold()


def _validate_portable_path(path: str) -> None:
    if (
        not isinstance(path, str) or not path or path.startswith("/")
        or "\\" in path or any(part in {"", ".", ".."} for part in path.split("/"))
    ):
        raise SourceScopeInventoryError("source_scope_path_not_canonical")
    if path != unicodedata.normalize("NFC", path):
        raise SourceScopeInventoryError("source_scope_path_not_unicode_nfc")
    for segment in path.split("/"):
        if segment.endswith((" ", ".")) or ":" in segment:
            raise SourceScopeInventoryError("source_scope_path_has_platform_alias")
        device_stem = segment.split(".", 1)[0].upper()
        if device_stem in _WINDOWS_RESERVED:
            raise SourceScopeInventoryError("source_scope_path_has_reserved_device_alias")


def _scope_definition_digest(scope: CanonicalAssessmentScope) -> str:
    payload = {
        "scope_id": scope.scope_id,
        "scope_version": scope.scope_version,
        "repository_id": scope.repository_id,
        "include_paths": list(scope.include_paths),
        "exclude_paths": list(scope.exclude_paths),
    }
    return hashlib.sha256(canonical_trust_json(payload)).hexdigest()


def _candidate_set_identity(candidate_set: GraphRuleCandidateSet) -> None:
    evaluation = dict(candidate_set.evaluation)
    evaluation_payload = {key: value for key, value in evaluation.items()
                          if key != "evaluation_sha256"}
    if evaluation.get("evaluation_sha256") != canonical_digest(evaluation_payload):
        raise SourceScopeInventoryError("candidate_set_evaluation_digest_invalid")
    payload = {
        "schema": "ae32c/graph-rule-candidate-set/v1",
        "status": candidate_set.status,
        "rule_id": evaluation.get("rule_id"),
        "evaluation_sha256": evaluation.get("evaluation_sha256"),
        "candidate_ids": sorted(row.get("candidate_id") for row in candidate_set.candidates),
    }
    if candidate_set.candidate_set_sha256 != canonical_digest(payload):
        raise SourceScopeInventoryError("candidate_set_identity_invalid")


def _file_nodes(graph: Any, scope: CanonicalAssessmentScope) -> dict[str, Mapping[str, Any]]:
    records = canonicalize_graph(graph)
    result: dict[str, Mapping[str, Any]] = {}
    for node in records["nodes"]:
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id.startswith("file:"):
            continue
        path = node_id[len("file:"):]
        if scope.contains_path(path):
            if path in result:
                raise SourceScopeInventoryError("graph_file_node_path_ambiguous")
            result[path] = node
    return result


def verify_source_scope_inventory(
    *,
    tools: Any,
    installation: AE32BProjectionInstallation,
    candidate_set: GraphRuleCandidateSet,
    scope: CanonicalAssessmentScope,
    policy_id: str,
    policy_sha256: str,
) -> VerifiedSourceScopeInventory:
    """Verify every source unit in the exact canonical scope against Git and graph.

    A source unit is counted as represented only when the committed Git object
    is a readable regular-file blob and both the base and verified child graph
    contain the matching file:<path> node with the same content SHA-256.
    Symlinks, gitlinks, LFS pointers, unreadable blobs and portable-path aliases
    are rejected when they fall inside the declared scope.
    """
    if not isinstance(installation, AE32BProjectionInstallation):
        raise SourceScopeInventoryError("verified_ae32b_installation_required")
    if not isinstance(candidate_set, GraphRuleCandidateSet):
        raise SourceScopeInventoryError("verified_graph_rule_candidate_set_required")
    if not isinstance(scope, CanonicalAssessmentScope):
        raise SourceScopeInventoryError("canonical_assessment_scope_required")
    if tools is None or getattr(tools, "graph", None) is None:
        raise SourceScopeInventoryError("installed_graph_tools_required")
    if not isinstance(installation.source_reader, GitObjectSourceProvider):
        raise SourceScopeInventoryError("immutable_git_object_source_provider_required")
    if not isinstance(policy_id, str) or not policy_id.strip():
        raise SourceScopeInventoryError("pinned_assessment_policy_id_required")
    if not isinstance(policy_sha256, str) or not _SHA256.fullmatch(policy_sha256):
        raise SourceScopeInventoryError("pinned_assessment_policy_digest_invalid")
    if not _SHA256.fullmatch(scope.definition_sha256):
        raise SourceScopeInventoryError("canonical_scope_definition_digest_invalid")
    if _scope_definition_digest(scope) != scope.definition_sha256:
        raise SourceScopeInventoryError("canonical_scope_definition_digest_mismatch")

    source_manifest = installation.source_manifest
    source_reader = installation.source_reader
    source_identity = source_reader.snapshot_identity()
    source = source_manifest.get("source", {})
    source_inventory = source_manifest.get("source_inventory", {})
    if (
        source_manifest.get("status") != "VERIFIED"
        or source_manifest.get("verification", {}).get("status") != "VERIFIED"
        or source_identity.get("source_snapshot_id") != source_manifest.get("source_snapshot_id")
        or source_identity.get("source_inventory_sha256") != source_inventory.get("sha256")
        or source_identity.get("commit_oid") != source.get("commit_oid")
        or source_identity.get("root_tree_oid") != source.get("root_tree_oid")
    ):
        raise SourceScopeInventoryError("verified_git_source_identity_mismatch")
    if installation.claim.scope_id != scope.scope_id:
        raise SourceScopeInventoryError("claim_scope_does_not_match_canonical_scope")
    if candidate_set.claim != installation.claim:
        raise SourceScopeInventoryError("candidate_set_claim_mismatch")
    if candidate_set.coverage_plan != installation.plan:
        raise SourceScopeInventoryError("candidate_set_coverage_plan_mismatch")
    if candidate_set.coverage_manifest != installation.coverage_manifest:
        raise SourceScopeInventoryError("candidate_set_coverage_manifest_mismatch")
    _candidate_set_identity(candidate_set)
    evaluation = candidate_set.evaluation
    if (
        evaluation.get("source_snapshot_id") != source_manifest.get("source_snapshot_id")
        or evaluation.get("graph_snapshot_v2_id") != installation.v2_manifest.get("graph_snapshot_id")
        or evaluation.get("projection_verification_id") != installation.installation_verification.get("verification_id")
        or evaluation.get("claim_id") != installation.claim.claim_id
        or evaluation.get("scope_id") != scope.scope_id
        or evaluation.get("rule_coverage_plan_sha256") != installation.plan.plan_sha256
        or evaluation.get("coverage_manifest_sha256") != installation.coverage_manifest.manifest_sha256
    ):
        raise SourceScopeInventoryError("candidate_set_snapshot_scope_or_coverage_binding_mismatch")

    try:
        verify_source_extractor_inventory(source_manifest, installation.inventory)
        verify_extractor_execution_report(
            source_manifest, installation.inventory, installation.execution_report,
            source_reader=source_reader,
        )
        verify_typed_evidence_observation_bundle(
            installation.typed_observation_bundle,
            plan=installation.plan,
            source_manifest=source_manifest,
            inventory=installation.inventory,
            execution_report=installation.execution_report,
            source_reader=source_reader,
        )
    except Exception as exc:
        raise SourceScopeInventoryError(
            "source_extractor_evidence_replay_failed:" + type(exc).__name__
        ) from exc

    try:
        graph_verification = verify_graph_snapshot_v2(
            manifest=installation.v2_manifest,
            envelope=installation.envelope,
            base_graph=installation.base_graph,
            base_graph_manifest=installation.base_graph_manifest,
            projected_graph=tools.graph,
            projection_manifest=installation.projection_manifest,
            source_manifest=source_manifest,
            claim=installation.claim,
            plan=installation.plan,
            coverage_manifest=installation.coverage_manifest,
            inventory=installation.inventory,
            execution_report=installation.execution_report,
            typed_observation_bundle=installation.typed_observation_bundle,
            source_reader=source_reader,
            evidence_report=tools.report,
        )
    except Exception as exc:
        raise SourceScopeInventoryError(
            "graph_snapshot_independent_verification_failed:" + type(exc).__name__
        ) from exc
    if (
        graph_verification.manifest.get("verification_id")
        != installation.installation_verification.get("verification_id")
    ):
        raise SourceScopeInventoryError("graph_projection_verification_receipt_mismatch")

    base_manifest = installation.base_graph_manifest
    graph_manifest = installation.v2_manifest
    graph_coverage = graph_manifest.get("coverage")
    if (
        base_manifest.get("source_snapshot_id") != source_manifest.get("source_snapshot_id")
        or (base_manifest.get("source") or {}).get("source_inventory_sha256") != source_inventory.get("sha256")
        or (graph_manifest.get("source") or {}).get("source_inventory_sha256") != source_inventory.get("sha256")
        or (graph_manifest.get("identity") or {}).get("source_inventory_sha256") != source_inventory.get("sha256")
        or not isinstance(graph_coverage, Mapping)
        or graph_manifest.get("coverage_sha256") != canonical_digest(dict(graph_coverage))
        or graph_coverage.get("status") != "COMPLETE_WITH_DECLARED_EXCLUSIONS"
        or graph_coverage.get("source_unit_count") != len(source_reader.entries)
        or graph_coverage.get("unaccounted_count") != 0
        or base_manifest.get("coverage_sha256") != graph_manifest.get("coverage_sha256")
        or graph_manifest.get("authority", {}).get("source_coverage_denominator_preserved") is not True
    ):
        raise SourceScopeInventoryError("graph_source_coverage_denominator_not_verified")

    entries = list(source_reader.iter_entries())
    inventory_units = installation.inventory.get("source_units")
    if not isinstance(inventory_units, list) or len(inventory_units) != len(entries):
        raise SourceScopeInventoryError("source_extractor_inventory_entry_count_mismatch")
    unit_by_path = {row.get("path"): row for row in inventory_units if isinstance(row, Mapping)}
    if len(unit_by_path) != len(inventory_units) or set(unit_by_path) != {row.get("path") for row in entries}:
        raise SourceScopeInventoryError("source_extractor_inventory_path_set_mismatch")
    manifest_entries = source_inventory.get("entries")
    if not isinstance(manifest_entries, list) or len(manifest_entries) != len(entries):
        raise SourceScopeInventoryError("verified_git_manifest_entry_count_mismatch")
    git_manifest_by_path = {
        row.get("path"): row for row in manifest_entries if isinstance(row, Mapping)
    }
    if (
        len(git_manifest_by_path) != len(manifest_entries)
        or set(git_manifest_by_path) != {row.get("path") for row in entries}
    ):
        raise SourceScopeInventoryError("verified_git_manifest_path_set_mismatch")

    aliases: dict[tuple[str, str], str] = {}
    classified: list[tuple[dict[str, Any], str]] = []
    for entry in entries:
        path = entry.get("path")
        in_scope = scope.contains_path(path)
        if in_scope:
            _validate_portable_path(path)
        for key in _path_alias_key(path):
            previous = aliases.get((key, key))
            if previous is not None and previous != path and (in_scope or scope.contains_path(previous)):
                raise SourceScopeInventoryError("source_scope_path_alias_collision")
            aliases[(key, key)] = path
        included = any(_within(path, root) for root in scope.include_paths)
        excluded = any(_within(path, root) for root in scope.exclude_paths)
        disposition = "IN_SCOPE" if in_scope else "EXCLUDED_BY_SCOPE" if included and excluded else "OUTSIDE_SCOPE"
        classified.append((entry, disposition))

    base_files = _file_nodes(installation.base_graph, scope)
    child_files = _file_nodes(tools.graph, scope)
    base_coverage_units = graph_coverage.get("source_units")
    if not isinstance(base_coverage_units, list):
        raise SourceScopeInventoryError("graph_source_coverage_units_missing")
    coverage_by_path = {
        row.get("path"): row for row in base_coverage_units if isinstance(row, Mapping)
    }
    if len(coverage_by_path) != len(base_coverage_units):
        raise SourceScopeInventoryError("graph_source_coverage_path_ambiguous")
    in_scope_units: list[tuple[str, str, str, str, str, str]] = []
    for entry, disposition in classified:
        path = entry["path"]
        unit = unit_by_path[path]
        git_manifest_entry = git_manifest_by_path[path]
        if (
            entry.get("path") != path
            or git_manifest_entry.get("mode") != entry.get("mode")
            or git_manifest_entry.get("object_type") != entry.get("object_type")
            or git_manifest_entry.get("git_object_oid") != entry.get("git_object_oid")
            or git_manifest_entry.get("content_sha256") != entry.get("content_sha256")
            or unit.get("mode") != entry.get("mode")
            or unit.get("object_type") != entry.get("object_type")
            or unit.get("content_sha256") != entry.get("content_sha256")
        ):
            raise SourceScopeInventoryError("source_unit_git_inventory_binding_mismatch:" + path)
        if disposition != "IN_SCOPE":
            continue
        if entry.get("object_type") != "blob" or entry.get("mode") not in {"100644", "100755"}:
            raise SourceScopeInventoryError("in_scope_source_entry_not_regular_blob:" + path)
        coverage_unit = coverage_by_path.get(path)
        if not isinstance(coverage_unit, Mapping):
            raise SourceScopeInventoryError("in_scope_source_unit_missing_graph_coverage:" + path)
        if (
            coverage_unit.get("mode") != entry.get("mode")
            or coverage_unit.get("object_type") != entry.get("object_type")
            or coverage_unit.get("git_object_oid") != entry.get("git_object_oid")
            or coverage_unit.get("source_content_sha256") != entry.get("content_sha256")
            or coverage_unit.get("status") != "represented"
        ):
            raise SourceScopeInventoryError("in_scope_graph_coverage_unit_not_represented:" + path)
        try:
            prefix, _size = source_reader.read_entry_prefix(path, max_bytes=128)
        except Exception as exc:
            raise SourceScopeInventoryError("in_scope_git_blob_unreadable:" + path) from exc
        if prefix.startswith(_LFS_PREFIX):
            raise SourceScopeInventoryError("in_scope_lfs_pointer_payload_unverified:" + path)
        node = base_files.get(path)
        child_node = child_files.get(path)
        if node is None or child_node is None:
            raise SourceScopeInventoryError("in_scope_source_unit_missing_graph_file_node:" + path)
        expected_hash = entry.get("content_sha256")
        if (
            node.get("attributes", {}).get("sha256") != expected_hash
            or child_node.get("attributes", {}).get("sha256") != expected_hash
        ):
            raise SourceScopeInventoryError("in_scope_graph_file_node_content_mismatch:" + path)
        in_scope_units.append((
            path, entry["mode"], entry["object_type"], entry["git_object_oid"],
            expected_hash, node.get("type", ""),
        ))

    expected_paths = {row[0] for row in in_scope_units}
    if set(base_files) != expected_paths or set(child_files) != expected_paths:
        raise SourceScopeInventoryError("graph_source_file_node_inventory_not_one_to_one")
    if not in_scope_units:
        raise SourceScopeInventoryError("canonical_scope_contains_no_source_units")

    in_scope_units.sort(key=lambda row: row[0].encode("utf-8"))
    counts = {
        "source_entry_count": len(entries),
        "in_scope_source_count": len(in_scope_units),
        "excluded_source_count": sum(state == "EXCLUDED_BY_SCOPE" for _, state in classified),
        "out_of_scope_source_count": sum(state == "OUTSIDE_SCOPE" for _, state in classified),
    }
    scope_inventory_payload = {
        "schema": "ae32c/canonical-source-scope-inventory/v1",
        "source_snapshot_id": source_manifest["source_snapshot_id"],
        "source_inventory_sha256": source_inventory["sha256"],
        "scope_id": scope.scope_id,
        "scope_version": scope.scope_version,
        "scope_definition_sha256": scope.definition_sha256,
        "counts": counts,
        "source_units": [list(row) for row in in_scope_units],
    }
    in_scope_digest = canonical_digest(scope_inventory_payload)
    payload = {
        "schema": "ae32c/verified-source-scope-inventory/v1",
        "source_snapshot_id": source_manifest["source_snapshot_id"],
        "commit_oid": source.get("commit_oid"),
        "root_tree_oid": source.get("root_tree_oid"),
        "source_inventory_sha256": source_inventory["sha256"],
        **counts,
        "in_scope_inventory_sha256": in_scope_digest,
        "policy_id": policy_id,
        "policy_sha256": policy_sha256,
        "scope_id": scope.scope_id,
        "scope_version": scope.scope_version,
        "scope_definition_sha256": scope.definition_sha256,
        "repository_id": scope.repository_id,
        "claim_id": installation.claim.claim_id,
        "candidate_set_sha256": candidate_set.candidate_set_sha256,
        "rule_id": evaluation["rule_id"],
        "rule_coverage_plan_sha256": installation.plan.plan_sha256,
        "coverage_manifest_sha256": installation.coverage_manifest.manifest_sha256,
        "extractor_inventory_sha256": installation.inventory["inventory_sha256"],
        "execution_report_sha256": installation.execution_report["report_sha256"],
        "typed_observation_bundle_sha256": installation.typed_observation_bundle["bundle_sha256"],
        "base_graph_snapshot_id": base_manifest["graph_snapshot_id"],
        "graph_snapshot_v2_id": graph_manifest["graph_snapshot_id"],
        "graph_manifest_sha256": graph_manifest["manifest_sha256"],
        "graph_content_sha256": graph_manifest["graph"]["content_sha256"],
        "graph_coverage_sha256": graph_manifest["coverage_sha256"],
        "projection_verification_id": graph_verification.manifest["verification_id"],
        "source_units": [list(row) for row in in_scope_units],
        "source_scope_verified": True,
    }
    digest = canonical_digest(payload)
    receipt = VerifiedSourceScopeInventory(
        schema=payload["schema"],
        source_snapshot_id=payload["source_snapshot_id"],
        commit_oid=payload["commit_oid"],
        root_tree_oid=payload["root_tree_oid"],
        source_inventory_sha256=payload["source_inventory_sha256"],
        source_entry_count=payload["source_entry_count"],
        in_scope_source_count=payload["in_scope_source_count"],
        excluded_source_count=payload["excluded_source_count"],
        out_of_scope_source_count=payload["out_of_scope_source_count"],
        in_scope_inventory_sha256=payload["in_scope_inventory_sha256"],
        policy_id=payload["policy_id"],
        policy_sha256=payload["policy_sha256"],
        scope_id=payload["scope_id"],
        scope_version=payload["scope_version"],
        scope_definition_sha256=payload["scope_definition_sha256"],
        repository_id=payload["repository_id"],
        claim_id=payload["claim_id"],
        candidate_set_sha256=payload["candidate_set_sha256"],
        rule_id=payload["rule_id"],
        rule_coverage_plan_sha256=payload["rule_coverage_plan_sha256"],
        coverage_manifest_sha256=payload["coverage_manifest_sha256"],
        extractor_inventory_sha256=payload["extractor_inventory_sha256"],
        execution_report_sha256=payload["execution_report_sha256"],
        typed_observation_bundle_sha256=payload["typed_observation_bundle_sha256"],
        base_graph_snapshot_id=payload["base_graph_snapshot_id"],
        graph_snapshot_v2_id=payload["graph_snapshot_v2_id"],
        graph_manifest_sha256=payload["graph_manifest_sha256"],
        graph_content_sha256=payload["graph_content_sha256"],
        graph_coverage_sha256=payload["graph_coverage_sha256"],
        projection_verification_id=payload["projection_verification_id"],
        source_units=tuple(in_scope_units),
        source_scope_verified=True,
        receipt_sha256=digest,
    )
    object.__setattr__(
        receipt, "_verification_capability", _SOURCE_SCOPE_VERIFICATION_CAPABILITY,
    )
    return receipt


def verify_source_scope_receipt(
    receipt: VerifiedSourceScopeInventory,
) -> bool:
    if not isinstance(receipt, VerifiedSourceScopeInventory):
        return False
    if receipt.source_scope_verified is not True:
        return False
    if receipt._verification_capability is not _SOURCE_SCOPE_VERIFICATION_CAPABILITY:
        return False
    counts = {
        "source_entry_count": receipt.source_entry_count,
        "in_scope_source_count": receipt.in_scope_source_count,
        "excluded_source_count": receipt.excluded_source_count,
        "out_of_scope_source_count": receipt.out_of_scope_source_count,
    }
    if any(type(value) is not int or value < 0 for value in counts.values()):
        return False
    if (
        receipt.source_entry_count
        != receipt.in_scope_source_count + receipt.excluded_source_count
        + receipt.out_of_scope_source_count
        or len(receipt.source_units) != receipt.in_scope_source_count
    ):
        return False
    if any(
        not isinstance(row, tuple) or len(row) != 6
        or not all(isinstance(value, str) and value for value in row)
        for row in receipt.source_units
    ):
        return False
    paths = [row[0] for row in receipt.source_units]
    if paths != sorted(set(paths), key=lambda value: value.encode("utf-8")):
        return False
    scope_inventory_payload = {
        "schema": "ae32c/canonical-source-scope-inventory/v1",
        "source_snapshot_id": receipt.source_snapshot_id,
        "source_inventory_sha256": receipt.source_inventory_sha256,
        "scope_id": receipt.scope_id,
        "scope_version": receipt.scope_version,
        "scope_definition_sha256": receipt.scope_definition_sha256,
        "counts": counts,
        "source_units": [list(row) for row in receipt.source_units],
    }
    if canonical_digest(scope_inventory_payload) != receipt.in_scope_inventory_sha256:
        return False
    return canonical_digest(receipt.payload()) == receipt.receipt_sha256
