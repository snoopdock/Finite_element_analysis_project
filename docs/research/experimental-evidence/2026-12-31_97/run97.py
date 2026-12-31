"""Challenge a test-local observation or pending token on exactly one path."""
from dataclasses import replace
from pathlib import Path
import json
import os
import sys
import pytest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-12-31_90'))
import probe
o=probe.o
probe.MODE='clean'
SPEC='tests/structural_organization/test_f2k5a_reference_qualification.py'
IG='tests/structural_organization/test_f2k6_production_traversal.py'
EFFECT='test_real_igraph_local_occurrence_and_parity.<locals>.effect'


def lane(f):
    if epoch=='measured':
        return 'M'
    while f and f.f_code.co_name!='test_u_reapply_comparative_controls':
        f=f.f_back
    return ('U' if f.f_locals['baseline'] else 'P') if f else 'B'


class Observer(o.Observer):
    def pytest_assertion_pass(self,item,lineno,orig,expl):
        if lineno==345 and 'observed.events' in orig:
            self.row['passed'].append(self.row['reads'][-1][0])

    def trace(self,f,event,arg):
        if event=='call':
            if f.f_code.co_name=='check_prefix' and f.f_code.co_filename==str(o.ROOT/SPEC):
                return self.prefix
            if mode=='second' and self.nonempty and f.f_code.co_qualname==EFFECT:
                return self.effect

    def prefix(self,f,event,arg):
        if f.f_lineno==345 and event=='line' and f not in self.seen:
            self.seen.add(f)
            side=lane(f)
            local=f.f_locals
            obs=local['observed']
            original=obs.events
            altered=original
            if side==self.target:
                if self.nonempty:
                    assert mode=='first'
                    i=next(i for i,e in enumerate(original) if e[0]=='effect')
                    e=original[i]
                    assert type(e[1]) is int
                    altered=original[:i]+((e[0],e[1]+1,*e[2:]),)+original[i+1:]
                elif mode=='first':
                    altered=original[1:]
                else:
                    altered=original+(('effect',0,'unexpected'),)
            result=local['result']
            self.row['reads'].append([side,original,altered,result.examined_edges,len(result.steps),
                                      len(result.hits),result.stop_reason])
            if side==self.target:
                local['observed']=replace(obs,events=altered)
        if event=='exception' and arg[0] is AssertionError:
            self.row['stop'].append([lane(f),SPEC,f.f_lineno,'AssertionError'])
        return self.prefix

    def effect(self,f,event,arg):
        if event=='line' and f.f_lineno==262 and lane(f)==self.target and not self.row['missing']:
            state=f.f_locals['state']
            pending=state.pending
            assert type(pending.token) is int and pending.token==0
            self.row['missing']=[self.target,pending.token,None]
            self.changed[f]=(state,pending)
            state.pending=replace(pending,token=None)
        if event=='exception' and f in self.changed:
            self.row['stop'].append([lane(f),IG,f.f_lineno,arg[0].__name__])
        if event=='return' and f in self.changed:
            state,original=self.changed.pop(f)
            state.pending=original
            self.row['restored']=state.pending is original
        return self.effect

    @pytest.hookimpl(tryfirst=True)
    def pytest_pyfunc_call(self,pyfuncitem):
        k=pyfuncitem.nodeid
        self.nonempty=prior[k]['examined']>0
        self.target=('M' if epoch=='measured' else 'B' if prior[k]['route']=='B' else side_arg)
        if mode=='clean':
            self.target=None
        self.seen=set()
        self.changed={}
        self.rows[k].update(target=self.target,reads=[],stop=[],missing=[],passed=[],restored=False)
        self.source(SPEC)
        self.source(IG)
        self.source(k.split('::')[0])
        before=(sys.gettrace(),sys.getprofile())
        try:
            return super().pytest_pyfunc_call(pyfuncitem)
        finally:
            self.seen.clear()
            assert not self.changed and before==(sys.gettrace(),sys.getprofile())


if __name__=='__main__':
    epoch,side_arg,mode,out=sys.argv[1:]
    head=o.git('rev-parse','HEAD')
    assert head==('1a169dfbd543458676b499a22d96b5e1cbeccfa2' if epoch=='e54' else os.environ['CANDIDATE'])
    prior=json.loads((HERE.parent/'2026-12-31_90/report90.json').read_bytes())['rows']
    ids={k for k,r in prior.items() if (not r['examined'] or '[igraph_' in k)
         and (side_arg!='U' or r['route']=='P')}
    assert len(ids)==(14 if side_arg=='U' else 20)
    o.current=probe.observe
    plugin=Observer('e54' if epoch=='e54' else 'inner',ids)
    paths=sorted({k.split('::')[0] for k in ids})
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(out).write_text(json.dumps(dict(commit=head,tree=o.git('rev-parse','HEAD^{tree}'),epoch=epoch,
        side=side_arg,mode=mode,rows=plugin.rows,sources=plugin.sources,exit=int(code)),sort_keys=True))
    assert not o.git('status','--porcelain','--untracked-files=no')
    assert set(plugin.rows)==ids and int(code)==int(mode!='clean')
    for k,r in plugin.rows.items():
        assert r['outcomes']==dict(setup='passed',call='passed' if mode=='clean' else 'failed',teardown='passed'),k
        null=mode=='second' and prior[k]['examined']>0
        assert r['stop']==([] if mode=='clean' else [[r['target'],IG,264,'TypeError']] if null
                           else [[r['target'],SPEC,345,'AssertionError']]),k
        assert r['restored'] is null
