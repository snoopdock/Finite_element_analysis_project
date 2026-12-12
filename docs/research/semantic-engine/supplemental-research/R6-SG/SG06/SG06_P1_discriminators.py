"""SG06 P1: bounded research-only ordered term DAG discriminators."""
import itertools as it
import json, sys, platform
from collections import Counter
from fractions import Fraction
from functools import lru_cache
A={'x':0,'y':0,'0':0,'1':0,'a':0,'b':0,'true':0,'f':1,'g':2,'eq':2,'add':2,'mul':2,'div':2,'sub':2}
# Row (operator, ordered child IDs); root explicit. None = undefined.
def validate(g,r):
    if not g or len(g)>20 or type(r)!=int or not 0<=r<len(g): raise ValueError('root/size')
    active=set(); done=set()
    def visit(i):
        if type(i)!=int or not 0<=i<len(g) or i in active: raise ValueError('reference/cycle')
        if i in done:return
        op,cs=g[i]
        if op not in A or len(cs)!=A[op]:raise ValueError('arity/signature')
        active.add(i)
        for c in cs:visit(c)
        active.remove(i);done.add(i)
    visit(r)
    if len(done)!=len(g):raise ValueError('unreachable')

def term(g,r):
    validate(g,r)
    def rec(i):return (g[i][0],*(rec(c) for c in g[i][1]))
    return rec(r)

def paths(g,r):
    p={}
    def rec(i,pos):
        p[pos]=i
        for k,c in enumerate(g[i][1]):rec(c,pos+(k,))
    rec(r,());return p

def encode(t,share=False):
    g=[]; memo={}
    def rec(s):
        if share and s in memo:return memo[s]
        cs=tuple(rec(x) for x in s[1:]);i=len(g);g.append((s[0],cs));memo[s]=i;return i
    r=rec(t);g=tuple(g);validate(g,r);return g,r

def canonical(g,r):
    # Compact canonical ordered first-visit numbering; not Plump's explicit access-set IDs.
    ids={};out=[]
    def rec(i):
        if i in ids:return ids[i]
        n=len(out);ids[i]=n;out.append(None);out[n]=(g[i][0],tuple(rec(c) for c in g[i][1]));return n
    rec(r);return tuple(out)

def collapse(g,r):
    memo={};out=[];classes={}
    def rec(i):
        if i in memo:return memo[i]
        key=(g[i][0],tuple(rec(c) for c in g[i][1]))
        if key not in classes:classes[key]=len(out);out.append(key)
        memo[i]=classes[key];return memo[i]
    rr=rec(r);return tuple(out),rr,memo

def primitive(op,vs,env):
    if op in ('x','y'):return env[op]
    if op in ('0','1'):return Fraction(int(op))
    if any(v is None for v in vs):return None
    a,b=vs
    if op=='add':return a+b
    if op=='mul':return a*b
    if op=='sub':return a-b
    if op=='div':return None if b==0 else a/b
    raise ValueError(op)

def evaluate(g,r,env):
    @lru_cache(None)
    def rec(i):return primitive(g[i][0],tuple(rec(c) for c in g[i][1]),env)
    return rec(r),rec.cache_info().misses

def oracle(t,env):
    # Separate tree interpreter (same declared rational semantics).
    op=t[0]
    if len(t)==1:return env[op] if op in ('x','y') else Fraction(int(op))
    l=oracle(t[1],env);r=oracle(t[2],env)
    if l is None or r is None:return None
    if op=='div':return None if r==0 else l/r
    return {'add':lambda:l+r,'sub':lambda:l-r,'mul':lambda:l*r}[op]()

def size(g,r):
    @lru_cache(None)
    def rec(i):return 1+sum(rec(c) for c in g[i][1])
    return rec(r)

def rewrite(g,r,v,rule,env=None):
    # Six templates, three structural source examples and three arithmetic guards.
    # Guards checked at one valuation only: not universal identities inferred from samples.
    op,cs=g[v]; new=list(g); target=v
    def fresh(op,cs):new.append((op,cs));return len(new)-1
    if rule=='eq-self' and op=='eq' and cs[0]==cs[1]:target=fresh('true',())
    elif rule=='dup' and op=='f':target=fresh('g',(cs[0],cs[0]))
    elif rule=='a-b' and op=='a':target=fresh('b',())
    elif rule=='add-zero' and op=='add' and g[cs[0]]==('0',()):target=cs[1]
    elif rule=='mul-zero' and op=='mul' and g[cs[0]]==('0',()) and evaluate(g,cs[1],env)[0] is not None:target=cs[0]
    elif rule=='div-self' and op=='div' and cs[0]==cs[1] and evaluate(g,cs[0],env)[0] not in (None,0):target=fresh('1',())
    else:return None
    # Redirect all incoming slots and root, then collect unreachable rows.
    rr=target if r==v else r
    new=[(o,tuple(target if c==v else c for c in ch)) for o,ch in new]
    out=canonical(tuple(new),rr);validate(out,0);return out,0

def replace_at(t,p,replacement):
    if not p:return replacement
    a=list(t);a[p[0]+1]=replace_at(a[p[0]+1],p[1:],replacement);return tuple(a)

def enumerate_dags(n):
    # Every topologically numbered DAG up to n rows in this small signature, root last.
    def gen(rows):
        if len(rows)==n:
            try:validate(rows,n-1)
            except ValueError:return
            yield rows,n-1;return
        for op in ('x','y','0','1','add','mul','sub','div'):
            for cs in it.product(range(len(rows)),repeat=A[op]):yield from gen(rows+((op,cs),))
    yield from gen(())

def run():
    c=Counter(); details={}; envs=[dict(zip(('x','y'),map(Fraction,v))) for v in it.product((-1,0,1),repeat=2)]
    def check(f,b):
        assert b,f;c[f]+=1
    graphs=0;guards=Counter();rewrites=Counter()
    for n in range(1,5):
        for g,r in enumerate_dags(n):
            graphs+=1;t=term(g,r);p=paths(g,r)
            check('F01-valid-arity-root',len(p)==size(g,r))
            check('F02-ordered-slots',all(g[i][0]==term(g,i)[0] for i in [r])) # root agreement; detailed slot check below
            for pos,i in p.items():
                s=t
                for k in pos:s=s[k+1]
                check('F02-ordered-slots',s==term_sub(g,i))
            q,qr,m=collapse(g,r)
            check('F03-collapse-morphism',all(q[m[i]]==(o,tuple(m[j] for j in cs)) for i,(o,cs) in enumerate(g)) and m[r]==qr and set(m.values())==set(range(len(q))))
            check('F04-unfolding-canonical',term(q,qr)==t and canonical(q,qr)==canonical(*encode(t,True)))
            check('F04-unfolding-canonical',canonical(g,r)==canonical(*rename(g,r)))
            check('F05-copy-and-multiplicity',term(*encode(t,False))==t and len(encode(t,False)[0])==len(p))
            for env in envs:
                val,calls=evaluate(g,r,env)
                check('F06-evaluation',val==oracle(t,env) and val==evaluate(q,qr,env)[0])
                check('F07-sharing-cost',calls==len(g))
                for v,(op,cs) in enumerate(g):
                    for rule in ('add-zero','mul-zero','div-self'):
                        if not ((rule=='add-zero' and op=='add' and g[cs[0]]==('0',())) or (rule=='mul-zero' and op=='mul' and g[cs[0]]==('0',())) or (rule=='div-self' and op=='div' and cs[0]==cs[1])):continue
                        local=evaluate(g,cs[-1],env)[0];expected=rule=='add-zero' or (rule=='mul-zero' and local is not None) or (rule=='div-self' and local not in (0,None))
                        h=rewrite(g,r,v,rule,env);check('F08-guard-admission',(h is not None)==expected);guards[rule+(' accepted' if expected else ' refused')]+=1
                        if h:
                            check('F09-guarded-semantic-preservation',evaluate(*h,env)[0]==val)
                            repl=term_sub(g,cs[1] if rule=='add-zero' else cs[0]) if rule!='div-self' else ('1',)
                            u=t
                            for pos,j in p.items():
                                if j==v:u=replace_at(u,pos,repl)
                            check('F10-parallel-rewrite',term(*h)==u);rewrites[rule]+=1
    # Explicit malformed cases.
    for g,r in [((('add',(0,0)),),0),((('x',()),('y',())),0),((('add',(2,)),),0),((('bad',()),),0),((('f',(4,)),),0),((('x',()),),True)]:
        try:validate(g,r);ok=False
        except ValueError:ok=True
        check('F01-valid-arity-root',ok)
    # Native examples: equal unfolded subterms not identical graph node; collapse enables match.
    tree=encode(('eq',('0',),('0',)));shared=encode(('eq',('0',),('0',)),True)
    check('F11-native-rewrite-boundaries',rewrite(*tree,tree[1],'eq-self') is None)
    check('F11-native-rewrite-boundaries',term(*rewrite(*shared,shared[1],'eq-self'))==('true',))
    g,r=encode(('f',('a',)));h=rewrite(g,r,r,'dup');check('F11-native-rewrite-boundaries',term(*h)==('g',('a',),('a',)))
    i=h[0][h[1]][1][0];check('F11-native-rewrite-boundaries',term(*rewrite(*h,i,'a-b'))==('g',('b',),('b',)))
    k=encode(term(*h));i=k[0][k[1]][1][1];check('F11-native-rewrite-boundaries',term(*rewrite(*k,i,'a-b'))==('g',('a',),('b',)))
    # Counterexamples to dropping definedness. And ordered roles.
    env={'x':Fraction(0),'y':Fraction(1)}
    for t,rule in [(('div',('x',),('x',)),'div-self'),(('mul',('0',),('div',('1',),('x',))),'mul-zero')]:
        g,r=encode(t,True);check('F08-guard-admission',rewrite(g,r,r,rule,env) is None);check('F09-guarded-semantic-preservation',oracle(t,env) is None)
    check('F02-ordered-slots',oracle(('sub',('x',),('y',)),env)!=oracle(('sub',('y',),('x',)),env))
    scaling=[]
    for n in range(1,21):
        g=(('1',()),)+tuple(('add',(i-1,i-1)) for i in range(1,n));r=n-1;validate(g,r);val,calls=evaluate(g,r,env)
        check('F12-symbolic-unfolding-growth',size(g,r)==2**n-1 and val==2**(n-1) and calls==n)
        scaling.append({'vertices':n,'unfolded_occurrences':size(g,r),'evaluated_vertices':calls})
    return {'profile':'SG06-P1-ORDERED-STRICT-RATIONAL-v0','python':platform.python_version(),'status':'PASS','families':dict(sorted(c.items())),'total_assertions':sum(c.values()),'enumerated_topological_dags':graphs,'valuations_per_dag':len(envs),'guard_counts':dict(sorted(guards.items())),'rewrite_counts':dict(sorted(rewrites.items())),'scaling':scaling,'limits':'12 fixture families; six templates; <=20 materialized graph vertices; finite small signature, no full hypergraph implementation or arbitrary TRS, exact rational strict partial semantics, bounded valuations, no actual repository adapter'}

def term_sub(g,i):return (g[i][0],*(term_sub(g,c) for c in g[i][1]))
def rename(g,r):
    n=len(g);return tuple((o,tuple(n-1-c for c in cs)) for o,cs in reversed(g)),n-1-r
if __name__=='__main__':
    result=run();data=json.dumps(result,indent=2,sort_keys=True)+'\n';open(sys.argv[1] if len(sys.argv)>1 else 'SG06_P1_results.json','w').write(data);print(data)
