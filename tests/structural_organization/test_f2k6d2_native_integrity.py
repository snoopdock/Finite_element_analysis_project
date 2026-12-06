"""F2k.6D.2 — real native operation forwarding and live worker fault controls.

Only dedicated optional-native environments. The derived worker image uses
the original production worker file, not a substitute protocol implementation.
Observation is at Python/native binding boundaries, not compiled instructions.
"""
from contextlib import contextmanager, ExitStack
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import uuid
from unittest.mock import patch

import pytest

import test_f2k6d1_optional_native as prior
from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import (
    SNAPWorkerProtocolError, SNAPWorkerTimeoutError,
)

ROOT,w,k,obs,spec=prior.ROOT,prior.w,prior.k,prior.obs,prior.spec
BACKEND=prior.BACKEND
pytestmark=pytest.mark.skipif(BACKEND not in ("graph-tool","snap"),reason="separate native campaign")
BASE="d3abb19ce18216373ab8d49b6b0bef0cae3c7136"
ARCHIVES={"central":"c92ab99e43201800e3aa39eff66cd155cc980cdb2e58b4c6c6598ebfff30a667",
          "graph-tool":"6ca53ff22567d9ddf4d958fd625aacebe73ed3e0a8e5ce4d46f60a73a9acce89",
          "snap":"04bffa8409a395ae9bf041c700f0ccb605fc270a9e469a325c1121c86448c746"}

# Executed only in a disposable image derived from the production image.
# Real native calls return their original values. No fake SNAP module.
WRAPPER=r'''
import hashlib,json,os,runpy,sys,time
from importlib.metadata import version
import snap
path="/opt/ae32c/snap_worker.py"
module=runpy.run_path(path)
state=module["main"].__globals__
original_handle,original_write=state["_handle"],state["_write"]
mode=os.environ.get("AE46_F2K6D2_MODE","observe")
# SNAP may expose the graph through a native smart-pointer wrapper.
# Calibrate against the real installed factory, not a class-name substring.
native_type=type(snap.TNEANet.New())
active=None
def log(kind,**values):
    print("F2K6D2 "+json.dumps(dict(kind=kind,**values),sort_keys=True),
          file=sys.stderr,flush=True)
log("identity",worker_sha256=hashlib.sha256(open(path,"rb").read()).hexdigest(),
    version=version("snap-stanford"),python=sys.version.split()[0],mode=mode,
    factory_type=str(native_type))
class Descriptor:
    def __init__(self,real,names):
        self.real,self.names=real,names
    def __getattr__(self,name):
        actual=getattr(self.real,name)
        if name not in self.names:
            return actual
        def call(*args):
            value=actual(*args)
            active["calls"].append([name,list(args),int(value)])
            return value
        return call
class Graph:
    def __init__(self,real):
        self.real=real
    def __getattr__(self,name):
        return getattr(self.real,name)
    def GetNI(self,ident):
        node=self.real.GetNI(ident)
        active["calls"].append(["GetNI",int(ident),str(type(node))])
        return Descriptor(node,("GetOutDeg","GetInDeg","GetOutEId","GetInEId"))
    def GetEI(self,ident):
        edge=self.real.GetEI(ident)
        active["calls"].append(["GetEI",int(ident),str(type(edge))])
        return Descriptor(edge,("GetSrcNId","GetDstNId"))
    def GetIntAttrIndDatE(self,ident,column):
        value=self.real.GetIntAttrIndDatE(ident,column)
        active["calls"].append(["GetIntAttrIndDatE",int(ident),int(column),int(value)])
        return value
def handle(message):
    global active
    if message["operation"]!="adjacency":
        return original_handle(message)
    real=state["_GRAPH"]
    assert real is not None and type(real) is native_type
    active={"request_id":message["request_id"],"node":message["node_id"],
            "direction":message["direction"],"calls":[],"pages":[],"native_type":str(type(real))}
    state["_GRAPH"]=Graph(real)
    try:
        if mode in ("native_occurrence","native_slot"):
            eid=state["_OCCURRENCE_TO_EDGE_ID"][0]
            attribute="semantic_occurrence" if mode=="native_occurrence" else "semantic_record"
            column=state["_EDGE_OCCURRENCE_COLUMN"] if mode=="native_occurrence" else state["_EDGE_RECORD_COLUMN"]
            before=int(real.GetIntAttrIndDatE(eid,column))
            real.AddIntAttrDatE(eid,1,attribute)
            after=int(real.GetIntAttrIndDatE(eid,column))
            assert before==0 and after==1
            log("fault",mode=mode,request_id=active["request_id"],eid=eid,column=column,before=before,after=after)
        return original_handle(message)
    except BaseException as exc:
        log("worker_exception",request_id=active["request_id"],error=str(exc),calls=active["calls"])
        raise
    finally:
        state["_GRAPH"]=real
        log("trace",**active)
        active=None
def write(raw):
    if active is None:
        return original_write(raw)
    frame=json.loads(raw)
    status=frame["status"]
    if status=="page":
        payload=frame["result"]
        active["pages"].append({"offset":payload["offset"],"records":[r["occurrence"] for r in payload["records"]]})
        if len(active["pages"])==1:
            if mode in ("wrong_id","bad_offset","bad_json","eof","timeout"):
                log("fault",mode=mode,request_id=active["request_id"],calls=active["calls"],pages=active["pages"])
                if mode=="wrong_id":
                    frame["request_id"]="not-the-request"
                elif mode=="bad_offset":
                    payload["offset"]+=1
                elif mode=="bad_json":
                    return original_write(b"{\n")
                elif mode in ("eof","timeout"):
                    original_write(raw)
                    if mode=="eof":
                        os._exit(0)
                    time.sleep(60)
                    return
                return original_write(state["_record_bytes"](frame)+b"\n")
    elif status=="ok" and mode=="bad_count":
        log("fault",mode=mode,request_id=active["request_id"],calls=active["calls"],pages=active["pages"])
        frame["result"]["counts"]["records"]+=1
        return original_write(state["_record_bytes"](frame)+b"\n")
    return original_write(raw)
state["_handle"],state["_write"]=handle,write
raise SystemExit(module["main"]())
'''


def emit(record,label,value):
    record("f2k6d2_"+label,spec.wire({"backend":BACKEND,"source":os.environ["AE46_SOURCE_SHA"],
        "baseline":BASE,"baseline_archives":ARCHIVES,**value}))


def expected_raw(case,node,direction):
    # Independent from native mapping and from eligible-incidence sorter.
    pos=0 if direction=="outgoing" else 1
    return [t for t,e in enumerate(case.edges) if e[pos]==node]


def inspect_id(tag):
    return prior.command("docker","image","inspect",tag,"--format","{{.Id}}")


@pytest.fixture(scope="module")
def worker_image(tmp_path_factory):
    assert BACKEND=="snap"
    base=os.environ["AE32C_SNAP_WORKER_IMAGE"]
    base_id=inspect_id(base)
    assert base_id==os.environ["AE32C_SNAP_WORKER_IMAGE_ID"]
    folder=tmp_path_factory.mktemp("f2k6d2-worker")
    tag="ae46-f2k6d2:"+uuid.uuid4().hex[:12]
    (folder/"observer.py").write_text(WRAPPER,encoding="utf-8")
    (folder/"Dockerfile").write_text(
        "FROM "+base+"\nCOPY observer.py /opt/ae32c/f2k6d2_observer.py\n"
        'ENTRYPOINT ["python","-I","-B","/opt/ae32c/f2k6d2_observer.py"]\n',encoding="utf-8")
    try:
        subprocess.run(["docker","build","--pull=false","--network=none","-t",tag,str(folder)],
                       check=True,timeout=180)
        assert inspect_id(base)==base_id
        yield {"tag":tag,"id":inspect_id(tag),"base_id":base_id,
               "observer_sha256":hashlib.sha256(WRAPPER.encode()).hexdigest()}
    finally:
        subprocess.run(["docker","image","rm","--force",tag],capture_output=True,timeout=20,check=False)


def removed(cid):
    deadline=time.monotonic()+10
    while time.monotonic()<deadline:
        result=subprocess.run(["docker","inspect",cid],capture_output=True,timeout=5)
        if result.returncode!=0:
            return
        time.sleep(.1)
    raise AssertionError("worker container remains: "+cid)


@contextmanager
def observed_worker(case,image,mode,trace_path):
    actual=subprocess.Popen
    with trace_path.open("wb") as stream:
        def launch(args,*a,**kw):
            if isinstance(args,list) and args[1:3]==["run","--rm"] and args[-1]==image["tag"]:
                args=args[:-1]+["--env","AE46_F2K6D2_MODE="+mode,args[-1]]
                assert kw["stderr"]==subprocess.DEVNULL
                kw["stderr"]=stream
            return actual(args,*a,**kw)
        # Only the actual docker invocation is altered: test image, mode,
        # stderr capture. Production host protocol and isolation flags remain.
        with patch.dict(os.environ,{"AE32C_SNAP_WORKER_IMAGE":image["tag"],
                                    "AE32C_SNAP_WORKER_IMAGE_ID":image["id"]}),patch.object(subprocess,"Popen",launch):
            with prior.engine_for(case,parity=False) as engine:
                adapter=engine.adapter
                cid=Path(adapter._container_id_file).read_text().strip()
                runtime=json.loads(prior.command("docker","inspect",cid))[0]
                assert runtime["Image"]==image["id"]
                assert runtime["HostConfig"]["NetworkMode"]=="none"
                assert runtime["HostConfig"]["ReadonlyRootfs"] is True
                assert not runtime["Mounts"]
                yield engine,cid
    removed(cid)


def read_trace(path,mode):
    rows=[json.loads(line[len("F2K6D2 "):]) for line in path.read_text(encoding="utf-8").splitlines()
          if line.startswith("F2K6D2 ")]
    identities=[r for r in rows if r["kind"]=="identity"]
    assert len(identities)==1
    ident=identities[0]
    assert ident["mode"]==mode and ident["version"]=="6.0.0" and ident["python"].startswith("3.9.")
    assert ident["worker_sha256"]==hashlib.sha256((ROOT/"tools/snap_worker.py").read_bytes()).hexdigest()
    return rows


def observed_walk(engine,case,local):
    adapter=engine.adapter
    events,pending=[],[]
    actual_admit,actual_begin,actual_effect=w._binding_admit,k.State.begin,w.EvidenceRecord.from_edge
    def admit(receiver,node,rows):
        assert receiver is engine and w._binding_policy(receiver)
        result=actual_admit(receiver,node,rows)
        assert result is rows and type(rows) is k.SealedRows
        tokens=tuple((k.token_at(rows,i),n) for i,(edge,n) in enumerate(rows))
        assert tokens==tuple(spec.incidences(case,node))
        assert all(engine.graph.edges[t] is edge for (t,_),(edge,_) in zip(tokens,rows))
        events.append(("candidates",node,tokens))
        return result
    def begin(state,token,neighbor):
        p=actual_begin(state,token,neighbor)
        if p is not None:
            pending.append((state,p))
        return p
    def effect(cls,edge):
        assert len(pending)==1
        state,p=pending.pop()
        assert state.pending is p and engine.graph.edges[p.token] is edge
        value=actual_effect(edge)
        events.append(("effect",p.token,value.evidence_id))
        return value
    with patch.object(adapter,"iter_adjacent_edge_occurrences",local),patch.object(
        w,"_binding_admit",admit),patch.object(k.State,"begin",begin),patch.object(
        w.EvidenceRecord,"from_edge",classmethod(effect)):
        result=obs.call(engine,case)
    assert not pending and w._binding_policy(engine)
    spec.check_math(case,result)
    spec.check_prefix(case,result,spec.Observation(tuple(events),(),()))
    return result,events


def record_batch(case,node,records):
    assert type(records) is tuple
    assert tuple(r.occurrence_id for r in records)==prior.independent_ids(case,node)
    for record in records:
        u,v,r,p=case.edges[record.occurrence_id]
        assert (record.source_id,record.target_id,record.relation_type,record.attributes,record.metadata)==(u,v,r,{"variant":p},{})
    return [obs.record_value(r) for r in records]


def graph_tool_trace(case):
    with prior.engine_for(case) as engine:
        adapter=engine.adapter
        expected=obs.call(engine,case)
        native=adapter.graph
        actual=adapter.iter_adjacent_edge_occurrences
        batches=[]
        class Vertex:
            def __init__(self,real,calls):
                self.real,self.calls=real,calls
            def scan(self,name):
                source=getattr(self.real,name)()
                row=[name,[]]
                self.calls.append(row)
                for edge in source:
                    row[1].append((int(native.edge_properties["semantic_occurrence"][edge]),
                        int(native.edge_index[edge]),int(edge.source()),int(edge.target())))
                    yield edge
            def out_edges(self):
                return self.scan("out_edges")
            def in_edges(self):
                return self.scan("in_edges")
        class Graph:
            def __init__(self,calls):
                self.calls=calls
            def __getattr__(self,name):
                return getattr(native,name)
            def vertex(self,idx):
                vertex=native.vertex(idx)
                self.calls.append(["vertex",int(vertex)])
                return Vertex(vertex,self.calls)
        def local(node,direction):
            direction=obs.enum_value(direction)
            calls=[]
            with patch.object(adapter,"graph",Graph(calls)):
                records=actual(node,direction)
            assert adapter.graph is native
            batch=record_batch(case,node,records)
            assert calls[0]==["vertex",adapter._index[node]]
            directions=("outgoing","incoming") if direction=="both" else (direction,)
            assert [r[0] for r in calls[1:]]==["out_edges" if d=="outgoing" else "in_edges" for d in directions]
            mapped={}
            for d,(_,raw) in zip(directions,calls[1:]):
                assert sorted(row[0] for row in raw)==expected_raw(case,node,d)
                for t,native_id,u,v in raw:
                    a,b,_,_=case.edges[t]
                    assert (u,v)==(adapter._index[a],adapter._index[b])
                    assert t not in mapped or mapped[t]==native_id
                    mapped[t]=native_id
            assert all(r.backend_edge_ref==("graph-tool",mapped[r.occurrence_id],r.occurrence_id) for r in records)
            batches.append({"node":node,"calls":calls,"records":batch})
            return records
        before=obs.snapshot(engine)
        result,events=observed_walk(engine,case,local)
        delta=obs.delta(before,obs.snapshot(engine))
        assert result==expected and len(batches)==delta["native_adjacency_lookups"]
        assert [r["node"] for r in batches]==[e[1] for e in events if e[0]=="candidates"]
        return {"actual_calls":batches,"events":events,"delta":delta,
                "same_public_result":True,"scope":"real vertex iterators forwarded; supplementary descriptor property reads"}


def snap_trace(case,image,trace_path):
    with prior.engine_for(case) as baseline:
        before=obs.snapshot(baseline)
        expected=obs.call(baseline,case)
        expected_delta=obs.delta(before,obs.snapshot(baseline))
    with observed_worker(case,image,"observe",trace_path) as (engine,cid):
        adapter=engine.adapter
        actual=adapter.iter_adjacent_edge_occurrences
        batches=[]
        def local(node,direction):
            records=actual(node,direction)
            batches.append({"node":node,"direction":obs.enum_value(direction),
                "request_id":str(adapter._request_counter),"records":record_batch(case,node,records)})
            return records
        before=obs.snapshot(engine)
        result,events=observed_walk(engine,case,local)
        delta=obs.delta(before,obs.snapshot(engine))
        mapping=dict(adapter._edge_ids)
        node_map=dict(adapter._index)
        columns=dict(adapter.worker_info["native_attribute_columns"])
        assert result==expected and delta==expected_delta
    rows=read_trace(trace_path,"observe")
    traces=[r for r in rows if r["kind"]=="trace"]
    assert len(traces)==len(batches)==delta["native_adjacency_lookups"]
    assert [b["node"] for b in batches]==[e[1] for e in events if e[0]=="candidates"]
    for row,batch in zip(traces,batches):
        node,direction=batch["node"],batch["direction"]
        assert (row["request_id"],row["node"],row["direction"])==(batch["request_id"],node,direction)
        calls=row["calls"]
        assert calls[0][0:2]==["GetNI",node_map[node]] and row["native_type"]==rows[0]["factory_type"]
        cursor=1
        directions=("outgoing","incoming") if direction=="both" else (direction,)
        for d in directions:
            name="Out" if d=="outgoing" else "In"
            ids=expected_raw(case,node,d)
            assert calls[cursor]==["Get"+name+"Deg",[],len(ids)]
            cursor+=1
            chunk=calls[cursor:cursor+len(ids)]
            assert [r[:2] for r in chunk]==[["Get"+name+"EId",[i]] for i in range(len(ids))]
            assert sorted(r[2] for r in chunk)==sorted(mapping[t] for t in ids)
            cursor+=len(ids)
        ids=prior.independent_ids(case,node)
        # Worker sorts by native ID, which is independently audited on host.
        ordered=sorted(ids,key=mapping.__getitem__)
        for t in ordered:
            eid=mapping[t]
            u,v,_,_=case.edges[t]
            assert calls[cursor:cursor+2]==[
                ["GetIntAttrIndDatE",eid,columns["edge_occurrence"],t],
                ["GetIntAttrIndDatE",eid,columns["edge_record"],t]]
            assert calls[cursor+2][0:2]==["GetEI",eid]
            assert calls[cursor+3:cursor+5]==[
                ["GetSrcNId",[],node_map[u]],["GetDstNId",[],node_map[v]]]
            cursor+=5
        assert cursor==len(calls)
        assert [r for page in row["pages"] for r in page["records"]]==ordered
        offset=0
        for page in row["pages"]:
            assert page["offset"]==offset
            offset+=len(page["records"])
        assert offset==len(ids)
        assert all(tuple(r[-1])==("snap-worker",mapping[r[0]],r[0]) for r in batch["records"])
    return {"actual_calls":traces,"host_batches":batches,"events":events,"delta":delta,
        "image":image,"container_id":cid,"identity":rows[0],"container_removed":True,
        "same_public_result":True,"scope":"real SNAP binding calls observed in test-derived worker process"}


@pytest.mark.parametrize("label,case",obs.CASES,ids=[label for label,_ in obs.CASES])
def test_actual_native_operation_trace(label,case,request,tmp_path,record_testsuite_property):
    prior.pin()
    value=graph_tool_trace(case) if BACKEND=="graph-tool" else snap_trace(
        case,request.getfixturevalue("worker_image"),tmp_path/"worker.stderr")
    emit(record_testsuite_property,"trace_"+label,value)


def graph_tool_fault(mode):
    case=spec.motif("M3")
    with prior.engine_for(case,parity=True) as engine:
        expected=obs.call(engine,case)
        adapter=engine.adapter
        actual=adapter.iter_adjacent_edge_occurrences
        reached=[]
        name="semantic_occurrence" if mode=="native_occurrence" else "relation"
        reason="graph_tool_semantic_occurrence_property_mismatch" if mode=="native_occurrence" else "native_edge_projection_semantic_mismatch"
        def local(node,direction):
            assert node=="a"
            graph=adapter.graph
            edge=next(e for e in graph.edges() if int(graph.edge_properties["semantic_occurrence"][e])==0)
            prop=graph.edge_properties[name]
            previous=prop[edge]
            try:
                prop[edge]=1 if mode=="native_occurrence" else "X"
                assert prop[edge]!=previous
                reached.append((name,str(previous),str(prop[edge])))
                return actual(node,direction)
            finally:
                prop[edge]=previous
        before=obs.snapshot(engine)
        with patch.object(adapter,"iter_adjacent_edge_occurrences",local),patch.object(
                k.State,"begin",side_effect=AssertionError("examination reached")) as begin:
            with pytest.raises(obs.projection_error(BACKEND),match="^"+reason+"$"):
                obs.call(engine,case)
        assert begin.call_count==0 and len(reached)==1
        delta=obs.delta(before,obs.snapshot(engine))
        assert delta["queries_attempted"]==delta["queries_failed"]==1
        assert delta["queries_succeeded"]==delta["parity_verified_queries"]==0
        assert obs.call(engine,case)==expected
        return {"reached":reached,"delta":delta,"recovered":True,"examined":0}


FAULTS={
    "wrong_id":("snap_worker_response_id_mismatch",0),
    "bad_offset":("snap_worker_response_page_invalid",0),
    "bad_json":("snap_worker_response_not_valid_json",0),
    "bad_count":("snap_worker_response_count_commitment_mismatch",1),
    "eof":("snap_worker_terminated_without_response:",1),
    "timeout":("snap_worker_request_timeout:adjacency:",1),
    "native_occurrence":("snap_worker_error:native_edge_occurrence_attribute_mismatch",0),
    "native_slot":("snap_worker_error:native_edge_record_slot_mismatch",0),
}


def snap_fault(mode,image,trace_path):
    case=spec.motif("M3")
    with prior.engine_for(case,parity=True) as baseline:
        expected=obs.call(baseline,case)
    reason,pages=FAULTS[mode]
    with observed_worker(case,image,mode,trace_path) as (engine,cid):
        adapter=engine.adapter
        process=adapter._process
        state_dir=Path(adapter._container_state_dir)
        actual=adapter._request
        reached=[]
        def request(operation,**payload):
            if operation!="adjacency":
                return actual(operation,**payload)
            before=adapter._transport_metrics["response_pages"]
            request_id=str(adapter._request_counter+1)
            started=time.monotonic()
            try:
                if mode=="timeout":
                    return actual(operation,timeout_seconds=3,**payload)
                return actual(operation,**payload)
            except SNAPWorkerProtocolError as exc:
                reached.append({"request_id":request_id,"pages":adapter._transport_metrics["response_pages"]-before,
                    "elapsed_seconds":time.monotonic()-started,"error":str(exc)})
                raise
        before=obs.snapshot(engine)
        error=SNAPWorkerTimeoutError if mode=="timeout" else SNAPWorkerProtocolError
        with patch.object(adapter,"_request",request),patch.object(
                k.State,"begin",side_effect=AssertionError("examination reached")) as begin:
            with pytest.raises(error,match="^"+reason):
                obs.call(engine,case)
        assert begin.call_count==0 and len(reached)==1 and reached[0]["pages"]==pages
        if mode=="timeout":
            assert reached[0]["elapsed_seconds"]<15
        delta=obs.delta(before,obs.snapshot(engine))
        assert delta["queries_attempted"]==delta["queries_failed"]==1
        assert delta["queries_succeeded"]==delta["parity_verified_queries"]==0
        assert adapter._process is None and process.poll() is not None
        assert process.stdin.closed and process.stdout.closed and not state_dir.exists()
        with pytest.raises(SNAPWorkerProtocolError,match="^snap_worker_process_not_running$"):
            adapter._request("metrics")
    rows=read_trace(trace_path,mode)
    faults=[r for r in rows if r["kind"]=="fault"]
    assert len(faults)==1 and faults[0]["mode"]==mode and faults[0]["request_id"]==reached[0]["request_id"]
    if mode.startswith("native_"):
        assert faults[0]["before"]==0 and faults[0]["after"]==1
        assert any(r["kind"]=="worker_exception" and r["error"] in reason for r in rows)
    else:
        assert faults[0]["pages"][0]["records"]==[0,1,2]
    with prior.engine_for(case,parity=True) as recovered:
        assert obs.call(recovered,case)==expected
    return {"worker_fault":faults[0],"worker_trace":rows,"host_failure":reached[0],
        "delta":delta,"image":image,"container_id":cid,"container_removed":True,
        "old_process_not_reusable":True,"fresh_production_recovered":True,"examined":0}


@pytest.mark.parametrize("mode",("native_occurrence","native_relation") if BACKEND=="graph-tool" else tuple(FAULTS))
def test_reached_native_integrity_fault(mode,request,tmp_path,record_testsuite_property):
    prior.pin()
    value=graph_tool_fault(mode) if BACKEND=="graph-tool" else snap_fault(
        mode,request.getfixturevalue("worker_image"),tmp_path/"worker.stderr")
    emit(record_testsuite_property,"fault_"+mode,value)


if BACKEND=="snap":
    def test_actual_multipage_stream(worker_image,tmp_path,record_testsuite_property):
        prior.pin()
        case=spec.Case("P6D2","multipage",("a","b"),
            tuple(("a","b","R",i) for i in range(1025)),"a",K=1)
        result=snap_trace(case,worker_image,tmp_path/"worker.stderr")
        assert len(result["actual_calls"])==1
        pages=result["actual_calls"][0]["pages"]
        assert [len(p["records"]) for p in pages]==[1024,1]
        assert [p["offset"] for p in pages]==[0,1024]
        assert result["delta"]["native_edge_occurrences_read"]==1025
        assert sum(e[0]=="effect" for e in result["events"])==1
        emit(record_testsuite_property,"multipage",result)
