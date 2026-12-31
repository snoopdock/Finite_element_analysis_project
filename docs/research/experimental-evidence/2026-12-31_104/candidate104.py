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
PINS = dict(routes.PINS, stage='0db666f3ee7a6e7531744f7922cf5802481fc6a7')
TARGETS = {'187','195','283','284','337'}


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def challenges(site, local):
    if site=='187':
        source, old = local['source'], local['old']
        assert old and source.count(old)==1
        return [digest(source),digest(old),digest(local['new'])],[
            {'source':''},{'source':source+old}]
    if site=='195':
        actual = local['actual']
        filename = '<f2k5d:{}:{}:{}>'.format(local['label'],local['cls'].__name__,local['method'])
        assert actual.__code__.co_filename==filename==local['filename']
        altered = types.SimpleNamespace(__code__=actual.__code__.replace(co_filename=filename+'!'))
        return [filename,digest(local['source'])],[{'actual':altered}]
    if site=='284':
        before, after = local['before'], local['after']
        assert ast.dump(before)==ast.dump(after)
        bad = ast.Module(body=after.body+[ast.Pass()],type_ignores=after.type_ignores)
        return [local['path'],digest(ast.dump(before))],[{'after':bad}]
    a,z = local['a'],local['z']
    assert a.name==z.name==local['name'] and ast.dump(a.args)==ast.dump(z.args)
    import copy
    changed = copy.copy(z)
    changed.args = copy.copy(z.args)
    changed.args.args = z.args.args+[ast.arg(arg='extra')]
    return [local['path'],a.name,digest(ast.dump(a.args))],[{'z':changed}]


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
                        registry[cls.__name__+'.'+name]=[path,o.git('hash-object',path),digest(ast.dump(method.args))]
        self.position = 0
        self.active = True
        try:
            routes.route(pyfuncitem,lambda *args:None)
        finally:
            self.active = False
        if not routes.historical:
            assert all(getattr(cls,n) is fn for (cls,n),fn in p.PRODUCTION.items())
        return True


if __name__=='__main__':
    epoch,out = 'stage',sys.argv[1]
    assert __debug__ and sys.version_info[:2]==(3,11)
    assert o.git('rev-parse','HEAD')==PINS[epoch]
    routes.historical = epoch in ('e46','e54')
    routes.prior = json.loads((ROOT/'2026-12-31_92/decisions.json').read_bytes())['rows']
    sites,registry = {},{}
    for r in csv.DictReader((ROOT/'2026-12-31_100/coverage.csv').open()):
        if r['site'] not in TARGETS or (epoch=='e46' and r['site'] not in ('187','195')):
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
        registry=registry,rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert not code and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
