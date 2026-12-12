"""Fixed four-template SG07 receipt experiment. P1 producer, independent specialized replay.
No external graph library, no repository mutation. Run without python -O.
"""
import json, hashlib, sys, copy
from collections import Counter
from itertools import product, combinations, permutations
from SG07_P1_discriminators import graph, RULES, apply, maps, run
from SG07_P2_independence import actions, independent, run2
PROFILE='SG07-P3-MONIC-DPO-v0'
NAMES=('replace','delete_source','extend','subdivide')
CAP=12; MAX_EDGES=32; MAX_STEPS=8; MAX_BYTES=262144
class Invalid(Exception): pass
class Limit(Exception): pass
def need(b):
    if not b: raise Invalid()
def integer(x): return type(x) is int and 0<=x<2**31
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def pack(g): return {'v':sorted(g.V),'e':[list(x) for x in g.E]}
def unpack(o):
    need(type(o) is dict and set(o)=={'v','e'} and type(o['v']) is list and type(o['e']) is list)
    v=o['v']; e=o['e']; need(all(integer(i) for i in v) and len(v)==len(set(v)))
    if len(v)>CAP or len(e)>MAX_EDGES: raise Limit()
    d={}
    for row in e:
        need(type(row) is list and len(row)==4)
        i,s,t,l=row; need(integer(i) and integer(s) and integer(t) and s in v and t in v and l in ('A','B') and i not in d)
        d[i]=(s,t,l)
    return set(v),d
def state(v,e): return {'v':sorted(v),'e':[[i,*e[i]] for i in sorted(e)]}
def problem(g,gate=False,prior_v=(),prior_e=()):
    return {'profile':PROFILE,'initial':pack(g),'prior_v':sorted(set(prior_v)|g.V),'prior_e':sorted(set(prior_e)|set(g.rows())),'gate':gate,'inventory':list(NAMES)}
def validate_problem(p):
    need(type(p) is dict and set(p)=={'profile','initial','prior_v','prior_e','gate','inventory'} and p['profile']==PROFILE and p['inventory']==list(NAMES) and type(p['gate']) is bool)
    v,e=unpack(p['initial']); hv=p['prior_v'];he=p['prior_e']
    for x in (hv,he): need(type(x) is list and all(integer(i) for i in x) and len(x)==len(set(x)))
    need(v<=set(hv) and set(e)<=set(he));return v,e,set(hv),set(he)
def hasA(e): return any(l=='A' for s,t,l in e.values())
def footprint(v,e,a):
    need(type(a) is list and len(a)==2 and a[0] in NAMES and integer(a[1]))
    r,i=a; need(i in e);s,t,l=e[i];need(l=='A' and s!=t)
    dv={s} if r=='delete_source' else set();de=set() if r=='extend' else {i}
    need(not any(j not in de and (u in dv or w in dv) for j,(u,w,_) in e.items()))
    return {s,t},{i},dv,de
# Checker: explicitly reconstruct the exact context and output for the four fixed spans.
# Producer below uses the P1 DPO implementation, not this function.
def replay_step(v,e,hv,he,events,x,gate):
    need(type(x) is dict and set(x)=={'action','event','new_v','new_e','context','result'})
    a=x['action'];event=x['event'];need(integer(event) and event not in events)
    _,_,dv,de=footprint(v,e,a);r,i=a;s,t,_=e[i]
    nv=x['new_v'];ne=x['new_e'];need(type(nv) is list and type(ne) is list)
    need(all(integer(k) for k in nv+ne) and len(set(nv))==len(nv) and len(set(ne))==len(ne))
    need(not(set(nv)&hv or set(ne)&he))
    need(len(nv)==int(r=='subdivide') and len(ne)=={'replace':1,'delete_source':0,'extend':1,'subdivide':2}[r])
    cv=v-dv;ce={j:row for j,row in e.items() if j not in de}
    need(unpack(x['context'])==(cv,ce))
    out=dict(ce)
    if r in ('replace','extend'):out[ne[0]]=(s,t,'B')
    if r=='subdivide':out[ne[0]]=(s,nv[0],'A');out[ne[1]]=(nv[0],t,'A')
    vv=cv|set(nv);need(unpack(x['result'])==(vv,out))
    if gate:need(hasA(out))
    return vv,out,hv|set(nv),he|set(ne),events|{event}
def load(raw):
    if len(raw.encode())>MAX_BYTES:raise Limit()
    def strict(pairs):
        d={}
        for k,v in pairs:need(k not in d);d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=strict,parse_constant=lambda _: (_ for _ in ()).throw(Invalid()))
def trace(p,steps,budget):
    v,e,hv,he=validate_problem(p);events=set();need(type(steps) is list)
    if len(steps)>MAX_STEPS or len(steps)>budget:raise Limit()
    if p['gate']:need(hasA(e))
    for x in steps:v,e,hv,he,events=replay_step(v,e,hv,he,events,x,p['gate'])
    return state(v,e),hv,he,events
def verify(p,raw,budget=MAX_STEPS):
    try:
        x=load(raw);need(type(x) is dict and set(x)=={'digest','kind','steps'} and x['digest']==digest(p) and x['kind']=='TRACE')
        trace(p,x['steps'],budget);return 'VERIFIED'
    except Limit:return 'UNKNOWN_BUDGET'
    except (Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError,AttributeError):return 'REJECTED'
def step(g,a,event,nv,ne):
    r,i=a;s,t,_=g.rows()[i];rule=RULES[NAMES.index(r)]
    status,z=apply(rule,g,{0:s,1:t},{0:i});assert status=='OK'
    c,h,rn,re,_,_=z
    vr=dict(zip(sorted(h.V-c.V),nv));er=dict(zip(sorted(set(h.rows())-set(c.rows())),ne))
    out=graph([vr.get(k,k) for k in h.V],[(er.get(j,j),vr.get(u,u),vr.get(w,w),l) for j,u,w,l in h.E])
    return out,{'action':a,'event':event,'new_v':nv,'new_e':ne,'context':pack(c),'result':pack(out)}
def allocate(p,a,event):
    # deterministic disjoint event-local reservation; checker only requires freshness.
    v=max(p['prior_v']+[-1])+1+3*event;e=max(p['prior_e']+[-1])+1+3*event
    return ([v] if a[0]=='subdivide' else [],[e+j for j in range({'replace':1,'delete_source':0,'extend':1,'subdivide':2}[a[0]])])
def receipt(p,steps):return canon({'digest':digest(p),'kind':'TRACE','steps':steps})
def enumerate_actions(v,e):
    out=[]
    for r in NAMES:
        for i in sorted(e):
            try:footprint(v,e,[r,i]);out.append([r,i])
            except Invalid:pass
    return out
def conflicts(v,e,a,b):
    m,n,d,f=footprint(v,e,a);p,q,h,k=footprint(v,e,b)
    return [sorted(d&p),sorted(f&q),sorted(h&m),sorted(k&n)]
def cover_verify(p,raw,budget=100000):
    try:
        x=load(raw);need(type(x) is dict and set(x)=={'digest','actions','pairs'} and x['digest']==digest(p) and not p['gate'])
        v,e,_,_=validate_problem(p);aa=enumerate_actions(v,e);need(canon(x['actions'])==canon(aa) and type(x['pairs']) is list)
        expected=list(combinations(range(len(aa)),2))
        if len(expected)>budget:raise Limit()
        need(len(x['pairs'])==len(expected))
        for row,(i,j) in zip(x['pairs'],expected):need(canon(row)==canon([i,j,conflicts(v,e,aa[i],aa[j])]))
        return 'VERIFIED_COVERAGE'
    except Limit:return 'UNKNOWN_BUDGET'
    except (Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError,AttributeError):return 'REJECTED'
def diamond_verify(p,a,b,raw,budget=4):
    """Externally pinned coinitial pair; exact event-local allocation across orders."""
    try:
        d=load(raw);need(type(d) is dict and set(d)=={'digest','forward','reverse'} and d['digest']==digest({'problem':p,'pair':[a,b]}))
        v,e,_,_=validate_problem(p);need(not any(conflicts(v,e,a,b)))
        if budget<4:raise Limit()
        for k,order in [('forward',[(a,0),(b,1)]),('reverse',[(b,1),(a,0)])]:
            steps=d[k];need(type(steps) is list and len(steps)==2)
            for x,(act,event) in zip(steps,order):
                nv,ne=allocate(p,act,event)
                need(canon([x['action'],x['event'],x['new_v'],x['new_e']])==canon([act,event,nv,ne]))
        f=trace(p,d['forward'],2);r=trace(p,d['reverse'],2);need(f==r)
        return 'VERIFIED_DIAMOND'
    except Limit:return 'UNKNOWN_BUDGET'
    except (Invalid,ValueError,TypeError,KeyError,IndexError,RecursionError,AttributeError):return 'REJECTED'
def diamond(p,a,b,f,r):return canon({'digest':digest({'problem':p,'pair':[a,b]}),'forward':f,'reverse':r})

def run3():
    c=Counter();stats=Counter();examples={}
    def ck(k,b):
        if not b:raise AssertionError(k)
        c[k]+=1
    hosts=[]
    for n,labels in [(2,'AB'),(3,'A')]:
        slots=list(product(range(n),range(n),labels));hosts.extend(graph(range(n),[(i,*row) for i,row in enumerate(slots) if bits>>i&1]) for bits in range(1<<len(slots)))
    hosts.extend([graph(range(3),[(0,0,1,'A'),(1,0,1,'A'),(2,2,0,'B')]),graph([0,1],[(0,0,1,'A'),(1,0,0,'B')]),graph([0,1],[(0,0,1,'A')])])
    for g in hosts:
        p=problem(g);aa=actions(g);aa.sort(key=lambda x:(NAMES.index(x[0].name),x[2][0]));acts=[[r.name,e[0]] for r,n,e,z in aa]
        v,e,_,_=validate_problem(p);ck('F01 match census',acts==enumerate_actions(v,e));pairs=[]
        for a in acts:
            h,x=step(g,a,0,*allocate(p,a,0));ck('F02 single receipts',verify(p,receipt(p,[x]))=='VERIFIED')
            pg=problem(g,True);ck('F03 semantic admission', (verify(pg,receipt(pg,[x]))=='VERIFIED')==(hasA(e) and hasA(h.rows())))
        for i,j in combinations(range(len(aa)),2):
            a,b=acts[i],acts[j];_,n,f,(_,_,_,_,dv,de)=aa[i];_,q,r,(_,_,_,_,dw,df)=aa[j]
            # producer uses P1 result footprints, checker reconstructs them independently
            witness=[sorted(dv&set(q.values())),sorted(de&set(r.values())),sorted(dw&set(n.values())),sorted(df&set(f.values()))]
            pairs.append([i,j,witness]);ind=independent(aa[i],aa[j]);ck('F04 conflict classification',ind==not_any(witness));stats['pairs']+=1
            if not ind:stats['conflict']+=1;continue
            stats['independent']+=1
            na,ea=allocate(p,a,0);nb,eb=allocate(p,b,1)
            h,x=step(g,a,0,na,ea);end,y=step(h,b,1,nb,eb)
            jg,z=step(g,b,1,nb,eb);end2,w=step(jg,a,0,na,ea)
            ck('F05 forward history',verify(p,receipt(p,[x,y]))=='VERIFIED');ck('F06 reverse history',verify(p,receipt(p,[z,w]))=='VERIFIED')
            ck('F07 exact event tagged diamond',pack(end)==pack(end2) and diamond_verify(p,a,b,diamond(p,a,b,[x,y],[z,w]))=='VERIFIED_DIAMOND')
            ck('F08 historical survivor frame',g.V-dv-dw<=end.V and all(end.rows()[k]==g.rows()[k] for k in set(g.rows())-de-df))
        cr=canon({'digest':digest(p),'actions':acts,'pairs':pairs});ck('F09 complete pair coverage',cover_verify(p,cr)=='VERIFIED_COVERAGE')
    # History ABA: source-delete highest vertex; a later subdivision could otherwise reuse it.
    g=graph([0,1,2],[(0,2,0,'A'),(1,0,1,'A')]);p=problem(g);a=['delete_source',0];h,x=step(g,a,0,*allocate(p,a,0));b=['subdivide',1];j,y=step(h,b,1,[2],[5,6]);raw=receipt(p,[x,y]);ck('F10 adversarial',verify(p,raw)=='REJECTED');examples['historical_vertex_reuse']='REJECTED'
    g=graph([0,1],[(0,0,1,'A'),(1,0,1,'A')]);p=problem(g);a=['replace',0];b=['replace',1];h,x=step(g,a,0,*allocate(p,a,0));j,y=step(h,b,1,*allocate(p,b,1));raw=receipt(p,[x,y]);pg=problem(g,True)
    ck('F11 semantic and history boundaries',verify(pg,receipt(pg,[x]))=='VERIFIED');h2,z=step(g,b,1,*allocate(p,b,1));ck('F11 semantic and history boundaries',verify(pg,receipt(pg,[z]))=='VERIFIED');ck('F11 semantic and history boundaries',verify(pg,receipt(pg,[x,y]))=='REJECTED');examples['combined_semantic_gate']='REJECTED'
    mutations=[]
    for field,val in [('event',0),('action',['replace',0]),('new_e',[x['new_e'][0]]),('new_v',[7]),('context',pack(g)),('result',pack(h)),('new_e',[True])]:
        xx=copy.deepcopy([x,y]);xx[1][field]=val;mutations.append((field,receipt(p,xx)))
    mutations.extend([('reorder',receipt(p,[y,x])),('splice',receipt(p,[y])),('wrong digest',raw.replace(digest(p),'0'*64)),('duplicate key',raw.replace('"kind":','"kind":"TRACE","kind":',1)),('truncated',raw[:-1]),('extra field',raw[:-1]+',"extra":0}'),('invalid result row',receipt(p,[dict(x,result={'v':[0,1],'e':[[4,0,9,'B']]})]))])
    for name,r in mutations:ck('F10 adversarial',verify(p,r)=='REJECTED')
    # Coverage tampering: omitted pair, omitted action, bogus conflict, duplicate pair.
    aa=enumerate_actions(*unpack(p['initial']));pp=[[i,j,conflicts(*unpack(p['initial']),aa[i],aa[j])] for i,j in combinations(range(len(aa)),2)];cv={'digest':digest(p),'actions':aa,'pairs':pp}
    for mut in ('omit pair','omit action','false witness','duplicate pair','boolean pair index'):
        z=copy.deepcopy(cv)
        if mut=='omit pair':z['pairs'].pop()
        if mut=='omit action':z['actions'].pop()
        if mut=='false witness':z['pairs'][0][2]=[[99],[],[],[]]
        if mut=='duplicate pair':z['pairs'][-1]=z['pairs'][0]
        if mut=='boolean pair index':z['pairs'][0][0]=False
        ck('F10 adversarial',cover_verify(p,canon(z))=='REJECTED')
    # Explicit same-match repeated events (not distinct action keys), with independent event tags.
    a=['extend',0];b=['extend',0];h,x=step(g,a,0,*allocate(p,a,0));j,y=step(h,b,1,*allocate(p,b,1));k,z=step(g,b,1,*allocate(p,b,1));l,w=step(k,a,0,*allocate(p,a,0));dr=diamond(p,a,b,[x,y],[z,w]);ck('F11 semantic and history boundaries',diamond_verify(p,a,b,dr)=='VERIFIED_DIAMOND' and len(j.E)==4)
    for tag in ('swap event','wrong pair','wrong end','drop reverse'):
        z=load(dr)
        if tag=='swap event':z['forward'][0]['event']=1
        if tag=='wrong pair':z['digest']=digest({'problem':p,'pair':[['replace',0],b]})
        if tag=='wrong end':z['reverse'][1]['result']=pack(k)
        if tag=='drop reverse':z['reverse'].pop()
        ck('F10 adversarial',diamond_verify(p,a,b,canon(z))=='REJECTED')
    ck('F12 budget and nonconfluence',diamond_verify(p,a,b,dr,3)=='UNKNOWN_BUDGET')
    # historical edge id reuse after high-id deletion, with fresh current-state result
    gg=graph([0,1,2,3],[(0,0,1,'A'),(5,2,3,'A')]);pg=problem(gg);h,x=step(gg,['delete_source',5],0,[],[]);j,y=step(h,['replace',0],1,[],[5]);ck('F10 adversarial',verify(pg,receipt(pg,[x,y]))=='REJECTED')
    examples['historical_edge_reuse']='REJECTED'
    ck('F12 budget and nonconfluence',verify(p,raw,1)=='UNKNOWN_BUDGET');ck('F12 budget and nonconfluence',cover_verify(p,canon(cv),0)=='UNKNOWN_BUDGET');ck('F12 budget and nonconfluence',verify(p,' '* (MAX_BYTES+1))=='UNKNOWN_BUDGET')
    # Nonjoinable fork with independently enumerated empty successor sets.
    g=graph([0,1],[(0,0,1,'A')]);p=problem(g);h,x=step(g,['replace',0],0,*allocate(p,['replace',0],0));j,y=step(g,['delete_source',0],1,*allocate(p,['delete_source',0],1))
    ck('F12 budget and nonconfluence',verify(p,receipt(p,[x]))==verify(p,receipt(p,[y]))=='VERIFIED' and not enumerate_actions(*unpack(pack(h))) and not enumerate_actions(*unpack(pack(j))) and len(h.V)!=len(j.V));examples['nonconfluent_fork']=[pack(h),pack(j)]
    # Ordinary joinability without strong joinability: replace vs subdivide.
    # Replace is a B-edge normal form. Subdivide then delete original source then replace.
    g=graph([0,1],[(0,0,1,'A')]);p=problem(g)
    h,x=step(g,['replace',0],0,*allocate(p,['replace',0],0))
    j,y=step(g,['subdivide',0],1,*allocate(p,['subdivide',0],1))
    w=y['new_v'][0];first,second=y['new_e'];k,z=step(j,['delete_source',first],2,[],[]);l,q=step(k,['replace',second],3,*allocate(p,['replace',second],3))
    ck('F11 semantic and history boundaries',verify(p,receipt(p,[x]))==verify(p,receipt(p,[y,z,q]))=='VERIFIED' and not enumerate_actions(*unpack(pack(h))) and not enumerate_actions(*unpack(pack(l))) and len(h.V)==len(l.V)==2 and l.rows()[q['new_e'][0]]==(w,1,'B') and 0 not in l.V)
    examples['ordinary_join_loses_persistent_source']={'replace':pack(h),'joined_subdivide':pack(l),'persistent':[0,1]}
    # Independent exhaustive canonical overlap inventory: each of two nonloop L edges
    # is either the very same occurrence or a distinct occurrence with arbitrary endpoints.
    overlaps=set(); checked=0
    for i,r in enumerate(NAMES):
        for s in NAMES[i:]:
            for n in range(2,5):
                for u,v in permutations(range(n),2):
                    if set([0,1,u,v])!=set(range(n)):continue
                    for same in (False,True):
                        if same and (u,v)!=(0,1):continue
                        if same and r==s:continue
                        vv=set(range(n));ee={0:(0,1,'A')}
                        if not same:ee[1]=(u,v,'A')
                        a=[r,0];b=[s,0 if same else 1];checked+=1
                        try:ww=conflicts(vv,ee,a,b)
                        except Invalid:continue
                        if any(ww):
                            order=list(dict.fromkeys([0,1,u,v]));overlaps.add((r,s,tuple(order.index(k) for k in (0,1,u,v)),b[1]))
    ck('F09 complete pair coverage',overlaps=={(r,s,(0,1,0,1),0) for r,s in combinations(NAMES,2)})
    examples['canonical_overlap_candidates']=checked;examples['conflict_overlap_types']=sorted(overlaps)
    return {'status':'PASS','profile':PROFILE,'templates':list(NAMES),'hosts':len(hosts),'assertions':sum(c.values()),'families':dict(c),'pairs':dict(stats),'examples':examples}
def not_any(x):return not any(x)
if __name__=='__main__':
    r=run3();out=json.dumps(r,sort_keys=True,indent=2)+'\n';print(out,end='');
    if len(sys.argv)>1:open(sys.argv[1],'w').write(out)
