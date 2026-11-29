"""Deterministic, source-bound projection of AE-32C findings into AE-29.

This module creates a provenance bridge only. It does not create a neural
handoff, propose a repair, authorize a mutation, or advance an AE-29 session.
"""
from __future__ import annotations

import copy
import hashlib
from collections.abc import Mapping, Sequence
from typing import Any

from audit_engine.semantic_audit.ae29.controller import (
    IterativeAuditError,
    RepositorySnapshot,
    make_audit_report,
    make_finding,
    validate_audit_report,
)
from tools.ae32c_graph_snapshot import (
    GraphSnapshotError,
    _verify_source_manifest,
    digest,
    verify_graph_manifest,
)

HANDOFF_SCHEMA = "ae29/ae32c-finding-handoff/v1"
ADAPTER_ID = "ae32c-finding-ledger-adapter"
ADAPTER_VERSION = "1.0.0"


class AE32CBridgeError(ValueError):
    """An AE-32C finding cannot be safely projected into an AE-29 snapshot."""


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _require_digest(value: Any, label: str) -> str:
    if not isinstance(value, str) or len(value) != 64:
        raise AE32CBridgeError(label + "_invalid")
    try:
        int(value, 16)
    except ValueError as exc:
        raise AE32CBridgeError(label + "_invalid") from exc
    return value


def _source_inventory(source_manifest: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    inventory = source_manifest.get("source_inventory")
    entries = inventory.get("entries") if isinstance(inventory, Mapping) else None
    if not isinstance(entries, list):
        raise AE32CBridgeError("source_inventory_invalid")
    result: dict[str, dict[str, Any]] = {}
    for entry in entries:
        if not isinstance(entry, Mapping):
            raise AE32CBridgeError("source_inventory_entry_invalid")
        path = entry.get("path")
        if not isinstance(path, str) or not path or path in result:
            raise AE32CBridgeError("source_inventory_path_invalid_or_duplicate")
        result[path] = dict(entry)
    return result


def _verify_inputs(
    source_manifest: Mapping[str, Any],
    graph_manifest: Mapping[str, Any],
) -> tuple[dict[str, Any], dict[str, Any], dict[str, dict[str, Any]]]:
    if not isinstance(source_manifest, Mapping) or not isinstance(graph_manifest, Mapping):
        raise AE32CBridgeError("source_or_graph_manifest_invalid")
    source = copy.deepcopy(dict(source_manifest))
    graph = copy.deepcopy(dict(graph_manifest))
    try:
        commit_oid = source.get("source", {}).get("commit_oid")
        _verify_source_manifest(source, commit_oid)
        verify_graph_manifest(graph)
    except (GraphSnapshotError, AttributeError, TypeError, KeyError) as exc:
        raise AE32CBridgeError("upstream_manifest_verification_failed:" + str(exc)) from exc

    source_identity = source.get("source", {})
    graph_source = graph.get("source", {})
    if source.get("source_snapshot_id") != graph.get("source_snapshot_id"):
        raise AE32CBridgeError("source_snapshot_identity_mismatch")
    if source_identity.get("commit_oid") != graph_source.get("commit_oid"):
        raise AE32CBridgeError("source_commit_identity_mismatch")
    if source_identity.get("root_tree_oid") != graph_source.get("root_tree_oid"):
        raise AE32CBridgeError("source_root_tree_identity_mismatch")
    inventory_digest = source.get("source_inventory", {}).get("sha256")
    if inventory_digest != graph_source.get("source_inventory_sha256"):
        raise AE32CBridgeError("source_inventory_identity_mismatch")
    worktree = source.get("materialization", {}).get("worktree", {})
    if worktree.get("clean") is not True:
        raise AE32CBridgeError("source_worktree_not_verified_clean")
    return source, graph, _source_inventory(source)


def _verify_bounded_snapshot(
    snapshot: RepositorySnapshot,
    inventory: Mapping[str, Mapping[str, Any]],
) -> dict[str, str]:
    if not isinstance(snapshot, RepositorySnapshot):
        raise AE32CBridgeError("ae29_repository_snapshot_required")
    hashes: dict[str, str] = {}
    for path, content in snapshot.files.items():
        entry = inventory.get(path)
        if not isinstance(entry, Mapping):
            raise AE32CBridgeError("ae29_snapshot_path_not_in_source_inventory:" + path)
        if entry.get("object_type") != "blob" or entry.get("mode") not in {"100644", "100755"}:
            raise AE32CBridgeError("ae29_snapshot_path_not_regular_blob:" + path)
        expected = entry.get("content_sha256")
        observed = _sha256_bytes(content)
        if not isinstance(expected, str) or observed != expected:
            raise AE32CBridgeError("ae29_snapshot_source_digest_mismatch:" + path)
        hashes[path] = observed
    if not hashes:
        raise AE32CBridgeError("ae29_snapshot_empty")
    return hashes


def build_ae32c_finding_handoff(
    source_manifest: Mapping[str, Any],
    graph_manifest: Mapping[str, Any],
    snapshot: RepositorySnapshot,
    target_finding_ids: Sequence[str],
    *,
    adapter_version: str = ADAPTER_VERSION,
) -> dict[str, Any]:
    """Project selected evidence-bound AE-32C findings into an AE-29 audit.

    The AE-29 snapshot may be a bounded subset of the Git source tree. Every
    selected finding's evidence path must be present in that subset and have
    the same byte digest as the AE-32C source inventory and finding ledger.
    """
    source, graph, inventory = _verify_inputs(source_manifest, graph_manifest)
    snapshot_hashes = _verify_bounded_snapshot(snapshot, inventory)

    if not isinstance(target_finding_ids, Sequence) or isinstance(target_finding_ids, (str, bytes)):
        raise AE32CBridgeError("target_finding_ids_invalid")
    targets = list(target_finding_ids)
    if not targets or any(not isinstance(item, str) or not item for item in targets):
        raise AE32CBridgeError("target_finding_ids_empty_or_invalid")
    if len(targets) != len(set(targets)):
        raise AE32CBridgeError("target_finding_ids_duplicate")
    targets = sorted(targets)

    ledger = graph.get("finding_ledger", {})
    ledger_findings = ledger.get("findings", []) if isinstance(ledger, Mapping) else []
    if not isinstance(ledger_findings, list):
        raise AE32CBridgeError("finding_ledger_findings_invalid")
    by_id: dict[str, dict[str, Any]] = {}
    for item in ledger_findings:
        if not isinstance(item, Mapping) or not isinstance(item.get("finding_id"), str):
            raise AE32CBridgeError("finding_ledger_entry_invalid")
        if item["finding_id"] in by_id:
            raise AE32CBridgeError("finding_ledger_identity_duplicate")
        by_id[item["finding_id"]] = dict(item)

    projected: list[dict[str, Any]] = []
    crosswalk: list[dict[str, Any]] = []
    for finding_id in targets:
        finding = by_id.get(finding_id)
        if finding is None:
            raise AE32CBridgeError("target_finding_not_in_ledger:" + finding_id)
        if finding.get("claim_status") != "EVIDENCE_BOUND":
            raise AE32CBridgeError(
                "target_finding_not_evidence_bound:" + finding_id + ":" +
                str(finding.get("claim_status"))
            )
        rule_id = finding.get("rule_id")
        severity = finding.get("severity")
        title = finding.get("title")
        statement = finding.get("statement")
        evidence = finding.get("evidence")
        if not all(isinstance(value, str) and value for value in (rule_id, severity, title, statement)):
            raise AE32CBridgeError("target_finding_required_field_missing:" + finding_id)
        if not isinstance(evidence, list) or not evidence:
            raise AE32CBridgeError("target_finding_evidence_missing:" + finding_id)

        evidence_crosswalk: list[dict[str, Any]] = []
        evidence_paths: set[str] = set()
        for reference in evidence:
            if not isinstance(reference, Mapping):
                raise AE32CBridgeError("target_finding_evidence_record_invalid:" + finding_id)
            path = reference.get("source_path")
            source_hash = reference.get("source_content_sha256")
            graph_node_id = reference.get("graph_node_id")
            line = reference.get("line")
            if not isinstance(path, str) or path not in snapshot_hashes:
                raise AE32CBridgeError("ae29_snapshot_missing_finding_evidence:" + finding_id)
            _require_digest(source_hash, "finding_source_content_sha256")
            if source_hash != snapshot_hashes[path]:
                raise AE32CBridgeError("finding_evidence_snapshot_digest_mismatch:" + path)
            if graph_node_id != "file:" + path:
                raise AE32CBridgeError("finding_evidence_graph_node_mismatch:" + path)
            if line is not None and (type(line) is not int or line < 1):
                raise AE32CBridgeError("finding_evidence_line_invalid:" + path)
            evidence_paths.add(path)
            evidence_crosswalk.append({
                "source_path": path,
                "source_content_sha256": source_hash,
                "graph_node_id": graph_node_id,
                "line": line,
                "kind": reference.get("kind"),
                "detail_sha256": _require_digest(reference.get("detail_sha256"), "finding_detail_sha256"),
            })

        # "open" is AE-29 workflow state, not a claim that AE-32C established
        # semantic truth. The original claim status and limitation remain in
        # the crosswalk and upstream finding-ledger digest.
        projected_finding = make_finding(
            snapshot,
            finding_id=finding_id,
            rule_id=rule_id,
            category="ae32c",
            severity=severity,
            title=title,
            message=statement,
            evidence_paths=sorted(evidence_paths),
            status="open",
        )
        projected.append(projected_finding)
        crosswalk.append({
            "ae32c_finding_id": finding_id,
            "ae32c_finding_record_sha256": digest(finding),
            "ae32c_rule_id": rule_id,
            "ae32c_rule_version": finding.get("rule_version"),
            "ae32c_claim_status": finding.get("claim_status"),
            "ae32c_status_reason": finding.get("status_reason"),
            "limitation": finding.get("limitation"),
            "ae29_finding_id": projected_finding["finding_id"],
            "ae29_finding_fingerprint": projected_finding["finding_fingerprint"],
            "evidence": sorted(evidence_crosswalk, key=lambda item: (
                item["source_path"], item["line"] or 0, item["kind"] or ""
            )),
        })

    adapter_run_sha256 = digest({
        "adapter_id": ADAPTER_ID,
        "adapter_version": adapter_version,
        "source_snapshot_id": source["source_snapshot_id"],
        "graph_snapshot_id": graph["graph_snapshot_id"],
        "finding_ledger_sha256": ledger["ledger_sha256"],
        "ae29_snapshot_sha256": snapshot.snapshot_sha256,
        "target_finding_ids": targets,
    })
    audit_report = make_audit_report(
        snapshot,
        projected,
        auditor_id=ADAPTER_ID,
        auditor_version=adapter_version,
        run_sha256=adapter_run_sha256,
    )
    audit_report = validate_audit_report(snapshot, audit_report)

    payload = {
        "schema_version": HANDOFF_SCHEMA,
        "handoff_kind": "deterministic_ae32c_finding_projection",
        "adapter": {"id": ADAPTER_ID, "version": adapter_version},
        "source": {
            "source_snapshot_id": source["source_snapshot_id"],
            "manifest_sha256": source["manifest_sha256"],
            "commit_oid": source["source"]["commit_oid"],
            "root_tree_oid": source["source"]["root_tree_oid"],
            "source_inventory_sha256": source["source_inventory"]["sha256"],
        },
        "graph": {
            "graph_snapshot_id": graph["graph_snapshot_id"],
            "manifest_sha256": graph["manifest_sha256"],
            "graph_content_sha256": graph["graph"]["content_sha256"],
            "coverage_sha256": graph["coverage_sha256"],
        },
        "finding_ledger": {
            "ledger_sha256": ledger["ledger_sha256"],
            "rule_registry_sha256": ledger["rule_registry_sha256"],
            "target_finding_ids": targets,
        },
        "ae29_projection": {
            "snapshot_sha256": snapshot.snapshot_sha256,
            "snapshot_scope": "BOUNDED_SUBSET_OF_VERIFIED_SOURCE_TREE",
            "snapshot_file_count": len(snapshot_hashes),
            "snapshot_manifest": list(snapshot.manifest),
            "audit_sha256": audit_report["audit_sha256"],
            "auditor_id": ADAPTER_ID,
            "auditor_version": adapter_version,
            "adapter_run_sha256": adapter_run_sha256,
        },
        "finding_crosswalk": crosswalk,
        "authority": {
            "deterministic_projection_only": True,
            "candidate_only": True,
            "semantic_truth_established": False,
            "remediation_authorized": False,
            "automatic_repository_mutation_permitted": False,
            "authoritative_checkout_mutation_permitted": False,
            "repository_snapshot_completeness_established": False,
        },
    }
    handoff = {**payload, "handoff_sha256": digest(payload)}
    return {"handoff": handoff, "ae29_audit_report": audit_report}


def verify_ae32c_finding_handoff(
    source_manifest: Mapping[str, Any],
    graph_manifest: Mapping[str, Any],
    snapshot: RepositorySnapshot,
    handoff: Mapping[str, Any],
    ae29_audit_report: Mapping[str, Any],
) -> dict[str, Any]:
    """Rebuild the handoff and AE-29 projection from primary inputs."""
    if not isinstance(handoff, Mapping) or not isinstance(ae29_audit_report, Mapping):
        raise AE32CBridgeError("handoff_or_audit_report_invalid")
    payload = {key: value for key, value in handoff.items() if key != "handoff_sha256"}
    if handoff.get("schema_version") != HANDOFF_SCHEMA or handoff.get("handoff_sha256") != digest(payload):
        raise AE32CBridgeError("handoff_digest_or_schema_invalid")
    adapter = handoff.get("adapter", {})
    if not isinstance(adapter, Mapping) or adapter.get("id") != ADAPTER_ID:
        raise AE32CBridgeError("handoff_adapter_identity_invalid")
    targets = handoff.get("finding_ledger", {}).get("target_finding_ids", [])
    rebuilt = build_ae32c_finding_handoff(
        source_manifest,
        graph_manifest,
        snapshot,
        targets,
        adapter_version=str(adapter.get("version", "")),
    )
    if rebuilt["handoff"] != dict(handoff):
        raise AE32CBridgeError("handoff_replay_mismatch")
    if rebuilt["ae29_audit_report"] != dict(ae29_audit_report):
        raise AE32CBridgeError("ae29_audit_report_replay_mismatch")
    return {
        "valid": True,
        "handoff_sha256": handoff["handoff_sha256"],
        "ae29_audit_sha256": ae29_audit_report["audit_sha256"],
        "target_finding_count": len(targets),
        "authority": copy.deepcopy(handoff["authority"]),
    }
