"""R3d.2: real policy-preserving replay, bounded refusal and fresh-computation controls."""
import ast
import copy
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.evolution.envelope_catalog import EnvelopeEvidenceCatalog
from audit_engine.semantic_audit.evolution.envelope_replay import replay_envelope, SCHEMA
from audit_engine.semantic_audit.evolution.canonical_admission import read_canonical
from audit_engine.semantic_audit.evolution.ordered_admission import read_ordered

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c

REV = "38f6a0b8c2ce28665244b86f29709669df9d7a08"
ROOT = Path(__file__).resolve().parents[2]
MODES = ("ordered", "canonical")


def scope(graph, query, backend, context=r1.CTX):
    return dict(graph=graph, query=query, semantic_context=context,
                backend=backend, producer_revision=REV)


def capture(mode, args):
    return (canonical.capture_canonical if mode == "canonical" else ordered.capture_ordered)(**args)


def checked(mode, raw, args):
    result = (read_canonical if mode == "canonical" else read_ordered)(
        raw, expected_sha256=v2.sha256(raw), **args)
    return result.ordered.capture if mode == "canonical" else result.capture


def setup(mode, before, after, q, backend, context=r1.CTX):
    a=scope(before,q,backend)
    raw=capture(mode,a)
    key=v2.sha256(raw)
    cat=EnvelopeEvidenceCatalog([key])
    entry=cat.admit(raw,expected_sha256=key,mode=mode,**a)
    args=dict(catalog=cat,predecessor_sha256=key,mode=mode,query=q,
              predecessor_graph=before,predecessor_context=r1.CTX,
              successor_graph=after,successor_context=context,
              backend=backend,producer_revision=REV)
    return raw,entry,args


def emit(record,name,**values):
    record("oi10_r3d2_"+name,json.dumps({"planning_authorized":False,
           "reuse_authorized":False,"publication_authorized":False,**values},sort_keys=True))


def evaluate(raw,entry,args,expected,has_capture=True):
    before=args["predecessor_graph"]
    after=args["successor_graph"]
    q=args["query"]
    mode=args["mode"]
    cat=args["catalog"]
    snapshots=[ordered.ordered_graph_bytes(g) for g in (before,after)]
    request=v2.seal_intent(q)
    out=replay_envelope(**args)
    link=json.loads(out.link_bytes)
    assert out.link_sha256==v2.sha256(out.link_bytes)
    assert link["schema"]==SCHEMA and link["mode"]==mode
    assert link["status"]==out.status==expected
    assert out.succeeded is (expected=="replayed")
    for flag in ("planning_authorized","reuse_authorized","publication_authorized",
                 "producer_authenticated","incremental_coverage_established"):
        assert not getattr(out,flag) and link[flag] is False
    for field in ("mode","envelope_sha256","source_binding_sha256","computation_sha256",
                  "receipt_sha256","attempt_id","analysis_alias","result_sha256"):
        assert link["predecessor"][field]==getattr(entry,field)
    assert link["intent_envelope_sha256"]==v2.sha256(request)
    next_args=scope(after,q,args["backend"],args["successor_context"])
    expected_scope=ordered.declared_binding(**next_args)
    assert link["successor_scope"]==expected_scope
    assert link["successor_scope_sha256"]==v2.sha256(v2._wire(expected_scope))
    assert link["effective_intent_sha256"]==expected_scope["effective_intent_sha256"]
    assert len(cat)==1 and cat.read(expected_sha256=v2.sha256(raw),mode=mode,
                                     **scope(before,q,args["backend"]))==entry
    assert [ordered.ordered_graph_bytes(g) for g in (before,after)]==snapshots
    assert v2.seal_intent(q)==request
    if not has_capture:
        assert out.successor_raw is None and link["successor"] is None
        return out,link,None
    assert out.successor_raw is not None
    cap=checked(mode,out.successor_raw,next_args)
    receipt=json.loads(cap.receipt_bytes)
    value=json.loads(cap.result_bytes)
    assert cap.intent_bytes==request
    assert link["successor"]["envelope_sha256"]==v2.sha256(out.successor_raw)
    assert link["successor"]["receipt_sha256"]==cap.receipt_sha256
    assert link["successor"]["result_sha256"]==v2.sha256(cap.result_bytes)
    assert link["successor"]["attempt_id"]==receipt["attempt_id"]!=entry.attempt_id
    assert link["successor"]["source_binding_sha256"]==link["successor_scope_sha256"]
    assert cap.receipt_sha256!=entry.receipt_sha256
    assert link["successor"]["mode"]==mode
    assert receipt["analysis_status"]==value["status"]
    assert (value["semantic_context"]["analysis_contract_version"]==
            (canonical.CANONICAL_CONTEXT if mode=="canonical" else canonical.BASE_CONTEXT))
    # Independent fresh invocation with original request, not the replay link.
    fresh=checked(mode,capture(mode,next_args),next_args)
    assert fresh.result_bytes==cap.result_bytes and fresh.receipt_sha256!=cap.receipt_sha256
    with pytest.raises(ordered.OrderedBindingError,match="catalog_unapproved"):
        cat.read(expected_sha256=v2.sha256(out.successor_raw),mode=mode,**next_args)
    return out,link,value


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("kind",("attributes","metadata"))
def test_order_transition_preserves_computational_policy(kind,mode,backend,record_testsuite_property):
    left,right=r3c.pair(kind)
    q=r3c.query("path","replay-"+kind)
    raw,entry,args=setup(mode,left,right,q,backend)
    out,link,result=evaluate(raw,entry,args,"replayed")
    field="edge_attributes" if kind=="attributes" else "edge_metadata"
    assert result["evidence"][0]["provenance"][field]=={"variant":1 if mode=="canonical" else 2}
    assert result["metadata"]["path_length"]==1
    assert link["predecessor"]["analysis_alias"]==link["successor"]["analysis_alias"]
    assert link["predecessor"]["source_binding_sha256"]!=link["successor"]["source_binding_sha256"]
    for field in ("result_sha256","computation_sha256"):
        assert (link["predecessor"][field]==link["successor"][field]) is (mode=="canonical")
    emit(record_testsuite_property,"order_"+kind+"_"+mode+"_"+backend,
         link=link, witness=1 if mode=="canonical" else 2, fresh_bytes_equal=True,
         successor_automatically_admitted=False)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("op",("structural","dependency"))
@pytest.mark.parametrize("selector",("all","none"))
def test_original_request_and_selector_preserved(op,selector,mode,backend,record_testsuite_property):
    before=r1.graph([r1.AB])
    after=r1.graph([r1.AB,r1.AC])
    constraints={"relation_types":None} if selector=="all" else {"relation_types":[]}
    # Dependency None has its distinct documented default (IMPORTS, DEPENDS_ON).
    # Structural ALL uses omitted selector, preserving the original request bytes.
    if op=="structural" and selector=="all":
        constraints={}
    q=GraphQuery("replay-selector-"+op+"-"+selector,op,["a"],constraints)
    raw,entry,args=setup(mode,before,after,q,backend)
    out,link,result=evaluate(raw,entry,args,"replayed")
    assert result["status"]==("completed" if selector=="all" else "no_match")
    assert set(result["discovered_entities"])==({"b","c"} if selector=="all" else set())
    _,plan=v2.read_intent(v2.seal_intent(q),v2.sha256(v2.seal_intent(q)))
    assert plan.selector==("ONLY" if op=="dependency" and selector=="all" else selector.upper())
    emit(record_testsuite_property,"selector_"+op+"_"+selector+"_"+mode+"_"+backend,
         link=link, effective_selector=plan.selector, result_status=result["status"],
         original_request_preserved=True)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("case",("source_absent","target_absent","no_match","incomplete_successor",
                                 "incomplete_predecessor","context_change"))
def test_status_and_context(case,mode,backend,record_testsuite_property):
    before=r1.graph([r1.AC])
    after=r1.graph([r1.AC])
    ctx=r1.CTX
    q=GraphQuery("replay-status-"+case,"path",["a"],
         {"target_entity":"c","relation_types":[r1.I],"max_depth":2,"max_traversal_steps":1})
    if case in ("source_absent","target_absent"):
        missing="a" if case=="source_absent" else "c"
        after.nodes=[n for n in after.nodes if n.node_id!=missing]
        after.edges=[]
    elif case=="no_match":
        after.edges=[]
    elif case=="incomplete_successor":
        after=r1.graph([r1.AB,r1.BC])
    elif case=="incomplete_predecessor":
        before=r1.graph([r1.AB,r1.BC])
    else:
        ctx=SemanticContext(relationship_vocabulary_version="replay-fixture/v2")
    raw,entry,args=setup(mode,before,after,q,backend,ctx)
    if case=="incomplete_predecessor":
        with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected execution")), \
             patch.object(canonical,"capture_canonical",side_effect=AssertionError("unexpected execution")):
            with pytest.raises(ordered.OrderedBindingError,match="replay_predecessor_incomplete"):
                replay_envelope(**args)
        assert len(args["catalog"])==1
        emit(record_testsuite_property,case+"_"+mode+"_"+backend,refused=True,successor_executed=False)
        return
    if case in ("source_absent","target_absent"):
        with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected execution")), \
             patch.object(canonical,"capture_canonical",side_effect=AssertionError("unexpected execution")):
            out,link,result=evaluate(raw,entry,args,case,has_capture=False)
        assert result is None
    else:
        out,link,result=evaluate(raw,entry,args,"incomplete" if case=="incomplete_successor" else "replayed")
        assert result["status"]=={"no_match":"no_match","incomplete_successor":"incomplete",
                                  "context_change":"completed"}[case]
        assert result["semantic_context"]["relationship_vocabulary_version"]==ctx.relationship_vocabulary_version
        if case=="context_change":
            assert link["predecessor"]["analysis_alias"]!=link["successor"]["analysis_alias"]
    emit(record_testsuite_property,case+"_"+mode+"_"+backend,
         link=link,succeeded=out.succeeded,has_capture=out.successor_raw is not None)


@pytest.mark.parametrize("kind",("unknown","unapproved","wrong_mode","wrong_source","wrong_query",
                                 "wrong_backend","wrong_revision","wrong_context"))
def test_invalid_predecessor_or_scope_refuses_before_execution(kind,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","replay-refusal")
    raw,entry,args=setup("canonical",left,right,q,"reference")
    if kind=="unknown":
        args["catalog"]=EnvelopeEvidenceCatalog([entry.envelope_sha256])
    elif kind=="unapproved":
        args["predecessor_sha256"]="0"*64
    elif kind=="wrong_mode":
        args["mode"]="ordered"
    elif kind=="wrong_source":
        args["predecessor_graph"]=right
    elif kind=="wrong_query":
        args["query"]=r3c.query("path","different-query")
    elif kind=="wrong_backend":
        args["backend"]="networkx"
    elif kind=="wrong_revision":
        args["producer_revision"]="f"*40
    else:
        args["successor_context"]=canonical.canonical_context(r1.CTX)
    count=len(args["catalog"])
    with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected execution")), \
         patch.object(canonical,"capture_canonical",side_effect=AssertionError("unexpected execution")):
        with pytest.raises(ordered.OrderedBindingError):
            replay_envelope(**args)
    assert len(args["catalog"])==count
    emit(record_testsuite_property,"refusal_"+kind,refused=True,successor_executed=False)


@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("fault",("same_attempt","wrong_intent"))
def test_faulty_successor_refused(mode,fault,record_testsuite_property):
    before,_=r3c.pair("attributes")
    q=r3c.query("path","replay-fault")
    raw,entry,args=setup(mode,before,before,q,"reference")
    module=canonical if mode=="canonical" else ordered
    name="capture_canonical" if mode=="canonical" else "capture_ordered"
    bad=raw if fault=="same_attempt" else capture(mode,scope(
        before,r3c.query("path","other-intent"),"reference"))
    with patch.object(module,name,return_value=bad):
        with pytest.raises(ordered.OrderedBindingError):
            replay_envelope(**args)
    assert len(args["catalog"])==1
    assert args["catalog"].read(expected_sha256=entry.envelope_sha256,mode=mode,
                                **scope(before,q,"reference"))==entry
    emit(record_testsuite_property,"fault_"+fault+"_"+mode,refused=True,predecessor_retained=True)


@pytest.mark.parametrize("mode",MODES)
def test_persistent_predecessor_mutation_detected(mode,record_testsuite_property):
    left,right=r3c.pair("attributes")
    q=r3c.query("path","replay-mutation")
    raw,entry,args=setup(mode,left,right,q,"reference")
    module=canonical if mode=="canonical" else ordered
    name="capture_canonical" if mode=="canonical" else "capture_ordered"
    original=getattr(module,name)
    def mutate(**kw):
        result=original(**kw)
        left.edges.reverse()
        return result
    with patch.object(module,name,side_effect=mutate):
        with pytest.raises(ordered.OrderedBindingError):
            replay_envelope(**args)
    assert len(args["catalog"])==1
    left.edges.reverse()
    assert args["catalog"].read(expected_sha256=entry.envelope_sha256,mode=mode,
                                **scope(left,q,"reference"))==entry
    emit(record_testsuite_property,"mutation_"+mode,refused=True,predecessor_retained=True)


def test_structural_no_implicit_admission_or_legacy_replay():
    tree=ast.parse((ROOT / "audit_engine/semantic_audit/evolution/envelope_replay.py").read_bytes())
    imports=[n.module or "" for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
    assert not any(any(t in n for t in ("intent_replay","reverification","propagation","memory","intent_execution")) for n in imports)
    calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
    assert {"read","capture_ordered","capture_canonical"}<=calls
    assert not calls & {"admit","capture_analysis","replay_analysis","replay_capture","execute","analyze"}
    with pytest.raises(ordered.OrderedBindingError,match="replay_catalog_scope"):
        replay_envelope(None,predecessor_sha256="0"*64,mode="canonical",query=None,
                        predecessor_graph=None,predecessor_context=r1.CTX,successor_graph=None,
                        successor_context=r1.CTX,backend="reference",producer_revision=REV)
