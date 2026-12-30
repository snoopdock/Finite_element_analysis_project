"""Attribute State.begin to the receiver and its actual returned State."""
from pathlib import Path
from unittest.mock import patch
import json
import sys
import os
import observe as o
import test_f2k6c3_consumer_conformance as consumer

obs,k=consumer.obs,consumer.k
out=dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),rows={})
assert out['commit']==os.environ['CANDIDATE']
for backend in ('networkx','scipy'):
    case,graph=obs.alias_graph()
    engine=obs.make_engine(backend,graph)
    baseline=obs.call(engine,case)
    expected=obs.call(obs.make_engine(backend,obs.spec.build_graph(case)),case)
    initial=obs.snapshot(engine)
    real=k.State.begin
    entries=[]
    def begin(state,token,neighbor):
        pending=real(state,token,neighbor)
        if pending is not None:
            entries.append((state,pending.token,neighbor))
        return pending
    with consumer.observe_drives() as calls, patch.object(k.State,'begin',begin):
        actual=obs.call(engine,case)
    delta=obs.delta(initial,obs.snapshot(engine))
    obs.spec.check_math(case,actual)
    drives=[dict(consumer.describe(r),native=r['receiver'] is engine,
                 tokens=[t for state,t,n in entries if state is r['state']]) for r in calls]
    out['rows'][backend]=dict(drives=drives,global_tokens=[t for _,t,_ in entries],delta=delta,
        distinct=engine.graph is not graph and engine.graph.edges[0] is not engine.graph.edges[1],
        equal=actual==baseline==expected,examined=actual.examined_edges,evidence=len(actual.evidence),
        restored=obs.call(engine,case)==baseline)
    print(out['rows'][backend])
Path(sys.argv[1]).write_text(json.dumps(out,sort_keys=True))
assert not o.git('status','--porcelain','--untracked-files=no')
