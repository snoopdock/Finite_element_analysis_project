# GCE.2 — Canonical indexing experiment

[Programme](README.md) · [Candidate](index.patch) · [Results and decisions](../../audit-engine/AE-46-S1.64-GCE2-Canonical-Graph-Indexing.md)

The candidate is a temporary neutral module outside the checkout. It retains ordered records, maps node IDs to positions and maps source and target IDs to immutable tuples of occurrence ordinals. It copies ordinary graph records on entry and on public retrieval. The build reuses the canonical validation rules for duplicate IDs and missing endpoints. Restrict inputs to ordinary string IDs and JSON-like payloads. Treat this as a synchronous detached generation. Rebuild explicitly after a source edit.

## Method

Run the stage1 native supplement in index mode. Two jobs use seeds 17 and 83. Each checks out 4f240b20ecf5, applies the patch to an empty temporary directory and runs the code below against the existing reference implementation. The workflow pins the patch, document, extracted code and resulting module. For local reproduction from that same source, save the block outside the checkout as test.py, set INDEX_MODULE to the absolute path of the patched ordered_index.py, set PYTHONHASHSEED before interpreter startup and run `python -B -c "$(cat /path/to/test.py)"` from the checkout root with the repository requirements installed.

The independent edge oracle scans input positions directly. The traversal bridge replaces adjacency selection only. Both implementations share scheduling, evidence construction and fingerprint code, so these comparisons test provider equivalence. The bridge exports ordinary rows through the existing subclass fallback. Explicit ordinal comparisons independently protect identical parallel edges. A production integration must qualify the private token lane separately.

Vary chain, hub and mixed directed graphs with cycles, duplicate payloads and self-loops. The seeds vary mixed topology. Cross three starting vertices, three directions, two relation policies and four depth or budget combinations. Require equality of complete traversal results. Serialize controls to distinguish Boolean and integer mutations. Invalid construction must raise, while the original detached generation must survive changes to the caller and to retrieved copies.

Scaling probes query every ID in insertion order and one missing key. Count comparisons in a separate linear oracle and requests to the indexed interface. These units differ. No time ratio follows. Each storage pair gives current and peak bytes from tracemalloc during construction, excluding fixture creation. The baseline uses a detached copy. Differences include copy strategy, container overhead and allocation behaviour. This does not measure native memory, total process memory or collection latency. No speed threshold is used.

```python
import gc, hashlib, importlib.util, json, os, platform, random, sys, time, tracemalloc
from pathlib import Path
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection

def require(test, label):
    if not test:
        raise RuntimeError(label)

def reject(fn, error=ValueError):
    try:
        fn()
    except error:
        return
    raise RuntimeError("expected rejection")

source=Path(os.environ["INDEX_MODULE"])
require(hashlib.sha256(source.read_bytes()).hexdigest()=="f97363c80fe5b7c7e1298a7d4229aaaaa6a3bdf6fb9c9d8c292b35ef9b33dd68","candidate digest")
spec=importlib.util.spec_from_file_location("experimental_index",source)
candidate=importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)
Index=candidate.OrderedIndex

def encode(graph):
    return json.dumps(graph.to_dict(),sort_keys=False,allow_nan=False)

def original(nodes, edges):
    graph=SemanticGraph()
    for node in nodes:
        graph.add_node(node)
    for edge in edges:
        graph.add_edge(edge)
    return graph

class Bridge(GraphTraversalEngine):
    """Reuse the original BFS and evidence code, supply indexed candidates."""
    def __init__(self,index):
        super().__init__(index.export())
        self.index=index
        self.reads=0

    def _build_adjacency(self):
        return {}, {}

    def _candidate_edges(self,node_id,*,direction,relation_types,outgoing,incoming):
        rows=[]
        for i in self.index.incident(node_id,direction.value):
            self.reads+=1
            edge=self.index.occurrence(i)
            if relation_types is None or edge.relation_type in relation_types:
                other=edge.target_id if edge.source_id==node_id else edge.source_id
                rows.append((edge,other))
        rows.sort(key=lambda x:(x[1],x[0].relation_type,x[0].source_id,x[0].target_id))
        return rows

def fixture(n,kind,rng):
    nodes=[SemanticNode(str(i),"Module",{"nested":[True,1,-0.0]}) for i in range(n)]
    pairs=[(i,i+1) for i in range(n-1)]
    if kind=="hub":
        pairs=[(0,i) for i in range(1,n)]
    if kind=="mixed":
        pairs += [(n-1,0),(0,0),(0,0),(0,1),(1,0),(0,1)]
        pairs += [(rng.randrange(n),rng.randrange(n)) for _ in range(2*n)]
        rng.shuffle(pairs)
    edges=[SemanticEdge(str(a),str(b),"A" if j%3 else "B",{"flag":True},{"slot":j})
           for j,(a,b) in enumerate(pairs)]
    if kind=="mixed":
        edges.extend([SemanticEdge("0","0","A"),SemanticEdge("0","0","A"),
                      SemanticEdge("0","1","A"),SemanticEdge("0","1","A")])
    return nodes,edges

def controls():
    n=SemanticNode("a","Module",{"nested":[True]})
    e=SemanticEdge("a","a","A",{"flag":True})
    for nodes,edges in (([n,n],[]),([SemanticNode(" ","Module")],[]),([SemanticNode("a","")],[]),
                        ([n],[SemanticEdge("a","bad","A")]),([n],[SemanticEdge("bad","a","A")]),
                        ([n],[SemanticEdge("a","a"," ")])):
        for factory in (original,Index):
            reject(lambda:factory(nodes,edges))
    empty=Index([],[])
    require(empty.get_node("missing") is None and empty.incident("missing","both")==(),"empty")
    x=Index([n],[e])
    frozen=encode(x.export())
    n.attributes["nested"][0]=1
    e.attributes["flag"]=1
    x.get_node("a").attributes["nested"][0]=False
    x.occurrence(0).attributes["flag"]=False
    x.export().nodes[0].node_id="changed"
    require(encode(x.export())==frozen and encode(Index([n],[e]).export())!=frozen,"generation isolation")
    for bad in (True,-1,1,0.0):
        reject(lambda:x.occurrence(bad),IndexError)
    reject(lambda:x.incident("a","invalid"))
    require(x.incident("a","both")== (0,), "self loop")

def differential(seed):
    rng=random.Random(seed)
    walks=checks=reads=0
    for kind in ("chain","hub","mixed"):
        nodes,edges=fixture(13,kind,rng)
        graph=original(nodes,edges)
        index=Index(nodes,edges)
        before=encode(graph)
        require(encode(index.export())==before,"record order")
        ref=GraphTraversalEngine(graph)
        bridge=Bridge(index)
        for key in [n.node_id for n in nodes]+["missing"]:
            require(index.get_node(key)==graph.get_node(key) and index.has_node(key)==graph.has_node(key),"ID")
            out=[i for i,e in enumerate(edges) if e.source_id==key]
            inc=[i for i,e in enumerate(edges) if e.target_id==key]
            for direction,ids in (("outgoing",out),("incoming",inc),("both",out+[i for i in inc if i not in out])):
                require(index.incident(key,direction)==tuple(ids),"ordinal order")
                require([index.occurrence(i) for i in ids]==[edges[i] for i in ids],"payload")
                checks+=1
        for start in ("0","6","12"):
            for direction in (TraversalDirection.OUTGOING,TraversalDirection.INCOMING,TraversalDirection.BOTH):
                for relations in (None,("A",)):
                    for depth,steps,limit in ((1,None,None),(4,None,None),(4,2,7),(4,90,3)):
                        opts=dict(direction=direction,relation_types=relations,max_depth=depth,
                                  max_steps=steps,max_visited_nodes=limit)
                        expected=ref.walk(start,**opts)
                        require(bridge.walk(start,**opts)==expected,"walk or evidence drift")
                        walks+=1
        require(bridge.reads>0 and before==encode(graph)==encode(index.export()),"source drift")
        reads+=bridge.reads
    return dict(walks=walks,incidences=checks,occurrences_read=reads)

def storage(factory,nodes,edges):
    gc.collect()
    tracemalloc.start()
    try:
        obj=factory(nodes,edges)
        return tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

def scale():
    rows=[]
    for n in (100,500,2000):
        nodes,edges=fixture(n,"chain",None)
        base=original(nodes,edges)
        index=Index(nodes,edges)
        keys=[str(i) for i in range(n)]+["missing"]
        seen=0
        for key in keys:
            for node in base.nodes:
                seen+=1
                if node.node_id==key:
                    break
            require(index.get_node(key)==base.get_node(key),"lookup")
        require(seen==n*(n+1)//2+n and index.build_probes==n+2*(n-1),"work model")
        from copy import deepcopy
        def detached(ns,es):
            return original(deepcopy(ns),deepcopy(es))
        rows.append(dict(n=n,edges=n-1,linear_comparisons=seen,index_requests=len(keys),
                         construction_requests=index.build_probes,
                         detached_bytes=storage(detached,nodes,edges),indexed_bytes=storage(Index,nodes,edges)))
    return rows

seed=int(os.environ["PYTHONHASHSEED"])
controls()
report=dict(seed=seed,python=platform.python_version(),source="4f240b20ecf530df388067440f507754316b925a",
            candidate=hashlib.sha256(source.read_bytes()).hexdigest(),production=False,
            differential=differential(seed),scaling=scale())
print(json.dumps(report,sort_keys=True))
```
