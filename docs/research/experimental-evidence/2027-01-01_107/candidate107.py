"""S1.107. Probe request and expansion bindings on observed assertion visits."""
import ast
from collections.abc import Mapping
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
PINS=dict(parent.PINS,stage='1593da0f19d13667fddc489df157869f77f91ced')
TARGETS = set(map(str,range(92,96)))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def wire(x):
    if x is None or type(x) in (str,int,bool,float):
        return [type(x).__name__,x]
    if isinstance(x,Mapping):
        return [type(x).__name__,sorted([[wire(k),wire(v)] for k,v in x.items()])]
    if isinstance(x,(list,tuple)):
        return [type(x).__name__,list(map(wire,x))]
    raise ValueError(type(x).__name__)


def evaluate(site,local,env,expr):
    from test_f2b6_cumulative_extraction_gate import s107_checked_binding as checked
    case=local['case']
    target='row' if site=='92' else 'expansion'
    value=local[target]
    index=None if target=='row' else local['i']
    backend=local['backend']
    expected={'92':('root','direction','depth','K','B'),'93':('ordinal','direction'),
              '94':('selector',),'95':('native_batches',)}[site]
    trials=[]
    def test(field=None,change=None,label=None):
        observed=value if field is None else {**value,field:change}
        passed=eval(expr,{**env,**local,target:observed})
        assert type(passed) is bool and passed is (label!='ordinary')
        if field is not None:
            trials.append([field,label,passed])
        if checked is not None:
            try:
                checked(case,site,observed,index,backend)
            except ValueError as exc:
                assert field is not None and str(exc)==field
            else:
                assert field is None
    test()
    for field in expected:
        x=value[field]
        test(field, [1] if site=='95' else object(),'ordinary')
        if type(x) is int:
            if x in (0,1):
                test(field,bool(x),'bool')
            if float(x)==x:
                test(field,float(x),'float')
        if site=='95':
            assert backend=='reference' and type(x) is list and not x
            for bad in (None,False,0,(),{}):
                test(field,bad,type(bad).__name__)
        if site=='94' and x is not None:
            test(field,list(x),'ordinary')
            if len(x)>1:
                test(field,x[::-1],'ordinary')
    test()
    return [backend,index,wire({field:value[field] for field in expected}),trials]



class Observer(parent.Observer):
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
            details=evaluate(site,local,f.f_globals,expr)
        finally:
            self.active=True
        self.rows[item.nodeid]['events'].append([self.position,site,details,
            digest(re.sub('0x[0-9a-f]+','ADDRESS',expl[:1200]))])
if __name__=='__main__':
    epoch,out = 'stage',sys.argv[1]
    if len(sys.argv)==4: pass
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
