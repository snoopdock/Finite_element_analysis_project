"""SG-R03 P2: finite research discriminators; requires unchanged P1 script.
Not production code. Run python SG_R03_P2_computations.py; outputs JSON.
"""
from itertools import product
from collections import Counter
from pathlib import Path
import json
from random import Random
from SG_R03_P1_discriminators import graph, allgraphs, witness, verify, leq, UP

def compile_csp(q,h):
    qt,qr,qm,qc=q; ht,hr,hm,hc=h
    if qc!=tuple(range(len(qt))) or hc!=tuple(range(len(ht))):
        raise ValueError('normalize coreference first')
    domains=[{j for j,t in enumerate(ht) if leq(t,typ) and (qm[i] is None or qm[i]==hm[j])} for i,typ in enumerate(qt)]
    tables=[]
    for p,args in qr:
        scope=tuple(dict.fromkeys(args)); rows={}
        for k,(s,bs) in enumerate(hr):
            if p not in UP[s] or len(args)!=len(bs):continue
            bind={}
            for i,j in zip(args,bs):
                if i in bind and bind[i]!=j:break
                bind[i]=j
            else:
                if all(j in domains[i] for i,j in bind.items()):rows.setdefault(tuple(bind[i] for i in scope),[]).append(k)
        tables.append((scope,rows))
    return domains,tables

def brute(q,h): # independent explicit node and occurrence enumeration
    qt,qr,qm,_=q;ht,hr,hm,_=h
    out=[]
    for a in product(range(len(ht)),repeat=len(qt)):
        if any(not all(any(t in UP[s] for s in ht[j]) for t in qt[i]) or (qm[i] is not None and qm[i]!=hm[j]) for i,j in enumerate(a)):continue
        choices=[[k for k,(s,b) in enumerate(hr) if p in UP[s] and tuple(a[i] for i in args)==b] for p,args in qr]
        out.extend((a,b) for b in product(*choices))
    return out

def gac(ds,tables):
    ds=[set(d) for d in ds]; rows=[(s,set(t)) for s,t in tables]
    while True:
        changed=False
        if any(not d for d in ds):return None
        for k,(s,t) in enumerate(rows):
            new={v for v in t if all(x in ds[i] for i,x in zip(s,v))}
            if not new:return None
            changed |= new!=t;rows[k]=(s,new)
            for j,i in enumerate(s):
                newd=ds[i]&{v[j] for v in new};changed |= newd!=ds[i];ds[i]=newd
        if any(not d for d in ds):return None
        if not changed:return ds,rows

def solve(ds,tables,budget=None):
    """All concept assignments; on interrupted search no negative conclusion."""
    out=[]; visits=0
    def rec(d,t):
        nonlocal visits
        if budget is not None and visits>=budget:return False
        visits+=1;res=gac(d,t)
        if res is None:return True
        d,t=res
        if all(len(x)==1 for x in d):out.append(tuple(next(iter(x)) for x in d));return True
        i=min((i for i,x in enumerate(d) if len(x)>1),key=lambda i:len(d[i]))
        for a in sorted(d[i]):
            dd=[x.copy() for x in d];dd[i]={a}
            if not rec(dd,t):return False
        return True
    complete=rec(ds,tables)
    return out,complete,visits

def lift(a,tables):
    return {(a,b) for b in product(*(rows[tuple(a[i] for i in s)] for s,rows in tables))}

def join_forest(scopes):
    """Max weight forest of the dual graph; verify running intersection explicitly."""
    ss=list(map(set,scopes));n=len(ss); parent=list(range(n));adj=[[] for _ in ss]
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    for w,i,j in sorted(((len(ss[i]&ss[j]),i,j) for i in range(n) for j in range(i) if ss[i]&ss[j]),reverse=True):
        a,b=root(i),root(j)
        if a!=b:parent[a]=b;adj[i].append(j);adj[j].append(i)
    for v in set().union(*ss):
        want={i for i,s in enumerate(ss) if v in s};todo=[next(iter(want))];seen=set(todo)
        while todo:
            for j in adj[todo.pop()]:
                if j in want and j not in seen:seen.add(j);todo.append(j)
        if seen!=want:return None
    return adj

def semijoin_solve(ds,tables):
    # Add unary tables for isolated variables and domains.
    t=[(s,set(rows)) for s,rows in tables]+[((i,),{(v,) for v in d}) for i,d in enumerate(ds)]
    adj=join_forest([s for s,_ in t])
    if adj is None:return 'OUT_OF_PROFILE',None
    if any(not r for _,r in t):return 'NO',None
    seen=set();order=[]
    def reduce(i,j):
        si,ri=t[i];sj,rj=t[j];shared=sorted(set(si)&set(sj));ii=[si.index(x) for x in shared];jj=[sj.index(x) for x in shared]
        keys={tuple(b[k] for k in jj) for b in rj};t[i]=(si,{a for a in ri if tuple(a[k] for k in ii) in keys})
    def traverse(i,p):
        seen.add(i);order.append((i,p))
        for j in adj[i]:
            if j!=p:traverse(j,i);reduce(i,j)
    for i in range(len(t)):
        if i not in seen:traverse(i,None)
    if any(not r for _,r in t):return 'NO',None
    a={}
    for i,p in order:
        s,rs=t[i];row=next((v for v in sorted(rs) if all(x not in a or a[x]==y for x,y in zip(s,v))),None)
        if row is None:raise AssertionError('join forest reconstruction')
        a.update(zip(s,row))
    return 'YES',tuple(a[i] for i in range(len(ds)))

def tree_count(ds,tables,occurrence=False):
    """Sum-product DP on validated join forest, not enumerating full solutions."""
    t=[(s,{v:len(ids) if occurrence else 1 for v,ids in rows.items()}) for s,rows in tables]+[((i,),{(v,):1 for v in d}) for i,d in enumerate(ds)]
    adj=join_forest([s for s,_ in t])
    if adj is None:return None
    seen=set()
    def message(i,p):
        seen.add(i);si,rows=t[i];weights=rows.copy()
        for j in adj[i]:
            if j==p:continue
            separator,counts=message(j,i);ix=[si.index(v) for v in separator]
            for row in weights:weights[row]*=counts.get(tuple(row[k] for k in ix),0)
        sep=sorted(set(si)&set(t[p][0])) if p is not None else [];ix=[si.index(v) for v in sep];counts=Counter()
        for row,w in weights.items():counts[tuple(row[k] for k in ix)]+=w
        return sep,counts
    total=1
    for i in range(len(t)):
        if i not in seen:total*=message(i,None)[1][()]
    return total

# Generic finite-label product construction for BGs, independent small profile.
# Graph = (concept labels, tuple of (relation label, ordered arguments)).
def hom(g,h,up):
    for a in product(range(len(h[0])),repeat=len(g[0])):
        if all(t in up[h[0][j]] for t,j in zip(g[0],a)) and all(any(p in up[s] and tuple(a[i] for i in args)==b for s,b in h[1]) for p,args in g[1]):return True
    return False

def generalized_product(g,h,up):
    def mins(a,b):
        u=up[a]&up[b];return sorted(t for t in u if not any(t!=v and t in up[v] for v in u))
    labels=[];fibers={};relations=[]
    for i,a in enumerate(g[0]):
        for j,b in enumerate(h[0]):
            fibers[i,j]=[]
            for t in mins(a,b):fibers[i,j].append(len(labels));labels.append(t)
    for r,args in g[1]:
        for s,bs in h[1]:
            if len(args)!=len(bs):continue
            for t in mins(r,s):
                for a in product(*(fibers[i,j] for i,j in zip(args,bs))):relations.append((t,a))
    return tuple(labels),tuple(relations)

def run():
    UP['zrel']={'zrel'}
    ck=Counter();stats=Counter()
    def check(k,b):
        if not b:raise AssertionError(k)
        ck[k]+=1
    gs=list(allgraphs())
    for q in gs:
        for h in gs:
            ds,t=compile_csp(q,h);expected=set(brute(q,h));a,complete,visits=solve(ds,t)
            actual=set().union(*(lift(x,t) for x in a));check('CSP_full_occurrence_lift',complete and actual==expected)
            check('CSP_concept_assignments',set(a)=={x for x,b in expected})
            check('P1_decision_regression',(witness(q,h) is not None)==bool(actual))
            if actual:stats['positive_pairs']+=1
            else:stats['negative_pairs']+=1
            status,b=semijoin_solve(ds,t)
            if status=='OUT_OF_PROFILE':stats['cyclic_pairs']+=1
            else:
                stats['acyclic_pairs']+=1;check('join_forest_decision',(status=='YES')==bool(expected))
                check('join_forest_concept_count',tree_count(ds,t)==len(a))
                check('join_forest_occurrence_count',tree_count(ds,t,True)==len(expected))
                if status=='YES':check('join_forest_witness',bool(lift(b,t)) and all(verify(q,h,w) for w in lift(b,t)))
    # Parallel relation occurrences: 2 query relations, 3 target witnesses -> 9 mappings but 1 concept assignment.
    q=graph(['A'],[('r',[0,0])]*2);h=graph(['A'],[('r',[0,0])]*3);ds,t=compile_csp(q,h);a,_,_=solve(ds,t)
    check('occurrence_multiplicity',len(a)==1 and len(lift(a[0],t))==9)
    check('weighted_count_duplicate_relations',tree_count(ds,t)==1 and tree_count(ds,t,True)==9)
    # Repeated argument must be respected before tuple projection.
    q=graph(['T'],[('r',[0,0])]);h=graph(['T']*2,[('r',[0,1])]);ds,t=compile_csp(q,h);check('repeated_argument',not solve(ds,t)[0])
    # Edge GAC alone is insufficient on a triangle, join forest must reject the shape.
    q=graph(['T']*3,[('r',[0,1]),('r',[1,2]),('r',[2,0])]);h=graph(['T']*2,[('r',[0,1]),('r',[1,0])]);ds,t=compile_csp(q,h)
    check('GAC_not_global',gac(ds,t) is not None and not solve(ds,t)[0]);check('cyclic_guard',semijoin_solve(ds,t)[0]=='OUT_OF_PROFILE');check('budget_unknown',solve(ds,t,1)[1] is False)
    # Shared 2-variable separator, disjoint supports despite identical individual domains.
    q=graph(['T']*2,[('r',[0,1]),('zrel',[0,1])]);h=graph(['T']*2,[('r',[0,0]),('r',[1,1]),('zrel',[0,1]),('zrel',[1,0])]);ds,t=compile_csp(q,h)
    check('multi_variable_separator',gac(ds,t) is not None and semijoin_solve(ds,t)[0]=='NO')
    # Repeated same pair has two minimal common upper labels; a source can use either independently.
    up={'a':{'a','u','v','T'},'b':{'b','u','v','T'},'u':{'u','T'},'v':{'v','T'},'T':{'T'},'r':{'r'}}
    g=(('a',),(('r',(0,0)),));h=(('b',),(('r',(0,0)),));p=generalized_product(g,h,up)
    check('non_lattice_product_shape',len(p[0])==2 and len(p[1])==4)
    check('product_projections',hom(p,g,up) and hom(p,h,up))
    probes=[]
    for n in (0,1,2):
        edges=list(product(range(n),repeat=2))
        for labs in product(('a','b','u','v','T'),repeat=n):
            for m in range(1<<len(edges)):probes.append((labs,tuple(('r',e) for j,e in enumerate(edges) if m>>j&1)))
    for k in probes:check('generalized_product_universal_property',hom(k,p,up)==(hom(k,g,up) and hom(k,h,up)))
    k=(('u','v'),(('r',(0,1)),));check('product_cross_fiber_tuple_required',hom(k,p,up) and hom(k,g,up) and hom(k,h,up))
    # Projected output cardinality versus assignment cardinality.
    q=graph(['T']*2,[('r',[0,1])]);h=graph(['T']*3,[('r',[0,1]),('r',[0,2])]);ds,t=compile_csp(q,h);a,_,_=solve(ds,t);check('projected_answers',len(a)==2 and len({x[0] for x in a})==1)
    # 300 reproducibly generated cases across three structural families.
    rng=Random(7302)
    for family, scopes in [('tree', [('r',(0,1)),('r',(1,2)),('r',(2,3))]),
                           ('cyclic',[('r',(0,1)),('r',(1,2)),('r',(2,0))]),
                           ('hypergraph_acyclic',[('give',(0,1,2)),('r',(1,2)),('give',(1,2,3))])]:
        n=max(max(s) for _,s in scopes)+1
        for i in range(100):
            q=graph([rng.choice(['T','T','A','B']) for _ in range(n)],scopes)
            hn=rng.choice([2,3,4]);rels=[]
            for k in range(rng.randrange(1,11)):
                p=rng.choice(['r','s','give']);arity=3 if p=='give' else 2
                rels.append((p,tuple(rng.randrange(hn) for _ in range(arity))))
            h=graph([rng.choice(['T','A','B']) for _ in range(hn)],rels)
            ds,t=compile_csp(q,h);a,complete,_=solve(ds,t);expected=set(brute(q,h));actual=set().union(*(lift(x,t) for x in a))
            check('generated_exact_'+family,complete and actual==expected)
            st,w=semijoin_solve(ds,t)
            if family=='cyclic':check('generated_cyclic_guard',st=='OUT_OF_PROFILE')
            else:
                check('generated_join_'+family,(st=='YES')==bool(expected) and st!='OUT_OF_PROFILE')
                check('generated_join_concept_count',tree_count(ds,t)==len(a))
                check('generated_join_occurrence_count',tree_count(ds,t,True)==len(expected))
                if st=='YES':check('generated_join_witness',bool(lift(w,t)) and lift(w,t)<=expected)
            stats['generated_'+family]+=1
            stats['generated_positive_'+family]+=bool(expected)
    # Theorem 8.1(2) literal counterexample: singleton fibers compatible,
    # but a specified mapping can reverse the label order or break an edge.
    q=graph(['A']);h=graph(['T']);check('compatible_partition_not_sufficient',not verify(q,h,((0,),())))
    q=graph(['T','T'],[('r',[0,1])]);h=graph(['T','T'],[('r',[1,0])]);check('compatible_partition_incidence_failure',not verify(q,h,((0,1),(0,))))
    # Literal c2h domain-loss for isolated variable; repair with unary domain table.
    q=graph(['T']);h=graph(['T','T']);ds,t=compile_csp(q,h)
    check('isolated_domain_loss',len(solve(ds,t)[0])==2 and len(solve([{0}],t)[0])==1)
    UP['dom']={'dom'};q=graph(['T'],[('dom',(0,))]);h=graph(['T','T'],[('dom',(0,))]);ds,t=compile_csp(q,h)
    check('isolated_domain_repair',solve(ds,t)[0]==[(0,)])
    # Chain of k independent relation witnesses with all binary tuples present twice.
    # 2^(k+1) concept assignments; each has 2^k relation assignments.
    scaling=[]
    for k in (1,2,4,8,16,32,64):
        q=graph(['T']*(k+1),[('r',(i,i+1)) for i in range(k)]);h=graph(['T','T'],[('r',a) for a in product(range(2),repeat=2) for _ in range(2)])
        ds,t=compile_csp(q,h);a=tree_count(ds,t);b=tree_count(ds,t,True)
        check('scaling_concept_count',a==2**(k+1));check('scaling_occurrence_count',b==2**(2*k+1));scaling.append({'relations':k,'concept_count':a,'occurrence_count':b})
    result={'scaling':scaling,'graphs':len(gs),'pairs':len(gs)**2,'counts':dict(stats),'assertions':dict(ck),'total':sum(ck.values()),'product_probes':len(probes),'limits':'finite normal BG profile from P1; synthetic targeted fixtures; no performance benchmark; exact search uses simple GAC, not literal textbook code; generalized product proof not an implemented general ontology service'}
    Path(__file__).with_name('SG_R03_P2_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
