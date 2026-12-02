"""F2b.2 replay fidelity characterization, not authorization of known defects.

Positive controls have hand-defined expected graph results. Characterization
tests deliberately assert the observed legacy defect, while the existing
normative wildcard-invalidation regression remains unchanged in G3.0.8.
Run 46869968735 refuted the original narrowing hypothesis; the replacement
experiment distinguishes necessary wildcard rechecks from conservative empty-filter rechecks.
Future corrective changes must revise the defect characterizations explicitly.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path

import pytest
import yaml

from graph_engine.model.semantic_graph import SemanticEdge, SemanticGraph, SemanticNode
from audit_engine.semantic_audit.evolution import (
    ArtifactValidity, IncrementalReverificationExecutor, ReconciliationDisposition,
    ReverificationAction, ReverificationReplayCatalog, ReplaySelectionMode,
    ReplayStatus, TaskExecutionStatus, graph_query_from_analysis, profile_analysis,
    rebase_verification_obligation, reconcile_analysis, replay_analysis,
)
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis import SemanticContext
from audit_engine.semantic_audit.graph.analysis.models import AnalysisStatus, AnalysisType
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.verification import VerificationObligation

from .helpers import build_transition

ROOT = Path(__file__).resolve().parents[2]


def graph(nodes=("a", "b", "c"), edges=()):
    result = SemanticGraph()
    for node in nodes:
        result.add_node(SemanticNode(node, "Module"))
    for source, target, relation in edges:
        result.add_edge(SemanticEdge(source, target, relation))
    return result


def analyze(g, kind, constraints=None, *, source="a", query_id="replay", context=None,
            backend="reference"):
    return SemanticGraphAnalysisService(
        g, semantic_context=context, traversal_backend=backend,
    ).analyze(GraphQuery(query_id, kind, [source], constraints))


def rerun(old, g, context=None):
    return replay_analysis(old, graph=g, semantic_context=context or old.semantic_context)


def test_replay_documentation_distinguishes_support_fidelity_and_absence():
    c = yaml.safe_load((ROOT / "specs/contracts/semantic_replay_contract.yaml").read_text(
        encoding="utf-8"
    ))
    assert c["schema_version"] == "semantic_replay_contract/v1"
    assert c["documentation_revision"] == 1
    a = c["analysis_replay"]
    assert a["supported_types"] == ["structural", "dependency", "path"]
    assert a["unsupported_types"] == ["traversal", "centrality", "impact"]
    assert a["source_absence"] == "source_no_longer_present"
    assert a["path_target_absence"] == "target_no_longer_present"
    assert a["evaluation_order"] == [
        "source_absence", "path_target_absence", "query_reconstruction", "execution",
    ]
    assert a["current_backend"] == "reference"
    assert a["fidelity"]["exact_intent_reconstruction"] == "not_guaranteed"
    assert a["fidelity"]["known_information_loss"] == [
        "unrestricted_vs_empty_relation_filter_structural_and_path",
        "unbounded_depth_dependency_and_path",
    ]
    assert c["requirements"]["current_default_selection_mode"] == "exact_ids"
    assert c["requirements"]["observation_semantics_current_scope"]["match_key"] == [
        "subject_id", "predicate", "object_id",
    ]
    assert {x.value for x in ReplayStatus} == {
        "replayed", "source_no_longer_present", "target_no_longer_present",
    }


@pytest.mark.parametrize("kind,extra,old_hits,new_hits", [
    ("structural", {}, ("b",), ("b", "c")),
    ("dependency", {"max_depth": 1}, ("b",), ("b", "c")),
    ("path", {"target_entity": "c", "max_depth": 2}, (), ("c",)),
])
def test_explicit_finite_filter_reproduces_and_re_evaluates(kind, extra, old_hits, new_hits):
    before = graph(edges=[("a", "b", "DEPENDS_ON")])
    after = deepcopy(before)
    after.add_edge(SemanticEdge("a", "c", "DEPENDS_ON"))
    q = {"relation_types": ["DEPENDS_ON"], **extra}
    old = analyze(before, kind, q)
    old_payload = deepcopy(old.to_dict())
    before_payload, after_payload = deepcopy(before.to_dict()), deepcopy(after.to_dict())
    assert old.discovered_entities == old_hits
    reconstructed = graph_query_from_analysis(old)
    assert reconstructed.query_type.value == kind
    assert reconstructed.query_id == old.query_id
    assert reconstructed.source_entities == ("a",)
    assert reconstructed.constraints["relation_types"] == ["DEPENDS_ON"]
    same = rerun(old, before)
    assert same.status is ReplayStatus.REPLAYED
    assert same.analysis.to_dict() == old_payload
    current = rerun(old, after)
    assert current.status is ReplayStatus.REPLAYED
    assert current.analysis.discovered_entities == new_hits
    assert current.analysis.status is AnalysisStatus.COMPLETED
    assert current.analysis.graph_fingerprint != old.graph_fingerprint
    assert current.analysis.to_dict() == analyze(after, kind, q).to_dict()
    assert old.to_dict() == old_payload
    assert before.to_dict() == before_payload and after.to_dict() == after_payload


@pytest.mark.parametrize("kind,extra", [
    ("structural", {}), ("path", {"target_entity": "b"}),
])
def test_legacy_filter_loss_changes_same_snapshot_computation(kind, extra):
    g = graph(edges=[("a", "b", "SUPPORTED_BY")])
    old = analyze(g, kind, extra)
    assert old.status is AnalysisStatus.COMPLETED
    assert old.discovered_entities == ("b",)
    assert old.parameters["relation_types"] == []
    reconstructed = graph_query_from_analysis(old)
    assert reconstructed.constraints["relation_types"] == []
    replay = rerun(old, g)
    assert replay.status is ReplayStatus.REPLAYED
    assert replay.analysis.status is AnalysisStatus.NO_MATCH
    assert replay.analysis.discovered_entities == ()
    assert replay.analysis.evidence == ()
    assert replay.analysis.analysis_id == old.analysis_id
    assert reconcile_analysis(old, replay.analysis).disposition is ReconciliationDisposition.ANALYSIS_CHANGED


@pytest.mark.parametrize("kind,extra", [
    ("structural", {}), ("path", {"target_entity": "b"}),
])
def test_legacy_filter_loss_is_noninjective_even_for_complete_artifacts(kind, extra):
    before = graph()
    after = deepcopy(before)
    after.add_edge(SemanticEdge("a", "b", "SUPPORTED_BY"))
    unrestricted = GraphQuery("ambiguous", kind, ["a"], extra)
    empty = GraphQuery("ambiguous", kind, ["a"], {**extra, "relation_types": []})
    assert unrestricted.to_dict() != empty.to_dict()
    # Two distinct intents yield byte-equivalent canonical JSON on this graph.
    left = SemanticGraphAnalysisService(before).analyze(unrestricted)
    right = SemanticGraphAnalysisService(before).analyze(empty)
    assert left.status is right.status is AnalysisStatus.NO_MATCH
    assert json.dumps(left.to_dict(), sort_keys=True) == json.dumps(right.to_dict(), sort_keys=True)
    assert graph_query_from_analysis(left).to_dict() == graph_query_from_analysis(right).to_dict()
    # A distinguishing successor graph makes the correct answers diverge.
    assert SemanticGraphAnalysisService(after).analyze(unrestricted).discovered_entities == ("b",)
    assert SemanticGraphAnalysisService(after).analyze(empty).discovered_entities == ()
    assert rerun(left, after).analysis.discovered_entities == ()
    assert rerun(right, after).analysis.discovered_entities == ()


@pytest.mark.parametrize("kind,length,default_depth", [
    ("dependency", 2, 1), ("path", 11, 10),
])
def test_legacy_unbounded_depth_is_replayed_with_finite_default(kind, length, default_depth):
    nodes = tuple(f"n{i:02}" for i in range(length + 1))
    g = graph(nodes, [(nodes[i], nodes[i + 1], "DEPENDS_ON") for i in range(length)])
    constraints = {"relation_types": ["DEPENDS_ON"], "max_depth": "unbounded"}
    if kind == "path":
        constraints["target_entity"] = nodes[-1]
    old = analyze(g, kind, constraints, source=nodes[0])
    assert old.status is AnalysisStatus.COMPLETED
    assert old.discovered_entities == (nodes[1:] if kind == "dependency" else (nodes[-1],))
    assert old.parameters["max_depth"] is None
    assert graph_query_from_analysis(old).constraints["max_depth"] is None
    replay = rerun(old, g)
    assert replay.status is ReplayStatus.REPLAYED
    assert replay.analysis.parameters["max_depth"] == default_depth
    assert replay.analysis.discovered_entities == ((nodes[1],) if kind == "dependency" else ())
    assert replay.analysis.status is (
        AnalysisStatus.COMPLETED if kind == "dependency" else AnalysisStatus.NO_MATCH
    )
    assert replay.analysis.analysis_id != old.analysis_id
    assert reconcile_analysis(old, replay.analysis).disposition is ReconciliationDisposition.ANALYSIS_CHANGED


def test_dependency_default_filter_remains_effectively_replayable_but_not_raw_intent():
    g = graph(edges=[("a", "b", "DEPENDS_ON"), ("a", "c", "SUPPORTED_BY")])
    q = GraphQuery("default-dependency", "dependency", ["a"])
    old = SemanticGraphAnalysisService(g).analyze(q)
    rebuilt = graph_query_from_analysis(old)
    assert rebuilt.to_dict() != q.to_dict()
    assert rebuilt.constraints["relation_types"] == ["IMPORTS", "DEPENDS_ON"]
    assert old.discovered_entities == ("b",)
    assert rerun(old, g).analysis.to_dict() == old.to_dict()


@pytest.mark.parametrize("depth", [0, 1, 2])
def test_finite_depth_and_bounded_traversal_parameters_survive(depth):
    g = graph(edges=[("a", "b", "DEPENDS_ON"), ("b", "c", "DEPENDS_ON")])
    constraints = {"relation_types": ["DEPENDS_ON"], "max_depth": depth,
                   "max_visited_nodes": 5, "max_traversal_steps": 8}
    old = analyze(g, "dependency", constraints)
    assert old.discovered_entities == (("b", "c")[:depth])
    replay = rerun(old, g)
    assert replay.status is ReplayStatus.REPLAYED
    assert graph_query_from_analysis(old).constraints["max_depth"] == depth
    assert replay.analysis.to_dict() == old.to_dict()


def test_replayed_incomplete_is_not_a_completeness_claim():
    g = graph(edges=[("a", "b", "DEPENDS_ON")])
    old = analyze(g, "dependency", {"max_visited_nodes": 1})
    assert old.status is AnalysisStatus.INCOMPLETE
    assert old.metadata["truncated"] is True
    replay = rerun(old, g)
    assert replay.status is ReplayStatus.REPLAYED
    assert replay.analysis.status is AnalysisStatus.INCOMPLETE
    assert replay.analysis.to_dict() == old.to_dict()


def test_path_source_absence_precedes_target_absence():
    before = graph(edges=[("a", "b", "DEPENDS_ON")])
    old = analyze(before, "path", {"target_entity": "b", "relation_types": ["DEPENDS_ON"]})
    both_missing = rerun(old, graph(("c",)))
    assert both_missing.status is ReplayStatus.SOURCE_NO_LONGER_PRESENT
    assert both_missing.analysis is None and both_missing.reason == "source_entities_absent:a"
    assert both_missing.to_dict()["successor_analysis_id"] is None
    target_missing = rerun(old, graph(("a", "c")))
    assert target_missing.status is ReplayStatus.TARGET_NO_LONGER_PRESENT
    assert target_missing.analysis is None and target_missing.reason == "path_target_absent:b"
    present_but_unreachable = rerun(old, graph())
    assert present_but_unreachable.status is ReplayStatus.REPLAYED
    assert present_but_unreachable.analysis.status is AnalysisStatus.NO_MATCH


@pytest.mark.parametrize("kind", [AnalysisType.TRAVERSAL, AnalysisType.CENTRALITY, AnalysisType.IMPACT])
def test_unsupported_reconstruction_does_not_invent_queries(kind):
    g = graph(edges=[("b", "a", "DEPENDS_ON")])
    impact = analyze(g, "impact")
    assert impact.analysis_type is AnalysisType.IMPACT
    assert impact.discovered_entities == ("b",)
    # TRAVERSAL/CENTRALITY are vocabulary-only synthetic fixtures here;
    # this test is not a claim that the service can execute either query.
    old = impact if kind is AnalysisType.IMPACT else replace(impact, analysis_type=kind)
    payload = deepcopy(old.to_dict())
    for operation in (lambda: graph_query_from_analysis(old), lambda: rerun(old, g)):
        with pytest.raises(ValueError, match="Analysis type is not replayable") as error:
            operation()
        assert isinstance(error.value.__cause__, KeyError)
        assert kind.value in str(error.value)
    assert old.to_dict() == payload
    missing = rerun(old, graph(("b", "c")))
    assert missing.status is ReplayStatus.SOURCE_NO_LONGER_PRESENT and missing.analysis is None


def test_reference_replay_is_not_native_execution_reproduction():
    g = graph(edges=[("a", "b", "DEPENDS_ON")])
    old = analyze(g, "dependency", backend="networkx")
    assert old.metadata["computation_backend"] == "networkx"
    assert old.metadata["backend_analysis_execution"]["native_adjacency_lookups"] > 0
    replay = rerun(old, g)
    assert replay.status is ReplayStatus.REPLAYED
    assert replay.analysis.metadata["computation_backend"] == "python_reference_traversal"
    assert replay.analysis.discovered_entities == old.discovered_entities == ("b",)
    assert replay.analysis.evidence == old.evidence
    assert replay.analysis.analysis_id == old.analysis_id
    assert replay.analysis.to_dict() != old.to_dict()
    assert reconcile_analysis(old, replay.analysis).disposition is ReconciliationDisposition.ANALYSIS_EQUIVALENT


def test_projection_equivalence_does_not_establish_context_equivalence():
    g = graph(edges=[("a", "b", "DEPENDS_ON")])
    old = analyze(g, "dependency")
    context = SemanticContext(relationship_vocabulary_version="alternative/v1")
    replay = rerun(old, g, context)
    assert replay.analysis.semantic_context == context
    assert replay.analysis.semantic_context.fingerprint != old.semantic_context.fingerprint
    assert replay.analysis.analysis_id != old.analysis_id
    assert replay.analysis.graph_fingerprint == old.graph_fingerprint
    assert replay.analysis.discovered_entities == old.discovered_entities == ("b",)
    assert reconcile_analysis(old, replay.analysis).disposition is ReconciliationDisposition.ANALYSIS_EQUIVALENT


@pytest.mark.parametrize("mode,expected_count", [
    (ReplaySelectionMode.EXACT_IDS, 1),
    (ReplaySelectionMode.OBSERVATION_SEMANTICS, 2),
    (ReplaySelectionMode.ANALYSIS_SCOPE, 3),
])
def test_obligation_selection_modes_distinguish_occurrences_and_scope(mode, expected_count):
    before = graph(edges=[("a", "b", "DEPENDS_ON")])
    after = deepcopy(before)
    after.add_edge(SemanticEdge("a", "b", "DEPENDS_ON", metadata={"occurrence": "new"}))
    after.add_edge(SemanticEdge("a", "c", "DEPENDS_ON"))
    old = analyze(before, "dependency")
    current = analyze(after, "dependency")
    assert len(old.observations) == 1 and len(current.observations) == 3
    obligation = VerificationObligation.from_analysis_result(old, obligation_type="fixture")
    before_payload = deepcopy(obligation.to_dict())
    rebased = rebase_verification_obligation(
        obligation, predecessor_analysis=old, successor_analysis=current, selection_mode=mode,
    )
    assert rebased.status is ReplayStatus.REPLAYED
    assert rebased.selection_mode is mode
    assert len(rebased.obligation.observation_ids) == expected_count
    assert len(rebased.obligation.evidence_ids) == expected_count
    assert rebased.obligation.source_analysis_id == current.analysis_id
    assert rebased.obligation.state.value == "proposed"
    assert obligation.to_dict() == before_payload
    if mode is ReplaySelectionMode.EXACT_IDS:
        assert rebased.obligation.evidence_ids == obligation.evidence_ids
    elif mode is ReplaySelectionMode.OBSERVATION_SEMANTICS:
        selected = set(rebased.obligation.observation_ids)
        assert {o.object_id for o in current.observations if o.observation_id in selected} == {"b"}


def test_legacy_semantic_reselection_drops_independently_selected_mixed_evidence():
    g = graph(edges=[("a", "b", "DEPENDS_ON"), ("a", "c", "DEPENDS_ON")])
    old = analyze(g, "dependency")
    observation_b = next(o for o in old.observations if o.object_id == "b")
    evidence_b = next(e for e in old.evidence if e.object_id == "b")
    evidence_c = next(e for e in old.evidence if e.object_id == "c")
    # The constructor accepts independent observation and evidence selectors.
    obligation = VerificationObligation.from_analysis_result(
        old, obligation_type="mixed-fixture",
        observation_ids=[observation_b.observation_id], evidence_ids=[evidence_c.evidence_id],
    )
    exact = rebase_verification_obligation(
        obligation, predecessor_analysis=old, successor_analysis=old,
        selection_mode=ReplaySelectionMode.EXACT_IDS,
    )
    semantic = rebase_verification_obligation(
        obligation, predecessor_analysis=old, successor_analysis=old,
        selection_mode=ReplaySelectionMode.OBSERVATION_SEMANTICS,
    )
    assert exact.status is semantic.status is ReplayStatus.REPLAYED
    assert exact.obligation.evidence_ids == (evidence_c.evidence_id,)
    assert semantic.obligation.evidence_ids == (evidence_b.evidence_id,)
    assert evidence_c.evidence_id not in semantic.obligation.evidence_ids


def test_evidence_only_semantic_reselection_preserves_exact_evidence_or_refuses():
    before = graph(edges=[("a", "b", "DEPENDS_ON")])
    after = graph(edges=[("a", "c", "DEPENDS_ON")])
    old = analyze(before, "dependency")
    new = analyze(after, "dependency")
    obligation = VerificationObligation.from_analysis_result(
        old, obligation_type="evidence-only-fixture", observation_ids=[],
        evidence_ids=[old.evidence[0].evidence_id],
    )
    same = rebase_verification_obligation(
        obligation, predecessor_analysis=old, successor_analysis=old,
        selection_mode=ReplaySelectionMode.OBSERVATION_SEMANTICS,
    )
    changed = rebase_verification_obligation(
        obligation, predecessor_analysis=old, successor_analysis=new,
        selection_mode=ReplaySelectionMode.OBSERVATION_SEMANTICS,
    )
    assert same.status is ReplayStatus.REPLAYED
    assert same.obligation.observation_ids == ()
    assert same.obligation.evidence_ids == obligation.evidence_ids
    assert changed.status is ReplayStatus.TARGET_NO_LONGER_PRESENT
    assert changed.obligation is None
    assert changed.reason.startswith("selected_evidence_absent:")


@pytest.mark.parametrize("constraints,old_hits,new_hits,expected_disposition", [
    ({}, ("b",), ("b", "c"), ReconciliationDisposition.ANALYSIS_CHANGED),
    ({"relation_types": []}, (), (), ReconciliationDisposition.ANALYSIS_EQUIVALENT),
], ids=["unrestricted-recheck-required", "empty-filter-conservative-recheck"])
def test_legacy_frontier_conservatively_rechecks_both_filter_modes(
    constraints, old_hits, new_hits, expected_disposition,
):
    before = graph(edges=[("a", "b", "DEPENDS_ON")])
    after = deepcopy(before)
    after.add_edge(SemanticEdge("a", "c", "SUPPORTED_BY"))
    old = analyze(before, "structural", constraints)
    assert old.discovered_entities == old_hits
    assert old.parameters["relation_types"] == []
    # The profile uses configured relation parameters, NOT observed predicates.
    # An empty tuple is interpreted conservatively as unrestricted.
    assert profile_analysis(old).relation_types == ()
    _, assessment = build_transition(before, after, old.semantic_context, [old])
    impact = assessment.impact_report.by_id(old.analysis_id)
    assert impact.validity is ArtifactValidity.RECHECK_REQUIRED
    assert "relevant_neighborhood_changed" in impact.reasons
    tasks = assessment.reverification_plan.tasks
    assert len(tasks) == 1
    assert tasks[0].artifact_id == old.analysis_id
    assert tasks[0].action is ReverificationAction.RERUN_ANALYSIS
    fresh = analyze(after, "structural", constraints)
    assert fresh.discovered_entities == new_hits
    # Fresh computation, not replay, is the comparison oracle. In the empty
    # case the selected semantic projection is unchanged despite the recheck.
    # This is conservative over-invalidation, not a false-negative result.
    assert reconcile_analysis(old, fresh).disposition is expected_disposition


def test_executor_completion_can_publish_a_different_computation(verification_service):
    before = graph(edges=[("a", "b", "DEPENDS_ON")])
    after = deepcopy(before)
    after.get_node("a").attributes["revision"] = 2
    old = analyze(before, "structural")
    original, after_payload = deepcopy(old.to_dict()), deepcopy(after.to_dict())
    evolution, assessment = build_transition(before, after, old.semantic_context, [old])
    assert len(assessment.reverification_plan.tasks) == 1
    assert assessment.reverification_plan.tasks[0].action is ReverificationAction.RERUN_ANALYSIS
    catalog = ReverificationReplayCatalog()
    catalog.add_analysis(old)
    result = IncrementalReverificationExecutor(verification_service).execute(
        evolution=evolution, assessment=assessment, catalog=catalog, after_graph=after,
    )
    assert result.succeeded and len(result.task_executions) == 1
    task = result.task_executions[0]
    assert task.status is TaskExecutionStatus.COMPLETED
    assert task.reconciliation.disposition is ReconciliationDisposition.ANALYSIS_CHANGED
    assert len(result.analyses) == len(result.replacements) == 1
    assert result.analyses[0].discovered_entities == ()
    assert result.analyses[0].status is AnalysisStatus.NO_MATCH
    assert analyze(after, "structural").discovered_entities == ("b",)
    assert old.to_dict() == original and after.to_dict() == after_payload
    assert not result.receipts and not result.findings


def test_executor_unsupported_impact_fails_without_successor(verification_service):
    before = graph(edges=[("b", "a", "DEPENDS_ON")])
    after = deepcopy(before)
    after.get_node("a").attributes["revision"] = 2
    old = analyze(before, "impact")
    assert old.discovered_entities == ("b",)
    evolution, assessment = build_transition(before, after, old.semantic_context, [old])
    assert len(assessment.reverification_plan.tasks) == 1
    catalog = ReverificationReplayCatalog()
    catalog.add_analysis(old)
    result = IncrementalReverificationExecutor(verification_service).execute(
        evolution=evolution, assessment=assessment, catalog=catalog, after_graph=after,
    )
    assert not result.succeeded and len(result.task_executions) == 1
    task = result.task_executions[0]
    assert task.status is TaskExecutionStatus.FAILED
    assert task.reconciliation.disposition is ReconciliationDisposition.EXECUTION_FAILED
    assert "Analysis type is not replayable" in task.message
    assert task.successor_artifact_id is None
    assert not result.analyses and not result.replacements
    assert not result.obligations and not result.receipts and not result.findings
