"""R4.3a: explicit replay versus fresh analysis and rule execution.

The fresh route uses the original request, a new engine and a new verifier,
without consuming the predecessor receipt or replay plan. It shares the
actual production primitive algorithms; the literal fixture outcomes provide
an independent small-graph oracle. This is not an incremental coverage proof.
"""
import json

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import SemanticContext, intent_capture as v2
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.evolution import intent_replay as replay
from audit_engine.semantic_audit.evolution import IncrementalReverificationService, SemanticGraphEvolutionService
from audit_engine.semantic_audit.rules import DomainAuditRule, DomainRuleExecutor, DomainRuleScope, SemanticAuditRule

import test_oi09_r3_2c1_executor_integration as chain
import test_oi09_r2b2_executor_boundary as history

CTX=SemanticContext()
IMPORT=("a","b","IMPORTS")
NEXT=("b","c","IMPORTS")
DIRECT=("a","c","IMPORTS")
BACKENDS=("reference","networkx")
PAIRS=[(a,b) for a in BACKENDS for b in BACKENDS]
# name, operation, constraints, predecessor edges, successor edges,
# literal predecessor hits, literal successor hits, successor status,
# expected successor path length (when a path query), context changed.
CASES=[
    ("all_add","structural",{},[IMPORT],[IMPORT,DIRECT],["b"],["b","c"],"completed",None,False),
    ("none_add","structural",{"relation_types":[]},[IMPORT],[IMPORT,DIRECT],[],[],"no_match",None,False),
    ("only_replace","structural",{"relation_types":["IMPORTS"]},[IMPORT],
     [("a","b","DEPENDS_ON")],["b"],[],"no_match",None,False),
    ("incoming_add","structural",{"direction":"incoming"},[("b","a","IMPORTS")],
     [("b","a","IMPORTS"),("c","a","IMPORTS")],["b"],["b","c"],"completed",None,False),
    ("unbounded_delete","dependency",{"max_depth":"unbounded"},[IMPORT,NEXT],[IMPORT],
     ["b","c"],["b"],"completed",None,False),
    ("bounded_extend","dependency",{"max_depth":1},[IMPORT],[IMPORT,NEXT],
     ["b"],["b"],"completed",None,False),
    ("hidden_frontier","path",{"target_entity":"c","relation_types":["IMPORTS"],"max_depth":2},
     [IMPORT],[IMPORT,NEXT],[],["c"],"completed",2,False),
    ("path_delete","path",{"target_entity":"c","max_depth":"unbounded"},[IMPORT,NEXT],[IMPORT],
     ["c"],[],"no_match",None,False),
    ("incomplete_successor","path",{"target_entity":"c","max_traversal_steps":1},
     [DIRECT],[IMPORT,NEXT],["c"],[],"incomplete",None,False),
    ("context_only","structural",{},[IMPORT],[IMPORT],["b"],["b"],"completed",None,True),
]


def graph(edges):
    return SemanticGraph(nodes=[SemanticNode(n,"Module") for n in "abc"],
                         edges=[SemanticEdge(*e) for e in edges])


def fresh(g,q,context,backend):
    service=SemanticGraphAnalysisService(g,semantic_context=context,traversal_backend=backend)
    try:
        return service.analyze(q)
    finally:
        service.engine.close()


def emit(record,label,value):
    record("oi09_r4_3a_"+label,v2._wire(value).decode("ascii"))


def admitted(g,cap):
    key=cap.receipt_sha256
    cat=replay.CaptureCatalog([key])
    assert cat.admit(replay.encode_bundle(cap),expected_receipt_sha256=key,
                     predecessor_graph=g,predecessor_context=CTX)==key
    return cat,key


@pytest.mark.parametrize("old_backend,new_backend",PAIRS,ids=[a+"-to-"+b for a,b in PAIRS])
@pytest.mark.parametrize("case",CASES,ids=[row[0] for row in CASES])
def test_explicit_replay_equals_fresh_original_request(case,old_backend,new_backend,record_testsuite_property):
    name,kind,constraints,edges0,edges1,hits0,hits1,status,path_length,changed_context=case
    before,after=graph(edges0),graph(edges1)
    ctx=SemanticContext(relationship_vocabulary_version="r4.3a-fixture/v1") if changed_context else CTX
    q=GraphQuery("r4.3a-"+name,kind,["a"],constraints)
    immutable=[v2._wire(x.to_dict()) for x in (before,after,q)]
    old=v2.capture_analysis(before,q,semantic_context=CTX,backend=old_backend)
    old_result=json.loads(old.result_bytes); old_receipt=json.loads(old.receipt_bytes)
    assert old_result["discovered_entities"]==hits0
    assert old_result["status"]==("completed" if hits0 else "no_match")
    cat,key=admitted(before,old)
    out=replay.replay_capture(cat,key,predecessor_graph=before,predecessor_context=CTX,
                              successor_graph=after,successor_context=ctx,backend=new_backend)
    expected=replay.CaptureReplayStatus.INCOMPLETE if status=="incomplete" else replay.CaptureReplayStatus.REPLAYED
    assert out.status is expected and out.succeeded is (status!="incomplete")
    assert out.capture is not None
    actual=json.loads(out.capture.result_bytes); receipt=json.loads(out.capture.receipt_bytes)
    direct=fresh(after,q,ctx,new_backend).to_dict()
    reference=fresh(after,q,ctx,"reference").to_dict()
    assert actual["status"]==status and actual["discovered_entities"]==hits1
    assert v2._wire(direct)==out.capture.result_bytes
    assert {k:v for k,v in actual.items() if k!="metadata"}=={k:v for k,v in reference.items() if k!="metadata"}
    # All primitive semantic metadata must also agree with the reference;
    # remove only the explicitly backend-specific metadata keys.
    def semantic_metadata(result):
        return {k:v for k,v in result["metadata"].items()
                if not k.startswith(("backend_","computation_"))}
    assert semantic_metadata(actual)==semantic_metadata(reference)
    if kind=="path":
        assert actual["metadata"]["path_length"]==path_length
    assert receipt["intent_sha256"]==old_receipt["intent_sha256"]
    assert receipt["instance_sha256"]!=old_receipt["instance_sha256"]
    assert receipt["attempt_id"]!=old_receipt["attempt_id"]
    assert receipt["backend"]==new_backend
    assert cat.get(key)==old and len(cat)==1 and cat.get(out.capture.receipt_sha256) is None
    assert not out.to_dict()["publication_authorized"] and not out.to_dict()["incremental_coverage_established"]
    assert [v2._wire(x.to_dict()) for x in (before,after,q)]==immutable
    emit(record_testsuite_property,name+"_"+old_backend+"_"+new_backend,
         {"before_hits":hits0,"fresh_hits":hits1,"status":status,"replay_status":out.status.value,
          "path_length":path_length,"old_backend":old_backend,"new_backend":new_backend,
          "fresh_result_sha256":v2.sha256(v2._wire(direct)),"successor_result_sha256":receipt["result_sha256"],
          "reference_semantic_projection_equal":True,"fresh_same_backend_bytes_equal":True,
          "coverage_established":False,"context_changed":changed_context})


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("route",["capture","legacy-bound"])
def test_selected_chain_matches_fresh_rule_execution(route,backend,record_testsuite_property):
    args,old_domain=chain.setup(route)
    args["backend"]=backend
    g=args["after_graph"]; ctx=args["evolution"].after_snapshot.semantic_context
    q=GraphQuery("oi09-chain","structural",["prod"])
    old=next(iter(args["catalog"].analyses.values()))
    old_bytes=v2._wire(old.to_dict())
    # Catalog stores the evaluation policy, not the domain selection contract.
    policy=next(iter(args["catalog"].rules.values()))
    rule=history.chain_domain_rule()
    assert type(policy) is SemanticAuditRule and type(rule) is DomainAuditRule
    assert rule.policy.to_dict()==policy.to_dict()
    assert rule.selector.scope is DomainRuleScope.OBSERVATION
    assert rule.selector.predicates==("DEPENDS_ON",)
    assert rule.selector.source_entity_types==rule.selector.target_entity_types==("Module",)
    assert rule.verifier_id=="graph-attribute-constraint"
    assert rule.obligation_parameters=={"relation_types":["DEPENDS_ON"],
                                        "source_attributes":{"lifecycle":"production"},
                                        "target_attributes":{"lifecycle":"experimental"}}
    assert rule.required_semantic_context=={}
    # Fresh rule execution independently selects its obligation from the
    # successor analysis, instead of rebasing a historical obligation.
    direct=fresh(g,q,ctx,backend)
    domain=DomainRuleExecutor(history.verifier()).execute(rule,direct,g)
    assert direct.discovered_entities==("exp",)
    assert domain.eligible and domain.reason=="executed"
    assert len(domain.obligations)==len(domain.receipts)==len(domain.evaluations)==1 and not domain.findings
    assert domain.receipts[0].decision.value=="refuted"
    out,evidence,projection=chain.run(args)
    assert out.succeeded and out.successor_capture.result_bytes==v2._wire(direct.to_dict())
    assert [t["status"] for t in projection["task_executions"]]==["completed"]*3
    assert len(projection["obligations"])==len(projection["receipts"])==len(projection["evaluations"])==1
    assert projection["obligations"][0]==domain.obligations[0].to_dict()
    # Receipt/evaluation fields are compared by explicit semantic binding;
    # this does not assert equality of every historical execution record.
    receipt=projection["receipts"][0]; expected=domain.receipts[0].to_dict()
    for field in ("obligation_id","source_analysis_id","verifier_id","verifier_version","decision"):
        assert receipt[field]==expected[field]
    evaluation=projection["evaluations"][0]; expected_eval=domain.evaluations[0].to_dict()
    for field in ("rule_id","rule_version","obligation_id","disposition","reason"):
        assert evaluation[field]==expected_eval[field]
    assert projection["findings"]==[] and not domain.findings
    assert projection["task_executions"][-1]["reconciliation"]["disposition"]=="finding_not_triggered"
    assert old_domain.findings[0].lifecycle_status.value=="open" and v2._wire(old.to_dict())==old_bytes
    assert evidence["publication_authorized"] is evidence["incremental_coverage_established"] is False
    emit(record_testsuite_property,"chain_"+route+"_"+backend,
         {"fresh_decision":expected["decision"],"replay_decision":receipt["decision"],
          "fresh_obligation_equal":True,"rule_disposition_equal":True,"fresh_findings":0,
          "domain_rule_sha256":v2.sha256(v2._wire(rule.to_dict())),
          "catalog_policy_bound":True,"domain_selector_from_original_fixture":True,
          "historical_finding_unchanged":True,"coverage_established":False,
          "fresh_analysis_sha256":v2.sha256(v2._wire(direct.to_dict()))})


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("edge,validity",[(DIRECT,"recheck_required"),(NEXT,"current")],
                         ids=["direct-addition","hidden-frontier"])
def test_planner_coverage_counterexample_is_not_replay_failure(edge,validity,backend,record_testsuite_property):
    before,after=graph([IMPORT]),graph([IMPORT,edge])
    q=GraphQuery("r4.3a-coverage","path",["a"],
                 {"target_entity":"c","relation_types":["IMPORTS"],"max_depth":2})
    old=fresh(before,q,CTX,backend)
    cap=v2.capture_analysis(before,q,backend=backend)
    assert cap.result_bytes==v2._wire(old.to_dict()) and old.status.value=="no_match"
    direct=fresh(after,q,CTX,backend)
    assert direct.status.value=="completed" and direct.discovered_entities==("c",)
    assert direct.metadata["path_length"]==(1 if edge==DIRECT else 2)
    evolution=SemanticGraphEvolutionService().compare(before_graph=before,after_graph=after,
                                                       before_context=CTX,artifacts=[old])
    assessment=IncrementalReverificationService().assess(evolution=evolution,artifacts=[old])
    actual=assessment.impact_report.by_id(old.analysis_id).validity.value
    assert actual==validity
    tasks=assessment.reverification_plan.tasks
    assert len(tasks)==(0 if validity=="current" else 1)
    cat,key=admitted(before,cap)
    out=replay.replay_capture(cat,key,predecessor_graph=before,predecessor_context=CTX,
                              successor_graph=after,successor_context=CTX,backend=backend)
    assert out.status is replay.CaptureReplayStatus.REPLAYED and out.capture.result_bytes==v2._wire(direct.to_dict())
    assert out.to_dict()["incremental_coverage_established"] is False
    emit(record_testsuite_property,"planner_"+edge[0]+"_"+backend,
         {"fresh_hits":["c"],"replay_matches_fresh":True,"planner_validity":actual,"planned_tasks":len(tasks),
          "known_oi10_defect":validity=="current","coverage_established":False,"activation":"hold"})
