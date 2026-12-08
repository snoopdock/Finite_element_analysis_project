"""Normative R3.2a tests; external allowlist is a fixture premise."""
from dataclasses import replace
import json
from unittest.mock import patch

import pytest

import test_oi09_r2a_intent_roundtrip as candidate
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.evolution import intent_replay as replay

Q, graph, wire, digest = candidate.Q, candidate.measured.graph, candidate.wire, candidate.digest
CTX = SemanticContext()


def capture(g, q, **kwargs):
    return v2.capture_analysis(g,q,**kwargs)


def admit(g, cap, ctx=CTX, catalog=None):
    anchor=cap.receipt_sha256
    if catalog is None:
        catalog=replay.CaptureCatalog([anchor])
    raw=replay.encode_bundle(cap)
    assert replay.read_bundle(raw,expected_receipt_sha256=anchor,
                              predecessor_graph=g,predecessor_context=ctx)==cap
    assert catalog.admit(raw,expected_receipt_sha256=anchor,
                         predecessor_graph=g,predecessor_context=ctx)==anchor
    return catalog,anchor


def run(cat, anchor, before, after, before_ctx=CTX, after_ctx=CTX, **kwargs):
    return replay.replay_capture(cat,anchor,predecessor_graph=before,predecessor_context=before_ctx,
                                 successor_graph=after,successor_context=after_ctx,**kwargs)


def emit(record,name,value):
    record("oi09_r3_2a_"+name,wire(value).decode("ascii"))


@pytest.mark.parametrize("kind",["structural","path"])
@pytest.mark.parametrize("none",[False,True],ids=["all","none"])
def test_lossless_replay(kind,none,record_testsuite_property):
    before,after=graph("ab",[]),graph("ab",[("a","b","CALLS")])
    c={"target_entity":"b"} if kind=="path" else {}
    if none:
        c["relation_types"]=[]
    q=Q("same",kind,["a"],c)
    old=capture(before,q)
    cat,key=admit(before,old)
    out=run(cat,key,before,after)
    assert out.status is replay.CaptureReplayStatus.REPLAYED and out.succeeded
    assert out.capture.result_bytes==capture(after,q).result_bytes
    assert json.loads(out.capture.result_bytes)["discovered_entities"]==([] if none else ["b"])
    assert len(cat)==1 and cat.get(out.capture.receipt_sha256) is None
    assert cat.get(key)==old and not out.to_dict()["publication_authorized"]
    emit(record_testsuite_property,kind+str(none),out.to_dict())


@pytest.mark.parametrize("kind,length",[("dependency",2),("path",11)])
def test_unbounded_replay(kind,length,record_testsuite_property):
    nodes=tuple("n%02d"%i for i in range(length+1))
    edges=[(nodes[i],nodes[i+1],"DEPENDS_ON") for i in range(length)]
    before,after=graph(nodes,edges[:-1]),graph(nodes,edges)
    c={"max_depth":"unbounded"}
    if kind=="path":
        c["target_entity"]=nodes[-1]
    q=Q("long",kind,[nodes[0]],c)
    old=capture(before,q)
    cat,key=admit(before,old)
    out=run(cat,key,before,after)
    assert out.succeeded and out.status is replay.CaptureReplayStatus.REPLAYED
    assert json.loads(out.capture.result_bytes)["discovered_entities"]==list(nodes[1:] if kind=="dependency" else nodes[-1:])
    assert out.capture.result_bytes==capture(after,q).result_bytes
    emit(record_testsuite_property,"unbounded_"+kind,out.to_dict())


@pytest.mark.parametrize("nodes,expected",[("b","source_absent"),("a","target_absent"),("ab","replayed")])
def test_actual_absence_and_no_match(nodes,expected,record_testsuite_property):
    before=graph("ab",[("a","b","IMPORTS")])
    q=Q("path","path",["a"],{"target_entity":"b"})
    cat,key=admit(before,capture(before,q))
    after=graph(nodes,[])
    with patch.object(v2,"capture_analysis",wraps=v2.capture_analysis) as spy:
        out=run(cat,key,before,after)
        assert spy.call_count==int(expected=="replayed")
    assert out.succeeded and out.status.value==expected
    if expected=="replayed":
        assert json.loads(out.capture.result_bytes)["status"]=="no_match"
    else:
        assert out.capture is None
    emit(record_testsuite_property,expected,out.to_dict())


def test_incomplete_successor(record_testsuite_property):
    before,after=graph("abc",[("a","c","IMPORTS")]),graph("abc",[("a","b","IMPORTS"),("b","c","IMPORTS")])
    q=Q("cap","path",["a"],{"target_entity":"c","max_traversal_steps":1})
    old=capture(before,q)
    assert json.loads(old.result_bytes)["status"]=="completed"
    cat,key=admit(before,old)
    out=run(cat,key,before,after)
    assert out.status is replay.CaptureReplayStatus.INCOMPLETE and not out.succeeded
    assert out.reason=="successor_incomplete" and out.capture is not None
    assert json.loads(out.capture.result_bytes)["status"]=="incomplete"
    assert cat.get(out.capture.receipt_sha256) is None
    emit(record_testsuite_property,"incomplete_successor",out.to_dict())


def test_incomplete_predecessor_precedes_absence(record_testsuite_property):
    before=graph("abc",[("a","b","IMPORTS"),("b","c","IMPORTS")])
    q=Q("cap","path",["a"],{"target_entity":"c","max_traversal_steps":1})
    cap=capture(before,q)
    assert json.loads(cap.result_bytes)["status"]=="incomplete"
    cat,key=admit(before,cap)
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        out=run(cat,key,before,graph("bc",[]))
        assert spy.call_count==0
    assert out.status is replay.CaptureReplayStatus.INCOMPLETE and not out.succeeded and out.capture is None
    emit(record_testsuite_property,"incomplete_predecessor",out.to_dict())


def test_explicit_context_and_backend(record_testsuite_property):
    g=graph()
    q=Q("ctx","path",["a"],{"target_entity":"c"})
    old=capture(g,q)
    cat,key=admit(g,old)
    ctx=SemanticContext(relationship_vocabulary_version="fixture/v2")
    out=run(cat,key,g,g,after_ctx=ctx,backend="networkx")
    assert out.status is replay.CaptureReplayStatus.REPLAYED
    r=json.loads(out.capture.receipt_bytes)
    prior=json.loads(old.receipt_bytes)
    assert r["instance_sha256"]!=prior["instance_sha256"] and r["intent_sha256"]==prior["intent_sha256"]
    assert r["backend"]=="networkx" and r["backend_parity_status"]=="verified_against_reference_per_query"
    emit(record_testsuite_property,"context_backend",out.to_dict())


def test_catalog_preserves_attempts_and_ambiguous_alias(record_testsuite_property):
    g=graph("ab",[])
    q=Q("same","structural",["a"])
    a,b,c=capture(g,q),capture(g,q),capture(g,Q("same","structural",["a"],{"relation_types":[]}))
    assert a.result_bytes==b.result_bytes==c.result_bytes
    approved=[x.receipt_sha256 for x in (a,b,c)]
    cat=replay.CaptureCatalog(approved)
    approved.clear()
    for x in (a,b,c,a):
        admit(g,x,catalog=cat)
    alias=json.loads(a.result_bytes)["analysis_id"]
    assert len(cat)==3 and cat.receipts_for_legacy_alias(alias)==tuple(sorted(x.receipt_sha256 for x in (a,b,c)))
    assert cat.get(alias) is None
    emit(record_testsuite_property,"catalog_alias",{"count":len(cat),"receipts":cat.receipts_for_legacy_alias(alias)})


def changed_receipt(cap, **changes):
    return replace(cap,receipt_bytes=wire({**json.loads(cap.receipt_bytes),**changes}))


def test_attempt_collision_is_atomic(record_testsuite_property):
    g=graph()
    a,b=capture(g,Q("a","structural",["a"])),capture(g,Q("b","structural",["b"]))
    b=changed_receipt(b,attempt_id=json.loads(a.receipt_bytes)["attempt_id"])
    cat=replay.CaptureCatalog([a.receipt_sha256,b.receipt_sha256])
    admit(g,a,catalog=cat)
    with pytest.raises(replay.CaptureAdmissionError,match="^attempt_collision$"):
        admit(g,b,catalog=cat)
    assert len(cat)==1 and cat.get(b.receipt_sha256) is None
    assert not cat.receipts_for_legacy_alias(json.loads(b.result_bytes)["analysis_id"])
    emit(record_testsuite_property,"attempt_collision",{"retained":a.receipt_sha256,"count":len(cat)})


def test_self_hash_not_approval(record_testsuite_property):
    g=graph()
    cap=capture(g,Q("q","structural",["a"]))
    cat=replay.CaptureCatalog([])
    with pytest.raises(replay.CaptureAdmissionError,match="^unapproved_receipt$"):
        admit(g,cap,catalog=cat)
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        out=run(cat,cap.receipt_sha256,g,graph("b",[]))
        assert spy.call_count==0
    assert out.status is replay.CaptureReplayStatus.INVALID_PROVENANCE and not out.succeeded and len(cat)==0
    emit(record_testsuite_property,"unapproved",out.to_dict())


@pytest.mark.parametrize("fault,reason",[
    ("receipt_digest","receipt_digest"),("result_binding","result_binding"),
    ("intent_binding","intent_binding"),("schema","receipt_schema"),
    ("authority","authority_claim"),("instance","instance_identity"),
    ("walk","walk_binding"),("backend","backend_binding"),("alias","legacy_alias"),
    ("status","analysis_status"),("snapshot","snapshot_binding"),("context","context_binding"),
    ("result_scope","result_scope"),("bundle_schema","bundle_schema"),
    ("noncanonical","wire_noncanonical"),("oversize","wire_size"),("native_counts","native_evidence"),
])
def test_reader_refusal(fault,reason,record_testsuite_property):
    g=graph()
    cap=capture(g,Q("q","path",["a"],{"target_entity":"c"}),
                backend="networkx" if fault=="native_counts" else "reference")
    anchor=cap.receipt_sha256
    ctx=CTX
    if fault=="receipt_digest":
        cap=changed_receipt(cap,python="other")
    elif fault=="result_binding":
        value=json.loads(cap.result_bytes); value["algorithm"]="other"
        cap=replace(cap,result_bytes=wire(value))
    elif fault=="intent_binding":
        cap=replace(cap,intent_bytes=v2.seal_intent(Q("other","structural",["a"])))
    elif fault=="schema":
        cap=changed_receipt(cap,schema="semantic_analysis_capture/v1")
    elif fault=="authority":
        cap=changed_receipt(cap,publication_authorized=True)
    elif fault=="instance":
        cap=changed_receipt(cap,instance_sha256="0"*64)
    elif fault=="walk":
        cap=changed_receipt(cap,observed_walk={})
    elif fault=="backend":
        cap=changed_receipt(cap,computation_backend="reference")
    elif fault=="alias":
        cap=changed_receipt(cap,legacy_analysis_id="analysis:other")
    elif fault=="status":
        cap=changed_receipt(cap,analysis_status="no_match")
    elif fault=="snapshot":
        g=graph("abcd",[])
    elif fault=="context":
        ctx=SemanticContext(relationship_vocabulary_version="other/v1")
    elif fault in ("result_scope","native_counts"):
        result=json.loads(cap.result_bytes)
        if fault=="result_scope":
            result["source_entities"]=["b"]
        else:
            result["metadata"]["backend_analysis_execution"]["parity_verified_walks"]=0
        cap=replace(cap,result_bytes=wire(result))
        cap=changed_receipt(cap,result_sha256=digest(cap.result_bytes))
    if fault!="receipt_digest":
        anchor=cap.receipt_sha256
    raw=replay.encode_bundle(cap)
    if fault=="bundle_schema":
        data=json.loads(raw); data["schema"]="semantic_graph_analysis/v1"; raw=wire(data)
    elif fault=="noncanonical":
        raw+=b" "
    elif fault=="oversize":
        raw=b" "*(replay.BUNDLE_LIMIT+1)
    cat=replay.CaptureCatalog([anchor])
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(replay.CaptureAdmissionError,match="^"+reason+"$"):
            cat.admit(raw,expected_receipt_sha256=anchor,predecessor_graph=g,predecessor_context=ctx)
        assert spy.call_count==0 and len(cat)==0
    emit(record_testsuite_property,"refusal_"+fault,{"reason":reason,"catalog_entries":0,"execution_calls":0})


@pytest.mark.parametrize("fault,expected,reason",[
    ("snapshot","invalid_provenance","snapshot_binding"),
    ("context","invalid_provenance","context_binding"),
    ("backend","unsupported","backend_scope"),
    ("successor_context","unsupported","context_scope"),
])
def test_replay_checks_before_absence(fault,expected,reason,record_testsuite_property):
    before=graph()
    cat,key=admit(before,capture(before,Q("q","path",["a"],{"target_entity":"c"})))
    b=graph("abcd",[]) if fault=="snapshot" else before
    c=SemanticContext(relationship_vocabulary_version="other/v1") if fault=="context" else CTX
    after_ctx=SemanticContext(schema_version="other/v1") if fault=="successor_context" else CTX
    with patch.dict("os.environ", {"AE32C_SNAP_WORKER_IMAGE": ""}), \
         patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        out=run(cat,key,b,graph("b",[]),c,after_ctx,backend="snap" if fault=="backend" else "reference")
        assert spy.call_count==0
    assert out.status.value==expected and out.reason==reason and not out.succeeded and out.capture is None
    emit(record_testsuite_property,"precedence_"+fault,out.to_dict())


def test_computation_failure_is_not_absence(record_testsuite_property):
    g=graph()
    cat,key=admit(g,capture(g,Q("q","structural",["a"])))
    with patch.object(v2,"capture_analysis",side_effect=RuntimeError("injected")) as spy:
        out=run(cat,key,g,g)
        assert spy.call_count==1
    assert out.status is replay.CaptureReplayStatus.EXECUTION_FAILED and not out.succeeded
    assert out.capture is None and out.reason=="RuntimeError:injected" and len(cat)==1
    emit(record_testsuite_property,"execution_failed",out.to_dict())
