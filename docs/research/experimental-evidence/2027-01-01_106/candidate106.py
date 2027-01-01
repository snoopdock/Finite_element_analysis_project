"""S1.106. Challenge observed capture predicates and the complete record checker."""
import ast
from collections import Counter
from collections.abc import Mapping
from copy import copy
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
PINS=dict(parent.PINS,stage='f06d8b56018f7db99d3aa8b83324d8a44ba18d36')
TARGETS = set(map(str,range(72,92)))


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
    s=int(site)
    def probe(**delta):
        return eval(expr,{**env,**local,**delta})
    assert probe() is True
    aliases={}
    faults=[]
    def change(**edits):
        faults.append(edits)
    def alias(label,edits):
        aliases[label]=probe(**edits)
    def row(**edits):
        change(row={**local['row'],**edits})
    if s<=75:
        t,u,v,r,a,m,ref=local['record']
        material=local['record']
        if s==72:
            for value in (None,False,-1,len(local['case'].edges),float(t)):
                change(token=value)
        elif s==73:
            change(u=object())
            change(v=object())
            change(r=object())
            change(attributes={**a,'variant':object()})
            change(metadata={'extra':True})
            val=a['variant']
            if type(val) is int and val in (0,1):
                alias('payload',dict(attributes={**a,'variant':bool(val)}))
        else:
            for i,value in enumerate(ref):
                change(ref=ref[:i]+(object(),)+ref[i+1:])
                if type(value) is int and value in (0,1):
                    alias('reference'+str(i),dict(ref=ref[:i]+(bool(value),)+ref[i+1:]))
    elif s==76:
        material=len(local['batches'])
        change(batches=[])
        change(batches=local['batches']*2)
    elif s==77:
        batch=local['batch']
        material=(batch['node'],batch['direction'])
        for field in ('node','direction'):
            change(batch={**batch,field:object()})
    elif s==78:
        material=local['tokens']
        change(tokens=material+(-1,))
        if material:
            change(tokens=material[:-1])
        if len(material)>1 and material[0]!=material[1]:
            change(tokens=(material[1],material[0],*material[2:]))
    elif s in (79,83):
        material=local['kind']
        change(kind='pair' if s==79 else 'keyed')
    elif s==80:
        material=(local['u'],local['v'],local['key'])
        for key in ('u','v','key'):
            change(**{key:object()})
    elif s in (81,86):
        material=Counter(local['raw_tokens'])
        change(raw_tokens=[*local['raw_tokens'],-1])
    elif s==82:
        material=local['index']
        change(index={**material,'__extra__':-1})
    elif s==84:
        material=(local['i'],local['j'],local['ids'],local['count'])
        change(count=local['count']+1)
        if local['records']:
            change(i=-1)
            change(j=-1)
    elif s==85:
        material=local['actual_pairs']
        change(actual_pairs=material+Counter({(-1,-1,1):1}))
    elif s==87:
        material=local['expansion']['candidates']
        change(expansion={**local['expansion'],'candidates':material+(((-1,),None),)})
    elif s==88:
        material=(local['row']['id'],local['row']['backend'])
        row(id=object())
        row(backend=object())
    elif s==89:
        material=local['row']['snapshot_order']
        row(snapshot_order=object())
    elif s==90:
        material=local['row']['selector_input']
        row(selector_input=() if material is None else None)
    else:
        result=local['result']
        duplicate=copy(result)
        assert duplicate is not result and duplicate==result
        material=(local['row']['id'],type(result).__name__,local['row']['result'] is result)
        row(result=duplicate)
        change(result=None)
    assert faults and all(probe(**fault) is False for fault in faults)
    assert probe() is True
    return [local['backend'],digest(json.dumps(wire(material),sort_keys=True)),len(faults),aliases]


def check_records(local,env):
    record=local['record']
    check=env['check_record']
    def call(r):
        return check(local['case'],r,local['backend'],local['engine'])
    t=record[0]
    assert call(record)==t
    changes=[('token',(False,*record[1:]),'C: token range'),
             ('payload',(*record[:4],{},*record[5:]),'C: occurrence payload'),
             ('ref',(*record[:-1],()),'C: keyed reference' if local['backend']=='networkx' else 'C: sparse reference')]
    reasons=[]
    for name,bad,expected in changes:
        try:
            call(bad)
        except AssertionError as exc:
            assert type(exc) is AssertionError and str(exc).splitlines()[0]==expected
            reasons.append(name)
        else:
            raise ValueError('fault accepted')
    assert call(record)==t
    return reasons


import compare106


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
            helpers=compare106.compare(local,f.f_globals,item.nodeid,self.position) if site in ('74','75') else []
        finally:
            self.active=True
        self.rows[item.nodeid]['events'].append([self.position,site,details,helpers,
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

    counts=Counter(x[4] for x in compare106.results)
    print('Checked record substitutions',counts)
    assert counts==dict(token=2048,payload=512,reference=776)
    Path(out).with_name('comparison.json').write_text(json.dumps(compare106.results))
