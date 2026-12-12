"""SG04 Pass 1: scoped-segment Beta-inspired reference, not a native calculus.
Python 3 standard library. Run with optional output JSON path.
12 fixture families; finite nonempty domains 1..4; unary/binary predicates.
"""
from dataclasses import dataclass
from itertools import product
from collections import Counter
import json, sys, platform

@dataclass(frozen=True)
class Graph:
    areas: tuple = (("r", None),)       # (id,parent); r = sheet
    segments: tuple = ()               # (id,area), local strand occurrence
    spots: tuple = ()                  # (id,area,predicate,ordered local segment ids)
    joins: tuple = ()                  # (id,area,segment1,segment2), local equality
    crossings: tuple = ()              # (id,inner area,parent segment,inner segment)

SIG = {"P":1, "Q":1, "R":2}

def check_graph(g):
    if not isinstance(g,Graph): raise ValueError("graph type")
    ids=[row[0] for rows in (g.areas,g.segments,g.spots,g.joins,g.crossings) for row in rows]
    if len(set(ids))!=len(ids) or any(not isinstance(i,str) or not i for i in ids): raise ValueError("ID")
    a=dict(g.areas); s=dict(g.segments)
    if a.get("r", "missing") is not None: raise ValueError("root")
    for i,p in g.areas:
        if i=="r": continue
        seen={i}; cur=p
        while cur!="r":
            if cur not in a or cur in seen: raise ValueError("containment")
            seen.add(cur); cur=a[cur]
        if len(seen)>3: raise ValueError("depth")
    if any(v not in a for v in s.values()): raise ValueError("segment area")
    for _,p,k,args in g.spots:
        if p not in a or k not in SIG or len(args)!=SIG[k] or any(s.get(x)!=p for x in args): raise ValueError("spot/role/locality")
    for _,p,x,y in g.joins:
        if p not in a or s.get(x)!=p or s.get(y)!=p: raise ValueError("join locality")
    for _,p,x,y in g.crossings:
        if p not in a or p=="r" or s.get(x)!=a[p] or s.get(y)!=p: raise ValueError("crossing locality")
    if len(g.segments)>8 or len(g.areas)>8 or len(g.spots)>8 or len(g.joins)+len(g.crossings)>10: raise ValueError("fixture bound")
    return True

def evaluate(g,n,model):
    check_graph(g)
    if not 1<=n<=4: raise ValueError("domain")
    def area(p,env):
        local=[i for i,a in g.segments if a==p]
        for vals in product(range(n),repeat=len(local)):
            h=env|dict(zip(local,vals))
            if any(h[x]!=h[y] for _,a,x,y in g.joins+g.crossings if a==p): continue
            if any(tuple(h[x] for x in args) not in model[k] for _,a,k,args in g.spots if a==p): continue
            if any(area(c,h) for c,parent in g.areas if parent==p): continue
            return True
        return False
    return area("r",{})

# Separately coded FOL translation: area -> existential block + conjunction + negated child.
# Formula atoms are tuples; translator deliberately does not call the graph evaluator.
def translate(g):
    check_graph(g)
    def rec(p):
        terms=[]
        for _,a,k,args in g.spots:
            if a==p: terms.append(("atom",k,args))
        for rows in (g.joins,g.crossings):
            for _,a,x,y in rows:
                if a==p: terms.append(("eq",x,y))
        for i,parent in g.areas:
            if parent==p: terms.append(("not",rec(i)))
        f=("and",tuple(terms))
        for i,a in reversed(g.segments):
            if a==p: f=("exists",i,f)
        return f
    return rec("r")

def fol(f,n,m,e=None):
    e={} if e is None else e
    t=f[0]
    if t=="atom":return tuple(e[x] for x in f[2]) in m[f[1]]
    if t=="eq":return e[f[1]]==e[f[2]]
    if t=="and":return all(fol(z,n,m,e) for z in f[1])
    if t=="not":return not fol(f[1],n,m,e)
    if t=="exists":return any(fol(f[2],n,m,e|{f[1]:x}) for x in range(n))
    raise ValueError(t)

def powers(xs):
    xs=tuple(xs)
    for mask in range(1<<len(xs)):
        yield frozenset(x for i,x in enumerate(xs) if mask>>i&1)

def unary_models():
    for n in range(1,5):
        for p,q in product(powers(range(n)),repeat=2): yield n,p,q,frozenset()

def binary_models():
    for n in range(1,5):
        pairs=tuple(product(range(n),repeat=2))
        if n<4: rs=powers(pairs)
        else: rs=map(frozenset,[(),pairs,[(x,x) for x in range(n)],[(x,(x+1)%n) for x in range(n)],[(0,x) for x in range(n)],[(x,0) for x in range(n)],[(0,1)],[(1,0)]])
        for r in rs:yield n,frozenset({0}),frozenset({n-1}),r

def mixed_models():
    for n in range(1,3):
        for p,q,r in product(powers(range(n)),powers(range(n)),powers(product(range(n),repeat=2))):yield n,p,q,r
    for n in (3,4):
        ds=range(n); sets=[frozenset(),frozenset(ds),frozenset({0}),frozenset({n-1})]
        rs=[frozenset(),frozenset(product(ds,repeat=2)),frozenset((i,i) for i in ds),frozenset((i,(i+1)%n) for i in ds)]
        for p,q,r in product(sets,sets,rs):yield n,p,q,r

# Helpers preserve explicit area/segment/spot/connector occurrences.
A=(("r",None),("a","r")); B=A+(("b","a"),)
def G(s=(),spots=(),joins=(),cross=(),areas=(("r",None),)):
    return Graph(tuple(areas),tuple(s),tuple((f"p{i}",a,k,tuple(args)) for i,(a,k,args) in enumerate(spots)),tuple((f"j{i}",a,x,y) for i,(a,x,y) in enumerate(joins)),tuple((f"c{i}",a,x,y) for i,(a,x,y) in enumerate(cross)))
def graft(g,p,prefix):
    """Rename all occurrences; put root content at p. Used only in F12."""
    def a(x):return p if x=="r" else prefix+x
    def v(x):return prefix+x
    return Graph(tuple((a(i),a(par)) for i,par in g.areas if i!="r"),tuple((v(i),a(ar)) for i,ar in g.segments),tuple((v(i),a(ar),k,tuple(v(x) for x in args)) for i,ar,k,args in g.spots),tuple((v(i),a(ar),v(x),v(y)) for i,ar,x,y in g.joins),tuple((v(i),a(ar),v(x),v(y)) for i,ar,x,y in g.crossings))
def combine(areas,*gs):
    return Graph(tuple(areas)+sum((g.areas for g in gs),()),sum((g.segments for g in gs),()),sum((g.spots for g in gs),()),sum((g.joins for g in gs),()),sum((g.crossings for g in gs),()))

# Independent direct expected-value oracle uses sets of individuals and ordered pairs,
# not the recursive translation or graph interpreter.
counts=Counter(); checks=Counter(); witnesses={}
def test(family,name,g,case,expected):
    n,p,q,r=case; m={"P":frozenset((x,) for x in p),"Q":frozenset((x,) for x in q),"R":r}
    expected=bool(expected)
    actual=evaluate(g,n,m); translated=fol(translate(g),n,m)
    assert actual==expected,(family,name,case,actual,expected)
    checks[family]+=1
    assert translated==expected,(family,name,case,translated,expected)
    checks[family]+=1; counts[family]+=1
    return actual

def relation(fam,key,cond,case=None):
    assert cond,(fam,key,case);checks[fam]+=1

def witness(key,case):
    if key not in witnesses:
        n,p,q,r=case;witnesses[key]={"n":n,"P":sorted(p),"Q":sorted(q),"R":sorted(r)}

def reject(fam,g):
    try: check_graph(g)
    except ValueError:checks[fam]+=1;return
    raise AssertionError((fam,"invalid graph admitted",g))

# F01 separate and shared existential witnesses.
sep=G([("x","r"),("y","r")],[("r","P",["x"]),("r","Q",["y"])])
shared=G([("x","r")],[("r","P",["x"]),("r","Q",["x"])])
for case in unary_models():
    n,p,q,r=case
    s=test("F01","separate",sep,case,p and q); j=test("F01","shared",shared,case,p&q)
    relation("F01","shared implies separate",not j or s)
    if s and not j:witness("F01_separate_not_shared",case)

# F02 ordered argument slots; same atom inventory does not determine direction.
fwd=G([("x","r"),("y","r")],[("r","P",["x"]),("r","Q",["y"]),("r","R",["x","y"])])
rev=G(fwd.segments,[("r","P",["x"]),("r","Q",["y"]),("r","R",["y","x"])])
for case in mixed_models():
    n,p,q,r=case
    a=test("F02","forward",fwd,case,any((x,y) in r for x in p for y in q))
    b=test("F02","reversed",rev,case,any((y,x) in r for x in p for y in q))
    if a!=b:witness("F02_order_matters",case)

# F03 repeated hooks vs independent vs explicitly different subjects.
any_r=G([("x","r"),("y","r")],[("r","R",["x","y"])])
loop=G([("x","r")],[("r","R",["x","x"])])
neq_r=G([("x","r"),("y","r"),("u","a"),("v","a")],[("r","R",["x","y"])],[("a","u","v")],[("a","x","u"),("a","y","v")],A)
for case in binary_models():
    n,p,q,r=case
    a=test("F03","any",any_r,case,r);b=test("F03","loop",loop,case,any(x==y for x,y in r));c=test("F03","distinct",neq_r,case,any(x!=y for x,y in r))
    relation("F03","partition",a==(b or c))
    if a and not c:witness("F03_distinct_ids_not_inequality",case)

# F04 negate existential vs existential with negative predicate; crossing into cut.
none_p=G([("x","a")],[("a","P",["x"])],areas=A)
some_not_p=G([("x","r"),("u","a")],[("a","P",["u"])],cross=[("a","x","u")],areas=A)
dot=G([("x","r")]); blank=G()
for n in range(1,5):
    for p in powers(range(n)):
        case=(n,p,frozenset(),frozenset())
        a=test("F04","none",none_p,case,not p);b=test("F04","some not",some_not_p,case,len(p)<n)
        test("F04","dot",dot,case,True);test("F04","blank",blank,case,True)
        relation("F04","none entails some not in nonempty domain",not a or b)
        if b and not a:witness("F04_negation_scope",case)

# F05 Peirce Fig7: all P are Q, not existential import; shared binding across nested cuts.
all_p_q=G([("x","a"),("u","b")],[("a","P",["x"]),("b","Q",["u"])],cross=[("b","x","u")],areas=B)
for case in unary_models():
    n,p,q,r=case
    a=test("F05","universal conditional",all_p_q,case,p<=q)
    if a and not p:witness("F05_vacuity",case)

# F06 mixed quantifier order. R(x,y), first coordinate always x.
forall_exists=G([("x","a"),("u","b"),("y","b")],[("b","R",["u","y"])],cross=[("b","x","u")],areas=B)
exists_forall=G([("y","r"),("v","a"),("x","a"),("u","b"),("w","b")],[("b","R",["u","w"])],cross=[("a","y","v"),("b","x","u"),("b","v","w")],areas=B)
for case in binary_models():
    n,p,q,r=case
    a=test("F06","forall exists",forall_exists,case,all(any((x,y) in r for y in range(n)) for x in range(n)))
    b=test("F06","exists forall",exists_forall,case,any(all((x,y) in r for x in range(n)) for y in range(n)))
    relation("F06","uniform implies dependent",not b or a)
    if a and not b:witness("F06_dependent_not_uniform",case)

# F07 equality in negative area is not global union; local join vs scoped disequality.
join=G(sep.segments,[("r","P",["x"]),("r","Q",["y"])],joins=[("r","x","y")])
neq=G(neq_r.segments,[("r","P",["x"]),("r","Q",["y"])],[("a","u","v")],[("a","x","u"),("a","y","v")],A)
for case in unary_models():
    n,p,q,r=case
    a=test("F07","positive equality",join,case,p&q)
    b=test("F07","negative equality",neq,case,any(x!=y for x in p for y in q))
    c=test("F07","separate",sep,case,p and q)
    relation("F07","separate iff equal or different witnesses",c==(a or b))
    if b and not a:witness("F07_global_union_invalid",case)

# F08 sibling scopes: separate denial vs shared outer witness. Cross-sibling wiring refused.
sib=(("r",None),("a","r"),("b","r"))
no_both=G([("x","a"),("y","b")],[("a","P",["x"]),("b","Q",["y"])],areas=sib)
shared_no=G([("z","r"),("x","a"),("y","b")],[("a","P",["x"]),("b","Q",["y"])],cross=[("a","z","x"),("b","z","y")],areas=sib)
for case in unary_models():
    n,p,q,r=case
    a=test("F08","two denied existentials",no_both,case,not(p or q));b=test("F08","one witness both negations",shared_no,case,len(p|q)<n)
    relation("F08","none implies shared negative",not a or b)
    if b and not a:witness("F08_scope_flattening",case)
reject("F08",G([("x","a"),("y","b")],cross=[("b","x","y")],areas=sib))
reject("F08",G([("x","a"),("y","b")],joins=[("b","x","y")],areas=sib))

# F09 double-cut with only pass-through equality, vs added condition between cuts.
through=G([("x","r"),("u","a"),("v","b")],[("r","P",["x"]),("b","Q",["v"])],cross=[("a","x","u"),("b","u","v")],areas=B)
with_condition=G(through.segments,[("r","P",["x"]),("a","P",["u"]),("b","Q",["v"])],cross=[("a","x","u"),("b","u","v")],areas=B)
changed=G(through.segments,[("r","P",["x"]),("a","Q",["u"]),("b","Q",["v"])],cross=[("a","x","u"),("b","u","v")],areas=B)
for case in unary_models():
    n,p,q,r=case
    a=test("F09","pass through",through,case,p&q);b=test("F09","collapse",shared,case,p&q)
    c=test("F09","extra intervening P",with_condition,case,p&q)
    d=test("F09","extra intervening Q",changed,case,p)
    relation("F09","pass-through double-cut equality",a==b)
    if d!=a:witness("F09_intervening_content_blocks_collapse",case)
# with_condition equivalent on this context but syntactically not empty; semantic equivalence not rule admission.

# F10 local joining / severing has polarity-sensitive direction. No rewrite checker claim.
neg_sep=combine(A,graft(sep,"a","s"));neg_join=combine(A,graft(join,"a","j"))
for case in unary_models():
    n,p,q,r=case
    a=test("F10","even join",join,case,p&q);b=test("F10","even sever",sep,case,p and q)
    c=test("F10","odd separated",neg_sep,case,not(p and q));d=test("F10","odd joined",neg_join,case,not(p&q))
    relation("F10","even sever",not a or b);relation("F10","odd join",not c or d)
    if b and not a:witness("F10_reverse_even_unsound",case)
    if d and not c:witness("F10_reverse_odd_unsound",case)

# F11 variable capture and occurrence-ID alpha-renaming.
cap=G([("x","r"),("u","a"),("y","a")],[("r","P",["x"]),("a","R",["u","y"])],cross=[("a","x","u")],areas=A)
rename=combine((("r",None),),graft(cap,"r","fresh_"))
# Deliberately wrong captured formula after removing boundary equality: forall x not R(x,x).
captured=("exists","x",("and",(("atom","P",("x",)),("not",("exists","x",("atom","R",("x","x")))))))
for case in mixed_models():
    n,p,q,r=case
    expected=any(all((x,y) not in r for y in range(n)) for x in p)
    a=test("F11","correct binding",cap,case,expected); b=test("F11","renamed",rename,case,expected)
    relation("F11","fresh rename",a==b)
    m={"P":frozenset((x,) for x in p),"Q":frozenset((x,) for x in q),"R":r}
    if fol(captured,n,m)!=a:witness("F11_capture_countermodel",case)
# Malformed structure: duplicate IDs, orphan/cycle, wrong arity, foreign area reference, skipped cut, dangling link.
for g in [Graph((("r",None),("a","a"))),Graph((("r",None),("a","missing"))),Graph((("r",None),("a",None))),Graph(segments=(("x","r"),("x","r"))),G([("x","r")],[("r","R",["x"])]),G([("x","r")],[("a","P",["x"])],areas=A),G([("x","r"),("z","b")],cross=[("b","x","z")],areas=B),G([("x","a")],cross=[("a","missing","x")],areas=A),G([("x","r")],[("r","P",["missing"])]),Graph(spots=(("p","r","X",()),))]:reject("F11",g)

# F12 Peirce pp.518–521 four propositions, stripped of modal readings.
# U = forall x(P(x) -> exists y(Q(y) and R(x,y)))
U=G([("x","a"),("u","b"),("y","b")],[("a","P",["x"]),("b","Q",["y"]),("b","R",["u","y"])],cross=[("b","x","u")],areas=B)
# V = exists y(Q(y) and forall x(P(x) -> R(x,y)))
V=G([("y","r"),("v","a"),("x","a"),("u","b"),("w","b")],[("r","Q",["y"]),("a","P",["x"]),("b","R",["u","w"])],cross=[("a","y","v"),("b","x","u"),("b","v","w")],areas=B)
Qexist=G([("z","r")],[("r","Q",["z"])])
Pexist=G([("z","r")],[("r","P",["z"])])
W=combine((("r",None),),graft(U,"r","u_"),graft(Qexist,"r","q_"))
# Z = not(exists P and not V); depth 4 in raw syntax would exceed chosen cap 3.
# Equivalent direct encoding forall x(P(x) -> exists y(Q(y) and forall z(P(z)->R(z,y))));
# instead use short circuit explicit conditional of two evaluated graphs, not claimed native graph.
for case in mixed_models():
    n,p,q,r=case
    u=all(any((x,y) in r for y in q) for x in p)
    v=any(all((x,y) in r for x in p) for y in q)
    a=test("F12","proposition 1",U,case,u);b=test("F12","proposition 2",V,case,v);c=test("F12","proposition 3",W,case,u and bool(q))
    pe=test("F12","antecedent of proposition 4",Pexist,case,p)
    z=(not pe) or b;expected=(not p) or v
    relation("F12","prop4 material composition",z==expected)
    relation("F12","implication lattice",(not b or (c and z)) and (not c or a) and (not z or a))
    if c and not z:witness("F12_prop3_not_prop4",case)
    if z and not c:witness("F12_prop4_not_prop3",case)

required=["F01_separate_not_shared","F02_order_matters","F03_distinct_ids_not_inequality","F04_negation_scope","F05_vacuity","F06_dependent_not_uniform","F07_global_union_invalid","F08_scope_flattening","F09_intervening_content_blocks_collapse","F10_reverse_even_unsound","F10_reverse_odd_unsound","F11_capture_countermodel","F12_prop3_not_prop4","F12_prop4_not_prop3"]
assert set(required)==set(witnesses)
assert len(checks)==12
result={"profile":"SG04-BETA-SCOPED-SEGMENTS-P1-v0","runtime":platform.python_version(),"families":len(checks),"model_graph_cases":dict(sorted(counts.items())),"checks":dict(sorted(checks.items())),"total_model_graph_cases":sum(counts.values()),"total_assertions":sum(checks.values())+2,"cross_family_assertions":2,"witnesses":witnesses,"status":"PASS","limits":{"domain_sizes":[1,2,3,4],"max_depth":3,"max_segments":8,"max_spots":8,"max_areas":8,"max_connectors":10,"signature":SIG,"F12_prop4":"Boolean composition only; no native graph constructed"}}
s=json.dumps(result,indent=2,sort_keys=True)+"\n"
if len(sys.argv)>1:
    with open(sys.argv[1],"w",encoding="utf8",newline="\n") as f:f.write(s)
print(s,end="")
