# GCE.4 — One protected snapshot per impact request

Run Native Environment Supplement in session mode on stage1/section-uuids. The job applies the index, snapshot and session patches in temporary storage against b18dc820f6fe. The pinned ImpactAnalyzer owns source ordering, allocation, cycle analysis and evidence aggregation. The candidate uses the reference walk with snapshot incidence and one traversal fingerprint. Every walk still builds its own paths, visited set and evidence. No completed result, native structure or cross-query memo is shared.

Following [the research rationale](literature.md), distinguish immutable representation reuse from algorithmic changes. The project-specific choice is to compare each ordered walk and the final serialized analysis against a separately executed reference, including an uninstrumented control. The shared BFS kernel limits independence to the representation and orchestration under test. The probe profiles call counts separately from nine unprofiled preparation samples after the functional trials. Capture includes index construction. Preparation includes live validation, export and fingerprinting. Return requires two more typed comparisons. A synchronous exception discards the reader. Changes restored between checks and concurrent publication are outside the claim.

The two shuffles exercise parallel occurrences, loops, ownership, common dependencies, a cycle, a filtered relation and disconnected nodes. Cross 1, 4 and 16 changed entities with generous, visited-limited, step-limited and uneven budgets. Require exact agreement, saved fingerprint calls equal to walks minus one, zero per-walk adjacency builds, and refusal before release on drift or failure. Timing is descriptive only.

```python
import gc, hashlib, json, os, platform, random, sys, weakref
from pathlib import Path
from unittest.mock import patch
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.evolution.snapshots import GraphSnapshot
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

import cProfile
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

def trial(q, reuse):
    traces=[]
    cls=session._Reader if reuse else GraphTraversalEngine
    original=cls.walk
    def trace(self,*args,**kwargs):
        walk=original(self,*args,**kwargs)
        traces.append((args,kwargs,encode(walk)))
        return walk
    profile=cProfile.Profile()
    with patch.object(cls,"walk",trace):
        if reuse:
            out=profile.runcall(session.analyze,owner,view,q)
        else:
            out=profile.runcall(session.ImpactAnalyzer(g).analyze,q)
    def count(fn):
        return sum(e.callcount for e in profile.getstats() if e.code is fn.__code__)
    require(count(GraphTraversalEngine._build_adjacency)==(0 if reuse else len(traces)),"adjacency count")
    require(count(model.SnapshotOwner.require_current)==(2 if reuse else 0),"boundary checks")
    require(count(model.Snapshot.matches)==(3 if reuse else 0),"typed checks")
    require(count(model._capture)==0,"unexpected rebuild")
    return encode(out),traces,count(session.graph_fingerprint),out.metadata

metrics=[]
for n in (1,4,16):
    for v,s in ((500,3000),(n,3000),(500,n),(2*n+1,3*n+1)):
        q=query(n,v,s)
        oracle=encode(session.ImpactAnalyzer(g).analyze(q))
        a,b,c,m=trial(q,False)
        x,y,z,_=trial(q,True)
        require(oracle==a==x and b==y and len(b)>=n,"ordered differential")
        require(c-z==len(b)-1,"fingerprint delta")
        require(m["examined_edges"]<=s,"global step budget")
        metrics.append(dict(sources=n,visited=v,steps=s,walks=len(b),baseline=c,session=z,
                            truncated=m["truncated"],examined=m["examined_edges"]))
require({m["truncated"] for m in metrics}=={True,False},"budget coverage")
q=query(4)
foreign=model.SnapshotOwner().replace(g,expected=None)
deny("foreign",model.StaleSnapshot,lambda:session.analyze(owner,foreign,q))
deny("budget",ValueError,lambda:session.analyze(owner,view,query(4,3)))
def drift(graph):
    graph.get_node("31").metadata["flag"]=1
def abort():
    raise ArithmeticError("forced")
def fault(label,kind,action):
    original=session._Reader.walk
    held=[]
    def intercept(self,*args,**kwargs):
        result=original(self,*args,**kwargs)
        if not held:
            held.append(self)
            action()
        return result
    released=[]
    with patch.object(session._Reader,"walk",intercept):
        deny(label,kind,lambda:released.append(session.analyze(owner,view,q)))
    require(held and held[0].graph is None and not released,"failure cleanup")
fault("abort",ArithmeticError,abort)
fault("unvisited typed drift",model.StaleSnapshot,lambda:drift(g))
deny("entry drift",model.StaleSnapshot,lambda:session.analyze(owner,view,q))
g.get_node("31").metadata["flag"]=True
original=session.ImpactAnalyzer.analyze
def altered(self,q):
    out=original(self,q)
    drift(self.graph)
    return out
with patch.object(session.ImpactAnalyzer,"analyze",altered):
    deny("working copy",model.StaleSnapshot,lambda:session.analyze(owner,view,q))
fault("replacement",model.StaleSnapshot,lambda:owner.replace(g,expected=view))
view=owner.current
require(encode(session.analyze(owner,view,q))==encode(session.ImpactAnalyzer(g).analyze(q)),"retry")
samples=[]
for i in range(9):
    t=clock()
    working,reader=session._prepare(owner,view)
    samples.append(clock()-t)
    del working,reader
print(json.dumps(dict(seed=seed,candidate="88d56264a7afac49a11f65831d2c11d9807dea4282fe4b0906550d6f30cf4fba",production=False,python=platform.python_version(),
                      capture_ns=capture,prepare_ns=samples,metrics=metrics,refusals=rejected,
                      walks=sum(m["walks"] for m in metrics)),sort_keys=True))
```
