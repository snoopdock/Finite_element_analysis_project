# GCE.5 — Checked native neighborhood reuse

Run Native Environment Supplement in adapters mode on stage1/section-uuids. Each route runs independently under seeds 17 and 83 against the frozen GCE.4 tree. Provisioning failures and missing libraries yield no credit. Require ten passing jobs before considering GCE.6. Retain the previous session mode for rollback.

## Hypothesis and method

Following [the programme literature](literature.md), separate projection construction, adjacency work, verification, transport and output. The project-specific hypothesis is that overlapping reverse walks can share occurrence IDs without sharing visited sets, paths or evidence. A native adapter supplies every miss. Match the exact set of native occurrence IDs with the immutable incident index and compare typed endpoints, relation and payload before admission. Preserve parallel edges and order ties by occurrence. Cache only detached IDs under node and direction for a single analysis. Apply relation filters after lookup. Both variants re-read every distinct requested neighborhood before release. Both repeat source checks. The cache cannot benefit disjoint queries. Its size is bounded by the visited directional incidence and expires even on failure.

- NetworkX uses MultiDiGraph successor and predecessor views. SciPy reads CSR rows and CSC columns with occurrence expansion. igraph uses incident edge IDs. Graph-tool uses incident edge descriptors. SNAP uses the existing isolated CPython 3.9 TNEANet worker.
- Compare all 32 node payloads and 96 directional neighborhoods before and after the campaign. Independently run the unchanged impact analyzer as the semantic oracle for every case. The BFS implementation is shared. Reverse execution order between seeds. Each seed also changes edge order, so timing differences cannot isolate order effects.
- Count the paired reads including release checks. Keep construction, preflight and postflight out of the paired totals. Include the preflight in the separate observed counter reconciliation. Reject dropped or duplicate records, Boolean occurrence IDs and a changed response on recheck. These controls alter returned records after a live native read. They do not establish resistance to arbitrary internal corruption.
- For SNAP record request bytes, response bytes, frames and calls on live pipes after initialization, with separate paired deltas. Record worker memory, require worker continuity, close it and repeat the projection audit on a new process. Initialization and restart costs are reported separately from pipe counts. Host peak RSS covers the process lifetime.
- Require identical serialized impact outputs including truncation. No fallback or backend ranking. This is an adapter experiment outside production. It does not replace full projection verification in the service. Timing, memory and generalization require independent GCE.7 evidence.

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

nodes=[SemanticNode(str(i),"Module",{},{"flag":True}) for i in range(32)]
edges=[SemanticEdge("20",str(i),"IMPORTS",{"order":i}) for i in range(16)]
edges.extend(SemanticEdge(a,b,r,{"ordinal":i}) for i,(a,b,r) in enumerate([
    ("20","0","IMPORTS"),("0","0","DEFINES"),("0","18","IMPLEMENTS"),
    ("19","18","TESTS"),("21","20","CALLS"),("20","21","DEPENDS_ON"),
    ("0","20","IMPORTS"),("21","21","IMPORTS"),("22","20","IGNORED")]))
random.Random(seed).shuffle(edges)
g=SemanticGraph(nodes,edges)
owner=model.SnapshotOwner()
t=clock()
view=owner.replace(g,expected=None)
capture=clock()-t

def query(n,v=500,s=3000):
    return GraphQuery("q",QueryType.IMPACT,[str(i) for i in reversed(range(n))],
                      {"max_visited_nodes":v,"max_traversal_steps":s})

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

def corrupt(a,label,transform,late=False):
    real=a.iter_adjacent_edge_occurrences
    seen=set()
    def altered(node,direction):
        rows=list(real(node,direction))
        key=(node,direction)
        if rows and (not late or key in seen):
            return transform(rows)
        seen.add(key)
        return rows
    with patch.object(a,"iter_adjacent_edge_occurrences",altered):
        deny(label,native.ProjectionError,lambda:native.analyze(owner,view,query(4),a,True))

def run(a):
    info={}
    if route=="snap":
        process=attach(a)
    before=a.native_adjacency_report()["native_adjacency_lookups"] if route!="networkx" else 0
    calls=Counter()
    original=a.iter_adjacent_edge_occurrences
    def counted(node,direction):
        calls[direction.value]+=1
        return original(node,direction)
    a.iter_adjacent_edge_occurrences=counted
    start=clock()
    coverage=audit(a)
    info["audit_ns"]=clock()-start
    cases=[]
    for n,v,s in [(1,500,3000),(4,500,3000),(16,500,3000),(4,9,13),(16,16,16)]:
        q=query(n,v,s)
        oracle=encode(session.ImpactAnalyzer(g).analyze(q))
        pair={}
        for reuse in ([False,True] if seed==17 else [True,False]):
            pair["cached" if reuse else "direct"]=exercise(a,q,reuse,oracle)
        direct,cached=pair["direct"],pair["cached"]
        require(direct["reads"]==cached["reads"]+cached["hits"] and
                direct["checks"]==cached["checks"]>0 and cached["reads"]==2*cached["checks"],"accounting")
        cases.append(dict(sources=n,visited=v,steps=s,**pair))
    require(sum(c["cached"]["hits"] for c in cases)>0,"no reuse exercised")
    total=coverage+sum(c[k]["reads"] for c in cases for k in ("direct","cached"))
    require(sum(calls.values())==total,"observed calls")
    info["observed"]=dict(calls)
    if route!="networkx":
        report=a.native_adjacency_report()
        require(report["native_adjacency_lookups"]-before==total,"native counter mismatch")
        info["counters"]=report
    else:
        require(type(a.graph).__name__=="MultiDiGraph","native graph")
    corrupt(a,"missing",lambda rows:rows[1:])
    corrupt(a,"duplicate",lambda rows:rows+rows[:1])
    corrupt(a,"boolean ordinal",lambda rows:[dataclasses.replace(rows[0],occurrence_id=True)]+rows[1:])
    corrupt(a,"late payload",lambda rows:[dataclasses.replace(rows[0],metadata={"changed":True})]+rows[1:],True)
    require(audit(a)==coverage,"postflight")
    if route=="snap":
        require(a._process is process and process.poll() is None,"worker continuity")
        info.update(worker=a.worker_info,traffic=dict(wire),unexpected_restarts=0)
        require(a.worker_info["audit_memory"]["max"]["peak_rss_bytes"]>0,"worker memory")
    return dict(info,coverage=coverage,cases=cases,total=total)

start=clock()
a=factory(view.export())
projection=clock()-start
try:
    result=run(a)
finally:
    if route=="snap":
        previous=a._process
        a.close()
        require(previous.poll() is not None,"worker exit")
if route=="snap":
    t=clock()
    second=factory(view.export())
    try:
        result["restart_ns"]=clock()-t
        require(second._process is not previous,"fresh worker")
        mark=wire.copy()
        attach(second)
        require(audit(second)==result["coverage"],"restart replay")
        result["replay_traffic"]=dict(wire-mark)
        result["planned_restarts"]=1
    finally:
        second.close()
owner.require_current(view)
version=importlib.import_module(package).__version__ if package else "6.0.0"
print(json.dumps(dict(result,route=route,version=version,seed=seed,production=False,candidate="d71d9cd440a8facaf040c265951073e56dc32055f4c53a2a50516840b668471d",
                      capture_ns=capture,projection_ns=projection,refusals=rejected,
                      host_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),sort_keys=True))
```
