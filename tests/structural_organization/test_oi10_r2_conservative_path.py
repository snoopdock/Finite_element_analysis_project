"""R2 candidate: real explicit conservative PATH policy, old route retained."""
from dataclasses import replace
import json

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.evolution import IncrementalReverificationService, SemanticGraphEvolutionService
from audit_engine.semantic_audit.evolution.conservative_path import (
    CONSERVATIVE_PATH_POLICY_VERSION, assess_conservative_path,
)
from audit_engine.semantic_audit.rules import DomainRuleExecutor

import test_oi10_r1_path_frontier_characterization as r1
import test_oi09_r2b2_executor_boundary as history

BACKENDS=("reference","networkx")


def transition(before,after,artifacts,**kw):
    return SemanticGraphEvolutionService().compare(
        before_graph=before,after_graph=after,before_context=r1.CTX,
        artifacts=artifacts,**kw)


def legacy(evolution,artifacts):
    return IncrementalReverificationService().assess(evolution=evolution,artifacts=artifacts)


def emit(record,name,backend,**payload):
    record("oi10_r2_"+name+"_"+backend,json.dumps(payload,sort_keys=True))


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("case",r1.CASES,ids=[c[0] for c in r1.CASES])
def test_conservative_path_against_measured_frontier(case,backend,record_testsuite_property):
    name,direction,depth,e0,e1,d0,d1,old_validity,omitted=case
    before,after=r1.graph(e0),r1.graph(e1)
    q=GraphQuery("oi10-r2-"+name,"path",["a"],
                 {"target_entity":"c","relation_types":[r1.I],"direction":direction,"max_depth":depth})
    old,new=r1.fresh(before,q,backend),r1.fresh(after,q,backend)
    assert r1.literal_distance(e0,direction,depth)==old.metadata["path_length"]==d0
    assert r1.literal_distance(e1,direction,depth)==new.metadata["path_length"]==d1
    ev=transition(before,after,[old])
    prior=legacy(ev,[old])
    snapshot=old.to_dict()
    candidate=assess_conservative_path(evolution=ev,artifacts=[old])
    validity="current" if e0==e1 else "recheck_required"
    assert prior.impact_report.by_id(old.analysis_id).validity.value==old_validity
    assert candidate.impact_report.by_id(old.analysis_id).validity.value==validity
    tasks=candidate.reverification_plan.tasks
    assert len(tasks)==(0 if e0==e1 else 1)
    assert candidate.reverification_plan.policy_version==CONSERVATIVE_PATH_POLICY_VERSION
    assert candidate.reverification_plan.plan_id!=prior.reverification_plan.plan_id
    if tasks:
        assert tasks[0].action.value=="rerun_analysis"
        assert tasks[0].artifact_id==old.analysis_id
        assert tasks[0].policy_version==CONSERVATIVE_PATH_POLICY_VERSION
        assert tasks[0].change_ids
    assert old.to_dict()==snapshot and legacy(ev,[old]).to_dict()==prior.to_dict()
    assert assess_conservative_path(evolution=ev,artifacts=iter([old])).to_dict()==candidate.to_dict()
    assert d0==d1 or tasks
    emit(record_testsuite_property,name,backend,old_distance=d0,new_distance=d1,
         legacy_validity=old_validity,conservative_validity=validity,planned_tasks=len(tasks),
         over_schedule=d0==d1 and bool(tasks),false_current=d0!=d1 and not tasks,
         policy=candidate.reverification_plan.policy_version,legacy_unchanged=True)


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("kind",["witness_removed","source_removed","context_changed","unbound","node_added","delta_tampered"])
def test_conservative_path_transition_controls(kind,backend,record_testsuite_property):
    before=r1.graph([r1.AB,r1.BC])
    q=GraphQuery("oi10-r2-controls","path",["a"],
                 {"target_entity":"c","relation_types":[r1.I],"max_depth":2})
    old=r1.fresh(before,q,backend)
    assert old.metadata["path_length"]==2
    after=r1.graph([r1.AB,r1.BC])
    bound=old
    kw={}
    if kind=="witness_removed":
        after=r1.graph([r1.AB])
    elif kind=="source_removed":
        from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph
        after=SemanticGraph(nodes=[SemanticNode(n,"Module") for n in "bcde"],
                            edges=[SemanticEdge(*r1.BC)])
    elif kind=="context_changed":
        kw["after_context"]=SemanticContext(relationship_vocabulary_version="oi10-r2-fixture/v1")
    elif kind=="unbound":
        bound=r1.fresh(r1.graph([r1.AC]),q,backend)
    elif kind=="node_added":
        after.add_node(SemanticNode("f","Module"))
    elif kind=="delta_tampered":
        after=r1.graph([r1.AB])
    ev=transition(before,after,[bound],**kw)
    if kind=="delta_tampered":
        bad=replace(ev,graph_delta=replace(ev.graph_delta,removed_edges=()))
        with pytest.raises(ValueError,match="recomputed snapshot difference"):
            assess_conservative_path(evolution=bad,artifacts=[bound])
        emit(record_testsuite_property,kind,backend,refused=True)
        return
    out=assess_conservative_path(evolution=ev,artifacts=[bound])
    impact=out.impact_report.by_id(bound.analysis_id)
    expected="recheck_required" if kind=="node_added" else "stale"
    assert impact.validity.value==expected
    assert len(out.reverification_plan.tasks)==1
    reason={"witness_removed":"supporting_evidence_removed","source_removed":"source_entity_removed",
            "context_changed":"semantic_context_changed","unbound":"artifact_not_bound_to_before_snapshot",
            "node_added":"global_analysis_source_graph_changed"}[kind]
    assert reason in impact.reasons
    emit(record_testsuite_property,kind,backend,validity=expected,reason=reason,planned_tasks=1)


@pytest.mark.parametrize("backend",BACKENDS)
def test_conservative_path_propagates_to_actual_rule_chain(backend,record_testsuite_property):
    before=history.audit_graph()
    after=history.audit_graph()
    after.add_node(SemanticNode("extra","Module"))
    q=GraphQuery("oi10-r2-chain","path",["prod"],
                 {"target_entity":"exp","relation_types":["DEPENDS_ON"],"max_depth":1})
    old=r1.fresh(before,q,backend)
    rule=history.chain_domain_rule()
    domain=DomainRuleExecutor(history.verifier()).execute(rule,old,before)
    assert len(domain.obligations)==len(domain.receipts)==len(domain.findings)==1
    artifacts=[old,*domain.receipts,*domain.findings]
    ev=transition(before,after,artifacts)
    prior=legacy(ev,artifacts)
    assert prior.reverification_plan.is_empty
    out=assess_conservative_path(evolution=ev,artifacts=artifacts)
    tasks={t.artifact_type:t for t in out.reverification_plan.tasks}
    assert set(tasks)=={"analysis","verification_receipt","finding"}
    assert all(t.validity.value=="recheck_required" for t in tasks.values())
    assert tasks["analysis"].prerequisite_artifact_ids==()
    assert tasks["verification_receipt"].prerequisite_artifact_ids==(old.analysis_id,)
    assert tasks["finding"].prerequisite_artifact_ids==(domain.receipts[0].receipt_id,)
    assert out.impact_report.by_id(domain.receipts[0].receipt_id).inherited_from==(old.analysis_id,)
    assert out.impact_report.by_id(domain.findings[0].finding_id).inherited_from==(domain.receipts[0].receipt_id,)
    assert domain.findings[0].lifecycle_status.value=="open"
    emit(record_testsuite_property,"chain",backend,legacy_tasks=0,conservative_tasks=3,
         prerequisite_chain=True,historical_finding_unchanged=True)


@pytest.mark.parametrize("backend",BACKENDS)
def test_nonpath_impact_unchanged(backend,record_testsuite_property):
    before,after=r1.graph([r1.AB]),r1.graph([r1.AB,r1.DE])
    q=GraphQuery("oi10-r2-nonpath","structural",["a"],{"relation_types":[r1.I]})
    old=r1.fresh(before,q,backend)
    ev=transition(before,after,[old])
    prior=legacy(ev,[old])
    out=assess_conservative_path(evolution=ev,artifacts=[old])
    assert out.impact_report.to_dict()==prior.impact_report.to_dict()
    assert out.reverification_plan.is_empty and prior.reverification_plan.is_empty
    assert out.reverification_plan.policy_version==CONSERVATIVE_PATH_POLICY_VERSION
    emit(record_testsuite_property,"nonpath",backend,impact_unchanged=True)
