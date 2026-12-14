#!/usr/bin/env python3
"""G02.4d: validate native LTL product evidence against exact qualified relation.
No reliance on native result-path completeness or product-state numeric IDs.
"""
import argparse
from collections import Counter, defaultdict, deque
import json
from pathlib import Path
import verify_g024c as v
from g024d_expansion_audit import verify_expansions

HERE=Path(__file__).resolve().parent
SUMMARY='7204faf46624af6c0723572d2bfab79eb4ed43c8'
FORMS=['G !twoLeaders','F hasLeader','GF hasLeader','G (!hasLeader | G hasLeader)','G (!hasLeader | hasMsg | X hasMsg)','G !hasLeader']
need=v.need

def path(out,start,goal,allowed=None):
    seen={start:None};q=deque([start])
    while q:
        u=q.popleft()
        if goal(u):
            es=[]
            while seen[u] is not None:
                e=seen[u];es.append(e);u=e[0]
            return list(reversed(es))
        for e in out[u]:
            w=e[1]
            if w not in seen and (allowed is None or w in allowed):seen[w]=e;q.append(w)
    return None

def accepting_lasso(vertices,edges,start,accepting):
    # Reachable accepting vertex on a nonempty cycle, independent of DFS colours.
    out=defaultdict(list)
    for a,b,r in edges:out[a].append((a,b,r))
    for a in sorted(accepting):
        prefix=path(out,start,lambda x:x==a)
        if prefix is None:continue
        for e in out[a]:
            back=path(out,e[1],lambda x:x==a)
            if back is not None:return {'prefix':prefix,'cycle':[e]+back,'entry':a}
    return None

def verify_product(r,states,start,model_edges,labels,index):
    # model_edges: (native source, native target, rule); includes explicit completion only.
    B={a:b=='true' for a,b in r['B']};need(len(B)==len(r['B']) and B and all(b in ('true','false') for a,b in r['B']),'Buchi locations')
    A={i:(a,b) for i,a,b,_ in r['A']};need(len(A)==len(r['A']) and all(a in B and b in B for a,b in A.values()),'Buchi edges')
    literals=defaultdict(list)
    for i,atom,neg in r['L']:
        need(i in A and atom in labels and neg in ('true','false'),'guard literal');literals[i].append((atom,neg=='true'))
    guards={}
    for s,i,truth in r['G']:
        need(s in states and i in A and truth in ('true','false') and (s,i) not in guards,'guard census identity')
        expected=all((s in labels[atom])!=neg for atom,neg in literals[i]);need((truth=='true')==expected,'Buchi guard truth');guards[s,i]=expected
    need(len(guards)==len(states)*len(A),'guard coverage')
    need(len(r['PRODUCT'])==1,'product stop');root,bstart,n,m,opened,steps,hasnext,interrupted,done,resultsize=r['PRODUCT'][0]
    need(0<len(B)<=100 and len(A)<=1000,'automaton budget');need(interrupted=='false' and hasnext in ('true','false') and done in ('true','false') and 0<int(n)<=10000 and 0<=int(m)<=100000 and 0<=int(steps)<=10000 and bstart in B,'product stop profile')
    P={};closed={}
    for i,s,b,c,col in r['P']:
        need(i not in P and s in states and b in B and c in ('true','false'),'product node');P[i]=(s,b);closed[i]=c=='true'
    need(len(P)==int(n)==len(set(P.values())) and P.get(root)==(start,bstart) and sum(not x for x in closed.values())==int(opened),'product identity and closure')
    # Independent exhaustive synchronized product of exported native automaton and qualified T.
    out=defaultdict(list)
    for e in model_edges:out[e[0]].append(e)
    byloc=defaultdict(list)
    for i,(a,b) in A.items():byloc[a].append((i,b))
    reached={(start,bstart)};q=deque(reached);expected=Counter()
    while q:
        s,b=q.popleft()
        for i,b2 in byloc[b]:
            if guards[s,i]:
                for _,t,rule in out[s]:
                    dst=(t,b2);expected[((s,b),dst,rule)]+=1
                    if dst not in reached:reached.add(dst);q.append(dst)
        need(len(reached)<=10000 and sum(expected.values())<=100000,'reference product cap')
    actual=Counter();observed=[]
    for a,b,rule in r['X']:
        need(a in P and b in P,'product edge endpoint');actual[P[a],P[b],rule]+=1;observed.append((a,b,rule))
    need(len(observed)==int(m) and set(P.values())<=reached,'native product count and carrier subset')
    expansion=verify_expansions(r,P,expected,actual,int(steps),done=='true')
    # Every exported native state must be reachable by observed product edges.
    nativeout=defaultdict(list)
    for e in observed:nativeout[e[0]].append(e)
    seen={root};q=deque(seen)
    while q:
        for _,w,_ in nativeout[q.popleft()]:
            if w not in seen:seen.add(w);q.append(w)
    need(seen==set(P),'native product reachability')
    accepting={i for i,(s,b) in P.items() if B[b]}
    native=accepting_lasso(P,observed,root,accepting)
    entire=accepting_lasso(reached,list(expected),(start,bstart),{p for p in reached if B[p[1]]})
    verdict=done=='false';need(verdict==(entire is None),'native verdict vs exhaustive product')
    rs=r['RS'];rt=r['RT'];need(len(rs)==int(resultsize) and all(int(i)==j and s in states for j,(i,s) in enumerate(rs)),'native result states');need(all(int(i)==j and a in states and b in states and role in ('BINARY','FLAG') for j,(i,a,b,rule,role) in enumerate(rt)),'native result transitions')
    if verdict:
        need(hasnext=='false' and int(opened)==0 and not rs and not rt and native is None and set(P.values())==reached and set(actual)==set(expected),'positive product exhaustion')
    else:
        need(rs and native is not None,'negative native accepting lasso missing')
    return verdict,native,P,{'automaton_locations':len(B),'automaton_edges':len(A),'guard_receipts':len(guards),'native_product_states':len(P),'native_product_edges':len(observed),'native_open':int(opened),'native_steps':int(steps),'complete_product_states':len(reached),'complete_product_edges':sum(expected.values()),'native_result_states':rs,'native_result_transitions':rt,'accepting_locations':sorted(b for b in B if B[b]),'expansion_audit':expansion}

def check_lasso(lasso,P,projection,index):
    def convert(e):
        a,b,rule=e;s=projection[P[a][0]];t=projection[P[b][0]];delta=[i for i in range(1,5) if s[i]!=t[i]]
        need((rule=='@completion' and s==t==(1,4,4,4,4)) or (rule!='@completion' and len(delta)==1),'lasso semantic action')
        return {'source':v.key(s),'target':v.key(t),'rule':rule,'message':delta[0] if delta else None,'product_source':a,'product_target':b,'buchi_source':P[a][1],'buchi_target':P[b][1]}
    prefix=[convert(e) for e in lasso['prefix']];cycle=[convert(e) for e in lasso['cycle']];trace=[e['source'] for e in prefix+cycle+cycle];h=lambda s:s.startswith('1,');msg=lambda s:any(int(x) for x in s.split(',')[1:]);
    if index==1:bad=False # twoLeaders is false on the qualified carrier
    elif index==2:bad=not any(map(h,trace))
    elif index==3:bad=not any(h(e['source']) for e in cycle)
    elif index==4:bad=any(h(s) and any(not h(t) for t in trace[i:]) for i,s in enumerate(trace))
    elif index==5:bad=any(h(e['source']) and not msg(e['source']) and not msg(e['target']) for e in prefix+cycle)
    elif index==6:bad=any(map(h,trace));need(any(e['rule']=='@completion' for e in cycle),'deadlock-completion diagnostic')
    else:raise ValueError('unsupported formula')
    need(bad,'lasso fails independent formula violation test')
    return {'prefix':prefix,'cycle':cycle,'entry':lasso['entry'],'classification':'reconstructed from actual native product edges, not engine-emitted lasso'}

def verify(raw,index):
    r=v.records(raw);P,start,S,A,L,adj,roles=v.validate_graph(r,True);v.check_frozen(S,A,v.independent_marks(S,L,adj));need(roles=={'BINARY':806,'FLAG':358} and r['COMPLETE']==[['LIVE_GTS']],'live role/completion');need(r['FORMULA']==[[str(index),__import__('base64').b64encode(FORMS[index-1].encode()).decode()]],'formula identity');need(len(r['MESSAGE'])==1,'native result message')
    native_edges={(a,b,rule,role) for a,b,rule,prop,role,label in r['T']};need(all((a,b,rule,role) in native_edges for _,a,b,rule,role in r['RT']),'native result transition membership')
    model=[(a,b,rule) for a,b,rule,prop,role,label in r['T'] if role=='BINARY'];by={s for s,_,_ in model};model.extend((s,s,'@completion') for s in P if s not in by)
    need(len(model)==807,'T profile');labels={atom:{s for s,x in P.items() if x in val} for atom,val in L.items()};verdict,lasso,prod,stats=verify_product(r,set(P),start,model,labels,index)
    ref=v.pinned_json('g024b-temporal-summary.json',SUMMARY);expected=ref['evaluations'][f'LTL-{index:02d}/T']['verdict'] if index<=5 else False
    need(verdict==expected,'frozen LTL verdict');witness=check_lasso(lasso,prod,P,index) if lasso else None
    return {'status':'PASS_SCOPED_LTL_FORMULA','formula':FORMS[index-1],'index':index,'diagnostic':index==6,'verdict':verdict,'reference':expected,'log_sha256':v.sha(raw),'role_counts':dict(roles),'stats':stats,'native_product_lasso':witness,'native_message':v.dec(r['MESSAGE'][0][0])}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('index',type=int,choices=range(1,7));p.add_argument('log',type=Path);p.add_argument('output',type=Path);a=p.parse_args();res=verify(a.log.read_bytes(),a.index);a.output.write_text(json.dumps(res,indent=2,sort_keys=True)+'\n');print(json.dumps({k:x for k,x in res.items() if k not in ('native_product_lasso',)},indent=2))
if __name__=='__main__':main()
