# Selective adoption decision

The [seven experiments](README.md) are complete within their measured scope. **Keep production on hold.** The first integration candidate is a prepared immutable snapshot shared by related walks in one request. Prioritize a complete query on the smaller graph. Preserve the existing public service, reference traversal and explicit backend selection.

## Evidence and limits

The [hosted reports](assessment-evidence.json) cover five adapters, two jobs each, two correlated source graphs and three requests per graph. Each job collected four alternating paired trials per request. The [screen](assessment-protocol.md) required every runner median time ratio to be at most 0.90 and the highest transient Python allocation ratio to be at most 1.25. Native caching also had to save reads in every trial. This is an exploratory screen. The ranges below are runner medians, with no confidence interval or production throughput claim. Warm measurements exclude construction and retained storage. Cold measurements include construction. Native comparisons share a projection and compare checked reads with and without caching.

| Selected case | Observed time saving | Highest Python peak ratio | Assessment |
|---|---:|---:|---|
| Prepared, 81 nodes, one source | 47.9–61.0% | 1.205 | First public integration test |
| Prepared, 501 nodes, one source | 92.0–94.2% | 1.133 | Complete output, representation blocked |
| Prepared, 501 nodes, four sources | 94.6–96.0% | 1.163 | Complete output, representation blocked |
| Prepared, 81 nodes, eight sources | 76.6–82.9% | 1.236 | Budget exhausted. Preserve incomplete status |
| SNAP, 81 nodes, four sources | 13.4–15.5% | 0.969 | Conditional worker study only |

The 41 deferrals comprise six cold cases, two warm cases over the allocation threshold, 29 native cases and four update cases lacking comparable memory evidence. A smaller number of rebuilt rows does not establish a lower request cost. Missing-history advance took 1.64–2.58 times the fresh capture baseline across both graphs. It also checked the previous source and publication state, so the entire difference cannot be attributed to repeated freezing.

## Ownership and eligibility

1. **Graph Engine.** Keep generation ownership, typed ordered records, occurrence identity and direction indexes neutral. The opt-in [versioned snapshot](../../../graph_engine/model/versioned_snapshot.py) accepts immutable canonical bytes and uses the actual version object for publication. The experimental owner is synchronous and retains a live mutation witness. These contracts need an explicit bridge. The 81-node fixture encoded to 88,250 bytes locally. The 501-node fixture requires at least 7,332 values under the current counting rule, above 4,096. Preserve the budget. A valid request outside this optional representation stays on the existing path.
2. **Audit Engine.** Keep query admission, budget allocation, policy, evidence and publication here. The [historical snapshot](../../../audit_engine/semantic_audit/evolution/snapshots.py) sorts records and cannot stand in for the ordered occurrence witness. The experimental reader uses private traversal helpers. Qualification must exercise the existing public service and original oracle before integration. Discard partial results on drift. An integrity failure requires explicit refusal. Never convert a stale read into a transparent retry.
3. **SNAP.** Keep explicit selection. Test reuse only within an owned worker generation and request. The complete four-source import case saved 20 of 102 checked reads and reduced received bytes from 1,251,472 to 1,036,976 per four trials on each runner. The expanded case also saved 20 reads but missed the timing threshold. Do not select by graph size, infer a general overlap threshold or switch libraries automatically. Invalidate on restart or version change. Require fresh checks before release.
4. **Updates.** Unknown history can go directly to one validated capture of the next generation. Retain both predecessor checks, typed drift detection and dependency replacement. A stale base or malformed input must leave the previous generation untouched. Keep incremental repair experimental until retained memory, reclamation and publication costs are measured.

## Finite qualification plan

| Step | Work | Stop or advance rule |
|---|---|---|
| 1. Public boundary | Exercise one opt-in prepared session through the Audit Engine and neutral owner. Compare an admitted graph, over-budget input, stale and foreign tokens, mutation and truncation. | Require exact ordered paths, typed evidence, refusal and rollback. Any disagreement stops the candidate. |
| 2. Lifecycle | Compare direct indexing and one-capture recovery against existing capture. Measure construction, concurrent retained generations, retirement, full request cost and peak resident memory. | Keep current limits. Defer cases missing lifecycle evidence. Reapply the original screen to paired independent runs. |
| 3. Worker and decision | Evaluate an explicitly selected SNAP worker under overlap, disjoint reads, corruption and restart. Reconcile results separately from reference sessions. | Record a decision per mechanism. Reject incorrect variants and defer uncertain ones. End the review with the existing path available. |

These steps describe prospective qualification. No production flag, default route, backend permission, timeout or historical evidence requirement changed. Rollback during a future trial means disabling the candidate, discarding its generation and issuing a new independently admitted request.

## Full hosted decision matrix

Time and Python peak ratios are candidate divided by baseline. Repair and history use fresh capture as baseline. Keys give mechanism, node count and, where applicable, source count.

| Case | Runner median range | Maximum peak | Decision |
|---|---:|---:|---|
| cold/501/1 | 0.091–0.140 | 2.503 | defer |
| cold/501/4 | 0.054–0.080 | 1.992 | defer |
| cold/501/8 | 0.197–0.285 | 2.442 | defer |
| cold/81/1 | 0.587–0.769 | 2.062 | defer |
| cold/81/4 | 0.290–0.389 | 1.947 | defer |
| cold/81/8 | 0.196–0.266 | 2.146 | defer |
| graph-tool/501/1 | 0.976–1.147 | 1.094 | defer |
| graph-tool/501/4 | 0.970–0.976 | 1.051 | defer |
| graph-tool/501/8 | 0.972–1.004 | 1.091 | defer |
| graph-tool/81/1 | 1.002–1.010 | 1.000 | defer |
| graph-tool/81/4 | 0.925–0.942 | 0.999 | defer |
| graph-tool/81/8 | 0.987–1.004 | 0.977 | defer |
| history/501 | 1.663–2.579 | unmeasured | defer |
| history/81 | 1.636–2.551 | unmeasured | defer |
| igraph/501/1 | 0.993–1.008 | 0.999 | defer |
| igraph/501/4 | 0.948–0.978 | 0.949 | defer |
| igraph/501/8 | 1.000–1.098 | 0.952 | defer |
| igraph/81/1 | 0.995–1.001 | 0.996 | defer |
| igraph/81/4 | 0.953–0.955 | 0.952 | defer |
| igraph/81/8 | 1.002–1.003 | 1.000 | defer |
| networkx/501/1 | 0.986–0.993 | 1.000 | defer |
| networkx/501/4 | 0.982–0.987 | 0.963 | defer |
| networkx/501/8 | 0.997–1.067 | 1.124 | defer |
| networkx/81/1 | 1.001–1.006 | 1.000 | defer |
| networkx/81/4 | 0.959–0.965 | 1.092 | defer |
| networkx/81/8 | 0.994–1.002 | 1.203 | defer |
| repair/501 | 0.531–1.092 | unmeasured | defer |
| repair/81 | 0.645–0.780 | unmeasured | defer |
| scipy/501/1 | 0.865–1.149 | 1.000 | defer |
| scipy/501/4 | 0.971–0.976 | 0.963 | defer |
| scipy/501/8 | 0.886–0.908 | 1.120 | defer |
| scipy/81/1 | 0.987–1.006 | 1.000 | defer |
| scipy/81/4 | 0.958–0.958 | 0.999 | defer |
| scipy/81/8 | 0.998–0.999 | 1.000 | defer |
| snap/501/1 | 0.993–1.006 | 1.000 | defer |
| snap/501/4 | 0.919–0.919 | 1.113 | defer |
| snap/501/8 | 1.009–1.038 | 1.092 | defer |
| snap/81/1 | 1.000–1.021 | 0.906 | defer |
| snap/81/4 | 0.845–0.866 | 0.969 | retain for review |
| snap/81/8 | 1.003–1.017 | 1.000 | defer |
| warm/501/1 | 0.058–0.080 | 1.133 | retain for review |
| warm/501/4 | 0.040–0.054 | 1.163 | retain for review |
| warm/501/8 | 0.168–0.220 | 1.333 | defer |
| warm/81/1 | 0.390–0.521 | 1.205 | retain for review |
| warm/81/4 | 0.238–0.340 | 1.348 | defer |
| warm/81/8 | 0.171–0.234 | 1.236 | retain for review |

## Local pilot and reproduction

On Python 3.12 with seeds 17 and 83, four alternating trials per graph per seed measured Python allocations during capture with the input already resident. The pilot built indexes directly from the ordered witness. Measurements agreed across both seeds. The old and new captures retained the same number of traced bytes after collection.

| Graph | Previous peak bytes | Pilot peak bytes | Retained bytes in either case |
|---|---:|---:|---:|
| 81 nodes | 768,948 | 528,268 | 426,964 |
| 501 nodes | 2,044,660 | 1,454,796 | 1,180,260 |

Unknown-history recovery froze the full next payload once instead of twice. The pilot compares all snapshot fields, exercises a complete impact request and checks six refusals per graph and seed. It directly accesses experimental owner internals and assumes a single writer. These results establish neither service integration nor safe concurrent publication.

To reproduce, use the frozen source 9f08c0ade997 with the validation dependencies. Apply index.patch, snapshot.patch, session.patch, delta.patch and assessment.patch from the consolidation revision to an empty temporary directory with git apply. Save the Python block there as pilot.py. Run from the frozen source root with the temporary directory and source root on PYTHONPATH, once with PYTHONHASHSEED=17 and once with 83. Allocation counts can vary by interpreter. See [research basis](literature.md) for snapshot and measurement principles.

```python
"""Isolated consolidation experiment. A synchronous writer owns both inputs."""
import dataclasses, gc, hashlib, json, statistics, time, tracemalloc
from types import MappingProxyType
from unittest.mock import patch
import delta, owned_snapshot as model, query_session as session, study
from graph_engine.model.versioned_snapshot import encode_working_graph, SnapshotRefusal
from audit_engine.semantic_audit.graph.queries.models import GraphQuery, QueryType

def require(ok):
    if not ok:
        raise RuntimeError("consolidation check failed")

def identity(fields, key):
    kind,value=fields[key]
    if kind is not str or not value.strip():
        raise ValueError(key)
    return value

def capture(graph, generation):
    witness=model.freeze_ordered(model._payload(graph))
    fields=dict(witness[1])
    nodes,edges=fields["nodes"][1],fields["edges"][1]
    positions={}
    for i,record in enumerate(nodes):
        row=dict(record[1])
        key=identity(row,"id")
        identity(row,"type")
        if key in positions:
            raise ValueError("duplicate")
        positions[key]=i
    out,inc={},{}
    for i,record in enumerate(edges):
        row=dict(record[1])
        a,b=identity(row,"source"),identity(row,"target")
        identity(row,"relation")
        if a not in positions or b not in positions:
            raise ValueError("dangling")
        out.setdefault(a,[]).append(i)
        inc.setdefault(b,[]).append(i)
    adjacency={}
    for key in positions:
        x=tuple(out.pop(key,()))
        y=tuple(inc.pop(key,()))
        seen=set(x)
        adjacency[key,"outgoing"]=x
        adjacency[key,"incoming"]=y
        adjacency[key,"both"]=x+tuple(i for i in y if i not in seen)
    view=model.Snapshot(generation,witness,nodes,edges,MappingProxyType(positions),MappingProxyType(adjacency))
    if not view.matches(graph):
        raise model.StaleSnapshot("capture drift")
    return view

def rebuild_unknown(owner, old, graph, dependency):
    owner.require_current(old)
    token=model.freeze_ordered(dependency)
    new=capture(graph,old.generation+1)
    owner.require_current(old)
    owner._state=(new,graph)
    owner._last=new.generation
    owner.dependency=token
    return new

def same(a,b):
    require(a is not b and all(getattr(a,f.name)==getattr(b,f.name) for f in dataclasses.fields(a)))

def measure(fn):
    gc.collect()
    tracemalloc.start()
    try:
        value=fn()
        gc.collect()
        live,peak=tracemalloc.get_traced_memory()
        return value,dict(live=live,peak=peak)
    finally:
        tracemalloc.stop()

def check(expand):
    g,digest=study.source_graph(expand)
    require(digest=="0d1e71352c465b59db48bd17fce46a7ed004191818e2393fd2e396010df06a92")
    try:
        encoded=len(encode_working_graph(g))
    except SnapshotRefusal as exc:
        encoded=str(exc)
    baseline=model._capture(g,1)
    same(baseline,capture(g,1))
    records=[]
    for i in range(4):
        trial={}
        for name,fn in ([("prior",model._capture),("candidate",capture)][::1 if i%2 else -1]):
            value,trial[name]=measure(lambda:fn(g,1))
            same(value,baseline)
            del value
        records.append(trial)
    owner=delta.Owner(g,1)
    old=owner.current
    h=old.export()
    h.edges[0].metadata["typed"]=True
    calls=[]
    original=model.freeze_ordered
    def track(x):
        if type(x) is dict and "nodes" in x and "edges" in x:
            calls.append(1)
        return original(x)
    with patch.object(model,"freeze_ordered",track):
        prior=delta.Owner(g,1)
        calls.clear()
        expected,mode,_=prior.advance(h,expected=prior.current,dependency=1,history=None)
        require(mode=="history" and len(calls)==2)
        calls.clear()
        new=rebuild_unknown(owner,old,h,1)
        require(len(calls)==1)
    same(expected,new)
    require(old.matches(g))
    query=GraphQuery("consolidation",QueryType.IMPACT,[h.edges[0].target_id],{"max_depth":2})
    def serialize(x):
        return json.dumps(x.to_dict(),allow_nan=False)
    require(serialize(session.analyze(owner,new,query))==serialize(session.ImpactAnalyzer(h).analyze(query)))
    def refuse(kind,fn):
        try:
            fn()
        except kind:
            return
        raise AssertionError("missing refusal")
    refuse(model.StaleSnapshot,lambda:owner.require_current(old))
    for edit in ("duplicate","dangling","nan","invalid"):
        bad=new.export()
        if edit=="duplicate":
            bad.nodes.append(bad.nodes[0])
        elif edit=="dangling":
            bad.edges[0]=model.SemanticEdge("absent",bad.edges[0].target_id,"IMPORTS")
        elif edit=="nan":
            bad.nodes[0].attributes["bad"]=float("nan")
        else:
            bad.edges[0]=model.SemanticEdge(bad.edges[0].source_id,bad.edges[0].target_id," ")
        refuse(ValueError,lambda:rebuild_unknown(owner,new,bad,1))
        require(owner.require_current(new) is new)
    h.edges[0].metadata["typed"]=1
    refuse(model.StaleSnapshot,lambda:session.analyze(owner,new,query))
    return dict(nodes=len(g.nodes),encoded=encoded,memory=records,freezes=[2,1],refusals=6)

if __name__=="__main__":
    print(json.dumps([check(False),check(True)]))
```
