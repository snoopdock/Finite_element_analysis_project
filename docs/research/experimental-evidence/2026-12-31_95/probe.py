"""Matched clean and negative assertion runs on CPython 3.11."""
from plan95 import target
import json
import os
from pathlib import Path
import sys
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'2026-12-30_88'))
import unwrapped
o = unwrapped.o

class Probe(o.Observer):
    def trace(self, frame, event, arg):
        result=super().trace(frame,event,arg)
        if event not in ('line','exception'):
            return result
        path,line,name,key=target(self.row['params']['label'])
        if frame.f_lineno!=line or frame.f_code.co_filename!=str(o.ROOT/path):
            return result
        if event=='exception' and arg[0] is AssertionError:
            self.row.setdefault('rejected',[]).append([path,line])
        if event=='line' and 'hit' not in self.row:
            local=frame.f_locals
            old=local[name]
            if key:
                assert type(old[key]) is int
                new={**old,key:old[key]+1}
                values=[old[key],new[key]]
            elif name=='after':
                new=(*old[:3],(ValueError,*old[3][1:]),*old[4:])
                assert old[3][0] is not ValueError
                values=[old[3][0].__qualname__,new[3][0].__qualname__]
            elif name=='trace':
                new=[*old,'S195-extra-effect']
                values=[old,new]
            elif name=='actual':
                from types import SimpleNamespace
                payload=old.to_dict()
                assert 'S195-extra' not in payload
                new=SimpleNamespace(analysis=old.analysis,to_dict=lambda:dict(payload,**{'S195-extra':True}))
                values=['original','extra field']
            elif name in ('expected','examined'):
                assert type(old) is int
                new=old+1
                values=[old,new]
            elif name=='tree':
                new=(old[1],old[0])
                values=[old,new]
            elif name=='reached':
                assert len(old)==1
                new=[]
                values=[1,0]
            else:
                assert old is not None
                new=None
                values=[type(old).__qualname__,None]
            self.row['hit']=[path,line,name,key,values,self.inject]
            if self.inject:
                # CPython copies locals back on return from this trace callback.
                local[name]=new
        return result

    def pytest_assertion_pass(self,item,lineno,orig,expl):
        frame = sys._getframe(1)
        while frame and not frame.f_code.co_filename.startswith(str(o.TESTS)+'/'):
            frame = frame.f_back
        if frame:
            self.row['events'].append([frame.f_code.co_filename.removeprefix(str(o.ROOT)+'/'),lineno,'pass',expl])


def main(mode, output):
    epoch=mode.removesuffix('_fault')
    inject=mode.endswith('_fault')
    prior=json.loads((HERE.parent/'2026-12-31_92/decisions.json').read_bytes())['rows']
    ids={k for k,v in prior.items() if v['scope']=='registered methods'
         and v['behavior']=='INSUFFICIENT_EVIDENCE' and not k.endswith('-B]')}
    head,tree = o.git('rev-parse','HEAD'),o.git('rev-parse','HEAD^{tree}')
    if epoch=='candidate':
        assert head==os.environ['CANDIDATE']
        o.current=unwrapped.measure
    else:
        pin=o.ledger(80)['replays'][epoch]['receipt']
        assert (head,tree)==(pin['commit'],pin['tree'])
    assert len(ids)==83
    paths=sorted({i.split('::')[0] for i in ids})
    for path in paths:
        assert o.git('hash-object',path)==o.ledger(85)['catalog']['files'][path]
    Probe.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(Probe.pytest_pyfunc_call)
    probe=Probe('inner' if epoch=='candidate' else epoch,ids)
    probe.inject=inject
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[probe])
    Path(output).write_text(json.dumps(dict(commit=head,tree=tree,mode=mode,rows=probe.rows,
        sources=probe.sources,exit=int(code)),sort_keys=True))
    assert not o.git('status','--porcelain','--untracked-files=no')
    assert set(probe.rows)==ids and int(code)==int(inject)
    for row in probe.rows.values():
        assert row['outcomes']==dict(setup='passed',call='failed' if inject else 'passed',teardown='passed')
        assert not row.get('missing')
        assert 'hit' in row
        assert row.get('rejected',[])==([row['hit'][:2]] if inject else [])


if __name__=='__main__':
    main(*sys.argv[1:])
