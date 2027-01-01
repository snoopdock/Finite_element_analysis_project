"""S1.111. Trace mutation source, method isolation and rejection evidence."""
import ast
from copy import deepcopy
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
PINS=dict(parent.PINS,stage='b76928edd56e094352b2897584c9f76e81e07606')
TARGETS = set(map(str,range(130,138)))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def signature(s,x,env):
    if s==130:
        return (env['blob'](x['raw']),x.get('BASE_BLOB',env['BASE_BLOB']))
    if s==131:
        source=x['modified']
        old=x['old']
        return (len(x['locations']),digest(source),digest(old),digest(x['new']),source.count(old),source[:source.find(old)].count('\n')+1)
    if s==132:
        return (digest(x['original']),digest(x['modified']),digest(json.dumps(x['locations'],sort_keys=True)))
    if s in (133,134):
        return (x['method'],*(digest(json.dumps(x[k],sort_keys=True)) for k in ('original_methods','modified_methods')))
    if s==135:
        return tuple(digest(ast.dump(x[k],include_attributes=False)) for k in ('original_ast','modified_ast'))
    if s==136:
        code=x['variant'].__code__
        root=compile(x['module'],x['filename'],'exec',dont_inherit=True)
        rebuilt,=[c for c in root.co_consts if getattr(c,'co_name',None)==x['method']]
        return (x['filename'],code.co_filename,code.co_name,code==rebuilt,digest(ast.dump(x['new_method'])))
    exc=x['exc']
    tb=exc.__traceback__
    while tb and tb.tb_next:
        tb=tb.tb_next
    return (type(exc).__name__,str(exc).splitlines()[0],tb.tb_frame.f_code.co_name if tb else None,tb.tb_lineno if tb else None)


def evaluate(site,local,env,expr,nodeid):
    from test_f2b6_cumulative_extraction_gate import s111_checked_binding as checked
    s=int(site)
    name=nodeid.split('[')[-1].removesuffix(']')
    label=name if s==137 else 'late_projection'
    clean=signature(s,local,env)
    trials=[]
    def test(key=None,accept=False,**delta):
        x={**local,**delta}
        passed=bool(eval(expr,{**env,**x}))
        assert passed is (key is None or accept),(site,key,passed)
        observed=signature(s,x,env)
        if key:
            trials.append([key,passed])
        if checked is not None:
            try:
                checked(site,label,observed)
            except ValueError as exc:
                assert key and str(exc)==site
            else:
                assert key is None,(site,key)
    test()
    if s==130:
        raw=local['raw']+b'\n'
        test('bytes',raw=raw)
        test('joint_pin',True,raw=raw,BASE_BLOB=env['blob'](raw))
    elif s==131:
        old=local['old']
        source=local['modified']
        test('absent',modified=source.replace(old,''))
        test('duplicate',modified=source+'\n'+old)
        test('shift',True,modified='\n'+source)
        test('replacement',True,new=local['new']+'\n')
    elif s==132:
        test('unchanged',modified=local['original'])
        test('unrelated',True,modified=local['original']+'\n')
        test('locations',True,locations=[])
    elif s in (133,134):
        old=local['original_methods']
        new=local['modified_methods']
        key=local['method']
        if s==133:
            test('extra',modified_methods={**new,'extra':''})
            test('missing',modified_methods={k:v for k,v in new.items() if k!=key})
        else:
            other=next(k for k in old if k!=key)
            test('extra_change',modified_methods={**new,other:'other'})
            test('unchanged',modified_methods=old)
        test('wrong_body',True,modified_methods={**new,key:'other'})
    elif s==135:
        changed=deepcopy(local['modified_ast'])
        changed.body.append(ast.Pass())
        test('extra',modified_ast=changed)
        test('joint_change',True,original_ast=changed,modified_ast=changed)
    elif s==136:
        code=local['variant'].__code__
        test('file',variant=Box(__code__=code.replace(co_filename='other')))
        test('name',True,variant=Box(__code__=code.replace(co_name='other')))
        test('body',True,variant=Box(__code__=(lambda:None).__code__.replace(co_filename=code.co_filename)))
    elif s==137:
        test('prefix',exc=AssertionError('B: unrelated'))
        test('message',True,exc=AssertionError('A: unrelated'))
        test('type',True,exc=ValueError(str(local['exc'])))
        test('origin',True,exc=AssertionError(str(local['exc'])))
    test()
    return [label,clean,trials]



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
        if epoch=='stage' and site=='137' and '[mutation_' not in item.nodeid:
            return
        self.active=False
        try:
            local=dict(f.f_locals)
            if epoch=='stage' and site=='131' and not local['locations']:
                # Derive the blob from the actual initial input. No synthetic assertion visit.
                raw=local['original'].encode()
                from test_f2b6_cumulative_extraction_gate import s111_checked_binding
                blob=f.f_globals['blob'](raw)
                s111_checked_binding('130','late_projection',(blob,f.f_globals['BASE_BLOB']))
                self.rows[item.nodeid]['snapshot_blob']=blob
            details=evaluate(site,local,f.f_globals,expr,item.nodeid)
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
    if epoch=='stage':
        path=o.ROOT/'tests/structural_organization/test_f2k6c2_mutation_conformance.py'
        assert o.git('hash-object',str(path))=='3b542961e21396e60d67851403c03d75e8abe0f2'
        stmt,=[a for a in ast.walk(ast.parse(path.read_bytes())) if isinstance(a,ast.Assert) and a.lineno==336]
        assert ast.unparse(stmt.test)=="str(exc).startswith('A:')"
        sites[str(path),stmt.lineno]='137',compile(ast.Expression(stmt.test),str(path),'eval')
    ids = {k for k,r in routes.prior.items() if (r['epoch']==epoch if routes.historical else r['scope']!='historical E')}
    plugin = Observer(epoch,ids)
    paths = sorted({k.split('::')[0] for k in ids})
    code = pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    Path(out).write_text(json.dumps(dict(commit=PINS[epoch],tree=o.git('rev-parse','HEAD^{tree}'),
        unwind=unwind_results,registry=registry,rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert not code and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
