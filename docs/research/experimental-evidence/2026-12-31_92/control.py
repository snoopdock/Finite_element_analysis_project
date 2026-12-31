"""Paired observation of the token read by the test's effect witness."""
from dataclasses import replace
from pathlib import Path
import json
import os
import sys
import pytest

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-12-31_90'))
import probe
from pending import require_integer
o=probe.o
probe.MODE='clean'
TARGETS={'TokenCapture.installed.<locals>.effect',
         'test_real_igraph_local_occurrence_and_parity.<locals>.effect'}


class Witness(o.Observer):
    def pytest_assertion_pass(self,item,lineno,orig,expl):
        pass

    def pytest_pyfunc_call(self,pyfuncitem):
        item=pyfuncitem
        row=self.rows[item.nodeid]
        row.update(reads=[],restored=0,stops=[],emissions=[])
        changed={}
        def trace(frame,event,arg):
            if event=='return' and frame in changed:
                state,previous=changed.pop(frame)
                state.pending=previous
                row['restored']+=1
            if event!='line' or 'state' not in frame.f_locals:
                return trace
            state=frame.f_locals['state']
            if state is None or state.pending is None or frame in changed:
                return trace
            if frame.f_locals.get('cap') is not None and frame.f_locals['cap'].current is None:
                return trace
            ancestor=frame.f_back
            while ancestor and ancestor.f_code.co_name!='test_u_reapply_comparative_controls':
                ancestor=ancestor.f_back
            lane=('U' if ancestor.f_locals['baseline'] else 'P') if ancestor else 'single'
            if lane=='P' and mode!='common':
                return trace
            pending=state.pending
            assert type(pending.token) is int
            if any(r[-1]==lane for r in row['reads']):
                return trace
            assert pending.token==0
            value={'clean':0,'common':False,'boolean':False,'strict':False}[mode]
            if mode!='clean':
                changed[frame]=(state,pending)
                state.pending=replace(pending,token=value)
            row['reads'].append([frame.f_code.co_qualname,frame.f_lineno,pending.current,
                                 pending.neighbor,pending.depth,pending.token,state.pending.token,lane])
            if revision=='measured' and mode in ('strict','clean'):
                try:
                    require_integer(state.pending.token)
                finally:
                    if frame in changed:
                        owner,original=changed.pop(frame)
                        owner.pending=original
                        row['restored']+=1
            return trace
        def wrapper(frame,event,arg):
            if event=='exception' and arg[0] is AssertionError:
                row['stops'].append([frame.f_code.co_name,frame.f_lineno])
            if event=='return':
                for label in ('baseline','actual'):
                    for name,raw in frame.f_locals.get(label,[]):
                        row['emissions'].append([label,name,json.loads(raw)])
            return wrapper
        def select(frame,event,arg):
            if event=='call' and frame.f_code.co_name=='test_u_reapply_comparative_controls':
                return wrapper
            if event=='call' and frame.f_code.co_qualname in TARGETS:
                return trace
        def record(key,value):
            row['receipts'].append([key,json.loads(value)])
        before=sys.gettrace()
        try:
            sys.settrace(select)
            if revision=='e54':
                item.obj(**item.callspec.params,record_testsuite_property=record)
            else:
                probe.observe(item,record)
        finally:
            sys.settrace(before)
            assert not changed
        return True


if __name__=='__main__':
    revision,mode,out=sys.argv[1:]
    head=o.git('rev-parse','HEAD')
    assert head==('1a169dfbd543458676b499a22d96b5e1cbeccfa2' if revision=='e54' else os.environ['CANDIDATE'])
    prior=json.loads((HERE.parent/'2026-12-31_90/report90.json').read_bytes())['rows']
    ids={k for k,r in prior.items() if r['scope']=='fault pair'}
    assert len(ids)==47
    plugin=Witness(revision,ids)
    Witness.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(Witness.pytest_pyfunc_call)
    paths=sorted({i.split('::')[0] for i in ids})
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(out).write_text(json.dumps(dict(commit=head,mode=mode,tree=o.git('rev-parse','HEAD^{tree}'),
        rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert code in (0,1) and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
    for key,r in plugin.rows.items():
        count=2 if mode=='common' and 'unified_producer' in key else 1
        assert len(r['reads'])==count and r['restored']==count*int(mode!='clean'),key
        if mode=='strict':
            assert r['outcomes']['call']=='failed' and 'S190: non-integer pending occurrence' in r['failure']
        assert r['outcomes']['setup']==r['outcomes']['teardown']=='passed'
        if mode=='clean':
            assert r['outcomes']['call']=='passed',key
