"""Research-only Alpha proof replay; Python standard library. Not a complete prover.
Graph is a tuple of (occurrence ID, parent area ID, kind, atom label).
Root is implicit 'root'; each cut ID denotes its interior area. IDs are local.
"""
from collections import Counter
from itertools import product
import json
R='root'
class Reject(ValueError): pass

def graph(rows):
    g={}
    for i,p,k,a in rows:
        if not isinstance(i,str) or not i or not isinstance(p,str) or not p or i==R or i in g or k not in ('a','c') or (k=='a' and (not isinstance(a,str) or not a)) or (k=='c' and a is not None): raise Reject('invalid occurrence')
        g[i]=(p,k,a)
    for i,(p,k,a) in g.items():
        seen={i}
        while p!=R:
            if p in seen or p not in g or g[p][1]!='c': raise Reject('invalid containment')
            seen.add(p); p=g[p][0]
    return g

def rows(g): return tuple(sorted((i,*v) for i,v in g.items()))
def kids(g,p): return sorted(i for i,v in g.items() if v[0]==p)
def ancestors(g,p):
    out=[p]
    while p!=R: p=g[p][0]; out.append(p)
    return out

def sig(g,i):
    _,k,a=g[i]
    return ('a',a) if k=='a' else ('c',tuple(sorted(sig(g,j) for j in kids(g,i))))
def descendants(g,i): return {i}|{j for j in g if i in ancestors(g,g[j][0])}
def erase(g,i):
    for j in descendants(g,i): del g[j]

def check(before,after,rule,**w):
    """Exact replay of an explicit local witness; return False on invalid input."""
    try:
        g=graph(before); h=graph(after); e=g.copy()
        if rule=='erase':
            i=w['i']; p=g[i][0]
            if (len(ancestors(g,p))-1)%2: raise Reject('odd erase')
            erase(e,i)
        elif rule in ('insert','iterate'):
            p=w['p']; i=w['i']; fresh=descendants(h,i)
            if (p!=R and (p not in g or g[p][1]!='c')) or h[i][0]!=p or fresh & g.keys(): raise Reject('bad fresh subtree')
            if rule=='insert':
                if (len(ancestors(g,p))-1)%2!=1: raise Reject('even insert')
            else:
                s=w['s']; path=ancestors(g,p)
                if g[s][0] not in path or s in path or sig(g,s)!=sig(h,i): raise Reject('copy scope/shape')
            e.update({j:h[j] for j in fresh})
        elif rule=='deiterate':
            i,s=w['i'],w['s']; p=g[i][0]; path=ancestors(g,p)
            if s in descendants(g,i) or g[s][0] not in path or s in path or sig(g,s)!=sig(g,i): raise Reject('bad surviving witness')
            erase(e,i)
        elif rule=='wrap':
            p=w['p']; o,n=w['o'],w['n']; group=tuple(w['group'])
            if o==n or {o,n}&g.keys() or (p!=R and (p not in g or g[p][1]!='c')) or len(set(group))!=len(group) or any(g[j][0]!=p for j in group): raise Reject('bad wrap')
            e[o]=(p,'c',None); e[n]=(o,'c',None)
            for j in group: e[j]=(n,*g[j][1:])
        elif rule=='unwrap':
            o,n=w['o'],w['n']; p,k,_=g[o]
            if k!='c' or g[n][1]!='c' or kids(g,o)!=[n]: raise Reject('not uninterrupted double cut')
            for j in kids(g,n): e[j]=(p,*g[j][1:])
            del e[o]; del e[n]
        else: raise Reject('unknown rule')
        return e==h
    except (Reject,KeyError,TypeError,ValueError): return False

def formula(g,p=R):
    # Separate Boolean AST translator and evaluator, not replay's signature.
    return ('and',tuple(('var',a) if k=='a' else ('not',formula(g,i)) for i,(parent,k,a) in g.items() if parent==p))
def ev(f,v):
    t,x=f
    if t=='var': return v[x]
    if t=='not': return not ev(x,v)
    return all(ev(y,v) for y in x)
def countermodels(a,b):
    x,y=graph(a),graph(b); fs,ft=formula(x),formula(y)
    atoms=sorted({v[2] for g in (x,y) for v in g.values() if v[1]=='a'})
    return [v for vals in product((False,True),repeat=len(atoms)) if (v:=dict(zip(atoms,vals))) is not None and ev(fs,v) and not ev(ft,v)]
def trace(start,end,steps,budget):
    if budget<0: raise ValueError('negative budget')
    try:
        cur=rows(graph(start)); goal=rows(graph(end))
        for k,(b,a,r,w) in enumerate(steps):
            if k>=budget: return 'UNKNOWN_BUDGET'
            if cur!=rows(graph(b)) or not check(b,a,r,**w): return 'REJECTED'
            cur=rows(graph(a))
        return 'VERIFIED' if cur==goal else 'REJECTED'
    except (Reject,KeyError,TypeError,ValueError): return 'REJECTED'

def A(i,p=R,label='P'): return (i,p,'a',label)
def C(i,p=R): return (i,p,'c',None)
def run():
    counts=Counter(); details=[]
    def test(name,actual,expected,category):
        assert actual==expected,(name,actual,expected)
        counts[category]+=1; details.append((name,category))
    def step(name,b,a,r,w,admit,entails=None):
        test(name,check(b,a,r,**w),admit,'admission')
        if entails is not None: test(name+' semantic',not countermodels(b,a),entails,'semantic')
        if admit and r in ('wrap','unwrap','iterate','deiterate'): test(name+' reverse semantic',not countermodels(a,b),True,'equivalence')
    # Systematic contexts depth 0..5, four atom labels in varied positions.
    for d in range(6):
        chain=tuple(C('c'+str(i),R if i==0 else 'c'+str(i-1)) for i in range(d)); p=R if not d else 'c'+str(d-1)
        for label in ('P','Q','R','S'):
            b=chain+(A('x',p,label),); a=chain
            step(f'erase {d} {label}',b,a,'erase',{'i':'x'},d%2==0,d%2==0)
            step(f'insert {d} {label}',a,b,'insert',{'i':'x','p':p},d%2==1,d%2==1)
            w=chain+(C('o',p),C('n','o'),A('x','n',label))
            step(f'wrap {d} {label}',b,w,'wrap',{'p':p,'o':'o','n':'n','group':['x']},True,True)
            step(f'unwrap {d} {label}',w,b,'unwrap',{'o':'o','n':'n'},True,True)
            step(f'wrap forged context {d} {label}',b,w+(A('extra',R,'Q'),),'wrap',{'p':p,'o':'o','n':'n','group':['x']},False)
            c=b+(A('y',p,label),)
            step(f'iterate {d} {label}',b,c,'iterate',{'s':'x','i':'y','p':p},True,True)
            step(f'deiterate {d} {label}',c,b,'deiterate',{'s':'x','i':'y'},True,True)
    b=(A('p'),C('c'),C('d','c')); a=b+(A('p2','d'),)
    step('ancestor iteration',b,a,'iterate',{'s':'p','i':'p2','p':'d'},True,True)
    step('ancestor deiteration',a,b,'deiterate',{'s':'p','i':'p2'},True,True)
    b=(C('l'),A('x','l'),C('r'),A('q','r','Q')); a=b+(A('y','r'),)
    step('sibling forged iteration',b,a,'iterate',{'s':'x','i':'y','p':'r'},False,True)
    step('same edit odd insertion',b,a,'insert',{'i':'y','p':'r'},True,True)
    step('outward copy',b,b+(A('y'),),'iterate',{'s':'x','i':'y','p':R},False,False)
    b=(C('c'),A('x','c')); a=b+(C('copy','c'),A('z','copy'))
    step('self-interior copy',b,a,'iterate',{'s':'c','i':'copy','p':'c'},False,True)
    b=(C('o'),C('n','o'),A('x','n'),A('inter','o','Q')); a=(A('x'),A('inter',R,'Q'))
    step('interstitial unwrap',b,a,'unwrap',{'o':'o','n':'n'},False,False)
    b=(A('x'),A('y')); step('self witness',b,(A('y'),),'deiterate',{'s':'x','i':'x'},False,True)
    step('semantic equal wrong shape',(A('x'),),(A('x'),C('o'),C('n','o'),A('y','n')),'iterate',{'s':'x','i':'o','p':R},False,True)
    step('invalid even insertion',(),(A('x'),),'insert',{'p':R,'i':'x'},False,False)
    step('invalid odd erasure',(C('c'),A('x','c')),(C('c'),),'erase',{'i':'x'},False,False)
    # Mixed contexts with four distinct atom types, plus subtree and multi-item wrapping.
    b=(A('p'),A('q',R,'Q'),C('c'),A('r','c','R'),C('d','c'),A('s','d','S'))
    a=b+(C('clone','d'),A('rs','clone','R'),C('ds','clone'),A('ss','ds','S'))
    step('copy into own nested area forbidden',b,a,'iterate',{'s':'c','p':'d','i':'clone'},False)
    a=b+(A('p2','d'),)
    step('four-variable ancestor iteration',b,a,'iterate',{'s':'p','p':'d','i':'p2'},True,True)
    step('four-variable deiteration',a,b,'deiterate',{'s':'p','i':'p2'},True,True)
    a=tuple((i,'n' if i in ('p','c') else par,k,l) for i,par,k,l in b)+(C('o'),C('n','o'))
    step('wrap mixed group',b,a,'wrap',{'p':R,'o':'o','n':'n','group':['p','c']},True,True)
    step('unwrap mixed group',a,b,'unwrap',{'o':'o','n':'n'},True,True)
    # Copy a cut to a sibling position; match subtree structure, not IDs or child order.
    a=b+(C('clone'),C('inner','clone'),A('s2','inner','S'),A('r2','clone','R'))
    step('copy composite',b,a,'iterate',{'s':'c','p':R,'i':'clone'},True,True)
    step('remove composite copy',a,b,'deiterate',{'s':'c','i':'clone'},True,True)
    bad=tuple((i,par,k,'Q' if i=='s2' else l) for i,par,k,l in a)
    step('forged composite match',b,bad,'iterate',{'s':'c','p':R,'i':'clone'},False)
    step('reordering serialized rows',b,tuple(reversed(a)),'iterate',{'s':'c','p':R,'i':'clone'},True,True)
    # Well-formedness attacks; duplicate IDs also represent multiple parent assignment attempt.
    malformed=[(A('x'),A('x','c'),C('c')),(C('c','c'),),(C('c','d'),C('d','c')),(A('x','missing'),),(A('x'),A('y','x')),(A(R),),(("x",R,"unknown",None),),(("x",R,"a",None),)]
    for n,g in enumerate(malformed):
        try: graph(g); ok=True
        except Reject: ok=False
        test(f'malformed {n}',ok,False,'structure')
    # Same tautology, different occurrence structure: proof of P -> P.
    z=(); t=(C('o'),C('n','o')); u=t+(A('p','o'),); v=u+(A('q','n'),)
    st=[(z,t,'wrap',dict(p=R,o='o',n='n',group=[])),(t,u,'insert',dict(p='o',i='p')),(u,v,'iterate',dict(s='p',p='n',i='q'))]
    for j,(b,a,r,w) in enumerate(st): step(f'proof step {j}',b,a,r,w,True,True)
    test('proof endpoint tautology',not countermodels(z,v),True,'semantic')
    test('verified trace',trace(z,v,st,3),'VERIFIED','trace')
    test('budget exhaustion',trace(z,v,st,2),'UNKNOWN_BUDGET','trace')
    test('wrong endpoint',trace(z,u,st,3),'REJECTED','trace')
    test('splice',trace(z,v,[st[0],st[2]],3),'REJECTED','trace')
    test('forged rule',trace(z,v,[st[0],st[1],(u,v,'insert',dict(p='n',i='q'))],3),'REJECTED','trace')
    test('zero steps',trace(z,z,[],0),'VERIFIED','trace')
    # Modus ponens, a consequence proof from a nonblank premise graph.
    mp=(A('p'),C('o'),A('p2','o'),C('n','o'),A('q','n','Q'))
    m1=tuple(x for x in mp if x[0]!='p2'); m2=(A('p'),A('q',R,'Q')); m3=(A('q',R,'Q'),)
    mpsteps=[(mp,m1,'deiterate',dict(s='p',i='p2')),(m1,m2,'unwrap',dict(o='o',n='n')),(m2,m3,'erase',dict(i='p'))]
    for j,(b,a,r,w) in enumerate(mpsteps): step(f'modus ponens {j}',b,a,r,w,True,True)
    test('modus ponens trace',trace(mp,m3,mpsteps,3),'VERIFIED','trace')
    test('modus ponens not equivalence',not countermodels(m3,mp),False,'semantic')
    print(json.dumps({'counts':dict(counts),'total':sum(counts.values()),'fixture_assertions':details},indent=2))
if __name__=='__main__': run()
