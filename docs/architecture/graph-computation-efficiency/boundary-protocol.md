# GCE-A1 — Public reference session qualification

This is step 1 of the [selective adoption plan](selective-adoption.md). Run Native Environment Supplement in boundary mode on stage1/section-uuids. Two independent jobs use seeds 17 and 83. Both must match the unmodified public service. The existing G3.0.115 profile independently checks the consolidation evidence and predecessor tree.

## Isolation and ownership

The job checks out b3a673f1ffa3, copies the two engine packages to a temporary directory and applies boundary.patch there. Separate Python processes execute the untouched public service and the experimental service against the same source files. The earlier GCE patches supply the source extractor, immutable incidence index and reference reader. The temporary neutral binding uses the existing Graph Engine SnapshotRegistry, version object identity, canonical bytes and decoded graph. The Audit Engine selects the impact route, applies query policy and owns the final workspace write.

The opt-in service returns a version handle from prepare_reference. A prepared analysis must present that exact object. Preparing again replaces the previous binding. The ordinary analyze call retains its previous route. The record-count preflight alone can return None before opting in. Other encoder refusals propagate. No stale handle, invalid query or integrity failure may fall back silently. Discard explicitly before issuing a new independent ordinary query.

## Acceptance and limits

Profile actual neutral kernel calls, preparation, immutable incidence lookups and ordinary adjacency builds. Compare the complete serialized public result and the stored result with the unmodified service. Check detached memory, repeated publication and query status. Inject changes after the existing final snapshot check to exercise the added gate immediately before memory.record. Count attempted writes even if the workspace would deduplicate them. A failed operation must record nothing.

Both graphs derive from the frozen 81 modules. The 81-node graph is admitted and the 501-node graph exercises the unchanged record limit. No performance inference follows from instrumented calls. This trial uses synchronous, non-interleaved calls and trusted in-process bindings. It cannot certify concurrent writes, hostile callbacks during storage, all payload capacity failures, retained memory or production deployment. The two graph representations coexist and each request retains full boundary comparisons. Step 2 must measure those costs.

```python
import os,sys,json,hashlib,dataclasses,cProfile
if sys.argv[1]=="candidate":
    sys.path.insert(0,os.environ["TRIAL_ROOT"])
from pathlib import Path
from unittest.mock import patch
from collections import Counter
import study
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService as Service
from audit_engine.semantic_audit.graph.queries.models import GraphQuery,QueryType
from audit_engine.semantic_audit.graph.queries.validation import GraphQueryValidationError
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from graph_engine.model import versioned_snapshot as neutral
from graph_engine.algorithms import bounded_traversal as kernel

def require(ok, label):
    if not ok:
        raise RuntimeError(label)

def serial(x):
    return json.dumps(x.to_dict(),separators=(",",":"),allow_nan=False)

def digest(x):
    return hashlib.sha256(serial(x).encode()).hexdigest()

def graph(expanded=False):
    g,h=study.source_graph(expanded)
    require(h=="0d1e71352c465b59db48bd17fce46a7ed004191818e2393fd2e396010df06a92","source")
    return g

def query(n):
    return GraphQuery("source-"+str(n),QueryType.IMPACT,keys[:n],
                      {"max_depth":2,"max_traversal_steps":3000 if n==4 else 160,
                       "max_visited_nodes":500 if n==4 else 80})

g=graph()
degree=Counter(e.target_id for e in g.edges)
keys=sorted(degree,key=lambda k:(-degree[k],k))[:8]
ref=Path(os.environ["ORACLE"])
def fixture():
    x=graph()
    x.nodes[-1].metadata["typed"]=True
    x.edges[0].metadata["signed"]=-0.0
    return x

if sys.argv[1]=="oracle":
    require(not hasattr(Service,"prepare_reference"),"contaminated baseline")
    service=Service(g)
    expected={str(n):digest(service.analyze(query(n))) for n in (1,4,8)}
    expected["large"]=digest(Service(graph(True)).analyze(query(1)))
    expected["fixture"]=digest(Service(fixture()).analyze(query(1)))
    ref.write_text(json.dumps(expected,sort_keys=True))
    sys.exit(0)

import prepared,query_session,owned_snapshot
require(hashlib.sha256(Path(prepared.__file__).read_bytes()).hexdigest()=="ef42e5ac5a27129367e4feede6ea2404010bc2291286294e977c50b83af4d5e3","binding hash")
require(not any("audit_engine" in line for line in Path(prepared.__file__).read_text().splitlines()),"policy import")
expected=json.loads(ref.read_text())
def observed(fn):
    profiler=cProfile.Profile()
    result=profiler.runcall(fn)
    def count(f):
        return sum(x.callcount for x in profiler.getstats() if x.code is f.__code__)
    return result,dict(reader=count(query_session._Reader.walk),kernel=count(kernel.drive),
                       regular=count(GraphTraversalEngine.walk),build=count(GraphTraversalEngine._build_adjacency),
                       guards=count(prepared.Binding.require),capture=count(owned_snapshot._capture),
                       encode=count(neutral.encode_working_graph),owner=count(neutral.SnapshotRegistry.open),
                       incidence=count(owned_snapshot.Snapshot.incident))

service=Service(g)
token,setup=observed(service.prepare_reference)
require(type(token) is neutral.SnapshotVersion and setup["encode"]==setup["owner"]==setup["capture"]==1,"setup")
results=[]
for n in (1,4,8):
    result,counts=observed(lambda:service.analyze(query(n),prepared=token))
    require(counts["kernel"]==counts["reader"]>0 and counts["guards"]==2 and counts["incidence"]>0,"runtime")
    require(counts["build"]==counts["regular"]==counts["encode"]==counts["capture"]==counts["owner"]==0,"reuse")
    require(expected[str(n)]==digest(result)==digest(service.memory.get(result.analysis_id)),"published differential")
    require(result.metadata["truncated"] is (n==8),"truncation")
    results.append(dict(sources=n,calls=counts,truncated=result.metadata["truncated"]))
    result.metadata["tampered"]=1
    require(digest(service.memory.get(result.analysis_id))==expected[str(n)],"memory isolation")
require(len(service.memory)==3,"publication count")
again=service.analyze(query(1),prepared=token)
require(digest(again)==expected["1"] and len(service.memory)==3,"repeat")
large=Service(graph(True))
miss,counts=observed(large.prepare_reference)
require(miss is None and counts["owner"]==counts["capture"]==0,"capacity")
out,fallback=observed(lambda:large.analyze(query(1)))
require(digest(out)==expected["large"] and fallback["regular"]==fallback["build"]>0 and fallback["reader"]==0,"fallback")

denials=[]
def deny(name,service,fn,kind=owned_snapshot.StaleSnapshot):
    before=len(service.memory)
    with patch.object(service.memory,"record",wraps=service.memory.record) as write:
        try:
            fn()
        except kind:
            require(write.call_count==0 and len(service.memory)==before,"rejected publication")
            denials.append(name)
            return
    raise RuntimeError(name)
s=Service(g)
t=s.prepare_reference()
require(t==token and t is not token,"equal foreign identity")
deny("foreign",s,lambda:s.analyze(query(1),prepared=token))
deny("recreated",s,lambda:s.analyze(query(1),prepared=dataclasses.replace(t)))
deny("missing node",s,lambda:s.analyze(GraphQuery("bad",QueryType.IMPACT,["absent"]),prepared=t),GraphQueryValidationError)
deny("duplicate",s,lambda:s.analyze(GraphQuery("bad",QueryType.IMPACT,[keys[0]]*2),prepared=t),GraphQueryValidationError)
deny("budget",s,lambda:s.analyze(GraphQuery("bad",QueryType.IMPACT,keys,{"max_visited_nodes":1}),prepared=t),ValueError)
deny("wrong query",s,lambda:s.analyze(GraphQuery("bad",QueryType.DEPENDENCY,keys[:1]),prepared=t),ValueError)
s.prepare_reference()
deny("superseded",s,lambda:s.analyze(query(1),prepared=t))
t=s.prepare_reference()
s.discard_prepared()
deny("discarded",s,lambda:s.analyze(query(1),prepared=t))
rollback,counts=observed(lambda:s.analyze(query(1)))
require(digest(rollback)==expected["1"] and counts["regular"]>0 and not counts["reader"],"rollback")
for kind in ("owner commit","discard","typed edit","signed zero"):
    x=fixture()
    s=Service(x)
    t=s.prepare_reference()
    original=s.engine._assert_snapshot_unchanged
    def intervene(stage):
        original(stage)
        if stage=="before_publish":
            if kind=="owner commit":
                owner=s.engine._prepared_binding.owner
                owner.commit(t,1,owner.capture().raw)
            elif kind=="discard":
                s.discard_prepared()
            elif kind=="typed edit":
                x.nodes[-1].metadata["typed"]=1
            else:
                s.engine.graph.edges[0].metadata["signed"]=0.0
    with patch.object(s.engine,"_assert_snapshot_unchanged",intervene):
        deny(kind,s,lambda:s.analyze(query(1),prepared=t))
other=Service(g,traversal_backend="networkx")
try:
    deny("native backend",other,other.prepare_reference,ValueError)
finally:
    other.engine.close()
s=Service(fixture())
t=s.prepare_reference()
from audit_engine.semantic_audit.graph.analysis.impact import ImpactAnalyzer
original_analysis=ImpactAnalyzer.analyze
def corrupt(self,q):
    return dataclasses.replace(original_analysis(self,q),graph_fingerprint="wrong")
with patch.object(ImpactAnalyzer,"analyze",corrupt):
    deny("result identity",s,lambda:s.analyze(query(1),prepared=t))
with patch.object(query_session._Reader,"walk",side_effect=ArithmeticError):
    deny("walk failure",s,lambda:s.analyze(query(1),prepared=t),ArithmeticError)
require(digest(s.analyze(query(1),prepared=t))==expected["fixture"],"retry")
s.engine.close()
deny("closed",s,lambda:s.analyze(query(1),prepared=t))
print(json.dumps(dict(seed=int(os.environ["PYTHONHASHSEED"]),production=False,candidate="ef42e5ac5a27129367e4feede6ea2404010bc2291286294e977c50b83af4d5e3",
                      expected=expected,setup=setup,cases=results,fallback=fallback,refusals=denials),sort_keys=True))
```
