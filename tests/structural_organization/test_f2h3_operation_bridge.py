"""F2h.3 — pre-execution bridge at existing actual walk call boundary.

Experiment only. No replacement engine, new authority, or legacy migration.
"""
from dataclasses import dataclass
import hashlib
import importlib
import inspect
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

import pytest

import test_f2h2_operation_contract as contract
import test_f2b3_packaging_integrity as packaging

WalkArguments = contract.WalkArguments


class OperationBridge:
    """Translate a supported actual invocation into typed arguments and back.

    The original delegate owns execution. Preserve explicit kwargs and enum
    identity. Legacy-only delegation is an explicit test control, not a
    proposed fallback for a strict admitted operation.
    """
    def __init__(self, traversal, reference_signature, direction_type,
                 *, legacy_only=False):
        self.traversal = traversal
        self.delegate = traversal.walk
        self.signature = reference_signature
        self.direction_type = direction_type
        self.legacy_only = legacy_only
        self.records = []

    def __call__(self, *args, **kwargs):
        bound = self.signature.bind(self.traversal, *args, **kwargs)
        bound.apply_defaults()
        v = bound.arguments
        assert len(args) == 1 and type(v["direction"]) is self.direction_type
        values = [v["start_node"], v["direction"].value, v["relation_types"],
                  v["max_depth"], v["max_visited_nodes"], v["max_steps"]]
        record = {"ordinal": len(self.records), "supplied_keywords": list(kwargs),
                  "bound": values, "typed": None, "disposition": "attempted"}
        self.records.append(record)
        try:
            op = WalkArguments.from_observation(values)
        except ValueError as exc:
            record["typed_refusal"] = str(exc)
            if not self.legacy_only:
                record["disposition"] = "typed_refusal"
                raise
            # Deliberately measure unchanged legacy semantics on excluded
            # values (e.g. invalid bool). This route is not typed admission.
            record["route"] = "legacy_only_control"
            invoke_args, invoke_kwargs = args, kwargs
        else:
            record["typed"] = op.__dict__.copy()
            record["route"] = "typed_roundtrip"
            all_kwargs = {
                "direction": self.direction_type(op.direction),
                "relation_types": None if op.selector == "ALL" else op.ordered_relations,
                "max_depth": op.depth, "max_visited_nodes": op.visited,
                "max_steps": op.steps,
            }
            invoke_args = (op.source,)
            invoke_kwargs = {key: all_kwargs[key] for key in kwargs}
            assert invoke_args == args and invoke_kwargs == kwargs
            assert invoke_kwargs.get("direction", v["direction"]) is v["direction"]
            assert list(invoke_kwargs) == list(kwargs)
        try:
            result = self.delegate(*invoke_args, **invoke_kwargs)
        except Exception as exc:
            record["disposition"] = "failed"
            record["error"] = {"class": type(exc).__name__, "message": str(exc)}
            raise
        record["disposition"] = "returned"
        record["outcome"] = {"discovered": list(result.visited_nodes),
                             "examined_edges": result.examined_edges,
                             "truncated": result.truncated, "stop_reason": result.stop_reason}
        return result


def modules():
    prefix = "audit_engine.semantic_audit.graph."
    return tuple(importlib.import_module(n) for n in (
        "graph_engine.model.semantic_graph", prefix+"queries",
        prefix+"service", prefix+"analysis.traversal",
        prefix+"analysis.serialization"))


def fixture(adaptive=False):
    model, _, _, _, _ = modules()
    nodes = "amcd" if adaptive else "abcd"
    rows = (("a","m","DEFINES"),("c","m","IMPORTS"),("d","a","CALLS")) if adaptive else (
        ("a","b","IMPORTS"),("a","d","CALLS"),("b","c","DEPENDS_ON"))
    return model.SemanticGraph(
        nodes=[model.SemanticNode(n,"T") for n in nodes],
        edges=[model.SemanticEdge(a,b,r) for a,b,r in rows])


def paired(name, kind, constraints, directory, backend="reference"):
    _, queries, service, traversal, writer = modules()
    g = fixture(kind == "impact")
    q = queries.GraphQuery(" " + name + " ",kind,[" a ",""],constraints)
    original = json.dumps(q.to_dict(),sort_keys=True)
    baseline = service.SemanticGraphAnalysisService(g,traversal_backend=backend)
    selected = service.SemanticGraphAnalysisService(g,traversal_backend=backend)
    a = baseline.analyze(q)
    tr = selected.engine.traversal_engine
    route = selected.engine._analyzers[q.query_type]
    bridge = OperationBridge(tr,inspect.signature(traversal.GraphTraversalEngine.walk),
                             traversal.TraversalDirection)
    with patch.object(tr,"walk",side_effect=bridge), \
         patch.object(route,"analyze",wraps=route.analyze) as spy:
        b = selected.analyze(q)
        assert spy.call_count == 1
    assert selected.engine._analyzers[q.query_type] is route
    assert route.traversal is tr and route.graph is selected.engine.graph
    assert type(a) is type(b) and a.to_dict() == b.to_dict()
    assert a.query_id == b.query_id == name and b.source_entities == ("a",)
    assert ((detached := selected.memory.get(b.analysis_id)) is not b and detached == b)
    assert json.dumps(q.to_dict(),sort_keys=True) == original
    assert bridge.records and all(r["route"]=="typed_roundtrip" and r["disposition"]=="returned"
                                  for r in bridge.records)
    serializer = writer.AnalysisArtifactSerializer
    first = serializer.write_bundle([a],directory/"baseline.json").read_bytes()
    second = serializer.write_bundle([b],directory/"bridged.json").read_bytes()
    assert first == second
    decoded = json.loads(second)
    assert decoded["result_count"] == 1
    assert decoded["results"][0] == json.loads(json.dumps(b.to_dict()))
    if backend != "reference":
        counts = b.metadata["backend_analysis_execution"]
        assert counts["walks_attempted"] == counts["walks_succeeded"] == counts["parity_verified_walks"] == len(bridge.records)
        assert counts["walks_failed"] == counts["parity_failures"] == 0
        assert counts["native_adjacency_lookups"] > 0 and counts["native_edge_occurrences_read"] > 0
    return {"query_id":b.query_id,"analysis_id":b.analysis_id,"status":b.status.value,
            "discovered":list(b.discovered_entities),"records":bridge.records,
            "wire_sha256":hashlib.sha256(second).hexdigest(),
            "execution":b.metadata.get("backend_analysis_execution")}


CASES = [
    ("struct-all","structural",{},["b","d"],"completed",1),
    ("struct-empty","structural",{"relation_types":[]},[],"no_match",1),
    ("struct-fixed","structural",{"max_depth":99,"max_traversal_steps":False,
                                  "relation_types":" IMPORTS "},["b"],"completed",1),
    ("dep-order","dependency",{"relation_types":["CALLS","IMPORTS"]},["b","d"],"completed",1),
    ("dep-unbounded","dependency",{"max_depth":"unbounded"},["b","c"],"completed",1),
    ("path-found","path",{"target_entity":"b","max_traversal_steps":1},["b"],"completed",1),
    ("path-unknown","path",{"target_entity":"c","max_traversal_steps":1},[],"incomplete",1),
    ("impact-adaptive","impact",{"max_depth":"2","max_visited_nodes":12,
                                 "max_traversal_steps":12},["c","d"],"completed",3),
]


@pytest.mark.parametrize("name,kind,constraints,discovered,status,count",CASES,
                         ids=[row[0] for row in CASES])
def test_actual_consumer_roundtrip(name,kind,constraints,discovered,status,count,tmp_path,
                                   record_testsuite_property):
    report = paired(name,kind,constraints,tmp_path)
    assert sorted(report["discovered"]) == sorted(discovered)
    assert report["status"] == status and len(report["records"]) == count
    if kind == "structural":
        assert report["records"][0]["supplied_keywords"] == ["direction","relation_types","max_depth"]
        assert report["records"][0]["typed"]["depth"] == 1
    if name in ("struct-all","struct-empty"):
        assert report["records"][0]["typed"]["selector"] == ("ALL" if name=="struct-all" else "SET")
    if kind == "impact":
        assert [(r["typed"]["source"],r["typed"]["direction"],r["typed"]["visited"],r["typed"]["steps"])
                for r in report["records"]] == [("a","both",3,3),("a","incoming",11,11),("m","incoming",10,10)]
    record_testsuite_property("f2h3_bridge_"+name,json.dumps(report,sort_keys=True))


@pytest.mark.parametrize("backend",["networkx","scipy"])
def test_real_native_adaptive_sequence(backend,tmp_path,record_testsuite_property):
    report = paired("native-"+backend,"impact",{"max_depth":"2","max_visited_nodes":12,
                                                "max_traversal_steps":12},tmp_path,backend)
    assert sorted(report["discovered"]) == ["c","d"]
    assert len(report["records"]) == 3
    assert report["execution"]["canonical_cycle_scan"]["computation_backend"] == "python_canonical"
    record_testsuite_property("f2h3_bridge_"+backend,json.dumps(report,sort_keys=True))


def test_prevalidation_refusal_never_calls_bridge():
    _,queries,service,traversal,_=modules()
    selected=service.SemanticGraphAnalysisService(fixture())
    tr=selected.engine.traversal_engine
    bridge=OperationBridge(tr,inspect.signature(traversal.GraphTraversalEngine.walk),
                           traversal.TraversalDirection)
    q=queries.GraphQuery("missing","path",["absent"],{})
    with patch.object(tr,"walk",side_effect=bridge):
        with pytest.raises(queries.GraphQueryValidationError,match="absent from the graph"):
            selected.analyze(q)
    assert bridge.records == [] and len(selected.memory)==0


def test_native_invalid_attempt_strict_bridge_changes_precedence(record_testsuite_property):
    _,queries,service,traversal,_=modules()
    q=queries.GraphQuery("invalid","dependency",["a"],{"max_traversal_steps":True})
    reports={}
    for mode in ("baseline","strict","legacy_only"):
        selected=service.SemanticGraphAnalysisService(fixture(),traversal_backend="networkx")
        tr=selected.engine.traversal_engine
        before=tr.native_execution_counter_snapshot()
        bridge=OperationBridge(tr,inspect.signature(traversal.GraphTraversalEngine.walk),
                               traversal.TraversalDirection,legacy_only=mode=="legacy_only")
        if mode=="baseline":
            with pytest.raises(traversal.GraphTraversalError,match="max_steps must be a positive integer") as failure:
                selected.analyze(q)
        else:
            with patch.object(tr,"walk",side_effect=bridge):
                error=ValueError if mode=="strict" else traversal.GraphTraversalError
                reason="^steps$" if mode=="strict" else "max_steps must be a positive integer"
                with pytest.raises(error,match=reason) as failure:
                    selected.analyze(q)
        after=tr.native_execution_counter_snapshot()
        assert len(selected.memory)==0
        reports[mode]={"class":type(failure.value).__name__,"message":str(failure.value),
                       "delta":{k:after[k]-before[k] for k in before},"records":bridge.records}
    assert reports["baseline"]["delta"] == reports["legacy_only"]["delta"]
    assert reports["baseline"]["class"] == reports["legacy_only"]["class"] == "GraphTraversalError"
    assert reports["baseline"]["message"] == reports["legacy_only"]["message"]
    assert reports["baseline"]["delta"]["queries_failed"] == reports["baseline"]["delta"]["queries_attempted"] == 1
    assert reports["legacy_only"]["records"][0]["typed"] is None
    assert reports["legacy_only"]["records"][0]["disposition"] == "failed"
    assert reports["strict"]["class"] == "ValueError"
    assert all(v==0 for v in reports["strict"]["delta"].values())
    assert reports["strict"]["records"][0]["disposition"] == "typed_refusal"
    record_testsuite_property("f2h3_invalid_attempt",json.dumps(reports,sort_keys=True))


def test_persistent_instance_with_two_real_calls():
    _,queries,service,traversal,_=modules()
    selected=service.SemanticGraphAnalysisService(fixture())
    tr=selected.engine.traversal_engine
    route=selected.engine._analyzers[queries.QueryType.STRUCTURAL]
    bridge=OperationBridge(tr,inspect.signature(traversal.GraphTraversalEngine.walk),
                           traversal.TraversalDirection)
    with patch.object(tr,"walk",side_effect=bridge),patch.object(route,"analyze",wraps=route.analyze) as spy:
        for name in ("caller-one","caller-two"):
            r=selected.analyze(queries.GraphQuery(name,"structural",["a"]))
            assert r.query_id==name and r.discovered_entities==("b","d")
            assert ((detached := selected.memory.get(r.analysis_id)) is not r and detached == r)
        assert spy.call_count==2
    assert selected.engine._analyzers[queries.QueryType.STRUCTURAL] is route
    assert len(bridge.records)==len(selected.memory)==2
    assert tr.walk==bridge.delegate


def installed_probe(directory):
    # Same pure functions and bridge class as the source test; no pytest,
    # checkout imports, or test helper packaged into the runtime distribution.
    cases=[("installed-all","structural",{}),
           ("installed-empty","structural",{"relation_types":[]}),
           ("installed-impact","impact",{"max_depth":"2","max_visited_nodes":12,"max_traversal_steps":12})]
    result=[paired(name,kind,params,directory/name) for name,kind,params in cases]
    assert [r["status"] for r in result]==["completed","no_match","completed"]
    return result


def test_cold_installed_reference_bridge_and_legacy_writer(tmp_path,record_testsuite_property):
    # Separate direct-wheel install, no dependency acquisition. Earlier
    # cumulative packaging test still covers both direct and rebuilt wheels.
    f1=packaging.f1
    archive=tmp_path/"source.tar"
    archive.write_bytes(f1.git("archive","--format=tar","HEAD"))
    source=tmp_path/"source"
    f1.unpack_tar(archive,source)
    wheel=f1.build(source,tmp_path/"wheel","build_wheel")
    outside=tmp_path/"outside"
    outside.mkdir()
    environment=tmp_path/"venv"
    f1.command([sys.executable,"-I","-m","venv",environment],outside)
    python=environment/("Scripts/python.exe" if os.name=="nt" else "bin/python")
    f1.command([python,"-I","-m","pip","--isolated","install","--no-index","--no-deps","--no-compile",wheel],outside,timeout=240)
    script=outside/"probe.py"
    header="from dataclasses import dataclass\nimport hashlib, importlib, inspect, json, sys\nfrom pathlib import Path\nfrom unittest.mock import patch\n"
    code=header+"\n\n".join(inspect.getsource(v) for v in (
        WalkArguments,OperationBridge,modules,fixture,paired,installed_probe))
    code+="\nfor m in modules():\n    assert Path(m.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), m.__file__\nprint(json.dumps(installed_probe(Path(sys.argv[1])),sort_keys=True))\n"
    script.write_text(code,encoding="utf-8")
    measured=json.loads(f1.command([python,"-I","-B",script,outside/"results"],outside).decode())
    expected=json.loads(json.dumps(installed_probe(tmp_path/"source-results")))
    assert measured==expected
    record_testsuite_property("f2h3_installed_reference_bridge",json.dumps(measured,sort_keys=True))
