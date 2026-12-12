"""SG04 P3: restricted occurrence-level Beta replay, not a full native calculus.
Run: python SG04_P3_replay.py [results.json]. Standard library only.
Source figures 15–22 encoded manually; verifier computes exact permitted deltas.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib, json, sys, platform

# Rows: (id,kind,owner,...); area owner is parent, root owner None.
# segment: no extra fields; spot: predicate, ordered tuple of segment IDs;
# join: two same-area IDs; cross: parent segment, local segment.
SIG={'P':1,'Q':1,'T':1,'R':2}
LIMITS={'areas':8,'segments':8,'spots':8,'connectors':10,'depth':4,'domain':4,'trace_steps':32}
class Reject(ValueError): pass

def need(ok,msg):
    if not ok: raise Reject(msg)

def index(state):
    need(type(state) is tuple,'state tuple')
    d={}
    lengths={'area':3,'seg':3,'spot':5,'join':5,'cross':5}
    for r in state:
        need(type(r) is tuple and len(r)>=3,'row shape')
        i,k,a,*z=r
        need(type(i) is str and bool(i) and i not in d,'unique ID')
        need(type(k) is str and k in lengths and len(r)==lengths[k],'row kind/arity')
        need(a is None or type(a) is str,'owner')
        if k=='spot':
            need(type(z[0]) is str and z[0] in SIG and type(z[1]) is tuple and len(z[1])==SIG[z[0]],'predicate/arity')
            need(all(type(v) is str for v in z[1]),'peg IDs')
        if k in ('join','cross'):need(all(type(v) is str for v in z),'connector IDs')
        d[i]=r
    need(d.get('r')==('r','area',None),'root')
    kinds=Counter(r[1] for r in state)
    need(kinds['area']<=8 and kinds['seg']<=8 and kinds['spot']<=8 and kinds['join']+kinds['cross']<=10,'size bound')
    areas={i:r[2] for i,r in d.items() if r[1]=='area'}
    seg={i:r[2] for i,r in d.items() if r[1]=='seg'}
    dep={'r':0}
    for a in areas:
        if a=='r':continue
        cur=a;seen=set()
        while cur!='r':
            need(cur in areas and cur not in seen,'containment tree');seen.add(cur);cur=areas[cur]
        dep[a]=len(seen);need(dep[a]<=4,'depth bound')
    for i,k,a,*z in state:
        if i=='r':continue
        need(a in areas,'missing area')
        if k=='spot':need(all(v in seg and seg[v]==a for v in z[1]),'peg locality')
        if k=='join':need(all(v in seg and seg[v]==a for v in z),'join locality')
        if k=='cross':need(a!='r' and z[0] in seg and z[1] in seg and seg[z[0]]==areas[a] and seg[z[1]]==a,'cross locality')
    return d,areas,seg,dep

def descendants(a,areas):
    out={a}
    while True:
        nxt=out|{i for i,p in areas.items() if p in out}
        if nxt==out:return out
        out=nxt

def cc(start,edges):
    result={start}
    while True:
        q=result|{v for u,v in edges if u in result}|{u for u,v in edges if v in result}
        if q==result:return q
        result=q

def verify(before,after,rule,witness):
    """Independent exact-delta verifier. Witnesses authorize only the named edit.
    No truth-table fallback. State order ignored; occurrence IDs retained.
    """
    d,areas,seg,depth=index(before); e,*_=index(after)
    need(type(witness) is dict,'witness type')
    exp=dict(d)
    def schema(*keys):need(set(witness)==set(keys),'witness fields')
    def row(i,k):need(type(i) is str and i in d and d[i][1]==k,'missing/wrong witness occurrence');return d[i]
    def fresh(i):need(type(i) is str and bool(i) and i not in d and i not in exp,'fresh ID')
    def subtree(a):
        aa=descendants(a,areas)
        return {i:r for i,r in d.items() if i in aa or r[2] in aa}
    if rule=='iterate_closed_cut':
        schema('source','target','map');s,t,mp=(witness[x] for x in ('source','target','map'))
        src=row(s,'area');row(t,'area');need(s!='r','source cut')
        need(t in descendants(src[2],areas) and t not in descendants(s,areas),'iteration scope')
        sub=subtree(s);need(type(mp) is dict and set(mp)==set(sub),'complete copy map')
        need(all(type(v) is str and v and v not in d for v in mp.values()) and len(set(mp.values()))==len(mp),'fresh copy map')
        for i,k,a,*z in sub.values():
            own=t if i==s else mp[a]
            if k=='spot':args=(z[0],tuple(mp[x] for x in z[1]))
            elif k in ('join','cross'):
                need(all(x in mp for x in z),'not a closed subtree');args=tuple(mp[x] for x in z)
            else:args=()
            exp[mp[i]]=(mp[i],k,own,*args)
    elif rule=='erase_cut':
        schema('cut');a=witness['cut'];r=row(a,'area');need(a!='r' and depth[r[2]]%2==0,'erase parity')
        for i in subtree(a):del exp[i]
    elif rule=='extend':
        schema('source','child','segment','cross');s,a,t,c=(witness[k] for k in ('source','child','segment','cross'))
        sr=row(s,'seg');ar=row(a,'area');need(ar[2]==sr[2] and depth[sr[2]]%2==0,'extension scope/parity')
        fresh(t);exp[t]=(t,'seg',a);fresh(c);exp[c]=(c,'cross',a,s,t)
    elif rule=='join_odd':
        schema('id','left','right');j,x,y=(witness[k] for k in ('id','left','right'));a=row(x,'seg')[2]
        need(row(y,'seg')[2]==a and depth[a]%2==1 and x!=y,'join locality/parity');fresh(j);exp[j]=(j,'join',a,x,y)
    elif rule=='deiterate_spot':
        schema('source','copy');s,t=(witness[k] for k in ('source','copy'));u=row(s,'spot');v=row(t,'spot')
        need(s!=t and u[3]==v[3] and v[2] in descendants(u[2],areas),'predicate/scope mismatch')
        chain={v[2]};a=v[2]
        while a!='r':a=areas[a];chain.add(a)
        edges=[(r[3],r[4]) for r in before if r[1] in ('join','cross') and r[2] in chain]
        need(all(y in cc(x,edges) for x,y in zip(u[4],v[4])),'peg identity not justified')
        del exp[t]
    elif rule=='collapse':
        schema('middle');m=witness['middle'];p=row(m,'area')[2];need(m!='r','root collapse')
        kids=[a for a,pa in areas.items() if pa==m];need(len(kids)==1 and not any(r[1]=='spot' and r[2]==m for r in before),'middle content')
        i=kids[0];trans={};pending={x for x,a in seg.items() if a==m};edges=[(r[3],r[4]) for r in before if r[1]=='join' and r[2]==m]
        while pending:
            K=cc(min(pending),edges);pending-=K
            pins={r[3] for r in before if r[1]=='cross' and r[2]==m and r[4] in K}
            need(len(pins)==1,'middle not single anchored');trans.update(dict.fromkeys(K,next(iter(pins))))
        for k,r in d.items():
            _,kind,a,*z=r
            if k in (m,i) or a==m:del exp[k]
            elif a==i:
                if kind=='cross':exp[k]=(k,'join',p,trans[z[0]],z[1])
                else:exp[k]=(k,kind,p,*z)
    elif rule=='erase_spot':
        schema('spot');r=row(witness['spot'],'spot');need(depth[r[2]]%2==0,'erase parity');del exp[r[0]]
    else:raise Reject('unsupported rule')
    need(exp==e,'exact edit frame mismatch')
    return True

def replay(states,steps,premise,goal,budget=32):
    try:
        need(type(states) is tuple and type(steps) is tuple and len(states)==len(steps)+1 and states,'trace shape')
        need(type(budget) is int and 0<=budget<=32,'budget')
        initial,*_=index(states[0]);premisemap,*_=index(premise);goalmap,*_=index(goal)
        need(initial==premisemap,'premise mismatch');seen=set(initial)
        for j,(rule,w) in enumerate(steps):
            if j>=budget:return {'status':'UNKNOWN_BUDGET','checked':j}
            verify(states[j],states[j+1],rule,w)
            b,*_=index(states[j]);a,*_=index(states[j+1]);new=set(a)-set(b)
            need(not(new&seen),'historical ID reuse');seen|=new
        end,*_=index(states[-1]);need(end==goalmap,'goal mismatch')
        return {'status':'VERIFIED','checked':len(steps)}
    except (Reject,TypeError,KeyError,IndexError,ValueError) as e:return {'status':'REJECTED','reason':str(e)}

# Manually transcribed intermediate figures. P=man Q=animal T=mortal.
root=('r','area',None)
left=(('a','area','r'),('b','area','a'),('x','seg','a'),('y','seg','b'),('p','spot','a','P',('x',)),('q','spot','b','Q',('y',)),('xy','cross','b','x','y'))
right=(('s','area','r'),('t','area','s'),('u','seg','s'),('v','seg','t'),('q0','spot','s','Q',('u',)),('m0','spot','t','T',('v',)),('uv','cross','t','u','v'))
copy=(('c','area','b'),('d','area','c'),('z','seg','c'),('w','seg','d'),('q1','spot','c','Q',('z',)),('m1','spot','d','T',('w',)),('zw','cross','d','z','w'))
f15=(root,)+left+right
f16=f15+copy
f17=(root,)+left+copy
f18=f17+(('h','seg','c'),('yh','cross','c','y','h'))
f19=f18+(('hz','join','c','h','z'),)
f20=tuple(r for r in f19 if r[0]!='q1')
f21=(root,)+left+(('w','seg','b'),('m1','spot','b','T',('w',)),('zw','join','b','y','w'))
f22=tuple(r for r in f21 if r[0]!='q')
STATES=(f15,f16,f17,f18,f19,f20,f21,f22)
STEPS=(('iterate_closed_cut',{'source':'s','target':'b','map':dict(zip([r[0] for r in right],[r[0] for r in copy]))}),('erase_cut',{'cut':'s'}),('extend',{'source':'y','child':'c','segment':'h','cross':'yh'}),('join_odd',{'id':'hz','left':'h','right':'z'}),('deiterate_spot',{'source':'q','copy':'q1'}),('collapse',{'middle':'c'}),('erase_spot',{'spot':'q'}))

# Independent semantic evaluator: direct finite valuation search; not used in replay.
def truth(state,n,M):
    d,areas,seg,_=index(state);need(1<=n<=4,'domain')
    S={a:[x for x,p in seg.items() if p==a] for a in areas}
    atoms={a:[r for r in state if r[1]=='spot' and r[2]==a] for a in areas}
    edges={a:[r[3:] for r in state if r[1] in ('join','cross') and r[2]==a] for a in areas}
    kids={a:[b for b,p in areas.items() if p==a] for a in areas}
    def ev(a,outer):
        for values in product(range(n),repeat=len(S[a])):
            e=outer|dict(zip(S[a],values))
            if any(e[x]!=e[y] for x,y in edges[a]):continue
            if any(tuple(e[x] for x in r[4]) not in M[r[3]] for r in atoms[a]):continue
            if any(ev(b,e) for b in kids[a]):continue
            return True
        return False
    return ev('r',{})

def powers(n):
    return [frozenset(i for i in range(n) if mask>>i&1) for mask in range(1<<n)]
def model(n,p,q,t):return {k:{(i,) for i in v} for k,v in zip(('P','Q','T'),(p,q,t))}|{'R':set()}

checks=Counter();witnesses={};models=0;adversarial={}
def ck(k,v,ctx=None):
    assert v,(k,ctx);checks[k]+=1

def reject_case(name,b,a,r,w):
    try:verify(b,a,r,w)
    except (Reject,TypeError,KeyError,ValueError) as e:ck('adversarial',True);adversarial[name]=str(e);return
    raise AssertionError(('admitted',name))

def replace(state,i,new):return tuple(new if r[0]==i else r for r in state)

for j,(rule,w) in enumerate(STEPS):
    ck('exact_steps',verify(STATES[j],STATES[j+1],rule,w));ck('storage_order',verify(tuple(reversed(STATES[j])),tuple(reversed(STATES[j+1])),rule,w))
    reject_case('extra_occurrence_step_'+str(j+1),STATES[j],STATES[j+1]+(('extra','seg','r'),),rule,w)
    reject_case('forged_witness_step_'+str(j+1),STATES[j],STATES[j+1],rule,w|{'extra':True})
ck('trace',replay(STATES,STEPS,f15,f22)=={'status':'VERIFIED','checked':7})
for b in range(7):ck('budget',replay(STATES,STEPS,f15,f22,b)=={'status':'UNKNOWN_BUDGET','checked':b})
ck('trace',replay(STATES,STEPS,f15,f21)['status']=='REJECTED')
ck('trace',replay(STATES,STEPS,f16,f22)['status']=='REJECTED')
ck('trace',replay((f22,),(),f15,f22)['status']=='REJECTED')
ck('trace',replay(STATES[:3]+(f19,)+STATES[4:],STEPS,f15,f22)['status']=='REJECTED')
# A closed cut copy placed inside itself is inadmissible even if truth happens to agree.
reject_case('self_copy',f15,f16,'iterate_closed_cut',STEPS[0][1]|{'target':'t'})
reject_case('incomplete_copy_map',f15,f16,'iterate_closed_cut',STEPS[0][1]|{'map':{'s':'c'}})
reject_case('wrong_copy_predicate',f15,replace(f16,'m1',('m1','spot','d','P',('w',))),'iterate_closed_cut',STEPS[0][1])
reject_case('odd_erase',f17,f17,'erase_cut',{'cut':'b'})
reject_case('wrong_extension_parent',f17,f18,'extend',STEPS[2][1]|{'source':'x'})
reject_case('even_join',f21,f21,'join_odd',{'id':'j','left':'y','right':'w'})
reject_case('same_label_wrong_witness',f18,tuple(r for r in f18 if r[0]!='q1'),'deiterate_spot',STEPS[4][1])
reject_case('reverse_source_scope',f19,tuple(r for r in f19 if r[0]!='q'),'deiterate_spot',{'source':'q1','copy':'q'})
reject_case('collapse_extra_spot',f19,f21,'collapse',STEPS[5][1])
reject_case('collapse_unanchored',tuple(r for r in f20 if r[0]!='yh'),f21,'collapse',STEPS[5][1])
reject_case('wrong_collapse_role',f20,replace(f21,'m1',('m1','spot','b','T',('y',))),'collapse',STEPS[5][1]) # semantic equivalent, not exact frame
reject_case('odd_spot_erasure',f21,tuple(r for r in f21 if r[0]!='p'),'erase_spot',{'spot':'p'})
reject_case('wrong_predicate_erased',f21,tuple(r for r in f21 if r[0]!='m1'),'erase_spot',{'spot':'q'})
reject_case('duplicate_ID',f21,f22+(root,),'erase_spot',{'spot':'q'})
reject_case('invalid_crossing',f21,replace(f22,'zw',('zw','cross','b','y','w')),'erase_spot',{'spot':'q'})
# History reuse: valid individually; deleting s, copying a closed cut with ID s later forbidden.
# Reuse deleted s,t,u,v,q0,m0,uv to copy the surviving a/b implication onto root.
# Use a minimal independent pair so the copied subtree remains within bounds.
small=(root,)+left+right; erased=(root,)+left
mp=dict(zip([r[0] for r in left],[r[0] for r in right]))
reused=erased+(('s','area','r'),('t','area','s'),('u','seg','s'),('v','seg','t'),('q0','spot','s','P',('u',)),('m0','spot','t','Q',('v',)),('uv','cross','t','u','v'))
w={'source':'a','target':'r','map':mp}
ck('history',verify(small,erased,'erase_cut',{'cut':'s'}));ck('history',verify(erased,reused,'iterate_closed_cut',w))
ck('history',replay((small,erased,reused),(('erase_cut',{'cut':'s'}),('iterate_closed_cut',w)),small,reused)['status']=='REJECTED')
# Ordered binary peg check, including a valid same-area copy and mismatched argument order.
binbase=(root,('x','seg','r'),('y','seg','r'),('s1','spot','r','R',('x','y')),('s2','spot','r','R',('x','y')))
ck('binary_roles',verify(binbase,binbase[:-1],'deiterate_spot',{'source':'s1','copy':'s2'}))
badbin=replace(binbase,'s2',('s2','spot','r','R',('y','x')))
reject_case('binary_reversed_pegs',badbin,badbin[:-1],'deiterate_spot',{'source':'s1','copy':'s2'})
# Exhaust all three unary extensions through domain four. Independent oracle is set inclusion.
for n in range(1,5):
    for p,q,t in product(powers(n),repeat=3):
        M=model(n,p,q,t);models+=1
        v=[truth(g,n,M) for g in STATES]
        pq=p<=q;qt=q<=t;pt=p<=t
        exp=[pq and qt,pq and qt,pq and (not p or qt),pq and (not p or qt),pq and pt,pq and pt,pq and pt,pt]
        for j in range(8):ck('figure_oracle',v[j]==exp[j],(n,p,q,t,j))
        for j in range(7):
            ck('step_entailment',not v[j] or v[j+1],j)
            if j in (0,2,4,5):ck('reversible_step',v[j]==v[j+1],j)
            elif v[j+1] and not v[j]:witnesses.setdefault('step_'+str(j+1),{'n':n,'P':sorted(p),'Q':sorted(q),'T':sorted(t)})
        ck('syllogism',not v[0] or v[-1])
ck('strict_direction_witnesses',set(witnesses)=={'step_2','step_4','step_7'})
result={'profile':'SG04-BETA-SCOPED-REPLAY-P3-v0','python':platform.python_version(),'limits':LIMITS,'models':models,'figure_model_evaluations':models*8,'assertions':dict(checks),'total_assertions':sum(checks.values()),'strict_direction_countermodels':witnesses,'adversarial_rejections':adversarial,'trace':{'states':STATES,'steps':STEPS,'premise_figure':15,'goal_figure':22,'receipt':replay(STATES,STEPS,f15,f22)},'status':'PASS'}
s=json.dumps(result,indent=2,sort_keys=True)+'\n'
if len(sys.argv)>1:Path(sys.argv[1]).write_text(s,encoding='utf8')
print(s,end='')
