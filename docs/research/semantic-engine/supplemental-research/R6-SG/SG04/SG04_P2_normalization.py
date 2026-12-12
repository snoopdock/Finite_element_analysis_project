"""SG04 Pass 2. Research-only scoped equality normalization and double-cut subset.
Run beside the exact Pass 1 script. Python standard library. No native Beta parser.
"""
from pathlib import Path
from itertools import product
from collections import Counter
from contextlib import redirect_stdout
from io import StringIO
import runpy, sys, json, hashlib, platform

# Execute the original P1 regression without changing its saved results.
HERE=Path(__file__).resolve().parent
old=sys.argv[:]
try:
    sys.argv=[str(HERE/'SG04_P1_discriminators.py')]
    with redirect_stdout(StringIO()): p1=runpy.run_path(sys.argv[0])
finally: sys.argv=old
Graph,G,check_graph,evaluate,translate,fol=(p1[k] for k in ('Graph','G','check_graph','evaluate','translate','fol'))
A,B=p1['A'],p1['B']
# Local connected components, not global identity components.
def classes(g,a):
    pending={i for i,p in g.segments if p==a}
    edges=[(x,y) for _,p,x,y in g.joins if p==a]
    out=[]
    while pending:
        c={min(pending)}
        while True:
            nxt=c|{v for x,y in edges for u,v in ((x,y),(y,x)) if u in c}
            if nxt==c: break
            c=nxt
        pending-=c;out.append(tuple(sorted(c)))
    return out

def normalize(g):
    """Produce FOL AST, with binder/anchor map and residual equality receipts.
    Fresh source IDs guaranteed by P1 validator. Descendants see representative
    of their original parent segment; constraints stay in their original area.
    No claim to canonical logical equivalence or recoverability from formula alone.
    """
    check_graph(g); receipts={}
    def visit(a,env):
        local={}; bound=[]; terms=[]; groups=[]
        for c in classes(g,a):
            anchors=sorted({env[x] for _,p,x,y in g.crossings if p==a and y in c})
            rep=anchors[0] if anchors else c[0]
            local.update(dict.fromkeys(c,rep))
            if not anchors: bound.append(rep)
            guards=[('eq',rep,x) for x in anchors[1:]]
            terms.extend(guards)
            groups.append({'members':list(c),'anchors':anchors,'representative':rep,'guards':guards})
        for _,p,k,args in g.spots:
            if p==a:terms.append(('atom',k,tuple(local[x] for x in args)))
        for b,p in g.areas:
            if p==a:terms.append(('not',visit(b,local)))
        receipts[a]={'classes':groups,'bound':bound}
        f=('and',tuple(terms))
        for x in reversed(bound):f=('exists',x,f)
        return f
    f=visit('r',{});return f,receipts

def free(f):
    k=f[0]
    if k=='atom':return set(f[2])
    if k=='eq':return set(f[1:])
    if k=='and':return set().union(*(free(t) for t in f[1]))
    if k=='not':return free(f[1])
    if k=='exists':return free(f[2])-{f[1]}
    raise ValueError(k)

def collapse(g,mid):
    """Conservative sufficient profile: one inner area, no spots in mid,
    each local join-component pinned to exactly one original parent segment.
    Convert incoming inner crossings into local joins; move inner bindings,
    spots, joins and direct children to parent. Preserve all unrelated IDs.
    Returns graph plus explicit transport. Reject even harmless extra content.
    """
    check_graph(g); parents=dict(g.areas)
    if mid=='r' or mid not in parents:raise ValueError('not cut area')
    parent=parents[mid]; kids=[a for a,p in g.areas if p==mid]
    if len(kids)!=1 or any(p==mid for _,p,*_ in g.spots):raise ValueError('not empty intermediary')
    inner=kids[0]; transport={}
    for c in classes(g,mid):
        pins={x for _,p,x,y in g.crossings if p==mid and y in c}
        if len(pins)!=1:raise ValueError('unbound or multiple anchors')
        transport.update(dict.fromkeys(c,next(iter(pins))))
    def move(p):return parent if p==inner else p
    areas=tuple((a,move(p)) for a,p in g.areas if a not in (mid,inner))
    segments=tuple((x,move(p)) for x,p in g.segments if p!=mid)
    spots=tuple((i,move(p),k,args) for i,p,k,args in g.spots)
    joins=tuple((i,move(p),x,y) for i,p,x,y in g.joins if p!=mid)
    joins+=tuple((i,parent,transport[x],y) for i,p,x,y in g.crossings if p==inner)
    crossings=tuple((i,p,x,y) for i,p,x,y in g.crossings if p not in (mid,inner))
    result=Graph(areas,segments,spots,joins,crossings);check_graph(result)
    return result,{'removed_areas':[mid,inner],'middle_transport':transport,'promoted_area':parent}

checks=Counter(); cases=Counter(); witnesses={}; details={}
def ck(f,condition,context=None):
    assert condition,(f,context);checks[f]+=1

def model(c):
    n,p,q,r=c;return n,{'P':frozenset((x,) for x in p),'Q':frozenset((x,) for x in q),'R':r}
def remember(k,c):
    if k not in witnesses:
        n,p,q,r=c;witnesses[k]={'n':n,'P':sorted(p),'Q':sorted(q),'R':sorted(r)}
def test(f,g,cs):
    nf,receipt=normalize(g);ck(f,not free(nf),'closed normalized formula')
    for c in cs:
        n,m=model(c);v=evaluate(g,n,m)
        ck(f,fol(translate(g),n,m)==v,c);ck(f,fol(nf,n,m)==v,c);cases[f]+=1
    return nf,receipt

def reject(f,g,a):
    try:collapse(g,a)
    except ValueError as e:ck(f,True);details.setdefault('collapse_rejections',[]).append(str(e));return
    raise AssertionError('unsafe collapse admitted')

U=list(p1['unary_models']());R=list(p1['binary_models']());M=list(p1['mixed_models']())
# Keep twelve existing research families. New probes are variants, not new families.
for f,names,cs in [('F01',['sep','shared'],U),('F02',['fwd','rev'],M),('F03',['any_r','loop','neq_r'],R),('F04',['none_p','some_not_p','dot','blank'],U),('F05',['all_p_q'],U),('F06',['forall_exists','exists_forall'],R),('F07',['join','neq'],U),('F08',['no_both','shared_no'],U),('F09',['through','with_condition','changed'],U),('F10',['neg_sep','neg_join'],U),('F11',['cap','rename'],M),('F12',['U','V','W','Pexist'],M)]:
    for name in names:test(f,p1[name],cs)
# F07: multiple outer anchors collapse into a residual equality at inner scope.
mult=G([('x','r'),('y','r'),('u','a'),('v','a')],[('r','P',['x']),('r','Q',['y']),('a','P',['u'])],[('a','u','v')],[('a','x','u'),('a','y','v')],A)
nf,receipt=test('F07',mult,U)
ck('F07',receipt['a']['classes'][0]['guards']==[('eq','x','y')]);ck('F07',not receipt['a']['bound'])
for c in U:
    n,m=model(c);_,p,q,_=c
    expected=any(x!=y for x in p for y in q) # P(x) true in outer, denied (x=y and P(x))
    ck('F07',fol(nf,n,m)==expected)
    wrong=any(x==y and not (x==y and x in p) for x in p for y in q) # global merge forces outer equality
    if expected!=wrong:remember('F07_global_merge',c)
# F07: open formula projection at a region; compare every boundary assignment.
# Formula ∃u v w.(u=v ∧ u=x ∧ v=y ∧ R(v,w)), residual x=y and ∃w R(x,w).
open_g=G([('x','r'),('y','r'),('u','a'),('v','a'),('w','a')],[('a','R',['v','w'])],[('a','u','v')],[('a','x','u'),('a','y','v')],A)
open_f=normalize(open_g)[0]
while open_f[0]=='exists':open_f=open_f[2]
open_f=open_f[1][0][1] # unnegated child under the root conjunction
for c in R:
    n,m=model(c)
    for x,y in product(range(n),repeat=2):
        raw=any(u==v and u==x and v==y and (v,w) in m['R'] for u,v,w in product(range(n),repeat=3))
        reduced=x==y and any((x,w) in m['R'] for w in range(n))
        ck('F07',free(open_f)=={'x','y'} and raw==reduced==fol(open_f,n,m,{'x':x,'y':y}));details['open_boundary_cases']=details.get('open_boundary_cases',0)+1
# F09: positive and negative contexts, empty pass-through, extra intervening constraints.
pass2=G([('x','r'),('y','r'),('u','a'),('v','a'),('s','b'),('t','b')],[('r','P',['x']),('b','R',['s','t'])],cross=[('a','x','u'),('a','y','v'),('b','u','s'),('b','v','t')],areas=B)
neg=p1['combine'](A,p1['graft'](p1['through'],'a','n_'))
# Inner child area survives promotion and its original binder is still in its parent.
child=G([('x','r'),('u','a'),('v','b'),('w','c')],[('r','P',['x']),('c','Q',['w'])],cross=[('a','x','u'),('b','u','v'),('c','v','w')],areas=B+(('c','b'),))
for label,g,mid,cs in [('blank_through',p1['through'],'a',U),('two_anchors_separate',pass2,'a',M),('odd_parent',neg,'n_a',U),('inner_child_preserved',child,'a',U),('blank',G(areas=B),'a',U)]:
    h,receipt=collapse(g,mid);details.setdefault('collapse_admitted',{})[label]=receipt
    for c in cs:
        n,m=model(c);ck('F09',evaluate(g,n,m)==evaluate(h,n,m),label);ck('F09',fol(normalize(h)[0],n,m)==evaluate(g,n,m),label);cases['F09']+=1
unbound=G([('u','a'),('v','b')],[('b','P',['v'])],cross=[('b','u','v')],areas=B)
sharedanchor=G([('x','r'),('y','r'),('u','a'),('v','b')],[('r','P',['x']),('r','Q',['y']),('b','P',['v'])],cross=[('a','x','u'),('a','y','u'),('b','u','v')],areas=B)
for g in [unbound,sharedanchor,p1['with_condition'],p1['changed'],G(areas=B+(('c','a'),))]:reject('F09',g,'a')
for c in U:
    n,m=model(c);_,p,q,_=c
    a=evaluate(unbound,n,m);b=bool(p)
    ck('F09',a==(len(p)==n))
    if a!=b:remember('F09_unbound_universal_vs_existential',c)
    a=evaluate(sharedanchor,n,m);ck('F09',a==bool(p and q)) # P(x) ensures inner P, regardless of guard
    # Wrong collapse with global equality x=y would require P∩Q.
    if a!=bool(p&q):remember('F09_multi_anchor_guard',c)
# F10: multi-peg local equality addition strengthens leaf, reverses in cut.
for c in U:
    n,m=model(c);a=evaluate(p1['sep'],n,m);b=evaluate(p1['join'],n,m)
    ck('F10',not b or a);ck('F10',not (not a) or not b)
# F11: rename all occurrence IDs, preserving root, then reorder storage.
cap=p1['cap'];rev=Graph(tuple(reversed(cap.areas)),tuple(reversed(cap.segments)),tuple(reversed(cap.spots)),tuple(reversed(cap.joins)),tuple(reversed(cap.crossings)))
for c in M:
    n,m=model(c);ck('F11',fol(normalize(cap)[0],n,m)==fol(normalize(rev)[0],n,m)==fol(normalize(p1['rename'])[0],n,m))
# F01/F03: positive root-only graph with joins, compare with mapping into complete finite relational structure.
for f,g,cs in [('F01',p1['join'],U),('F03',p1['loop'],R),('F03',p1['any_r'],R)]:
    for c in cs:
        n,m=model(c);comp=classes(g,'r');loc={x:i for i,k in enumerate(comp) for x in k}
        hom=any(all(tuple(t[loc[x]] for x in args) in m[k] for _,_,k,args in g.spots) for t in product(range(n),repeat=len(comp)))
        ck(f,hom==evaluate(g,n,m))
ck('F11',set(checks)=={f'F{i:02}' for i in range(1,13)})
assert set(witnesses)=={'F07_global_merge','F09_unbound_universal_vs_existential','F09_multi_anchor_guard'}
result={'profile':'SG04-BETA-SCOPED-SEGMENTS-P2-v0','runtime':platform.python_version(),'p1_regression_assertions':p1['result']['total_assertions'],'p1_script_sha256':hashlib.sha256((HERE/'SG04_P1_discriminators.py').read_bytes()).hexdigest(),'families':12,'cases':dict(sorted(cases.items())),'total_cases':sum(cases.values()),'assertions':dict(sorted(checks.items())),'total_assertions':sum(checks.values())+1,'cross_family_assertions':1,'witnesses':witnesses,'details':details,'status':'PASS','bounds':p1['result']['limits']}
s=json.dumps(result,indent=2,sort_keys=True)+'\n'
if len(sys.argv)>1:Path(sys.argv[1]).write_text(s,encoding='utf8')
print(s,end='')
