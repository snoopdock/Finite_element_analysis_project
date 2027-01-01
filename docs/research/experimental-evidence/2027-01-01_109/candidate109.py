"""S1.109. Probe fault accounting and service report binding."""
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
TARGETS = set(map(str,range(107,123)))


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def signature(s,x):
    if s==107:
        return (x['counts']['parity_verified_queries'],)
    if 108<=s<=112:
        cap=x['cap']
        row=cap.calls[0]
        if s==108:
            return row['end'],type(row['events']).__name__,len(row['events']) if row['events'] is not None else None
        if s==109:
            return row['end'],x['counts']['parity_failures']
        if s==110:
            return row['end'],cap.parity_calls
        if s==111:
            return (row['selector_input'],)
        return (row['expansions'][0]['selector'],)
    if s in (113,114):
        keys=('queries_failed','parity_failures') if s==113 else ('queries_succeeded','parity_verified_queries')
        return tuple(x['counts'][k] for k in keys)
    if s==115:
        return (x['service'].engine._analyzers[x['qtype']].traversal is x['engine'],)
    if s==116:
        selector=x['selector']
        return (type(selector).__name__,tuple(sorted(selector)) if isinstance(selector,(tuple,list,set,frozenset)) else None)
    if s==117:
        return len(x['requests']),len(x['cap'].calls),x['expected']
    if s==118:
        return (x['cap'].parity_calls,)
    r=x['report']
    if s==119:
        return r.analysis_type.value,tuple(e.evidence_id for e in r.evidence)
    if s==120:
        return r.graph_fingerprint,tuple(row['result'].graph_fingerprint for row in x['cap'].calls)
    if s==121:
        return (x['service'].memory.get(r.analysis_id)==r,)
    return r.discovered_entities,r.metadata['path_length']


def evaluate(site,local,env,expr,nodeid,index):
    from test_f2b6_cumulative_extraction_gate import s109_checked_binding as checked
    s=int(site)
    backend=next(b for b in ('networkx','scipy','reference') if b in nodeid)
    kind=next((k for k in ('DEPENDENCY','STRUCTURAL','IMPACT','PATH','duplicate','missing','one_shot') if k in nodeid),None)
    assert kind and local.get('backend',backend)==backend and local.get('kind',kind)==kind
    clean=signature(s,local)
    trials=[]
    def test(label=None,accept=False,**delta):
        x={**local,**delta}
        passed=bool(eval(expr,{**env,**x}))
        assert passed is (label is None or accept),(site,label,passed)
        observed=signature(s,x)
        if label:
            trials.append([label,passed])
        if checked is not None:
            try:
                checked(site,backend,kind,index,observed)
            except ValueError as exc:
                assert label and str(exc)==site
            else:
                assert label is None,(site,label)
    test()
    cap=local.get('cap')
    def row(label,accept=False,**edits):
        test(label,accept,cap=Box(calls=[{**cap.calls[0],**edits}],parity_calls=cap.parity_calls))
    def number(name):
        counts=local['counts']
        value=counts[name]
        test(name,counts={**counts,name:value+1})
        test(name+'_bool',True,counts={**counts,name:bool(value)})
        test(name+'_float',True,counts={**counts,name:float(value)})
    if s==107:
        number('parity_verified_queries')
    elif s==108:
        row('end',end='returned')
        row('nonempty',events=[1])
        row('none',True,events=None)
        row('tuple',True,events=())
    elif s==109:
        row('end',end='fault')
        number('parity_failures')
    elif s in (110,118):
        if s==110:
            row('end',end='fault')
        n=cap.parity_calls
        test('calls',cap=Box(calls=cap.calls,parity_calls=n+1))
        test('float',True,cap=Box(calls=cap.calls,parity_calls=float(n)))
        if n in (0,1):
            test('bool',True,cap=Box(calls=cap.calls,parity_calls=bool(n)))
    elif s==111:
        row('stable',selector_input=('R',))
        row('absent',selector_input=None)
    elif s==112:
        row('other',expansions=[{'selector':('S',)}])
        row('list',expansions=[{'selector':['R']}])
    elif s in (113,114):
        for key in (('queries_failed','parity_failures') if s==113 else ('queries_succeeded','parity_verified_queries')):
            number(key)
    elif s==115:
        test('detached',engine=object())
    elif s==116:
        test('iterator',selector=iter(('R',)))
        test('string',selector='R')
        test('wrong_relation',True,selector=('UNRELATED',))
        test('absent_or_empty',True,selector=() if local['selector'] is None else None)
    elif s==117:
        test('requests',requests=[])
        test('calls',cap=Box(calls=[]))
        test('expected',expected=0)
        test('float',True,expected=float(local['expected']))
    else:
        report=local['report']
        if s==119:
            test('type',report=Box(analysis_type=Box(value='other'),evidence=report.evidence))
            test('empty',report=Box(analysis_type=report.analysis_type,evidence=()))
            test('unrelated',True,report=Box(analysis_type=report.analysis_type,evidence=(Box(evidence_id='other'),)))
        elif s==120:
            test('empty',True,cap=Box(calls=[]))
            for i in range(len(cap.calls)):
                calls=list(cap.calls)
                calls[i]={'result':Box(graph_fingerprint='wrong')}
                test('fingerprint'+str(i),cap=Box(calls=calls))
            test('extra',True,cap=Box(calls=[*cap.calls,cap.calls[0]]))
            test('joint_replacement',True,cap=Box(calls=[{'result':Box(graph_fingerprint='wrong')}]*len(cap.calls)),
                 report=Box(graph_fingerprint='wrong'))
        elif s==121:
            test('missing',service=Box(memory={}))
            test('different',service=Box(memory={report.analysis_id:object()}))
        else:
            test('entity',report=Box(discovered_entities=('a',),metadata=report.metadata))
            for v in (0,True,1.0):
                test(type(v).__name__,type(v) is not int,report=Box(discovered_entities=report.discovered_entities,metadata={'path_length':v}))
    test()
    return [backend,kind,clean,trials]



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
            details=evaluate(site,local,f.f_globals,expr,item.nodeid,len(self.rows[item.nodeid]['events']))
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
