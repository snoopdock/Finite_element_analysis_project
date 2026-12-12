"""SG-R09 P1: two named source examples, not a generic DPO engine."""
import json
from itertools import product
from copy import deepcopy

PROFILE = 'SG-R09-P1-v1'
D = range(5)
COUNTS = dict(S01=0, S02=0, S03=0)

def check(group, condition):
    if not condition:
        raise AssertionError((group, COUNTS[group]))
    COUNTS[group] += 1

def value(v, sort):
    return (type(v) is int if sort == 'int' else type(v) is bool if sort == 'bool' else False)

def evaluate(t, env):
    # Selected typed term algebra; div is a separate partial extension, not source Example 3.
    if not isinstance(t, list) or not t:
        raise ValueError('term')
    op = t[0]
    if op == 'var' and len(t) == 2 and isinstance(t[1], str) and t[1] in env:
        v = env[t[1]]
        if type(v) in (int, bool):
            return v
    if op in ('add', 'mult', 'gt', 'eq', 'div') and len(t) == 3:
        a, b = evaluate(t[1], env), evaluate(t[2], env)
        if not (value(a, 'int') and value(b, 'int')):
            raise ValueError('sort')
        if op == 'add': return a + b
        if op == 'mult': return a * b
        if op == 'gt': return a > b
        if op == 'eq': return a == b
        if b == 0 or a % b: raise ValueError('undefined exact integer division')
        return a // b
    raise ValueError('term or unbound variable')

X, Y = ['var', 'x'], ['var', 'y']
SUM, MUL, GT = ['add', X, Y], ['mult', X, Y], ['gt', X, Y]

def valid_graph(g):
    if type(g) is not dict or set(g) != {'V', 'E'}: return False
    vs, es = g['V'], g['E']
    if type(vs) is not list or type(es) is not list or len(vs)>6 or len(es)>12: return False
    if not all(type(v) is str and v for v in vs) or len(set(vs)) != len(vs): return False
    if not all(type(e) is list and len(e)==5 and all(type(z) is str for z in e[:4]) and e[0] and e[1] in vs and e[2] in vs and e[3] in ('A','B') and value(e[4],'int') and 0<=e[4]<=16 for e in es): return False
    return len({e[0] for e in es}) == len(es)

def request(rule, g, ids):
    return dict(profile=PROFILE, rule=rule, graph=g, match=ids)

def admitted(q):
    return (type(q) is dict and set(q)=={'profile','rule','graph','match'} and q['profile']==PROFILE and q['rule'] in ('shift','sum_product') and valid_graph(q['graph']) and type(q['match']) is list and len(q['match'])==2 and all(type(x) is str for x in q['match']))

def issue(q):
    if not admitted(q): return None
    g, ids = q['graph'], q['match']
    rows = {e[0]:e for e in g['E']}
    if any(i not in rows for i in ids): return None
    a,b = (rows[i] for i in ids)
    env = dict(x=a[4],y=b[4])
    if q['rule']=='shift':
        if a[3]!='A' or b[3]!='B' or a[1]==a[2] or b[1]!=a[1] or b[2]!=a[1] or 'newB' in rows or not evaluate(GT,env): return None
        retained = [e[:] for e in g['E'] if e[0]!=b[0]]
        for e in retained:
            if e[0]==a[0]: e[4]=evaluate(SUM,env)
        retained.append(['newB',a[2],a[2],'B',env['x']])
    else:
        if a[3]!='A' or b[3]!='A': return None
        demands = {}
        for i,t in zip(ids,[SUM,MUL]):
            v=evaluate(t,env)
            if i in demands and demands[i]!=v: return None
            demands[i]=v
        retained=[e[:4]+[demands.get(e[0],e[4])] for e in g['E']]
    post=dict(V=g['V'][:],E=retained)
    if not valid_graph(post): return None
    return dict(request=deepcopy(q),valuation=env,post=post)

def oracle(q):
    # Separate direct arithmetic/frame reconstruction, fixed rule spans only.
    if not admitted(q): return None
    g=q['graph']; ids=q['match']; es=g['E']
    selected=[[e for e in es if e[0]==i] for i in ids]
    if any(len(z)!=1 for z in selected): return None
    a,b=[z[0] for z in selected]; x,y=a[4],b[4]
    if q['rule']=='shift':
        if not (a[3]=='A' and b[3]=='B' and a[1]!=a[2] and b[1]==b[2]==a[1] and x>y and all(e[0]!='newB' for e in es)): return None
        expected=[e[:] for e in es if e[0] not in ids]+[a[:4]+[x+y],['newB',a[2],a[2],'B',x]]
    else:
        if a[3]!='A' or b[3]!='A': return None
        if ids[0]==ids[1] and x+y!=x*y: return None
        expected=[e[:] for e in es if e[0] not in ids]+[a[:4]+[x+y]]
        if ids[0]!=ids[1]: expected.append(b[:4]+[x*y])
    post=dict(V=g['V'][:],E=expected)
    return (dict(x=x,y=y),post) if valid_graph(post) else None

def verify(q,p):
    o=oracle(q)
    if o is None or type(p) is not dict or set(p)!={'request','valuation','post'} or not admitted(p['request']) or json.dumps(p['request'],sort_keys=True)!=json.dumps(q,sort_keys=True): return False
    env,g=o
    if type(p['valuation']) is not dict or set(p['valuation'])!={'x','y'} or not all(value(v,'int') for v in p['valuation'].values()) or p['valuation']!=env or not valid_graph(p['post']): return False
    return sorted(p['post']['V'])==sorted(g['V']) and sorted(p['post']['E'])==sorted(g['E'])

def fails(t,env):
    try: evaluate(t,env)
    except ValueError: return True
    return False

def main():
    for x,y in product(D,repeat=2):
        e=dict(x=x,y=y)
        for t,v in ((SUM,x+y),(MUL,x*y),(GT,x>y),(['eq',X,Y],x==y)):
            a=evaluate(t,e); check('S01',type(a) is type(v) and a==v)
        if y and x%y==0: check('S01',evaluate(['div',X,Y],e)==x//y)
        else: check('S01',fails(['div',X,Y],e))
    for t,e in [(SUM,dict(x=True,y=1)),(SUM,dict(x=1)),(['add',X],dict(x=1)),(['bogus',X,Y],dict(x=1,y=2)),(MUL,dict(x='2',y=1)),(['gt',X,Y],dict(x=1,y=False))]: check('S01',fails(t,e))
    f5={'collapsed_admitted':0,'collapsed_refused':0,'distinct_admitted':0}
    for a in D:
        q=request('sum_product',dict(V=['u','v'],E=[['e','u','v','A',a]]),['e','e']); p=issue(q)
        check('S02',(p is not None)==(a in (0,2)))
        if p:
            f5['collapsed_admitted']+=1; check('S02',verify(q,p)); check('S02',p['post']['E']==[['e','u','v','A',2*a]])
        else: f5['collapsed_refused']+=1; check('S02',oracle(q) is None)
    for x,y in product(D,repeat=2):
        q=request('sum_product',dict(V=['u','v','w','z'],E=[['a','u','v','A',x],['b','w','z','A',y]]),['a','b']); p=issue(q)
        check('S02',p is not None and verify(q,p)); check('S02',p['post']['E']==[['a','u','v','A',x+y],['b','w','z','A',x*y]]); f5['distinct_admitted']+=1
    f4={'admitted':0,'refused':0,'mutations':0}
    for x,y,z in list(product(D,repeat=3))+[(7,6,5)]:
        g=dict(V=['u','v','w'],E=[['a','u','v','A',x],['b','u','u','B',y],['c','u','w','A',z]])
        q=request('shift',g,['a','b']); p=issue(q)
        check('S03',(p is not None)==(x>y))
        if p is None: f4['refused']+=1; check('S03',oracle(q) is None); continue
        f4['admitted']+=1; check('S03',verify(q,p)); check('S03',p['post']['V']==g['V']); check('S03',p['post']['E']==[['a','u','v','A',x+y],['c','u','w','A',z],['newB','v','v','B',x]])
        check('S03',q['graph']==g and g['E'][0][4]==x)
        for mutate in [lambda t:t['post']['E'][0].__setitem__(4,x),lambda t:t['post']['E'][1].__setitem__(4,z+1),lambda t:t['post']['E'][2].__setitem__(1,'u'),lambda t:t['post']['E'][2].__setitem__(0,'b'),lambda t:t['post']['E'][0].__setitem__(0,'renamed'),lambda t:t['post']['V'].append('alien'),lambda t:t['request'].__setitem__('profile','old'),lambda t:t['request']['graph']['E'][0].__setitem__(4,float(x)),lambda t:t['valuation'].__setitem__('x',True),lambda t:t['post']['E'].append(t['post']['E'][0][:])]:
            # x+y==x when y=0: force a distinct incorrect attribute in that control.
            t=deepcopy(p); mutate(t)
            if json.dumps(t,sort_keys=True)==json.dumps(p,sort_keys=True): t['post']['E'][0][4]=x+y+1
            check('S03',not verify(q,t)); f4['mutations']+=1
    # Python numeric equality is weaker than typed receipt equality.
    q1=request('shift',dict(V=['u','v','w'],E=[['a','u','v','A',1],['b','u','u','B',0],['c','u','w','A',0]]),['a','b']); p1=issue(q1); t=deepcopy(p1); t['request']['graph']['E'][0][4]=True
    check('S03',t['request']==q1 and not verify(q1,t)); f4['mutations']+=1
    q=request('shift',dict(V=['u','v','w'],E=[['a','u','v','A',7],['b','u','u','B',6],['c','u','w','A',5]]),['a','b']); p=issue(q)
    for mutate in [lambda t:t.__setitem__('profile','old'),lambda t:t.__setitem__('match','ab'),lambda t:t['graph']['E'].append(t['graph']['E'][0][:]),lambda t:t['graph']['E'][0].__setitem__(4,True),lambda t:t['graph']['E'][1].__setitem__(2,'v'),lambda t:t['graph']['E'].append(['newB','v','v','B',0]),lambda t:t['graph']['E'][0].__setitem__(4,17)]:
        t=deepcopy(q); mutate(t); check('S03',issue(t) is None and not verify(t,p)); f4['mutations']+=1
    print(json.dumps(dict(profile=PROFILE,status='PASS',counts=COUNTS,total=sum(COUNTS.values()),figure4=f4,figure5=f5,source_example=p['post'],limits=dict(vertices=6,edges=12,input_samples='0..4 plus 7,6,5',values='0..16',templates=2,steps=1),notes=['Dependent assertions; bounded fixed source diagrams, not generic DPO.','Producer and arithmetic oracle share admission grammar; no actual source/ledger trust.','Partial exact integer division is an isolated evaluator extension, not a third rewrite template.']),indent=2))

if __name__=='__main__': main()
