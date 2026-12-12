"""SG05 P2 finite named relational semantics; standard library only.
Independent ground bitset oracle versus explicit transition exploration.
No generic core, new individuals, or production admission.
"""
from itertools import product
from collections import Counter, deque
from pathlib import Path
import json,sys,subprocess,tempfile
D=('a','b'); SIG={'A':1,'B':1,'C':1,'R':2,'S':2}
U=tuple((p,*v) for p,k in SIG.items() for v in product(D,repeat=k)); IDX={a:i for i,a in enumerate(U)}
FULL=(1<<len(U))-1
A=(('A','?x'),);B=(('B','?x'),);C=(('C','?x'),)
R=(('R','?x','?y'),);S=(('S','?x','?y'),)
counts=Counter(); details={}; witnesses={}
def ck(f,x):
    if not x:raise AssertionError(f)
    counts[f]+=1
def vars_(rows):return sorted({x for a in rows for x in a[1:] if x.startswith('?')})
def mask(rows):return sum(1<<IDX[a] for a in set(rows))
def atoms(n):return [a for i,a in enumerate(U) if n>>i&1]
def inst(rows,m):return mask(tuple([a[0]]+[m.get(x,x) for x in a[1:]]) for a in rows)
def subs(rows):
    vs=vars_(rows)
    return [dict(zip(vs,vs2)) for vs2 in product(D,repeat=len(vs))]
def validate(rules):
    if len(rules)>6:raise ValueError('rule cap')
    for b,h in rules:
        if not h or not set(vars_(h))<=set(vars_(b)):raise ValueError('range')
        for p,*args in b+h:
            if p not in SIG or len(args)!=SIG[p] or any(a not in D and not a.startswith('?') for a in args):raise ValueError('signature')
def compile_(rules):
    validate(rules)
    return tuple((i,tuple(sorted(m.items())),inst(b,m),inst(h,m)) for i,(b,h) in enumerate(rules) for m in subs(b))
def le(a,b):return a&b==a
def close(f,gr):
    while True:
        g=f
        for _,_,b,h in gr:
            if le(b,f):g|=h
        if g==f:return f
        f=g
def successors(f,gr):return {f|h for _,_,b,h in gr if le(b,f) and f|h!=f}
def descendants(f,gr):
    seen={f};q=deque([f])
    while q:
        for g in successors(q.popleft(),gr)-seen:seen.add(g);q.append(g)
    return seen
# Compile quantified constraints to per-trigger extension sets. Negative uses all whole matches.
def compc(cs):
    out=[]
    for typ,b,h in cs:
        groups=[]
        for m in subs(b):
            ext=[]
            for n in subs(b+h):
                if all(n[k]==v for k,v in m.items()):ext.append(inst(b+h,n))
            groups.append((tuple(sorted(m.items())),inst(b,m),tuple(ext)))
        out.append((typ,tuple(groups)))
    return tuple(out)
def viol(f,cc):
    return {(i,m) for i,(typ,groups) in enumerate(cc) for m,b,ext in groups if le(b,f) and ((not any(le(h,f) for h in ext)) if typ=='+' else any(le(h,f) for h in ext))}
def ok(f,cc):return not viol(f,cc)
def restorable_raw(f,gr,cc):
    # Definition-level exhaustive check of each reachable state's violations.
    for g in descendants(f,gr):
        future=descendants(g,gr)
        for key in viol(g,cc):
            if not any(key not in viol(h,cc) for h in future):return False
    return True
def raw_reach(f,gr,ge,cc):
    # immediate RE evolution from any R-derived prefix; consistency by definition-level oracle
    if not restorable_raw(f,gr,cc):return set()
    seen={f};q=deque([f])
    while q:
        g=q.popleft()
        for p in descendants(g,gr):
            for h in successors(p,ge):
                if h not in seen and restorable_raw(h,gr,cc):seen.add(h);q.append(h)
    return seen
def macro_reach(f,gr,ge,cc):
    f=close(f,gr)
    if not ok(f,cc):return set(),[]
    seen={f};q=deque([f]);edges=[]
    while q:
        g=q.popleft()
        for i,m,b,h in ge:
            if not le(b,g) or le(h,g):continue
            k=close(g|h,gr)
            if ok(k,cc):
                edges.append((g,i,m,k))
                if k not in seen:seen.add(k);q.append(k)
    return seen,edges
# Direct set-based matching oracle does not use bitset grounding or extension compiler.
def direct_match(rows,f,m):
    return all(tuple([a[0]]+[m.get(x,x) for x in a[1:]]) in f for a in rows)
def direct_ok(f,cs):
    f=set(atoms(f))
    for typ,b,h in cs:
        if typ=='-':
            if any(direct_match(b+h,f,m) for m in subs(b+h)):return False
        else:
            for m in subs(b):
                if direct_match(b,f,m) and not any(all(n[k]==v for k,v in m.items()) and direct_match(b+h,f,n) for n in subs(b+h)):return False
    return True
# Exact serialized trace verification, including explicit finite grounding coverage.
def receipt(f,gr):
    t=[];g=f
    while True:
        p=next(((i,m,b,h) for i,m,b,h in gr if le(b,g) and not le(h,g)),None)
        if p is None:return {'start':f,'target':g,'steps':t}
        i,m,b,h=p; d=h&~g;t.append({'rule':i,'binding':dict(m),'delta':d});g|=d

def verify(rec,rules,initial,target,require_closed=True):
    # Independent set replay, checks explicit obligation and validates input fields.
    try:
        validate(rules)
        if set(rec)!={'start','target','steps'} or rec['start']!=initial or rec['target']!=target or any(type(x)!=int or not 0<=x<=FULL for x in (initial,target,rec['start'],rec['target'])) or not isinstance(rec['steps'],list):return False
        f=set(atoms(initial))
        for s in rec['steps']:
            if set(s)!={'rule','binding','delta'}:return False
            i,m,d=s['rule'],s['binding'],s['delta']
            if type(i)!=int or not 0<=i<len(rules) or type(d)!=int or not 0<d<=FULL or not isinstance(m,dict):return False
            b,h=rules[i]
            if set(m)!=set(vars_(b)) or any(v not in D for v in m.values()) or not direct_match(b,f,m):return False
            head={tuple([a[0]]+[m.get(x,x) for x in a[1:]]) for a in h}
            if set(atoms(d))!=head-f:return False
            f|=head
        if f!=set(atoms(target)):return False
        return not require_closed or all(not direct_match(b,f,m) or direct_match(h,f,m) for b,h in rules for m in subs(b))
    except (TypeError,ValueError,KeyError,AttributeError):return False
# F01-F03 reuse prior ordered/shared/repeated families, direct vs compiled truth.
for f in range(1<<6): # 6 unary bits, use full R subsets separately below
    for rules in [((A+B,C),),((A,B+C),),((A+B, C),(C,A))]:
        gr=compile_(rules); c=close(f,gr); ck('F02',all(not direct_match(b,set(atoms(c)),m) or direct_match(h,set(atoms(c)),m) for b,h in rules for m in subs(b)))
for rmask in range(16):
    f=rmask<<6
    for b,h,k in [(R,S,'F01'),((('R','?x','?x'),),A,'F03')]:
        gr=compile_(((b,h),)); got=close(f,gr); expected=f
        for m in subs(b):
            if direct_match(b,set(atoms(f)),m):expected|=inst(h,m)
        ck(k,got==expected)
# F04 malformed profile
for bad in [((A,(('B','?z'),)),),((A,(('B','c'),)),),((A,(('R','?x'),)),),((A,()),),((A,B),)*7]:
    try:compile_(bad)
    except ValueError:ck('F04',True)
    else:ck('F04',False)
# Fixed 6-unary-atom subuniverse; six R profiles and five C profiles.
rs=[(),((A,B),),((A,B),(B,C)),((A,B+C),),((A,B),(B,A)),((A+B,C),)]
cs=[(),(('+',A,B),),(('+',A,B),('+',B,C)),(('-',A+B,()),),(('+',A,B),('-',B+C,()))]
for rules,cons,f in product(rs,cs,range(64)):
    gr=compile_(rules);cc=compc(cons);l=close(f,gr); reach=descendants(f,gr)
    ck('F06', l in reach and all(le(g,l) and close(g,gr)==l for g in reach))
    ck('F09',ok(l,cc)==restorable_raw(f,gr,cc))
    ck('F09',all(ok(g,cc)==direct_ok(g,cons) for g in reach))
    # Every violation's restorable status is exactly absence at L (named bindings fixed).
    ck('F11',all((any(k not in viol(h,cc) for h in descendants(g,gr)))==(k not in viol(l,cc)) for g in reach for k in viol(g,cc)))
    ck('F10',all(viol(g,cc)&{(i,m) for i,(typ,groups) in enumerate(cc) if typ=='-' for m,_,_ in groups} <= viol(l,cc) for g in reach))
    rec=receipt(f,gr);ck('F08',verify(rec,rules,f,l))
    if all(typ=='+' and set(vars_(h))<=set(vars_(b)) for typ,b,h in cons):
        extended=compile_(rules+tuple((b,h) for _,b,h in cons))
        ck('F07',ok(l,cc)==(close(f,extended)==l))
    # equal unconstrained closure for split inference rules
    split=tuple((b,(a,)) for b,h in rules for a in h)
    ck('F05',close(f,compile_(split))==l)
# Compare raw and normalized R/E path state classes, not raw equality.
es=[((C,A+B),),((C,A),(C,B)),((B,C),),((A,C),)]
for rules,cons,evol,f in product(rs,cs,es,range(64)):
    gr=compile_(rules);ge=compile_(evol);cc=compc(cons)
    raw=raw_reach(f,gr,ge,cc);macro,edges=macro_reach(f,gr,ge,cc)
    ck('F12',{close(g,gr) for g in raw}==macro)
    ck('F12',all(ok(g,cc) and close(g,gr)==g for g in macro))
    ck('F12',all(le(g,h) and g!=h for g,_,_,h in edges))
# Existential constraint head with fresh *bound* variable, not a rule-created individual.
for f in range(1<<8):
    g=(f&15)|((f>>4)<<6);cons=(('+',A,R+(('B','?y'),)),)
    ck('F09',ok(g,compc(cons))==direct_ok(g,cons))
# Targeted restoration and grouping discriminators.
f=mask([('A','a')]);r=((A,B),(B,C));gr=compile_(r);cc=compc((('+',A,B),('+',B,C)))
ck('F11',not ok(f,cc) and restorable_raw(f,gr,cc));ck('F11',not restorable_raw(f,compile_(((A,B),)),cc))
witnesses['repair_creates_unrestorable']={'initial':atoms(f),'after_first_repair':atoms(close(f,compile_(((A,B),)))),'missing':('C','a')}
f=mask([('C','a')]);c=compc((('+',A,B),('+',B,A)));group=compile_(((C,A+B),));split=compile_(((C,A),(C,B)))
ck('F12',close(f,group)==close(f,split));g,_=macro_reach(f,(),group,c);s,_=macro_reach(f,(),split,c);ck('F12',len(g)==2 and len(s)==1)
# Inference may complete split action before validation; do not conflate SEC and SREC.
mg,_=macro_reach(f,compile_(((A,B),)),compile_(((C,A),)),c);ck('F12',close(f,group) in mg)
witnesses['grouped_vs_split']={'grouped':len(g),'split':len(s),'with_inference_repair':len(mg)}
# Negative-only constraints: endpoint safety implies every additive prefix is safe.
for rules,f in product(rs,range(64)):
    gr=compile_(rules);c=compc((('-',A+B,()),));states=descendants(f,gr)
    ck('F10',all(not ok(g,c) or all(ok(p,c) for p in states if le(p,g)) for g in states))
# Adversarial replay (wrong endpoint, head subset, bogus bindings, unsupported addition etc).
r=((A,B+C),);f=mask([('A','a')]);rec=receipt(f,compile_(r));target=rec['target'];ck('F08',verify(rec,r,f,target))
import copy
for field,value in [('rule',True),('rule',9),('binding',{'?x':'b'}),('binding',{}),('binding',{'?x':'c'}),('delta',mask([('B','a')])),('delta',mask([('B','a'),('C','a'),('A','b')])),('delta',0),('delta',True)]:
    bad=copy.deepcopy(rec);bad['steps'][0][field]=value;ck('F08',not verify(bad,r,f,target))
ck('F08',not verify(rec,r,f,target|mask([('A','b')])));ck('F08',not verify(rec,r,0,target))
partial={'start':f,'target':f,'steps':[]};ck('F08',verify(partial,r,f,f,False) and not verify(partial,r,f,f,True))
# P1 regression in a disposable directory (no changes to archived results).
with tempfile.TemporaryDirectory() as t:
    p=Path(t)/'p1.json';subprocess.run([sys.executable,str(Path(__file__).with_name('SG05_P1_discriminators.py')),str(p)],check=True,stdout=subprocess.DEVNULL)
    prior=json.loads(p.read_text());assert prior['total_assertions']==2229 and prior['status']=='PASS'
assert len(counts)==12
result={'profile':'SG05-P2-FIXED-NAMED-v0','status':'PASS','python':sys.version.split()[0],'domain':list(D),'universe_atoms':len(U),'families':len(counts),'counts':dict(sorted(counts.items())),'total_assertions':sum(counts.values()),'P1_regression_assertions':prior['total_assertions'],'restoration_configurations':len(rs)*len(cs)*64,'RE_configurations':len(rs)*len(cs)*len(es)*64,'witnesses':witnesses,'limits':'finite named monotone set semantics; tests share schema and variable enumeration; no core or topology, actual backend, general complexity proof or fresh witness.'}
Path(sys.argv[1] if len(sys.argv)>1 else 'SG05_P2_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result,indent=2))
