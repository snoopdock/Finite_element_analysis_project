"""Measure exact receivers and a single forwarding override on the same fixtures."""
from pathlib import Path
import sys
import os
import json
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'s187'))
import observe as o
import test_f2k6_production_traversal as p
import test_f2k6b2d2a_unified_producer as u
import test_f2k6c3_consumer_conformance as cc
import test_f2k6c4_historical_disposition as latest

obs,k,w=cc.obs,cc.k,cc.w


def check(label,args):
    alias=label.startswith('alias_') or label=='trusted_alias'
    if alias:
        case,graph=obs.alias_graph()
        backend=args[0] if args else 'reference'
        engine=(obs.service_module.SemanticGraphAnalysisService(graph).engine.traversal_engine
                if backend=='reference_owned' else obs.make_engine(backend,graph))
        assert (engine.graph.edges[0] is engine.graph.edges[1])==backend.startswith('reference')
    else:
        backend='igraph' if label.startswith('igraph_') else args[0]
        case=args[-1]
        engine=obs.make_engine(backend,obs.spec.build_graph(case))
    assert w._binding_policy(engine)
    before=obs.snapshot(engine)
    baseline=obs.call(engine,case)
    delta=obs.delta(before,obs.snapshot(engine))
    obs.spec.check_math(case,baseline)
    def run(trust):
        before=obs.snapshot(engine)
        admission=w._binding_admit
        real=k.State.begin
        batches,states,effects=[],[],[]
        def admit(receiver,node,rows):
            value=admission(receiver,node,rows)
            if receiver is engine:
                assert w._binding_policy(receiver) is trust
                assert type(value) is (k.SealedRows if trust else list)
                pairs=[(k.token_at(value,i),n) for i,(edge,n) in enumerate(value)]
                if trust:
                    assert tuple(pairs)==tuple(obs.spec.incidences(case,node))
                    assert all(type(t) is int and engine.graph.edges[t] is edge
                               for (t,_),(edge,n) in zip(pairs,value))
                else:
                    assert all(t is None for t,n in pairs)
                batches.append((node,pairs))
                states.append(sys._getframe(2).f_locals.get('state'))
            return value
        def begin(state,token,neighbor):
            pending=real(state,token,neighbor)
            if pending is not None and any(state is s for s in states):
                effects.append((pending.token,pending.current,pending.neighbor,pending.depth))
            return pending
        with patch.object(w,'_binding_admit',admit),patch.object(k.State,'begin',begin):
            value=obs.call(engine,case)
        assert value==baseline and obs.delta(before,obs.snapshot(engine))==delta
        assert batches and all(isinstance(s,k.State) and s is states[0] for s in states)
        assert len(effects)==value.examined_edges
        assert all((type(e[0]) is int if trust else e[0] is None) for e in effects)
        return dict(trust=trust,batches=batches,effects=effects,examined=value.examined_edges,
                    stop=value.stop_reason,delta=delta)
    clean=run(True)
    provider=engine._candidate_edges
    with patch.object(engine,'_candidate_edges',lambda *a,**kw:provider(*a,**kw)):
        assert not w._binding_policy(engine)
        wrapped=run(False)
    assert w._binding_policy(engine) and run(True)==clean
    assert [(n,[b for _,b in pairs]) for n,pairs in clean['batches']]==[(n,[b for _,b in pairs]) for n,pairs in wrapped['batches']]
    assert [v[1:] for v in clean['effects']]==[v[1:] for v in wrapped['effects']]
    if alias:
        assert [e[0] for e in clean['effects']]==[0,1] and len(baseline.evidence)==1
    extra=[]
    if label=='alias_swap':
        latest.test_current_alias_swap_discriminator(lambda key,value:extra.append(json.loads(value)))
    return dict(args=o.encode(args),backend=backend,clean=clean,wrapped=wrapped,restored=True,extra=extra)


if __name__=='__main__':
    assert o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    ids={key.split('[')[1][:-1]:key for key,v in o.ledger(85)['catalog']['audit'].items()
         if v[1]=='composite' and 'comparative_feasibility' not in key}
    result=dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),rows={})
    for label,fn,args in (*p.FOCUSED,*u.PROCEDURES):
        if label.startswith(('p6_','native_','igraph_','alias_','trusted_alias')) and not label.startswith('native_legacy'):
            print(label,flush=True)
            result['rows'][ids[label]]=check(label,args)
    assert len(result['rows'])==62 and not o.git('status','--porcelain','--untracked-files=no')
    Path(sys.argv[1]).write_text(json.dumps(result,sort_keys=True))
