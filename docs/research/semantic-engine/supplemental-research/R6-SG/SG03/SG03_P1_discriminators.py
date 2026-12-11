"""Bounded research fixtures, not production graph-engine implementation.
An area is a tuple of atoms (strings) and cuts (nested area tuples).
"""
from itertools import product

V = tuple(dict(zip('PQRS', bits)) for bits in product((False, True), repeat=4))

def value(area, v):
    return all(v[x] if isinstance(x, str) else not value(x, v) for x in area)

def depth(area):
    return max((1 + depth(x) for x in area if isinstance(x, tuple)), default=0)

def at(area, path):
    for i in path:
        area = area[i]
        if not isinstance(area, tuple):
            raise ValueError('not an area')
    return area

def append(area, path, item):
    if not path:
        return area + (item,)
    i, *rest = path
    return area[:i] + (append(area[i], tuple(rest), item),) + area[i+1:]

def erase(area, path, i):
    if not path:
        return area[:i] + area[i+1:]
    j, *rest = path
    return area[:j] + (erase(area[j], tuple(rest), i),) + area[j+1:]

def prefix(a, b):
    return b[:len(a)] == a

def iteration_ok(source_area, source_i, target_area):
    # Descendant or same area, excluding the copied occurrence's interior.
    return prefix(source_area, target_area) and not prefix(source_area + (source_i,), target_area)

P,Q,R,S = 'PQRS'
fixtures=[]
# Expectations are separately written propositional formulas, not generated from the graph.
def formula(name, a, expected):
    fixtures.append((name, (a,), [value(a,v)==expected(v) for v in V], []))
def pair(name, a, b, expected, structural=()):
    # expected is a predicate comparing independently specified Boolean relation
    actual=[(value(a,v),value(b,v)) for v in V]
    fixtures.append((name,(a,b),[expected(v,x,y) for v,(x,y) in zip(V,actual)],list(structural)))

pair('01 blank / empty cut', (), ((),), lambda v,a,b: a and not b)
pair('02 joint negation / separate negations', ((P,Q),), ((P,),(Q,)),
     lambda v,a,b: a == (not(v[P] and v[Q])) and b == (not v[P] and not v[Q]))
formula('03 implication', ((P,(Q,)),), lambda v: not v[P] or v[Q])
formula('04 disjunction', (((P,),(Q,)),), lambda v: v[P] or v[Q])
a=(R, (S, (P,Q, (R,))))
b=erase(a,(1,1),1)
pair('05 even erasure at depth 2 (all four variables; depth 3)',a,b,lambda v,x,y:not x or y, [len((1,1))%2==0,b==(R,(S,(P,(R,))))])
a=((P,),); b=append(a,(0,),Q)
pair('06 odd insertion',a,b,lambda v,x,y:not x or y,[len((0,))%2==1,b==((P,Q),)])
pair('07 double cut in both directions',(P,Q),(((P,Q),),),lambda v,x,y:x==y)
a=(P,(Q,)); b=append(a,(1,),P)
pair('08 inward iteration',a,b,lambda v,x,y:x==y,[iteration_ok((),0,(1,)),not iteration_ok((1,),0,()),not iteration_ok((),1,(1,))])
pair('09 deiteration',b,a,lambda v,x,y:x==y,[iteration_ok((),0,(1,)),at(b,())[0]==at(b,(1,))[1],erase(b,(1,),1)==a])
pair('10 forbidden even insertion',(P,),(P,Q),lambda v,x,y:(x and not y)==(v[P] and not v[Q]),[len(())%2!=1])
pair('11 forbidden odd erasure',((P,Q),),((P,),),lambda v,x,y:(x and not y)==(v[P] and not v[Q]),[len((0,))%2!=0])
a=((P,),(Q,)); b=append(a,(1,),P)
pair('12 sibling copy is not iteration (but valid odd insertion)',a,b,lambda v,x,y:not x or y,[not iteration_ok((0,),0,(1,)),len((1,))%2==1])

if __name__=='__main__':
    total=0
    for name,areas,checks,struct in fixtures:
        bound=all(depth(a)<=3 for a in areas)
        n=len(checks)+len(struct)+1
        passed=sum(checks)+sum(struct)+int(bound)
        print(f'{name}: {passed}/{n}')
        assert passed==n
        total+=n
    for i in (9,10):
        name,(a,b),_,_=fixtures[i]
        witness=next(v for v in V if value(a,v) and not value(b,v))
        print(f'countermodel {name}: {witness}')
    print(f'{len(fixtures)} fixture families, {total}/{total} checks (192 valuation cases; structural and bound checks counted separately)')
