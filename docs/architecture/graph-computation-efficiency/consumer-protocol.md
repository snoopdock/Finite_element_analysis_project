# GCE-A3 consumer and worker qualification

Select consumers on stage1/section-uuids. Run the independent G3.0.115 profile at the same commit. Ten jobs exercise five explicit routes and seeds 17 and 83. The final job requires the entire matrix from one attempt, exact source and dispatcher identity, checksums and matching results. Never infer successful recovery from a skipped or missing job.

The frozen A2 checkout provides production code and the previously checked GCE experiment patches. GraphDomainView.analyze publishes four complete, varied impact queries over the source-derived import graph. The public service observer verifies stored results. Dependency replay exercises a separate supported query type. The experimental reader uses the captured impact queries against the independent ImpactAnalyzer reference. Compare full primitive outputs within each job and public and primitive digests across jobs. This exercises the real consumer entry points on a controlled fixture. The experimental reader remains outside the production service.

Compare identical checked reads with and without request-local reuse. Require the exact fixture counts including final revalidation. Interrupt a populated request immediately before confirmation. Four in-process routes inject a projection failure. SNAP closes its live worker and calls the original confirmation, which must fail on the closed transport. Check reader cleanup on failure and rerun the batch on a fresh adapter. Require a distinct Docker container for SNAP and no remaining containers after the job. A controlled close does not simulate arbitrary mid-frame crashes.

A successful matrix plus manual regression supports retaining ordinary production routes. The [A2 limits](lifecycle-protocol.md) continue to apply. Read counts alone cannot authorize adoption. Worker storage, real application distributions and concurrent publication remain outside this decision.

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
import study
from audit_engine.semantic_audit.graph.domain_integration import GraphDomainView
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService as Service
from audit_engine.semantic_audit.evolution.replay import replay_analysis
from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import SNAPWorkerProtocolError
require(hashlib.sha256(Path(study.__file__).read_bytes()).hexdigest()=="3983fb2f73b30aae61ea35ff37268b8f28e27cb9296a5609de71a6b5221ffa99","study")
g,source=study.source_graph(False)
require(source=="0d1e71352c465b59db48bd17fce46a7ed004191818e2393fd2e396010df06a92","fixture")
degree=Counter(e.target_id for e in g.edges if e.relation_type=="IMPORTS")
keys=sorted(degree,key=lambda k:(-degree[k],k))[:8]
domain=GraphDomainView(g,"imports",source)
owner=model.SnapshotOwner()
view=owner.replace(g,expected=None)
queries=[]
original=Service.analyze
def observe(service,q):
    result=original(service,q)
    require(encode(result)==encode(service.memory.get(result.analysis_id)),"published")
    queries.append(q)
    return result

def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

with patch.object(Service,"analyze",observe):
    public=[]
    for i,ids in enumerate((keys[:1],keys[:4],keys[2:6],keys[6:])):
        q=GraphQuery("batch-"+str(i),QueryType.IMPACT,ids,
                     {"max_depth":2,"max_traversal_steps":3000,"max_visited_nodes":500})
        r=domain.analyze(q)
        require(not r.metadata["truncated"],"incomplete public result")
        public.append(digest(encode(r)))
    dep=domain.analyze(GraphQuery("dependency",QueryType.DEPENDENCY,keys[:1],{"max_depth":1}))
    replay=replay_analysis(dep,graph=g,semantic_context=None)
    require(encode(replay.analysis)==encode(dep),"dependency replay")
require(len(queries)==6,"consumer calls")
batch=queries[:4]
oracles=[encode(session.ImpactAnalyzer(g).analyze(q)) for q in batch]
def run(a,reuse):
    rows=[]
    for q,oracle in zip(batch,oracles):
        result,stats=native.analyze(owner,view,q,a,reuse)
        require(encode(result)==oracle and stats["reads"]>=stats["checks"]>0,"native differential")
        rows.append(stats)
    return rows

workers=[]
def open_adapter():
    a=factory(view.export())
    if route=="snap":
        require(a._process.poll() is None,"worker not running")
        workers.append(Path(a._container_id_file).read_text().strip())
    return a

def close(a):
    if route=="snap":
        a.close()
        require(a._process is None,"worker survived")

a=open_adapter()
try:
    baseline=run(a,False)
    cached=run(a,True)
    captured=[]
    confirm=native.Reader.confirm
    def interrupt(reader):
        require(bool(reader.cache),"empty cache")
        captured.append(reader)
        if route=="snap":
            close(a)
            return confirm(reader)
        raise native.ProjectionError("injected late refusal")
    with patch.object(native.Reader,"confirm",interrupt):
        deny("late refusal",SNAPWorkerProtocolError if route=="snap" else native.ProjectionError,
             lambda:native.analyze(owner,view,batch[1],a,True))
    require(len(captured)==1 and captured[0].adapter is None and captured[0].graph is None
            and not captured[0].cache,"cache survived refusal")
finally:
    close(a)
b=open_adapter()
try:
    if route=="snap":
        require(len(set(workers))==2 and all(len(w)==64 for w in workers),"worker identity")
    require(run(b,True)==cached,"fresh generation")
finally:
    close(b)
print(json.dumps(dict(route=route,seed=seed,source=source,public=public,replay=digest(encode(dep)),
                      oracle=list(map(digest,oracles)),baseline=baseline,cached=cached,refusals=rejected,
                      workers=len(workers),production=False),sort_keys=True))
```
