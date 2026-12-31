"""S1.90. Observe actual receiver returns without forwarding trusted methods."""
from contextlib import contextmanager, ExitStack, nullcontext
from dataclasses import replace
import inspect
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
import pytest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-12-30_88'))
import measure
import unwrapped
o=measure.o


class CaptureBridge:
    """Replace only the requested observer hooks in three historical test modules."""
    def __init__(self,p):
        self.p=p
        self.log=[]
        self.token=None

    def object(self,owner,name,value,*args,**kwargs):
        if name=='walk' and getattr(value,'__name__','')=='shared':
            return nullcontext()
        if name=='_candidate_edges' and not isinstance(owner,type):
            free=inspect.getclosurevars(value).nonlocals
            if value.__name__=='changed':
                return self.swap(owner,free['reached'])
            if value.__name__=='candidates' and 'self' in free:
                self.token=free['self']
                return nullcontext()
            if value.__name__=='candidate':
                return self.listen(owner,free['cap'],None)
            if value.__name__=='candidates' and 'events' in free:
                return self.listen(owner,None,free['events'])
            raise AssertionError('unexpected candidate hook')
        return patch.object(owner,name,value,*args,**kwargs)

    @contextmanager
    def swap(self,engine,reached):
        # The old writable token array no longer exists. Inject the same two
        # positions at publication of a new immutable candidate sequence.
        w,k=self.p.candidate.walk,self.p.kernel
        finish=w._f2k6b_finish
        def reversed_tokens(builder):
            rows=finish(builder)
            if sys._getframe(1).f_code is engine._candidate_edges.__func__.__code__ and len(rows)==2:
                assert type(rows) is k.SealedRows and rows[0][0] is rows[1][0]
                tokens=tuple(r.token for r in rows.records)
                assert tokens==(0,1) and not reached
                out=k.SealedRows(tuple(replace(r,token=t) for r,t in zip(rows.records,tokens[::-1])))
                reached.append((sys._getframe(1).f_locals['node_id'],tuple(r.token for r in out.records)))
                assert tuple(r.token for r in rows.records)==tokens
                return out
            return rows
        with patch.object(w,'_f2k6b_finish',reversed_tokens):
            yield

    @contextmanager
    def listen(self,engine,cap,events):
        p=self.p
        obs,k,w=p.obs,p.kernel,p.candidate.walk
        token=self.token
        if cap is not None:
            assert token.cap is cap and token.engine is engine
        base=w.GraphTraversalEngine.walk.__code__
        method=engine._candidate_edges.__func__
        producer=method.__code__
        previous=sys.getprofile()
        assert previous and w._binding_policy(engine)
        active={}
        def profile(frame,event,arg):
            previous(frame,event,arg)
            if event not in ('call','return'):
                return
            code=frame.f_code
            if code is not base and code is not producer:
                return
            loc=frame.f_locals
            if loc[code.co_varnames[0]] is not engine:
                if cap is not None and code is base and event=='call':
                    cap.parity_calls+=1
                return
            assert w._binding_policy(engine) and engine._candidate_edges.__func__ is method
            if code is base:
                if cap is None:
                    return
                if event=='call':
                    assert cap.current is None
                    selector=loc['relation_types']
                    assert selector is None or isinstance(selector,(list,tuple,set,frozenset))
                    order=obs.spec.digest(dict(vertices=[n.node_id for n in engine.graph.nodes],
                        edges=[dict(source=e.source_id,target=e.target_id,relation=e.relation_type,
                            attributes=e.attributes,metadata=e.metadata) for e in engine.graph.edges]))
                    cap.current=dict(id=f'{cap.label}:{len(cap.calls)}',backend=cap.backend,
                        snapshot_order=order,selector_input=None if selector is None else tuple(sorted(selector)),
                        root=loc['start_node'],direction=obs.enum_value(loc['direction']),
                        depth=loc['max_depth'],K=loc['max_steps'],B=loc['max_visited_nodes'],
                        expansions=[],events=[],end=None)
                    cap.calls.append(cap.current)
                else:
                    cap.current.update(end='returned' if arg is not None else 'fault',result=arg)
                    cap.current=None
                return
            if event=='call':
                node=loc[code.co_varnames[1]]
                active[frame]=node
                if cap is not None:
                    selector=loc['relation_types']
                    cap.local=dict(ordinal=len(cap.current['expansions']),node=node,
                        direction=obs.enum_value(loc['direction']),
                        selector=None if selector is None else tuple(sorted(selector)),
                        native_batches=[],candidates=None)
                    cap.current['expansions'].append(cap.local)
                return
            node=active.pop(frame)
            assert type(arg) is k.SealedRows
            pairs=tuple((k.token_at(arg,i),v) for i,(_,v) in enumerate(arg))
            assert all(type(t) is int and 0<=t<len(engine.graph.edges) and engine.graph.edges[t] is edge
                       for (t,_),(edge,_) in zip(pairs,arg))
            self.log.append((type(engine).__name__,node,pairs))
            if cap is None:
                events.append(('candidates',node,pairs))
            else:
                token.rows.append((node,tuple(t for t,_ in pairs)))
                groups=tuple((cap.positions[id(edge)],v) for edge,v in arg)
                cap.local['candidates']=groups
                cap.current['events'].append(('candidates',node,groups))
                cap.local=None
        sys.setprofile(profile)
        try:
            yield
        finally:
            sys.setprofile(previous)
        assert not active and self.log and w._binding_policy(engine)


def observe(item,record):
    import test_f2k6_production_traversal as p
    bridge=CaptureBridge(p)
    route=measure.measure if 'unified_producer' in item.nodeid else unwrapped.measure
    with ExitStack() as stack:
        if MODE=='clean':
            for module in (p,p.obs,p.candidate):
                stack.enter_context(patch.object(module,'patch',bridge))
        route(item,record)
    if MODE=='clean':
        assert bridge.log
        record('registered_returns',json.dumps(bridge.log))


if __name__=='__main__':
    MODE=sys.argv[1]
    assert MODE in ('clean','forwarded')
    o.current=observe
    o.Observer.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(o.Observer.pytest_pyfunc_call)
    prior=json.loads((HERE.parent/'2026-12-30_88/report.json').read_bytes())['rows']
    ids={key for key,v in prior.items() if 'paired_examined' in v}
    assert len(ids)==62 and o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    paths=sorted({i.split('::')[0] for i in ids})
    plugin=o.Observer('inner',ids)
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(sys.argv[2]).write_text(json.dumps(dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),
        python=sys.version,rows=plugin.rows,sources=plugin.sources,exit=int(code)),sort_keys=True))
    assert not o.git('status','--porcelain','--untracked-files=no')
    assert set(plugin.rows)==ids and code in (0,1)
    for key,row in plugin.rows.items():
        expected='passed' if MODE=='clean' or prior[key]['inner']=='pass' else 'failed'
        assert row['outcomes']==dict(setup='passed',call=expected,teardown='passed') and not row.get('missing'),key
