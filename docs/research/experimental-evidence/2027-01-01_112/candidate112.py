"""S1.112. Batched assertion operand checks and actual recovery returns."""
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
PINS=dict(parent.PINS,stage='7f782694c2fc80c01d08caf58e0c7ca7e6deb3b3')
from baseline112 import SITES as TARGETS
import dataclasses,enum


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


# Select observable inputs, not the Boolean outcome. Each expression is source-checked.
FIELDS={
51:'len(found)|len(result.hits)|case.root|found',52:'found|radius',53:'found|radius',
54:'len(hit.path)|hit.depth',55:'step.traversed_from|current|step.depth|depth',
56:'case.edges|u|v|r',57:'case.selector|r',58:'case.direction|u|v|current|nxt',
59:'distance.get(nxt)|depth',60:'current|hit.node_id',61:'len(positions)|len(case.edges)',
62:'len(raw)',63:'observed.events|events',64:'@left|steps',65:'@left|hits',
66:'result.examined_edges|len(steps)',67:'result.truncated|result.stop_reason|reason',
68:'@left|evidence',69:'result.start_node|case.root|result.direction.value|case.direction',
70:'result.graph_fingerprint|expected_graph_id(case)',71:'cap.current',
138:"counts['queries_attempted']|counts['queries_failed']",
139:"counts['queries_succeeded']|counts['parity_failures']",
140:"reached|row['end']",141:"row['error']",142:"len(row['expansions'])|row['events']",
143:"row['expansions'][0]['candidates']",144:"batch['end']|batch['returned']",
146:"counts['parity_verified_queries']|cap.parity_calls",147:"obs.call(engine, case)|baseline",
148:"len(reached)|reached[0]['position']",150:"row['end']|row['error']",
151:"len(row['events'])|row['events'][0][0]",152:"counts['parity_verified_queries']|cap.parity_calls",
153:"counts['native_adjacency_lookups']|counts['native_edge_occurrences_read']",
154:"obs.call(engine, case)|baseline",155:'graph|engine.graph',157:"row['error']",
158:"reached[0]['examined']|reached[0]['steps']|baseline.examined_edges",
159:"reached[0]['hits']|len(baseline.hits)",160:'obs.positional_events(row)|spec.prefix_spec(case)[0]',
161:"row|obs.call(engine, case)|baseline",162:"reached|final|row['end']|row['result']|baseline",
163:'cap.parity_calls',165:'obs.call(engine, case)|baseline',
166:'service.memory.get(result.analysis_id)|result',167:'len(target.memory)',
169:'reached[0].to_dict()|result.to_dict()|conflict.to_dict()',
170:"len(cap.calls)|cap.calls[0]['end']",171:'target.memory.get(conflict.analysis_id)|conflict|len(target.memory)',
172:'total|good',173:"len(effect)|effect[0]['position']",
174:"cap.calls[0]['end']|cap.calls[0]",
176:"late['examined']|late['steps']|late['hits']|late['stop']|expected",
177:'reached|expected',178:"B|old_trace['events']|late_trace['events']|old['steps']|late['steps']",
179:'isinstance(native, networkx.MultiDiGraph)|native.number_of_edges()',180:'tree',
181:'u|v|depths',182:'depths|spec.support_distances(case)',183:'baseline.examined_edges|len(tree)',
184:'bounded_result.truncated|bounded_result.examined_edges',
185:'bounded_result.hits|bounded_result.steps[0].traversed_to'}
assert set(map(str,FIELDS))==set(TARGETS)


def plan(stmt,s,path):
    labels=FIELDS[s].split('|')
    if labels[0]=='@left':
        labels[0]=ast.unparse(stmt.test.left)
    parts={}
    class Bind(ast.NodeTransformer):
        def visit(self,node):
            if isinstance(node,ast.expr) and ast.unparse(node) in labels:
                i=labels.index(ast.unparse(node))
                parts[i]=compile(ast.Expression(node),path,'eval')
                return ast.copy_location(ast.Name('_operand'+str(i),ast.Load()),node)
            return super().visit(node)
    test=Bind().visit(stmt.test)
    assert len(parts)==len(labels),(s,labels,parts)
    return compile(ast.Expression(test),path,'eval'),[parts[i] for i in range(len(labels))],labels


def wire(x):
    if isinstance(x,enum.Enum):
        return [type(x).__name__,x.value]
    if x is None or type(x) in (bool,int,float,str):
        return x
    if isinstance(x,dict):
        return ['dict',sorted([[wire(k),wire(v)] for k,v in x.items()],key=lambda p:json.dumps(p[0]))]
    if isinstance(x,(tuple,list,set,frozenset)):
        values=list(map(wire,x))
        return [type(x).__name__,sorted(values,key=json.dumps) if isinstance(x,(set,frozenset)) else values]
    if hasattr(x,'to_dict'):
        return [type(x).__name__,wire(x.to_dict())]
    if dataclasses.is_dataclass(x):
        return [type(x).__name__,wire(dataclasses.asdict(x))]
    raise ValueError(type(x).__name__)


def evaluate(site,local,env,expr,nodeid,delivery,witness,position):
    from test_f2b6_cumulative_extraction_gate import s112_checked_binding, S112_FIXTURES
    assert digest(raw_fixtures)==S112_FIXTURES
    def checked(site,material):
        s112_checked_binding(witness,position,site,material)
    s=int(site)
    predicate,parts,labels=expr
    scope={**env,**local}
    values=[]
    for name,part in zip(labels,parts):
        if name=='obs.call(engine, case)':
            caller,engine,case,result=delivery[-1]
            assert caller==local['_caller'] and engine is local['engine'] and case is local['case']
            values.append(result)
        else:
            values.append(eval(part,scope))
    def passes(v):
        return bool(eval(predicate,{**scope,**{'_operand'+str(i):x for i,x in enumerate(v)}}))
    def material(v):
        if s==155:
            return [v[0] is v[1]]
        return [wire(sorted(x.keys()) if name in ('row','cap.calls[0]') else x) for name,x in zip(labels,v)]
    clean=material(values)
    assert passes(values),(s,nodeid)
    trials=[]
    def change(label,edits,expected=False):
        v=values.copy()
        for i,x in edits.items():
            v[i]=x
        accepted=passes(v)
        assert accepted is expected,(site,label,accepted)
        changed=material(v)
        assert json.dumps(changed)!=json.dumps(clean)
        if checked is not None:
            try:
                checked(site,changed)
            except ValueError as exc:
                assert str(exc)==site
            else:
                raise ValueError('mutation accepted')
        trials.append([label,accepted])
    if checked is not None:
        checked(site,clean)
    if s==52:
        change('outside',{0:{**values[0],'__missing__':-1}})
    elif s==56:
        change('absent',{0:()})
    elif s==57:
        change('excluded',{0:()})
    elif s==58:
        change('source',{1:'__missing__'})
    elif s==155:
        change('identity',{0:None})
    elif s==178:
        change('equal',{1:values[2]} if values[0] is None else {3:values[4]})
    elif s==181:
        change('missing',{2:{}})
        change('visited',{1:values[0]})
    else:
        for i,x in enumerate(values):
            if (s,i) in [(51,3),(169,2),(177,1)]:
                continue
            if s==51 and i==2:
                if values[3]:
                    change('root',{2:next(iter(values[3]))})
                continue
            if (s,i) in [(161,0),(174,1)]:
                change('published',{i:{**x,'result':None}})
                continue
            if s==169 and i==1:
                change('conflict',{2:values[0]})
            if s==67 and i==2:
                change('reason',{2:'__other__'})
                continue
            bad=not x if type(x) is bool else x+1 if type(x) is int else '__wrong__' if x is None else None
            change('field'+str(i),{i:bad})
            if type(x) is int:
                change('float'+str(i),{i:float(x)},True)
                if x in (0,1):
                    change('bool'+str(i),{i:bool(x)},True)
    assert trials and passes(values)
    if checked is not None:
        checked(site,clean)
    return [digest(json.dumps(clean,sort_keys=True)),trials]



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
                self.delivery.append((id(frame.f_back),frame.f_locals['engine'],frame.f_locals['case'],value))
            return returned
        def trace(frame,event,arg):
            if event!='call':
                return
            code=frame.f_code
            if code.co_name=='call' and code.co_filename.endswith('/test_f2k5b_occurrence_observation.py'):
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
            local["_caller"]=id(f)
            details=evaluate(site,local,f.f_globals,expr,item.nodeid,self.delivery,
                             fixtures[item.nodeid][len(self.rows[item.nodeid]["events"])],self.position)
        finally:
            self.active=True
        self.rows[item.nodeid]['events'].append([self.position,site,details,
            digest(re.sub(r'\b\d{10,}(?=: )','ID',expl[:1200]) if site=='61' else re.sub('0x[0-9a-f]+','ADDRESS',expl[:1200]))])
if __name__=='__main__':
    epoch,out = 'stage',sys.argv[1]
    raw_fixtures=(Path(__file__).parent/'fixtures112.json').read_text()
    fixtures=json.loads(raw_fixtures)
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
        if not path.exists(): continue
        assert o.git('hash-object',r['file'])==r['blob']
        stmt, = [x for x in ast.walk(ast.parse(path.read_bytes())) if isinstance(x,ast.Assert) and x.lineno==int(r['line'])]
        assert ast.unparse(stmt)==r['expression']
        sites[str(path),stmt.lineno] = r['site'],plan(stmt,int(r['site']),str(path))
    ids = {k for k,r in routes.prior.items() if (r['epoch']==epoch if routes.historical else r['scope']!='historical E')}
    plugin = Observer(epoch,ids)
    paths = sorted({k.split('::')[0] for k in ids})
    code = pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    assert {k:[[p,s,d[0]] for p,s,d,h in row['events']] for k,row in plugin.rows.items()}==fixtures
    Path(out).write_text(json.dumps(dict(commit=PINS[epoch],tree=o.git('rev-parse','HEAD^{tree}'),
        unwind=unwind_results,registry=registry,rows=plugin.rows,exit=int(code)),sort_keys=True))
    assert not code and set(plugin.rows)==ids and not o.git('status','--porcelain','--untracked-files=no')
