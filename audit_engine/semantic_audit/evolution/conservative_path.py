"""Explicit conservative PATH planning, without changing legacy defaults.

This is a planning policy, not a replay admission, certificate, or authority
to publish successor artifacts. Snapshot authenticity and completeness of the
supplied artifact population remain caller premises.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Iterable

from audit_engine.semantic_audit.findings.models import AuditFinding
from audit_engine.semantic_audit.graph.analysis.models import AnalysisType
from audit_engine.semantic_audit.graph.analysis.results import GraphAnalysisResult
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt

from .delta import compare_snapshots
from .impact import AuditArtifactDependencyIndex, ImpactScope
from .incremental import IncrementalReverificationResult
from .propagation import propagate_impacts
from .reverification import ReverificationPolicy, build_reverification_plan
from .service import GraphEvolutionResult

CONSERVATIVE_PATH_POLICY_VERSION = "conservative_path_reverification_policy/v1"


def assess_conservative_path(
    *,
    evolution: GraphEvolutionResult,
    artifacts: Iterable[GraphAnalysisResult | VerificationReceipt | AuditFinding],
) -> IncrementalReverificationResult:
    """Recheck PATH on every represented graph change; preserve stale precedence.

    No frontier is certified by a legacy witness or by its visit count.
    Other analysis types retain legacy impact semantics. The separate policy
    identity labels plans/tasks, including empty plans. No implicit dispatch.
    """
    before, after = evolution.before_snapshot, evolution.after_snapshot
    delta = compare_snapshots(before, after)
    if delta != evolution.graph_delta:
        raise ValueError("Graph delta does not match recomputed snapshot difference.")
    if delta.is_noop and (
        before.graph_fingerprint != after.graph_fingerprint
        or before.semantic_context_fingerprint != after.semantic_context_fingerprint
    ):
        raise ValueError("Changed snapshot identity has no represented change atoms.")
    items = tuple(artifacts)
    original = AuditArtifactDependencyIndex.build(items)
    path_ids = {
        item.analysis_id for item in items
        if isinstance(item, GraphAnalysisResult) and item.analysis_type is AnalysisType.PATH
    }
    index = AuditArtifactDependencyIndex()
    for profile in original.profiles():
        if profile.artifact_type == "analysis" and profile.artifact_id in path_ids:
            profile = replace(profile, impact_scope=ImpactScope.GLOBAL)
        index.add_profile(profile)
    impact = propagate_impacts(
        before=before, after=after, delta=delta, dependency_index=index,
    )
    plan = build_reverification_plan(
        report=impact, dependency_index=index, artifacts=items,
        policy=ReverificationPolicy(version=CONSERVATIVE_PATH_POLICY_VERSION),
    )
    return IncrementalReverificationResult(impact, plan)
