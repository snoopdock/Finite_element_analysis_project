"""Actual execution, immutable byte archive and readback without computation."""
import json
from unittest.mock import patch

import pytest

import test_oi09_r3_2c1_executor_integration as measured
from audit_engine.semantic_audit.evolution import intent_archive as archive, intent_execution as execution
from audit_engine.semantic_audit.evolution import intent_replay as replay
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2

wire,digest=measured.wire,measured.digest


def setup(route="legacy-bound"):
    args,_=measured.setup(route)
    anchor=digest(measured.request(args))
    scope=dict(expected_request_sha256=anchor,before_graph=args["before_graph"],after_graph=args["after_graph"],
               before_context=args["evolution"].before_snapshot.semantic_context,
               after_context=args["evolution"].after_snapshot.semantic_context)
    raw=archive.execute_archive(**args,expected_request_sha256=anchor)
    return raw,scope,args


def emit(record,name,value):
    record("oi09_r3_2c2_"+name,wire(value).decode("ascii"))


@pytest.mark.parametrize("route",["legacy-bound","capture","legacy-ambiguous","legacy-unapproved","legacy-corrupt","capture-unknown"])
def test_real_archive_roundtrip(route,tmp_path,record_testsuite_property):
    raw,scope,args=setup(route)
    key=digest(raw); value=json.loads(raw)
    with patch.object(execution,"execute_chain",side_effect=AssertionError("unexpected execution")) as execute, \
         patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected capture")) as compute, \
         patch.object(args["verification_service"],"verify",side_effect=AssertionError("unexpected verification")) as verify:
        path=archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        assert path==archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        out=archive.load_archive(tmp_path,expected_archive_sha256=key,**scope)
        assert execute.call_count==compute.call_count==verify.call_count==0
    assert path.read_bytes()==raw and list(tmp_path.iterdir())==[path]
    assert out.request_bytes==wire(value["request"]) and out.evidence_bytes==wire(value["evidence"])
    assert out.succeeded==(route in ("legacy-bound","capture"))
    assert (out.successor_capture is not None)==out.succeeded
    if route=="legacy-corrupt":
        assert bytes.fromhex(value["source"]["binding_hex"]).endswith(b" ")
    emit(record_testsuite_property,route,{"sha256":key,"success":out.succeeded,"status":value["evidence"]["replay_link"]["status"],
         "byte_roundtrip":True,"objects":1,"execution_calls":0,"verification_calls":0})


@pytest.mark.parametrize("fault,reason",[
    ("digest","archive_digest"),("noncanonical","wire_noncanonical"),("schema","archive_schema"),
    ("request","request_binding"),("authority","authority_claim"),("attempt","attempt_identity"),
    ("snapshot","snapshot_binding"),("context","context_binding"),("task","task_binding"),
    ("success","success_disposition"),("link","link_binding"),("source","source_scope"),
    ("source_missing","source_missing"),("successor_missing","successor_missing"),
    ("analysis","analysis_binding"),("receipt","receipt_binding"),("evaluation","evaluation_binding"),
    ("replacement","replacement_binding"),("extra_artifact","artifact_count"),
])
def test_rehashed_corruption(fault,reason,tmp_path,record_testsuite_property):
    raw,scope,args=setup("capture")
    original=digest(raw); v=json.loads(raw); e=v["evidence"]; p=e["legacy_scheduler_projection"]
    if fault=="digest":
        raw+=b" "
    elif fault=="noncanonical":
        raw+=b" "
    elif fault=="schema":
        v["schema"]="unknown"
    elif fault=="request":
        v["request"]["backend"]="networkx"
    elif fault=="authority":
        e["publication_authorized"]=True
    elif fault=="attempt":
        e["attempt_id"]="not-uuid"
    elif fault=="snapshot":
        scope["after_graph"]=measured.graph("ab",[])
    elif fault=="context":
        scope["after_context"]=v2.SemanticContext(relationship_vocabulary_version="other/v1")
    elif fault=="task":
        p["task_executions"][0]["predecessor_artifact_id"]="other"
    elif fault=="success":
        e["succeeded"]=False
    elif fault=="link":
        e["replay_link"]["predecessor_receipt_sha256"]="0"*64
    elif fault=="source":
        v["source"]["anchor"]="0"*64
    elif fault=="source_missing":
        v["source"]["capture"]=None
    elif fault=="successor_missing":
        v["successor"]=None
    elif fault=="analysis":
        p["analyses"][0]["algorithm"]="other"
    elif fault=="receipt":
        p["receipts"][0]["source_analysis_id"]="other"
    elif fault=="evaluation":
        p["evaluations"][0]["rule_id"]="other"
    elif fault=="replacement":
        p["replacements"].pop()
    elif fault=="extra_artifact":
        p["analyses"].append(p["analyses"][0])
    if fault not in ("digest","noncanonical"):
        raw=wire(v)
    key=original if fault=="digest" else digest(raw)
    with patch.object(execution,"execute_chain",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(replay.CaptureAdmissionError,match="^"+reason+"$"):
            archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        assert spy.call_count==0 and not list(tmp_path.iterdir())
    emit(record_testsuite_property,fault,{"reason":reason,"objects":0,"execution_calls":0})


def test_conflicting_object_not_overwritten(tmp_path,record_testsuite_property):
    raw,scope,_=setup()
    key=digest(raw); path=tmp_path/(key+".json");path.write_bytes(b"corrupt")
    with pytest.raises(replay.CaptureAdmissionError,match="^object_conflict$"):
        archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
    assert path.read_bytes()==b"corrupt" and list(tmp_path.iterdir())==[path]
    emit(record_testsuite_property,"conflict",{"unchanged":True,"reason":"object_conflict"})


def test_failed_atomic_publication_cleans_temp(tmp_path,record_testsuite_property):
    raw,scope,_=setup()
    with patch.object(archive.os,"link",side_effect=OSError("injected")):
        with pytest.raises(OSError,match="injected"):
            archive.store_archive(tmp_path,raw,expected_archive_sha256=digest(raw),**scope)
    assert not list(tmp_path.iterdir())
    emit(record_testsuite_property,"link_failure",{"objects":0,"temps":0})


def test_distinct_attempts_retained(tmp_path,record_testsuite_property):
    a,scope,args=setup()
    b=archive.execute_archive(**args,expected_request_sha256=scope["expected_request_sha256"])
    assert digest(a)!=digest(b)
    for raw in (a,b):
        key=digest(raw)
        archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        assert archive.load_archive(tmp_path,expected_archive_sha256=key,**scope).succeeded
    assert len(list(tmp_path.iterdir()))==2
    emit(record_testsuite_property,"attempts",{"objects":2,"digests":[digest(a),digest(b)]})


def test_path_and_size_refusal(tmp_path,record_testsuite_property):
    raw,scope,_=setup()
    with pytest.raises(replay.CaptureAdmissionError,match="^archive_digest$"):
        archive.load_archive(tmp_path,expected_archive_sha256="../outside",**scope)
    with pytest.raises(replay.CaptureAdmissionError,match="^wire_size$"):
        archive.read_archive(b" "*(archive.LIMIT+1),expected_archive_sha256=digest(raw),**scope)
    assert not list(tmp_path.iterdir())
    emit(record_testsuite_property,"bounds",{"objects":0,"path_refused":True,"size_refused":True})



def test_nested_legacy_authority_refused(tmp_path,record_testsuite_property):
    raw,scope,_=setup()
    value=json.loads(raw)
    value["evidence"]["replay_link"]["producer_authenticated"]=True
    raw=wire(value)
    with pytest.raises(replay.CaptureAdmissionError,match="^authority_claim$"):
        archive.store_archive(tmp_path,raw,expected_archive_sha256=digest(raw),**scope)
    assert not list(tmp_path.iterdir())
    emit(record_testsuite_property,"nested_authority",{"reason":"authority_claim","objects":0})


def test_equal_intent_wrong_query_correlation(tmp_path,record_testsuite_property):
    raw,scope,args=setup("capture")
    value=json.loads(raw)
    old=value["request"]["historical_analysis"]
    original=replay._decode_bundle(wire(value["successor"]))
    wrong=v2.capture_analysis(scope["after_graph"],measured.Q("different-correlation","structural",old["source_entities"]),
                             semantic_context=scope["after_context"])
    assert json.loads(wrong.receipt_bytes)["intent_sha256"]==json.loads(original.receipt_bytes)["intent_sha256"]
    assert json.loads(wrong.result_bytes)["query_id"]!=old["query_id"]
    value["successor"]=json.loads(replay.encode_bundle(wrong))
    value["evidence"]["successor_capture_sha256"]=wrong.receipt_sha256
    value["evidence"]["replay_link"]["successor_receipt_sha256"]=wrong.receipt_sha256
    raw=wire(value)
    with pytest.raises(replay.CaptureAdmissionError,match="^successor_binding$"):
        archive.store_archive(tmp_path,raw,expected_archive_sha256=digest(raw),**scope)
    assert not list(tmp_path.iterdir())
    emit(record_testsuite_property,"query_correlation",{"reason":"successor_binding","objects":0,"equal_effective_intent":True})


@pytest.mark.parametrize("nodes,expected",[("b","source_absent"),("a","target_absent"),("ab","replayed")])
def test_actual_absence_archive(nodes,expected,tmp_path,record_testsuite_property):
    before=measured.graph("ab",[("a","b","IMPORTS")]);after=measured.graph(nodes,[])
    args=measured.analysis_only(before,after,measured.Q("q","path",["a"],{"target_entity":"b"}),"legacy")
    anchor=digest(measured.request(args))
    scope=dict(expected_request_sha256=anchor,before_graph=before,after_graph=after,
               before_context=args["evolution"].before_snapshot.semantic_context,
               after_context=args["evolution"].after_snapshot.semantic_context)
    raw=archive.execute_archive(**args,expected_request_sha256=anchor)
    key=digest(raw)
    archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
    out=archive.load_archive(tmp_path,expected_archive_sha256=key,**scope)
    ev=json.loads(out.evidence_bytes)
    assert out.succeeded and ev["replay_link"]["status"]==expected
    assert (out.successor_capture is not None)==(expected=="replayed")
    if out.successor_capture:
        assert json.loads(out.successor_capture.result_bytes)["status"]=="no_match"
    emit(record_testsuite_property,"absence_"+expected,{"sha256":key,"status":expected,"byte_roundtrip":True})
