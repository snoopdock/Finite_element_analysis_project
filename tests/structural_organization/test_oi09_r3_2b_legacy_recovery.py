"""Normative legacy binding cases; historical trust anchors are test premises."""
from dataclasses import replace
import json
from unittest.mock import patch

import pytest

import test_oi09_r2b1_legacy_binding as experiment
import test_oi09_r2a_intent_roundtrip as candidate
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.evolution import legacy_intent as legacy
from audit_engine.semantic_audit.evolution import intent_replay as replay

Q, graph, wire, digest = candidate.Q, candidate.measured.graph, candidate.wire, candidate.digest
CTX = SemanticContext()


def make(g,q,original=False,backend="reference"):
    # Actual legacy producer semantics, not the experimental recovery.
    result,_=candidate.run(g,q,candidate.effective(q.to_dict()),traversal_backend=backend)
    raw=wire(result.to_dict())
    request=wire(q.to_dict()) if original else None
    b=wire({"schema":legacy.BINDING_SCHEMA,"producer":experiment.PRODUCER,
            "producer_blobs":experiment.PINS,"result_sha256":digest(raw),
            "snapshot_sha256":digest(wire(g.to_dict())),"context_sha256":digest(wire(CTX.to_dict())),
            "request_sha256":digest(request) if request is not None else None})
    return legacy.LegacyBinding(raw,b,request)


def run(b,before,after,*,anchor=None,policy=None,ctx=CTX,after_ctx=CTX,backend="reference"):
    anchor=digest(b.binding_bytes) if anchor is None else anchor
    if policy is None:
        policy=legacy.LegacyAdmissionPolicy([anchor])
    return legacy.replay_legacy(policy,b,anchor,predecessor_graph=before,
                                predecessor_context=ctx,successor_graph=after,
                                successor_context=after_ctx,backend=backend)


def emit(record,name,out):
    record("oi09_r3_2b_"+name,wire(out.to_dict() if hasattr(out,"to_dict") else out).decode("ascii"))


def test_pinned_scope_matches_measured_historical_tree(record_testsuite_property):
    import test_f2b6_cumulative_extraction_gate as ledger
    _,producer=ledger.oi09_r2a_producer_rows(ledger.tree_rows())
    rows={path:oid for path,mode,oid in producer}
    assert legacy.PRODUCER==experiment.PRODUCER and dict(legacy.PRODUCER_BLOBS)==experiment.PINS
    assert all(rows[p]==oid for p,oid in legacy.PRODUCER_BLOBS.items())
    emit(record_testsuite_property,"producer_scope",{"producer":legacy.PRODUCER,"blobs":dict(legacy.PRODUCER_BLOBS)})


@pytest.mark.parametrize("name,kind,c,hits",experiment.RECOVERABLE,ids=[r[0] for r in experiment.RECOVERABLE])
def test_effective_recovery(name,kind,c,hits,record_testsuite_property):
    g=graph()
    q=Q(name,kind,["a"],c)
    b=make(g,q)
    out=run(b,g,g)
    assert out.status is legacy.Status.REPLAYED and out.succeeded and out.recovery_mode=="effective_only"
    assert out.capture.result_bytes==v2.capture_analysis(g,q).result_bytes
    assert tuple(json.loads(out.capture.result_bytes)["discovered_entities"])==hits
    assert out.historical_result_sha256==digest(b.result_bytes)
    assert out.binding_sha256==digest(b.binding_bytes) and out.legacy_analysis_id==json.loads(b.result_bytes)["analysis_id"]
    assert out.to_dict()["successor_receipt_sha256"]==out.capture.receipt_sha256
    assert not out.to_dict()["publication_authorized"] and not out.to_dict()["producer_authenticated"]
    emit(record_testsuite_property,name,out)


@pytest.mark.parametrize("kind",["structural","path"])
@pytest.mark.parametrize("positive",[False,True],ids=["edgeless","positive"])
def test_ambiguous_refusal_precedes_absence(kind,positive,record_testsuite_property):
    g=graph("ab",[("a","b","CALLS")] if positive else [])
    q=Q("ambiguous",kind,["a"],{"target_entity":"b"} if kind=="path" else {})
    b=make(g,q)
    assert json.loads(b.result_bytes)["status"]==("completed" if positive else "no_match")
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        out=run(b,g,graph("b",[]))
        assert spy.call_count==0
    assert out.status is legacy.Status.AMBIGUOUS_INTENT and not out.succeeded
    assert out.reason=="ambiguous_intent" and out.capture is None and out.recovery_mode is None
    emit(record_testsuite_property,"ambiguous_"+kind+str(positive),out)


@pytest.mark.parametrize("kind",["structural","path"])
@pytest.mark.parametrize("none",[False,True],ids=["all","none"])
def test_bound_original(kind,none,record_testsuite_property):
    before,after=graph("ab",[]),graph("ab",[("a","b","CALLS")])
    c={"target_entity":"b"} if kind=="path" else {}
    if none:
        c["relation_types"]=[]
    q=Q("same",kind,["a"],c)
    b=make(before,q,True)
    out=run(b,before,after)
    assert out.succeeded and out.status is legacy.Status.REPLAYED and out.recovery_mode=="bound_original"
    assert json.loads(out.capture.result_bytes)["discovered_entities"]==([] if none else ["b"])
    assert out.capture.result_bytes==v2.capture_analysis(after,q).result_bytes
    assert out.historical_result_sha256==digest(b.result_bytes)
    assert out.to_dict()["binding_sha256"]!=out.capture.receipt_sha256
    emit(record_testsuite_property,"bound_"+kind+str(none),out)


def test_swapped_byte_equal_artifact_anchors(record_testsuite_property):
    g=graph("ab",[])
    a=make(g,Q("same","path",["a"],{"target_entity":"b"}),True)
    b=make(g,Q("same","path",["a"],{"target_entity":"b","relation_types":[]}),True)
    assert a.result_bytes==b.result_bytes and a.binding_bytes!=b.binding_bytes
    policy=legacy.LegacyAdmissionPolicy([digest(a.binding_bytes),digest(b.binding_bytes)])
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        first=run(b,g,g,anchor=digest(a.binding_bytes),policy=policy)
        second=run(replace(a,original_request_bytes=b.original_request_bytes),g,g,policy=policy)
        assert spy.call_count==0
    assert first.reason=="binding_digest" and second.reason=="request_binding"
    assert first.status is second.status is legacy.Status.INVALID_PROVENANCE
    emit(record_testsuite_property,"swapped",{"first":first.to_dict(),"second":second.to_dict()})


def binding_edit(b,**changes):
    return replace(b,binding_bytes=wire({**json.loads(b.binding_bytes),**changes}))


def result_edit(b,**changes):
    b=replace(b,result_bytes=wire({**json.loads(b.result_bytes),**changes}))
    return binding_edit(b,result_sha256=digest(b.result_bytes))


@pytest.mark.parametrize("fault,status,reason",[
    ("unapproved","invalid_provenance","unapproved_binding"),
    ("digest","invalid_provenance","binding_digest"),
    ("producer","unsupported","producer_scope"),
    ("producer_blob","unsupported","producer_scope"),
    ("schema","invalid_provenance","binding_schema"),
    ("result","invalid_provenance","result_binding"),
    ("snapshot","invalid_provenance","snapshot_binding"),
    ("context","invalid_provenance","context_binding"),
    ("request","invalid_provenance","request_binding"),
    ("request_source","invalid_provenance","request_result_scope"),
    ("request_selector","invalid_provenance","request_result_parameters"),
    ("legacy_alias","invalid_provenance","legacy_alias"),
    ("depth","invalid_provenance","legacy_depth_domain"),
    ("result_snapshot","invalid_provenance","result_snapshot"),
    ("result_context","invalid_provenance","result_context"),
    ("operation","unsupported","unsupported_operation"),
    ("backend","unsupported","historical_backend_scope"),
    ("wire","invalid_provenance","wire_noncanonical"),
])
def test_legacy_refusals(fault,status,reason,record_testsuite_property):
    g=graph()
    q=Q("q","path",["a"],{"target_entity":"c","relation_types":["IMPORTS","DEPENDS_ON"]})
    b=make(g,q,True,backend="networkx" if fault=="backend" else "reference")
    anchor=None
    policy=None
    ctx=CTX
    if fault=="unapproved":
        policy=legacy.LegacyAdmissionPolicy([])
    elif fault=="digest":
        anchor=digest(b.binding_bytes)
        b=binding_edit(b,producer="different")
    elif fault=="producer":
        b=binding_edit(b,producer="unknown")
    elif fault=="producer_blob":
        b=binding_edit(b,producer_blobs={})
    elif fault=="schema":
        b=binding_edit(b,schema="unknown")
    elif fault=="result":
        b=replace(b,result_bytes=b.result_bytes+b" ")
    elif fault=="snapshot":
        g=graph("abcd",[])
    elif fault=="context":
        ctx=SemanticContext(relationship_vocabulary_version="other/v1")
    elif fault=="request":
        b=replace(b,original_request_bytes=None)
    elif fault in ("request_source","request_selector"):
        raw=wire(Q("q","path",["b"] if fault=="request_source" else ["a"],
                  {"target_entity":"c","relation_types":["IMPORTS"] if fault=="request_selector"
                   else ["IMPORTS","DEPENDS_ON"]}).to_dict())
        b=binding_edit(replace(b,original_request_bytes=raw),request_sha256=digest(raw))
    elif fault=="legacy_alias":
        b=result_edit(b,analysis_id="analysis:wrong")
    elif fault=="depth":
        p=json.loads(b.result_bytes)["parameters"]
        b=result_edit(b,parameters={**p,"max_depth":True})
    elif fault=="result_snapshot":
        b=result_edit(b,graph_fingerprint="graph:wrong")
    elif fault=="result_context":
        b=result_edit(b,semantic_context={})
    elif fault=="operation":
        b=result_edit(b,analysis_type="impact")
    elif fault=="wire":
        b=replace(b,binding_bytes=b.binding_bytes+b" ")
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        out=run(b,g,graph("b",[]),anchor=anchor,policy=policy,ctx=ctx)
        assert spy.call_count==0
    assert out.status.value==status and out.reason==reason and not out.succeeded and out.capture is None
    emit(record_testsuite_property,"refusal_"+fault,out)


@pytest.mark.parametrize("nodes,expected",[("b","source_absent"),("a","target_absent"),("ab","replayed")])
def test_legacy_admitted_absence(nodes,expected,record_testsuite_property):
    g=graph("ab",[("a","b","IMPORTS")])
    b=make(g,Q("q","path",["a"],{"target_entity":"b","relation_types":["IMPORTS"]}))
    with patch.object(v2,"capture_analysis",wraps=v2.capture_analysis) as spy:
        out=run(b,g,graph(nodes,[]))
        assert spy.call_count==int(expected=="replayed")
    assert out.status.value==expected and out.succeeded
    assert out.recovery_mode=="effective_only"
    if expected=="replayed":
        assert json.loads(out.capture.result_bytes)["status"]=="no_match"
    else:
        assert out.capture is None
    emit(record_testsuite_property,"absence_"+expected,out)


@pytest.mark.parametrize("predecessor_incomplete",[False,True])
def test_legacy_incomplete(predecessor_incomplete,record_testsuite_property):
    chain=graph("abc",[("a","b","IMPORTS"),("b","c","IMPORTS")])
    direct=graph("abc",[("a","c","IMPORTS")])
    before=chain if predecessor_incomplete else direct
    after=graph("bc",[]) if predecessor_incomplete else chain
    b=make(before,Q("q","path",["a"],{"target_entity":"c","max_traversal_steps":1}),True)
    out=run(b,before,after)
    assert out.status is legacy.Status.INCOMPLETE and not out.succeeded
    assert out.reason==("predecessor_incomplete" if predecessor_incomplete else "successor_incomplete")
    assert (out.capture is None)==predecessor_incomplete
    emit(record_testsuite_property,"incomplete_"+str(predecessor_incomplete),out)


def test_legacy_successor_native_context(record_testsuite_property):
    g=graph()
    q=Q("q","dependency",["a"],{"max_depth":"unbounded"})
    b=make(g,q)
    out=run(b,g,g,after_ctx=SemanticContext(relationship_vocabulary_version="fixture/v2"),backend="networkx")
    assert out.status is legacy.Status.REPLAYED and out.succeeded
    r=json.loads(out.capture.receipt_bytes)
    assert r["backend"]=="networkx" and r["backend_parity_status"]=="verified_against_reference_per_query"
    assert r["intent_sha256"]==out.effective_intent_sha256
    assert json.loads(out.capture.result_bytes)["discovered_entities"]==["b","c"]
    emit(record_testsuite_property,"native_context",out)


def test_legacy_execution_failure(record_testsuite_property):
    g=graph()
    b=make(g,Q("q","dependency",["a"]))
    with patch.object(v2,"capture_analysis",side_effect=RuntimeError("injected")) as spy:
        out=run(b,g,g)
        assert spy.call_count==1
    assert out.status is legacy.Status.EXECUTION_FAILED and not out.succeeded and out.capture is None
    assert out.recovery_mode=="effective_only" and out.reason=="RuntimeError:injected"
    emit(record_testsuite_property,"execution_failed",out)
