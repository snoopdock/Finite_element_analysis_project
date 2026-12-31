"""Reconstruct source transformations as data. Never load archived modules."""
import ast
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
import sys

BASE='audit_engine/semantic_audit/graph/'
REF,NX,AD=[BASE+x+'.py' for x in ('analysis/traversal','backend/networkx_traversal','backend/adapter_traversal')]
PATHS=(REF,NX,AD)
CLASSES=dict(zip(PATHS,('GraphTraversalEngine','NetworkXGraphTraversalEngine','NativeAdapterGraphTraversalEngine')))
TEST='tests/structural_organization/test_'
A,B,P,U=[TEST+x+'.py' for x in ('f2k5d_comparative_feasibility','f2k6_production_traversal',
                                 'f2k6b2_correction_candidates','f2k6b2d2a_unified_producer')]
K='graph_engine/algorithms/bounded_traversal.py'
REVS=('e46','e54','measured','stage')


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(text):
    raw=text.encode()
    return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()


def replace(text,old,new,n=1):
    check(text.count(old)==n,'rewrite multiplicity: '+old[:48])
    return text.replace(old,new)


def literal(tree,key):
    value,=[n.value for n in tree.body if isinstance(n,ast.Assign) and
            isinstance(n.targets[0],ast.Name) and n.targets[0].id==key]
    return ast.literal_eval(value)


def function(tree,key):
    item,=[n for n in tree.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==key]
    return item


def rebuild_b(inputs,helper,driver):
    check(driver in ('B','E'),'driver')
    tree=ast.parse(helper)
    result=dict(inputs)
    cut=literal(function(tree,'variants'),'cut')
    for call in sorted((n for n in ast.walk(function(tree,'variants')) if isinstance(n,ast.Call)
                        and isinstance(n.func,ast.Name) and n.func.id=='exact'),key=lambda n:n.lineno):
        name=call.args[0].id if isinstance(call.args[0],ast.Name) else call.args[0].slice.id
        path={'ref':REF,'nx':NX,'ad':AD,'NETWORKX':NX,'ADAPTER':AD}[name]
        old,new=[literal(tree,x.id) if isinstance(x,ast.Name) else ast.literal_eval(x) for x in call.args[1:]]
        result[path]=replace(result[path],old,new)
    check(result[REF].count(cut)==1 and result[REF].rstrip().endswith('examined_edges=examined_edges,\n        )'),'walk cut')
    start=result[REF].split(cut)[0]
    check(start.endswith('        normalized_relations = prepare_relation_types(relation_types)\n\n'),'admission')
    result[REF]=start+''.join(literal(tree,k) for k in ['WALK_PREFIX','DRIVER_'+driver,'WALK_SUFFIX'])
    return result


def normalized(inputs,helper):
    header=literal(ast.parse(helper),'IMPORT')
    return {p:replace(s,header,'').replace('_traversal_kernel','_f2k5d_neutral') for p,s in inputs.items()}


def candidates(inputs):
    paired,unified={},{}
    for path,text in inputs.items():
        text=text.replace('_traversal_kernel.IndexedRows','_f2k6b_builder')
        text=replace(text,'        return candidates\n','        return _f2k6b_finish(candidates)\n')
        if path==REF:
            text=replace(text,'        return outgoing, incoming\n',
                          '        return _f2k6b_finish_map(outgoing), _f2k6b_finish_map(incoming)\n')
        if path==AD:
            text=replace(text,'        return dict(outgoing or {}), dict(incoming or {})\n',
                          '        return _f2k6b_finish_map(outgoing or {}), _f2k6b_finish_map(incoming or {})\n')
        paired[path]=text
        text=replace(text,'_f2k6b_builder()','_unified_builder(self)',3 if path==REF else 1)
        if path==AD:
            text=replace(text,'defaultdict(_f2k6b_builder)','defaultdict(lambda: _unified_builder(self))',2)
        if path==REF:
            text=replace(text,'_traversal_kernel.token_at(rows, index)','_unified_token(self, rows, index)',2)
        unified[path]=text
    return paired,unified


def methods(inputs):
    out={}
    for path,cls in CLASSES.items():
        body=function(ast.parse(inputs[path]),cls)
        for name in (['_candidate_edges'] if path==NX else ['_build_adjacency','_candidate_edges']):
            out[cls+'.'+name]=function(body,name)
        if path==REF:
            out[cls+'.walk']=function(body,'walk')
    return out

SUPPORT=BASE+'backend/optional_backend_support.py'
P_HASHES=['deda1bcf89cf6a600efe6de23124781b715671d0fd1789211cced2b9e2a936fc',
          '995129d82a25e4752c0f8e690113f82406f8379536e48ef32042735afa53259f',
          '6d8b3fe6c912d104dacfdb4cfd7e98738ff3521394180bbd9492e1fb39531ff1']


class Compare(ast.NodeTransformer):
    """Reverse only the measured changes on a disposable AST for comparison."""
    def __init__(self,key):
        self.key=key
        self.swaps=0
        self.projections=[]
        self.admissions=0

    def visit_UnaryOp(self,n):
        call=n.operand
        if isinstance(n.op,ast.Not) and isinstance(call,ast.Call) and ast.unparse(call.func)=='projection_equal':
            check(len(call.args)==2 and not call.keywords,'projection arguments')
            self.projections.append(ast.unparse(call))
            a,b=call.args
            if self.key=='NetworkXGraphTraversalEngine._candidate_edges' and ast.unparse(a) in ('record.attributes','record.metadata'):
                a,b=b,a
                self.swaps+=1
            return ast.Compare(left=a,ops=[ast.NotEq()],comparators=[b])
        return self.generic_visit(n)

    def visit_FunctionDef(self,n):
        if n.name=='provider' and len(n.body)>=2:
            a,b=n.body[-2:]
            if isinstance(a,ast.Assign) and ast.unparse(b)=='return _binding_admit(self, current, rows)':
                check(len(a.targets)==1 and ast.unparse(a.targets[0])=='rows','admission local')
                self.admissions+=1
                n.body[-2:]=[ast.Return(value=a.value)]
        return self.generic_visit(n)


def diffs(u,current):
    old=methods(u)
    result={}
    for key,node in methods(current).items():
        delta=Compare(key)
        before=ast.dump(old[key])
        after=ast.dump(node)
        check(ast.dump(node.args)==ast.dump(old[key].args),'signature')
        check(ast.dump(delta.visit(node))==before,'unexplained AST difference in '+key)
        result[key]=dict(equal=before==after,operand_reversals=delta.swaps,admissions=delta.admissions,projection_checks=delta.projections)
    check(sum(r['operand_reversals'] for r in result.values())==2,'operand direction')
    check(sum(r['equal'] for r in result.values())==2,'unchanged methods')
    check(sum(r['admissions'] for r in result.values())==1,'admission count')
    check(sum(len(r['projection_checks']) for r in result.values())==8,'projection count')
    return result


def projection_cases(source):
    # Only the pinned, dependency-free comparator definition is evaluated.
    check(blob(source)=='7c45d22632375c9ec1eb872eb943177a63165a80','projection source')
    tree=ast.Module(body=[function(ast.parse(source),'projection_equal')],type_ignores=[])
    env={}
    exec(compile(tree,SUPPORT,'exec'),env)
    equal=env['projection_equal']
    results={}
    for label,x,y,expected in [
        ('mapping order',{'a':1,'b':[True]},{'b':[True],'a':1},True),
        ('nested boolean',{'x':[False]},{'x':[0]},False),
        ('integer key',{True:'x'},{1:'x'},False),
        ('numeric type',1.0,1,False),('signed zero',-0.0,0.0,False),
        ('sequence order',[1,2],[2,1],False)]:
        check(equal(x,y) is expected and equal(y,x) is expected,'comparator '+label)
        results[label]=dict(python_equal=x==y,projection_equal=expected)
    return results


def build(root):
    refs=json.loads((Path(__file__).parent/'snapshots.json').read_text())
    data={}
    for rev in REVS:
        files={}
        for path,pin in refs[rev]['blobs'].items():
            text=(root/rev/path).read_bytes().decode()
            check(blob(text)==pin,'source drift '+path)
            files[path]=text
        data[rev]=files
    for rev in REVS:
        for path in (A,) if rev=='e46' else (A,B,P,U):
            check(data[rev][path]==data['stage'][path],'test identity')
    check(data['stage']==data['measured'],'measured file set')
    old,production,live=({p:data[r][p] for p in PATHS} for r in ('e46','e54','stage'))
    b=rebuild_b(old,data['e46'][A],'B')
    e=rebuild_b(old,data['e46'][A],'E')
    check(b==normalized(production,data['e54'][B]),'B handoff')
    check([k for k in methods(b) if ast.dump(methods(b)[k])!=ast.dump(methods(e)[k])]==['GraphTraversalEngine.walk'],'E scope')
    pins=next(n.value for n in ast.parse(data['e54'][B]).body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='BLOBS')
    check([blob(b[p]) for p in PATHS]==[ast.literal_eval(n) for n in pins.values],'B blobs')
    p,u=candidates(production)
    check([sha(p[x].encode()) for x in PATHS]==P_HASHES,'P sources')
    header=literal(ast.parse(data['stage'][B]),'IMPORT')
    check([live[q].count(header) for q in PATHS]==[1,0,0],'normalized import cuts')
    check(all(live[q].count(header.strip())==1 for q in PATHS),'kernel imports')
    normalized_live=normalized({REF:live[REF]},data['stage'][B])
    check(blob(normalized_live[REF])=='3f11771dd8c3854ebf49d20601c8f07fcdeb3c5c','measured B stop')
    check(all('        return candidates\n' not in live[q] for q in PATHS),'obsolete P cut')
    check('        for edge in self.graph.edges:\n            outgoing.setdefault(edge.source_id, []).append(edge)' not in live[REF],'obsolete A cut')
    kernel=[ast.parse(data[r][K]) for r in ('e54','stage')]
    for key in ['drive','State','Pending','Examination','Hit']:
        check(ast.dump(function(kernel[0],key))==ast.dump(function(kernel[1],key)),'kernel '+key)
    summary=dict(methods=diffs(u,live),projection=projection_cases(data['stage'][SUPPORT]),
                 sources={tag:{q:blob(t) for q,t in files.items()} for tag,files in
                          [('B',b),('E',e),('P',p),('U',u),('normalized_measured',normalized_live)]})
    return summary


def obligation(row):
    name=row['nodeid']
    check(row['wrapper']=='INSUFFICIENT_EVIDENCE' and row['credit']=='0','credit transfer')
    key=row['source_stop']
    if key=='frozen adjacency rewrite':
        check('::test_qualified_prior_control_on_actual_variant[' in name and row['epoch']=='e46','adjacency ID')
        if name.endswith('-E]'):
            check(row['report']=='94-E','E disposition')
            return 'E installer historical','paired B helper',name[:-2]+'B]'
        check(name.endswith('-B]') and row['report']=='94-B','B disposition')
        return 'B constructor historical','B admission and occurrence order',name
    if key=='normalized production blob':
        check('::test_actual_focused_control[' in name and row['epoch']=='e54','focused ID')
        return 'B source pin historical','registered methods, kernel and binding policy',name
    check(key=='frozen producer rewrite' and '::test_u_reapply_comparative_controls[' in name
          and row['epoch']=='e54','producer ID')
    if name.endswith('[association_storage]'):
        return 'P/U installation historical','builder isolation only',name
    if '[untagged_' in name:
        return 'P/U installation historical','untagged provider only',name
    return 'P/U installation historical','producer reach, projection and occurrence mapping',name


def publish(root,prior,out):
    check(sha(Path(__file__).with_name('snapshots.json').read_bytes())==
          'e2d748ab34dc06e2083653c76e4d4440f4ae35a7d4d41597ab7efc10a08d5480','snapshot manifest')
    summary=build(root)
    check(sha(prior.read_bytes())=='6fd47655424c9a4df40b6068ba7f90feb8da803f9725bca9471f514d5992f9fe','S1.98 inventory')
    with prior.open(encoding='utf-8') as stream:
        rows=list(csv.DictReader(stream))
    ids={r['nodeid'] for r in rows}
    check(len(ids)==len(rows)==336,'population')
    links=[]
    for r in rows:
        historical,live,owner=obligation(r)
        check(owner in ids,'missing counterpart')
        links.append(dict(nodeid=r['nodeid'],source_stop=r['source_stop'],historical=historical,
                          live_review=live,review_id=owner,fixture=r['fixture'],original_failure=r['original_failure'],
                          adverse=r['unguarded_failure'],wrapper=r['wrapper'],credit=0))
    out.mkdir(parents=True,exist_ok=True)
    table=out/'obligations.csv'
    with table.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(links[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(links)
    summary.update(links_sha256=sha(table.read_bytes()),snapshots_sha256=sha(Path(__file__).with_name('snapshots.json').read_bytes()),
                   historical=dict(Counter(r['historical'] for r in links)),live_review=dict(Counter(r['live_review'] for r in links)),
                   exact_import_templates=[1,0,0],wrapper_credit=0,open_wrappers=len(ids),decision='BLOCKED',authority='HOLD')
    (out/'summary99.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    publish(*map(Path,sys.argv[1:]))
