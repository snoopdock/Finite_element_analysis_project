"""SG-R05 source audit: ordered finite cuts-only forests and reversible laws.
Each tree is a tuple of children, forest is tuple of roots. Empty tree=().
Order retained for shortest/leftmost discriminator, not semantic significance.
"""
from functools import lru_cache
from collections import Counter
from pathlib import Path
import json,sys
C=Counter()
def ck(k,b):
    if not b:raise AssertionError(k)
    C[k]+=1
@lru_cache(None)
def forests(n):
    if n==0:return ((),)
    return tuple((t,)+rest for k in range(1,n+1) for t in forests(k-1) for rest in forests(n-k))
def val(f):return all(not val(t) for t in f)
def paths(f,p=()):
    for i,t in enumerate(f):
        q=p+(i,);yield q,t;yield from paths(t,q)
def get(f,p):
    for i in p:f=f[i]
    return f
def edit(f,p,new):
    if len(p)==1:return f[:p[0]]+new+f[p[0]+1:]
    i=p[0];return f[:i]+(edit(f[i],p[1:],new),)+f[i+1:]
@lru_cache(None)
def outcomes(f):
    moves=[edit(f,p,()) for p,t in paths(f) if () in t]
    if not moves:return frozenset({not f})
    return frozenset().union(*(outcomes(g) for g in moves))
def norm(f):
    """Bottom-up, only literal crossing and calling; trace every edit."""
    trace=[]
    while True:
        m=next(((p,t) for p,t in paths(f) if t and all(x==() for x in t)),None)
        if m is None:
            if len(f)>1:
                g=edit(f,(1,),());trace.append(('calling',(1,),f,g));f=g;continue
            return f,trace
        p,t=m
        if len(t)>1:
            q=p+(1,);g=edit(f,q,());trace.append(('calling',q,f,g))
        else:
            q=p;g=edit(f,q,());trace.append(('crossing',q,f,g))
        f=g
def verify_step(rule,p,f,g):
    try:
        if rule=='calling':return get(f,p)==() and sum(t==() for t in get(f,p[:-1]))>=2 and edit(f,p,())==g
        if rule=='crossing':return get(f,p)==((),) and edit(f,p,())==g
    except IndexError:return False
    return False
def alt(tree):
    candidates=[]
    def go(t,p,last):
        v=not val(t)
        if v==last:return
        if not t:
            if not v:candidates.append(p)
        else:
            for i,c in enumerate(t):go(c,p+(i,),v)
    if not val(tree):go(tree,(),False)
    return min(candidates,key=lambda p:(len(p),p)) if candidates else None
N=8;universe=tuple(f for n in range(N+1) for f in forests(n));steps=0;truths=0
for f in universe:
    ck('all_prune_orders_agree',outcomes(f)=={val(f)})
    reduced,trace=norm(f);ck('native_reduction_endpoint',reduced==(() if val(f) else ((),)))
    ck('native_trace_continuity',all(a[3]==b[2] for a,b in zip(trace,trace[1:])) and (not trace or (trace[0][2]==f and trace[-1][3]==reduced)))
    for r,p,b,a in trace:
        ck('native_rule_witness',verify_step(r,p,b,a));ck('native_rule_semantics',val(b)==val(a));steps+=1
    truths+=val(f)
# Theorem 2 omitted false premise case: empty cut -> double cut around H -> H.
for h in universe:
    false=((),);double=((h,),)
    ck('false_premise_repair',double==edit(false,(0,),((h,),)) and get(double,(0,))==(h,) and edit(double,(0,),h)==h and not val(false) and val(double)==val(h))
# Theorem 4 (even after correcting V=0 to V=1): off-path erase shortens other path.
# root with two depth-2 0 nodes, each a chain ending depth 4.
chain=(((),),);tree=(chain,chain);f=(tree,);g=edit(f,(0,1,0),())
old,new=alt(f[0]),alt(g[0]);ck('canonical_path_counterexample',val(f) and val(g) and old==(0,0,0) and new==(1,) and old[:len(new)]!=new)
# Lemma 5 constant caveat: outer cut around empty cut, tautological and variable-free.
ck('constant_clause_caveat',val((((),),)))
# pruning nonlocal structural change is not necessarily a single crossing or calling
f=((((),),()),);g=();ck('pruning_not_single_primitive',val(f) and () in f[0] and not verify_step('crossing',(0,),f,g) and not verify_step('calling',(0,),f,g))
res={'profile':'SG-R05-P1-ORDERED-FORESTS-v0','status':'PASS','forest_count':len(universe),'max_cuts':N,'true_forests':truths,'false_forests':len(universe)-truths,'native_reduction_steps':steps,'assertions':dict(sorted(C.items())),'total_assertions':sum(C.values()),'canonical_path_counterexample':{'before':tree,'after':edit((tree,),(0,1,0),()),'old_path':old,'new_path':new},'limits':'ordered syntax; no general Alpha completeness constructor; false premise repair uses explicit WO/DC argument in report; no native geometric parser'}
Path(sys.argv[1] if len(sys.argv)>1 else 'SG_R05_P1_results.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n');print(json.dumps(res,indent=2))
