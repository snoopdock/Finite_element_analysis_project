"""OI-10 R1: characterize the existing path-impact boundary, not a repair.

Literal small-graph shortest distances, independent simple-path enumeration,
fresh real analyses and actual impact/planning services are compared. No
mocking, replay, or artificial status injection. A green defect case means
the counterexample was reproduced, never that the planner is sound.
"""
import json

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.evolution import IncrementalReverificationService, SemanticGraphEvolutionService
from audit_engine.semantic_audit.evolution.impact import profile_analysis

CTX=SemanticContext()
NODES=tuple("abcde")
I="IMPORTS"
D="DEPENDS_ON"
AB=("a","b",I)
BC=("b","c",I)
AC=("a","c",I)
BA=("b","a",I)
CB=("c","b",I)
DE=("d","e",I)
# name, direction, depth, before edges, after edges, old distance, new distance,
# current observed planner validity, omitted frontier member (if any).
CASES=[
    ("outgoing_hidden","outgoing",2,[AB],[AB,BC],None,2,"current","b"),
    ("incoming_hidden","incoming",2,[BA],[BA,CB],None,2,"current","b"),
    ("both_hidden","both",2,[BA],[BA,BC],None,2,"current","b"),
    ("positive_shortcut","outgoing",4,[AB,("b","d",I),("d","c",I),("a","e",I)],
     [AB,("b","d",I),("d","c",I),("a","e",I),("e","c",I)],3,2,"current","e"),
    ("direct_addition","outgoing",2,[AB],[AB,AC],None,1,"recheck_required",None),
    ("depth_boundary","outgoing",1,[AB],[AB,BC],None,None,"current",None),
    ("disconnected","outgoing",2,[AB],[AB,DE],None,None,"current",None),
    ("excluded_relation","outgoing",2,[AB],[AB,("a","c",D)],None,None,"current",None),
    ("noop","outgoing",2,[AB],[AB],None,None,"current",None),
]


def graph(edges):
    return SemanticGraph(nodes=[SemanticNode(n,"Module") for n in NODES],
                         edges=[SemanticEdge(*e) for e in edges])


def literal_distance(edges,direction,limit):
    # Enumerate finite simple paths from the literal edge tuples, independent
    # of product BFS, Graph Engine traversal, impact profiles and replay.
    def successors(node):
        for u,v,relation in edges:
            if relation!=I:
                continue
            if direction in ("outgoing","both") and u==node:
                yield v
            if direction in ("incoming","both") and v==node:
                yield u

    distances=[]
    def visit(path):
        if path[-1]=="c":
            distances.append(len(path)-1)
            return
        if len(path)-1==limit:
            return
        for other in successors(path[-1]):
            if other not in path:
                visit((*path,other))
    visit(("a",))
    return min(distances) if distances else None


def fresh(g,q,backend):
    service=SemanticGraphAnalysisService(g,semantic_context=CTX,traversal_backend=backend)
    try:
        return service.analyze(q)
    finally:
        service.engine.close()


@pytest.mark.parametrize("backend",["reference","networkx"])
@pytest.mark.parametrize("case",CASES,ids=[row[0] for row in CASES])
def test_path_frontier_characterization(case,backend,record_testsuite_property):
    name,direction,depth,edges0,edges1,distance0,distance1,validity,omitted=case
    assert literal_distance(edges0,direction,depth)==distance0
    assert literal_distance(edges1,direction,depth)==distance1
    before,after=graph(edges0),graph(edges1)
    q=GraphQuery("oi10-r1-"+name,"path",["a"],
                 {"target_entity":"c","relation_types":[I],"direction":direction,"max_depth":depth})
    old=fresh(before,q,backend)
    new=fresh(after,q,backend)
    for result,distance in ((old,distance0),(new,distance1)):
        assert result.status.value==("no_match" if distance is None else "completed")
        assert result.metadata["path_length"]==distance
        assert result.metadata["truncated"] is False
        assert result.discovered_entities==(() if distance is None else ("c",))
        assert len(result.observations)==(distance or 0)
    profile=profile_analysis(old)
    assert profile.impact_scope.value=="path_frontier"
    assert profile.metadata["direction"]==direction and profile.metadata["max_depth"]==depth
    if omitted is not None:
        assert omitted not in profile.metadata["node_depths"]
        assert omitted not in profile.node_ids
        assert old.metadata["visited_node_count"]>len(profile.metadata["node_depths"])
    evolution=SemanticGraphEvolutionService().compare(
        before_graph=before,after_graph=after,before_context=CTX,artifacts=[old])
    coarse=evolution.invalidation_report.artifacts
    assert len(coarse)==1
    assert coarse[0].validity.value==("current" if edges0==edges1 else "recheck_required")
    result=IncrementalReverificationService().assess(evolution=evolution,artifacts=[old])
    actual=result.impact_report.by_id(old.analysis_id)
    tasks=result.reverification_plan.tasks
    assert actual.validity.value==validity
    assert len(tasks)==(0 if validity=="current" else 1)
    if tasks:
        assert tasks[0].artifact_id==old.analysis_id and tasks[0].action.value=="rerun_analysis"
    false_current=distance0!=distance1 and validity=="current"
    assert false_current is (omitted is not None)
    record_testsuite_property("oi10_r1_"+name+"_"+backend,json.dumps({
        "backend":backend,"direction":direction,"max_depth":depth,
        "old_literal_distance":distance0,"new_literal_distance":distance1,
        "old_status":old.status.value,"new_status":new.status.value,
        "old_visited_count":old.metadata["visited_node_count"],
        "old_profile_nodes":list(profile.node_ids),
        "old_profile_depths":profile.metadata["node_depths"],
        "omitted_frontier":omitted,"coarse_validity":coarse[0].validity.value,
        "fine_validity":actual.validity.value,"planned_tasks":len(tasks),
        "false_current":false_current,"normative_repair":False,
        "coverage_established":False
    },sort_keys=True))
