# GCE.3 — Snapshot ownership and immutability

[Programme](README.md) · [Snapshot candidate](snapshot.patch) · [Index dependency](index.patch) · [Findings](../../audit-engine/AE-46-S1.65-GCE3-Snapshot-Ownership.md)

## Contract

One owner manages a current generation under a single synchronous writer. Callers must stabilize ordinary input records during capture and checks. Readers hold a specific immutable view. A replacement needs the exact predecessor object. Capture first builds a detached typed witness, constructs the GCE.2 index from it and compares the live input again. Only then can it replace the current generation. Failed construction does not consume a version or displace existing readers. A retired view remains readable. Its owner rejects it for current use even if another generation has identical content.

The owner holds a strong reference to its current source so that require_current can compare all ordered content. A full comparison is still required at that boundary. The owner releases its reference on replacement or retirement. There is no global version cache. Generation numbers are local diagnostics. They grant no cross-owner or durable identity.

The candidate stores immutable tuples and private, read-only mapping proxies over separately owned dictionaries. Reads return detached records. Ordinary JSON containers are supported with string keys, finite floats, exact scalar types and list order. Cycles, unsupported values, ambiguous mapping keys and invalid records cannot enter the fast path. Reject unsupported inputs or retain the existing full verifier under its own admission policy. Never reuse a previous result as a fallback for failed admission.

## Existing contracts

[Ordered integrity](../../../graph_engine/model/snapshot_integrity.py) supplies type tags, float hex encoding and ordered comparison. The [G3.2 audit snapshot](../../../audit_engine/semantic_audit/evolution/snapshots.py) continues to sort records for audit history. Its normalization and public graph fingerprint remain unchanged. The new view preserves original positions for adjacency and evidence. See [R1 and R3](literature.md) for the read-stability motivation. This experiment makes full copies and implements neither structural sharing nor concurrent transaction isolation.

## Reproduction and limits

Run the native supplement on stage1/section-uuids in snapshot mode. For local reproduction from c31cf14c4877, apply both patches with git apply in a fresh temporary directory outside the checkout. Set SNAPSHOT_DIR to its absolute path. Save the Python block below outside the checkout. Run `PYTHONHASHSEED=17 python -B -c "$(cat /path/to/test.py)"` from the checkout root and repeat with 83. Use Python 3.12 and the repository requirements.

Compare raw incoming, outgoing and combined ordinals to independent scans. Compare complete reference walks on the original and exported graphs. These are round-trip tests using the same traversal algorithm. They establish no end-to-end speedup or public service adoption. Mutation controls exercise source, reader and owner boundaries separately. Weak references test release after garbage collection. No test establishes safety against malicious reflection, concurrent modification, or edits restored between checks. Recheck immediately before a consumer publishes and maintain exclusive source access across that decision. Production integration remains deferred.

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
                    ("owned_snapshot.py","b049b974a8845c39896ab262cc9bf3ecf523b20c4b643397b8d9d689d84c76c7")]:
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

def graph():
    alias={"items":[True,1,-0.0,0.0,None,1.25,{"z":0,"a":1}]}
    nodes=[SemanticNode(str(i),"Module",{"nested":alias},{"i":i}) for i in reversed(range(12))]
    edges=[SemanticEdge(str(i),str(i+1),"A",{"shared":alias}) for i in range(8)]
    edges += [SemanticEdge("0","0","B"),SemanticEdge("0","0","B"),
              SemanticEdge("0","1","A"),SemanticEdge("0","1","A")]
    random.Random(seed).shuffle(edges)
    return SemanticGraph(nodes,edges)

def serial(g):
    return json.dumps(g.to_dict(),sort_keys=False,allow_nan=False)

def controls():
    owner=model.SnapshotOwner()
    g=graph()
    prior=serial(g)
    view=owner.replace(g,expected=None)
    require(owner.require_current(view) is view and view.generation==1,"capture")
    historical=GraphSnapshot.capture(g)
    require([n.node_id for n in historical.nodes]==sorted(n.node_id for n in g.nodes),"audit order")
    require(serial(view.export())==prior and view.export().nodes[0].node_id=="11","preserve order")
    deny("frozen",AttributeError,lambda:setattr(view,"generation",2))
    def write(mapping):
        mapping["0"]=1
    deny("positions",TypeError,lambda:write(view._positions))
    deny("adjacency",TypeError,lambda:write(view._adjacency))
    deny("boolean ordinal",IndexError,lambda:view.occurrence(True))
    view.get_node("11").attributes["nested"]["items"][0]=1
    view.occurrence(0).metadata["x"]=1
    copy=view.export()
    copy.nodes[0].attributes.clear()
    copy.edges.clear()
    require(serial(view.export())==prior==serial(g),"export alias")
    for i,edge in enumerate(g.edges):
        require(view.occurrence(i)==edge,"edge ordinal")
    for n in g.nodes:
        key=n.node_id
        out=[i for i,e in enumerate(g.edges) if e.source_id==key]
        inc=[i for i,e in enumerate(g.edges) if e.target_id==key]
        require(view.incident(key,"outgoing")==tuple(out) and view.incident(key,"incoming")==tuple(inc)
                and view.incident(key,"both")==tuple(out+[i for i in inc if i not in out]),"incidence")
    walks=0
    for direction in (TraversalDirection.OUTGOING,TraversalDirection.INCOMING,TraversalDirection.BOTH):
        for start in ("0","4","11"):
            for steps in (2,100):
                kwargs=dict(direction=direction,max_steps=steps,max_depth=4)
                require(GraphTraversalEngine(g).walk(start,**kwargs)==GraphTraversalEngine(view.export()).walk(start,**kwargs),"parity")
                walks+=1
    items=g.nodes[0].attributes["nested"]["items"]
    for i,value,tag in [(0,1,"bool to int"),(1,True,"int to bool"),(2,0.0,"signed zero"),(5,1,"float to int"),(6,{"a":1,"z":0},"key order")]:
        old=items[i]
        items[i]=value
        deny(tag,model.StaleSnapshot,lambda:owner.require_current(view))
        items[i]=old
    for seq,label in [(g.nodes,"node order"),(g.edges,"edge order")]:
        seq.reverse()
        deny(label,model.StaleSnapshot,lambda:owner.require_current(view))
        seq.reverse()
    g.get_node("11").metadata["i"]=999
    deny("unvisited",model.StaleSnapshot,lambda:owner.require_current(view))
    g.get_node("11").metadata["i"]=11
    g.edges[0].metadata["extra"]=True
    deny("edge metadata",model.StaleSnapshot,lambda:owner.require_current(view))
    g.edges[0].metadata.clear()
    require(serial(view.export())==prior==serial(g),"reader drift")
    cycle=[]
    cycle.append(cycle)
    for name,value in [("cycle",cycle),("tuple",(1,)),("key",{1:"bad"}),("nan",float("nan")),("infinity",float("inf")),("set",{1})]:
        bad=graph()
        bad.nodes[0].metadata["bad"]=value
        deny(name,model.UnsupportedPayload,lambda:owner.replace(bad,expected=view))
        require(owner.require_current(view) is view,"failed replacement")
    for name,change in [("duplicate",lambda b:b.nodes.append(b.nodes[0])),
                        ("dangling",lambda b:b.nodes.clear())]:
        bad=graph()
        change(bad)
        deny(name,ValueError,lambda:owner.replace(bad,expected=view))
    bad=graph()
    def drift(*args):
        index=ordered_index.OrderedIndex(*args)
        bad.nodes[-1].metadata["x"]=True
        return index
    with patch.object(model,"OrderedIndex",drift):
        deny("capture drift",model.StaleSnapshot,lambda:owner.replace(bad,expected=view))
    require(owner.require_current(view) is view,"rollback")
    other=model.SnapshotOwner().replace(g,expected=None)
    deny("foreign",model.StaleSnapshot,lambda:owner.require_current(other))
    oldref=weakref.ref(view)
    items[0]=1
    new=owner.replace(g,expected=view)
    require(new.generation==2 and serial(view.export())==prior and serial(new.export())==serial(g)!=prior,"version separation")
    deny("retired reader",model.StaleSnapshot,lambda:owner.require_current(view))
    deny("stale writer",model.StaleSnapshot,lambda:owner.replace(g,expected=view))
    deny("stale retire",model.StaleSnapshot,lambda:owner.retire(expected=view))
    del view
    gc.collect()
    require(oldref() is None,"old generation retained")
    source_ref=weakref.ref(g)
    owner.retire(expected=new)
    deny("no current",model.StaleSnapshot,lambda:owner.require_current(new))
    del g
    gc.collect()
    require(source_ref() is None,"source retained")
    last=owner.replace(SemanticGraph(),expected=None)
    require(last.generation==3 and last.export().nodes==[] and new.get_node("0") is not None,"reuse")
    return walks

walks=controls()
print(json.dumps(dict(seed=seed,python=platform.python_version(),candidate="b049b974a8845c39896ab262cc9bf3ecf523b20c4b643397b8d9d689d84c76c7",
    walks=walks,refusals=rejected,retention_checked=True,production=False),sort_keys=True))
```
