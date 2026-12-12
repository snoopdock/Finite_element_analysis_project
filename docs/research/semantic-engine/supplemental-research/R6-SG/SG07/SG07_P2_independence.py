"""Fixed P1 inventory. Monic unguarded DPO, history-independent structural diamonds."""
from SG07_P1_discriminators import *
from itertools import combinations

def actions(g):
    out=[]
    for r in RULES:
        for n,e in maps(r.L,g,True):
            status,res=apply(r,g,n,e)
            if status=='OK':out.append((r,n,e,res))
    return out

def independent(a,b):
    _,n,e,(_,_,_,_,dv,de)=a
    _,p,q,(_,_,_,_,dw,df)=b
    return not (dv&set(p.values()) or de&set(q.values()) or dw&set(n.values()) or df&set(e.values()))

def iso_fixed(a,b,fixedv,fixede):
    if len(a.V)!=len(b.V) or len(a.E)!=len(b.E):return False
    for n in permutations(sorted(b.V-fixedv)):
        f=dict(zip(sorted(a.V-fixedv),n));f.update({v:v for v in fixedv})
        if any(a.rows()[i]!=b.rows()[i] for i in fixede):continue
        if Counter((f[s],f[t],l) for i,s,t,l in a.E if i not in fixede)==Counter((s,t,l) for i,s,t,l in b.E if i not in fixede):return True
    return False

def run2():
    c=Counter();stats=Counter(); overlap=set(); witnesses={}
    def ck(k,p):
        assert p,k;c[k]+=1
    hosts=[]
    for n,labels in [(2,'AB'),(3,'A')]:
        slots=list(product(range(n),range(n),labels))
        hosts.extend(graph(range(n),[(i,*row) for i,row in enumerate(slots) if bits>>i&1]) for bits in range(1<<len(slots)))
    hosts.extend([graph(range(3),[(0,0,1,'A'),(1,0,1,'A'),(2,2,0,'B')]),graph([0,1],[(0,0,1,'A'),(1,0,0,'B')]),graph([0,1],[(0,0,1,'A')])])
    for g in hosts:
        aa=actions(g)
        for a,b in combinations(aa,2):
            r,n,e,(_,h,_,_,dv,de)=a;s,p,q,(_,j,_,_,dw,df)=b
            ind=independent(a,b);stats['pairs']+=1
            st,x=apply(s,h,p,q);tt,y=apply(r,j,n,e)
            ck('F01 residual equivalence',ind==(st==tt=='OK'))
            if ind:
                stats['independent']+=1
                fv=g.V-dv-dw;fe=set(g.rows())-de-df
                ck('F02 fixed-context diamond',iso_fixed(x[1],y[1],fv,fe))
                ck('F03 survivor frame',fv<=x[1].V and all(x[1].rows()[i]==g.rows()[i] for i in fe))
                ck('F04 vertex cap',max(len(x[1].V),len(y[1].V))<=12)
                # Additive count law; semantic condition is not automatically invariant.
                ck('F05 edge delta',len(x[1].E)==len(h.E)+len(j.E)-len(g.E))
            else:
                stats['conflicting']+=1
                ck('F06 conflict witness',bool(dv&set(p.values()) or de&set(q.values()) or dw&set(n.values()) or df&set(e.values())))
                # Restrict to union of matched images, retaining every matched edge occurrence.
                u=graph(set(n.values())|set(p.values()),[row for row in g.E if row[0] in set(e.values())|set(q.values())])
                st1,z=apply(r,u,n,e);st2,w=apply(s,u,p,q)
                ck('F07 overlap applicability',st1==st2=='OK')
                # Ordered match images determine canonical overlap, including shared edge identity.
                vv=list(dict.fromkeys([n[0],n[1],p[0],p[1]])); ee=list(dict.fromkeys([e[0],q[0]]))
                key=(r.name,s.name,tuple(vv.index(v) for v in [n[0],n[1],p[0],p[1]]),ee.index(q[0]))
                overlap.add(key)
    # Direct independently enumerated jointly-surjective overlaps of two L copies.
    expected=set()
    for i,r in enumerate(RULES):
        for j,s in enumerate(RULES):
            if j<i:continue
            for nv in range(2,5):
                for p0,p1 in permutations(range(nv),2):
                    if set([0,1,p0,p1])!=set(range(nv)):continue
                    for same in [False,True]:
                        if same and (p0,p1)!=(0,1):continue
                        if i==j and same:continue # distinct occurrences only
                        u=graph(range(nv),[(0,0,1,'A')]+([] if same else [(1,p0,p1,'A')]))
                        n={0:0,1:1};p={0:p0,1:p1};e={0:0};q={0:0 if same else 1}
                        st,a=apply(r,u,n,e);tt,b=apply(s,u,p,q)
                        if st==tt=='OK' and not independent((r,n,e,a),(s,p,q,b)):
                            vv=list(dict.fromkeys([0,1,p0,p1]));expected.add((r.name,s.name,tuple(vv.index(v) for v in [0,1,p0,p1]),q[0]))
    ck('F08 complete conflict overlap types',overlap==expected)
    # Semantic independence counterexample: two parallel A occurrences; replace either preserves existence of A, both remove it.
    g=graph([0,1],[(0,0,1,'A'),(1,0,1,'A')]);r=RULES[0];n={0:0,1:1}
    a=(r,n,{0:0},apply(r,g,n,{0:0})[1]);b=(r,n,{0:1},apply(r,g,n,{0:1})[1]);h=a[3][1];j=b[3][1];k=apply(r,h,n,{0:1})[1][1]
    hasA=lambda g:any(l=='A' for _,_,_,l in g.E)
    ck('F09 semantic independence counterexample',independent(a,b) and hasA(g) and hasA(h) and hasA(j) and not hasA(k))
    # Exact weakest precondition for exists A: some surviving A or fresh A.
    for g in hosts:
        for r,n,e,(ctx,h,rn,re,dv,de) in actions(g):
            wp=any(l=='A' and i not in de for i,_,_,l in g.E) or any(l=='A' and i not in r.K.rows() for i,_,_,l in r.R.E)
            ck('F10 exact preservation condition',wp==hasA(h))
    # Same-edge replace vs subdivide conflict; and a genuine nonjoinable fork.
    g=graph([0,1],[(0,0,1,'A')]);aa=actions(g);a=aa[0];b=aa[-1];ck('F11 overlap conflict',not independent(a,b))
    a=next(x for x in aa if x[0].name=='replace'); b=next(x for x in aa if x[0].name=='delete_source')
    h,j=a[3][1],b[3][1]
    ck('F11 overlap conflict',not actions(h) and not actions(j) and len(h.V)!=len(j.V))
    # Sequential dependency: subdivide creates the A edge used by replace.
    a=next(x for x in aa if x[0].name=='subdivide'); h=a[3][1]
    b=next(x for x in actions(h) if x[0].name=='replace')
    ck('F11 overlap conflict',not set(b[2].values())<=set(g.rows()))
    # Extend same edge twice: distinct application events may share identical match; diamond survives.
    a=next(x for x in aa if x[0].name=='extend');r,n,e,res=a;h=apply(r,res[1],n,e)[1][1]
    ck('F12 repeated event',independent(a,a) and len(h.E)==3)
    return {'status':'PASS','profile':'SG07-P2-MONIC-DPO-v0','templates':[r.name for r in RULES],'hosts':len(hosts),'assertions':sum(c.values()),'families':dict(c),'pairs':dict(stats),'conflict_overlap_types':len(overlap),'overlaps':sorted(overlap)}
if __name__=='__main__':
    out=json.dumps(run2(),indent=2,sort_keys=True)+'\n';print(out,end='');
    if len(sys.argv)>1:open(sys.argv[1],'w').write(out)
