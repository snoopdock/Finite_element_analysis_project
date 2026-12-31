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
from guard import require_occurrence, OccurrenceTokenError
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
        lanes=['P','U'] if revision=='e54' and 'unified_producer' in item.nodeid else ['single']
        expected=positions[item.nodeid]
        row.update(attempts=[])
        def run(target=None):
            reads={lane:[] for lane in lanes}
            attempt=dict(target=target,reads=reads,restored=0)
            row['attempts'].append(attempt)
            seen=set()
            def trace(frame,event,arg):
                if event!='line' or frame in seen or 'state' not in frame.f_locals:
                    return trace
                state=frame.f_locals['state']
                if state is None or state.pending is None:
                    return trace
                if frame.f_locals.get('cap') is not None and frame.f_locals['cap'].current is None:
                    return trace
                seen.add(frame)
                ancestor=frame.f_back
                while ancestor and ancestor.f_code.co_name!='test_u_reapply_comparative_controls':
                    ancestor=ancestor.f_back
                lane=('U' if ancestor.f_locals['baseline'] else 'P') if ancestor else 'single'
                pending=state.pending
                pos=len(reads[lane])
                token,*context=expected[pos]
                assert [pending.current,pending.neighbor,pending.depth]==context
                if lane==target:
                    assert pos==0 and type(pending.token) is int and pending.token==token==0
                    state.pending=replace(pending,token=None if mode=='missing' else False)
                try:
                    value=state.pending.token
                    reads[lane].append([value,*context,frame.f_code.co_qualname,frame.f_lineno])
                    require_occurrence(value,token)
                finally:
                    if lane==target:
                        state.pending=pending
                        assert state.pending is pending
                        attempt['restored']+=1
                return trace
            def select(frame,event,arg):
                if event=='call' and frame.f_code.co_qualname in TARGETS:
                    return trace
            def record(key,value):
                if target is None:
                    row['receipts'].append([key,json.loads(value)])
            before=sys.gettrace()
            profile=sys.getprofile()
            try:
                sys.settrace(select)
                if revision=='e54':
                    item.obj(**item.callspec.params,record_testsuite_property=record)
                else:
                    probe.observe(item,record)
            except OccurrenceTokenError as exc:
                assert target and attempt['restored']==1 and len(reads[target])==1
                assert str(exc)==('missing' if mode=='missing' else 'non-integer')
                attempt['reason']=str(exc)
            else:
                assert target is None and all(len(v)==len(expected) for v in reads.values())
            finally:
                sys.settrace(before)
                seen.clear()
                assert sys.getprofile() is profile
        if mode!='clean':
            for lane in lanes:
                run(lane)
        run()
        return True


if __name__=='__main__':
    revision,mode,out=sys.argv[1:]
    head=o.git('rev-parse','HEAD')
    assert head==('1a169dfbd543458676b499a22d96b5e1cbeccfa2' if revision=='e54' else os.environ['CANDIDATE'])
    prior=json.loads((HERE.parent/'2026-12-31_90/report90.json').read_bytes())['rows']
    ids={k for k,r in prior.items() if r['scope']=='fault pair'}
    positions=json.loads((HERE/'positions.json').read_bytes())
    assert len(ids)==47 and mode in ('clean','missing','boolean')
    if revision=='measured' and mode=='clean':
        ids=set(positions)
        assert len(ids)==62
    plugin=Witness(revision,ids)
    Witness.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(Witness.pytest_pyfunc_call)
    paths=sorted({i.split('::')[0] for i in ids})
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(out).write_text(json.dumps(dict(commit=head,mode=mode,tree=o.git('rev-parse','HEAD^{tree}'),
        rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert code==0 and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
    assert all(set(r['outcomes'].values())=={'passed'} for r in plugin.rows.values())
