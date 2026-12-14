#!/usr/bin/env python3
"""G02.3d: strict verification of the pinned G02.3c textual evidence format."""
import argparse
import base64
from collections import Counter, defaultdict, deque
import hashlib
import itertools
import json
from pathlib import Path
import re
import zipfile

ZIP_SHA = '76eb0973e97671a8e2ec06fc3a050d1180d266d817b37172a74adfd1147e4a85'
LOG_SHA = '0973f176bf6684d67a7f49e802566c81a63097247790a1eb0a3e5e46a8488aa9'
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
    widths = {'PROFILE':8,'APPLY':6,'ROUND':5,'BEGIN_EXPORT':6,'S':16,'N':7,'E':5,'TYPECHECK':3,'T':10,'W':8,'Q':3,'D':4,'END_EXPORT':5,'G02.3C_NATIVE_CLOSED':4}
    for line in log.splitlines():
        k,*p=line.split('\t'); need(k in widths and len(p)==widths[k], 'record schema '+k); R[k].append(p)
    need(len(R['PROFILE'])==1 and R['PROFILE'][0][:2]==['5.7.0','1.8.0_514'] and R['PROFILE'][0][3:]==['true','true','1000','10000','1000'], 'runtime profile')
    need(R['BEGIN_EXPORT']==[['0','240','1164','1164','16','true']] and R['END_EXPORT']==[['240','1164','1164','16','true']] and R['G02.3C_NATIVE_CLOSED']==[['240','1164','1164','16']], 'closure markers')
    S={p[0]:p[1:] for p in R['S']}
    need(len(S)==len(R['S'])==240 and '0' in S,'state identity')
    need(all(p[:7]==['true','true','true','false','false','false','false'] and p[-1]=='false' and p[7]=='0' and dec(p[9])=='c0' and dec(p[11])==dec(p[12])=='[]' and (p[8],dec(p[10])) in {('1','c2'),('2','c3')} for p in S.values()),'control or status')
    need([int(p[0]) for p in R['ROUND']]==list(range(1,17)) and R['ROUND'][-1][1:3]==['240','1164'],'round census')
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
    need(all(S[s][8]==('2' if P[s]==(1,4,4,4,4) else '1') for s in S),'final control classification')
    states,arcs=expected_relation()
    need(P['0']==(0,0,0,0,0) and set(P.values())==states and len(P)==len(states),'projection bijection')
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
    need(actual==arcs and len(T)==len(actual)+len(loops)==1164,'exact labelled relation and multiplicity')
    need(loops=={(s,r) for s,p in props.items() for r,v in p.items() if v},'property loop coverage')
    apps=Counter(tuple(p[1:]) for p in R['APPLY']); need([int(p[0]) for p in R['APPLY']]==list(range(1,1165)),'application sequence')
    wseen=set(); sym=Counter(); reidentified=0; proofnodes=proofedges=0
    for a,b,r,anchor,step,symmetry,proof,morph in R['W']:
        need((a,b,r) in T and (a,b,r) not in wseen and apps[a,b,r,anchor,step]==1,'application witness correspondence'); wseen.add((a,b,r)); apps[a,b,r,anchor,step]-=1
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
    seen={'0'}; q=deque(['0']); depth={'0':0}
    while q:
        a=q.popleft()
        for b in adj[a]:
            if b not in seen: seen.add(b); q.append(b); depth[b]=depth[a]+1
    need(seen==set(S),'native reachability')
    return {'states':len(S),'transformer_arcs':len(actual),'property_loops':len(loops),'witnesses':len(wseen),'proof_nodes':proofnodes,'proof_edges':proofedges,'symmetry':{r+'/'+s:n for (r,s),n in sorted(sym.items())},'reidentified_transitions':reidentified,'max_depth':max(depth.values()),'state239':P['239'],'round_records':len(R['ROUND'])}

def mutations(log):
    rows=log.splitlines(); results={}
    def mutate(name,kind,fn):
        out=rows.copy(); i=next(i for i,l in enumerate(out) if l.startswith(kind+'\t')); p=out[i].split('\t'); out[i]='\t'.join(fn(p))
        try: verify('\n'.join(out))
        except ValueError as exc: results[name]=str(exc)
        else: raise ValueError('mutation survived: '+name)
    def setfield(i,v):
        def f(p): p[i]=v; return p
        return f
    mutate('edge-role corruption','E',setfield(3,'FLAG'))
    mutate('open state','S',setfield(2,'false'))
    mutate('value carrier','N',setfield(6,'false'))
    mutate('wrong rule label','T',setfield(3,'leader'))
    mutate('blocked admission','D',setfield(4,'1'))
    mutate('query multiplicity','Q',setfield(3,'99'))
    def mapedit(index,old,new):
        def f(p):
            s=dec(p[index]); need(old in s,'mutation precondition'); p[index]=enc(s.replace(old,new,1)); return p
        return f
    mutate('wrong proof binding','W',mapedit(7,'x4=jint:3','x4=jint:2'))
    mutate('missing compiled proof edge','W',mapedit(7,'n1--nr-->x4=n3--nr-->jint:3',''))
    mutate('missing preserved edge','W',mapedit(8,'n4--next-->n1=n4--next-->n1, ',''))
    def wrong_guard(p):
        n,e=maps(p[7]); n['bool:true']='jbool:false'
        p[7]=enc('Node map: {'+', '.join(k+'='+v for k,v in n.items())+'}; Edge map: {'+', '.join(k+'='+v for k,v in e.items())+'} Valuation: {}'); return p
    out=rows.copy(); i=next(i for i,l in enumerate(out) if l.startswith('W\t') and l.split('\t')[3]=='forward'); out[i]='\t'.join(wrong_guard(out[i].split('\t')))
    try: verify('\n'.join(out))
    except ValueError as exc: results['false numerical guard']=str(exc)
    else: raise ValueError('mutation survived: false numerical guard')
    mutate('wrong morphism identity','W',mapedit(8,'n1=n1','n1=n2'))
    mutate('wrong control step','W',setfield(5,enc('bad')))
    mutate('application anchor mismatch','APPLY',setfield(5,enc('bad')))
    mutate('closure marker mismatch','END_EXPORT',setfield(1,'239'))
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('artifact',type=Path); p.add_argument('--output',type=Path); a=p.parse_args()
    need(sha(a.artifact.read_bytes())==ZIP_SHA,'pinned artifact digest')
    with zipfile.ZipFile(a.artifact) as z:
        need(len(z.namelist())==len(set(z.namelist()))==24 and z.testzip() is None,'ZIP inventory/CRC')
        raw=z.read('native-exploration.log'); need(sha(raw)==LOG_SHA,'pinned raw log digest')
        r=json.loads(z.read('exploration-receipt.json')); need(r['status']=='PASS_SCOPED_NATIVE_EXPLORATION' and r['run']['GITHUB_RUN_ID']=='49201233593' and r['comparison']==json.loads(z.read('native-comparison.json')) and r['grammar_unchanged_after_exploration'],'receipt consistency')
        need(z.read('grammar-inventory.json')==z.read('grammar-after-inventory.json')==z.read('grammar-after-exploration-inventory.json'),'grammar inventory')
    result=verify(raw.decode()); result.update(status='PASS_SCOPED_STRUCTURAL_CORRESPONDENCE',artifact_sha256=ZIP_SHA,log_sha256=LOG_SHA,mutations=mutations(raw.decode()))
    output=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if a.output: a.output.write_text(output)
    print(output,end='')

if __name__=='__main__': main()
