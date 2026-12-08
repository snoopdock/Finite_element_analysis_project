"""R2b.2: real executor/consumer experiments, not production replay integration."""
from contextlib import ExitStack
from enum import Enum
from unittest.mock import patch

import pytest

import test_oi09_r2b1_legacy_binding as legacy
import test_oi09_r2a_intent_roundtrip as candidate

from audit_engine.semantic_audit.evolution import (
    AuditLongTermMemory, IncrementalReverificationExecutor,
    IncrementalReverificationService, ReverificationExecutionMemoryRecorder,
    ReverificationReplayCatalog, SemanticGraphEvolutionService,
    reconcile_analysis, profile_analysis,
)
from audit_engine.semantic_audit.evolution import execution as executor_module
from audit_engine.semantic_audit.evolution.replay import (
    AnalysisReplayResult, ReplayStatus, replay_analysis,
)
from audit_engine.semantic_audit.rules import DomainRuleExecutor, DomainRuleLoader
from audit_engine.semantic_audit.verification import (
    GraphAttributeConstraintVerifier, VerificationService, VerifierRegistry,
)

Q, Service = candidate.Q, candidate.Service
wire, graph = candidate.wire, candidate.measured.graph
MODEL = candidate.measured.old.MODEL


def emit(record, label, value):
    record("oi09_r2b2_" + label, wire(value).decode("ascii"))


def verifier():
    registry = VerifierRegistry()
    registry.register(GraphAttributeConstraintVerifier())
    return VerificationService(registry)


def transition(before, after, context, artifacts):
    evolution = SemanticGraphEvolutionService().compare(
        before_graph=before, after_graph=after, before_context=context,
        artifacts=artifacts)
    assessment = IncrementalReverificationService().assess(evolution=evolution, artifacts=artifacts)
    return evolution, assessment


def audit_graph(target="experimental"):
    # Same literal domain fixture as the existing semantic_reverification_execution tests.
    g = MODEL.SemanticGraph()
    for name, life in (("prod", "production"), ("exp", target), ("other", "stable")):
        g.add_node(MODEL.SemanticNode(name, "Module", attributes={"lifecycle": life}))
    g.add_edge(MODEL.SemanticEdge("prod", "exp", "DEPENDS_ON", metadata={"source_id": "code:1"}))
    return g


def chain_domain_rule():
    """Complete original domain fixture, independent of replay catalog policy."""
    return DomainRuleLoader.from_mapping({
        "rule_id": "architecture.no_production_to_experimental_dependency",
        "version": "1", "domain": "architecture",
        "obligation_type": "graph_attribute_constraint",
        "verifier_id": "graph-attribute-constraint",
        "title": "Production dependency reaches experimental module",
        "finding_message": "Production code depends on an experimental module.",
        "severity": "critical",
        "selector": {"scope": "observation", "predicates": ["DEPENDS_ON"],
                     "source_entity_types": ["Module"], "target_entity_types": ["Module"]},
        "parameters": {"relation_types": ["DEPENDS_ON"],
                       "source_attributes": {"lifecycle": "production"},
                       "target_attributes": {"lifecycle": "experimental"}},
    })


def chain(original):
    before, after = audit_graph(), audit_graph("stable")
    query = Q("oi09-chain", "structural", ["prod"])
    old, parts = legacy.capture(before, query, original=original)
    service = verifier()
    rule = chain_domain_rule()
    domain = DomainRuleExecutor(service).execute(rule, old, before)
    assert len(domain.obligations) == len(domain.receipts) == len(domain.findings) == 1
    assert old.discovered_entities == ("exp",)
    catalog = ReverificationReplayCatalog()
    catalog.add_domain_execution(analysis=old, rule=rule, execution=domain)
    artifacts = [old, *domain.receipts, *domain.findings]
    evolution, assessment = transition(before, after, old.semantic_context, artifacts)
    assert {t.artifact_type for t in assessment.reverification_plan.tasks} == {
        "analysis", "verification_receipt", "finding"}
    assert len(assessment.reverification_plan.tasks) == 3
    return before, after, query, old, parts, service, domain, catalog, artifacts, evolution, assessment


class HypotheticalStatus(Enum):
    # Deliberately outside existing ReplayStatus: exercise unsafe extension
    # at the exact public consumer seam, never claim this is a current status.
    AMBIGUOUS = "ambiguous_intent"


ROUTES = [
    ("legacy", ("completed", "not_applicable", "not_applicable"), True, 0, 1),
    ("bound", ("completed", "completed", "completed"), True, 1, 1),
    ("ambiguous_exception", ("failed", "blocked", "blocked"), False, 0, 0),
    ("ambiguous_status", ("not_applicable", "not_applicable", "not_applicable"), True, 0, 0),
    ("bad_binding", ("failed", "blocked", "blocked"), False, 0, 0),
]


@pytest.mark.parametrize("route,statuses,success,verifies,analysis_count", ROUTES,
                         ids=[r[0] for r in ROUTES])
def test_actual_executor_chain(route, statuses, success, verifies, analysis_count,
                               tmp_path, record_testsuite_property):
    before, after, query, old, parts, service, domain, catalog, artifacts, evolution, assessment = chain(
        original=route in ("bound", "bad_binding"))
    old_bytes = [wire(a.to_dict()) for a in artifacts]
    before_bytes, after_bytes = wire(before.to_dict()), wire(after.to_dict())
    calls = []

    def boundary(predecessor, *, graph, semantic_context):
        assert wire(predecessor.to_dict()) == parts[0]
        assert graph is after and semantic_context == evolution.after_snapshot.semantic_context
        calls.append(route)
        if route == "legacy":
            return replay_analysis(predecessor, graph=graph, semantic_context=semantic_context)
        supplied = parts
        if route == "bad_binding":
            supplied = (*parts[:3], parts[3] + b" ", *parts[4:])
        try:
            rebuilt, plan, recovered = legacy.recover(*supplied)
        except ValueError as exc:
            if route == "ambiguous_status":
                assert str(exc) == "ambiguous_intent"
                return AnalysisReplayResult(HypotheticalStatus.AMBIGUOUS, predecessor.analysis_id,
                                            reason=str(exc))
            raise
        assert route == "bound" and recovered == "bound_original"
        answer, _ = candidate.run(graph, rebuilt, plan, semantic_context=semantic_context)
        return AnalysisReplayResult(ReplayStatus.REPLAYED, predecessor.analysis_id,
                                    analysis=answer, reason="detached_experimental_replay")

    executor = IncrementalReverificationExecutor(service)
    memory = AuditLongTermMemory()
    with ExitStack() as stack:
        stack.enter_context(patch.object(executor_module, "replay_analysis", side_effect=boundary))
        verify = stack.enter_context(patch.object(service, "verify", wraps=service.verify))
        evaluate = stack.enter_context(patch.object(executor.rule_evaluator, "evaluate",
                                                     wraps=executor.rule_evaluator.evaluate))
        no_compute = None
        if route in ("ambiguous_exception", "ambiguous_status", "bad_binding"):
            no_compute = stack.enter_context(patch.object(Service, "analyze",
                                         side_effect=AssertionError("unexpected analysis")))
        result = executor.execute(evolution=evolution, assessment=assessment, catalog=catalog, after_graph=after)
        assert verify.call_count == evaluate.call_count == verifies
        if no_compute is not None:
            assert no_compute.call_count == 0
    assert calls == [route]
    tasks = result.task_executions
    assert tuple(t.artifact_type for t in tasks) == ("analysis", "verification_receipt", "finding")
    assert tuple(t.status.value for t in tasks) == statuses
    assert result.succeeded is success
    assert len(result.analyses) == analysis_count
    assert len(result.obligations) == len(result.receipts) == len(result.evaluations) == verifies
    assert not result.findings and len(result.replacements) == analysis_count + verifies
    assert all(t.successor_artifact_id is None for t in tasks if t.status.value != "completed")
    fresh, _ = candidate.run(after, query, candidate.effective(query.to_dict()))
    assert fresh.discovered_entities == ("exp",)
    if route == "bound":
        assert result.analyses[0].to_dict() == fresh.to_dict()
        assert result.receipts[0].decision.value == "refuted"
        assert tasks[-1].reconciliation.disposition.value == "finding_not_triggered"
    elif route == "legacy":
        assert result.analyses[0].discovered_entities == ()
        assert result.analyses[0].status.value == "no_match"
        assert tasks[1].reconciliation.disposition.value == "target_no_longer_present"
    elif route == "ambiguous_status":
        assert tasks[0].message == "ambiguous_intent"
        assert all(t.reconciliation.disposition.value == "target_no_longer_present" for t in tasks)
    else:
        assert tasks[0].message == ("binding_digest" if route == "bad_binding" else "ambiguous_intent")
        assert tasks[0].reconciliation.disposition.value == "execution_failed"
        assert all(t.reconciliation.disposition.value == "prerequisite_blocked" for t in tasks[1:])
    assert [wire(a.to_dict()) for a in artifacts] == old_bytes
    assert wire(before.to_dict()) == before_bytes and wire(after.to_dict()) == after_bytes
    assert domain.findings[0].lifecycle_status.value == "open"
    assert len(memory) == 0
    # Explicit historical memory is allowed to retain failed executions; that
    # does not authorize findings. Verify record types and actual disk reader.
    commit = ReverificationExecutionMemoryRecorder().record(
        memory=memory, result=result, snapshot_id=evolution.after_snapshot.snapshot_id)
    assert len(commit.record_ids) == len(memory) == 1 + analysis_count + 2 * verifies
    if analysis_count == 0:
        assert {r.artifact_type for r in memory.all_records()} == {"reverification_execution"}
    target = tmp_path / "ledger.json"
    memory.write_json(target)
    reopened = AuditLongTermMemory.read_json(target)
    assert reopened.to_dict() == memory.to_dict()
    records = reopened.records_for_artifact("reverification_execution", result.execution_id)
    assert len(records) == 1 and records[0].to_dict()["payload"] == result.to_dict()
    emit(record_testsuite_property, route, {"statuses": statuses, "succeeded": success,
         "analysis_count": analysis_count, "verify_calls": verifies, "memory_records": len(memory),
         "reconciliations": [t.reconciliation.disposition.value for t in tasks],
         "message": tasks[0].message, "historical_finding_unchanged": True,
         "hypothetical_status_injected": route == "ambiguous_status"})


@pytest.mark.parametrize("case,nodes,expected,message", [
    ("source_absent", "b", "not_applicable", "source_entities_absent:a"),
    ("target_absent", "a", "not_applicable", "path_target_absent:b"),
    ("unreachable", "ab", "completed", "analysis_replayed"),
])
def test_actual_absence_versus_no_match(case, nodes, expected, message, record_testsuite_property):
    before = graph("ab", [("a", "b", "IMPORTS")])
    after = graph(nodes, [])
    q = Q(case, "path", ["a"], {"target_entity": "b", "relation_types": ["IMPORTS"]})
    old, _ = candidate.run(before, q, candidate.effective(q.to_dict()))
    catalog = ReverificationReplayCatalog()
    catalog.add_analysis(old)
    evolution, assessment = transition(before, after, old.semantic_context, [old])
    assert len(assessment.reverification_plan.tasks) == 1
    result = IncrementalReverificationExecutor(verifier()).execute(
        evolution=evolution, assessment=assessment, catalog=catalog, after_graph=after)
    assert result.succeeded and len(result.task_executions) == 1
    task = result.task_executions[0]
    assert task.status.value == expected and task.message == message
    if case == "unreachable":
        assert len(result.analyses) == len(result.replacements) == 1
        assert result.analyses[0].status.value == "no_match"
    else:
        assert not result.analyses and not result.replacements
    emit(record_testsuite_property, case, {"task": task.to_dict(), "analysis_count": len(result.analyses)})


def test_catalog_equal_artifact_cannot_represent_distinct_joint_anchors(record_testsuite_property):
    before = graph("ab", [])
    a, left = legacy.capture(before, Q("same", "path", ["a"], {"target_entity": "b"}), original=True)
    b, right = legacy.capture(before, Q("same", "path", ["a"], {"target_entity": "b", "relation_types": []}), original=True)
    assert a == b and left[4] != right[4]
    catalog = ReverificationReplayCatalog()
    catalog.add_analysis(a)
    catalog.add_analysis(b)
    assert len(catalog.analyses) == 1 and catalog.analyses[b.analysis_id] is b
    emit(record_testsuite_property, "catalog_equal", {"legacy_count": 1, "joint_anchor_count": 2})


def test_catalog_conflicting_source_rejects_same_legacy_id(record_testsuite_property):
    before = graph()
    queries = [Q("same", "structural", [s]) for s in ("a", "b")]
    a, b = [candidate.run(before, q, candidate.effective(q.to_dict()))[0] for q in queries]
    assert a.analysis_id == b.analysis_id and a != b
    catalog = ReverificationReplayCatalog()
    catalog.add_analysis(a)
    with pytest.raises(ValueError, match="^Analysis identity collision:"):
        catalog.add_analysis(b)
    assert len(catalog.analyses) == 1 and catalog.analyses[a.analysis_id] is a
    emit(record_testsuite_property, "catalog_source_collision", {"legacy_id": a.analysis_id, "retained": "a"})


@pytest.mark.parametrize("edge,expected", [(("a", "c", "IMPORTS"), "recheck_required"),
                                          (("b", "c", "IMPORTS"), "current")],
                         ids=["direct-addition", "hidden-frontier"])
def test_path_frontier_against_full_recomputation(edge, expected, record_testsuite_property):
    before = graph("abc", [("a", "b", "IMPORTS")])
    after = graph("abc", [("a", "b", "IMPORTS"), edge])
    q = Q("frontier", "path", ["a"], {"target_entity": "c", "relation_types": ["IMPORTS"], "max_depth": 2})
    plan = candidate.effective(q.to_dict())
    old, _ = candidate.run(before, q, plan)
    fresh, _ = candidate.run(after, q, plan)
    assert old.status.value == "no_match" and fresh.status.value == "completed"
    assert old.discovered_entities == () and fresh.discovered_entities == ("c",)
    assert fresh.metadata["path_length"] == (1 if edge[0] == "a" else 2)
    profile = profile_analysis(old)
    assert profile.metadata["node_depths"] == {"a": 0}
    assert "b" not in profile.node_ids
    evolution, assessment = transition(before, after, old.semantic_context, [old])
    impact = assessment.impact_report.by_id(old.analysis_id)
    assert impact.validity.value == expected
    catalog = ReverificationReplayCatalog()
    catalog.add_analysis(old)
    result = IncrementalReverificationExecutor(verifier()).execute(
        evolution=evolution, assessment=assessment, catalog=catalog, after_graph=after)
    assert result.succeeded
    if expected == "current":
        # Explicit characterization of predicted unsound omission, NOT a desired requirement.
        assert not assessment.reverification_plan.tasks and not result.analyses
    else:
        assert len(assessment.reverification_plan.tasks) == 1
        assert result.analyses[0].to_dict() == fresh.to_dict()
    emit(record_testsuite_property, "frontier_" + edge[0], {"edge": edge, "validity": expected,
         "planned_tasks": len(assessment.reverification_plan.tasks), "fresh_hits": fresh.discovered_entities,
         "known_defect_characterization": expected == "current"})


@pytest.mark.parametrize("kind,c,hits", [
    ("structural", {}, ("b", "d")),
    ("dependency", {"max_depth": "unbounded"}, ("b", "c")),
    ("path", {"target_entity": "c"}, ("c",)),
])
def test_reference_networkx_semantic_and_execution_identity(kind, c, hits, record_testsuite_property):
    g = graph()
    q = Q("backend", kind, ["a"], c)
    raw = candidate.seal(q.to_dict())
    rebuilt, plan = candidate.decode(raw, candidate.digest(raw))
    a, first = candidate.run(g, q, plan)
    b, second = candidate.run(g, rebuilt, plan, traversal_backend="networkx")
    assert first == second and a.discovered_entities == b.discovered_entities == hits
    assert candidate.instance_id(plan, a) == candidate.instance_id(plan, b)
    assert a.analysis_id == b.analysis_id
    assert a.observations == b.observations and a.evidence == b.evidence
    assert reconcile_analysis(a, b).disposition.value == "analysis_equivalent"
    assert a.metadata["computation_backend"] == "python_reference_traversal"
    assert b.metadata["computation_backend"] == "networkx"
    counters = b.metadata["backend_analysis_execution"]
    assert counters["walks_attempted"] == counters["walks_succeeded"] == counters["parity_verified_walks"] == 1
    assert counters["walks_failed"] == counters["parity_failures"] == 0
    assert counters["native_adjacency_lookups"] > 0 and counters["native_edge_occurrences_read"] > 0
    assert candidate.digest(wire(a.to_dict())) != candidate.digest(wire(b.to_dict()))
    emit(record_testsuite_property, "backend_" + kind, {"semantic_instance": candidate.instance_id(plan, a),
         "reference_result_sha256": candidate.digest(wire(a.to_dict())),
         "networkx_result_sha256": candidate.digest(wire(b.to_dict())), "native_counters": counters})
