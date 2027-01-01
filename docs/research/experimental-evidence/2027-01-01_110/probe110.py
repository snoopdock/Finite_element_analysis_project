"""S1.110. NetworkX context delivery and separate walk and adjacency counters."""
import ast
from copy import copy
from types import SimpleNamespace as Box
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'2027-01-01_105'))
import probe105 as parent
routes,o=parent.routes,parent.o
PINS=dict(parent.PINS,stage='fa59e3afa25282555d69ac069aa0c5b783101b91')
TARGETS = set(map(str,range(123,130)))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def signature(s,x,env):
    if s==123:
        where=env['positions'](x['engine'].graph)
        return tuple(where[id(e)] for e in x['edges'])
    if s==124:
        return tuple(x['calls']),x['delivery']
    if s==125:
        return (x['counts']['queries_attempted'],)
    if s==129:
        return tuple(x['reached']),x['result']==x['original'],x['delivery']
    ctx=x['context']
    return tuple(ctx[k] for k in KEYS[s])


KEYS={126:('adjacency_queries_attempted',),127:('adjacency_queries_failed','parity_failures'),
      128:('adjacency_queries_succeeded','parity_verified')}


def evaluate(site,local,env,expr,nodeid,delivery):
    s=int(site)
    local['delivery']=tuple(delivery)
    backend=local.get('backend','networkx')
    mode=local['mode'] if s==129 else 'missing' if local['fault'] else 'positive'
    clean=signature(s,local,env)
    trials=[]
    def test(label=None,accept=False,**delta):
        x={**local,**delta}
        passed=bool(eval(expr,{**env,**x}))
        assert passed is (label is None or accept),(site,label,passed)
        observed=signature(s,x,env)
        if label:
            trials.append([label,passed])
        if checked is not None:
            try:
                checked(site,backend,mode,observed)
            except ValueError as exc:
                assert label and str(exc)==site
            else:
                assert label is None,(site,label)
    test()
    if s==123:
        a,b,c=local['edges']
        test('swap_equal',edges=(b,a,c))
        test('repeat',edges=(a,a,c))
        test('omit',edges=(a,b))
        test('reverse',edges=(c,b,a))
    elif s==124:
        calls=local['calls']
        a,b,c=calls[0]
        test('no_call',calls=[])
        test('two_calls',calls=calls*2)
        test('swap',calls=[(b,a,c)])
        test('omit',calls=[(a,b)])
        test('repeat',calls=[(a,a,c)])
        for i,r in enumerate((a,b,c)):
            def change(label,value):
                records=list(calls[0])
                records[i]=value
                test(label+str(i),True,calls=[tuple(records)])
            change('float',(float(i),*r[1:]))
            if i<2:
                change('bool',(bool(i),*r[1:]))
            change('payload',(*r[:4],{'variant':bool(r[4]['variant'])},*r[5:]))
            change('ref',(*r[:-1],('a','b',99)))
        test('delivery',True,delivery=())
    elif s==129:
        test('unreached',reached=[])
        test('other',result=None)
        test('partial',True,reached=['a'])
        test('reordered',True,reached=local['reached'][::-1])
        test('read_path',True,delivery=(('unexpected',()),))
    else:
        name='counts' if s==125 else 'context'
        for key in (('queries_attempted',) if s==125 else KEYS[s]):
            value=local[name][key]
            for label,bad in [('changed',1-value),('bool',bool(value)),('float',float(value))]:
                test(key+'_'+label,label!='changed',**{name:{**local[name],key:bad}})
    test()
    return [backend,mode,clean,trials]


checked=None
class Observer(parent.Observer):
    @pytest.hookimpl(tryfirst=True)
    def pytest_pyfunc_call(self,pyfuncitem):
        self.delivery=[]
        if not any(x in pyfuncitem.nodeid for x in ('context_False','context_True','_bypass','_ignored_perturbed')):
            return super().pytest_pyfunc_call(pyfuncitem)
        previous=sys.getprofile()
        def observe(frame,event,value):
            if event!='return' or frame.f_code.co_name not in ('observed','perturbed'):
                return
            if not frame.f_code.co_filename.endswith('/test_f2k5b_occurrence_observation.py'):
                return
            if value is None:
                return
            assert type(value) in (tuple,type(iter(())))
            ids=tuple(r.occurrence_id for r in copy(value))
            self.delivery.append((frame.f_locals['node'],ids))
        try:
            sys.setprofile(observe)
            return super().pytest_pyfunc_call(pyfuncitem)
        finally:
            sys.setprofile(previous)
            assert sys.getprofile() is previous

    def pytest_assertion_pass(self,item,lineno,orig,expl):
        if not getattr(self,'active',False):
            return
        f=sys._getframe(1)
        while f and not f.f_code.co_filename.startswith(str(o.TESTS)+'/'):
            f=f.f_back
        if not f:
            return
        self.position+=1
        entry=sites.get((f.f_code.co_filename,lineno))
        if not entry:
            return
        site,expr=entry
        self.active=False
        try:
            local=dict(f.f_locals)
            details=evaluate(site,local,f.f_globals,expr,item.nodeid,self.delivery)
        finally:
            self.active=True
        self.rows[item.nodeid]['events'].append([self.position,site,details,
            digest(re.sub('0x[0-9a-f]+','ADDRESS',expl[:1200]))])
if __name__=='__main__':
    epoch,out = sys.argv[1:]
    parent.epoch=epoch
    assert __debug__ and sys.version_info[:2]==(3,11)
    assert o.git('rev-parse','HEAD')==PINS[epoch]
    routes.historical = epoch in ('e46','e54')
    routes.prior = json.loads((ROOT/'2026-12-31_92/decisions.json').read_bytes())['rows']
    sites,registry,unwind_results = {},{},{}
    parent.registry,parent.unwind_results=registry,unwind_results
    for r in csv.DictReader((ROOT/'2026-12-31_100/coverage.csv').open()):
        if r['site'] not in TARGETS:
            continue
        path = o.ROOT/r['file']
        assert o.git('hash-object',r['file'])==r['blob']
        stmt, = [x for x in ast.walk(ast.parse(path.read_bytes())) if isinstance(x,ast.Assert) and x.lineno==int(r['line'])]
        assert ast.unparse(stmt)==r['expression']
        sites[str(path),stmt.lineno] = r['site'],compile(ast.Expression(stmt.test),str(path),'eval')
    ids = {k for k,r in routes.prior.items() if (r['epoch']==epoch if routes.historical else r['scope']!='historical E')}
    plugin = Observer(epoch,ids)
    paths = sorted({k.split('::')[0] for k in ids})
    code = pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(out).write_text(json.dumps(dict(commit=PINS[epoch],tree=o.git('rev-parse','HEAD^{tree}'),
        unwind=unwind_results,registry=registry,rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert not code and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
