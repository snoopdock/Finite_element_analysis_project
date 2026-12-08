"""Normative opt-in production capture, preserving measured R2 characterization."""
import json
from dataclasses import FrozenInstanceError, replace
from unittest.mock import PropertyMock, patch

import pytest

import test_oi09_r2a_intent_roundtrip as candidate
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
from audit_engine.semantic_audit.graph.analysis.structural import StructuralAnalyzer
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from audit_engine.semantic_audit.graph.queries.models import GraphQuery as Q

graph = candidate.measured.graph
wire, digest = candidate.wire, candidate.digest


def read(capture):
    receipt = json.loads(capture.receipt_bytes)
    result = json.loads(capture.result_bytes)
    _, plan = v2.read_intent(capture.intent_bytes, receipt["intent_envelope_sha256"])
    assert receipt["schema"] == v2.ATTEMPT_SCHEMA
    assert receipt["intent_sha256"] == plan.intent_sha256
    assert receipt["result_sha256"] == digest(capture.result_bytes)
    assert capture.receipt_sha256 == digest(capture.receipt_bytes)
    assert receipt["legacy_analysis_id"] == result["analysis_id"]
    assert receipt["context_sha256"] == digest(wire(result["semantic_context"]))
    expected = digest(wire({"schema": v2.INSTANCE_SCHEMA, "intent_sha256": plan.intent_sha256,
                           "snapshot_sha256": receipt["snapshot_sha256"], "context": result["semantic_context"]}))
    assert receipt["instance_sha256"] == expected
    assert receipt["publication_authorized"] is receipt["producer_authenticated"] is False
    actual, parity = {
        "reference": ("python_reference_traversal", "reference_implementation"),
        "networkx": ("networkx", "verified_against_reference_per_query"),
    }[receipt["backend"]]
    assert receipt["computation_backend"] == result["metadata"]["computation_backend"] == actual
    assert receipt["backend_parity_status"] == result["metadata"]["backend_parity_status"] == parity
    return result, receipt, plan


def emit(record, name, value):
    record("oi09_r3_1_" + name, wire(value).decode("ascii"))


@pytest.mark.parametrize("name,kind,c,selector,depth,hits,status", candidate.CASES,
                         ids=[r[0] for r in candidate.CASES])
def test_literal_capture(name, kind, c, selector, depth, hits, status, record_testsuite_property):
    g = graph()
    q = Q(name, kind, ["a"], c)
    cap = v2.capture_analysis(g, q)
    result, r, plan = read(cap)
    assert plan.to_dict() == candidate.effective(q.to_dict())
    assert plan.selector == selector and plan.depth == depth
    assert tuple(result["discovered_entities"]) == hits and result["status"] == status
    legacy, observed = candidate.run(g, q, candidate.effective(q.to_dict()))
    assert result == legacy.to_dict()
    assert r["observed_walk"] == dict(zip(("source","direction","relation_types","max_depth",
                                           "max_visited_nodes","max_steps"), json.loads(wire(observed))))
    assert json.loads(cap.intent_bytes)["request"] == q.to_dict()
    emit(record_testsuite_property, name, r)


@pytest.mark.parametrize("kind,length", [("dependency",2),("path",11)])
def test_unbounded(kind,length,record_testsuite_property):
    nodes = tuple("n%02d" % i for i in range(length+1))
    g = graph(nodes, [(nodes[i],nodes[i+1],"DEPENDS_ON") for i in range(length)])
    c = {"relation_types":["DEPENDS_ON"]}
    if kind == "path":
        c["target_entity"] = nodes[-1]
    a, ar, _ = read(v2.capture_analysis(g,Q("chain",kind,[nodes[0]],{**c,"max_depth":"unbounded"})))
    b, br, _ = read(v2.capture_analysis(g,Q("chain",kind,[nodes[0]],c)))
    assert tuple(a["discovered_entities"]) == (nodes[1:] if kind=="dependency" else (nodes[-1],))
    assert tuple(b["discovered_entities"]) == ((nodes[1],) if kind=="dependency" else ())
    assert ar["instance_sha256"] != br["instance_sha256"]
    emit(record_testsuite_property,"chain_"+kind,{"unbounded":ar,"default":br})


@pytest.mark.parametrize("kind",["structural","path"])
def test_noninjective_legacy(kind,record_testsuite_property):
    before, after = graph("ab",[]), graph("ab",[("a","b","CALLS")])
    c = {"target_entity":"b"} if kind=="path" else {}
    caps = [v2.capture_analysis(before,Q("same",kind,["a"],v)) for v in (c,{**c,"relation_types":[]})]
    assert caps[0].result_bytes == caps[1].result_bytes
    assert read(caps[0])[1]["instance_sha256"] != read(caps[1])[1]["instance_sha256"]
    results=[]
    for cap in caps:
        q, _ = v2.read_intent(cap.intent_bytes,digest(cap.intent_bytes))
        results.append(read(v2.capture_analysis(after,q))[0]["discovered_entities"])
    assert results == [["b"],[]]
    emit(record_testsuite_property,"ambiguous_"+kind,{"legacy_equal":True,"successor_hits":results})


def test_request_and_effective_identity(record_testsuite_property):
    requests=[Q("same","dependency",["a"],c) for c in ({},{"relation_types":None},
              {"relation_types":["IMPORTS","DEPENDS_ON"],"max_depth":1})]
    caps=[v2.capture_analysis(graph(),q) for q in requests]
    receipts=[read(c)[1] for c in caps]
    assert len({c.intent_bytes for c in caps}) == 3
    assert len({r["instance_sha256"] for r in receipts}) == 1
    assert len({r["attempt_id"] for r in receipts}) == 3
    emit(record_testsuite_property,"presence",receipts)


def test_source_context_snapshot_binding(record_testsuite_property):
    g=graph()
    q=Q("same","structural",["a"],{})
    caps=[v2.capture_analysis(g,q),v2.capture_analysis(g,Q("same","structural",["b"],{})),
          v2.capture_analysis(g,q,semantic_context=SemanticContext(relationship_vocabulary_version="fixture/v2")),
          v2.capture_analysis(graph("abcd",[("a","b","IMPORTS")]),q)]
    receipts=[read(c)[1] for c in caps]
    assert receipts[0]["legacy_analysis_id"] == receipts[1]["legacy_analysis_id"]
    assert len({r["instance_sha256"] for r in receipts}) == 4
    emit(record_testsuite_property,"instance_binding",receipts)


def test_immutable_bytes(record_testsuite_property):
    rel=["IMPORTS"]
    q=Q("mutation","structural",["a"],{"relation_types":rel})
    cap=v2.capture_analysis(graph(),q)
    rel.clear()
    restored,p=v2.read_intent(cap.intent_bytes,digest(cap.intent_bytes))
    restored.constraints["relation_types"].clear()
    restored2,p2=v2.read_intent(cap.intent_bytes,digest(cap.intent_bytes))
    assert p==p2 and restored2.constraints["relation_types"]==["IMPORTS"]
    assert read(cap)[0]["discovered_entities"]==["b"]
    with pytest.raises(FrozenInstanceError):
        cap.intent_bytes=b""
    with pytest.raises(FrozenInstanceError):
        p.selector="NONE"
    emit(record_testsuite_property,"immutable",read(cap)[1])


@pytest.mark.parametrize("name,kind,c,reason",candidate.BAD,ids=[r[0] for r in candidate.BAD])
def test_domain_refusal(name,kind,c,reason,record_testsuite_property):
    with patch.object(GraphAnalysisEngine,"execute",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(v2.IntentCaptureError,match="^"+reason+"$"):
            v2.capture_analysis(graph(),Q("bad",kind,["a"],c))
        assert spy.call_count==0
    emit(record_testsuite_property,"refusal_"+name,{"reason":reason,"execution_calls":0})


@pytest.mark.parametrize("mutation,reason",[("digest","digest"),("schema","schema"),
    ("selector","effective_mismatch"),("source","effective_mismatch"),
    ("noncanonical","noncanonical"),("oversize","size_limit")])
def test_wire_refusal(mutation,reason,record_testsuite_property):
    raw=v2.seal_intent(Q("wire","path",["a"],{"target_entity":"b"}))
    value=json.loads(raw)
    anchor=digest(raw)
    if mutation=="digest":
        raw+=b" "
    elif mutation=="schema":
        value["schema"]="unknown"
        raw=wire(value)
    elif mutation=="selector":
        value["effective"]["selector"]="NONE"
        raw=wire(value)
    elif mutation=="source":
        value["effective"]["source_entities"]=["b"]
        raw=wire(value)
    elif mutation=="noncanonical":
        raw+=b" "
    else:
        raw=b" "*(v2.LIMIT+1)
    if mutation!="digest":
        anchor=digest(raw)
    with patch.object(GraphAnalysisEngine,"execute",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(v2.IntentCaptureError,match="^"+reason+"$"):
            v2.read_intent(raw,anchor)
        assert spy.call_count==0
    emit(record_testsuite_property,"wire_"+mutation,{"reason":reason,"execution_calls":0})


def test_attempt_and_correlation_identity(record_testsuite_property):
    caps=[v2.capture_analysis(graph(),Q(n,"structural",["a"],{})) for n in ("q","q","other")]
    receipts=[read(c)[1] for c in caps]
    assert caps[0].result_bytes==caps[1].result_bytes
    assert caps[0].intent_bytes!=caps[2].intent_bytes
    assert len({r["instance_sha256"] for r in receipts})==1
    assert len({r["attempt_id"] for r in receipts})==3
    assert len({c.receipt_sha256 for c in caps})==3
    emit(record_testsuite_property,"attempts",receipts)


def test_networkx_capture_parity(record_testsuite_property):
    q=Q("same","path",["a"],{"target_entity":"c","max_depth":"unbounded"})
    a,ar,_=read(v2.capture_analysis(graph(),q))
    b,br,_=read(v2.capture_analysis(graph(),q,backend="networkx"))
    assert ar["instance_sha256"]==br["instance_sha256"]
    assert ar["attempt_id"]!=br["attempt_id"] and ar["result_sha256"]!=br["result_sha256"]
    assert ar["observed_walk"]==br["observed_walk"]
    assert a["discovered_entities"]==b["discovered_entities"]==["c"]
    assert a["observations"]==b["observations"] and a["evidence"]==b["evidence"]
    assert b["metadata"]["backend_parity_status"]=="verified_against_reference_per_query"
    emit(record_testsuite_property,"networkx",{"reference":ar,"native":br})


def test_mutation_during_capture(record_testsuite_property):
    rel=["IMPORTS"]
    q=Q("mutation","structural",["a"],{"relation_types":rel})
    real=StructuralAnalyzer.analyze
    def mutate(self,query):
        result=real(self,query)
        rel.clear()
        return result
    with patch.object(StructuralAnalyzer,"analyze",mutate):
        with pytest.raises(v2.IntentCaptureError,match="^request_changed$"):
            v2.capture_analysis(graph(),q)
    emit(record_testsuite_property,"concurrent_request_change",{"capture_returned":False})


def test_wrong_walk_is_blocked_before_backend(record_testsuite_property):
    real=StructuralAnalyzer.analyze
    def wrong(self,query):
        return real(self,Q(query.query_id,"structural",query.source_entities,{"relation_types":[]}))
    with patch.object(StructuralAnalyzer,"analyze",wrong), \
         patch.object(GraphTraversalEngine,"walk",side_effect=AssertionError("backend reached")) as spy:
        with pytest.raises(v2.IntentCaptureError,match="^walk_intent_mismatch$"):
            v2.capture_analysis(graph(),Q("same","structural",["a"],{}))
        assert spy.call_count==0
    emit(record_testsuite_property,"wrong_walk",{"backend_calls":0})


def test_wrong_result_scope(record_testsuite_property):
    real=StructuralAnalyzer.analyze
    def wrong(self,query):
        return replace(real(self,query),source_entities=("b",))
    with patch.object(StructuralAnalyzer,"analyze",wrong):
        with pytest.raises(v2.IntentCaptureError,match="^result_scope$"):
            v2.capture_analysis(graph(),Q("same","structural",["a"],{}))
    emit(record_testsuite_property,"wrong_result",{"capture_returned":False})


@pytest.mark.parametrize("kind,c,reason",[
    ("dependency",{"max_depth":1<<63},"depth"),
    ("structural",{"relation_types":["a"*v2.LIMIT]},"size_limit"),
    ("structural",{"relation_types":["a"]*(v2.MAX_RELATIONS+1)},"relation_domain"),
])
def test_explicit_bounds(kind,c,reason,record_testsuite_property):
    with patch.object(GraphAnalysisEngine,"execute",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(v2.IntentCaptureError,match="^"+reason+"$"):
            v2.capture_analysis(graph(),Q("bounds",kind,["a"],c))
        assert spy.call_count==0
    emit(record_testsuite_property,"bounds_"+reason,{"execution_calls":0})


def test_invalid_json_and_backend_scope(record_testsuite_property):
    raw=b'{"schema":'
    with patch.object(GraphAnalysisEngine,"execute",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(v2.IntentCaptureError,match="^invalid_json$"):
            v2.read_intent(raw,digest(raw))
        with patch.dict("os.environ", {"AE32C_SNAP_WORKER_IMAGE": ""}), \
             pytest.raises(v2.IntentCaptureError,match="^backend_scope$"):
            v2.capture_analysis(graph(),Q("q","structural",["a"],{}),backend="snap")
        assert spy.call_count==0
    emit(record_testsuite_property,"invalid_json_backend",{"execution_calls":0})


def test_missing_walk_is_refused(record_testsuite_property):
    original=StructuralAnalyzer.analyze
    def no_walk(self,query):
        # Supply a real historical primitive without reaching the guarded walk.
        return original(StructuralAnalyzer(self.graph),query)
    with patch.object(StructuralAnalyzer,"analyze",no_walk):
        with pytest.raises(v2.IntentCaptureError,match="^walk_count$"):
            v2.capture_analysis(graph(),Q("same","structural",["a"],{}))
    emit(record_testsuite_property,"missing_walk",{"capture_returned":False})


@pytest.mark.parametrize("backend,field,wrong,reason", [
    ("reference", "computation_backend", "reference", "backend_scope"),
    ("networkx", "computation_backend", "python_reference_traversal", "backend_scope"),
    ("reference", "backend_parity_status", "not_checked", "backend_parity"),
    ("networkx", "backend_parity_status", "not_checked", "backend_parity"),
], ids=["selection-key-not-identity", "wrong-native-identity", "wrong-reference-parity", "unverified-native"])
def test_backend_metadata_refusal(backend,field,wrong,reason,record_testsuite_property):
    real=GraphAnalysisEngine.execute
    observed=[]
    def corrupt(self,query):
        result=real(self,query)
        observed.append(result.metadata[field])
        assert observed[-1] != wrong
        return replace(result,metadata={**result.metadata,field:wrong})
    with patch.object(GraphAnalysisEngine,"execute",corrupt):
        with pytest.raises(v2.IntentCaptureError,match="^"+reason+"$"):
            v2.capture_analysis(graph(),Q("scope","structural",["a"],{}),backend=backend)
    assert len(observed)==1
    emit(record_testsuite_property,"backend_refusal_"+backend+"_"+field,
         {"selected":backend,"field":field,"actual_before_corruption":observed[0],
          "corruption":wrong,"reason":reason,"capture_returned":False})


def test_backend_binding_refused_before_execution(record_testsuite_property):
    with patch.object(GraphTraversalEngine,"backend_name",new_callable=PropertyMock,
                      return_value="networkx"), \
         patch.object(GraphAnalysisEngine,"execute",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(v2.IntentCaptureError,match="^backend_binding$"):
            v2.capture_analysis(graph(),Q("scope","structural",["a"],{}))
        assert spy.call_count==0
    emit(record_testsuite_property,"backend_binding_refusal",
         {"selected":"reference","reported":"networkx","execution_calls":0,"reason":"backend_binding"})
