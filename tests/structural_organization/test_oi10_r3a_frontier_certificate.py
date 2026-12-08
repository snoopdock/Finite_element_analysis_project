"""R3a test-only graph-relative bounded reachability certificate pilot.

Checker never calls traversal or a backend. The test producer projects actual
walk hits to graph-relative parent witnesses, not actual occurrence provenance.
No production planning decision consumes this experiment.
"""
import copy
import hashlib
import json

import pytest

from audit_engine.semantic_audit.evolution.snapshots import GraphSnapshot
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection

import test_oi10_r1_path_frontier_characterization as r1

BACKENDS=("reference","networkx")


class Refusal(ValueError):
    pass


def require(condition,reason):
    if not condition:
        raise Refusal(reason)


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),
                                     ensure_ascii=True,allow_nan=False).encode("ascii")).hexdigest()


def request(direction,depth,selector="only",relations=None):
    if relations is None:
        relations=[r1.I] if selector=="only" else []
    return {"source":"a","direction":direction,"max_depth":depth,
            "selector":selector,"relations":relations}


def check(snapshot,scope,cert,*,approved_snapshot,approved_scope):
    """Check witness against independently supplied exact input commitments."""
    require(digest(snapshot)==approved_snapshot,"snapshot binding")
    require(digest(scope)==approved_scope,"scope binding")
    require(type(scope) is dict and set(scope)=={"source","direction","max_depth","selector","relations"},"scope shape")
    source,direction,k=scope["source"],scope["direction"],scope["max_depth"]
    selector,relations=scope["selector"],scope["relations"]
    require(type(source) is str and direction in ("outgoing","incoming","both"),"source/direction")
    require(type(k) is int and k>=0,"depth domain")
    require(type(relations) is list and all(type(x) is str and x for x in relations)
            and len(relations)==len(set(relations)),"relation domain")
    require((selector=="only" and bool(relations)) or
            (selector in ("all","none") and not relations),"selector domain")
    require(type(cert) is dict and set(cert)=={"schema","snapshot","scope","depths","parents"},"certificate shape")
    require(cert["schema"]=="oi10-frontier-experiment/v1" and cert["snapshot"]==approved_snapshot
            and cert["scope"]==approved_scope,"certificate binding")
    nodes=[n["id"] for n in snapshot["nodes"]]
    require(len(nodes)==len(set(nodes)) and source in nodes,"node domain")
    edges=snapshot["edges"]
    edge_map={e["edge_id"]:e for e in edges}
    require(len(edge_map)==len(edges),"occurrence uniqueness")
    universe=set(nodes)
    require(all(e["source"] in universe and e["target"] in universe for e in edges),"edge endpoints")

    # Project eligible oriented incidences independently of producer traversal.
    def oriented(e):
        if selector=="none" or (selector=="only" and e["relation"] not in relations):
            return ()
        u,v=e["source"],e["target"]
        if direction=="outgoing":
            return ((u,v),)
        if direction=="incoming":
            return ((v,u),)
        return ((u,v),(v,u))

    labels,parents=cert["depths"],cert["parents"]
    require(type(labels) is dict and type(parents) is dict,"label shape")
    require(set(labels)<=universe and source in labels,"label domain")
    require(all(type(d) is int and 0<=d<=k for d in labels.values()),"label range")
    require(labels[source]==0 and all(d>0 for v,d in labels.items() if v!=source),"root label")
    require(set(parents)==set(labels)-{source},"parent coverage")
    for v,pair in parents.items():
        require(type(pair) is list and len(pair)==2 and all(type(x) is str for x in pair),"parent shape")
        u,edge_id=pair
        require(u in labels and edge_id in edge_map,"parent membership")
        require((u,v) in oriented(edge_map[edge_id]),"parent incidence")
        require(labels[v]==labels[u]+1,"parent depth")
    for e in edges:
        for u,v in oriented(e):
            if u in labels and labels[u]<k:
                require(v in labels,"frontier closure")
                require(labels[v]<=labels[u]+1,"shortest inequality")
    return dict(labels)


def produce(graph,scope,backend,*,max_steps=None):
    snapshot=GraphSnapshot.capture(graph,semantic_context=r1.CTX).to_dict()
    selector=scope["selector"]
    relations=None if selector=="all" else scope["relations"]
    service=SemanticGraphAnalysisService(graph,semantic_context=r1.CTX,traversal_backend=backend)
    try:
        walk=service.engine.traversal_engine.walk(
            scope["source"],direction=TraversalDirection(scope["direction"]),
            relation_types=relations,max_depth=scope["max_depth"],max_steps=max_steps)
    finally:
        service.engine.close()
    require(not walk.truncated,"truncated producer")
    require(walk.graph_fingerprint==snapshot["graph_fingerprint"],"producer graph")
    labels={scope["source"]:0}
    parents={}
    for hit in walk.hits:
        step=hit.path[-1]
        labels[hit.node_id]=hit.depth
        # Resolve one graph-relative matching occurrence. Equal duplicate edges
        # do not reveal which occurrence the computation actually visited.
        matches=[e["edge_id"] for e in snapshot["edges"]
                 if (e["source"],e["target"],e["relation"],e["edge_fingerprint"])==
                    (step.source_id,step.target_id,step.relation_type,step.evidence_id)]
        require(bool(matches),"producer encoding")
        parents[hit.node_id]=[step.traversed_from,min(matches)]
    return snapshot,{"schema":"oi10-frontier-experiment/v1","snapshot":digest(snapshot),
                     "scope":digest(scope),"depths":labels,"parents":parents}


def admit(snapshot,scope,cert):
    return check(snapshot,scope,cert,approved_snapshot=digest(snapshot),approved_scope=digest(scope))


def oracle(edges,scope):
    # Independent finite simple-path enumeration over literal fixture edges.
    labels={}
    def visit(path):
        d=len(path)-1
        labels[path[-1]]=min(labels.get(path[-1],d),d)
        if d==scope["max_depth"]:
            return
        for u,v,rel in edges:
            if scope["selector"]=="none" or (scope["selector"]=="only" and rel not in scope["relations"]):
                continue
            candidates=[]
            if scope["direction"] in ("outgoing","both") and u==path[-1]:
                candidates.append(v)
            if scope["direction"] in ("incoming","both") and v==path[-1]:
                candidates.append(u)
            for other in candidates:
                if other not in path:
                    visit((*path,other))
    visit((scope["source"],))
    return labels


def emit(record,name,**payload):
    record("oi10_r3a_"+name,json.dumps(payload,sort_keys=True))


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("case",r1.CASES,ids=[c[0] for c in r1.CASES])
def test_actual_walk_complete_frontier(case,backend,record_testsuite_property):
    name,direction,k,e0,e1,d0,d1,_,omitted=case
    scope=request(direction,k)
    checked=[]
    for edges,distance in ((e0,d0),(e1,d1)):
        graph=r1.graph(edges)
        snapshot,cert=produce(graph,scope,backend)
        labels=admit(snapshot,scope,cert)
        assert labels==oracle(edges,scope) and labels.get("c")==distance
        checked.append(labels)
    if omitted is not None:
        assert omitted in checked[0]
    emit(record_testsuite_property,name+"_"+backend,predecessor=checked[0],
         successor=checked[1],omitted_legacy_member=omitted,checker_accepted=True,
         actual_occurrence_proven=False,planning_authorized=False)


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("selector,k,expected",[
    ("all",2,{"a":0,"b":1,"c":1}),
    ("none",2,{"a":0}),
    ("only",2,{"a":0,"b":1}),
    ("all",0,{"a":0}),
],ids=["all","none","only","zero-depth"])
def test_selector_and_occurrence_controls(selector,k,expected,backend,record_testsuite_property):
    edges=[r1.AB,r1.AB,("a","a",r1.I),("a","c",r1.D)]
    scope=request("both",k,selector)
    snapshot,cert=produce(r1.graph(edges),scope,backend)
    labels=admit(snapshot,scope,cert)
    assert labels==oracle(edges,scope)==expected
    emit(record_testsuite_property,"selector_"+selector+"_"+str(k)+"_"+backend,
         labels=labels,edge_occurrences=len(snapshot["edges"]),checker_accepted=True)


@pytest.mark.parametrize("fault,reason",[
    ("snapshot","snapshot binding"),("scope","scope binding"),
    ("certificate","certificate binding"),("missing","frontier closure"),
    ("extra","label domain"),("boolean","label range"),("root","root label"),
    ("parent_missing","parent coverage"),("parent_unknown","parent membership"),
    ("parent_direction","parent incidence"),("parent_relation","parent incidence"),
    ("nonminimal","shortest inequality"),
])
def test_checker_refuses_fault(fault,reason,record_testsuite_property):
    edges=[r1.AB,r1.BC,r1.AC,("b","d",r1.I),("a","e",r1.D)]
    scope=request("outgoing",3)
    snapshot,cert=produce(r1.graph(edges),scope,"reference")
    assert admit(snapshot,scope,cert)=={"a":0,"b":1,"c":1,"d":2}
    approved_snapshot,approved_scope=digest(snapshot),digest(scope)
    snapshot,scope,cert=copy.deepcopy((snapshot,scope,cert))
    edge_id=lambda u,v:next(e["edge_id"] for e in snapshot["edges"] if (e["source"],e["target"])==(u,v))
    if fault=="snapshot":
        snapshot["edges"].pop()
    elif fault=="scope":
        scope["max_depth"]=4
    elif fault=="certificate":
        cert["scope"]="0"*64
    elif fault=="missing":
        del cert["depths"]["d"]; del cert["parents"]["d"]
    elif fault=="extra":
        cert["depths"]["outside"]=1
    elif fault=="boolean":
        cert["depths"]["b"]=True
    elif fault=="root":
        cert["depths"]["a"]=1
    elif fault=="parent_missing":
        del cert["parents"]["b"]
    elif fault=="parent_unknown":
        cert["parents"]["b"]=["a","absent"]
    elif fault=="parent_direction":
        cert["parents"]["b"]=["a",edge_id("b","c")]
    elif fault=="parent_relation":
        cert["depths"]["e"]=1; cert["parents"]["e"]=["a",edge_id("a","e")]
    elif fault=="nonminimal":
        cert["depths"]["c"]=2; cert["parents"]["c"]=["b",edge_id("b","c")]
    else:
        raise AssertionError(fault)
    with pytest.raises(Refusal,match=reason):
        check(snapshot,scope,cert,approved_snapshot=approved_snapshot,approved_scope=approved_scope)
    emit(record_testsuite_property,"fault_"+fault,refused=True,reason=reason)


@pytest.mark.parametrize("backend",BACKENDS)
def test_truncated_walk_not_certified(backend,record_testsuite_property):
    with pytest.raises(Refusal,match="truncated producer"):
        produce(r1.graph([r1.AB,r1.BC]),request("outgoing",2),backend,max_steps=1)
    emit(record_testsuite_property,"truncated_"+backend,refused=True,certificate_created=False)
