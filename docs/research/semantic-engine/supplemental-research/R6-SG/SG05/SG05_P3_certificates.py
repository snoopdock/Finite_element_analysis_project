"""SG05 P3: bounded, fixed named relational RE certificate research.
Generator: bitsets and exhaustive grounding. Checker: separate tuple-set semantics.
No external dependencies. No generic graph cores or production admission.
"""
from itertools import product
from collections import Counter, deque
from pathlib import Path
import hashlib, json, copy, sys, tempfile, subprocess
D=('a','b'); SIG={'A':1,'B':1,'C':1,'R':2,'S':2}
U=tuple((p,*v) for p,k in SIG.items() for v in product(D,repeat=k)); FULL=(1<<len(U))-1
IDX={a:i for i,a in enumerate(U)}
PROFILE='SG05-P3-FIXED-NAMED-CERT-v0'
A=[['A','?x']]; B=[['B','?x']]; C=[['C','?x']]; R=[['R','?x','?y']]; S=[['S','?x','?y']]
class Invalid(Exception): pass
class Cutoff(Exception): pass
def require(b):
    if not b: raise Invalid()
def canonical(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def digest(o): return hashlib.sha256(canonical(o).encode()).hexdigest()
def unique_object(pairs):
    obj={}
    for k,v in pairs:
        require(k not in obj); obj[k]=v
    return obj
def strict_load(s): return json.loads(s,object_pairs_hook=unique_object,parse_constant=lambda s: (_ for _ in ()).throw(Invalid()))
def keys(o,k): require(type(o) is dict and set(o)==set(k.split()))
def validmask(n): require(type(n) is int and 0<=n<=FULL)
def mask(rows): return sum(1<<IDX[tuple(a)] for a in set(map(tuple,rows)))
def unmask(n): return {a for i,a in enumerate(U) if n&(1<<i)}
# Input profile is externally pinned. Domain and atom indexing are versioned constants.
def variables(rows): return sorted({x for a in rows for x in a[1:] if x.startswith('?')})
def validate_rows(rows):
    require(type(rows) is list)
    for a in rows:
        require(type(a) is list and len(a)>0 and all(type(x) is str for x in a))
        require(a[0] in SIG and len(a)==SIG[a[0]]+1)
        require(all(x in D or (x.startswith('?') and len(x)>1 and x[1:].isalnum()) for x in a[1:]))
def validate_problem(p):
    keys(p,'profile initial rules evolution constraints goal');require(p['profile']==PROFILE);validmask(p['initial'])
    require(type(p['rules']) is list and type(p['evolution']) is list and len(p['rules'])+len(p['evolution'])<=6)
    for r in p['rules']+p['evolution']:
        require(type(r) is list and len(r)==2);b,h=r;validate_rows(b);validate_rows(h);require(bool(h) and set(variables(h))<=set(variables(b)))
    require(type(p['constraints']) is list)
    for c in p['constraints']:
        require(type(c) is list and len(c)==3 and c[0] in ('+','-'));validate_rows(c[1]);validate_rows(c[2])
    validate_rows(p['goal'])
def instance(f,r,e,c,q): return {'profile':PROFILE,'initial':f,'rules':r,'evolution':e,'constraints':c,'goal':q}
# Generator only: mask compiler and BFS.
def gen_sub(rows):
    v=variables(rows)
    for vals in product(D,repeat=len(v)): yield dict(zip(v,vals))
def ground(rows,m): return mask([[a[0],*(m.get(t,t) for t in a[1:])] for a in rows])
def compile_rules(r): return [(i,m,ground(b,m),ground(h,m)) for i,(b,h) in enumerate(r) for m in gen_sub(b)]
def le(b,f): return b&f==b
def gen_close(f,gr):
    tr=[]
    while True:
        for i,m,b,h in gr:
            if le(b,f) and not le(h,f):
                tr.append({'rule':i,'binding':m,'delta':h&~f});f|=h;break
        else: return f,tr
def gen_ok(f,cs):
    for typ,b,h in cs:
        for m in gen_sub(b):
            if le(ground(b,m),f):
                found=any(all(n[k]==v for k,v in m.items()) and le(ground(b+h,n),f) for n in gen_sub(b+h))
                if (typ=='+' and not found) or (typ=='-' and found):return False
    return True
def gen_goal(f,q):return next((m for m in gen_sub(q) if le(ground(q,m),f)),None)
def generate(p):
    validate_problem(p);gr=compile_rules(p['rules']);ge=compile_rules(p['evolution']);cs=p['constraints'];q=p['goal']
    start,tr=gen_close(p['initial'],gr);rec={'problem':digest(p),'initial_closure':start,'initial_trace':tr}
    if not gen_ok(start,cs):return dict(rec,kind='INITIAL_INCONSISTENT')
    paths={start:[]};todo=deque([start])
    while todo:
        x=todo.popleft();w=gen_goal(x,q)
        if w is not None:return dict(rec,kind='PATH',path=paths[x],goal_binding=w)
        for i,m,b,h in ge:
            if not le(b,x) or le(h,x):continue
            y,trace=gen_close(x|h,gr)
            if y not in paths and gen_ok(y,cs):
                paths[y]=paths[x]+[{'from':x,'rule':i,'binding':m,'delta':h&~x,'to':y,'closure_trace':trace}];todo.append(y)
    return dict(rec,kind='COVER',states=sorted(paths))
# Checker only: independent tuple-set enumeration and exact replay; no generator calls.
class Meter:
    def __init__(self,limit):self.left=limit;self.used=0
    def tick(self):
        if self.left==0:raise Cutoff()
        self.left-=1;self.used+=1
def substitutions(rows,meter):
    vs=sorted(set(t for row in rows for t in row[1:] if t[0]=='?'))
    for values in product(D,repeat=len(vs)):
        meter.tick();yield dict(zip(vs,values))
def tuples(rows,binding):return {tuple([row[0]]+[binding[t] if t[0]=='?' else t for t in row[1:]]) for row in rows}
def binding_ok(b,rows):
    require(type(b) is dict and set(b)=={t for row in rows for t in row[1:] if t[0]=='?'} and all(type(v) is str and v in D for v in b.values()))
def check_constraints(f,cs,meter):
    for typ,b,h in cs:
        if typ=='-':
            if any(tuples(b+h,m)<=f for m in substitutions(b+h,meter)):return False
        else:
            for m in substitutions(b,meter):
                if tuples(b,m)<=f and not any(all(n[k]==v for k,v in m.items()) and tuples(b+h,n)<=f for n in substitutions(b+h,meter)):return False
    return True
def check_goal(f,q,meter):return any(tuples(q,m)<=f for m in substitutions(q,meter))
def closed(f,r,meter):return all(not tuples(b,m)<=f or tuples(h,m)<=f for b,h in r for m in substitutions(b,meter))
def exact_step(f,r,s,meter):
    meter.tick();i=s['rule'];m=s['binding'];d=s['delta'];validmask(d)
    require(type(i) is int and 0<=i<len(r));b,h=r[i];binding_ok(m,b)
    require(tuples(b,m)<=f);delta=tuples(h,m)-f
    require(bool(delta) and unmask(d)==delta);return f|delta
def check_trace(f,r,trace,target,meter):
    validmask(target);require(type(trace) is list)
    for s in trace:
        keys(s,'rule binding delta');f=exact_step(f,r,s,meter)
    require(f==unmask(target) and closed(f,r,meter));return f
def set_close(f,r,meter):
    f=set(f)
    while True:
        g=set(f)
        for b,h in r:
            for m in substitutions(b,meter):
                if tuples(b,m)<=f:g|=tuples(h,m)
        if f==g:return f
        f=g
def verify(p,raw,budget=1000000,max_bytes=262144):
    meter=Meter(budget)
    try:
        require(type(budget) is int and budget>=0 and type(max_bytes) is int and max_bytes>=0)
        validate_problem(p);require(type(raw) is str)
        if len(raw.encode('utf-8'))>max_bytes:raise Cutoff()
        cert=strict_load(raw);require(type(cert) is dict and cert.get('problem')==digest(p))
        kind=cert.get('kind');base='problem kind initial_closure initial_trace'
        keys(cert,base+{'PATH':' path goal_binding','COVER':' states','INITIAL_INCONSISTENT':''}.get(kind,' invalid'))
        meter.tick();r,e,c,q=(p[k] for k in ('rules','evolution','constraints','goal'))
        x=check_trace(unmask(p['initial']),r,cert['initial_trace'],cert['initial_closure'],meter)
        consistent=check_constraints(x,c,meter)
        if kind=='INITIAL_INCONSISTENT':require(not consistent);return 'VERIFIED_INITIAL_INCONSISTENT',meter.used
        require(consistent)
        if kind=='PATH':
            require(type(cert['path']) is list)
            for s in cert['path']:
                keys(s,'from rule binding delta to closure_trace');validmask(s['from']);require(unmask(s['from'])==x)
                seed=exact_step(x,e,s,meter);x=check_trace(seed,r,s['closure_trace'],s['to'],meter);require(check_constraints(x,c,meter))
            binding_ok(cert['goal_binding'],q);require(tuples(q,cert['goal_binding'])<=x)
            return 'VERIFIED_REACHABLE',meter.used
        require(kind=='COVER' and type(cert['states']) is list)
        for n in cert['states']:validmask(n)
        cover={frozenset(unmask(n)) for n in cert['states']};require(len(cover)==len(cert['states']) and frozenset(x) in cover)
        for f in cover:
            meter.tick();require(closed(f,r,meter) and check_constraints(f,c,meter) and not check_goal(f,q,meter))
            for b,h in e:
                for m in substitutions(b,meter):
                    if tuples(b,m)<=f:
                        y=set_close(f|tuples(h,m),r,meter)
                        if check_constraints(y,c,meter):require(frozenset(y) in cover)
        return 'VERIFIED_UNREACHABLE',meter.used
    except Cutoff:return 'UNKNOWN_BUDGET',meter.used
    except (Invalid,TypeError,ValueError,KeyError,AttributeError,IndexError,RecursionError,OverflowError):return 'REJECTED',meter.used
# Definition-level raw reference: independent of generator/checker state normalization.
# Uses tuple sets and R-prefix BFS; checks consistency on independently computed closure.
def raw_reference(p):
    r,e,c,q=(p[k] for k in ('rules','evolution','constraints','goal'));meter=Meter(10000000)
    def raw_succ(f,rules):
        return {frozenset(f|tuples(h,m)) for b,h in rules for m in substitutions(b,meter) if tuples(b,m)<=f and not tuples(h,m)<=f}
    def prefixes(f):
        seen={f};todo=[f]
        while todo:
            for g in raw_succ(todo.pop(),r)-seen:seen.add(g);todo.append(g)
        return seen
    f=frozenset(unmask(p['initial']));l=set_close(f,r,meter)
    if not check_constraints(l,c,meter):return 'VERIFIED_INITIAL_INCONSISTENT'
    seen={f};todo=[f]
    while todo:
        s=todo.pop()
        if check_goal(set_close(s,r,meter),q,meter):return 'VERIFIED_REACHABLE'
        for pre in prefixes(s):
            for nxt in raw_succ(pre,e)-seen:
                if check_constraints(set_close(nxt,r,meter),c,meter):seen.add(nxt);todo.append(nxt)
    return 'VERIFIED_UNREACHABLE'

def main(output):
    counts=Counter();outcomes=Counter();witness={};max_cover=max_path=max_work=0
    def ck(f,b):
        assert b,f;counts[f]+=1
    def test(p,f='F12',reference=True):
        nonlocal max_cover,max_path,max_work
        cert=generate(p);raw=canonical(cert);v,work=verify(p,raw);expected={'PATH':'VERIFIED_REACHABLE','COVER':'VERIFIED_UNREACHABLE','INITIAL_INCONSISTENT':'VERIFIED_INITIAL_INCONSISTENT'}[cert['kind']]
        ck(f,v==expected)
        if reference:ck(f,v==raw_reference(p))
        ck(f,verify(p,raw)==(v,work));outcomes[v]+=1
        max_cover=max(max_cover,len(cert.get('states',[])));max_path=max(max_path,len(cert.get('path',[])));max_work=max(max_work,work)
        return cert,v,work
    rs=[[],[[A,B]],[[A,B],[B,C]],[[A,B+C]],[[A,B],[B,A]],[[A+B,C]]]
    cs=[[],[['+',A,B]],[['+',A,B],['+',B,C]],[['-',A+B,[]]],[['+',A,B],['-',B+C,[]]]]
    es=[[[C,A+B]],[[C,A],[C,B]],[[B,C]],[[A,C]]]
    for r,c,e,f in product(rs,cs,es,range(64)):test(instance(f,r,e,c,[['C','a']]))
    base_outcomes=dict(outcomes)
    # Same twelve families, targeted binary/repetition and malformed inputs.
    for n in range(16):
        f=n<<6
        test(instance(f,[[R,S]],[],[],[['S','a','b']]),'F01')
        test(instance(f,[[[['R','?x','?x']],A]],[],[],[['A','a']]),'F03')
    for f in range(64):
        test(instance(f,[[A+B,C]],[],[],[['C','?x']]),'F02')
        test(instance(f,[[A,B+C]],[],[],[['B','?x'],['C','?x']]),'F05')
        test(instance(f,[[A,B],[B,C]],[],[],[['C','a']]),'F06')
        test(instance(f,[[A,B]],[],[['+',B,C]],[['C','a']]),'F07')
        test(instance(f,[[A,B]],[],[['-',A+B,[]]],[['B','a']]),'F10')
        test(instance(f,[[A,B],[B,C]],[],[['+',A,B],['+',B,C]],[['C','a']]),'F11')
    for n in range(256):
        f=(n&15)|((n>>4)<<6);test(instance(f,[],[],[['+',A,R+[['B','?y']]]],[['R','a','?y']]),'F09')
    pos=instance(mask([('A','a')]),[[B,C]],[[A,B]],[],[['C','a']]);pc,pv,pw=test(pos,'F08')
    neg=instance(mask([('A','a')]),[],[[A,B]],[],[['C','a']]);nc,nv,nw=test(neg,'F08')
    inc=instance(mask([('A','a')]),[],[],[['+',A,B]],[['A','a']]);ic,iv,iw=test(inc,'F08')
    # Nonreachable but inductive extra state is allowed, exact graph enumeration not required.
    sup=copy.deepcopy(nc);sup['states']+= [mask([('A','a'),('B','a'),('B','b')])];ck('F08',verify(neg,canonical(sup))[0]=='VERIFIED_UNREACHABLE')
    witness['positive']={'instance':pos,'certificate':pc};witness['negative']={'instance':neg,'certificate':nc};witness['initial_inconsistent']={'instance':inc,'certificate':ic};witness['strict_cover']={'instance':neg,'certificate':sup}
    mutations=[]
    def mutate(name,p,cert,fn):
        bad=copy.deepcopy(cert);fn(bad);ck('F08',verify(p,canonical(bad))[0]=='REJECTED');mutations.append(name)
    for name,key,val in [('wrong_digest','problem','0'*64),('wrong_kind','kind','PATHX'),('boolean_initial','initial_closure',True),('wrong_initial','initial_closure',0),('wrong_goal_binding','goal_binding',{'?x':'a'}),('empty_path','path',[])]:mutate(name,pos,pc,lambda b,k=key,v=val:b.__setitem__(k,v))
    for name,k,v in [('wrong_from','from',0),('bool_rule','rule',True),('wrong_rule','rule',9),('wrong_binding','binding',{'?x':'b'}),('missing_binding','binding',{}),('fresh_individual','binding',{'?x':'c'}),('false_delta','delta',0),('bool_delta','delta',True),('wrong_to','to',0),('missing_closure','closure_trace',[])]:mutate(name,pos,pc,lambda b,k=k,v=v:b['path'][0].__setitem__(k,v))
    for name,fn in [('omit_initial',lambda b:b['states'].pop(0)),('omit_successor',lambda b:b['states'].pop()),('duplicate_state',lambda b:b['states'].append(b['states'][0])),('bool_state',lambda b:b['states'].append(True)),('outside_universe',lambda b:b['states'].append(FULL+1)),('goal_in_cover',lambda b:b['states'].append(mask([('C','a')]))),('empty_cover',lambda b:b.__setitem__('states',[]))]:mutate(name,neg,nc,fn)
    # False inconsistency, unsupported closed initial set, unclosed cover and inadmissible cover.
    mutate('false_inconsistent',pos,pc,lambda b:(b.__setitem__('kind','INITIAL_INCONSISTENT'),b.pop('path'),b.pop('goal_binding')))
    mutate('false_consistent',inc,ic,lambda b:(b.__setitem__('kind','COVER'),b.__setitem__('states',[inc['initial']])))
    p=instance(mask([('A','a')]),[[A,B]],[],[],[['C','a']]);cert=generate(p);mutate('unclosed_cover',p,cert,lambda b:b['states'].append(p['initial']))
    p=instance(0,[],[],[['-',A,[]]],[['C','a']]);cert=generate(p);mutate('inadmissible_cover',p,cert,lambda b:b['states'].append(mask([('A','a')])))
    # Multi-step path, group head, empty query, empty ground binding, 64-state cover.
    multi=instance(mask([('A','a')]),[],[[A,B],[B,C]],[],[['C','a']]);mc,mv,mw=test(multi,'F12');ck('F12',len(mc['path'])==2)
    witness['two_step']={'instance':multi,'certificate':mc}
    mutate('spliced_second_step',multi,mc,lambda b:b['path'][1].__setitem__('from',multi['initial']))
    mutate('reordered_path',multi,mc,lambda b:b['path'].reverse())
    group=instance(mask([('C','a')]),[],[[C,A+B]],[['+',A,B],['+',B,A]],[['A','a'],['B','a']]);gc,gv,gw=test(group,'F05')
    mutate('partial_group_head',group,gc,lambda b:b['path'][0].__setitem__('delta',mask([('A','a')])))
    split=instance(group['initial'],[],[[C,A],[C,B]],group['constraints'],group['goal']);sc,sv,sw=test(split,'F12');ck('F12',sv=='VERIFIED_UNREACHABLE' and gv=='VERIFIED_REACHABLE')
    witness['grouped_and_split']={'grouped':group,'split':split,'grouped_certificate':gc,'split_certificate':sc}
    wide=instance(0,[],[[[],[list(a)]] for a in U[:6]],[],[['R','a','b']]);wc,wv,ww=test(wide,'F12');ck('F12',len(wc['states'])==64)
    mutate('omit_deep_state',wide,wc,lambda b:b['states'].remove(63))
    witness['wide_cover']={'instance':wide,'certificate':wc}
    zero=instance(0,[],[],[],[]);zc,zv,zw=test(zero,'F08');ck('F08',zc['path']==[] and zc['goal_binding']=={})
    test(instance(0,[],[],[['-',[],[]]],[]),'F10')
    # Wrong instance: same serialized receipt cannot certify a changed rule/goal.
    for k,v in [('goal',[['A','a']]),('evolution',[]),('initial',0),('constraints',[['-',C,[]]])]:
        p=copy.deepcopy(pos);p[k]=v;ck('F08',verify(p,canonical(pc))[0]=='REJECTED');mutations.append('changed_problem_'+k)
    for name,raw in [('duplicate_json_key',canonical(pc)[:-1]+',"kind":"PATH"}'),('truncated_json',canonical(pc)[:-1]),('nonfinite_json','{"x":NaN}'),('array_json','[]')]:ck('F08',verify(pos,raw)[0]=='REJECTED');mutations.append(name)
    for p,c,w in [(pos,pc,pw),(neg,nc,nw),(inc,ic,iw)]:
        for lim in range(w):ck('F08',verify(p,canonical(c),budget=lim)[0]=='UNKNOWN_BUDGET')
        ck('F08',verify(p,canonical(c),budget=w)[0].startswith('VERIFIED_'))
        ck('F08',verify(p,canonical(c),max_bytes=1)[0]=='UNKNOWN_BUDGET')
    for k,v in [('initial',True),('rules',[[A,[['B','?z']]]]),('rules',[[A,B]]*7),('goal',[['R','a']]),('evolution',[[A,[['B','c']]]])]:
        p=copy.deepcopy(pos);p[k]=v;ck('F04',verify(p,canonical(pc))[0]=='REJECTED')
    assert len(counts)==12
    result={'profile':PROFILE,'status':'PASS','counts':dict(sorted(counts.items())),'total_assertions':sum(counts.values()),'RE_configurations':7680,'outcomes':dict(outcomes),'base_outcomes':base_outcomes,'max_cover_states':max_cover,'max_path_steps':max_path,'max_verifier_ticks':max_work,'mutation_rejections':mutations,'witnesses':witness,'universe_atoms':len(U),'families':len(counts)}
    Path(output).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print({k:v for k,v in result.items() if k!='witnesses'})
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'SG05_P3_results.json')
