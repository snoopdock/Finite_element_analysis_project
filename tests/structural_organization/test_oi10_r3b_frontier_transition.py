"""R3b: graph-relative transition predicate, NOT a planner admission.

Recheck the predecessor certificate against successor snapshot records using
the same parents and labels; independently compare active eligible occurrence
records. No successor traversal is called by the predicate. Fresh analysis
and independently enumerated distances are experimental controls only.
"""
import copy
import json

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticEdge
from audit_engine.semantic_audit.evolution import IncrementalReverificationService
from audit_engine.semantic_audit.evolution import SemanticGraphEvolutionService
from audit_engine.semantic_audit.evolution.conservative_path import assess_conservative_path
from audit_engine.semantic_audit.evolution.snapshots import GraphSnapshot
from audit_engine.semantic_audit.graph.analysis import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3a_frontier_certificate as r3


def active_records(snapshot,scope,labels):
    """Exact unordered multiset of eligible active oriented occurrence records."""
    rows=[]
    for edge in snapshot["edges"]:
        if scope["selector"]=="none" or (scope["selector"]=="only" and edge["relation"] not in scope["relations"]):
            continue
        u,v=edge["source"],edge["target"]
        directions=[]
        if scope["direction"] in ("outgoing","both"):
            directions.append((u,v))
        if scope["direction"] in ("incoming","both") and not (scope["direction"]=="both" and u==v):
            directions.append((v,u))
        for a,b in directions:
            if a in labels and labels[a]<scope["max_depth"]:
                rows.append(json.dumps([a,b,edge],sort_keys=True,separators=(",",":"),
                                       ensure_ascii=True,allow_nan=False))
    return sorted(rows)


def assess_transition_experiment(before,after,scope,cert,*,approved_before,approved_after,approved_scope):
    """Only prove transport of distances and equality of active occurrence bags.

    Input commitments are external premises in this test fixture, not an
    authentication mechanism. Never emit CURRENT or a reverification plan.
    """
    labels=r3.check(before,scope,cert,approved_snapshot=approved_before,approved_scope=approved_scope)
    r3.require(r3.digest(after)==approved_after,"successor binding")
    r3.require(before["semantic_context"]==after["semantic_context"],"context changed")
    # New binding is an explicit mathematical hypothesis on the approved
    # successor, not a relabeling of a historical execution receipt.
    transported=copy.deepcopy(cert)
    transported["snapshot"]=approved_after
    try:
        successor=r3.check(after,scope,transported,approved_snapshot=approved_after,
                           approved_scope=approved_scope)
    except r3.Refusal as exc:
        return {"distance_transport":False,"active_records_equal":None,
                "refusal":str(exc),"planning_authorized":False}
    assert successor==labels
    left,right=active_records(before,scope,labels),active_records(after,scope,labels)
    return {"distance_transport":True,"active_records_equal":left==right,
            "refusal":None,"planning_authorized":False}


def compare(before,after,scope,cert):
    return assess_transition_experiment(before,after,scope,cert,
        approved_before=r3.digest(before),approved_after=r3.digest(after),
        approved_scope=r3.digest(scope))


def snapshot(graph,context=r1.CTX):
    return GraphSnapshot.capture(graph,semantic_context=context).to_dict()


def query(name,scope):
    constraints={"target_entity":"c","direction":scope["direction"],"max_depth":scope["max_depth"]}
    if scope["selector"]!="all":
        constraints["relation_types"]=scope["relations"]
    return GraphQuery("oi10-r3b-"+name,"path",["a"],constraints)


def projection(result):
    # Compare graph-relative observation/evidence/primitive metadata, excluding
    # only graph/analysis identity and backend-specific metadata. This is not
    # an authorized equivalence relation for historical artifacts.
    value=result.to_dict()
    del value["analysis_id"],value["graph_fingerprint"]
    value["metadata"]={k:v for k,v in value["metadata"].items()
                       if not k.startswith(("backend_","computation_"))}
    return value


# name, explicit scope, predecessor/successor edges, expected label equality,
# transported old parents/labels accepted, active records equal (None means
# not established), projected PATH result equal.
BASE=[
    (name,r3.request(direction,k),e0,e1,d0==d1,d0==d1,
     True if d0==d1 else None,d0==d1)
    for name,direction,k,e0,e1,d0,d1,_,_ in r1.CASES
]
AB,BC,AC,DE,I,D=r1.AB,r1.BC,r1.AC,r1.DE,r1.I,r1.D
AD=("a","d",I)
DC=("d","c",I)
EXTRA=[
    ("equal_witness_replace",r3.request("outgoing",3),
     [AB,AD,BC,DC],[AB,AD,DC],True,False,None,False),
    ("duplicate_add",r3.request("outgoing",2),[AB,BC],[AB,AB,BC],True,True,False,False),
    ("active_selfloop",r3.request("outgoing",2),[AB,BC],[AB,BC,("b","b",I)],True,True,False,False),
    ("outside_delete",r3.request("outgoing",2),[AB,BC,DE],[AB,BC],True,True,True,True),
    ("witness_delete",r3.request("outgoing",2),[AB,BC],[AB],False,False,None,False),
    ("multi_add",r3.request("outgoing",3),[AB],[AB,("b","d",I),DC],False,False,None,False),
    ("none_changed",r3.request("outgoing",2,"none"),[AB],[AC],True,True,True,True),
    ("all_new_relation",r3.request("outgoing",2,"all"),[AB],[AB,("a","c",D)],False,False,None,False),
    ("zero_depth",r3.request("outgoing",0,"all"),[AB],[AC],True,True,True,True),
    ("both_selfloop",r3.request("both",2),[r1.BA],[r1.BA,("a","a",I)],True,True,False,False),
]


def emit(record,name,**payload):
    record("oi10_r3b_"+name,json.dumps(payload,sort_keys=True))


@pytest.mark.parametrize("backend",r3.BACKENDS)
@pytest.mark.parametrize("case",BASE+EXTRA,ids=[c[0] for c in BASE+EXTRA])
def test_transition_against_fresh_computation(case,backend,record_testsuite_property):
    name,scope,e0,e1,same_labels,transported,active_same,projection_same=case
    g0,g1=r1.graph(e0),r1.graph(e1)
    before,cert=r3.produce(g0,scope,backend)
    after=snapshot(g1)
    original=r3.digest(cert)
    candidate=compare(before,after,scope,cert)
    assert r3.digest(cert)==original
    assert candidate["distance_transport"] is transported
    assert candidate["active_records_equal"] is active_same
    assert candidate["planning_authorized"] is False
    # Independent successor traversal only AFTER the candidate result.
    fresh_after,fresh_cert=r3.produce(g1,scope,backend)
    assert fresh_after==after
    d0=r3.admit(before,scope,cert)
    d1=r3.admit(after,scope,fresh_cert)
    assert d0==r3.oracle(e0,scope) and d1==r3.oracle(e1,scope)
    assert (d0==d1) is same_labels
    if transported:
        assert d0==d1
    old,new=(r1.fresh(g,query(name,scope),backend) for g in (g0,g1))
    assert old.metadata["path_length"]==d0.get("c")
    assert new.metadata["path_length"]==d1.get("c")
    assert (projection(old)==projection(new)) is projection_same
    if active_same is True:
        assert projection_same
    ev=SemanticGraphEvolutionService().compare(
        before_graph=g0,after_graph=g1,before_context=r1.CTX,artifacts=[old])
    conservative=assess_conservative_path(evolution=ev,artifacts=[old])
    tasks=conservative.reverification_plan.tasks
    assert len(tasks)==(0 if e0==e1 else 1)
    emit(record_testsuite_property,name+"_"+backend,**candidate,
         old_labels=d0,new_labels=d1,labels_equal=same_labels,
         path_projection_equal=projection_same,conservative_tasks=len(tasks),
         old_examined_edges=old.metadata["examined_edges"],new_examined_edges=new.metadata["examined_edges"],
         graph_identity_equal=old.graph_fingerprint==new.graph_fingerprint,
         witness_equal=old.to_dict()["observations"]==new.to_dict()["observations"],
         actual_occurrence_proven=False)


@pytest.mark.parametrize("fault,reason",[
    ("predecessor","snapshot binding"),("successor","successor binding"),
    ("scope","scope binding"),("context","context changed"),
])
def test_transition_input_refusal(fault,reason,record_testsuite_property):
    scope=r3.request("outgoing",2)
    before,cert=r3.produce(r1.graph([AB]),scope,"reference")
    after=snapshot(r1.graph([AB,BC]))
    approved_before,approved_after,approved_scope=map(r3.digest,(before,after,scope))
    if fault=="predecessor":
        before["edges"].clear()
    elif fault=="successor":
        after["edges"].clear()
    elif fault=="scope":
        scope["max_depth"]=3
    elif fault=="context":
        after=snapshot(r1.graph([AB,BC]),SemanticContext(relationship_vocabulary_version="oi10-r3b/v1"))
        approved_after=r3.digest(after)
    with pytest.raises(r3.Refusal,match=reason):
        assess_transition_experiment(before,after,scope,cert,
            approved_before=approved_before,approved_after=approved_after,approved_scope=approved_scope)
    emit(record_testsuite_property,"fault_"+fault,refused=True,reason=reason)


def test_same_graph_identity_and_active_bag_do_not_bind_witness_order(record_testsuite_property):
    # Reference adjacency sorting ties on endpoints/relation. Different
    # attributes distinguish evidence but are not part of that sort key.
    g0,g1=r1.graph([]),r1.graph([])
    for graph,values in ((g0,[1,2]),(g1,[2,1])):
        for value in values:
            graph.add_edge(SemanticEdge("a","c",I,{"variant":value}))
    scope=r3.request("outgoing",1)
    before,cert=r3.produce(g0,scope,"reference")
    after=snapshot(g1)
    assert before==after and g0.to_dict()!=g1.to_dict()
    candidate=compare(before,after,scope,cert)
    assert candidate["distance_transport"] is candidate["active_records_equal"] is True
    assert candidate["planning_authorized"] is False
    q=query("order_collision",scope)
    old,new=(r1.fresh(g,q,"reference") for g in (g0,g1))
    assert old.analysis_id==new.analysis_id and old.graph_fingerprint==new.graph_fingerprint
    assert old.metadata["path_length"]==new.metadata["path_length"]==1
    assert old.to_dict()["evidence"]!=new.to_dict()["evidence"]
    assert old.to_dict()["observations"]!=new.to_dict()["observations"]
    assert old.evidence[0].provenance["edge_attributes"]=={"variant":1}
    assert new.evidence[0].provenance["edge_attributes"]=={"variant":2}
    assert projection(old)!=projection(new)
    ev=SemanticGraphEvolutionService().compare(
        before_graph=g0,after_graph=g1,before_context=r1.CTX,artifacts=[old])
    assert ev.graph_delta.is_noop
    legacy=IncrementalReverificationService().assess(evolution=ev,artifacts=[old])
    conservative=assess_conservative_path(evolution=ev,artifacts=[old])
    assert legacy.reverification_plan.is_empty and conservative.reverification_plan.is_empty
    emit(record_testsuite_property,"order_collision",**candidate,graph_identity_equal=True,
         snapshot_equal=True,analysis_identity_equal=True,path_projection_equal=False,
         witness_equal=False,old_variant=1,new_variant=2,
         legacy_tasks=0,conservative_tasks=0,known_identity_defect=True)
