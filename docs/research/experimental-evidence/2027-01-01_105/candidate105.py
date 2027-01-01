"""Record operands at actual pytest passes. Exercise isolated copies of the asserted expressions."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import types
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'2026-12-31_101'))
import routes101 as routes
o = routes.o
PINS = dict(routes.PINS, stage='8f66b214ba8fcc4224229ed14aaf120c6ed7a7b2')
TARGETS = ('189', '190', '191', '192', '193', '194', '196', '197', '198', '338', '339')


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def node_hash(n):
    return digest(ast.dump(n))


def admission(fn):
    i, = [i for i,s in enumerate(fn.body) if isinstance(s,ast.Assign) and
          any(isinstance(t,ast.Name) and t.id=='normalized_relations' for t in s.targets)]
    return node_hash(ast.Module(body=fn.body[:i+1],type_ignores=[]))


def challenges(site, v):
    import copy
    if site=='189':
        ref,cut = v['ref'],v['cut']
        return [v['architecture'],digest(ref),digest(cut)],[
            {'ref':ref.replace(cut,'')},{'ref':cut+ref},{'ref':ref+'extra'}]
    if site=='190':
        return [v['architecture'],digest(v['admission'])],[{'admission':v['admission'].rstrip()}]
    if site in ('191','192','193','338'):
        key = 'z' if site=='338' else 'b'
        a,b = v['a'],v[key]
        assert a.name==b.name==v['name']
        info=[v['path'],a.name,node_hash(a),node_hash(b),node_hash(a.args),node_hash(b.args)]
        if site=='192':
            altered=copy.deepcopy(b)
            altered.args.args.append(ast.arg(arg='extra'))
        elif site=='193':
            info.extend([admission(a),admission(b)])
            altered=copy.deepcopy(b)
            altered.body.insert(0,ast.Pass())
        else:
            altered=a
        return info,[{key:altered}]
    if site in ('194','339'):
        x,y = ('before','after') if site=='194' else ('old_ast','new_ast')
        bad = ast.Module(body=v[y].body+[ast.Pass()],type_ignores=v[y].type_ignores)
        return [v['path'],node_hash(v[x]),node_hash(v[y])],[{y:bad}]
    if site in ('196','197'):
        fn,cls = v['actual'],v['cls']
        code = fn.__code__
        index = code.co_freevars.index('__class__')
        assert fn.__closure__[index].cell_contents is cls
        if site=='196':
            names=tuple('other' if x=='__class__' else x for x in code.co_freevars)
            altered=types.SimpleNamespace(__code__=code.replace(co_freevars=names))
        else:
            cells=list(fn.__closure__)
            cells[index]=types.CellType(type(cls.__name__,(),{}))
            altered=types.FunctionType(code,fn.__globals__,fn.__name__,fn.__defaults__,tuple(cells))
        return [v['label'],cls.__name__,v['method'],digest(v['source'])],[{'actual':altered}]
    assert site=='198'
    saved=v['saved']
    assert len(saved)==6
    return sorted(cls.__name__+'.'+n for cls,n in saved),[{'saved':{**saved,key:object()}} for key in saved]


def state(c,k):
    return {(cls,n):getattr(cls,n) for cls,n in
        [(cls,n) for _,cls,names in c.CLASSES.values() for n in names]+
        [(k.State,n) for n in ('__init__','begin','commit')]+[(k,'drive')]}


def unwind(c,k):
    from contextlib import ExitStack
    from unittest.mock import patch
    class Abort(Exception):
        pass
    results={}
    if epoch=='e46':
        cases={a:lambda a=a:c.installed(a) for a in ('B','E')}
    elif epoch=='e54':
        import test_f2k6b2_correction_candidates as comp
        import test_f2k6b2d2a_unified_producer as u
        cases={'P':lambda:comp.installed('P'),'U':lambda:u.installed('P')}
    else:
        import test_f2k6_production_traversal as p
        cases={'historical-A':p.historical_comparison}
    for label,make in cases.items():
        saved=state(c,k)
        try:
            with make():
                now=state(c,k)
                changed=sum(now[t] is not f for t,f in saved.items())
                assert changed>0
                raise Abort()
        except Abort:
            assert all(getattr(cls,n) is fn for (cls,n),fn in saved.items())
            results[label]=changed
        else:
            raise ValueError('suppressed abort')
    return results


class Observer(o.Observer):
    def pytest_assertion_pass(self,item,lineno,orig,expl):
        if not hasattr(self,'active') or not self.active:
            return
        f = sys._getframe(1)
        while f and not f.f_code.co_filename.startswith(str(o.TESTS)+'/'):
            f = f.f_back
        if not f:
            return
        self.position += 1
        entry = sites.get((f.f_code.co_filename,lineno))
        if not entry:
            return
        site,expr = entry
        local = dict(f.f_locals)
        data, faults = challenges(site,local)
        def check(values):
            exec(expr,{'ast':ast},values)
        check(local)
        rejected = 0
        for changes in faults:
            try:
                check({**local,**changes})
            except AssertionError:
                rejected += 1
            else:
                raise ValueError('accepted substitution '+site)
        check(local)
        stack = []
        while f:
            if f.f_code.co_filename.startswith(str(o.TESTS)+'/'):
                stack.append([Path(f.f_code.co_filename).name,f.f_code.co_name,f.f_lineno])
            f = f.f_back
        self.rows[item.nodeid]['events'].append([self.position,site,data,rejected,stack,
            digest(re.sub('0x[0-9a-f]+','ADDRESS',expl[:1200]))])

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
        def trace(frame,event,arg):
            if event!='call':
                return
            code=frame.f_code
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


if __name__=='__main__':
    epoch,out = 'stage',sys.argv[1]
    assert __debug__ and sys.version_info[:2]==(3,11)
    assert o.git('rev-parse','HEAD')==PINS[epoch]
    routes.historical = epoch in ('e46','e54')
    routes.prior = json.loads((ROOT/'2026-12-31_92/decisions.json').read_bytes())['rows']
    sites,registry,unwind_results = {},{},{}
    for r in csv.DictReader((ROOT/'2026-12-31_100/coverage.csv').open()):
        if r['site'] not in TARGETS or (epoch=='e46' and r['site'] in ('338','339')):
            continue
        path = o.ROOT/r['file']
        assert o.git('hash-object',r['file'])==r['blob']
        stmt, = [x for x in ast.walk(ast.parse(path.read_bytes())) if isinstance(x,ast.Assert) and x.lineno==int(r['line'])]
        assert ast.unparse(stmt)==r['expression']
        sites[str(path),stmt.lineno] = r['site'],compile(ast.Module(body=[stmt],type_ignores=[]),str(path),'exec')
    ids = {k for k,r in routes.prior.items() if (r['epoch']==epoch if routes.historical else r['scope']!='historical E')}
    plugin = Observer(epoch,ids)
    paths = sorted({k.split('::')[0] for k in ids})
    code = pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(out).write_text(json.dumps(dict(commit=PINS[epoch],tree=o.git('rev-parse','HEAD^{tree}'),
        unwind=unwind_results,registry=registry,rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert not code and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
