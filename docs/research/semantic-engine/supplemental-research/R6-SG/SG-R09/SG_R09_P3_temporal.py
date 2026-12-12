"""P3: selected existing inc/double profile, not native GROOVE or full four-rule system."""
from itertools import product
from collections import deque
import json
from copy import deepcopy

PROFILE='SG-R09-P3-v1'
RULES=('inc','double')
COUNTS=dict(S07=0,S08=0)
# Per experiment global work cap counts every candidate examination, not just admitted edges.
WORK=0
MAX_WORK=10000
MAX_STATES=2048
MAX_DEPTH=8

def check(k,b):
    if not b: raise AssertionError((k,COUNTS[k]))
    COUNTS[k]+=1

def tick():
    global WORK
    WORK+=1
    if WORK>MAX_WORK: raise RuntimeError('global work cap; no result')

def valid(s):
    return type(s) is tuple and len(s)==2 and all(type(x) is int and 0<=x<=16 for x in s)

def step(s,r,i,mask):
    tick()
    x=s[i]
    if r=='inc':
        if mask&(1<<i): return 'REFUSED',None
        v=x+1
    else:
        if x>2: return 'REFUSED',None
        v=2*x
    if v>16: return 'UNKNOWN',None
    t=list(s);t[i]=v
    return 'ADMITTED',tuple(t)

def row_oracle(s,r,i,mask):
    # Direct graph-row reconstruction of selected P2 predicates; not byte-identical P2 replay.
    tick()
    es=[['a','u','v','A',s[0]],['b','v','w','A',s[1]]]
    for j,u in enumerate(('u','v')):
        if mask&(1<<j): es.append(['k'+str(j),u,u,'B',0])
    e=es[i]
    if r=='inc':
        if any(z[1:4]==[e[1],e[1],'B'] for z in es): return 'REFUSED',None
        y=e[4]+1
    else:
        if e[4] not in (0,1,2): return 'REFUSED',None
        y=e[4]+e[4]
    if y not in range(17): return 'UNKNOWN',None
    result=[z[:4]+[y if z[0]==e[0] else z[4]] for z in es]
    return 'ADMITTED',tuple(z[4] for z in result if z[3]=='A')

def outgoing(s,rules,mask,op):
    return {(r,i):op(s,r,i,mask) for r in rules for i in range(2)}

def explore(start,rules,mask,depth=8,limit=2048):
    # Candidate examinations counted globally; depth cutoff and state cutoff do not become deadlock.
    seen={start:0}; q=deque([start]); arcs=[]; gaps=[]
    while q:
        s=q.popleft()
        for (r,i),(status,t) in outgoing(s,rules,mask,step).items():
            if status=='UNKNOWN': gaps.append((s,r,i,'value_cap')); continue
            if status!='ADMITTED': continue
            if t not in seen:
                if seen[s]>=depth: gaps.append((s,r,i,'depth')); continue
                if len(seen)>=limit: gaps.append((s,r,i,'states')); continue
                seen[t]=seen[s]+1; q.append(t)
            arcs.append((s,r,i,t))
    return dict(start=start,rules=rules,mask=mask,states=sorted(seen),arcs=sorted(arcs),gaps=sorted(gaps))

def verify_closed(c,start,rules,mask):
    # Strict fixed-profile receipt, separate row oracle. Only complete closed reachable state claims.
    if type(c) is not dict or set(c)!={'start','rules','mask','states','arcs','gaps'}: return False
    if not valid(c['start']) or c['start']!=start or type(c['mask']) is not int or c['mask']!=mask or c['rules']!=rules or c['gaps']!=[]: return False
    if type(c['states']) is not list or not c['states'] or not all(valid(s) for s in c['states']): return False
    S=set(c['states'])
    if len(S)!=len(c['states']) or len(S)>MAX_STATES or start not in S: return False
    expected=set()
    for s in S:
        for (r,i),(status,t) in outgoing(s,rules,mask,row_oracle).items():
            if status=='UNKNOWN' or (status=='ADMITTED' and t not in S): return False
            if status=='ADMITTED': expected.add((s,r,i,t))
    if type(c['arcs']) is not list: return False
    if any(type(e) is not tuple or len(e)!=4 or not valid(e[0]) or not valid(e[3]) or type(e[1]) is not str or type(e[2]) is not int for e in c['arcs']): return False
    if len(set(c['arcs']))!=len(c['arcs']) or set(c['arcs'])!=expected: return False
    reached={start}
    for _ in range(len(S)):
        reached|={t for s,r,i,t in expected if s in reached}
    return reached==S

def reach(S,E,start):
    seen={start};q=deque([start])
    while q:
        s=q.popleft()
        for t in E[s]:
            if t not in seen:seen.add(t);q.append(t)
    return seen

def temporal(S,E,P,Q):
    # Standard totalized infinite-path semantics; raw cycles handled separately.
    T={s:E[s] or {s} for s in S}
    ef=set(Q); af=set(Q)
    while True:
        a=ef|{s for s in S if T[s]&ef}; b=af|{s for s in S if T[s]<=af}
        if a==ef and b==af:break
        ef,af=a,b
    # EG !Q greatest fixed point, then EF thereof; its complement is universal GF Q.
    eg=S-Q
    while True:
        a={s for s in eg if T[s]&eg}
        if a==eg:break
        eg=a
    bad=set(eg)
    while True:
        a=bad|{s for s in S if T[s]&bad}
        if a==bad:break
        bad=a
    return {s:(reach(S,T,s)<=P,reach(S,T,s)<=ef,s in af,s not in bad) for s in S}

def oracle_temporal(S,E,P,Q):
    # Independent finite transitive closure and cycle reachability, not CTL fixed points.
    T={s:E[s] or {s} for s in S}
    def plus(U):
        R={(s,t) for s in U for t in T[s] if t in U}
        for k in sorted(U):
            R|={(i,j) for i in U for j in U if (i,k) in R and (k,j) in R}
        return R
    R=plus(S); N=plus(S-Q)
    cycles={s for s in S-Q if (s,s) in N}
    return {s:(all(t in P for t in S if t==s or (s,t) in R),
               all(any(u==t or (t,u) in R for u in Q) for t in S if t==s or (s,t) in R),
               s in Q or not any(c==s or (s,c) in N for c in cycles),
               not any(c==s or (s,c) in R for c in cycles)) for s in S}

def adjacency(c):
    return {s:{t for a,r,i,t in c['arcs'] if a==s} for s in c['states']}

def raw_terminates(E,start):
    S=set(E); reached=reach(S,E,start)
    return not any(s in reach(S,E,t) for s in reached for t in E[s])

def main():
    stats=dict(projection_cases=0,closed_censuses=0,states_across_censuses=0,arcs_across_censuses=0,temporal_vectors=0,raw_terminating=0,raw_nonterminating=0,mutations=0,partial_cases=0,symmetry_classes=0)
    for s in product(range(5),repeat=2):
        for mask in range(4):
            for r,i in product(RULES,range(2)):
                check('S07',step(s,r,i,mask)==row_oracle(s,r,i,mask));stats['projection_cases']+=1
    for start in product(range(5),repeat=2):
        c=explore(start,('double',),0)
        check('S07',verify_closed(c,start,('double',),0));stats['closed_censuses']+=1
        S=set(c['states']);E=adjacency(c)
        stats['states_across_censuses']+=len(S);stats['arcs_across_censuses']+=len(c['arcs'])
        for P,Q in [( {s for s in S if sum(s)<=3},{s for s in S if s[1]==4}), (S,{s for s in S if max(s)==4}), (S,set()), (S,S)]:
            a=temporal(S,E,P,Q);b=oracle_temporal(S,E,P,Q)
            for s in S: check('S07',a[s]==b[s]);stats['temporal_vectors']+=1
        term=raw_terminates(E,start);check('S07',term==(0 not in start));stats['raw_terminating']+=term;stats['raw_nonterminating']+=not term
    # (0,1) is exact example: Q is y=4, P is all states. Raw self-loop at initial state is a concrete lasso.
    c=explore((0,1),('double',),0);S=set(c['states']);E=adjacency(c);Q={s for s in S if s[1]==4}
    verdict=temporal(S,E,S,Q)[(0,1)];check('S07',verdict==(True,True,False,False));check('S07',((0,1),'double',0,(0,1)) in c['arcs'])
    check('S07',((0,1),'double',1,(0,2)) in c['arcs'] and ((0,2),'double',1,(0,4)) in c['arcs'])
    for mutate in [lambda z:z['states'].remove((0,4)),lambda z:z['arcs'].pop(),lambda z:z['arcs'].append(z['arcs'][0]),lambda z:z['states'].append((4,4)),lambda z:z.__setitem__('start',(False,1)),lambda z:z.__setitem__('rules',RULES),lambda z:z.__setitem__('mask',True)]:
        d=deepcopy(c);mutate(d);check('S07',not verify_closed(d,(0,1),('double',),0));stats['mutations']+=1
    for start,depth,limit,reason in [((0,1),0,MAX_STATES,'depth'),((0,1),8,1,'states'),((16,4),8,MAX_STATES,'value_cap')]:
        z=explore(start,RULES,0,depth,limit);check('S07',any(g[-1]==reason for g in z['gaps']));check('S07',not verify_closed(z,start,RULES,0));stats['partial_cases']+=1
    # Verified partial witness: actual one-step unsafe result, but universal claims remain UNKNOWN absent decisive evidence.
    z=explore((1,2),RULES,0,depth=1);w=[(s,r,i,t) for s,r,i,t in z['arcs'] if s==(1,2) and sum(t)>3]
    check('S07',bool(z['gaps']) and bool(w))
    for s,r,i,t in w: check('S07',row_oracle(s,r,i,0)==('ADMITTED',t))
    # Exact state-swap quotient of double-only, with symmetric observations. Not graph-ID isomorphism.
    S=set(product(range(5),repeat=2));E={s:{t for status,t in outgoing(s,('double',),0,step).values() if status=='ADMITTED'} for s in S}
    q=lambda s:tuple(sorted(s)); A={q(s) for s in S}; F={a:{q(t) for s in S if q(s)==a for t in E[s]} for a in A};stats['symmetry_classes']=len(A)
    P={s for s in S if sum(s)<=3};Q={s for s in S if max(s)==4}
    for s in S:
        check('S07',{q(t) for t in E[s]}==F[q(s)])
        check('S07',(s in P)==(q(s) in {q(t) for t in P}) and (s in Q)==(q(s) in {q(t) for t in Q}))
    a=temporal(S,E,P,Q);b=temporal(A,F,{q(s) for s in P},{q(s) for s in Q})
    for s in S:check('S07',a[s]==b[q(s)])
    # Sum quotient loses outgoing lifting and identity-sensitive proposition; counterexample from existing rules.
    check('S07',sum((0,2))==sum((1,1)) and {sum(t) for t in E[(0,2)]}!={sum(t) for t in E[(1,1)]})
    check('S07',sum((0,4))==sum((2,2)) and ((0,4)[1]==4)!=((2,2)[1]==4))
    # S08 static source correspondence, no grammar obtained or native run. Fixed process-count bound not sufficient:
    # symbolic count of parallel message loops under repetition of the source's create-msg description, not a new executable rule.
    counts=[]
    for n in range(9):
        rows=[('p0','u','v','proc',1),('p1','v','u','proc',2)]+[(str(i),'u','u','msg',1) for i in range(n)]
        check('S08',len(rows)<=12 and {v for e in rows for v in e[1:3]}=={'u','v'} and len({e[0] for e in rows})==len(rows))
        counts.append(len(rows))
    check('S08',len(set(counts))==9) # edge count distinguishes these static graphs up to iso; no native rule executed
    print(json.dumps(dict(profile=PROFILE,status='PASS_SCOPED_NATIVE_BLOCKED',counts=COUNTS,total=sum(COUNTS.values()),stats=stats,candidate_examinations=WORK,example=dict(start=[0,1],AG_P=verdict[0],AG_EF_Q=verdict[1],AF_Q=verdict[2],universal_GF_Q=verdict[3]),limits=dict(depth=MAX_DEPTH,states=MAX_STATES,candidate_examinations=MAX_WORK,new_templates=0,cumulative_templates=4),notes=['Selected inc/double only, complete cases double-only; no full four-rule state-space claim.','Direct row oracle transcribed from P2 semantics, not exact P1/P2 script replay.','Raw transitions and deadlock totalization separated; no fairness assumed.','Native GROOVE archive unavailable; S08 count discriminator not protocol execution.']),indent=2))

if __name__=='__main__':main()
