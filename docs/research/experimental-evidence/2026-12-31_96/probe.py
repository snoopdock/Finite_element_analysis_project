"""Run unchanged procedures and challenge a single witness in one lane per process."""
import json
import os
from pathlib import Path
import sys
import pytest
from plan96 import target

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-12-30_88'))
import measure
o=measure.o
P='tests/structural_organization/test_f2k6b2_correction_candidates.py'
U='tests/structural_organization/test_f2k6b2d2a_unified_producer.py'


def change(name,value,line):
    if name=='data':
        if line!=269:
            return dict(value,effects=[*value['effects'],'extra']),[value['effects'],[*value['effects'],'extra']]
        return dict(value,examined=value['examined']+1),[value['examined'],value['examined']+1]
    if name=='rows':
        return (),[len(value),0]
    if name=='before':
        return list(reversed(value)),[value,list(reversed(value))]
    if name=='expected':
        return None,['TraversalResult',None]
    altered=[*value,'extra']
    return altered,[value,altered]


class Probe(o.Observer):
    def pytest_assertion_pass(self,item,lineno,orig,expl):
        if lineno==self.line:
            f=sys._getframe(1)
            while f and not f.f_code.co_filename.startswith(str(o.TESTS)+'/'):
                f=f.f_back
            if f and f.f_code.co_filename==self.path:
                self.row['passes'].append(self.row['hits'][-1][0])

    def trace(self,f,event,arg):
        code=f.f_code
        if event=='call':
            src=code.co_filename
            if src.startswith(('<f2k5d:6b2-legacy:', '<f2k5d:6b2-paired:', '<f2k5d:6b2d2a-U:')):
                _,tag,cls,method=src[:-1].split(':')
                if code.co_name==method:
                    self.row['producers'].append([tag,cls+'.'+method])
                else:
                    self.row['other_frames']+=1
            elif code in self.methods and sys.getprofile() is not None:
                receiver=f.f_locals[code.co_varnames[0]]
                route='trusted' if self.comp.walk._binding_policy(receiver) else 'legacy'
                self.row['producers'].append([route,self.methods[code]])
            if src==self.path and code.co_name==self.fn:
                return self.trace
            if src==str(o.ROOT/U) and code.co_name=='test_u_reapply_comparative_controls':
                return self.wrapper
            return
        if f.f_lineno==self.line:
            if event=='line' and f not in self.seen:
                self.seen.add(f)
                parent=f.f_back
                lane=('U' if parent.f_locals['baseline'] else 'P') if self.mode=='e54' else 'M'
                local=f.f_locals
                value=local[self.name]
                if self.line==478:
                    new=[]
                    delta=[list(value),new]
                else:
                    new,delta=change(self.name,value,self.line)
                self.row['hits'].append([lane,delta,len(self.row['producers'])])
                if lane==inject:
                    local[self.name]=new
            elif event=='exception' and arg[0] is AssertionError:
                self.row['rejections'].append([self.row['hits'][-1][0],self.line])
        return self.trace

    def wrapper(self,f,event,arg):
        if event=='return':
            self.row['pair']=[[[k,json.loads(v)] for k,v in f.f_locals.get(key,[])]
                              for key in ('baseline','actual')]
        return self.wrapper

    @pytest.hookimpl(tryfirst=True)
    def pytest_pyfunc_call(self,pyfuncitem):
        import test_f2k6b2_correction_candidates as comp
        self.comp=comp
        self.methods={fn.__code__:cls.__name__+'.'+name for (cls,name),fn in comp.ORIGINAL.items()}
        item=pyfuncitem
        self.row=self.rows[item.nodeid]
        self.row.update(hits=[],other_frames=0,producers=[],passes=[],rejections=[])
        self.line,self.name=target(item.callspec.params['label'])
        self.fn=item.callspec.params['procedure'].__name__
        self.path=str(o.ROOT/P)
        self.source(P)
        self.source(U)
        self.seen=set()
        before=(sys.gettrace(),sys.getprofile(),comp.installed,comp.kernel.drive,comp.kernel.token_at)
        try:
            return super().pytest_pyfunc_call(item)
        finally:
            self.seen.clear()
            assert before==(sys.gettrace(),sys.getprofile(),comp.installed,comp.kernel.drive,comp.kernel.token_at)
            assert all(getattr(cls,n) is fn for (cls,n),fn in comp.ORIGINAL.items())
            self.row['restored']=True


if __name__=='__main__':
    epoch,inject,out=sys.argv[1:]
    prior=json.loads((HERE.parent/'2026-12-31_92/decisions.json').read_bytes())['rows']
    ids={k for k,r in prior.items() if r['scope']=='producer receipt'}
    head=o.git('rev-parse','HEAD')
    assert len(ids)==51 and head==('1a169dfbd543458676b499a22d96b5e1cbeccfa2' if epoch=='e54' else os.environ['CANDIDATE'])
    o.current=measure.measure
    probe=Probe('e54' if epoch=='e54' else 'inner',ids)
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',U],plugins=[probe])
    Path(out).write_text(json.dumps(dict(commit=head,tree=o.git('rev-parse','HEAD^{tree}'),epoch=epoch,
        inject=inject,rows=probe.rows,sources=probe.sources,exit=int(code)),sort_keys=True))
    assert not o.git('status','--porcelain','--untracked-files=no')
    assert set(probe.rows)==ids and int(code)==int(inject!='clean')
    for k,r in probe.rows.items():
        line,_=target(r['params']['label'])
        assert r['outcomes']==dict(setup='passed',call='passed' if inject=='clean' else 'failed',teardown='passed'),k
        assert r['restored'] and r['rejections']==([] if inject=='clean' else [[inject,line]]),k
        assert r['passes']==({'P':[],'U':['P'],'M':[]}.get(inject,['P','U'] if epoch=='e54' else ['M'])),k
