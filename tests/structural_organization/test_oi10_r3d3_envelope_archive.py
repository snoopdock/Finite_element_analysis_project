"""R3d.3: independent link correspondence, immutable storage and bounded population."""
import ast
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.evolution import envelope_link as link
from audit_engine.semantic_audit.evolution import envelope_archive as archive
from audit_engine.semantic_audit.evolution import envelope_replay as replay
from audit_engine.semantic_audit.evolution.envelope_catalog import EnvelopeEvidenceCatalog
from audit_engine.semantic_audit.graph.queries import GraphQuery

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c
import test_oi10_r3d2_envelope_replay as r3d2

ROOT = Path(__file__).resolve().parents[2]
MODES = ("ordered", "canonical")


def emit(record, name, **values):
    record("oi10_r3d3_"+name, json.dumps({"planning_authorized":False,
           "reuse_authorized":False, "publication_authorized":False, **values}, sort_keys=True))


def fixture(mode="canonical", backend="reference", kind="attributes", case="order"):
    if case=="order":
        before,after=r3c.pair(kind)
        q=r3c.query("path","archive-"+kind)
    else:
        before,after=r1.graph([r1.AC]),r1.graph([])
        q=GraphQuery("archive-"+case,"path",["a"],
                     {"target_entity":"c","relation_types":[r1.I],"max_depth":2,"max_traversal_steps":1})
        if case in ("source_absent","target_absent"):
            missing="a" if case=="source_absent" else "c"
            after.nodes=[n for n in after.nodes if n.node_id!=missing]
        elif case=="incomplete":
            after=r1.graph([r1.AB,r1.BC])
    prior,entry,args=r3d2.setup(mode,before,after,q,backend)
    out=replay.replay_envelope(**args)
    scope={k:v for k,v in args.items() if k not in ("catalog","predecessor_sha256")}
    scope.update(expected_link_sha256=out.link_sha256,expected_predecessor_sha256=entry.envelope_sha256)
    return prior,out,scope,args


def frame(prior,out,scope):
    raw=archive.encode_archive(out.link_bytes,predecessor_raw=prior,
                               successor_raw=out.successor_raw,**scope)
    return raw,dict(raw=raw,expected_archive_sha256=v2.sha256(raw),**scope)


def assert_read(prior,out,scope):
    # Read-only verification must not call any producer or replay executor.
    with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected execution")), \
         patch.object(canonical,"capture_canonical",side_effect=AssertionError("unexpected execution")), \
         patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected execution")), \
         patch.object(replay,"replay_envelope",side_effect=AssertionError("unexpected replay")):
        result=link.read_replay_link(out.link_bytes,predecessor_raw=prior,
                                    successor_raw=out.successor_raw,**scope)
        raw,request=frame(prior,out,scope)
        restored=archive.read_archive(**request)
    assert result==restored.transition
    assert result.status==out.status and result.link_bytes==out.link_bytes
    assert result.predecessor_raw==prior and result.successor_raw==out.successor_raw
    assert restored.raw==raw and restored.archive_sha256==v2.sha256(raw)
    for k in link.FLAGS:
        assert getattr(result,k) is False and getattr(restored,k) is False
    return raw,request,restored


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("kind",("attributes","metadata"))
def test_independent_roundtrip(kind,mode,backend,record_testsuite_property):
    prior,out,scope,args=fixture(mode,backend,kind)
    raw,request,restored=assert_read(prior,out,scope)
    assert restored.transition.status=="replayed"
    assert len(args["catalog"])==1
    cap=r3d2.checked(mode,out.successor_raw,r3d2.scope(
        args["successor_graph"],args["query"],backend))
    field="edge_attributes" if kind=="attributes" else "edge_metadata"
    result=json.loads(cap.result_bytes)
    assert result["evidence"][0]["provenance"][field]=={"variant":1 if mode=="canonical" else 2}
    emit(record_testsuite_property,"roundtrip_"+kind+"_"+mode+"_"+backend,
         archive=restored.archive_sha256,link=out.link_sha256,exact_bytes=True,
         witness=1 if mode=="canonical" else 2,computed_on_read=False)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
@pytest.mark.parametrize("case",("source_absent","target_absent","incomplete","no_match"))
def test_detached_outcomes(case,mode,backend,record_testsuite_property):
    prior,out,scope,args=fixture(mode,backend,case=case)
    _,_,restored=assert_read(prior,out,scope)
    assert restored.transition.status==("replayed" if case=="no_match" else case)
    assert (restored.transition.successor_raw is None)==(case in ("source_absent","target_absent"))
    if out.successor_raw is not None:
        cap=r3d2.checked(mode,out.successor_raw,r3d2.scope(args["successor_graph"],args["query"],backend))
        assert json.loads(cap.result_bytes)["status"]==case
    emit(record_testsuite_property,"status_"+case+"_"+mode+"_"+backend,
         status=restored.transition.status,successor_retained=out.successor_raw is not None)


@pytest.mark.parametrize("kind",("digest","predecessor_digest","noncanonical","schema","mode",
                                  "predecessor_identity","successor_identity","scope","intent",
                                  "status","authority","missing_successor"))
def test_independently_reanchored_bad_link_refused(kind,record_testsuite_property):
    prior,out,scope,args=fixture()
    raw=out.link_bytes
    successor=out.successor_raw
    value=json.loads(raw)
    if kind=="digest":
        scope["expected_link_sha256"]="0"*64
    elif kind=="predecessor_digest":
        scope["expected_predecessor_sha256"]="0"*64
    elif kind=="noncanonical":
        raw+=b" "
    elif kind=="missing_successor":
        successor=None
    else:
        if kind=="schema":
            value["schema"]="other/v1"
        elif kind=="mode":
            value["mode"]="ordered"
        elif kind=="predecessor_identity":
            value["predecessor"]["result_sha256"]="0"*64
        elif kind=="successor_identity":
            value["successor"]["attempt_id"]=value["predecessor"]["attempt_id"]
        elif kind=="scope":
            value["successor_scope"]["ordered_graph_sha256"]="0"*64
            value["successor_scope_sha256"]=v2.sha256(v2._wire(value["successor_scope"]))
        elif kind=="intent":
            value["effective_intent_sha256"]="0"*64
        elif kind=="status":
            value["status"]="incomplete"
        elif kind=="authority":
            value["planning_authorized"]=True
        raw=v2._wire(value)
    if kind!="digest":
        scope["expected_link_sha256"]=v2.sha256(raw)
    with pytest.raises(ordered.OrderedBindingError):
        link.read_replay_link(raw,predecessor_raw=prior,successor_raw=successor,**scope)
    assert len(args["catalog"])==1
    emit(record_testsuite_property,"bad_link_"+kind,refused=True,
         synthetic_approval=kind not in ("digest","predecessor_digest"))


@pytest.mark.parametrize("kind",("digest","noncanonical","schema","missing","predecessor",
                                  "successor","link","wrong_graph"))
def test_bad_archive_refused(kind,record_testsuite_property):
    prior,out,scope,args=fixture()
    raw,request=frame(prior,out,scope)
    value=json.loads(raw)
    if kind=="digest":
        request["expected_archive_sha256"]="0"*64
    elif kind=="noncanonical":
        raw+=b" "
    elif kind=="wrong_graph":
        request["successor_graph"]=args["predecessor_graph"]
    else:
        if kind=="schema":
            value["schema"]="other/v1"
        elif kind=="missing":
            del value["predecessor"]
        elif kind=="predecessor":
            value["predecessor"]=value["successor"]
        elif kind=="successor":
            value["successor"]=value["predecessor"]
        elif kind=="link":
            value["link"]["publication_authorized"]=True
        raw=v2._wire(value)
    request["raw"]=raw
    if kind!="digest":
        request["expected_archive_sha256"]=v2.sha256(raw)
    with pytest.raises(ordered.OrderedBindingError):
        archive.read_archive(**request)
    emit(record_testsuite_property,"bad_archive_"+kind,refused=True)


CHILD = r"""
import json,sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,sys.argv[1])
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered,canonical_capture as canonical
from audit_engine.semantic_audit.evolution.envelope_archive import load_archive
from audit_engine.semantic_audit.evolution import envelope_replay
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
def graph(d):
    return SemanticGraph([SemanticNode(n["id"],n["type"],n["attributes"],n["metadata"]) for n in d["nodes"]],
       [SemanticEdge(e["source"],e["target"],e["relation"],e["attributes"],e["metadata"]) for e in d["edges"]])
args=json.loads(Path(sys.argv[2]).read_text())
for k in ("predecessor_graph","successor_graph"):
    args[k]=graph(args[k])
for k in ("predecessor_context","successor_context"):
    args[k]=SemanticContext(**args[k])
q=args["query"]
args["query"]=GraphQuery(q["query_id"],q["query_type"],q["source_entities"],q["constraints"])
with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected compute")), \
     patch.object(canonical,"capture_canonical",side_effect=AssertionError("unexpected compute")), \
     patch.object(envelope_replay,"replay_envelope",side_effect=AssertionError("unexpected replay")), \
     patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected compute")):
    value=load_archive(sys.argv[3],**args)
assert sys.flags.isolated==1
print(json.dumps({"archive":value.archive_sha256,"link":value.transition.link_sha256,
                  "status":value.transition.status,"prior":v2.sha256(value.transition.predecessor_raw),
                  "successor":v2.sha256(value.transition.successor_raw),"planning":value.planning_authorized}))
"""


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("mode",MODES)
def test_durable_reopen_in_independent_process(mode,backend,tmp_path,record_testsuite_property):
    prior,out,scope,args=fixture(mode,backend)
    raw,request=frame(prior,out,scope)
    key=request["expected_archive_sha256"]
    root=tmp_path/"archive"
    root.mkdir()
    target=archive.store_archive(root,raw,expected_archive_sha256=key,**scope)
    assert target==root/(key+".json")
    assert archive.store_archive(root,raw,expected_archive_sha256=key,**scope)==target
    assert list(root.iterdir())==[target] and target.read_bytes()==raw
    assert archive.load_archive(root,expected_archive_sha256=key,**scope).raw==raw
    child_args={k:(v.to_dict() if hasattr(v,"to_dict") else v) for k,v in scope.items()}
    child_args["expected_archive_sha256"]=key
    input_path=tmp_path/"scope.json"
    input_path.write_bytes(v2._wire(child_args))
    proc=subprocess.run([sys.executable,"-I","-B","-c",CHILD,str(ROOT),str(input_path),str(root)],
                        cwd=tmp_path,capture_output=True,text=True,timeout=60,check=False)
    assert proc.returncode==0,proc.stderr
    result=json.loads(proc.stdout)
    assert result=={"archive":key,"link":out.link_sha256,"status":"replayed",
                    "prior":v2.sha256(prior),"successor":v2.sha256(out.successor_raw),"planning":False}
    assert target.read_bytes()==raw
    emit(record_testsuite_property,"restart_"+mode+"_"+backend,exact_object=True,
         independent_process=True,isolated_python=True,source_checkout_explicit=True,result=result)


@pytest.mark.parametrize("kind",("corrupt","missing","directory","link_failure","bad_digest"))
def test_storage_refuses_without_overwrite(kind,tmp_path,record_testsuite_property):
    prior,out,scope,args=fixture()
    raw,request=frame(prior,out,scope)
    key=request["expected_archive_sha256"]
    target=tmp_path/(key+".json")
    if kind=="corrupt":
        target.write_bytes(b"damaged")
        with pytest.raises(ordered.OrderedBindingError,match="archive_object_conflict"):
            archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        assert target.read_bytes()==b"damaged"
        with pytest.raises(ordered.OrderedBindingError,match="archive_digest"):
            archive.load_archive(tmp_path,expected_archive_sha256=key,**scope)
    elif kind=="missing":
        with pytest.raises(FileNotFoundError):
            archive.load_archive(tmp_path,expected_archive_sha256=key,**scope)
    elif kind=="directory":
        target.mkdir()
        with pytest.raises(ordered.OrderedBindingError,match="archive_object_type"):
            archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        assert target.is_dir()
    elif kind=="link_failure":
        with patch.object(archive.os,"link",side_effect=OSError("injected link failure")):
            with pytest.raises(OSError,match="injected link failure"):
                archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        assert not target.exists()
    else:
        with pytest.raises(ordered.OrderedBindingError,match="archive_digest"):
            archive.store_archive(tmp_path,raw,expected_archive_sha256="0"*64,**scope)
        assert not target.exists()
    assert not list(tmp_path.glob(".envelope-*"))
    emit(record_testsuite_property,"store_"+kind,refused=True,no_temp_leak=True)


@pytest.mark.parametrize("backend",r3c.BACKENDS)
@pytest.mark.parametrize("kind",("shared","reframed"))
def test_explicit_population_attempt_consistency(kind,backend,record_testsuite_property):
    prior,out,scope,args=fixture("canonical",backend)
    _,first=frame(prior,out,scope)
    if kind=="shared":
        second_out=replay.replay_envelope(**args)
        second_scope=dict(scope,expected_link_sha256=second_out.link_sha256)
        _,second=frame(prior,second_out,second_scope)
        got=archive.read_archive_population([first,second])
        assert len(got)==2 and got[0].transition.predecessor_raw==got[1].transition.predecessor_raw
        assert got[0].transition.successor_raw!=got[1].transition.successor_raw
    else:
        # A separately approved synthetic reframing from the R3d.1 finding:
        # same nested attempt, alternate original source binding.
        right=args["successor_graph"]
        q=args["query"]
        s=r3d2.scope(right,q,backend)
        other=json.loads(canonical.capture_canonical(**s))
        old=json.loads(prior)
        other["ordered_capture"]=old["ordered_capture"]
        other["ordered_capture_sha256"]=old["ordered_capture_sha256"]
        reframed=v2._wire(other)
        key=v2.sha256(reframed)
        cat=EnvelopeEvidenceCatalog([key])
        cat.admit(reframed,expected_sha256=key,mode="canonical",**s)
        new_args=dict(args,catalog=cat,predecessor_sha256=key,predecessor_graph=right)
        second_out=replay.replay_envelope(**new_args)
        second_scope=dict(scope,expected_link_sha256=second_out.link_sha256,
                          expected_predecessor_sha256=key,predecessor_graph=right)
        _,second=frame(reframed,second_out,second_scope)
        assert archive.read_archive(**first).transition.status=="replayed"
        assert archive.read_archive(**second).transition.status=="replayed"
        with pytest.raises(ordered.OrderedBindingError,match="archive_population_attempt_collision"):
            archive.read_archive_population([first,second])
    emit(record_testsuite_property,"population_"+kind+"_"+backend,
         shared_envelope_permitted=kind=="shared",reframed_attempt_refused=kind=="reframed",
         population_only=True)


def test_archive_responsibility_and_bounds():
    for path in (ROOT/"audit_engine/semantic_audit/evolution/envelope_link.py",ROOT/"audit_engine/semantic_audit/evolution/envelope_archive.py"):
        tree=ast.parse(path.read_bytes())
        imports=[n.module or "" for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)]
        assert not any(any(t in n for t in ("envelope_replay","intent_execution","reverification","propagation","memory")) for n in imports)
        calls={n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)}
        assert not calls & {"capture_analysis","capture_ordered","capture_canonical","replay_envelope","admit","execute","analyze","replace"}
    for requests in ([],[{}],iter([{}]),[{"raw":b""}]*65):
        with pytest.raises(ordered.OrderedBindingError):
            archive.read_archive_population(requests)
