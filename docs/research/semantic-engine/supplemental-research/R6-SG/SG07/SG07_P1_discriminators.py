"""SG07 P1: finite edge-labelled directed multigraphs, monic DPO spans/matches.
Four executable templates only. No external graph library or repository mutation.
"""
from dataclasses import dataclass
from itertools import product, permutations
from collections import Counter
import json, sys

@dataclass(frozen=True)
class G:
    V: frozenset
    E: tuple  # (edge id, source, target, label)
    def __post_init__(self):
        if len({e[0] for e in self.E}) != len(self.E) or any(s not in self.V or t not in self.V or l not in ('A','B') for _,s,t,l in self.E):
            raise ValueError('invalid carrier')
    def rows(self): return {i:(s,t,l) for i,s,t,l in self.E}

def graph(v,e=()): return G(frozenset(v),tuple(sorted(e)))
def morph(a,b,n,e,mono=False):
    if set(n)!=set(a.V) or set(e)!=set(a.rows()) or not set(n.values())<=b.V or not set(e.values())<=set(b.rows()): return False
    if mono and (len(set(n.values()))!=len(n) or len(set(e.values()))!=len(e)): return False
    br=b.rows()
    return all(br[e[i]]==(n[s],n[t],l) for i,s,t,l in a.E)

def maps(a,b,mono=False):
    vs=sorted(a.V); es=sorted(a.rows()); bv=sorted(b.V); be=sorted(b.rows())
    vf=permutations(bv,len(vs)) if mono else product(bv,repeat=len(vs))
    for vals in vf:
        n=dict(zip(vs,vals)); choices=[[j for j,s1,t1,l1 in b.E if (s1,t1,l1)==(n[s],n[t],l)] for i,s,t,l in a.E]
        for ev in product(*choices):
            e=dict(zip(es,ev)) # rows sorted by id
            if not mono or len(set(ev))==len(ev): yield n,e

@dataclass(frozen=True)
class Rule:
    name: str; L:G; K:G; R:G
L=graph([0,1],[(0,0,1,'A')]); K=graph([0,1]);
RULES=(Rule('replace',L,K,graph([0,1],[(1,0,1,'B')])) ,
       Rule('delete_source',L,graph([1]),graph([1])),
       Rule('extend',L,L,graph([0,1],[(0,0,1,'A'),(1,0,1,'B')])),
       Rule('subdivide',L,K,graph([0,1,2],[(1,0,2,'A'),(2,2,1,'A')])))

def incl(a,b): return morph(a,b,{v:v for v in a.V},{i:i for i in a.rows()},True)

def apply(r,g,n,e):
    if not incl(r.K,r.L) or not incl(r.K,r.R) or not morph(r.L,g,n,e,True): return 'BAD_MATCH',None
    dv={n[v] for v in r.L.V-r.K.V}; de={e[i] for i in set(r.L.rows())-set(r.K.rows())}
    if any(i not in de and (s in dv or t in dv) for i,s,t,_ in g.E): return 'DANGLING',None
    c=graph(g.V-dv,[row for row in g.E if row[0] not in de]); rn={v:n[v] for v in r.K.V}; re={i:e[i] for i in r.K.rows()}
    # Fresh IDs relative to the entire pre-state, not only surviving objects.
    for v in sorted(r.R.V-r.K.V): rn[v]=max(g.V|set(rn.values())|{-1})+1
    for i in sorted(set(r.R.rows())-set(r.K.rows())): re[i]=max(set(g.rows())|set(re.values())|{-1})+1
    new=[(re[i],rn[s],rn[t],l) for i,s,t,l in r.R.E if i not in r.K.rows()]
    h=graph(c.V|set(rn.values()),list(c.E)+new)
    return 'OK',(c,h,rn,re,dv,de)

def glue(a,b,k,ka,kb):
    """Independent quotient by connected components of interface equality graph."""
    # Tag sorts and components; form equivalence via reachability, no apply/delta code.
    elems={(side,sort,x) for side,g in enumerate((a,b)) for sort,items in [('v',g.V),('e',g.rows())] for x in items}
    adj={x:set() for x in elems}
    for sort,ids,ma,mb in [('v',k.V,ka[0],kb[0]),('e',k.rows(),ka[1],kb[1])]:
        for x in ids:
            u=(0,sort,ma[x]);v=(1,sort,mb[x]);adj[u].add(v);adj[v].add(u)
    cls={}
    for x in sorted(elems):
        if x in cls: continue
        seen={x}; stack=[x]
        while stack:
            for y in adj[stack.pop()]-seen: seen.add(y);stack.append(y)
        for y in seen: cls[y]=x
    rows={}; verts={cls[x] for x in elems if x[1]=='v'}
    for side,g in enumerate((a,b)):
        for i,s,t,l in g.E:
            key=cls[side,'e',i]; val=(cls[side,'v',s],cls[side,'v',t],l)
            if key in rows and rows[key]!=val: raise AssertionError('not well defined')
            rows[key]=val
    return verts,rows,cls

def square(a,b,k,ka,kb,h,ha,hb):
    # Verify both morphisms and an exact quotient-to-target bijection, not just commutativity.
    if not morph(a,h,*ha) or not morph(b,h,*hb): return False
    vs,es,cl=glue(a,b,k,ka,kb); im={}
    for side,m in enumerate((ha,hb)):
        for sort,d in zip(('v','e'),m):
            for x,y in d.items():
                c=cl[side,sort,x]
                if c in im and im[c]!=y: return False
                im[c]=y
    return set(im)==vs|set(es) and set(im[x] for x in vs)==h.V and len({im[x] for x in vs})==len(vs) and set(im[x] for x in es)==set(h.rows()) and len({im[x] for x in es})==len(es)

def identity(g): return ({v:v for v in g.V},{i:i for i in g.rows()})
def restrict(k,n,e): return ({v:n[v] for v in k.V},{i:e[i] for i in k.rows()})
def run():
    checks=Counter(); outcomes=Counter(); hosts=[]
    def ck(f,p):
        if not p: raise AssertionError(f)
        checks[f]+=1
    for n,labels in [(2,'AB'),(3,'A')]:
        slots=list(product(range(n),range(n),labels))
        for bits in range(1<<len(slots)):
            hosts.append(graph(range(n),[(i,*row) for i,row in enumerate(slots) if bits>>i&1]))
    # Parallel edge, loop, isolated vertex and boundary edge fixtures.
    hosts.extend([graph(range(3),[(0,0,1,'A'),(1,0,1,'A'),(2,2,0,'B')]),graph([0,1],[(0,0,1,'A'),(1,0,0,'B')]),graph([0,1],[(0,0,1,'A')])])
    for g in hosts:
        for r in RULES:
            actual=list(maps(r.L,g,True)); expected=[({0:s,1:t},{0:i}) for i,s,t,l in g.E if s!=t and l=='A']
            ck('F01 match coverage',sorted((tuple(n.items()),tuple(e.items())) for n,e in actual)==sorted((tuple(n.items()),tuple(e.items())) for n,e in expected))
            for n,e in actual:
                ck('F02 exact morphism',morph(r.L,g,n,e,True)); status,res=apply(r,g,n,e); outcomes[r.name+':'+status]+=1
                # Independent applicability: for delete source its incident edge ID set must be exactly the matched edge.
                expected_ok=r.name!='delete_source' or {i for i,s,t,l in g.E if n[0] in (s,t)}=={e[0]}
                ck('F03 dangling admission',(status=='OK')==expected_ok)
                if res is None: continue
                c,h,rn,re,dv,de=res; ck('F04 left pushout',square(r.L,c,r.K,identity(r.K),restrict(r.K,n,e),g,(n,e),identity(c)))
                ck('F05 right pushout',square(r.R,c,r.K,identity(r.K),restrict(r.K,n,e),h,(rn,re),identity(c)))
                ck('F06 preserved frame',c.V<=h.V and all(h.rows()[i]==row for i,row in c.rows().items()))
                ck('F07 exact change',set(g.rows())-set(h.rows())==de and g.V-h.V==dv and len(h.V)==len(g.V)-len(dv)+len(r.R.V-r.K.V) and len(h.E)==len(g.E)-len(de)+len(r.R.E)-len(r.K.E))
                ck('F08 freshness',not ((h.V-c.V)&g.V) and not ((set(h.rows())-set(c.rows()))&set(g.rows())))
                ck('F09 vertex cap',len(h.V)<=12)
    # Noninjective match is structurally valid but not admitted in this profile.
    lo=graph([0],[(0,0,0,'A')]); ck('F10 malformed/refused',morph(L,lo,{0:0,1:0},{0:0}) and apply(RULES[0],lo,{0:0,1:0},{0:0})[0]=='BAD_MATCH')
    for bad in [({0:0,1:1},{0:99}),({0:1,1:0},{0:0}),({0:0},{0:0})]: ck('F10 malformed/refused',apply(RULES[0],hosts[-1],*bad)[0]=='BAD_MATCH')
    # Pushout universal factorization tests with nonmonic interface maps (gluing, not rewrite templates).
    # I has two isolated nodes; a glues both to one vertex; b has one labelled edge between distinct vertices.
    i=graph([0,1]); a=graph([0]); b=graph([0,1],[(0,0,1,'A')]); ka=({0:0,1:0},{}); kb=identity(i)
    h=graph([0],[(0,0,0,'A')]); ha=({0:0},{}); hb=({0:0,1:0},{0:0})
    ck('F11 universal gluing',square(a,b,i,ka,kb,h,ha,hb))
    for target in hosts[:256]:
        for pa in maps(a,target):
            for pb in maps(b,target):
                if any(pa[0][ka[0][x]]!=pb[0][kb[0][x]] for x in i.V): continue
                factors=[(nv,ev) for nv,ev in maps(h,target) if all(nv[y]==pa[0][x] for x,y in ha[0].items()) and all(nv[y]==pb[0][x] for x,y in hb[0].items()) and all(ev[y]==pb[1][x] for x,y in hb[1].items())]
                ck('F11 universal gluing',len(factors)==1)
    # Semantic gate and multigraph multiplicity: four templates, no additional rule execution.
    base=hosts[-1]; n={0:0,1:1};e={0:0};c,h,*_=apply(RULES[0],base,n,e)[1]
    ck('F12 semantic distinction',len(base.E)==len(h.E) and any(l=='A' for *_,l in base.E) and not any(l=='A' for *_,l in h.E))
    # extend repeats: fixed 2 vertices, growing distinct B edges; cap steps, not proof by enumeration.
    g=base
    for step in range(8):
        status,res=apply(RULES[2],g,n,e);g=res[1];ck('F12 semantic distinction',len(g.V)==2 and len(g.E)==step+2)
    # Commuting but non-pushout: gratuitous vertex cannot be justified by quotient.
    ck('F12 semantic distinction',not square(a,b,i,ka,kb,graph([0,1],[(0,0,0,'A')]),ha,hb))
    return {'status':'PASS','profile':'SG07-P1-MONIC-DPO-v0','templates':[r.name for r in RULES], 'hosts':len(hosts),'assertions':sum(checks.values()),'families':dict(checks),'outcomes':dict(outcomes),'extension_steps':8}
if __name__=='__main__':
    r=run(); out=json.dumps(r,indent=2,sort_keys=True)+'\n';print(out,end='');
    if len(sys.argv)>1: open(sys.argv[1],'w').write(out)
