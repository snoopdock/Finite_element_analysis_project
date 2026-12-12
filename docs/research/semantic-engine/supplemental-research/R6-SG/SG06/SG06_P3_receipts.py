"""SG06 P3: bounded exact structural receipts + singleton narrowing witnesses.
Standard library; P1/P2 only used to generate test candidates, not by checker.
Six previously used rules, never combined symbolic and arithmetic theories.
No universal symbolic guard prover or general narrowing search.
"""
import itertools as it
import json, hashlib, sys, copy, re
from xml.etree import ElementTree as ET
from collections import Counter
from fractions import Fraction
import SG06_P1_discriminators as p1
import SG06_P2_lattice_rewriting as p2

ARITY={'a':0,'b':0,'true':0,'f':1,'g':2,'eq':2,'x':0,'y':0,'0':0,'1':0,'add':2,'mul':2,'div':2,'sub':2}
RULES={'eq':(('eq',('?r',),('?r',)),('true',)), 'dup':(('f',('?r',)),('g',('?r',),('?r',))), 'ab':(('a',),('b',)),
 'add-zero':(('add',('0',),('?r',)),('?r',)), 'mul-zero':(('mul',('0',),('?r',)),('0',)), 'div-self':(('div',('?r',),('?r',)),('1',))}
SYMBOLIC={'eq','dup','ab'}; ARITHMETIC=set(RULES)-SYMBOLIC
MAX_PATHS=2048; MAX_BYTES=65536
class Invalid(Exception):pass
class Budget(Exception):pass
def need(ok):
    if not ok:raise Invalid('invalid obligation or receipt')
def var(s):return isinstance(s,str) and s in ('?x','?y','?z','?r','?u','?v')
def arity(s):return 0 if var(s) else ARITY.get(s,-1)
def pack(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(pack(x).encode()).hexdigest()
def unique(pairs):
    d={}
    for k,v in pairs:
        need(k not in d);d[k]=v
    return d

def graph(g):
    need(type(g) is list and 0<len(g)<=20)
    for row in g:
        need(type(row) is list and len(row)==2 and type(row[0]) is str and type(row[1]) is list and arity(row[0])==len(row[1]))
        need(all(type(i) is int and 0<=i<len(g) for i in row[1]))
    done=set();active=set()
    def walk(v):
        need(v not in active)
        if v in done:return
        active.add(v)
        for c in g[v][1]:walk(c)
        active.remove(v);done.add(v)
    walk(0);need(len(done)==len(g));return g

def view(g,root=0):
    """Independent occurrence oracle; each path carries its source row ID and label."""
    out={}
    def walk(v,p):
        if len(out)>=MAX_PATHS:raise Budget()
        op,cs=g[v];out[p]=(op,v)
        for j,c in enumerate(cs):walk(c,p+(j,))
    walk(root,());return out

def signature(g):
    return {p:op for p,(op,v) in view(g).items()}
def same_view(a,b):
    if set(a)!=set(b):return False
    f={};rev={}
    for p,(op,v) in a.items():
        op2,w=b[p]
        if op!=op2 or f.setdefault(v,w)!=w or rev.setdefault(w,v)!=v:return False
    return True

def term(g,v=0):
    # Bounded by occurrence expansion limit, checked before recursive construction.
    view(g,v)
    def rec(i):return (g[i][0],*(rec(j) for j in g[i][1]))
    return rec(v)
def term_ok(t):
    need(type(t) in (tuple,list) and len(t)>0 and type(t[0]) is str and arity(t[0])==len(t)-1)
    return tuple([t[0],*(term_ok(c) for c in t[1:])])
def variables(t):return {t[0]} if var(t[0]) else set().union(*(variables(c) for c in t[1:]))
def substitute(t,s):return s.get(t[0],t) if var(t[0]) else (t[0],*(substitute(c,s) for c in t[1:]))

def unifier(equations):
    """Equation elimination with occurs check, composed idempotent output."""
    todo=list(equations);s={}
    while todo:
        a,b=todo.pop()
        a,b=substitute(a,s),substitute(b,s)
        if a==b:continue
        if var(b[0]) and not var(a[0]):a,b=b,a
        if var(a[0]):
            x=a[0]
            if x in variables(b):return None
            s={k:substitute(v,{x:b}) for k,v in s.items()};s[x]=b
        elif a[0]!=b[0]:return None
        else:todo.extend(zip(a[1:],b[1:]))
    return s

def factors(general,specific,vs):
    """One common substitution maps general images to specific images on vs."""
    bind={}
    def rec(a,b):
        if var(a[0]):return bind.setdefault(a[0],b)==b
        return a[0]==b[0] and len(a)==len(b) and all(rec(x,y) for x,y in zip(a[1:],b[1:]))
    return all(rec(general.get(x,(x,)),specific.get(x,(x,))) for x in sorted(vs))

def eval_tree(t,env):
    if t[0] in ('0','1'):return Fraction(int(t[0]))
    if t[0] in ('x','y'):return Fraction(env[t[0]])
    a,b=(eval_tree(c,env) for c in t[1:])
    if a is None or b is None:return None
    if t[0]=='div':return None if b==0 else a/b
    if t[0]=='add':return a+b
    if t[0]=='mul':return a*b
    if t[0]=='sub':return a-b
    raise Invalid('operator outside arithmetic interpretation')

def proper_expected(g,v,name,env):
    need(type(v) is int and 0<=v<len(g) and name in RULES)
    lhs,rhs=RULES[name];binding={}
    def match(i,t):
        if var(t[0]):need(binding.setdefault(t[0],i)==i);return
        need(g[i][0]==t[0]);
        for c,s in zip(g[i][1],t[1:]):match(c,s)
    match(v,lhs)
    if name in ARITHMETIC:
        need(all(op in {'x','y','0','1','add','mul','sub','div'} for op,cs in g))
        need(type(env) is dict and set(env)=={'x','y'} and all(type(z) is int and -1<=z<=1 for z in env.values()))
        val=eval_tree(term(g,binding['?r']),env)
        if name=='mul-zero':need(val is not None)
        if name=='div-self':need(val is not None and val!=0)
    else:need(env is None and all(op in {'a','b','f','g','eq','true'} or var(op) for op,cs in g))
    before=view(g);out={}
    # Independent tree-position construction: tags encode exact sharing of old rows
    # and fresh RHS occurrences. Replacement happens at every path in redex fiber.
    def emit(p,op,tag):
        if len(out)>=MAX_PATHS:raise Budget()
        out[p]=(op,tag)
    def old(i,p,replace=True):
        if i==v and replace:
            if name=='mul-zero':old(g[v][1][0],p,False)
            else:new(rhs,p,())
            return
        op,cs=g[i];emit(p,op,('old',i))
        for k,c in enumerate(cs):old(c,p+(k,),replace)
    def new(t,p,rp):
        if var(t[0]):old(binding[t[0]],p,False);return
        emit(p,t[0],('fresh',rp))
        for k,c in enumerate(t[1:]):new(c,p+(k,),rp+(k,))
    old(0,())
    return out, binding, [list(p) for p,(op,i) in before.items() if i==v]

def asjson(g):return [[op,list(cs)] for op,cs in g]
def generate(g,v,rule,env):
    if rule in ARITHMETIC:
        h=p1.rewrite(tuple((op,tuple(cs)) for op,cs in g),0,v,rule,{k:Fraction(x) for k,x in env.items()})
        return None if h is None else asjson(h[0])
    # P2 uses ?x as its rule variable; graph variable labels allowed for this test generator.
    for x in ('?x','?y','?z','?r','?u','?v'):p2.A[x]=0
    h=p2.step(tuple((op,tuple(cs)) for op,cs in g),v,rule)
    return None if h is None else asjson(h)

def morph(g,h):
    # Path correspondence, independently of P2 direct pointer traversal.
    a,b=view(g),view(h);need(set(a)==set(b));m={}
    for p,(op,i) in a.items():
        op2,j=b[p];need(op==op2 and m.setdefault(i,j)==j)
    need(len(m)==len(g) and len(set(m.values()))==len(h))
    return [m[i] for i in range(len(g))]

def make_obligation(g,rule,env=None,mode='P'):
    return {'profile':'SG06-P3-v0','before':g,'rule':rule,'env':env,'mode':mode}
def receipt(ob,v=None,h=None):
    g=ob['before'];r=ob['rule']
    if r in ('collapse','copy'):
        m=morph(g,h) if r=='collapse' else morph(h,g)
        return {'digest':digest(ob),'after':h,'map':m}
    h=generate(g,v,r,ob['env']) if h is None else h
    if h is None:return None
    # Producer uses its own graph matcher, not proper_expected, for binding.
    pat=RULES[r][0];b={}
    def scan(i,t):
        if var(t[0]):b[t[0]]=i
        else:
            for k,c in enumerate(t[1:]):scan(g[i][1][k],c)
    scan(v,pat)
    paths=[list(p) for p,i in p1.paths(tuple((op,tuple(cs)) for op,cs in g),0).items() if i==v]
    return {'digest':digest(ob),'after':h,'redex':v,'binding':b,'paths':paths}

def verify(ob,raw):
    try:
        if len(raw.encode())>MAX_BYTES:raise Budget()
        r=json.loads(raw,object_pairs_hook=unique,parse_constant=lambda _:need(False))
        need(type(ob) is dict and set(ob)=={'profile','before','rule','env','mode'} and ob['profile']=='SG06-P3-v0')
        need(type(r) is dict and r.get('digest')==digest(ob));g=graph(ob['before']);h=graph(r['after']);name=ob['rule'];mode=ob['mode']
        need(mode in ('P','PC','PK','PB'))
        if name in ('collapse','copy'):
            need(set(r)=={'digest','after','map'} and ob['env'] is None)
            need(type(r['map']) is list and all(type(i) is int for i in r['map']))
            if name=='collapse':need(mode in ('PC','PB') and len(g)>len(h) and r['map']==morph(g,h))
            else:need(mode in ('PK','PB') and len(h)>len(g) and r['map']==morph(h,g))
        else:
            need(set(r)=={'digest','after','redex','binding','paths'})
            e,b,paths=proper_expected(g,r['redex'],name,ob['env'])
            need(type(r['binding']) is dict and all(type(i) is int for i in r['binding'].values()) and r['binding']==b)
            need(type(r['paths']) is list and all(type(p) is list and all(type(i) is int for i in p) for p in r['paths']) and r['paths']==paths)
            need(same_view(e,view(h)))
            if name in ARITHMETIC:need(eval_tree(term(g),ob['env'])==eval_tree(term(h),ob['env']))
        return 'VERIFIED'
    except Budget:return 'UNKNOWN_BUDGET'
    except (Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError,AttributeError):return 'REJECTED'

def instantiate(g,s):
    """Producer: per original variable vertex a disjoint tree for the image."""
    rows=[];m={}
    def fresh(t):
        i=len(rows);rows.append(None);rows[i]=[t[0],[fresh(c) for c in t[1:]]];return i
    def walk(i):
        if i in m:return m[i]
        op,cs=g[i]
        if op in s:m[i]=fresh(s[op]);return m[i]
        k=len(rows);m[i]=k;rows.append(None);rows[k]=[op,[walk(c) for c in cs]];return k
    need(walk(0)==0);return graph(rows)

def instance_expected(g,s):
    out={}
    for p,(op,i) in view(g).items():
        if op in s:
            def emit(t,q):
                if len(out)>=MAX_PATHS:raise Budget()
                out[p+q]=(t[0],('sub',i,q))
                for j,c in enumerate(t[1:]):emit(c,q+(j,))
            emit(s[op],())
        else:out[p]=(op,('old',i))
    return out

def narrow_verify(g,v,name,s,inst,collapsed,after):
    """Singleton, fresh ?r rule, finite-tree image, arbitrary valid collapse.
    MGU comparison with elimination reference; not general source narrowing.
    """
    try:
        graph(g);graph(inst);graph(collapsed);graph(after)
        need(name in SYMBOLIC and type(v) is int and 0<=v<len(g) and not var(g[v][0]))
        need(all(op!='?r' for op,cs in g))
        l,r=RULES[name];t=term(g,v);vs=variables(t)|variables(l)
        need(type(s) is dict and set(s)<=vs);s={x:term_ok(a) for x,a in s.items()}
        need(all(variables(a)<=vs and x not in variables(a) for x,a in s.items()))
        need(all(substitute(a,s)==a for a in s.values()))
        ref=unifier([(t,l)]);need(ref is not None and substitute(t,s)==substitute(l,s))
        need(factors(ref,s,vs) and factors(s,ref,vs))
        need(same_view(instance_expected(g,s),view(inst)))
        m=morph(inst,collapsed)
        # Original nonvariable v keeps all its occurrence paths after substitution.
        original=[p for p,(_,i) in view(g).items() if i==v]
        vp=view(inst)[original[0]][1];w=m[vp]
        need(all(view(inst)[p][1]==vp for p in original))
        need([i for i,j in enumerate(m) if j==w]==[vp])
        e,_,_=proper_expected(collapsed,w,name,None);need(same_view(e,view(after)))
        return 'VERIFIED'
    except Budget:return 'UNKNOWN_BUDGET'
    except (Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError,AttributeError):return 'REJECTED'

def tree_graph(t):
    rows=[]
    def rec(a):
        i=len(rows);rows.append(None);rows[i]=[a[0],[rec(c) for c in a[1:]]];return i
    rec(t);return graph(rows)
def fullcollapse(g):
    rows=[];keys={};memo={}
    def rec(i):
        if i in memo:return memo[i]
        op,cs=g[i];k=(op,tuple(rec(c) for c in cs))
        if k not in keys:keys[k]=len(rows);rows.append(k)
        memo[i]=keys[k];return memo[i]
    rr=rec(0);return asjson(p2.canon(rows,rr))

# Restricted, binder-free, local-reference OpenMath XML profile. Not a standard parser.
NS='{http://www.openmath.org/OpenMath}'
CD='http://www.openmath.org/cd'
SYMS={'plus':'add','times':'mul','divide':'div','minus':'sub'}
def decode_om(xml):
    if len(xml.encode())>MAX_BYTES:raise Budget()
    need('<!' not in xml)  # DTD/entities/comments outside chosen profile
    root=ET.fromstring(xml);need(root.tag==NS+'OMOBJ' and len(root)==1)
    need(set(root.attrib)<={'version','cdbase'} and root.get('version')=='2.0')
    ids={}
    for e in root.iter():
        need(e.get('cdbase',CD)==CD and not (e.tail or '').strip())
        if 'id' in e.attrib:
            k=e.attrib['id'];need(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.-]*',k) is not None and k not in ids);ids[k]=e
    rows=[];memo={};active=set()
    def walk(e):
        need(e not in active)
        if e in memo:return memo[e]
        active.add(e)
        tag=e.tag;attrs=set(e.attrib)
        if tag==NS+'OMR':
            need(attrs=={'href'} and not len(e) and not (e.text or '').strip())
            h=e.get('href');need(h.startswith('#') and h[1:] in ids)
            i=walk(ids[h[1:]])
        else:
            if len(rows)>=20:raise Budget()
            i=len(rows);rows.append(None)
            if tag==NS+'OMA':
                need(attrs<={'id','cdbase'} and len(e)==3 and not (e.text or '').strip())
                h=e[0];need(h.tag==NS+'OMS' and set(h.attrib)<={'cd','name','cdbase'} and not len(h) and not (h.text or '').strip())
                need(h.get('cd')=='arith1' and h.get('name') in SYMS)
                op=SYMS[h.get('name')];cs=[walk(c) for c in list(e)[1:]]
            elif tag==NS+'OMV':
                need(attrs<={'id','name'} and not len(e) and not (e.text or '').strip() and e.get('name') in ('x','y'))
                op=e.get('name');cs=[]
            elif tag==NS+'OMI':
                need(attrs<={'id'} and not len(e) and (e.text or '').strip() in ('0','1'))
                op=e.text.strip();cs=[]
            else:raise Invalid('unsupported OpenMath profile')
            rows[i]=[op,cs]
        memo[e]=i;active.remove(e);return i
    need(walk(root[0])==0);return graph(rows)

def encode_om(g):
    graph(g);root=ET.Element(NS+'OMOBJ',{'version':'2.0','cdbase':CD});seen=set();inv={v:k for k,v in SYMS.items()}
    def rec(i):
        if i in seen:return ET.Element(NS+'OMR',{'href':f'#v{i}'})
        seen.add(i);op,cs=g[i]
        if op in inv:
            e=ET.Element(NS+'OMA',{'id':f'v{i}'});ET.SubElement(e,NS+'OMS',{'cd':'arith1','name':inv[op]});e.extend(rec(c) for c in cs)
        elif op in ('x','y'):e=ET.Element(NS+'OMV',{'id':f'v{i}','name':op})
        elif op in ('0','1'):e=ET.Element(NS+'OMI',{'id':f'v{i}'});e.text=op
        else:raise Invalid('outside codec')
        return e
    root.append(rec(0));return ET.tostring(root,encoding='unicode')

def run():
    counts=Counter();stats=Counter();mut=[]
    def ck(k,b):
        if not b:raise AssertionError(k)
        counts[k]+=1
    # F01-F04: enumerate same P1 DAG population through n=3, all 9 valuations.
    for n in range(1,4):
        for rows,root in p1.enumerate_dags(n):
            g=asjson(p1.canonical(rows,root));stats['arithmetic_dags']+=1
            ck('F12-scientific-codec',same_view(view(g),view(decode_om(encode_om(g)))))
            for x,y in it.product(range(-1,2),repeat=2):
                env={'x':x,'y':y}
                for v in range(len(g)):
                    for rule in sorted(ARITHMETIC):
                        ob=make_obligation(g,rule,env);r=receipt(ob,v)
                        try:proper_expected(g,v,rule,env);admitted=True
                        except Invalid:admitted=False
                        ck('F01-guard-match',admitted==(r is not None))
                        if r is not None:
                            stats['arithmetic_receipts']+=1;ck('F02-exact-replay',verify(ob,pack(r))=='VERIFIED')
    # F03: each sharing pair in eight existing P2 lattices, both modes.
    a=('a',);b=('b',);f=lambda x:('f',x);g=lambda x,y:('g',x,y)
    ts=[g(a,a),g(f(a),f(a)),g(g(a,a),g(a,a)),('F',f(a),f(a),f(a)),g(g(a,b),g(b,a)),('eq',f(a),f(a)),('F',a,b,a),g(f(a),f(b))]
    # F not a P3 signature operator; retain six P1/P2 templates, use six binary lattices.
    for t in (t for t in ts if t[0]!='F'):
        items=p2.lattice(t)[2]
        for _,rawg in items:
            gg=asjson(rawg)
            for _,rawh in items:
                hh=asjson(rawh)
                if len(gg)>len(hh) and p2.morph(rawg,rawh) is not None:
                    for u,v,rule,mode in [(gg,hh,'collapse','PC'),(hh,gg,'copy','PK')]:
                        ob=make_obligation(u,rule,mode=mode);r=receipt(ob,h=v);stats['administrative_receipts']+=1
                        ck('F03-administrative',verify(ob,pack(r))=='VERIFIED')
            for v in range(len(gg)):
                for rule in sorted(SYMBOLIC):
                    ob=make_obligation(gg,rule);r=receipt(ob,v)
                    if r is not None:stats['symbolic_receipts']+=1;ck('F04-symbolic',verify(ob,pack(r))=='VERIFIED')
    # F05: unifier independently tested against all ground assignments over small domain.
    X=('?x',);Y=('?y',);R=('?r',)
    terms=[a,b,X,Y,f(a),f(b),f(X),f(Y),g(X,X),g(X,Y),g(a,b),g(Y,X)]
    vals=[a,b,f(a),f(b),g(a,a),g(a,b),g(b,a),g(b,b)]
    for l,r in it.product(terms,repeat=2):
        s=unifier([(l,r)]);vs=variables(l)|variables(r);stats['unification_pairs']+=1
        if s is not None:ck('F05-unifier-sound',substitute(l,s)==substitute(r,s));stats['unifiable']+=1
        for vv in it.product(vals,repeat=len(vs)):
            ground=dict(zip(sorted(vs),vv));sol=substitute(l,ground)==substitute(r,ground)
            ck('F06-bounded-factor',sol==(s is not None and factors(s,ground,vs)))
    # F07: explicit singleton narrowing proof eq(x,y) -> true; MGU x=y=r.
    inp=tree_graph(('eq',X,Y));s={'?x':R,'?y':R};inst=instantiate(inp,s);collapsed=fullcollapse(inst);after=generate(collapsed,0,'eq',None)
    ck('F07-narrowing',narrow_verify(inp,0,'eq',s,inst,collapsed,after)=='VERIFIED')
    # Equal variables without collapse remain distinct graph rows. Separate substitution test.
    ck('F07-narrowing',generate(inst,0,'eq',None) is None)
    ck('F07-narrowing',narrow_verify(inp,0,'eq',{'?x':a,'?y':a,'?r':a},instantiate(inp,{'?x':a,'?y':a,'?r':a}),fullcollapse(instantiate(inp,{'?x':a,'?y':a,'?r':a})),[['true',[]]])=='REJECTED')
    ck('F07-narrowing',unifier([(X,f(X))]) is None)
    # F08: multi-step solution f(x)=?g(a,a), first dup, then unify equality.
    inp2=tree_graph(('eq',f(X),g(a,a)));v=1;s2={'?x':R};inst2=instantiate(inp2,s2)
    after2=generate(inst2,v,'dup',None)
    ck('F08-narrowing-chain',narrow_verify(inp2,v,'dup',s2,inst2,inst2,after2)=='VERIFIED')
    # Alpha-rename the residual ?r to ?u before using fresh rule variable ?r.
    renamed=[[('?u' if op=='?r' else op),cs] for op,cs in after2]
    s3={'?u':a,'?r':g(a,a)};inst3=instantiate(renamed,s3);co3=fullcollapse(inst3);end=generate(co3,0,'eq',None)
    ck('F08-narrowing-chain',narrow_verify(renamed,0,'eq',s3,inst3,co3,end)=='VERIFIED')
    ck('F08-narrowing-chain',substitute(substitute(substitute(X,s2),{'?r':('?u',)}),s3)==a)
    ck('F08-narrowing-chain',term(end)==('true',))
    # F09: exact structural replay rejects equivalent but differently shared graph.
    ob=make_obligation(tree_graph(f(a)),'dup');r=receipt(ob,0)
    ck('F09-structure-not-value',verify(ob,pack(r))=='VERIFIED')
    bad=copy.deepcopy(r);bad['after']=tree_graph(g(a,a));ck('F09-structure-not-value',verify(ob,pack(bad))=='REJECTED')
    # F10: named adversarial mutations, exact instance binding, no-op administrative.
    for label,fn in [
        ('wrong-digest',lambda q:q.update(digest='0'*64)),('wrong-redex',lambda q:q.update(redex=1)),('bool-redex',lambda q:q.update(redex=False)),
        ('wrong-binding',lambda q:q.update(binding={'?r':0})),('bool-binding',lambda q:q.update(binding={'?r':True})),('missing-path',lambda q:q.update(paths=[])),
        ('extra-field',lambda q:q.update(extra=1)),('wrong-result',lambda q:q.update(after=[['a',[]]])),('cycle',lambda q:q.update(after=[['f',[0]]])),
        ('unreachable-row',lambda q:q['after'].append(['a',[]])),('bool-child',lambda q:q['after'][0][1].__setitem__(0,True)),('arity',lambda q:q['after'][0][1].pop()),
        ('missing-result',lambda q:q.pop('after')),('noninteger-child',lambda q:q['after'][0][1].__setitem__(0,1.0)),('partial-sharing',lambda q:q.update(after=tree_graph(g(a,a))))]:
        q=copy.deepcopy(r);fn(q);ck('F10-adversarial',verify(ob,pack(q))=='REJECTED');mut.append(label)
    for label,raw in [('duplicate-key',pack(r)[:-1]+',"redex":0}'),('truncated',pack(r)[:-1]),('nan',pack(r).replace('"redex":0','"redex":NaN'))]:
        ck('F10-adversarial',verify(ob,raw)=='REJECTED');mut.append(label)
    changed=copy.deepcopy(ob);changed['rule']='ab';ck('F10-adversarial',verify(changed,pack(r))=='REJECTED');mut.append('obligation-changed')
    q=make_obligation(tree_graph(g(a,a)),'collapse',mode='PC');c=receipt(q,h=fullcollapse(q['before']))
    bad=copy.deepcopy(c);bad['map']=[0,1,0];ck('F10-adversarial',verify(q,pack(bad))=='REJECTED');mut.append('wrong-collapse-map')
    bad=copy.deepcopy(q);bad['mode']='P';badrec=copy.deepcopy(c);badrec['digest']=digest(bad);ck('F10-adversarial',verify(bad,pack(badrec))=='REJECTED');mut.append('unauthorized-collapse')
    no=receipt(q,h=q['before']);ck('F10-adversarial',verify(q,pack(no))=='REJECTED');mut.append('no-op-collapse')
    # F11: budgets and valuation-specific binding (not universal identity).
    ck('F11-budget',verify(ob,' '*MAX_BYTES+pack(r))=='UNKNOWN_BUDGET')
    large=[['g',[i+1,i+1]] for i in range(19)]+[['a',[]]]
    huge=make_obligation(large,'ab');fake={'digest':digest(huge),'after':large,'redex':19,'binding':{},'paths':[]}
    ck('F11-budget',verify(huge,pack(fake))=='UNKNOWN_BUDGET')
    d=[['div',[1,1]],['x',[]]];ob1=make_obligation(d,'div-self',{'x':1,'y':0});r1=receipt(ob1,0)
    ck('F12-valuation-binding',verify(ob1,pack(r1))=='VERIFIED')
    ob0=make_obligation(d,'div-self',{'x':0,'y':0});forged=copy.deepcopy(r1);forged['digest']=digest(ob0)
    ck('F12-valuation-binding',verify(ob0,pack(forged))=='REJECTED')
    om='<OMOBJ xmlns="http://www.openmath.org/OpenMath" version="2.0">%s</OMOBJ>'
    ref='<OMA><OMS cd="arith1" name="times"/><OMV id="u" name="x"/><OMR href="#u"/></OMA>'
    explicit='<OMA><OMS cd="arith1" name="times"/><OMV name="x"/><OMV name="x"/></OMA>'
    shared=decode_om(om%ref);unshared=decode_om(om%explicit)
    ck('F12-scientific-codec',term(shared)==term(unshared) and len(shared)==2 and len(unshared)==3)
    badxml=[ref.replace('#u','#missing'),ref.replace('#u','https://example.org/x'),ref.replace('id="u"','id="u" cdbase="https://example.org/cd"'),ref.replace('cd="arith1"','cd="other"'),
      ref.replace('<OMA>','<OMA id="u">'), '<OMA id="self"><OMS cd="arith1" name="plus"/><OMI>1</OMI><OMR href="#self"/></OMA>',
      '<OMBIND><OMS cd="fns1" name="lambda"/><OMBVAR><OMV name="x"/></OMBVAR><OMV name="x"/></OMBIND>',
      '<OMATTR><OMATP/><OMV name="x"/></OMATTR>',ref.replace('<OMV id="u" name="x"/>','<OMI id="u">2</OMI>')]
    for bxml in badxml:
        try:decode_om(om%bxml);failed=False
        except (Invalid,Budget,ET.ParseError):failed=True
        ck('F12-scientific-codec',failed)
    return {'status':'PASS','profile':'SG06-P3-v0','assertions':sum(counts.values()),'families':dict(sorted(counts.items())),**stats,'mutations_rejected':mut,'narrowing_example':{'goal':'eq(f(?x),g(a,a))','solution':{'?x':'a'},'proper_narrowing_steps':2,'alpha_rename':'?r -> ?u'},'limits':'12 numbered families; six reused templates, separate profiles; graph states <=20 vertices; bounded occurrence views <=2048; restricted local-reference OpenMath profile; no arbitrary narrowing search, full source proof, symbolic arithmetic guards, standards conformance, production adapter or total resource bound'}
if __name__=='__main__':
    out=run();data=json.dumps(out,indent=2,sort_keys=True)+'\n';print(data,end='')
    if len(sys.argv)>1:open(sys.argv[1],'w').write(data)
