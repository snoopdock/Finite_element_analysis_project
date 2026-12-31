"""Exercise the actual post-admission pending token. No production source edits."""
from contextlib import contextmanager
from dataclasses import replace
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
import pytest
import probe

o=probe.o
probe.MODE='clean'


def require_integer(value):
    if type(value) is not int:
        raise AssertionError('S190: non-integer pending occurrence')


class PendingProbe(probe.CaptureBridge):
    @contextmanager
    def listen(self,engine,cap,events):
        w,k=self.p.candidate.walk,self.p.kernel
        admit=w._binding_admit
        states=[]
        evidence=dict(injected=[],pending=[],invalid=[])
        def admission(receiver,node,rows):
            actual=admit(receiver,node,rows)
            if receiver is not engine:
                return actual
            assert w._binding_policy(receiver) and type(actual) is k.SealedRows
            state=sys._getframe(2).f_locals['state']
            assert type(state) is k.State and (not states or state is states[0])
            states.append(state)
            if MODE!='baseline' and not evidence['injected'] and actual.records:
                first=actual.records[0]
                assert type(first.token) is int and first.token==0
                value=None if MODE=='missing' else False
                evidence['injected'].append([node,first.token,value])
                return k.SealedRows((replace(first,token=value),)+actual.records[1:])
            return actual
        with super().listen(engine,cap,events), patch.object(w,'_binding_admit',admission):
            previous=sys.getprofile()
            def profile(frame,event,arg):
                previous(frame,event,arg)
                if event=='return' and frame.f_code is k.State.begin.__code__ and arg is not None:
                    if states and frame.f_locals['self'] is states[0]:
                        evidence['pending'].append((arg.token,arg.current,arg.neighbor,arg.depth))
                        if type(arg.token) is not int:
                            evidence['invalid'].append(len(evidence['pending'])-1)
                        if MODE in ('strict','baseline'):
                            require_integer(arg.token)
            sys.setprofile(profile)
            try:
                yield
            finally:
                sys.setprofile(previous)
                record_evidence('pending_probe',json.dumps(evidence))


def run(item,record):
    global record_evidence
    record_evidence=record
    with patch.object(probe,'CaptureBridge',PendingProbe):
        probe.observe(item,record)


if __name__=='__main__':
    MODE=sys.argv[1]
    assert MODE in ('baseline','missing','boolean','strict')
    o.current=run
    o.Observer.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(o.Observer.pytest_pyfunc_call)
    prior=json.loads((probe.HERE.parent/'2026-12-30_88/report.json').read_bytes())['rows']
    ids={key for key,v in prior.items() if 'paired_examined' in v and
         (MODE=='baseline' or (v['paired_examined'] and not key.endswith('[alias_swap]')))}
    assert len(ids)==(62 if MODE=='baseline' else 47)
    assert o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    paths=sorted({i.split('::')[0] for i in ids})
    plugin=o.Observer('inner',ids)
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(sys.argv[2]).write_text(json.dumps(dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),
        mode=MODE,rows=plugin.rows,sources=plugin.sources,exit=int(code)),sort_keys=True))
    assert set(plugin.rows)==ids and code in (0,1) and not o.git('status','--porcelain','--untracked-files=no')
    for key,row in plugin.rows.items():
        assert row['outcomes']['setup']==row['outcomes']['teardown']=='passed'
        evidence,=[v for n,v in row['receipts'] if n=='pending_probe']
        if MODE=='baseline':
            assert not evidence['invalid'] and not evidence['injected']
            assert len(evidence['pending'])==prior[key]['paired_examined']
            assert row['outcomes']['call']=='passed'
        else:
            assert len(evidence['injected'])==1 and evidence['invalid']==[0]
            assert evidence['pending'][0][0] is (None if MODE=='missing' else False)
            if MODE=='strict':
                assert row['outcomes']['call']=='failed' and 'S190: non-integer pending occurrence' in row['failure']
