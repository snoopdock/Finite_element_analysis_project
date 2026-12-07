"""R3.2c1 actual scheduler, verifier and evaluator; no production monkeypatch."""
from dataclasses import replace
import json
from unittest.mock import patch

import pytest

import test_oi09_r2b2_executor_boundary as measured
import test_oi09_r3_2b_legacy_recovery as historical
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.evolution import intent_execution as execution
from audit_engine.semantic_audit.evolution import intent_replay as replay, legacy_intent as legacy
from audit_engine.semantic_audit.evolution import ReverificationReplayCatalog
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode, ReplayStatus, ObligationReplayResult
from audit_engine.semantic_audit.rules.evaluator import RuleEvaluator

Q, graph, wire, digest = measured.Q, measured.graph, historical.wire, historical.digest


def setup(route="legacy-bound"):
    before,after,q,old,parts,service,domain,catalog,artifacts,evolution,assessment=measured.chain(True)
    if route.startswith("capture"):
        cap=v2.capture_analysis(before,q)
        assert cap.result_bytes==wire(old.to_dict())
        key=cap.receipt_sha256
        cat=replay.CaptureCatalog([key])
        if route!="capture-unknown":
            cat.admit(replay.encode_bundle(cap),expected_receipt_sha256=key,
                      predecessor_graph=before,predecessor_context=old.semantic_context)
        source=execution.CaptureSource(cat,key)
    else:
        binding=historical.make(before,q,original=route!="legacy-ambiguous")
        assert binding.result_bytes==wire(old.to_dict())
        key=digest(binding.binding_bytes)
        policy=legacy.LegacyAdmissionPolicy([] if route=="legacy-unapproved" else [key])
        if route=="legacy-corrupt":
            binding=replace(binding,binding_bytes=binding.binding_bytes+b" ")
        source=execution.LegacySource(policy,binding,key)
    return dict(source=source,catalog=catalog,evolution=evolution,assessment=assessment,
                before_graph=before,after_graph=after,verification_service=service),domain


def request(args):
    return execution.execution_request_bytes(**{k:v for k,v in args.items() if k!="verification_service"})


def run(args,anchor=None):
    raw=request(args)
    out=execution.execute_chain(**args,expected_request_sha256=digest(raw) if anchor is None else anchor)
    assert out.request_bytes==raw and out.evidence_sha256==digest(out.evidence_bytes)
    evidence=json.loads(out.evidence_bytes)
    assert evidence["request_sha256"]==digest(raw)
    assert evidence["publication_authorized"] is evidence["producer_authenticated"] is evidence["incremental_coverage_established"] is False
    assert evidence["succeeded"] is out.succeeded
    assert evidence["successor_capture_sha256"]==(out.successor_capture.receipt_sha256 if out.successor_capture else None)
    return out,evidence,evidence["legacy_scheduler_projection"]


def emit(record,name,evidence):
    record("oi09_r3_2c1_"+name,wire(evidence).decode("ascii"))


@pytest.mark.parametrize("route,expected,reason",[
    ("legacy-bound",("completed","completed","completed"),"replayed"),
    ("capture",("completed","completed","completed"),"replayed"),
    ("legacy-ambiguous",("failed","blocked","blocked"),"ambiguous_intent"),
    ("legacy-unapproved",("failed","blocked","blocked"),"invalid_provenance"),
    ("legacy-corrupt",("failed","blocked","blocked"),"invalid_provenance"),
    ("capture-unknown",("failed","blocked","blocked"),"invalid_provenance"),
])
def test_actual_chain(route,expected,reason,record_testsuite_property):
    args,domain=setup(route)
    raw=request(args)
    service=args["verification_service"]
    positive=expected[0]=="completed"
    with patch.object(service,"verify",wraps=service.verify) as verify, \
         patch.object(v2,"capture_analysis",wraps=v2.capture_analysis) as compute, \
         patch.object(RuleEvaluator,"evaluate",autospec=True,side_effect=RuleEvaluator.evaluate) as evaluate:
        out,evidence,result=run(args)
        assert verify.call_count==evaluate.call_count==compute.call_count==int(positive)
    assert tuple(t["status"] for t in result["task_executions"])==expected
    assert evidence["replay_link"]["status"]==reason and out.succeeded is positive
    assert len(result["analyses"])==len(result["obligations"])==len(result["receipts"])==len(result["evaluations"])==int(positive)
    assert not result["findings"] and len(result["replacements"])==2*int(positive)
    if positive:
        assert result["analyses"][0]["discovered_entities"]==["exp"]
        assert result["receipts"][0]["decision"]=="refuted"
        assert result["task_executions"][-1]["reconciliation"]["disposition"]=="finding_not_triggered"
        assert wire(result["analyses"][0])==out.successor_capture.result_bytes
    else:
        assert out.successor_capture is None
        assert result["task_executions"][0]["reconciliation"]["disposition"]=="execution_failed"
        assert all(t["reconciliation"]["disposition"]=="prerequisite_blocked" for t in result["task_executions"][1:])
    assert domain.findings[0].lifecycle_status.value=="open" and request(args)==raw
    emit(record_testsuite_property,route,{"evidence":evidence,"verify_calls":verify.call_count,"compute_calls":compute.call_count})


@pytest.mark.parametrize("mode",[ReplaySelectionMode.EXACT_IDS,ReplaySelectionMode.ANALYSIS_SCOPE],
                         ids=["exact_ids","analysis_scope"])
def test_explicit_selection_modes(mode,record_testsuite_property):
    args,_=setup()
    catalog=args["catalog"]
    key=next(iter(catalog.obligations))
    catalog.selection_modes[key]=mode
    out,evidence,result=run(args)
    assert out.succeeded and result["receipts"][0]["decision"]=="refuted"
    assert json.loads(out.request_bytes)["selection_mode"]==mode.value
    emit(record_testsuite_property,mode.value,evidence)


@pytest.mark.parametrize("fault,reason",[
    ("approval","request_approval"),("selection_string","selection_mode"),
    ("selection_changed","request_approval"),("partial","plan_scope"),
    ("prerequisite","plan_prerequisites"),("finding","finding_binding"),
    ("graph","snapshot_binding"),
])
def test_preexecution_chain_refusal(fault,reason,record_testsuite_property):
    args,_=setup()
    anchor=digest(request(args))
    cat=args["catalog"]
    if fault=="approval":
        anchor="0"*64
    elif fault=="selection_string":
        cat.selection_modes[next(iter(cat.obligations))]="observation_semantics"
    elif fault=="selection_changed":
        cat.selection_modes[next(iter(cat.obligations))]=ReplaySelectionMode.EXACT_IDS
    elif fault in ("partial","prerequisite"):
        a=args["assessment"]; p=a.reverification_plan
        tasks=tuple(t for t in p.tasks if t.artifact_type!="analysis") if fault=="partial" else tuple(
            replace(t,prerequisite_artifact_ids=()) if t.artifact_type=="verification_receipt" else t for t in p.tasks)
        args["assessment"]=replace(a,reverification_plan=replace(p,tasks=tasks))
    elif fault=="finding":
        key=next(iter(cat.findings))
        cat.findings[key]=replace(cat.findings[key],receipt_id="other")
    elif fault=="graph":
        args["after_graph"]=graph("ab",[])
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as compute, \
         patch.object(args["verification_service"],"verify",side_effect=AssertionError("unexpected verification")) as verify:
        with pytest.raises(replay.CaptureAdmissionError,match="^"+reason+"$"):
            execution.execute_chain(**args,expected_request_sha256=anchor)
        assert compute.call_count==verify.call_count==0
    emit(record_testsuite_property,"pre_"+fault,{"reason":reason,"compute_calls":0,"verify_calls":0})


@pytest.mark.parametrize("fault,reason",[
    ("string_status","replay_status_type"),("wrong_anchor","replay_link_scope"),
    ("false_absence","absence_binding"),("missing_capture","successor_binding"),
    ("wrong_historical_bytes","historical_result_binding"),
])
def test_dispatch_refuses_invalid_outcome(fault,reason,record_testsuite_property):
    args,_=setup("capture")
    source=args["source"]
    if fault=="wrong_historical_bytes":
        # Identical legacy ID, different exact historical source result.
        old=next(iter(args["catalog"].analyses.values()))
        cap=v2.capture_analysis(args["before_graph"],Q(old.query_id,"structural",["exp"]))
        cat=replay.CaptureCatalog([cap.receipt_sha256])
        cat.admit(replay.encode_bundle(cap),expected_receipt_sha256=cap.receipt_sha256,
                  predecessor_graph=args["before_graph"],predecessor_context=old.semantic_context)
        args["source"]=execution.CaptureSource(cat,cap.receipt_sha256)
    status={"string_status":"replayed","false_absence":replay.CaptureReplayStatus.SOURCE_ABSENT}.get(
        fault,replay.CaptureReplayStatus.REPLAYED)
    fake=replay.CaptureReplay(status,"0"*64 if fault=="wrong_anchor" else source.receipt_sha256,"injected")
    with patch.object(replay,"replay_capture",return_value=fake) as injected, \
         patch.object(args["verification_service"],"verify",side_effect=AssertionError("unexpected verification")) as verify:
        out,evidence,result=run(args)
        assert verify.call_count==0
    assert injected.call_count==int(fault!="wrong_historical_bytes")
    assert not out.succeeded and not result["analyses"] and not result["receipts"] and not result["findings"]
    assert [t["status"] for t in result["task_executions"]]==["failed","blocked","blocked"]
    assert result["task_executions"][0]["message"]==reason
    assert evidence["replay_link"] is None and evidence["successor_capture_sha256"] is None
    emit(record_testsuite_property,"dispatch_"+fault,evidence)


def test_unknown_obligation_status_blocks_finding(record_testsuite_property):
    args,_=setup()
    old=next(iter(args["catalog"].obligations.values()))
    fake=ObligationReplayResult("replayed",old.obligation_id,reason="injected",
                                selection_mode=ReplaySelectionMode.OBSERVATION_SEMANTICS)
    with patch.object(execution,"rebase_verification_obligation",return_value=fake), \
         patch.object(args["verification_service"],"verify",side_effect=AssertionError("unexpected verification")) as verify:
        out,evidence,result=run(args)
        assert verify.call_count==0
    assert not out.succeeded and [t["status"] for t in result["task_executions"]]==["completed","failed","blocked"]
    assert result["task_executions"][1]["message"]=="obligation_replay_scope"
    assert not result["receipts"] and not result["findings"]
    emit(record_testsuite_property,"unknown_obligation_status",evidence)


def analysis_only(before,after,q,route):
    old,_=measured.candidate.run(before,q,measured.candidate.effective(q.to_dict()))
    cat=ReverificationReplayCatalog(); cat.add_analysis(old)
    evolution,assessment=measured.transition(before,after,old.semantic_context,[old])
    if route=="legacy":
        b=historical.make(before,q,True)
        key=digest(b.binding_bytes)
        source=execution.LegacySource(legacy.LegacyAdmissionPolicy([key]),b,key)
    else:
        cap=v2.capture_analysis(before,q)
        key=cap.receipt_sha256
        c=replay.CaptureCatalog([key])
        c.admit(replay.encode_bundle(cap),expected_receipt_sha256=key,
                predecessor_graph=before,predecessor_context=old.semantic_context)
        source=execution.CaptureSource(c,key)
    return dict(source=source,catalog=cat,evolution=evolution,assessment=assessment,
                before_graph=before,after_graph=after,verification_service=measured.verifier())


@pytest.mark.parametrize("nodes,expected,reason",[
    ("b","not_applicable","source_absent"),("a","not_applicable","target_absent"),("ab","completed","replayed")])
def test_actual_absence_no_match(nodes,expected,reason,record_testsuite_property):
    before=graph("ab",[("a","b","IMPORTS")]);after=graph(nodes,[])
    args=analysis_only(before,after,Q("q","path",["a"],{"target_entity":"b"}),"legacy")
    out,evidence,result=run(args)
    assert out.succeeded and evidence["replay_link"]["status"]==reason
    assert result["task_executions"][0]["status"]==expected
    assert len(result["analyses"])==int(expected=="completed")
    if result["analyses"]:
        assert result["analyses"][0]["status"]=="no_match"
    emit(record_testsuite_property,"absence_"+reason,evidence)


def test_hidden_frontier_empty_plan_refused(record_testsuite_property):
    before=graph("abc",[("a","b","IMPORTS")])
    after=graph("abc",[("a","b","IMPORTS"),("b","c","IMPORTS")])
    q=Q("frontier","path",["a"],{"target_entity":"c","relation_types":["IMPORTS"],"max_depth":2})
    args=analysis_only(before,after,q,"capture")
    assert not args["assessment"].reverification_plan.tasks
    fresh=v2.capture_analysis(after,q)
    assert json.loads(fresh.result_bytes)["discovered_entities"]==["c"]
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(replay.CaptureAdmissionError,match="^plan_scope$"):
            execution.execute_chain(**args,expected_request_sha256="0"*64)
        assert spy.call_count==0
    emit(record_testsuite_property,"hidden_frontier",{"planned_tasks":0,"fresh_hits":["c"],"refusal":"plan_scope",
                                                     "incremental_coverage_established":False})


def test_repeat_attempt_identity(record_testsuite_property):
    args,_=setup()
    first,a,_=run(args);second,b,_=run(args)
    assert first.succeeded and second.succeeded and first.request_bytes==second.request_bytes
    assert a["attempt_id"]!=b["attempt_id"] and first.evidence_sha256!=second.evidence_sha256
    assert first.successor_capture.receipt_sha256!=second.successor_capture.receipt_sha256
    emit(record_testsuite_property,"repeat_attempt",{"first":a,"second":b})
