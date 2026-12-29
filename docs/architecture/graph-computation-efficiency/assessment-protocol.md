# GCE.7 — Independent assessment on repository source graphs

Run Native Environment Supplement in assessment mode on stage1/section-uuids. Each adapter has two hosted jobs with opposite starting orders. Use a fresh dispatch for a complete set. The final job requires all ten results from that attempt, verifies hashes and source receipts, checks cross-runner result identity and writes decision.json. Keep manual G3.0.115 validation separate. Any missing or mismatched evidence blocks a decision.

## Sampling and scope

The pinned 9f08c0ade997 source supplies all 81 Python files in graph_engine and audit_engine/semantic_audit/graph. Hash every path and file before comparing observations. Use in-scope static import references, including aliases and relative imports, with one occurrence per observed import name. A second graph adds top-level function and class definitions. Imports under conditions count even if unreachable at runtime. External targets, dynamic imports and runtime call frequency are outside this model.

Rank modules by incoming import occurrences and break ties lexically. Compare one and eight sources under 160 steps and 80 visits. Include four sources under 3,000 steps and 500 visits after exploratory local trials showed no cache hits on the tighter workloads. Depth is two. Report incomplete results explicitly. The two graphs share source files and are correlated.

## Methods and decisions

Following [R1–R4](literature.md), distinguish setup, repeated work, invalidation and recovery. Each workload checks the unchanged analyzer, an existing snapshot, a new snapshot including capture, and two native variants on the same projection. Keep raw paired samples from four alternating trials after preparation. Warm measurements exclude retained storage. The new snapshot includes its own construction every time. Native variants include checks on return. Compare their read counts and SNAP pipe traffic. Record process peak RSS and separate untimed Python allocation peaks. Native allocations and worker memory are outside the Python trace.

Compare a single metadata revision and missing history against fresh capture. Check all fields, distinct identities, stale reader rejection and previous snapshot stability. Corrupt a native response, require refusal and verify the unchanged reference route as rollback. Preserve the existing 600 second bound. No automatic backend switching.

The following exploratory screening rule is a project decision set before hosted execution. Compute candidate time divided by baseline time within each pair. Require every runner median at or below 0.90, every Python peak ratio at or below 1.25 and positive read savings in every native trial to retain a mechanism for review. The peak threshold covers transient Python allocations only. Defer update adoption pending comparable memory and lifecycle evidence. Reject a result on semantic disagreement. Preserve per-runner medians and sample extrema. Two jobs per adapter cannot establish confidence intervals for production generalization. Keep production on hold even when the screen passes. Assess each workload separately without ranking libraries.

The implementation below runs in a temporary directory. The source extractor is in assessment.patch. The reconciliation code is in the gce-review job of the native supplement workflow.

```python
import hashlib, json, os, platform, random, sys
from pathlib import Path
from unittest.mock import patch
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection

def require(test, label):
    if not test:
        raise RuntimeError(label)

directory=Path(os.environ["SNAPSHOT_DIR"])
for file,digest in [("ordered_index.py","f97363c80fe5b7c7e1298a7d4229aaaaa6a3bdf6fb9c9d8c292b35ef9b33dd68"),
                    ("owned_snapshot.py","b049b974a8845c39896ab262cc9bf3ecf523b20c4b643397b8d9d689d84c76c7"), ("query_session.py","88d56264a7afac49a11f65831d2c11d9807dea4282fe4b0906550d6f30cf4fba")]:
    require(hashlib.sha256((directory/file).read_bytes()).hexdigest()==digest,file)
sys.path.insert(0,str(directory))
import owned_snapshot as model
import ordered_index
for module in (model,ordered_index):
    require(Path(module.__file__).resolve().parent==directory.resolve(),"module substitution")

seed=int(os.environ["PYTHONHASHSEED"])
rejected=[]
def deny(name,kind,fn):
    try:
        fn()
    except kind:
        rejected.append(name)
        return
    raise RuntimeError(name)

from time import perf_counter_ns as clock
import query_session as session
from audit_engine.semantic_audit.graph.queries.models import GraphQuery,QueryType
require(Path(session.__file__).resolve().parent==directory.resolve(),"session substitution")
def encode(item):
    return json.dumps(item.to_dict() if hasattr(item,"to_dict") else __import__("dataclasses").asdict(item),allow_nan=False,separators=(",",":"))

import dataclasses, importlib, resource
from collections import Counter
require(hashlib.sha256((directory/"native_session.py").read_bytes()).hexdigest()=="d71d9cd440a8facaf040c265951073e56dc32055f4c53a2a50516840b668471d","patch")
import native_session as native
require(Path(native.__file__).resolve().parent==directory.resolve(),"module substitution")
route=os.environ["ROUTE"]
module,cls,package={
    "networkx":("networkx","NetworkXAdapter","networkx"),
    "scipy":("scipy","SciPyAdapter","scipy"),
    "igraph":("igraph","IGraphAdapter","igraph"),
    "graph-tool":("graph_tool","GraphToolAdapter","graph_tool"),
    "snap":("snap_worker","SNAPWorkerAdapter",None),
}[route]
factory=getattr(importlib.import_module("audit_engine.semantic_audit.graph.backend."+module+"_adapter"),cls)
wire=Counter()
class Meter:
    def __init__(self,stream):
        self.stream=stream
    def __getattr__(self,key):
        return getattr(self.stream,key)
    def write(self,data):
        n=self.stream.write(data)
        wire["requests"]+=1
        wire["sent"]+=n
        return n
    def readline(self,*args):
        data=self.stream.readline(*args)
        wire["frames"]+=1
        wire["received"]+=len(data)
        return data

def attach(a):
    process=a._process
    require(process.poll() is None and a.worker_info["python_version"].startswith("3.9."),"live worker")
    require(a.worker_info["snap_version"]=="6.0.0" and "snap" not in sys.modules,"worker isolation")
    process.stdin=Meter(process.stdin)
    process.stdout=Meter(process.stdout)
    return process

def audit(a):
    if route=="snap":
        a.refresh_native_audit()
    nodes={}
    for row in a.iter_native_nodes():
        if route=="networkx":
            row=dict(id=row.node_id,type=row.entity_type,attributes=row.attributes,metadata=row.metadata)
        key=row["id"]
        require(key not in nodes,"duplicate node")
        nodes[key]=[row["type"],row["attributes"],row["metadata"]]
    require(set(nodes)=={n.node_id for n in g.nodes},"node membership")
    reader=native.Reader(view,None,a,False)
    for node in g.nodes:
        require(model.equal_ordered(nodes[node.node_id],model.freeze_ordered(
                [node.entity_type,node.attributes,node.metadata])),"node payload")
        for direction in TraversalDirection:
            reader.checked(node.node_id,direction)
    return reader.reads

def exercise(a,q,reuse,oracle):
    start=wire.copy()
    t=clock()
    out,stats=native.analyze(owner,view,q,a,reuse)
    elapsed=clock()-t
    require(encode(out)==oracle,"reference differential")
    stats.update(ns=elapsed,wire=dict(wire-start))
    if route=="snap":
        require(stats["wire"]["requests"]==stats["reads"] and stats["wire"]["received"]>0,"traffic")
    return stats

import statistics, tracemalloc
for filename,pin in [("delta.py","4d63f5a3e731ef183a2b7f296ea29fd0f40328cd5fa4a0084de00327378dd716"),("study.py","3983fb2f73b30aae61ea35ff37268b8f28e27cb9296a5609de71a6b5221ffa99")]:
    require(hashlib.sha256((directory/filename).read_bytes()).hexdigest()==pin,filename)
import delta,study
require(all(Path(m.__file__).resolve().parent==directory.resolve() for m in (delta,study)),"origin")

def timed(fn):
    start=clock()
    result=fn()
    return result,clock()-start

def peak(fn):
    tracemalloc.start()
    try:
        fn()
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()

def campaign(a,keys):
    if route=="snap":
        process=attach(a)
    coverage=audit(a)
    cases=[]
    for n in (1,8,4):
        q=GraphQuery("source",QueryType.IMPACT,keys[:n],
                     {"max_depth":2,"max_traversal_steps":3000 if n==4 else 160,"max_visited_nodes":500 if n==4 else 80})
        reference=lambda:session.ImpactAnalyzer(g).analyze(q)
        warm=lambda:session.analyze(owner,view,q)
        oracle=encode(reference())
        def check(fn):
            out,ns=timed(fn)
            require(encode(out)==oracle,"reference parity")
            return ns
        def cold():
            instance=model.SnapshotOwner()
            return session.analyze(instance,instance.replace(g,expected=None),q)
        check(warm)
        for flag in (False,True):
            exercise(a,q,flag,oracle)
        samples=[]
        for i in range(4):
            pair={}
            for key,fn in ([("reference",reference),("warm",warm),("cold",cold)]
                           if (i+(seed==17))%2 else [("cold",cold),("warm",warm),("reference",reference)]):
                pair[key]=check(fn)
            for flag in ((True,False) if (i+(seed==17))%2 else (False,True)):
                pair["cached" if flag else "direct"]=exercise(a,q,flag,oracle)
            x,y=pair["direct"],pair["cached"]
            require(x["reads"]==y["reads"]+y["hits"] and x["checks"]==y["checks"]>0,"read accounting")
            samples.append(pair)
        peaks={k:peak(fn) for k,fn in [
            ("reference",reference),("warm",warm),("cold",cold),
            ("direct",lambda:native.analyze(owner,view,q,a,False)),
            ("cached",lambda:native.analyze(owner,view,q,a,True))]}
        cases.append(dict(sources=n,samples=samples,peak_python_bytes=peaks,
                          oracle=hashlib.sha256(oracle.encode()).hexdigest(),
                          truncated=json.loads(oracle)["metadata"]["truncated"]))
    real=a.iter_adjacent_edge_occurrences
    def drop(*args):
        return tuple(real(*args))[1:]
    with patch.object(a,"iter_adjacent_edge_occurrences",drop):
        deny("corruption",native.ProjectionError,lambda:native.analyze(owner,view,q,a,True))
    require(encode(reference())==oracle and audit(a)==coverage,"rollback")
    details={}
    if route=="snap":
        require(a._process is process and process.poll() is None,"worker continuity")
        details=dict(worker=a.worker_info["audit_memory"]["max"],transport=dict(wire))
    return dict(cases=cases,coverage=coverage,details=details)

def updates():
    records=[]
    for history in [(0,),None]:
        for i in range(4):
            instance=delta.Owner(g,1)
            old=instance.current
            h=old.export()
            h.edges[0].metadata["revision"]=i
            advance=lambda:instance.advance(h,expected=old,dependency=1,history=history)
            rebuild=lambda:model._capture(h,2)
            if (i+(seed==17))%2:
                (v,how,rows),ns=timed(advance)
                fresh,full=timed(rebuild)
            else:
                fresh,full=timed(rebuild)
                (v,how,rows),ns=timed(advance)
            require(how==("repair" if history else "history") and v is not fresh and all(getattr(v,f.name)==getattr(fresh,f.name) for f in dataclasses.fields(v)) and old.matches(g),"invalidation")
            deny("retired",model.StaleSnapshot,lambda:instance.require_current(old))
            records.append(dict(path=how,rows=rows,advance_ns=ns,rebuild_ns=full))
    return records

reports=[]
for expanded in (False,True):
    g,digest=study.source_graph(expanded)
    require(digest=="0d1e71352c465b59db48bd17fce46a7ed004191818e2393fd2e396010df06a92","source manifest")
    degree=Counter(e.target_id for e in g.edges if e.relation_type=="IMPORTS")
    keys=sorted(degree,key=lambda k:(-degree[k],k))[:8]
    require(len(keys)==8,"sources")
    owner=model.SnapshotOwner()
    view,capture=timed(lambda:owner.replace(g,expected=None))
    a,projection=timed(lambda:factory(view.export()))
    try:
        report=campaign(a,keys)
    finally:
        if route=="snap":
            a.close()
    reports.append(dict(report,keys=keys,nodes=len(g.nodes),edges=len(g.edges),capture_ns=capture,
                        projection_ns=projection,updates=updates()))
version=importlib.import_module(package).__version__ if package else "6.0.0"
print(json.dumps(dict(route=route,version=version,seed=seed,production=False,candidate="3983fb2f73b30aae61ea35ff37268b8f28e27cb9296a5609de71a6b5221ffa99",
                      source=digest,graphs=reports,refusals=rejected,python=platform.python_version(),
                      host_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),sort_keys=True))
```
