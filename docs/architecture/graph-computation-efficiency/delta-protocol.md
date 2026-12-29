# GCE.6 — Conservative incremental invalidation

Run the Native Environment Supplement in adapters mode on stage1/section-uuids. The two delta jobs require the entire GCE.5a matrix to succeed. They use the frozen d99f3e18d6ff model and isolated patches. A skipped job confers no credit.

Following [R1 and R2](literature.md), keep old views immutable while investigating structural sharing. The repository-specific experiment accepts a detached next graph, the current handle, an ordered tuple of changed edge positions and a dependency token. Compare all typed records against the predecessor. Require exact agreement with the declared change list. A changed node table, changed dependency, missing history or inaccurate tuple triggers full capture. A stale base or invalid graph must fail before publication. The owner assumes a stable synchronous source and an explicit dependency token. It cannot detect unreported external dependencies.

For verified deltas, remove changed ordinals from the old endpoints and add their current positions to the new endpoints. Recompute outgoing, incoming and combined rows in canonical order, including self-loops. Share only immutable positions and unaffected tuples. Do not retain native projections, sessions, results or evidence across generations.

For each seed compare 14 targeted transitions and 24 shuffled two-edge edits to fresh capture, including all directional rows, prior view isolation and complete impact reports for 1, 4 and 16 sources. Include stale handles and failed updates. Samples separate whole advance time from fresh capture time. The operations have different preconditions. Counts measure rebuilt directional rows only. Full payload scans and a shallow map copy remain linear. No sublinear update time or end-to-end speedup is claimed.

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

import delta
require(Path(delta.__file__).resolve().parent==directory.resolve(),"module substitution")
require(hashlib.sha256((directory/"delta.py").read_bytes()).hexdigest()=="4d63f5a3e731ef183a2b7f296ea29fd0f40328cd5fa4a0084de00327378dd716","delta")
token={"schema":1,"ordered":True}
owner=delta.Owner(g,token)
metrics=[]
def advance(name,graph,history,expect,dependency=None):
    old=owner.current
    saved=old.export()
    t=clock()
    new,reason,count=owner.advance(graph,expected=old,dependency=token if dependency is None else dependency,
                                   history=history)
    elapsed=clock()-t
    t=clock()
    oracle=model._capture(graph,new.generation)
    full=clock()-t
    require(new.generation==old.generation+1 and reason==expect,name)
    require(new._ordered==oracle._ordered and new._positions==oracle._positions and
            new._adjacency==oracle._adjacency and old.matches(saved),"generation or incidence")
    if expect=="repair":
        require(count<len(new._adjacency) and new._positions is old._positions,"sharing")
        require(sum(v is old._adjacency[k] for k,v in new._adjacency.items())>=len(new._adjacency)-count,"rows")
    else:
        require(new._positions is not old._positions,"reconstruction")
    for q in (query(1),query(4,9,13),query(16)):
        require(encode(session.analyze(owner,new,q))==encode(session.ImpactAnalyzer(oracle.export()).analyze(q)),name)
    deny(name+" stale",model.StaleSnapshot,lambda:owner.require_current(old))
    metrics.append(dict(name=name,route=reason,rows=count,total=len(new._adjacency),advance_ns=elapsed,full_ns=full))

def copy():
    return owner.current.export()

advance("unchanged",copy(),(),"repair")
h=copy()
h.edges.append(SemanticEdge("20","0","IMPORTS",{"flag":True}))
last=len(h.edges)-1
advance("parallel insert",h,(last,),"repair")
h=copy()
h.edges[last].attributes["flag"]=1
advance("typed metadata",h,(last,),"repair")
h=copy()
h.edges[last]=SemanticEdge("20","0","TESTS")
advance("relation",h,(last,),"repair")
h=copy()
h.edges[last]=SemanticEdge("18","18","DEFINES")
advance("loop rewire",h,(last,),"repair")
h=copy()
h.edges.pop()
advance("tail deletion",h,(last,),"repair")
h=copy()
h.edges.pop(0)
advance("ordinal shift",h,(0,),"history")
h=copy()
h.edges[0].metadata["flag"]=True
advance("omitted edit",h,(),"history")
h=copy()
h.edges[0].metadata["flag"]=1
advance("boolean ordinal",h,(False,),"history")
advance("unknown",copy(),None,"history")
h=copy()
h.nodes[0].metadata["flag"]=1
advance("node payload",h,(),"nodes")
h=copy()
h.add_node(SemanticNode("new","Module"))
advance("node insertion",h,(),"nodes")
h=copy()
h.nodes.pop()
advance("node deletion",h,(),"nodes")
token={"schema":1,"ordered":1}
advance("dependency drift",copy(),(),"dependency")
rng=random.Random(seed)
for i in range(24):
    h=copy()
    ids=tuple(sorted(rng.sample(range(len(h.edges)),2)))
    for k in ids:
        h.edges[k]=SemanticEdge(str(rng.randrange(32)),str(rng.randrange(32)),"IMPORTS",{"iteration":i})
    advance("pair-"+str(i),h,ids,"repair")

old=owner.current
def attempt(h,base=old):
    return owner.advance(h,expected=base,dependency=token,history=(0,))
deny("foreign",model.StaleSnapshot,lambda:attempt(copy(),view))
h=copy()
h.edges[0]=SemanticEdge("missing","0","IMPORTS")
deny("dangling",ValueError,lambda:attempt(h))
h=copy()
h.nodes.append(h.nodes[0])
deny("duplicate",ValueError,lambda:attempt(h))
h=copy()
h.edges[0].metadata["invalid"]=float("nan")
deny("nonfinite",ValueError,lambda:attempt(h))
h=copy()
h.edges[0].metadata["edit"]=True
real=delta.repair
def mutate(*args):
    out=real(*args)
    h.edges[0].metadata["edit"]=1
    return out
with patch.object(delta,"repair",mutate):
    deny("capture drift",model.StaleSnapshot,lambda:attempt(h))
require(owner.require_current(old) is old,"failed update published")
owner._state[1].nodes[0].metadata["external"]=True
deny("source drift",model.StaleSnapshot,lambda:attempt(copy()))
print(json.dumps(dict(metrics=metrics,refusals=rejected,candidate="4d63f5a3e731ef183a2b7f296ea29fd0f40328cd5fa4a0084de00327378dd716",production=False,
                      seed=seed,comparisons=len(metrics)*3),sort_keys=True))
```
