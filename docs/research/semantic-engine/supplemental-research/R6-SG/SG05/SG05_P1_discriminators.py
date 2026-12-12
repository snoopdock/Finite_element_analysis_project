"""SG05 P1: fixed named finite relational profile, no fresh individuals.
Research experiment; not full SG family or production engine. Python stdlib.
"""
from itertools import product
from collections import Counter, deque
from pathlib import Path
import json, sys
D=('a','b'); sig={'A':1,'B':1,'C':1,'R':2,'S':2}
U=frozenset((p,*v) for p,k in sig.items() for v in product(D,repeat=k))
counts=Counter(); cases=Counter()
def ck(k,b):
    if not b: raise AssertionError(k)
    counts[k]+=1
def powers(s):
    s=sorted(s)
    for mask in range(1<<len(s)): yield frozenset(a for i,a in enumerate(s) if mask>>i&1)
def vs(rows): return sorted({x for a in rows for x in a[1:] if x.startswith('?')})
def inst(rows,m): return frozenset((a[0],*(m.get(x,x) for x in a[1:])) for a in rows)
def validate(rules):
    if len(rules)>6: raise ValueError('templates')
    for b,h in rules:
        if not h or not set(vs(h))<=set(vs(b)): raise ValueError('range restriction')
        for a in b+h:
            if a[0] not in sig or len(a)!=sig[a[0]]+1 or any(x not in D and not x.startswith('?') for x in a[1:]):raise ValueError('signature')
def match(rows,F,fixed=None):
    fixed={} if fixed is None else dict(fixed)
    def go(i,m):
        if i==len(rows): yield m;return
        a=rows[i]
        for t in sorted(F):
            if t[0]!=a[0]:continue
            n=m.copy()
            for x,y in zip(a[1:],t[1:]):
                if x.startswith('?'):
                    if x in n and n[x]!=y:break
                    n[x]=y
                elif x!=y:break
            else:yield from go(i+1,n)
    yield from go(0,fixed)
def closure(F,rules,budget=32,reverse=False):
    validate(rules); F=frozenset(F); trace=[]
    if not F<=U:raise ValueError('facts')
    while True:
        enabled=[(i,m,inst(h,m)-F) for i,(b,h) in enumerate(rules) for m in match(b,F) if inst(h,m)-F]
        if not enabled:return 'SATURATED',F,trace
        if len(trace)>=budget:return 'UNKNOWN_BUDGET',F,trace
        i,m,d=enabled[-1 if reverse else 0];trace.append((i,m,d));F=F|d
def ground_rules(rules):
    return [(inst(b,m),inst(h,m)) for b,h in rules for v in product(D,repeat=len(vs(b))) for m in [dict(zip(vs(b),v))]]
def oracle(F,rules):
    # independent grounding and simultaneous rounds, no join matcher
    gr=ground_rules(rules);F=frozenset(F)
    while True:
        G=F|frozenset(a for b,h in gr if b<=F for a in h)
        if G==F:return F
        F=G
def verify(F,rules,trace,target,require_closed=True):
    # separate grounding-based checker, not closure scheduler
    F=frozenset(F)
    for i,m,d in trace:
        if type(i)!=int or not 0<=i<len(rules):return False
        b,h=rules[i]
        if set(m)!=set(vs(b)) or not set(m.values())<=set(D):return False
        gb,gh=inst(b,m),inst(h,m)
        if not gb<=F or not d or d!=gh-F:return False
        F=F|d
    return F==target and (not require_closed or all(not b<=F or h<=F for b,h in ground_rules(rules)))
def violations(F,b,h):
    return {tuple(sorted(m.items())) for m in match(b,F) if not any(match(h,F,m))}
def positive(F,b,h):return not violations(F,b,h)
def negative(F,b,h):return not any(match(b+h,F))
def reachable(start,rules,ok):
    seen={start} if ok(start) else set();q=deque(seen)
    while q:
        f=q.popleft()
        for b,h in rules:
            for m in match(b,f):
                g=f|inst(h,m)
                if g not in seen and ok(g):seen.add(g);q.append(g)
    return seen
A=(('A','?x'),);B=(('B','?x'),);C=(('C','?x'),)
R=(('R','?x','?y'),); S=(('S','?x','?y'),)
# F01 exact role match; F02 shared binding; F03 repeated variable.
for f in powers(a for a in U if a[0] in ('A','B','R')):
    ck('F01',set(tuple(sorted(m.items())) for m in match(R,f))=={(('?x',a),('?y',b)) for a,b in product(D,repeat=2) if ('R',a,b) in f}); cases['F01']+=1
    ck('F02',{m['?x'] for m in match(A+B,f)}=={a for a in D if ('A',a) in f and ('B',a) in f});cases['F02']+=1
    ck('F03',{m['?x'] for m in match((('R','?x','?x'),),f)}=={a for a in D if ('R',a,a) in f});cases['F03']+=1
# F04 range restriction; F05 exact grouped head, including empty substitution.
for bad in [((A,(('B','?z'),)),), ((A,(('B','c'),)),), ((A,(('R','?x'),)),), ((A,()),), ((A,B),)*7]:
    try:validate(bad)
    except ValueError:ck('F04',True)
    else:ck('F04',False)
for f in powers(a for a in U if a[0] in ('A','B','C')):
    rules=((A,B+C),((),(('A','a'),)))
    st,g,t=closure(f,rules);ck('F05',st=='SATURATED' and verify(f,rules,t,g) and g==oracle(f,rules));cases['F05']+=1
    for i,m,d in t:
        if i==1:ck('F05',m=={})
# F06 schedule and closure; F07 least model via exhaustive models.
rules=((R+(('R','?y','?z'),),(('R','?x','?z'),)),(R,S),(S+(('S','?y','?z'),),(('S','?x','?z'),)))
for f in powers(a for a in U if a[0] in ('R','S')):
    st,g,t=closure(f,rules); st2,g2,t2=closure(f,rules,reverse=True)
    ck('F06',st==st2=='SATURATED' and g==g2==oracle(f,rules));ck('F06',verify(f,rules,t,g) and verify(f,rules,t2,g2));ck('F06',len(t)<=len(U)-len(f));cases['F06']+=1
small=frozenset(a for a in U if a[0] in ('A','B','C'));rules=((A,B),(B,C),(C,A))
for f in powers(small):
    g=oracle(f,rules); models=[m for m in powers(small) if f<=m and all(not b<=m or h<=m for b,h in ground_rules(rules))]
    ck('F07',bool(models) and g==frozenset.intersection(*models));cases['F07']+=1
# F08 separate sound trace and saturation, forged data, budget.
f=frozenset({('A','a')});rules=((A,B),(B,C));st,g,t=closure(f,rules)
ck('F08',verify(f,rules,t,g)); partial=f|t[0][2]
ck('F08',verify(f,rules,t[:1],partial,False) and not verify(f,rules,t[:1],partial))
ck('F08',not verify(f,rules,t,g|{('C','b')}));ck('F08',not verify(f,rules,[(0,{'?x':'b'},frozenset({('B','b')}))],f|{('B','b')},False))
ck('F08',closure(f,rules,0)[0]=='UNKNOWN_BUDGET');ck('F08',closure(f,rules,1)[0]=='UNKNOWN_BUDGET');ck('F08',closure(f,rules,2)[0]=='SATURATED')
# F09 positive universal-existential constraint, F10 forbidden pattern; complete named view only.
for f in powers(a for a in U if a[0] in ('A','B','R')):
    body=A;head=R+(('B','?y'),)
    expected={a for a in D if ('A',a) in f and not any(('R',a,b) in f and ('B',b) in f for b in D)}
    ck('F09',violations(f,body,head)=={(('?x',a),) for a in expected});cases['F09']+=1
    ck('F10',negative(f,body,head)==(not any(('A',a) in f and ('R',a,b) in f and ('B',b) in f for a,b in product(D,repeat=2))));cases['F10']+=1
# F11 rule vs constraint; positive repairable, negative irreversible under additions.
f=frozenset({('A','a')});rules=((A,B),)
ck('F11',not positive(f,A,B));g=oracle(f,rules);ck('F11',positive(g,A,B) and ('B','a') not in f)
ck('F11',negative(f,A,B) and not negative(g,A,B));ck('F11',all(not negative(h,A,B) for h in powers(small) if g<=h))
ck('F11',positive(f,(),A) and not negative(f,A,()) and positive(f,A,()))
# F12 grouped vs split action path. Constraints A -> B and B -> A;
# grouped action can create both from a C seed; either split creates violation.
f=frozenset({('C','a')});group=((C,A+B),);split=((C,A),(C,B));ok=lambda f:positive(f,A,B) and positive(f,B,A)
g=oracle(f,group);ck('F12',g==oracle(f,split));rg=reachable(f,group,ok);rs=reachable(f,split,ok)
ck('F12',g in rg and g not in rs and rs=={f});ck('F12',ok(f) and ok(g));ck('F12',not ok(f|{('A','a')}) and not ok(f|{('B','a')}))
result={'profile':'SG05-P1-FIXED-NAMED-v0','status':'PASS','python':sys.version.split()[0],'families':len(counts),'universe_atoms':len(U),'counts':dict(sorted(counts.items())),'cases':dict(sorted(cases.items())),'total_assertions':sum(counts.values()),'grouped_action':{'group_reachable':len(rg),'split_reachable':len(rs),'same_unconstrained_closure':True},'limitations':'fixed named view, no generic core finder, equality/type order, arbitrary serialized input, full SG complexity or actual backend'}
assert len(counts)==12
Path(sys.argv[1] if len(sys.argv)>1 else 'SG05_P1_results.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2))
