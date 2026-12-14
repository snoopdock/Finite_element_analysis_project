#!/usr/bin/env python3
"""G02.4c: pinned archive replay and live CTL evidence checker, stdlib only."""
import argparse
import base64
from collections import Counter, defaultdict, deque
import hashlib
import itertools
import json
from pathlib import Path
import zipfile

HERE = Path(__file__).resolve().parent
ARCHIVE_SHA = '0f6413b92dee25062c5eadac27b224b2a55f04cf95790d8ce403897b922c3ef0'
ARCHIVE_LOG_SHA = 'dc685358a2fbd6f3804cc59d6aa4336ac3e0f4802bdd5fc7ac0167a58dc30623'
REFERENCE_BLOB = '502296b81330c12f25c8f73930865018dbff3468'
CERTIFICATE_BLOB = 'a33635615f95fd853f50b7ea0e41409914c9783f'
CONTRACT_BLOB = '7f8df272b92968d193741980376c969277aab207'
FORMULAS = ['AG !twoLeaders', 'AG EF hasLeader', 'AF hasLeader', 'EG !hasLeader', 'AG (!hasLeader | AG hasLeader)', 'AG (!hasLeader | hasMsg | AX hasMsg)']
ATOMS = ['hasLeader', 'hasMsg', 'twoLeaders']
I = range(1,5)

def need(ok, reason):
    if not ok: raise ValueError(reason)
def dec(s): return base64.b64decode(s,validate=True).decode('utf-8')
def sha(data): return hashlib.sha256(data).hexdigest()
def git_blob(data): return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def pinned_json(name,pin):
    data=(HERE/name).read_bytes();need(git_blob(data)==pin,'frozen input identity: '+name);return json.loads(data)
def key(s):return ','.join(map(str,s))
def records(raw):
    r=defaultdict(list)
    for line in raw.decode().splitlines():
        k,*p=line.split('\t');r[k].append(p)
    return r

def expected_relation():
    S=set(itertools.product([0,1],[0,1,2,3,4],[0,2,3,4],[0,3,4],[0,4]));A=set()
    for s in S:
        for j in I:
            t=list(s);o=s[j]
            if not o:r='create-msg';t[j]=j
            elif o<4:r='forward';t[j]+=1
            elif not s[0] and j>1:r='discard';t[j]=0
            elif not s[0] and j==1:r='leader';t[0]=1;t[j]=0
            else:continue
            A.add((s,r,j,tuple(t)))
    return S,A

def graph_carrier(s):
    b,*owners=s;n={'C',*('P'+str(i) for i in I),*('V'+str(i) for i in I)};e={('C','count','V4')}
    for j,o in enumerate(owners,1):
        p,m,v='P'+str(j),'M'+str(j),'V'+str(j)
        e.update({(p,'nr',v),(p,'leader' if b and j==1 else 'follower',p)})
        if not(b and j==4):e.add((p,'next','P'+str(j%4+1)))
        if o:n.add(m);e.update({(m,'nr',v),('P'+str(o),'has',m)})
    return n,e

def projection(r,states):
    N=defaultdict(dict);E=defaultdict(set)
    for s,i,k,t,v,f,name in r['N']:
        need(s in states and i not in N[s] and f=='true','node identity or algebra');t=dec(t);name=dec(name);v=None if v=='-' else dec(v)
        need((k=='VALUE' and t=='int' and v in {'1','2','3','4'} and name=='jint:'+v) or (k=='OBJECT' and t in {'Proc','Msg','Counter'} and v is None),'node kind');N[s][i]=(k,t,v)
    for s,a,role,label,b in r['E']:
        need(s in states and a in N[s] and b in N[s],'edge endpoint');l=dec(label);e=(a,l,b)
        need(l in {'leader','follower','nr','count','has','next'} and role==('FLAG' if l in {'leader','follower'} else 'BINARY') and e not in E[s],'edge role or duplicate');E[s].add(e)
    P={}
    for s in states:
        ns,es=N[s],E[s];vals={i:int(v) for i,(k,t,v) in ns.items() if k=='VALUE'};need(sorted(vals.values())==list(I),'integer carrier');ids={i:'V'+str(v) for i,v in vals.items()}
        for i,(k,t,v) in ns.items():
            if k=='VALUE':continue
            a=[b for x,l,b in es if x==i and l==('count' if t=='Counter' else 'nr')];need(len(a)==1 and a[0] in vals,'numerical attribute')
            value=vals[a[0]];need(t!='Counter' or value==4,'counter');ids[i]='C' if t=='Counter' else ('P' if t=='Proc' else 'M')+str(value)
        need(len(set(ids.values()))==len(ns),'duplicate semantic identity');edges={(ids[a],l,ids[b]) for a,l,b in es};b=int(('P1','leader','P1') in edges);owners=[]
        for j in I:
            m='M'+str(j);a=[p for p,l,q in edges if l=='has' and q==m]
            if m in ids.values():need(len(a)==1 and a[0] in {'P'+str(i) for i in I},'message ownership');owners.append(int(a[0][1:]))
            else:owners.append(0)
        x=(b,*owners);en,ee=graph_carrier(x);need(en==set(ids.values()) and ee==edges,'exact graph carrier');P[s]=x
    return P

def validate_graph(r,live=False):
    states={p[0] for p in r['S']};need(len(states)==len(r['S']),'state uniqueness');P=projection(r,states);S,A=expected_relation();need(set(P.values())==S and len(P)==len(S),'semantic bijection')
    if live:
        need(r['MODE'] and r['MODE'][0][:2]==['LIVE_GTS','5.7.0'] and r['MODE'][0][2].startswith('1.8.'),'live mode');need(r['CLOSURE']==[['false','false','false','0',str(len(S)),'1164']],'native closure');start,ns,nt=r['MODEL'][0];need(len(r['MODEL'])==1 and int(ns)==len(S) and int(nt)==len(r['T']),'model counts')
        for s,prime,actual,pv,av in r['S']:need(dec(prime)=='c0' and dec(actual)==('c3' if P[s]==(1,4,4,4,4) else 'c2') and dec(pv)==dec(av)=='[]','native control')
    else:
        need(r['BFS_STOP']==[['false','false','false','0','240','1164','0']] and r['G02.3E_NATIVE_CLOSED']==[['240','1164']],'archived closure');start=r['BFS_BEGIN'][0][0]
    need(P[start]==(0,0,0,0,0),'initial projection');actual=set();loops=set();adj=defaultdict(set);role_counts=Counter()
    for t in r['T']:
        if live:a,b,rule,prop,role,label=t;need(role==('FLAG' if prop=='true' else 'BINARY'),'native transition role');role_counts[role]+=1
        else:a,b,rule,prop,rr,real,internal,partial,label,k=t;need([rr,real,internal,partial]==['true','true','false','false'],'archive transition class')
        need(a in P and b in P,'transition endpoints');adj[P[a]].add(P[b]);lab=dec(label);need(lab==rule or lab.startswith(rule+'('),'native label/action correspondence')
        if prop=='true':need(a==b and rule in ATOMS and (P[a],rule) not in loops,'property loop');loops.add((P[a],rule))
        else:
            need(prop=='false','property flag');delta=[j for j in I if P[a][j]!=P[b][j]];need(len(delta)==1,'transformer delta');e=(P[a],rule,delta[0],P[b]);need(e not in actual,'transformer multiplicity');actual.add(e)
    H={s for s in S if s[0]};M={s for s in S if any(s[1:])};L={'hasLeader':H,'hasMsg':M,'twoLeaders':set()};need(actual==A and loops=={(s,p) for p,v in L.items() for s in v},'exact labelled relation');need(len(r['T'])==len(A)+len(loops),'native transition total')
    need(Counter(tuple(x) for x in r['Q'])==Counter((s,p,str(int(P[s] in v))) for s in P for p,v in L.items()),'direct query census')
    reached={P[start]};q=deque(reached)
    while q:
        for t in adj[q.popleft()]:
            if t not in reached:reached.add(t);q.append(t)
    need(reached==S and all(adj[s] for s in S),'total reachable relation')
    return P,start,S,A,L,adj,role_counts

def independent_marks(S,L,adj):
    H=L['hasLeader'];M=L['hasMsg'];U=L['twoLeaders']; pre=lambda x,all_: {s for s in S if (adj[s]<=x if all_ else bool(adj[s]&x))}
    def fixed(x,step):
        for _ in range(len(S)+1):
            y=step(x)
            if y==x:return x
            x=y
        raise ValueError('fixed point bound')
    ef=lambda x:fixed(x,lambda z:x|pre(z,False));af=lambda x:fixed(x,lambda z:x|pre(z,True));ag=lambda x:S-ef(S-x);eg=lambda x:S-af(S-x)
    return {'ATOM-'+p:v for p,v in L.items()}|dict(zip([f'CTL-{i:02d}' for i in range(1,7)],[ag(S-U),ag(ef(H)),af(H),eg(S-H),ag((S-H)|ag(H)),ag((S-H)|M|pre(M,True))]))

def check_frozen(S,A,marks):
    contract=pinned_json('g024a-temporal-contract.json',CONTRACT_BLOB);reference=pinned_json('historical-strict-dangling-reference-relation.json',REFERENCE_BLOB);cert=pinned_json('g024b-temporal-certificates.json',CERTIFICATE_BLOB)
    need({x['key'] for x in reference['states']}=={key(s) for s in S} and len(reference['states'])==len(S),'frozen states');need({(x['source'],x['rule'],x['message'],x['target']) for x in reference['arcs']}=={(key(a),r,j,key(b)) for a,r,j,b in A} and len(reference['arcs'])==len(A),'frozen arcs')
    for i,f in enumerate(FORMULAS,1):
        id=f'CTL-{i:02d}';need(next(x for x in contract['properties'] if x['id']==id)['formula']==f,'formula pin');need(set(cert[id+'/N']['satisfying'])=={key(s) for s in marks[id]},'frozen satisfaction set '+id)

def check_output(raw,P,start,expected,mode):
    r=records(raw);need(r['MODE'] and len(r['MODE'])==1 and r['MODE'][0][:2]==[mode,'5.7.0'] and r['COMPLETE']==[[mode]],'native execution completion');need(r['MODEL']==[[start,str(len(P)),'1164']],'native model identity')
    by=defaultdict(dict)
    for i,s,v in r['MARK']:need(i in expected and s in P and s not in by[i] and v in {'true','false'},'mark schema');by[i][s]=v=='true'
    need(set(by)==set(expected),'mark coverage');out={}
    for i,v in expected.items():
        need(set(by[i])==set(P),'state coverage '+i);actual={P[s] for s,z in by[i].items() if z};need(actual==v,'native marking mismatch '+i);out[i]={'initial':P[start] in actual,'satisfying':len(actual),'semantic_keys':sorted(map(key,actual))}
    formula_by={f'CTL-{i:02d}':f for i,f in enumerate(FORMULAS,1)}|{'ATOM-'+p:p for p in ATOMS};need(Counter(tuple(x) for x in r['VERDICT'])==Counter((i,base64.b64encode(formula_by[i].encode()).decode(),str(v['initial']).lower(),str(v['satisfying'])) for i,v in out.items()),'verdict receipt')
    controls={}
    for f,standard,actual,source,safe,safe_actual in r['BOOL']:
        f,safe=dec(f),dec(safe);need(f not in controls,'duplicate Boolean control');p,op,q=f.split();p=p=='true';q=q=='true';want=(not p or q) if op=='->' else (not q or p) if op=='<-' else p==q;pred=op=='<->' or p or q;need(standard==safe_actual==str(want).lower() and source==str(pred).lower() and actual==source,'Boolean control mismatch');controls[f]={'standard':want,'actual':actual=='true','source_prediction':pred,'safe':safe,'safe_actual':safe_actual=='true'}
    need(set(controls)=={f'{p} {op} {q}' for p in ['false','true'] for q in ['false','true'] for op in ['->','<-','<->']},'truth table coverage');need({dec(x[0]) for x in r['REJECT']}=={'AG (','F hasLeader'} and len(r['REJECT'])==2,'parser rejection');return {'status':'PASS_SCOPED_CTL_'+mode,'java':r['MODE'][0][2],'binary_version':'5.7.0','marks':out,'boolean_controls':controls,'operator_mismatches':sum(x['standard']!=x['actual'] for x in controls.values()),'mark_records':len(r['MARK']),'log_sha256':sha(raw)}

def archived(path):
    need(sha(path.read_bytes())==ARCHIVE_SHA,'archive identity');
    with zipfile.ZipFile(path) as z:
        need(z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==25,'archive integrity');raw=z.read('builtin-bfs.log');need(sha(raw)==ARCHIVE_LOG_SHA,'raw log identity');return records(raw)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['prepare-replay','verify-replay','verify-live']);p.add_argument('input',type=Path);p.add_argument('output',type=Path);p.add_argument('--log',type=Path);a=p.parse_args()
    if a.mode=='prepare-replay':
        r=archived(a.input);P,start,*_=validate_graph(r);a.output.write_text('\n'.join(['START\t'+start]+['S\t'+s for s in sorted(P,key=int)]+['\t'.join(['E',t[0],t[1],t[8]]) for t in r['T']])+'\n');return
    live=a.mode=='verify-live';raw=(a.input if live else a.log).read_bytes();r=records(raw) if live else archived(a.input);P,start,S,A,L,adj,roles=validate_graph(r,live);marks=independent_marks(S,L,adj)
    if live:check_frozen(S,A,marks)
    result=check_output(raw,P,start,marks,'LIVE_GTS' if live else 'ARCHIVE_REPLAY');result.update(states=len(S),transformer_arcs=len(A),native_transitions=len(r['T']),roles=dict(roles),frozen_certificate_checked=live,reference_method='independent Python fixed points on exact semantic relation',scope='live native GTS plus custom Model facade' if live else 'native CTLMarker on reconstructed archived labels; not live GTS or Java8')
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in {'marks','boolean_controls'}},indent=2));print({k:(v['initial'],v['satisfying']) for k,v in result['marks'].items()})
if __name__=='__main__':main()
