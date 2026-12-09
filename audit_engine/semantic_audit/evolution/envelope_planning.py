"""Opt-in conservative evidence-aware work requirements, not executable legacy plans."""
from __future__ import annotations

from dataclasses import dataclass
import json

from audit_engine.semantic_audit.findings.models import AuditFinding
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt
from audit_engine.semantic_audit.graph.analysis.results import GraphAnalysisResult
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from .envelope_archive import read_archive
from .envelope_link import FLAGS
from .service import SemanticGraphEvolutionService
from .incremental import IncrementalReverificationService
from .conservative_path import assess_conservative_path
from .impact import AuditArtifactDependencyIndex
from .invalidation import ArtifactValidity

SCHEMA = "semantic_envelope_planning_requirements/v1"
POLICY = "conservative_envelope_correspondence/v1"
MAX_ARTIFACTS = 128
MAX_ARTIFACT_BYTES = 16 * 1024 * 1024


@dataclass(frozen=True)
class EnvelopePlanningRequirements:
    """Immutable diagnostic work requirements. No dispatchable ReverificationPlan."""
    requirement_bytes: bytes
    planning_authorized: bool = False
    publication_authorized: bool = False
    reuse_authorized: bool = False
    producer_authenticated: bool = False
    incremental_coverage_established: bool = False
    execution_authorized: bool = False
    currentness_established: bool = False

    @property
    def requirement_sha256(self):
        return v2.sha256(self.requirement_bytes)

    def to_dict(self):
        return json.loads(self.requirement_bytes)


def _population(artifacts):
    require = ordered.require
    require(type(artifacts) in (tuple, list) and 1 <= len(artifacts) <= MAX_ARTIFACTS,
            "planning_population_scope")
    by_id = {}
    raw = {}
    for item in artifacts:
        kind = type(item)
        require(kind in (GraphAnalysisResult, VerificationReceipt, AuditFinding),
                "planning_artifact_type")
        key = (item.analysis_id if kind is GraphAnalysisResult else
               item.receipt_id if kind is VerificationReceipt else item.finding_id)
        require(type(key) is str and bool(key.strip()), "planning_artifact_id")
        # Even identical duplicates are refused. Legacy identity is not a
        # sufficient discriminator for two submitted artifact occurrences.
        require(key not in by_id, "planning_artifact_alias_collision")
        by_id[key] = item
        raw[key] = v2._wire(item.to_dict())
    require(sum(map(len, raw.values())) <= MAX_ARTIFACT_BYTES, "planning_population_bytes")
    return by_id, raw


def _identity(raw, mode):
    value = json.loads(raw)
    if mode == "canonical":
        value = value["ordered_capture"]
    return v2._wire(value["capture"]["result"])


def _scope(mode, query, graph, context, backend, producer_revision):
    ordered.require(type(context) is v2.SemanticContext and
                    context.schema_version == "semantic_context/v1" and
                    context.analysis_contract_version == canonical.BASE_CONTEXT,
                    "planning_context_scope")
    return ordered.declared_binding(graph, query, semantic_context=context,
                                    backend=backend, producer_revision=producer_revision)


def assess_envelope_requirements(*, artifacts, target_analysis_id, mode, query,
                                  predecessor_graph, predecessor_context, successor_graph,
                                  successor_context, backend, producer_revision,
                                  archive_raw=None, expected_archive_sha256=None,
                                  expected_link_sha256=None, expected_predecessor_sha256=None):
    """Plan a bounded submitted population under one explicit transition scope.

    One target analysis may be matched to independently anchored archive
    evidence. Every analysis without that exact match requires correspondence
    review. Even a match is historical correspondence, not currentness.
    All submitted artifacts require review; both existing planners' work
    requirements and stale precedence are preserved. No executor is called,
    no evidence admission occurs, and no old obligation is discharged.
    """
    require = ordered.require
    require(type(mode) is str and mode in ("ordered", "canonical"), "planning_mode")
    before_scope = _scope(mode, query, predecessor_graph, predecessor_context, backend, producer_revision)
    after_scope = _scope(mode, query, successor_graph, successor_context, backend, producer_revision)
    before_bytes, after_bytes = v2._wire(before_scope), v2._wire(after_scope)
    by_id, original = _population(artifacts)
    require(type(target_analysis_id) is str and
            type(by_id.get(target_analysis_id)) is GraphAnalysisResult, "planning_target")
    items = tuple(by_id[k] for k in sorted(by_id))
    # Read raw archive every time: a constructed VerifiedEnvelopeArchive
    # dataclass is not a proof or admission capability.
    archive_digest = None
    transition_status = None
    predecessor_descriptor = None
    matched = False
    inputs = (archive_raw, expected_archive_sha256, expected_link_sha256, expected_predecessor_sha256)
    if any(x is None for x in inputs):
        disposition = "missing_archive_evidence"
    else:
        try:
            checked = read_archive(archive_raw, expected_archive_sha256=expected_archive_sha256,
                                   expected_link_sha256=expected_link_sha256,
                                   expected_predecessor_sha256=expected_predecessor_sha256,
                                   mode=mode, query=query, predecessor_graph=predecessor_graph,
                                   predecessor_context=predecessor_context, successor_graph=successor_graph,
                                   successor_context=successor_context, backend=backend,
                                   producer_revision=producer_revision)
        except (ordered.OrderedBindingError, v2.IntentCaptureError):
            disposition = "archive_correspondence_refused"
        else:
            require(all(getattr(checked,k) is False for k in FLAGS), "planning_archive_authority")
            archive_digest = checked.archive_sha256
            transition_status = checked.transition.status
            descriptor = json.loads(checked.transition.link_bytes)["predecessor"]
            expected = _identity(checked.transition.predecessor_raw, mode)
            matched = (descriptor["analysis_alias"] == target_analysis_id and
                       descriptor["result_sha256"] == v2.sha256(original[target_analysis_id]) and
                       expected == original[target_analysis_id])
            disposition = "historical_correspondence" if matched else "artifact_correspondence_refused"
            if matched:
                predecessor_descriptor = descriptor

    # Build the actual baseline internally from the same expected graphs.
    # Canonical label on snapshots reflects the selected explicit mode, not
    # evidence that arbitrary artifacts actually obey that mode.
    bc = canonical.canonical_context(predecessor_context) if mode == "canonical" else predecessor_context
    ac = canonical.canonical_context(successor_context) if mode == "canonical" else successor_context
    ev = SemanticGraphEvolutionService().compare(before_graph=predecessor_graph,
                after_graph=successor_graph, before_context=bc, after_context=ac, artifacts=items)
    legacy = IncrementalReverificationService().assess(evolution=ev, artifacts=items)
    conservative = assess_conservative_path(evolution=ev, artifacts=items)
    index = AuditArtifactDependencyIndex.build(items)
    baselines = (("legacy", legacy), ("conservative", conservative))
    rows = {}
    for key in sorted(by_id):
        profile = index.get(key)
        impacts = [result.impact_report.by_id(key) for _,result in baselines]
        require(all(impact is not None for impact in impacts), "planning_baseline_coverage")
        stale = any(i.validity is ArtifactValidity.STALE for i in impacts)
        reasons = sorted(set(r for impact in impacts for r in impact.reasons))
        changes = sorted(set(c for impact in impacts for c in impact.change_ids))
        if profile.artifact_type == "analysis":
            correspondence = (disposition if key == target_analysis_id else
                              "no_independent_binding_for_artifact")
            route = ("review_policy_preserving_replay" if correspondence == "historical_correspondence"
                     else "resolve_envelope_correspondence")
        else:
            correspondence = "downstream_provenance_unqualified"
            route = ("review_receipt_reverification" if profile.artifact_type == "verification_receipt"
                     else "review_finding_reevaluation")
        row = {"artifact_type": profile.artifact_type, "artifact_id": key,
               "artifact_sha256": v2.sha256(original[key]), "requirement": route,
               "correspondence": correspondence,
               "validity_floor": "stale" if stale else "recheck_required",
               "reasons": sorted(set(reasons + ["no_currentness_authority", correspondence])),
               "change_ids": changes, "prerequisite_artifact_ids": list(profile.upstream_artifact_ids),
               "baseline_validity": {name: result.impact_report.by_id(key).validity.value
                                     for name,result in baselines},
               "baseline_task_ids": {name: [task.task_id for task in result.reverification_plan.tasks
                                            if task.artifact_id == key] for name,result in baselines}}
        rows[key] = row
    # Stale precedence remains monotone even for unusual supplied dependency
    # cycles. Each pass can only add stale states, so <= population size passes.
    for _ in range(len(rows)):
        changed = False
        for row in rows.values():
            if row["validity_floor"] != "stale" and any(
                rows[u]["validity_floor"] == "stale"
                for u in row["prerequisite_artifact_ids"] if u in rows
            ):
                row["validity_floor"] = "stale"
                row["reasons"] = sorted(set(row["reasons"] + ["upstream_requirement_stale"]))
                changed = True
        if not changed:
            break

    baseline_info = {}
    for name,result in baselines:
        plan = result.reverification_plan
        recorded = sorted(t for row in rows.values() for t in row["baseline_task_ids"][name])
        require(recorded == sorted(t.task_id for t in plan.tasks), "planning_baseline_task_loss")
        baseline_info[name] = {"plan_id": plan.plan_id, "policy_version": plan.policy_version,
                               "plan_sha256": v2.sha256(v2._wire(plan.to_dict())),
                               "task_count": len(plan.tasks)}
    # Persistent input-change detection, not a concurrency or transient mutation guarantee.
    require(v2._wire(_scope(mode,query,predecessor_graph,predecessor_context,backend,producer_revision)) == before_bytes
            and v2._wire(_scope(mode,query,successor_graph,successor_context,backend,producer_revision)) == after_bytes,
            "planning_scope_changed")
    require(_population(artifacts)[1] == original, "planning_artifacts_changed")
    payload = {"schema": SCHEMA, "policy": POLICY, "mode": mode,
               "target_analysis_id": target_analysis_id,
               "predecessor_scope_sha256": v2.sha256(before_bytes),
               "successor_scope_sha256": v2.sha256(after_bytes),
               "archive_sha256": archive_digest, "transition_status": transition_status,
               "target_correspondence": disposition, "predecessor_descriptor": predecessor_descriptor,
               "before_snapshot_id": ev.before_snapshot.snapshot_id,
               "after_snapshot_id": ev.after_snapshot.snapshot_id,
               "represented_noop": ev.graph_delta.is_noop,
               "baseline": baseline_info, "requirements": [rows[k] for k in sorted(rows)],
               "unresolved_upstream_ids": list(index.unresolved_upstream_ids()),
               "execution_authorized": False, "currentness_established": False,
               **{k: False for k in FLAGS}}
    return EnvelopePlanningRequirements(v2._wire(payload))
