"""S1.108. Challenge aliasing, graph ownership and traversal observations."""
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
PINS=dict(parent.PINS,stage='a416e5a74cd0bf6ad25213478dfdd65daf1516de')
TARGETS = set(map(str,range(96,106)))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def signature(site,x):
    if site in ('96','98','99','103','104'):
        g=x['graph']
        owned=g if site=='96' else x['engine'].graph
        a,b=owned.edges[:2]
        return (len(owned.edges),owned is g,a is b,a is g.edges[0],
                tuple((e.source_id,e.target_id,e.relation_type,e.attributes,e.metadata) for e in owned.edges))
    if site=='101':
        return tuple((r.graph_fingerprint,tuple((s.traversed_from,s.traversed_to,s.relation_type,s.evidence_id,s.depth)
                                                for s in r.hits[0].path)) for r in (x['a'],x['b']))
    r=x['outputs'][0][0] if site=='100' else x['result']
    if site=='102':
        return r.examined_edges,tuple((s.traversed_from,s.traversed_to,s.evidence_id) for s in r.steps)
    return r.examined_edges,tuple(e.evidence_id for e in r.evidence),r==x['expected'] if site=='97' else None


def evaluate(site,local,env,expr):
    from test_f2b6_cumulative_extraction_gate import s108_checked_signature as checked
    clean=signature(site,local)
    trials=[]
    def test(label=None,accept=False,**changes):
        x={**local,**changes}
        passed=eval(expr,{**env,**x})
        assert passed is (label is None or accept), (site,label,passed)
        observed=signature(site,x)
        if label:
            trials.append([label,passed])
        if checked is not None:
            try:
                checked(site,observed)
            except ValueError as exc:
                assert label and str(exc)==site
            else:
                assert label is None, (site,label)
    test()
    if site in ('96','98','99','103','104'):
        g=local['graph']
        owned=g if site=='96' else local['engine'].graph
        a,b=owned.edges
        def edges(label,accept,*items):
            graph=Box(edges=items)
            test(label,accept,**({'graph':graph} if site=='96' else {'engine':Box(graph=graph)}))
        clone=copy(a)
        assert a==clone and a is not clone
        if site=='99':
            edges('merge',False,a,a)
            test('reuse_graph',False,graph=owned)
        elif site=='103':
            test('reuse_graph',False,graph=owned)
            edges('reuse_input',False,g.edges[0],g.edges[0])
        else:
            edges('split',False,a,clone)
        edges('extra_position',site!='96',a,b,b)
        other=Box(source_id='changed',target_id=a.target_id,relation_type=a.relation_type,
                  attributes=a.attributes,metadata=a.metadata)
        edges('wrong_source',True,other,other if a is b else b)
    elif site=='101':
        a,b=local['a'],local['b']
        test('fingerprint',b=Box(graph_fingerprint='wrong',hits=b.hits))
        test('same_path',b=a)
        test('empty_path',True,b=Box(graph_fingerprint=b.graph_fingerprint,hits=[Box(path=())]))
        test('swap_paths',True,a=b,b=a)
    else:
        r=local['outputs'][0][0] if site=='100' else local['result']
        def result(label,accept=False,**fields):
            changed=copy(r)
            assert changed is not r
            for k,v in fields.items():
                object.__setattr__(changed,k,v)
            test(label,accept,**({'outputs':[(changed,)]} if site=='100' else {'result':changed}))
        result('count',examined_edges=1)
        result('float_count',True,examined_edges=2.0)
        if site=='102':
            result('reverse',steps=r.steps[::-1])
            result('missing_step',steps=r.steps[:1])
        else:
            result('empty',evidence=())
            result('duplicate',evidence=r.evidence+r.evidence)
            result('other_evidence',site!='97',evidence=(Box(evidence_id='unrelated'),))
            if site=='97':
                test('expected',expected=None)
    test()
    return [local.get('backend','fixture' if site=='96' else 'reference'),clean,trials]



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
