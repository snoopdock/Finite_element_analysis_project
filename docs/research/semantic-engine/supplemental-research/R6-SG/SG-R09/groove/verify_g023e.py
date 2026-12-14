#!/usr/bin/env python3
"""G02.3e: structural verification of native built-in BFS evidence (derived from G02.3d)."""
import argparse
import base64
from collections import Counter, defaultdict, deque
import hashlib
import itertools
import json
from pathlib import Path
import re
import zipfile

REFERENCE_BLOB = '502296b81330c12f25c8f73930865018dbff3468'
ACTIVE = {'create-msg','del-proc','discard','discard2','first-proc','forward','leader'}
I = range(1, 5)
PROPS = {'hasLeader', 'hasMsg', 'twoLeaders'}
TRANS = {'create-msg', 'forward', 'discard', 'leader'}

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def dec(s):
    return base64.b64decode(s, validate=True).decode('utf-8')

def enc(s):
    return base64.b64encode(s.encode()).decode()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def maps(s):
    m = re.fullmatch(r'Node map: \{(.*)\}; Edge map: \{(.*?)\}(?: Valuation: \{\})?', dec(s))
    need(m is not None, 'map syntax')
    def pairs(t):
        p = [tuple(x.split('=', 1)) for x in t.split(', ')] if t else []
        need(all(len(x)==2 and all(x) for x in p) and len(dict(p))==len(p), 'map key uniqueness')
        return dict(p)
    return pairs(m[1]), pairs(m[2])

def edge(s):
    m = re.fullmatch(r'(.+?)--(.+?)-->(.+)', s)
    need(m is not None, 'edge syntax')
    return m.groups()

def expected_graph(x):
    b, *owners = x
    n = {'C', *('P'+str(j) for j in I), *('V'+str(j) for j in I)}
    e = {('C','count','V4')}
    for j in I:
        p, m, v = 'P'+str(j), 'M'+str(j), 'V'+str(j)
        e.update({(p,'nr',v),(p,'leader' if b and j==1 else 'follower',p)})
        if not (b and j==4): e.add((p,'next','P'+str(j%4+1)))
        if owners[j-1]:
            n.add(m); e.update({(m,'nr',v),('P'+str(owners[j-1]),'has',m)})
    return n,e

def expected_relation():
    states = set(itertools.product([0,1],[0,1,2,3,4],[0,2,3,4],[0,3,4],[0,4]))
    arcs = set()
    for x in states:
        for j in I:
            y = list(x); o = x[j]
            if not o: r='create-msg'; y[j]=j
            elif o<4: r='forward'; y[j]=o+1
            elif not x[0] and j>1: r='discard'; y[j]=0
            elif not x[0] and j==1: r='leader'; y[j]=0; y[0]=1
            else: continue
            arcs.add((x,r,j,tuple(y)))
    return states,arcs

def verify(log):
    R = defaultdict(list)
    widths = {'BFS_PROFILE':9,'BFS_EVENT':6,'DISCOVER':2,'BFS_STOP':7,'BFS_BEGIN':5,'S':16,'N':7,'E':5,'TYPECHECK':3,'T':10,'W':8,'Q':3,'C':3,'D':4,'BFS_END':4,'G02.3E_NATIVE_CLOSED':2}
    for line in log.splitlines():
        k,*p=line.split('\t'); need(k in widths and len(p)==widths[k], 'record schema '+k); R[k].append(p)
    need(len(R['BFS_PROFILE'])==1 and R['BFS_PROFILE'][0][0]=='5.7.0' and R['BFS_PROFILE'][0][1].startswith('1.8.') and R['BFS_PROFILE'][0][3:]==['true','true','1000','10000','NoStateAcceptor','0'],'runtime/strategy profile')
    need(len(R['BFS_BEGIN'])==1,'begin export')
    start,ns,nt,events,discovered=R['BFS_BEGIN'][0]
    need(0<int(ns)<=1000 and 0<int(nt)<=10000 and events==nt and discovered==ns,'native budgets and census')
    need(R['BFS_STOP']==[['false','false','false','0',ns,nt,'0']] and R['BFS_END']==[[ns,nt,events,discovered]] and R['G02.3E_NATIVE_CLOSED']==[[ns,nt]],'native frontier/closure markers')
    S={p[0]:p[1:] for p in R['S']}
    need(len(S)==len(R['S'])==int(ns) and start in S,'state identity')
    need(R['DISCOVER'][0][1]==start and [int(p[0]) for p in R['DISCOVER']]==list(range(1,int(ns)+1)) and {p[1] for p in R['DISCOVER']}==set(S),'discovery census')
    need(all(p[:7]==['true','true','true','false','false','false','false'] and p[-1]=='false' and dec(p[9])=='c0' and dec(p[11])==dec(p[12])=='[]' and dec(p[10]) in {'c2','c3'} for p in S.values()),'control or status')
    need(len({p[7] for p in S.values()})==1 and len({(p[8],dec(p[10])) for p in S.values()})==2 and len({p[8] for p in S.values()})==2,'control frame identity')
    N=defaultdict(dict); E=defaultdict(set); bynum=defaultdict(dict)
    for s,i,k,t,v,f,name in R['N']:
        t,name=dec(t),dec(name); v=dec(v) if v!='-' else None
        need(s in S and i not in bynum[s] and name not in N[s] and f=='true','node identity or algebra')
        need((k=='VALUE' and t=='int' and v in {'1','2','3','4'} and name=='jint:'+v) or (k=='OBJECT' and t in {'Counter','Proc','Msg'} and v is None),'node type')
        N[s][name]=(k,t,v); bynum[s][i]=name
    for s,a,role,label,b in R['E']:
        need(s in S and a in bynum[s] and b in bynum[s],'edge endpoint')
        label=dec(label); e=(bynum[s][a],label,bynum[s][b])
        need(role==('FLAG' if label in {'leader','follower'} else 'BINARY') and label in {'leader','follower','nr','count','has','next'},'edge role')
        need(e not in E[s],'duplicate edge'); E[s].add(e)
    P={}; sem={}; props={}; semantic_edges={}
    for s in S:
        n,e=N[s],E[s]; vals={k:int(v) for k,(kind,t,v) in n.items() if kind=='VALUE'}
        need(sorted(vals.values())==list(I),'value carrier'); ids={k:'V'+str(v) for k,v in vals.items()}
        for k,(kind,t,v) in n.items():
            if kind=='VALUE': continue
            a=[b for a,l,b in e if a==k and l==('count' if t=='Counter' else 'nr')]
            need(len(a)==1 and a[0] in vals,'attribute incidence'); nr=vals[a[0]]
            if t=='Counter': need(nr==4,'counter'); ids[k]='C'
            else: ids[k]=('P' if t=='Proc' else 'M')+str(nr)
        need(len(set(ids.values()))==len(n),'semantic identity uniqueness')
        se={(ids[a],l,ids[b]) for a,l,b in e}; b=int(('P1','leader','P1') in se); owners=[]
        for j in I:
            m='M'+str(j); a=[p for p,l,t in se if l=='has' and t==m]
            if m in ids.values():
                need(len(a)==1 and a[0] in {'P'+str(k) for k in range(j,5)},'message ownership'); owners.append(int(a[0][1:]))
            else: owners.append(0)
        x=(b,*owners); en,ee=expected_graph(x)
        need(set(ids.values())==en and se==ee and len(se)==len(e),'exact graph carrier')
        P[s]=x; sem[s]=ids; semantic_edges[s]=se; props[s]={'hasLeader':bool(b),'hasMsg':any(owners),'twoLeaders':False}
    need(all(dec(S[s][10])==('c3' if P[s]==(1,4,4,4,4) else 'c2') for s in S),'final control classification')
    states,arcs=expected_relation()
    need(P[start]==(0,0,0,0,0) and set(P.values())==states and len(P)==len(states),'projection bijection')
    need(Counter((s,v) for s,v,_ in R['TYPECHECK'])==Counter((s,'true') for s in S),'type receipts')
    need(Counter((s,r,int(n)) for s,r,n in R['Q'])==Counter((s,r,int(v)) for s,p in props.items() for r,v in p.items()),'query existential receipt')
    need(Counter(tuple(p) for p in R['D'])==Counter((s,r,str((2 if P[s][0] else 4) if r=='del-proc' else 0),'0') for s in S for r in ['del-proc','discard2']),'blocked rule census')
    T={}; actual=set(); loops=set(); adj=defaultdict(set)
    for a,b,r,prop,rule,real,internal,partial,label,key in R['T']:
        need(a in S and b in S and (rule,real,internal,partial)==('true','true','false','false') and dec(key)==r,'transition class')
        need((a,b,r) not in T and r in TRANS|PROPS and prop==str(r in PROPS).lower(),'transition identity or role')
        T[a,b,r]=(label,key); adj[a].add(b)
        if r in PROPS: need(a==b and props[a][r],'property loop'); loops.add((a,r))
        else:
            d=[j for j in I if P[a][j]!=P[b][j]]; need(len(d)==1,'message delta'); actual.add((P[a],r,d[0],P[b]))
    need(actual==arcs and len(T)==len(actual)+len(loops)==int(nt),'exact labelled relation and multiplicity')
    need(loops=={(s,r) for s,p in props.items() for r,v in p.items() if v},'property loop coverage')
    census=Counter((a,r) for a,b,r in T if r in ACTIVE)
    need(Counter(tuple(p) for p in R['C'])==Counter((a,r,str(census[a,r])) for a in S for r in ACTIVE),'direct rule census vs stored transitions')
    apps=Counter(tuple(p[1:]) for p in R['BFS_EVENT']); need([int(p[0]) for p in R['BFS_EVENT']]==list(range(1,int(nt)+1)),'listener event sequence')
    wseen=set(); sym=Counter(); reidentified=0; proofnodes=proofedges=0
    for a,b,r,anchor,step,symmetry,proof,morph in R['W']:
        need((a,b,r) in T and (a,b,r) not in wseen and apps[a,b,r,anchor,step]==1,'listener witness correspondence'); wseen.add((a,b,r)); apps[a,b,r,anchor,step]-=1
        need(symmetry in {'true','false'} and dec(step)==('Step c0--[main.0--'+r+'()->main.0]-> c0' if r in PROPS else 'Step c1--[main.1--'+r+'()->main.0]-> c0'),'control step')
        pn,pe=maps(proof); an,ae=maps(anchor); nm,em=maps(morph)
        need(all(pn.get(k)==v for k,v in an.items()) and all(pe.get(k)==v for k,v in ae.items()),'anchor restriction')
        x,y=P[a],P[b]; sn=sem[a]; tn=sem[b]
        if r=='create-msg':
            j=next(j for j in I if x[j]!=y[j]); bindings={'n1':'P'+str(j),'x4':'V'+str(j)}; pe_keys={'n1--nr-->x4'}
            need(x[j]==0,'global NAC')
        elif r in {'forward','discard','leader'}:
            j=next(j for j in I if x[j]!=y[j]); o=x[j]; k=o%4+1
            bindings={'n0':'P'+str(o),'n1':'M'+str(j),'n2':'P'+str(k),'x5':'V'+str(j),'x6':'V'+str(k)}
            pe_keys={'n0--has-->n1','n0--next-->n2','n1--nr-->x5','n2--nr-->x6'}
            if r in {'forward','leader'}: pe_keys.add('n2--follower-->n2')
            need({'forward':j<k,'discard':j>k,'leader':j==k}[r],'numerical guard')
            need(pn.get('bool:true')=='jbool:true','compiled guard result')
        else:
            bindings={'n0':'P1'} if r=='hasLeader' else {'n0':sn.get(pn.get('n0'),'')}; pe_keys={'n0--leader-->n0'} if r=='hasLeader' else set()
            if r=='hasMsg': need(bindings['n0'].startswith('M'),'message predicate witness')
        need(set(pn)==set(bindings)|({'bool:true'} if r in {'forward','discard','leader'} else set()) and all(sn.get(pn[k])==v for k,v in bindings.items()),'rule-specific proof bindings')
        need(set(pe)==pe_keys,'compiled LHS edge coverage')
        for k,v in pe.items():
            p,l,q=edge(k); ev=edge(v); need(ev in E[a] and ev==(pn[p],l,pn[q]),'proof edge incidence')
        proofnodes+=len(pn); proofedges+=len(pe)
        need(set(nm)<=set(sn) and set(nm.values())<=set(tn) and len(set(nm.values()))==len(nm),'partial node map')
        need(all(sn[k]==tn[v] for k,v in nm.items()),'semantic identity preservation')
        need({sn[k] for k in nm}==set(sn.values())&set(tn.values()),'exact preserved node domain')
        image=set(); domain=set()
        for k,v in em.items():
            e,f=edge(k),edge(v); need(e in E[a] and f in E[b] and e[0] in nm and e[2] in nm and f==(nm[e[0]],e[1],nm[e[2]]),'morphism incidence'); image.add(f); domain.add((sn[e[0]],e[1],sn[e[2]]))
        need(len(image)==len(em) and domain==semantic_edges[a]&semantic_edges[b],'exact preserved edge domain')
        changed=any(k!=v for k,v in nm.items()); need(not changed or symmetry=='true','unmarked reidentification')
        reidentified+=int(changed); sym[r,symmetry]+=1
    need(wseen==set(T) and not any(apps.values()),'witness coverage')
    seen={start}; q=deque([start]); depth={start:0}
    while q:
        a=q.popleft()
        for b in adj[a]:
            if b not in seen: seen.add(b); q.append(b); depth[b]=depth[a]+1
    need(seen==set(S),'native reachability')
    return {'states':len(S),'transformer_arcs':len(actual),'property_loops':len(loops),'witnesses':len(wseen),'proof_nodes':proofnodes,'proof_edges':proofedges,'symmetry':{r+'/'+s:n for (r,s),n in sorted(sym.items())},'reidentified_transitions':reidentified,'max_depth':max(depth.values()),'transformer_deadlock_ids':[s for s in S if P[s]==(1,4,4,4,4)],'listener_events':len(R['BFS_EVENT']),'discovery_events':len(R['DISCOVER']),'direct_rule_censuses':len(R['C']),'native_frontier':0}

def check_reference(path):
    data=path.read_bytes()
    need(hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==REFERENCE_BLOB,'reference blob identity')
    r=json.loads(data); states,arcs=expected_relation()
    key=lambda k: tuple(map(int,k.split(',')))
    need(len(r['states'])==len(states) and {key(x['key']) for x in r['states']}==states,'reference state relation')
    need(len(r['arcs'])==len(arcs) and {(key(x['source']),x['rule'],x['message'],key(x['target'])) for x in r['arcs']}==arcs,'reference arc relation')

def check_bounded(log):
    rows=[x.split('\t') for x in log.splitlines()]
    profiles=[x[1:] for x in rows if x[0]=='BFS_PROFILE']; stops=[x[1:] for x in rows if x[0]=='BFS_STOP']
    need(len(profiles)==len(stops)==1 and profiles[0][-2:]==['AnyStateAcceptor','1'],'bounded acceptor profile')
    p=stops[0]; need(len(p)==7 and p[:3]==['true','false','true'] and int(p[3])>=1 and int(p[6])>0,'bounded run not demonstrably open')
    need(sum(x==['BFS_BOUNDED_REJECTED'] for x in rows)==1 and not any(x[0]=='G02.3E_NATIVE_CLOSED' for x in rows),'bounded closure rejection')
    return {'bound':1,'states':int(p[4]),'transitions':int(p[5]),'open_states':int(p[6])}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('log',type=Path); p.add_argument('bounded',type=Path); p.add_argument('output',type=Path); a=p.parse_args()
    check_reference(Path(__file__).resolve().with_name('historical-strict-dangling-reference-relation.json'))
    negative=check_bounded(a.bounded.read_text()); raw=a.log.read_bytes(); result=verify(raw.decode())
    result.update(status='PASS_BUILTIN_BFS_CLOSURE',raw_log_sha256=sha(raw),bounded_control=negative,reference_blob=REFERENCE_BLOB)
    output=json.dumps(result,indent=2,sort_keys=True)+'\n'; a.output.write_text(output); print(output,end='')

if __name__=='__main__': main()
