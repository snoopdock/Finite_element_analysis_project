"""SG03 P3 research prototype: two semantic certificate routes + native CNF proof.
No claim to reproduce Caterina et al. or implement a production proof kernel.
Input Alpha area: tuple of atoms (strings) and cuts (nested tuples).
CNF uses tuples of clauses of (atom, positive) literals. No auxiliary atoms.
"""
from itertools import product
from collections import Counter
from dataclasses import dataclass
import json, random
from pathlib import Path
import SG03_P2_replay as p2

class Limit(Exception): pass
@dataclass(frozen=True)
class Bounds:
    atoms:int=12
    size:int=512
    depth:int=32
    clauses:int=4096
    literals:int=65536
    steps:int=20000
    branches:int=8191

B=Bounds()
def inspect(g,b):
    n=0; atoms=set(); stack=[(g,0)]
    while stack:
        a,d=stack.pop()
        if type(a) is not tuple: raise ValueError('area')
        if d>b.depth: raise Limit('depth')
        for x in a:
            n+=1
            if n>b.size: raise Limit('size')
            if type(x) is str and x: atoms.add(x)
            elif type(x) is tuple: stack.append((x,d+1))
            else: raise ValueError('occurrence')
    if len(atoms)>b.atoms: raise Limit('atoms')
    return sorted(atoms)

def to_cnf(g,b=B):
    # True = (), false = ((),). Preserve multiplicity; deliberately no simplification.
    def checked(c):
        if len(c)>b.clauses or sum(map(len,c))>b.literals: raise Limit('cnf size')
        return c
    def meet(a,c):
        if len(a)+len(c)>b.clauses: raise Limit('cnf clauses')
        return checked(a+c)
    def join(a,c):
        if len(a)*len(c)>b.clauses or sum(map(len,a))*len(c)+sum(map(len,c))*len(a)>b.literals: raise Limit('cnf product')
        return tuple(x+y for x in a for y in c)
    def area(a,positive):
        out=() if positive else ((),)
        for x in a:
            z=(((x,positive),),) if isinstance(x,str) else area(x,not positive)
            out=(meet if positive else join)(out,z)
        return out
    inspect(g,b); return area(g,True)

def cnf_alpha(c):
    return tuple(tuple((a,) if sign else a for a,sign in cl) for cl in c)

def complementary(cl):
    return next((a for a,s in cl if s and (a,False) in cl),None)

def native(c,b=B):
    """Produce explicit P2 occurrence edits for tautological CNF, or reject.
    Fresh IDs are global to this generated trace. Only 3 rule families needed.
    """
    if any(complementary(cl) is None for cl in c): return None
    if sum(1+len(cl) for cl in c)>b.steps: raise Limit('native steps')
    g={}; steps=[]; seq=0
    def fresh():
        nonlocal seq
        seq+=1; return 'n'+str(seq)
    def rows(): return tuple(sorted((i,*v) for i,v in g.items()))
    def add(rule,w,edit):
        before=rows(); edit(); steps.append((before,rows(),rule,w))
    for cl in c:
        p=complementary(cl); o,n=fresh(),fresh()
        add('wrap',dict(p='root',o=o,n=n,group=[]),lambda:g.update({o:('root','c',None),n:(o,'c',None)}))
        a=fresh(); add('insert',dict(p=o,i=a),lambda:g.update({a:(o,'a',p)}))
        cp=fresh(); add('iterate',dict(s=a,p=n,i=cp),lambda:g.update({cp:(n,'a',p)}))
        rest=list(cl); rest.remove((p,True)); rest.remove((p,False))
        for lab,sign in rest:
            i=fresh()
            new={i:(o,'a',lab)} if not sign else {i:(o,'c',None),fresh():(i,'a',lab)}
            add('insert',dict(p=o,i=i),lambda:g.update(new))
    return rows(),steps

# Independent semantic oracle. Does not use P2 graph parser or CNF generator.
def direct(g,v): return not any((not v[x]) if isinstance(x,str) else direct(x,v) for x in g)
def all_vals(atoms):
    for vals in product((False,True),repeat=len(atoms)): yield dict(zip(atoms,vals))
def cnf_value(c,v): return all(any(v[a]==s for a,s in cl) for cl in c)

def decode(rows):
    """Independent containment validation and decode. No P2 functions."""
    lookup={}; children={'root':[]}
    for i,par,k,lab in rows:
        if not isinstance(i,str) or not i or i=='root' or i in lookup or k not in ('a','c') or (k=='a' and (not isinstance(lab,str) or not lab)) or (k=='c' and lab is not None): raise ValueError('row')
        lookup[i]=(par,k,lab)
        if k=='c': children[i]=[]
    for i,(par,k,lab) in lookup.items():
        if par not in children: raise ValueError('parent')
        children[par].append(i)
    visited=set()
    def descend(p):
        out=[]
        for i in children[p]:
            if i in visited: raise ValueError('cycle')
            visited.add(i); _,k,lab=lookup[i]; out.append(lab if k=='a' else descend(i))
        return tuple(out)
    area=descend('root')
    if len(visited)!=len(lookup): raise ValueError('disconnected')
    return area,lookup,children

def canonical(g): return tuple(sorted((('a',x) if isinstance(x,str) else ('c',canonical(x)) for x in g)))

def restricted_verify(end,steps,target,b=B):
    """Independent *restricted* replay checker: blank-root empty wrap, odd literal
    insert, atom iteration. Verifies ID frame via row sets and witness conditions.
    Not a general replacement for P2 replay. No generator functions called.
    """
    if len(steps)>b.steps: return 'UNKNOWN_BUDGET'
    current=set(); used=set()
    try:
        for before,after,rule,w in steps:
            if set(before)!=current: return 'REJECTED'
            _,old,_=decode(before); _,new,ch=decode(after)
            if not set(before)<=set(after): return 'REJECTED'
            delta=set(new)-set(old)
            if delta & used: return 'REJECTED'
            def path(p):
                out=[]
                while p!='root': out.append(p); p=old[p][0]
                return out+['root']
            if rule=='wrap':
                o,n=w['o'],w['n']
                if w['p']!='root' or w['group'] or delta!={o,n} or new[o]!=('root','c',None) or new[n]!=(o,'c',None) or ch[n]: return 'REJECTED'
            elif rule=='insert':
                i,p=w['i'],w['p']
                if p not in old or old[p][1]!='c' or (len(path(p))-1)%2!=1 or new[i][0]!=p: return 'REJECTED'
                if new[i][1]=='a':
                    if delta!={i}: return 'REJECTED'
                else:
                    if len(ch[i])!=1 or delta!={i,ch[i][0]} or new[ch[i][0]][1]!='a': return 'REJECTED'
            elif rule=='iterate':
                i,p,s=w['i'],w['p'],w['s']
                if delta!={i} or old[s][1]!='a' or new[i]!=(p,'a',old[s][2]) or old[s][0] not in path(p): return 'REJECTED'
            else: return 'REJECTED'
            current=set(after); used.update(delta)
        if current!=set(end): return 'REJECTED'
        decoded,_,_=decode(end)
        return 'VERIFIED' if canonical(decoded)==canonical(target) else 'REJECTED'
    except (ValueError,KeyError,TypeError,RecursionError): return 'REJECTED'

def partial(g,v):
    # Strong Kleene three-valued evaluation; None = not decided.
    unknown=False
    for x in g:
        y=v.get(x) if isinstance(x,str) else partial(x,v)
        if not isinstance(x,str) and y is not None: y=not y
        if y is False: return False
        unknown |= y is None
    return None if unknown else True

def split_certificate(g,b=B):
    atoms=inspect(g,b); nodes=0
    def branch(v):
        nonlocal nodes
        nodes+=1
        if nodes>b.branches: raise Limit('branch nodes')
        res=partial(g,v)
        if res is not None: return ('leaf',res)
        a=next(x for x in atoms if x not in v)
        return ('split',a,branch({**v,a:False}),branch({**v,a:True}))
    return branch({}),nodes

def verify_split(g,cert,b=B):
    # Independent verifier exhaustively checks every leaf's remaining extensions.
    # Returns checked valuation count and countermodel (not just a generator label).
    try: atoms=inspect(g,b)
    except (ValueError,Limit): return 'UNKNOWN_BUDGET',0,None
    nodes=0; checked=0; counter=None
    def walk(t,v):
        nonlocal nodes,checked,counter
        nodes+=1
        if nodes>b.branches: raise Limit('verify branch nodes')
        if type(t) is not tuple or not t: raise ValueError('certificate')
        if t[0]=='leaf' and len(t)==2 and type(t[1]) is bool:
            for ext in all_vals([a for a in atoms if a not in v]):
                full={**v,**ext}; actual=direct(g,full); checked+=1
                if actual!=t[1]: raise ValueError('false leaf')
                if not actual and counter is None: counter=full
        elif t[0]=='split' and len(t)==4 and t[1] in atoms and t[1] not in v:
            a=t[1]; walk(t[2],{**v,a:False}); walk(t[3],{**v,a:True})
        else: raise ValueError('incomplete/repeated split')
    try: walk(cert,{})
    except Limit: return 'UNKNOWN_BUDGET',checked,None
    except (ValueError,TypeError,RecursionError): return 'REJECTED',checked,None
    if checked!=2**len(atoms): return 'REJECTED',checked,None
    return ('COUNTERMODEL' if counter is not None else 'VERIFIED'),checked,counter

def neg(a): return (a,)
def OR(*areas): return (tuple(areas),)
def AND(*areas): return tuple(x for a in areas for x in a)
def var(p): return (p,)
def implies(a,b): return neg(AND(a,neg(b)))

def run():
    counts=Counter(); records=[]; data=[]
    def test(cat,label,condition):
        if not condition: raise AssertionError((cat,label))
        counts[cat]+=1; records.append((cat,label))
    P,Q,R=map(var,'PQR')
    fixtures=[('true',()),('false',neg(())),('P',P),('excluded middle',OR(P,neg(P))),('contradiction',AND(P,neg(P))),('reflexivity',implies(P,P)),('modus ponens',implies(AND(P,implies(P,Q)),Q)),('double negation',implies(neg(neg(P)),P)),('distribution',implies(AND(P,OR(Q,R)),OR(AND(P,Q),AND(P,R)))),('duplicate',OR(P,P,neg(P))),('two clauses',AND(OR(P,neg(P),Q),OR(Q,neg(Q),R))),('bad implication',implies(P,Q))]
    rng=random.Random(3103)
    def rand(d):
        if not d or rng.random()<.30:return var(rng.choice('PQRS'))
        x=rand(d-1); k=rng.randrange(3)
        return neg(x) if k==0 else (AND if k==1 else OR)(x,rand(d-1))
    for k in range(60):
        x=rand(3); fixtures.append((f'random-{k}', x if k%3==0 else (OR(x,neg(x)) if k%3==1 else implies(x,x))))
    for name,g in fixtures:
        atoms=inspect(g,B); c=to_cnf(g); target=cnf_alpha(c); cert,n=split_certificate(g); status,vcount,cm=verify_split(g,cert)
        truth=True
        for v in all_vals(atoms):
            value=direct(g,v); truth &= value
            test('cnf equivalence',name, value==cnf_value(c,v))
            test('alpha bridge',name,value==direct(target,v))
        test('split coverage',name,vcount==2**len(atoms))
        test('split verdict',name,status==('VERIFIED' if truth else 'COUNTERMODEL'))
        if cm is not None: test('countermodel',name,not direct(g,cm))
        tr=native(c)
        test('native applicability',name,(tr is not None)==truth)
        if tr is not None:
            end,steps=tr
            test('independent native replay',name,restricted_verify(end,steps,target)=='VERIFIED')
            test('P2 cross replay',name,p2.trace((),end,steps,B.steps)=='VERIFIED')
            if steps:
                test('native budget',name,restricted_verify(end,steps,target,Bounds(steps=len(steps)-1))=='UNKNOWN_BUDGET')
        data.append(dict(name=name,atoms=len(atoms),tautology=truth,clauses=len(c),literals=sum(map(len,c)),split_nodes=n,valuations=vcount,native_steps=len(tr[1]) if tr else None))
    # Tampering: leaves, missing branch, repeated variable, wrong claimed literal/witness and endpoint.
    g=OR(P,neg(P)); t,n=split_certificate(g)
    for bad in [('leaf',False),('split','P',('leaf',True)),('split','P',('split','P',('leaf',True),('leaf',True)),('leaf',True))]:
        test('tamper','split',verify_split(g,bad)[0]=='REJECTED')
    c=to_cnf(g); end,st=native(c); bad=list(st); z=list(bad[-1]); z[3]={'s':'missing','p':z[3]['p'],'i':z[3]['i']}; bad[-1]=tuple(z)
    test('tamper','forged witness',restricted_verify(end,bad,cnf_alpha(c))=='REJECTED')
    test('tamper','wrong goal',restricted_verify(end,st,P)=='REJECTED')
    test('tamper','missing step',restricted_verify(end,st[:-1],cnf_alpha(c))=='REJECTED')
    test('tamper','wrong endpoint',restricted_verify((),st,cnf_alpha(c))=='REJECTED')
    for name,fn in [('cnf cap',lambda:to_cnf(g,Bounds(clauses=0))),('branch cap',lambda:split_certificate(g,Bounds(branches=1))),('atom cap',lambda:to_cnf(g,Bounds(atoms=0))),('depth cap',lambda:to_cnf(g,Bounds(depth=0))),('size cap',lambda:to_cnf(g,Bounds(size=0))),('step cap',lambda:native(c,Bounds(steps=1)))]:
        try:fn(); ok=False
        except Limit:ok=True
        test('budget',name,ok)
    test('budget','verification cap',verify_split(g,t,Bounds(branches=1))[0]=='UNKNOWN_BUDGET')
    # Analytical blow-up family: OR of k two-atom conjunctions, all distinct.
    # The tautology variant ORs it with excluded middle on A, creating 2^k raw clauses.
    scale=[]
    for k in range(1,7):
        f=OR(*(AND(var(f'X{i}'),var(f'Y{i}')) for i in range(k)))
        c=to_cnf(f); test('scaling','raw cnf '+str(k),len(c)==2**k and sum(map(len,c))==k*2**k)
        t,n=split_certificate(f); status,vc,cm=verify_split(f,t); test('scaling','branch '+str(k),status=='COUNTERMODEL' and vc==2**(2*k))
        scale.append(dict(k=k,atoms=2*k,clauses=len(c),literals=sum(map(len,c)),split_nodes=n,valuations=vc))
    # Tautology scaling: early split on A proves the entire disjunction;
    # unsimplified distributive CNF still expands. No general complexity claim.
    taut_scale=[]
    for k in range(1,6):
        a=var('A'); f=OR(OR(a,neg(a)),*(AND(var(f'X{i}'),var(f'Y{i}')) for i in range(k)))
        c=to_cnf(f); t,n=split_certificate(f); status,vc,cm=verify_split(f,t)
        test('scaling tautology','raw cnf '+str(k),len(c)==2**k and sum(map(len,c))==(k+2)*2**k)
        test('scaling tautology','branch '+str(k),status=='VERIFIED' and n==3 and vc==2**(2*k+1))
        end,steps=native(c); target=cnf_alpha(c)
        test('scaling tautology','bridge '+str(k),all(direct(f,v)==direct(target,v) for v in all_vals(inspect(f,B))))
        test('scaling tautology','independent replay '+str(k),restricted_verify(end,steps,target)=='VERIFIED')
        test('scaling tautology','P2 replay '+str(k),p2.trace((),end,steps,B.steps)=='VERIFIED')
        taut_scale.append(dict(k=k,atoms=2*k+1,clauses=len(c),literals=sum(map(len,c)),split_nodes=n,valuations=vc,native_steps=len(steps)))
    out=dict(counts=dict(counts),total=sum(counts.values()),fixtures=data,scale=scale,tautology_scale=taut_scale,assertions=records,bounds=B.__dict__)
    path=Path(__file__).with_name('SG03_P3_results.json'); path.write_text(json.dumps(out,indent=2)); print(json.dumps({k:v for k,v in out.items() if k not in ('assertions','fixtures')},indent=2)); print('fixtures',len(data),'tautologies',sum(x['tautology'] for x in data),'native steps',sum(x['native_steps'] or 0 for x in data))
if __name__=='__main__': run()
