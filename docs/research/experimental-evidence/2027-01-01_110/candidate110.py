"""S1.110. NetworkX context delivery and separate walk and adjacency counters."""
import ast
import types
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
state,unwind,node_hash,admission=parent.state,parent.unwind,parent.node_hash,parent.admission
PINS=dict(parent.PINS,stage='dd0e5499622a47278ce70c835f892ff4847c5886')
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
    from test_f2b6_cumulative_extraction_gate import s110_checked_binding as checked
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



class Observer(parent.Observer):
    @pytest.hookimpl(tryfirst=True)
    def pytest_pyfunc_call(self,pyfuncitem):
        if not routes.historical:
            import test_f2k6_production_traversal as p
            assert all(getattr(cls,n) is fn for (cls,n),fn in p.PRODUCTION.items())
            if not registry:
                for path,(module,cls,names) in p.candidate.CLASSES.items():
                    source = (o.ROOT/path).read_bytes()
                    parsed = ast.parse(source)
                    owner, = [c for c in parsed.body if isinstance(c,ast.ClassDef) and c.name==cls.__name__]
                    for name in names:
                        fn = p.PRODUCTION[cls,name]
                        code = fn.__code__
                        assert Path(code.co_filename).resolve()==(o.ROOT/path).resolve()
                        assert fn.__globals__ is vars(module)
                        method, = [x for x in owner.body if isinstance(x,ast.FunctionDef) and x.name==name]
                        root = compile(source,code.co_filename,'exec',dont_inherit=True)
                        for part in (cls.__name__,name):
                            root, = [v for v in root.co_consts if isinstance(v,types.CodeType) and v.co_name==part]
                        assert root==code and root.co_firstlineno==code.co_firstlineno
                        registry[cls.__name__+'.'+name]=[path,o.git('hash-object',path),digest(ast.dump(method.args)),
                            node_hash(method),admission(method) if name=='walk' else None]
                        if '__class__' in code.co_freevars:
                            assert fn.__closure__[code.co_freevars.index('__class__')].cell_contents is cls
        import test_f2k5d_comparative_feasibility as c
        if epoch=='e46':
            kernel=c.neutral
        else:
            import test_f2k6_production_traversal as prior
            kernel=prior.kernel
        saved=state(c,kernel)
        if not unwind_results:
            unwind_results.update(unwind(c,kernel))
        names={id(fn.__code__):cls.__name__+'.'+n for (cls,n),fn in saved.items() if cls is not kernel and cls is not kernel.State}
        calls=[]
        self.delivery=[]
        def returned(frame,event,value):
            if event=='return' and value is not None:
                assert type(value) in (tuple,type(iter(())))
                ids=tuple(r.occurrence_id for r in copy(value))
                self.delivery.append((frame.f_locals['node'],ids))
            return returned
        def trace(frame,event,arg):
            if event!='call':
                return
            code=frame.f_code
            if code.co_name in ('observed','perturbed') and code.co_filename.endswith('/test_f2k5b_occurrence_observation.py'):
                return returned
            name=names.get(id(code))
            if name or code.co_filename.startswith('<f2k5d:') and code.co_name in ('_candidate_edges','walk','_build_adjacency'):
                owner=frame.f_locals.get('__class__')
                if '__class__' in code.co_freevars:
                    assert owner is not None and owner is next(cls for _,cls,_ in c.CLASSES.values() if cls.__name__==owner.__name__)
                calls.append([name or code.co_filename,type(frame.f_locals.get('self')).__name__,owner.__name__ if owner else None])
        previous=sys.gettrace(),sys.getprofile()
        self.position = 0
        self.active = True
        try:
            sys.settrace(trace)
            routes.route(pyfuncitem,lambda *args:None)
        finally:
            self.active = False
            sys.settrace(previous[0])
            assert previous==(sys.gettrace(),sys.getprofile())
            assert all(getattr(cls,n) is fn for (cls,n),fn in saved.items())
        row=self.rows[pyfuncitem.nodeid]
        row['dispatch']=calls
        row['restored']=len(saved)
        return True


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
    epoch,out = 'stage',sys.argv[1]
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
