"""F2h.1 — Measure the existing public request -> actual operation boundary.

No candidate runner, synthesized query ID, replacement analyzer or new
production abstraction. Instrument the actual persistent consumer route and
delegate every observed operation to its original method.
"""
from contextlib import contextmanager, ExitStack
from copy import deepcopy
import importlib
import inspect
import json
from unittest.mock import patch

import pytest

import test_f2g1_analyzer_binding as prior

old, module = prior.old, prior.engine_module
service_module = prior.service_module
WALK = inspect.signature(old.TRAVERSAL.GraphTraversalEngine.walk)
DEP = ("IMPORTS", "DEPENDS_ON")
IMPACT = ("IMPORTS", "DEPENDS_ON", "CALLS", "INVOKES", "TESTS")
OWN = ("IMPLEMENTS", "IMPLEMENTED_BY", "DEFINES", "MEMBER_OF")


def graph(nodes="abcd", rows=None):
    if rows is None:
        rows = (("a", "b", "IMPORTS"), ("a", "d", "CALLS"),
                ("b", "c", "DEPENDS_ON"))
    return old.MODEL.SemanticGraph(
        nodes=[old.MODEL.SemanticNode(n, "T") for n in nodes],
        edges=[old.MODEL.SemanticEdge(a, b, r) for a, b, r in rows])


def public(name, kind, constraints, sources=(" a ", "")):
    return old.QUERIES.GraphQuery(" " + name + " ", kind, sources, deepcopy(constraints))


def call(source="a", direction="outgoing", relations=None, depth=1,
         visited=None, steps=None):
    return [source, direction, relations, depth, visited, steps]


@contextmanager
def observe(service):
    """Trace actual boundary order and full bound walk arguments separately.

    Only the reference signature supplies Python defaults to the trace;
    supplied keyword names are also retained, not inferred from result data.
    """
    engine = service.engine
    tr = engine.traversal_engine
    trace, walks, snapshots = [], [], []
    real_walk = tr.walk
    real_counter = tr.native_execution_counter_snapshot

    def walk(*args, **kwargs):
        bound = WALK.bind(tr, *args, **kwargs)
        bound.apply_defaults()
        v = bound.arguments
        trace.append("walk")
        walks.append({"bound": call(v["start_node"], v["direction"].value,
                                   v["relation_types"], v["max_depth"],
                                   v["max_visited_nodes"], v["max_steps"]),
                      "keywords": sorted(kwargs)})
        return real_walk(*args, **kwargs)

    def counters():
        trace.append("counter")
        value = real_counter()
        snapshots.append(None if value is None else dict(value))
        return value

    def mark(name, original):
        def measured(*args, **kwargs):
            trace.append(name)
            return original(*args, **kwargs)
        return measured

    real_guard = engine._assert_snapshot_unchanged
    def guard(boundary):
        trace.append("guard:" + boundary)
        return real_guard(boundary)

    with ExitStack() as stack:
        stack.enter_context(patch.object(engine, "_assert_snapshot_unchanged", side_effect=guard))
        stack.enter_context(patch.object(module, "validate_query",
                                         side_effect=mark("validate", module.validate_query)))
        stack.enter_context(patch.object(tr, "native_execution_counter_snapshot", side_effect=counters))
        stack.enter_context(patch.object(tr, "walk", side_effect=walk))
        stack.enter_context(patch.object(tr, "result_metadata",
                                         side_effect=mark("metadata", tr.result_metadata)))
        stack.enter_context(patch.object(engine.memory, "record",
                                         side_effect=mark("publish", engine.memory.record)))
        for route, analyzer in engine._analyzers.items():
            stack.enter_context(patch.object(analyzer, "analyze",
                side_effect=mark("analyze:" + route.value, analyzer.analyze)))
        impact = engine._analyzers[old.QUERIES.QueryType.IMPACT]
        stack.enter_context(patch.object(impact, "_dependency_cycles",
                                         side_effect=mark("cycle", impact._dependency_cycles)))
        yield trace, walks, snapshots


def expected_trace(kind, count, cycle=False):
    return ["guard:before_analysis", "validate", "counter", "analyze:" + kind] + [
        "walk"] * count + (["cycle"] if cycle else []) + [
        "guard:after_analysis", "counter", "metadata", "guard:before_publish", "publish"]


def property_value(record_testsuite_property, name, request, trace, walks, snapshots, result=None, error=None):
    value = {"request": request.to_dict(), "trace": trace, "walks": walks,
             "counter_snapshots": snapshots}
    if result is not None:
        value["result"] = {"query_id": result.query_id, "analysis_id": result.analysis_id,
                           "status": result.status.value, "parameters": result.parameters,
                           "sources": result.source_entities, "discovered": result.discovered_entities,
                           "context": result.semantic_context.fingerprint,
                           "execution": result.metadata.get("backend_analysis_execution")}
    if error is not None:
        value["error"] = {"class": type(error).__name__, "message": str(error)}
    record_testsuite_property("f2h1_" + name, json.dumps(value, sort_keys=True))


# Literal predictions from the public contract and the small directed graph,
# not parse_* calls or an alternate implementation used as expected values.
CASES = [
    ("struct-missing", "structural", {}, call(), ("b","d"), "completed"),
    ("struct-null", "structural", {"relation_types":None, "direction":None}, call(), ("b","d"), "completed"),
    ("struct-empty", "structural", {"relation_types":[]}, call(relations=()), (), "no_match"),
    ("struct-fixed", "structural", {"max_depth":99,"max_visited_nodes":0,"max_traversal_steps":False,
                                   "relation_types":" IMPORTS "}, call(relations=("IMPORTS",)), ("b",), "completed"),
    ("dep-missing", "dependency", {}, call(relations=DEP), ("b",), "completed"),
    ("dep-null", "dependency", {"relation_types":None,"max_depth":None}, call(relations=DEP), ("b",), "completed"),
    ("dep-empty", "dependency", {"relation_types":[]}, call(relations=()), (), "no_match"),
    ("dep-coerce", "dependency", {"relation_types":[" CALLS ","IMPORTS","CALLS"," "],
                                  "max_depth":1.9,"max_visited_nodes":4,"max_traversal_steps":3},
     call(relations=("CALLS","IMPORTS"),visited=4,steps=3), ("b","d"), "completed"),
    ("path-default", "path", {"target_entity":" c "}, call(depth=10), ("c",), "completed"),
    ("path-zero", "path", {"target_entity":"c","max_depth":0}, call(depth=0), (), "no_match"),
    ("path-unbounded", "path", {"target_entity":"c","max_depth":"unbounded","max_traversal_steps":1},
     call(depth=None,steps=1), (), "incomplete"),
    ("path-reflexive", "path", {"target_entity":"a"}, call(depth=10), (), "no_match"),
]


@pytest.mark.parametrize("name,kind,constraints,expected,discovered,status", CASES,
                         ids=[row[0] for row in CASES])
def test_actual_public_operation_arguments(name,kind,constraints,expected,discovered,status,
                                           record_testsuite_property):
    request = public(name,kind,constraints)
    service = service_module.SemanticGraphAnalysisService(graph())
    assert request.query_id == name and request.source_entities == ("a",)
    original = deepcopy(request.to_dict())
    with observe(service) as (trace, walks, snapshots):
        result = service.analyze(request)
    assert request.to_dict() == original
    assert trace == expected_trace(kind,1)
    assert snapshots == [None,None]
    assert [entry["bound"] for entry in walks] == [expected]
    keys = ["direction","max_depth","relation_types"]
    if kind != "structural":
        keys += ["max_visited_nodes","max_steps"]
    assert walks[0]["keywords"] == sorted(keys)
    assert result.query_id == name and result.source_entities == ("a",)
    assert result.discovered_entities == discovered and result.status.value == status
    assert result.parameters["relation_types"] == list(expected[2] or ())
    assert result.parameters["max_depth"] == expected[3]
    assert result.parameters["direction"] == expected[1]
    assert ((detached := service.memory.get(result.analysis_id)) is not result and detached == result)
    assert "backend_analysis_execution" not in result.metadata
    if name == "path-default":
        assert result.parameters["target_entity"] == "c" and result.metadata["path_length"] == 2
    if name == "path-unbounded":
        assert result.metadata["truncated"] and result.metadata["stop_reason"] == "max_traversal_steps"
    property_value(record_testsuite_property, name, request, trace, walks, snapshots, result)


BAD = [
    ("empty-source","structural",(),{}, "validation","at least one source entity",0),
    ("source-before-target","path",("missing",),{}, "validation","absent from the graph",0),
    ("target-before-cardinality","path",("a","b"),{}, "validation","PATH queries require",0),
    ("cardinality-before-direction","structural",("a","b"),{"direction":"bad"},
     "analyzer","exactly one source entity",0),
    ("duplicate-before-budget","impact",("a","a"),{"max_visited_nodes":0},
     "validation","duplicate source entities",0),
    ("impact-budget","impact",("a","b"),{"max_visited_nodes":1,"relation_types":[]},
     "analyzer","max_visited_nodes must be between source count",0),
    ("impact-empty-selector","impact",("a",),{"relation_types":[]},
     "analyzer","requires at least one relation type",0),
    ("walk-rejects-bool","dependency",("a",),{"max_traversal_steps":True},
     "traversal","max_steps must be a positive integer",1),
]


@pytest.mark.parametrize("name,kind,sources,constraints,layer,reason,count", BAD,
                         ids=[row[0] for row in BAD])
def test_public_refusal_stage_and_precedence(name,kind,sources,constraints,layer,reason,count,
                                             record_testsuite_property):
    request = public(name,kind,constraints,sources)
    service = service_module.SemanticGraphAnalysisService(graph())
    error = (old.QUERIES.GraphQueryValidationError if layer == "validation" else
             old.TRAVERSAL.GraphTraversalError if layer == "traversal" else ValueError)
    with observe(service) as (trace,walks,snapshots):
        with pytest.raises(error,match=reason) as failure:
            service.analyze(request)
    assert type(failure.value) is error
    expected = ["guard:before_analysis","validate"]
    if layer != "validation":
        expected += ["counter","analyze:"+kind]
    expected += ["walk"]*count
    assert trace == expected and len(walks) == count
    assert snapshots == ([] if layer == "validation" else [None])
    assert len(service.memory) == 0
    property_value(record_testsuite_property,name,request,trace,walks,snapshots,error=failure.value)


@pytest.mark.parametrize("ownership", [False, True], ids=["sorted-remainder","dynamic-seeds"])
def test_impact_effective_sequence_not_flat_plan(ownership,record_testsuite_property):
    if ownership:
        g = graph("amcd", (("a","m","DEFINES"),("c","m","IMPORTS"),("d","a","CALLS")))
        request = public("dynamic-seeds","impact",
                         {"max_depth":"2","max_visited_nodes":12,"max_traversal_steps":12,
                          "direction":"outgoing"}, ("a",))
        expected = [call("a","both",OWN,1,3,3),
                    call("a","incoming",IMPACT,2,11,11),
                    call("m","incoming",IMPACT,2,10,10)]
        sources=("a",)
    else:
        g = graph()
        request = public("sorted-remainder","impact",
                         {"max_depth":"2","max_visited_nodes":9,"max_traversal_steps":11,
                          "direction":"outgoing"}, ("b","a"))
        expected = [call("a","both",OWN,1,1,1),
                    call("a","incoming",IMPACT,2,5,6),
                    call("b","both",OWN,1,1,1),
                    call("b","incoming",IMPACT,2,4,5)]
        sources=("a","b")
    service = service_module.SemanticGraphAnalysisService(g)
    with observe(service) as (trace,walks,snapshots):
        result = service.analyze(request)
    assert trace == expected_trace("impact",len(expected),True)
    assert [entry["bound"] for entry in walks] == expected
    assert snapshots == [None,None]
    assert result.source_entities == sources and result.query_id == request.query_id
    assert result.parameters["direction"] == "incoming"
    # Aggregate stores the raw max_depth string, child walks use integer 2.
    assert result.parameters["max_depth"] == "2"
    assert result.metadata["cycle_analysis_status"] == "complete"
    assert result.metadata["ownership_seed_count"] == 2
    assert result.metadata["automatic_approval_permitted"] is False
    property_value(record_testsuite_property,request.query_id,request,trace,walks,snapshots,result)


def test_native_impact_interval_is_actual_counter_delta(record_testsuite_property):
    request = public("native-interval","impact",
                     {"max_depth":2,"max_visited_nodes":9,"max_traversal_steps":11}, ("b","a"))
    service = service_module.SemanticGraphAnalysisService(graph(),traversal_backend="networkx",
                                                          verify_backend_parity=True)
    with observe(service) as (trace,walks,snapshots):
        result = service.analyze(request)
    assert trace == expected_trace("impact",4,True)
    assert [entry["bound"] for entry in walks] == [
        call("a","both",OWN,1,1,1),call("a","incoming",IMPACT,2,5,6),
        call("b","both",OWN,1,1,1),call("b","incoming",IMPACT,2,4,5)]
    before, after = snapshots
    delta = {key:after[key]-before[key] for key in before}
    facts = result.metadata["backend_analysis_execution"]
    mapping = {"walks_attempted":"queries_attempted","walks_succeeded":"queries_succeeded",
               "walks_failed":"queries_failed","parity_verified_walks":"parity_verified_queries",
               "parity_failures":"parity_failures","native_adjacency_lookups":"native_adjacency_lookups",
               "native_edge_occurrences_read":"native_edge_occurrences_read"}
    assert {k:facts[k] for k in mapping} == {k:delta[v] for k,v in mapping.items()}
    assert facts["walks_attempted"] == facts["walks_succeeded"] == facts["parity_verified_walks"] == 4
    assert facts["walks_failed"] == facts["parity_failures"] == 0
    assert facts["native_adjacency_lookups"] > 0 and facts["native_edge_occurrences_read"] > 0
    assert facts["canonical_cycle_scan"]["computation_backend"] == "python_canonical"
    assert facts["canonical_cycle_scan"]["status"] == result.metadata["cycle_analysis_status"]
    assert facts["canonical_cycle_scan"]["edge_count"] == result.metadata["cycle_scan_edge_count"]
    assert ((detached := service.memory.get(result.analysis_id)) is not result and detached == result)
    property_value(record_testsuite_property,"native-interval",request,trace,walks,snapshots,result)


def test_native_failed_walk_counter_not_published(record_testsuite_property):
    request = public("native-failure","dependency",{"max_traversal_steps":True})
    service = service_module.SemanticGraphAnalysisService(graph(),traversal_backend="networkx",
                                                          verify_backend_parity=True)
    with observe(service) as (trace,walks,snapshots):
        with pytest.raises(old.TRAVERSAL.GraphTraversalError,match="max_steps must be a positive integer") as failure:
            service.analyze(request)
    assert trace == ["guard:before_analysis","validate","counter","analyze:dependency","walk"]
    assert len(walks) == len(snapshots) == 1 and len(service.memory) == 0
    after = service.engine.traversal_engine.native_execution_counter_snapshot()
    before = snapshots[0]
    assert after["queries_attempted"]-before["queries_attempted"] == 1
    assert after["queries_failed"]-before["queries_failed"] == 1
    assert after["queries_succeeded"]-before["queries_succeeded"] == 0
    # The additional snapshot is a test observation, not an engine publication.
    property_value(record_testsuite_property,"native-failure",request,trace,walks,
                   {"during_execute":snapshots,"test_after_failure":after},error=failure.value)


def test_actual_replay_projection_loses_all_vs_empty_intent(record_testsuite_property):
    replay = importlib.import_module("audit_engine.semantic_audit.evolution.replay")
    request = public("replay-intent","structural",{})
    service = service_module.SemanticGraphAnalysisService(graph())
    with observe(service) as (trace,walks,snapshots):
        result = service.analyze(request)
    reconstructed = replay.graph_query_from_analysis(result)
    assert reconstructed.query_id == request.query_id
    assert reconstructed.constraints["relation_types"] == []
    assert "relation_types" not in request.constraints
    other = service_module.SemanticGraphAnalysisService(graph())
    with observe(other) as (trace2,walks2,snapshots2):
        second = other.analyze(reconstructed)
    assert walks[0]["bound"][2] is None and walks2[0]["bound"][2] == ()
    assert result.parameters == second.parameters and result.analysis_id == second.analysis_id
    assert result.discovered_entities == ("b","d") and second.discovered_entities == ()
    assert result.status.value == "completed" and second.status.value == "no_match"
    # Characterization, not acceptance of lossy replay as desired behavior.
    property_value(record_testsuite_property,"replay-original",request,trace,walks,snapshots,result)
    property_value(record_testsuite_property,"replay-reconstructed",reconstructed,trace2,walks2,snapshots2,second)
