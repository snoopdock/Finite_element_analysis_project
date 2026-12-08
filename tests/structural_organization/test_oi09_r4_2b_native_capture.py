"""R4.2b source contracts. Synthetic native claims are not native execution."""
import json
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import yaml

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2, SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.evolution import intent_replay as replay

ROOT=Path(__file__).resolve().parents[2]
CTX=SemanticContext()
BACKENDS=("graph-tool","snap")
MODES={"graph-tool":("graph_tool_vertex_edge_iterators","graph_tool.Graph"),
       "snap":("snap_isolated_worker_tneanet_edge_ids","snap.TNEANet (isolated CPython 3.9 worker)")}


def graph():
    return SemanticGraph(nodes=[SemanticNode("a","Module"),SemanticNode("b","Module")],
                         edges=[SemanticEdge("a","b","IMPORTS")])


def emit(record,label,value):
    record("oi09_r4_2b_"+label,json.dumps(value,sort_keys=True))


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("fault",[None,"mode","walks","metric","bool","version","projection","preservation"])
def test_native_reader_is_offline_and_strict(backend,fault,record_testsuite_property):
    g=graph();q=GraphQuery("native-claim","structural",["a"])
    # Actual NetworkX capture provides coherent fixture graph/witness/identity
    # bytes. The changed native metadata is synthetic, never a native attestation.
    source=v2.capture_analysis(g,q,backend="networkx")
    result=json.loads(source.result_bytes);receipt=json.loads(source.receipt_bytes)
    m=result["metadata"];mode,projection=MODES[backend]
    m.update(computation_backend=backend,backend_library=backend,backend_library_version="fixture-only",
             backend_projection_type=projection,backend_native_query_mode=mode,
             backend_semantic_query_preservation="native_projection_verified_against_canonical_semantic_graph")
    counts=m["backend_analysis_execution"]
    if fault=="mode": m["backend_native_query_mode"]="canonical_python_adjacency_fallback"
    if fault=="walks": counts["parity_verified_walks"]=0
    if fault=="metric": m["backend_native_query_metrics"]["native_adjacency_lookups"]+=1
    if fault=="bool": counts["walks_attempted"]=True
    if fault=="version": m["backend_library_version"]="unknown"
    if fault=="projection": m["backend_projection_fingerprint"]="bad"
    if fault=="preservation": m["backend_semantic_query_preservation"]="unknown"
    raw=v2._wire(result)
    receipt.update(backend=backend,computation_backend=backend,result_sha256=v2.sha256(raw))
    cap=v2.AnalysisCapture(source.intent_bytes,raw,v2._wire(receipt))
    cat=replay.CaptureCatalog([cap.receipt_sha256])
    with patch.object(v2,"_backend_execution_allowed",side_effect=AssertionError("reader consulted runtime")) as readiness, \
         patch.object(v2,"GraphAnalysisEngine",side_effect=AssertionError("reader computed")) as engine:
        if fault is None:
            assert cat.admit(replay.encode_bundle(cap),expected_receipt_sha256=cap.receipt_sha256,
                             predecessor_graph=g,predecessor_context=CTX)==cap.receipt_sha256
            assert len(cat)==1
        else:
            with pytest.raises(replay.CaptureAdmissionError,match="^native_evidence$"):
                cat.admit(replay.encode_bundle(cap),expected_receipt_sha256=cap.receipt_sha256,
                          predecessor_graph=g,predecessor_context=CTX)
            assert len(cat)==0
        assert readiness.call_count==engine.call_count==0
    emit(record_testsuite_property,backend+"_"+str(fault),{"synthetic":True,"admitted":fault is None,
                                                         "runtime_calls":0,"authenticated":False})


@pytest.mark.parametrize("backend",BACKENDS)
def test_unavailable_native_refusal_precedes_absence(backend,record_testsuite_property):
    g=graph();q=GraphQuery("q","structural",["a"])
    old=v2.capture_analysis(g,q)
    cat=replay.CaptureCatalog([old.receipt_sha256])
    cat.admit(replay.encode_bundle(old),expected_receipt_sha256=old.receipt_sha256,
              predecessor_graph=g,predecessor_context=CTX)
    with patch.dict("os.environ",{"AE32C_SNAP_WORKER_IMAGE":""}), \
         patch("audit_engine.semantic_audit.graph.backend.optional_backend_support.backend_available",return_value=False), \
         patch.object(v2,"GraphAnalysisEngine",side_effect=AssertionError("unexpected construction")) as engine:
        with pytest.raises(v2.IntentCaptureError,match="^backend_scope$"):
            v2.capture_analysis(g,q,backend=backend)
        link=replay.replay_capture(cat,old.receipt_sha256,predecessor_graph=g,predecessor_context=CTX,
                                   successor_graph=SemanticGraph(),successor_context=CTX,backend=backend)
        assert link.status is replay.CaptureReplayStatus.UNSUPPORTED and link.reason=="backend_scope"
        assert link.capture is None and not link.succeeded and engine.call_count==0
    emit(record_testsuite_property,backend+"_unavailable",{"engine_calls":0,"status":"unsupported"})


@pytest.mark.parametrize("backend",BACKENDS)
def test_wrong_live_backend_rejected_and_closed(backend,record_testsuite_property):
    engine=Mock()
    engine.traversal_backend=backend
    engine.traversal_engine.backend_name=backend
    with patch.object(v2,"_backend_execution_allowed",return_value=True), \
         patch.object(v2,"GraphAnalysisEngine",return_value=engine):
        with pytest.raises(v2.IntentCaptureError,match="^native_backend_binding$"):
            v2.capture_analysis(graph(),GraphQuery("q","structural",["a"]),backend=backend)
    engine.execute.assert_not_called()
    engine.close.assert_called_once_with()
    emit(record_testsuite_property,backend+"_wrong_live",{"compute_calls":0,"close_calls":1})


def test_native_installed_campaign_contract(record_testsuite_property):
    workflow=yaml.safe_load((ROOT/".github/workflows/oi09_r4_2b_installed_native.yml").read_text())
    trigger=workflow.get("on",workflow.get(True))
    assert set(trigger)=={"workflow_dispatch"}
    assert trigger["workflow_dispatch"]["inputs"]["expected_sha"]["required"] is True
    job=workflow["jobs"]["installed"]
    assert job["strategy"]["matrix"]["backend"]==list(BACKENDS)
    assert job["strategy"]["fail-fast"] is False
    body="\n".join(s.get("run","") for s in job["steps"])
    script=(ROOT/"tools/qualify_oi09_r4_2b_installed.sh").read_text()
    for marker in ('[[ "$SOURCE_SHA" == "$EXPECTED_SHA" ]]','docker build --pull','micromamba list --explicit',
                   'len(cases)==18','len(props)==18','AE32C_SNAP_WORKER_IMAGE=$IMAGE_ID'):
        assert marker in body,marker
    for marker in ("--system-site-packages","-I -m pytest","--import-mode=importlib","pip install --report",
                   'unset PYTHONPATH','python -m pip wheel --no-deps'):
        assert marker in script,marker
    assert "pip install -e" not in script
    assert any(s.get("if")=="always()" and s.get("uses","").startswith("actions/upload-artifact@") for s in job["steps"])
    emit(record_testsuite_property,"campaign_contract",{"backends":list(BACKENDS),"expected_per_backend":18})
