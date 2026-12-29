# GCE-A2 lifecycle and public request cost

Select lifecycle on stage1/section-uuids. The supplement reruns [A1](boundary-protocol.md) in full with its pinned oracle, patch and input hashes. The program below reuses the A1 fixture definitions up to the profiled candidate setup. The execution environment is the same temporary copy. Seeds 17 and 83 run independently. Keep the 600 second command limit and existing representation budgets.

## Independent checks

- Drop, replace and close twelve generations. Require collection of every binding, owner and index after forced collection. This detects lingering references to those objects. It cannot bound process RSS or native allocations.
- Pause an actual reader after its final engine check and before its binding guard. From a second thread discard, replace, edit a typed field or close. Each schedule requires refusal with zero attempted writes and successful fresh recovery. Calls remain single writer only. An edit between the last guard and storage remains an open race. No general thread safety or atomic publication claim follows.
- Exercise byte and value exhaustion below the record preflight, injected allocation failure during replacement, and the A1 501-node ordinary fallback. Failed replacement must preserve the previous usable binding. Check actual native lookups and parity on NetworkX and SciPy after refusing reference preparation. Leave worker and other native qualification to A3.
- Use the 81-node source graph with 1, 4 and 8 sources and one or four sequential identical requests per service. Repeated publication uses the existing deduplication semantics. Compare the final returned and stored results with the unmodified service oracle. A1 separately checks individual outputs. The eight-source case truncates and is diagnostic only. This measures fan-out and reuse on one admitted graph. Larger admitted graphs and varied requests remain unmeasured.

## Measurement and decision

Apply the [GCE assessment](assessment-protocol.md) exploratory thresholds to a stricter cost boundary. Alternate four paired uninstrumented trials of ordinary and opted-in calls after one warm-up per route. Include service construction, optional preparation, query construction, analysis, workspace writes and close. Exclude source generation, forced collection and result verification. Record nanoseconds. Separately reverse order across two traced pairs. Measure peak Python allocation and live traced bytes immediately after close with service and final result still referenced. The latter is not a leak estimate.

Require median paired total ratio at most 0.90 and maximum paired peak ratio at most 1.25 in **each** hosted job for a complete case. Correct execution can legitimately yield no eligible cases. Preserve all trials, including adverse ones. A failed correctness check stops qualification. A failed resource screen blocks that case from adoption. Do not select a backend automatically. The pilot and hosted repetitions are correlated and provide no confidence interval. Review A3 before considering any production change.

```python
import os,sys,json,weakref,gc,tracemalloc,statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from time import perf_counter_ns
source=Path(os.environ["ORACLE"]).with_name("test.py").read_text()
exec(source.split("service=Service(g)\ntoken,setup=")[0])
def reject(kind,fn):
    try:
        fn()
    except kind:
        return
    raise RuntimeError("expected "+kind.__name__)

def check_lifetime():
    s=Service(g)
    refs=[]
    for i in range(12):
        t=s.prepare_reference()
        b=s.engine._prepared_binding
        refs.extend(map(weakref.ref,(b,b.owner,b.index)))
        del b
        if i%3==0:
            s.discard_prepared()
        elif i%3==1:
            require(digest(s.analyze(query(1),prepared=t))==expected["1"],"reuse")
    s.engine.close()
    gc.collect()
    require(all(r() is None for r in refs),"retained state")
    return len(refs)

def overlap(action):
    x=fixture()
    s=Service(x)
    t=s.prepare_reference()
    ready,resume=Event(),Event()
    original=s.engine._assert_snapshot_unchanged
    def pause(stage):
        original(stage)
        if stage=="before_publish":
            ready.set()
            require(resume.wait(20),"writer timeout")
    with ThreadPoolExecutor(1) as pool, patch.object(s.engine,"_assert_snapshot_unchanged",pause), patch.object(s.memory,"record",wraps=s.memory.record) as record:
        future=pool.submit(s.analyze,query(1),prepared=t)
        try:
            require(ready.wait(20),"reader timeout")
            if action=="discard":
                s.discard_prepared()
            elif action=="replace":
                s.prepare_reference()
            elif action=="edit":
                x.nodes[-1].metadata["typed"]=1
            else:
                s.engine.close()
        finally:
            resume.set()
        reject(owned_snapshot.StaleSnapshot,lambda:future.result(timeout=20))
        require(record.call_count==len(s.memory)==0,"late publication")
    s.engine.close()
    fresh=Service(fixture())
    require(digest(fresh.analyze(query(1),prepared=fresh.prepare_reference()))==expected["fixture"],"recovery")
    fresh.engine.close()
    return action

def capacity():
    for payload in ("a"*(neutral.MAX_BYTES+1),[0]*neutral.MAX_VALUES):
        x=graph()
        x.nodes[0].metadata["payload"]=payload
        s=Service(x)
        reject(neutral.SnapshotRefusal,s.prepare_reference)
        require(not len(s.memory) and getattr(s.engine,"_prepared_binding",None) is None,"partial binding")
        s.engine.close()
    s=Service(g)
    t=s.prepare_reference()
    with patch.object(prepared,"_capture",side_effect=MemoryError):
        reject(MemoryError,s.prepare_reference)
    require(s.engine._prepared_binding.version is t and not len(s.memory),"failed replacement")
    require(digest(s.analyze(query(1),prepared=t))==expected["1"],"previous generation")
    s.engine.close()
    return ["bytes","values","interrupted replacement"]

def backend_check(name):
    s=Service(g,traversal_backend=name)
    try:
        reject(ValueError,s.prepare_reference)
        require(not len(s.memory),"unexpected write")
        result=s.analyze(query(1))
        c=s.engine.traversal_engine.native_execution_counter_snapshot()
        require(c["queries_succeeded"]==c["parity_verified_queries"]>0 and c["native_adjacency_lookups"]>0 and not c["parity_failures"],name)
        require(digest(result)==digest(s.memory.get(result.analysis_id)),name)
        return c
    finally:
        s.engine.close()

def sample(n,repeat,use,trace):
    gc.collect()
    if trace:
        tracemalloc.start()
    start=perf_counter_ns()
    s=Service(g)
    token=s.prepare_reference() if use else None
    require((token is not None)==use,"admission")
    ready=perf_counter_ns()
    for _ in range(repeat):
        result=s.analyze(query(n),prepared=token)
    finish=perf_counter_ns()
    s.engine.close()
    end=perf_counter_ns()
    if trace:
        retained,peak=tracemalloc.get_traced_memory()
        tracemalloc.stop()
    require(digest(result)==expected[str(n)]==digest(s.memory.get(result.analysis_id)) and len(s.memory)==1,"batch differential")
    if trace:
        return dict(peak=peak,after_close=retained)
    return dict(total=end-start,setup=ready-start,requests=finish-ready)

def paired(n,repeat):
    pairs=[]
    for i in range(4):
        order=[False,True] if i%2==0 else [True,False]
        pairs.append({str(int(u)):sample(n,repeat,u,False) for u in order})
    memory=[{str(int(u)):sample(n,repeat,u,True) for u in order} for order in ([True,False],[False,True])]
    ratio=statistics.median(p["1"]["total"]/p["0"]["total"] for p in pairs)
    peak=max(p["1"]["peak"]/p["0"]["peak"] for p in memory)
    return dict(sources=n,requests=repeat,ns=pairs,bytes=memory,time_ratio=ratio,peak_ratio=peak,
                screen=n!=8 and ratio<=0.90 and peak<=1.25)

report=dict(seed=int(os.environ["PYTHONHASHSEED"]),production=False,released=check_lifetime(),
            interrupted=[overlap(a) for a in ("discard","replace","edit","close")],
            capacity=capacity(),native={b:backend_check(b) for b in ("networkx","scipy")})
for u in (False,True):
    sample(1,1,u,False)
report["cost"]=[paired(n,r) for n in (1,4,8) for r in (1,4)]
print(json.dumps(report,sort_keys=True,allow_nan=False))
```
