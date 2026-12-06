"""F2k.6D.1: live optional native environments. No fallback or fake library."""
from contextlib import contextmanager, ExitStack
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest

import test_f2k5a_reference_qualification as spec
import test_f2k5b_occurrence_observation as obs
from audit_engine.semantic_audit.graph.backend.graph_tool_adapter import GraphToolAdapter
from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import SNAPWorkerAdapter
from graph_engine.algorithms import bounded_traversal as k

ROOT,w=spec.ROOT,spec.walk
BACKEND=os.environ.get("AE46_F2K6D1_BACKEND")
PINS={
    "audit_engine/semantic_audit/graph/analysis/traversal.py":"7a78668b4c8e18375448d03381c433e32f91f7fd",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py":"1e52884f4f36625a09189f766dd0a1c969cdb842",
    "graph_engine/algorithms/bounded_traversal.py":"8c20fdca919402b10226e01467889d90967ca8d1",
    "audit_engine/semantic_audit/graph/backend/graph_tool_adapter.py":"d00e200739464bb485f09fc39229f377894a6b43",
    "audit_engine/semantic_audit/graph/backend/snap_worker_adapter.py":"df66bcf305dbcac1430c3deccedf8cefe97ea303",
    "tools/snap_worker.py":"404434fb9494f965144a8b0d908cc36499cb22e9",
    ".github/snap-worker/Dockerfile":"b91389dcc0f6afff0f5253f75c60e95f92936c19",
    ".github/environments/e85-graph-tool.yml":"9e5f47ff53078053be3ccd5a0be6a0fcd06acd39",
    ".github/environments/e85-snap-python39-requirements.txt":"a0fb902d64c160cd8339c51f9c72d6146bcdcfcb",
    "tests/structural_organization/test_f2k5a_reference_qualification.py":"1f30eb1162f5c1106409d4d853f97d22d215c364",
    "tests/structural_organization/test_f2k5b_occurrence_observation.py":"5b2bc5c4f373a48b759af2ea403957bed03ade32",
}
pytestmark=pytest.mark.skipif(BACKEND not in ("graph-tool","snap"),reason="separate native campaign")


def command(*args):
    return subprocess.check_output(args,cwd=ROOT,text=True,timeout=60).strip()


def pin():
    for path,expected in PINS.items():
        raw=(ROOT/path).read_bytes()
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==expected
    assert command("git","rev-parse","HEAD")==os.environ["AE46_SOURCE_SHA"]


def emit(record,label,value):
    record("f2k6d1_"+label,spec.wire({"backend":BACKEND,"source":os.environ["AE46_SOURCE_SHA"],
        "baseline":"224d572dcc66853437a55947ef0d5895b4685d6a",
        "baseline_report_sha256":"7ade468f4765606e7d1e411082f054b3d91c9d3e175327488f34966c5b140a42",
        "source_blobs":PINS,**value}))


@contextmanager
def engine_for(case,parity=False):
    engine=obs.ad.NativeAdapterGraphTraversalEngine(spec.build_graph(case),BACKEND,verify_parity=parity)
    adapter=engine.adapter
    try:
        assert engine._uses_native_local_adjacency is True
        assert type(adapter) is (GraphToolAdapter if BACKEND=="graph-tool" else SNAPWorkerAdapter)
        assert w._binding_policy(engine) and obs.snapshot(engine) is not None
        yield engine
    finally:
        if BACKEND=="snap":
            adapter.close()
            assert adapter._process is None


def test_environment_and_native_identity(record_testsuite_property):
    pin()
    assert sys.version_info[:2]==(3,11)
    case=spec.motif("M3")
    with engine_for(case) as engine:
        adapter=engine.adapter
        if BACKEND=="graph-tool":
            import graph_tool as gt
            assert isinstance(adapter.graph,gt.Graph)
            assert Path(gt.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
            assert str(gt.__version__).split()[0].startswith("3.9")
            details={"python":sys.version,"prefix":sys.prefix,"module":gt.__file__,
                     "library":str(gt.__version__),"native_type":str(type(adapter.graph))}
        else:
            assert adapter.is_isolated_worker and "snap" not in sys.modules
            info=adapter.worker_info
            assert info["python_version"].startswith("3.9.") and info["snap_version"]=="6.0.0"
            image_id=os.environ["AE32C_SNAP_WORKER_IMAGE_ID"]
            assert info["container_image_id"]==image_id
            identifier=Path(adapter._container_id_file).read_text().strip()
            container=json.loads(command("docker","inspect",identifier))[0]
            policy=container["HostConfig"]
            assert container["Image"]==image_id and container["Config"]["User"]=="65534:65534"
            assert policy["NetworkMode"]=="none" and policy["ReadonlyRootfs"] is True
            assert not container["Mounts"] and not policy.get("Binds")
            assert "ALL" in policy["CapDrop"] and policy["PidsLimit"]==64
            assert policy["Memory"]==policy["MemorySwap"]==512*1024*1024
            probe=("import hashlib,json,sys,snap; from importlib.metadata import version; "
                   "print(json.dumps(dict(python=sys.version.split()[0],snap=version('snap-stanford'),"
                   "module=snap.__file__,worker_sha256=hashlib.sha256(open('/opt/ae32c/snap_worker.py','rb').read()).hexdigest())))")
            image_probe=json.loads(command("docker","run","--rm","--pull=never","--network=none",
                "--read-only","--cap-drop=ALL","--security-opt=no-new-privileges","--user=65534:65534",
                "--entrypoint","python",image_id,"-I","-B","-c",probe).splitlines()[-1])
            assert image_probe["python"]==info["python_version"] and image_probe["snap"]==info["snap_version"]
            assert image_probe["worker_sha256"]==hashlib.sha256((ROOT/"tools/snap_worker.py").read_bytes()).hexdigest()
            details={"host_python":sys.version,"worker":info,"image_probe":image_probe,
                "container_id":identifier,"image_id":image_id,
                "actual_policy":{key:policy[key] for key in ("NetworkMode","ReadonlyRootfs","CapDrop","PidsLimit","Memory","MemorySwap")}}
        spec.check_math(case,obs.call(engine,case))
    if BACKEND=="snap":
        stopped=subprocess.run(["docker","inspect",identifier],capture_output=True,timeout=30)
        assert stopped.returncode!=0
        details["container_removed"]=True
    emit(record_testsuite_property,"environment",details)


def independent_ids(case,node):
    return tuple(sorted(t for t,_ in spec.incidences(replace(case,selector=None),node)))


def graph_tool_native_read(adapter,node,direction):
    native=adapter.graph
    vertex=native.vertex(adapter._index[node])
    values={}
    if direction in ("outgoing","both"):
        for edge in vertex.out_edges():
            values[int(native.edge_properties["semantic_occurrence"][edge])]=int(native.edge_index[edge])
    if direction in ("incoming","both"):
        for edge in vertex.in_edges():
            values[int(native.edge_properties["semantic_occurrence"][edge])]=int(native.edge_index[edge])
    return values


@pytest.mark.parametrize("label,case",obs.CASES,ids=[label for label,_ in obs.CASES])
def test_actual_native_delivery(label,case,record_testsuite_property):
    pin()
    with engine_for(case) as engine:
        adapter=engine.adapter
        before=obs.snapshot(engine)
        expected=obs.call(engine,case)
        expected_delta=obs.delta(before,obs.snapshot(engine))
        before=obs.snapshot(engine)
        native_before=adapter.native_adjacency_report()
        original_local=adapter.iter_adjacent_edge_occurrences
        original_admit=w._binding_admit
        original_begin=k.State.begin
        original_effect=w.EvidenceRecord.from_edge
        batches,events,pending,rpcs=[],[],[],[]
        def admit(receiver,node,rows):
            assert receiver is engine and w._binding_policy(receiver)
            result=original_admit(receiver,node,rows)
            assert result is rows and type(rows) is k.SealedRows
            tokens=tuple((k.token_at(rows,i),n) for i,(edge,n) in enumerate(rows))
            assert tokens==tuple(spec.incidences(case,node))
            assert all(engine.graph.edges[t] is e for (t,_),(e,_) in zip(tokens,rows))
            events.append(("candidates",node,tokens))
            return result
        def begin(state,token,neighbor):
            p=original_begin(state,token,neighbor)
            if p is not None:
                pending.append((state,p))
            return p
        def effect(cls,edge):
            assert len(pending)==1
            state,p=pending.pop()
            assert state.pending is p and engine.graph.edges[p.token] is edge
            value=original_effect(edge)
            events.append(("effect",p.token,value.evidence_id))
            return value
        def deliver(node,direction):
            direction=obs.enum_value(direction)
            assert direction==case.direction
            records=original_local(node,direction)
            assert type(records) is tuple
            expected_ids=independent_ids(case,node)
            assert tuple(r.occurrence_id for r in records)==expected_ids
            native_ids=graph_tool_native_read(adapter,node,direction) if BACKEND=="graph-tool" else adapter._edge_ids
            if BACKEND=="graph-tool":
                assert tuple(sorted(native_ids))==expected_ids
            for record in records:
                t=record.occurrence_id
                u,v,r,p=case.edges[t]
                assert (record.source_id,record.target_id,record.relation_type,record.attributes,record.metadata)==(u,v,r,{"variant":p},{})
                assert record.backend_edge_ref==("graph-tool" if BACKEND=="graph-tool" else "snap-worker",native_ids[t],t)
            if BACKEND=="snap":
                rpc=rpcs[-1]
                assert (rpc["node"],rpc["direction"])==(node,direction)
                assert [x["occurrence"] for x in rpc["records"]]==list(expected_ids)
                assert [x["native_edge_id"] for x in rpc["records"]]==[native_ids[t] for t in expected_ids]
            batches.append({"node":node,"ids":expected_ids,"records":[obs.record_value(r) for r in records]})
            return records
        with ExitStack() as stack:
            stack.enter_context(patch.object(adapter,"iter_adjacent_edge_occurrences",deliver))
            stack.enter_context(patch.object(w,"_binding_admit",admit))
            stack.enter_context(patch.object(k.State,"begin",begin))
            stack.enter_context(patch.object(w.EvidenceRecord,"from_edge",classmethod(effect)))
            if BACKEND=="snap":
                original_request=adapter._request
                def request(operation,**payload):
                    response=original_request(operation,**payload)
                    if operation=="adjacency":
                        rpcs.append({"request_id":str(adapter._request_counter),
                            "node":payload["node_id"],"direction":payload["direction"],
                            "records":response["records"],"metrics":dict(response["metrics"])})
                    return response
                stack.enter_context(patch.object(adapter,"_request",request))
            result=obs.call(engine,case)
        actual_delta=obs.delta(before,obs.snapshot(engine))
        native_delta=obs.delta(native_before,adapter.native_adjacency_report())
        assert not pending and result==expected and actual_delta==expected_delta
        classification=spec.check_math(case,result)
        spec.check_prefix(case,result,spec.Observation(tuple(events),(),()))
        assert [b["node"] for b in batches]==[e[1] for e in events if e[0]=="candidates"]
        assert actual_delta["native_adjacency_lookups"]==native_delta["native_adjacency_lookups"]==len(batches)
        assert actual_delta["native_edge_occurrences_read"]==native_delta["native_edge_occurrences_read"]==sum(len(b["ids"]) for b in batches)
        outgoing="outgoing_edge_iterator_lookups" if BACKEND=="graph-tool" else "outgoing_native_edge_id_lookups"
        incoming="incoming_edge_iterator_lookups" if BACKEND=="graph-tool" else "incoming_native_edge_id_lookups"
        assert native_delta[outgoing]==len(batches)*int(case.direction in ("outgoing","both"))
        assert native_delta[incoming]==len(batches)*int(case.direction in ("incoming","both"))
        assert actual_delta["queries_attempted"]==actual_delta["queries_succeeded"]==1
        assert actual_delta["queries_failed"]==actual_delta["parity_verified_queries"]==0
        if BACKEND=="snap":
            assert len(rpcs)==len(batches) and len({rpc["request_id"] for rpc in rpcs})==len(rpcs)
        engine.verify_parity=True
        assert obs.call(engine,case)==result
        assert obs.snapshot(engine)["parity_verified_queries"]==1
    emit(record_testsuite_property,"delivery_"+label,{"case":case.identity(),"math":classification,
        "events":events,"batches":batches,"delta":actual_delta,"native_delta":native_delta,
        "worker_rpc_responses":rpcs,"parity_separate":True,"noninterference":True,
        "scope":"adapter delivery plus supplementary graph-tool descriptor reads or SNAP host RPC/worker-reported metrics"})


@pytest.mark.parametrize("fault",("duplicate","missing"))
def test_native_delivery_fault(fault,record_testsuite_property):
    case=spec.motif("M3",selector=() if fault=="duplicate" else None)
    with engine_for(case,parity=True) as engine:
        expected=obs.call(engine,case)
        original=engine.adapter.iter_adjacent_edge_occurrences
        reached,admitted=[],[]
        original_admit=w._binding_admit
        def altered(node,direction):
            records=original(node,direction)
            if node=="a":
                reached.append(tuple(r.occurrence_id for r in records))
                return records+records[:1] if fault=="duplicate" else records[:-1]
            return records
        def admit(receiver,node,rows):
            assert w._binding_policy(receiver)
            value=original_admit(receiver,node,rows)
            admitted.append((receiver is engine,node,tuple(k.token_at(value,i) for i in range(len(value)))))
            return value
        before=obs.snapshot(engine)
        error=obs.projection_error(BACKEND) if fault=="duplicate" else obs.parity_error(BACKEND)
        with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",altered),patch.object(w,"_binding_admit",admit):
            with pytest.raises(error) as caught:
                obs.call(engine,case)
        delta=obs.delta(before,obs.snapshot(engine))
        assert reached==[(0,1,2)] and delta["queries_failed"]==delta["queries_attempted"]==1
        assert delta["queries_succeeded"]==delta["parity_verified_queries"]==0
        if fault=="duplicate":
            assert not admitted and delta["parity_failures"]==0
        else:
            assert admitted[0]==(True,"a",(0,1))
            assert (False,"a",(0,1,2)) in admitted and delta["parity_failures"]==1
        assert obs.call(engine,case)==expected
    emit(record_testsuite_property,"fault_"+fault,{"reached":reached,"admitted":admitted,
        "exception":str(caught.value),"delta":delta,"recovered":True,"scope":"host adapter-return injection"})
