#!/usr/bin/env python3
"""G03.3.4 core correspondence: derive keys from actual typed native rows.
No native execution; reference identities are frozen Git blob hashes.
Usage: python compare_modern_core.py <qualified-artifact.zip>
"""
import base64
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path
import sys
import zipfile

ARTIFACT_SHA='a284f7f3ee30ddcfebe9d2ae4fb5a7971ad2bc4124261712fc8cd41849d0eeaf'
PINS={'actions':'91f74937e9d296bde24142bdc0868f638d967ad7','states':'f4d9b4a7326cc3d37a65a855233656d8bd11fa90','support':'c68692a4c9edaa78fb8644dd4d9c984a67f51817','properties':'930ff557f5e2dbb4035be7659214ddf70f14e634','completion':'7d362ef862ce3152d97277021307be348a9f6919'}

def need(ok,why):
    if not ok: raise ValueError(why)

def dec(x): return base64.b64decode(x,validate=True).decode('utf-8')

def blob(data): return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()

def tsv(rows): return (''.join('\t'.join(r)+'\n' for r in sorted(rows))).encode()

def graph(nodes,edges):
    """Strictly interpret the complete native typed graph; no discarded rows."""
    obj={}; values={}; typ={}
    for id,kind,t,v,f,sym in nodes:
        need(id not in typ and f=='true','node uniqueness/algebra')
        t=dec(t); typ[id]=t
        if kind=='VALUE':
            need(t=='int' and dec(v) in {'1','2','3','4'} and dec(v)==dec(sym),'stored value')
            values[id]=int(dec(v))
        else:
            need(kind=='OBJECT' and t in {'Counter','Proc','Msg'} and v==sym=='-','stored object')
            obj[id]=t
    attrs={}; flags={}; nexts=[]; holds=[]; used=set(); seen=set()
    for no,a,role,label,b in edges:
        label=dec(label); e=(a,role,label,b)
        need(e not in seen and a in obj and b in typ,'edge uniqueness/endpoints');seen.add(e)
        if label in {'nr','count'}:
            need(role=='BINARY' and b in values and a not in attrs and ((label=='count')==(obj[a]=='Counter')),'attribute')
            attrs[a]=values[b];used.add(b)
        elif label in {'leader','follower'}:
            need(role=='FLAG' and a==b and obj[a]=='Proc' and a not in flags,'flag');flags[a]=label
        elif label=='next':
            need(role=='BINARY' and obj[a]==obj.get(b)=='Proc','next');nexts.append((a,b))
        elif label=='has':
            need(role=='BINARY' and obj[a]=='Proc' and obj.get(b)=='Msg','has');holds.append((a,b))
        else: raise ValueError('unknown edge '+label)
    need(set(attrs)==set(obj) and used==set(values) and len(set(values.values()))==len(values),'attribute/value coverage')
    counter=[i for i,t in obj.items() if t=='Counter'];p={i:attrs[i] for i,t in obj.items() if t=='Proc'};m={i:attrs[i] for i,t in obj.items() if t=='Msg'}
    need(len(counter)==1 and attrs[counter[0]]==4,'counter');need(len(set(p.values()))==len(p) and len(set(m.values()))==len(m),'semantic IDs')
    need(set(flags)==set(p),'flag coverage');ps=sorted(p.values());ls=[p[i] for i in flags if flags[i]=='leader'];need(ls==[] or ls==ps[:1],'leader')
    n={(p[a],p[b]) for a,b in nexts};expect=set(zip(ps,ps[1:]));
    if ps and not ls: expect.add((ps[-1],ps[0]))
    need(n==expect and len(n)==len(nexts),'topology')
    h=[0]*4
    for a,b in holds:
        need(h[m[b]-1]==0 and p[a]>=m[b],'holder');h[m[b]-1]=p[a]
    need({i+1 for i,v in enumerate(h) if v}==set(m.values()),'message coverage')
    key=(''.join(map(str,ps)) or '-')+'|'+str(len(ls))+'|'+''.join(map(str,h))
    return key,p,m,(len(ls),len(m),0),typ,attrs,values


def compare(z):
    rows=defaultdict(list)
    for line in z.read('builtin-bfs.log').decode().splitlines():
        a=line.split('\t');rows[a[0]].append(a[1:])
    need(rows['G03.3.3_NATIVE_CLOSED']==[['1081','5406','3816']],'native closure')
    ns=defaultdict(list);es=defaultdict(list)
    for r in rows['N']:ns[tuple(r[:2])].append(r[2:])
    for r in rows['E']:es[tuple(r[:2])].append(r[2:])
    gs={}
    for scope,i,n,e,ok,_ in rows['GRAPH']:
        k=(scope,i);need(k not in gs and ok=='true' and len(ns[k])==int(n) and len(es[k])==int(e),'graph inventory')
        gs[k]=graph(ns[k],es[k])
    need(set(ns)==set(gs) and set(es)==set(gs),'graph coverage')
    states={i:g for (scope,i),g in gs.items() if scope=='state'}
    keys={i:g[0] for i,g in states.items()};need(len(set(keys.values()))==len(keys)==1081,'state key bijection')
    srows={r[0]:r for r in rows['S']};need(set(srows)==set(states),'state flags coverage')
    # Match the complete prime/actual control frame and empty stacks across retained states.
    ctl={tuple(r[9:15]) for r in rows['S']}
    need(len(ctl)==2 and len({(c[0],c[2]) for c in ctl})==1 and all(dec(v)=='[]' for c in ctl for v in c[-2:]),'control projection')
    need(all(('final' in dec(r[12]))==(r[8]=='true') for r in rows['S']),'control final classification')
    maps=defaultdict(list); mv=defaultdict(list)
    for r in rows['MN']:maps[tuple(r[:3])].append(r[3:])
    for r in rows['MV']:mv[tuple(r[:3])].append(r[3:])
    def binding(scope,i,kind,s,rule):
        k=(scope,i,kind);g=states[s];_,p,m,_,typ,attrs,values=g
        match={rk:(hid,dec(t)) for rk,hid,t in maps[k]};need(len(match)==len(maps[k]),'duplicate rule node')
        for rk,(hid,t) in match.items():
            if hid in typ:need(typ[hid]==t,'rule image type')
            else:need(rk=='6' and t=='bool' and mv[k]==[[rk,hid,'Ym9vbA==','dHJ1ZQ==','true','dHJ1ZQ==','dHJ1ZQ==']],'guard')
        if rule=='create-msg':
            need(set(match)=={'1','4'} and p[match['1'][0]]==values[match['4'][0]],'creation match');b=[p[match['1'][0]]]
        elif rule=='del-proc':
            need(set(match)=={'0','1','2'},'deletion match');b=[p[match[j][0]] for j in ('0','1','2')]
        else:
            need(rule in {'forward','discard','leader'} and set(match)=={'0','1','2','3','4','6'},'message match')
            b=[p[match['0'][0]],m[match['1'][0]],p[match['2'][0]]]
            need(values[match['3'][0]]==b[1] and values[match['4'][0]]==b[2],'numeric guard operands')
            need({'forward':b[1]<b[2],'discard':b[1]>b[2],'leader':b[1]==b[2]}[rule],'numeric guard')
        return ','.join(map(str,b))
    direct=[];native=[];q=[];direct_ids=set()
    for pid,s,rule in rows['P']:
        need(pid not in direct_ids,'duplicate proof ID');direct_ids.add(pid)
        direct.append((keys[s],rule,binding('proof',pid,'pattern',s,rule),gs['proof-target',pid][0]))
    for tid,s,t,rule,prop,role,*_ in rows['T']:
        if prop=='true':
            need(role=='FLAG' and s==t and rule in {'hasMsg','hasLeader','twoLeaders'},'property arc');q.append((keys[s],rule,keys[t]))
        else:
            need(role=='BINARY','transformer role');native.append((keys[s],rule,binding('transition',tid,'proof',s,rule),keys[t]))
    need(Counter(native)==Counter(direct) and len(set(direct))==len(direct),'native/direct occurrence correspondence')
    actions=tsv(native);support={(s,r,t) for s,r,b,t in native};need(len(q)==len(set(q)),'property support multiplicity')
    qset=set(q); truth=set(); binding_counts=Counter();proof_counts=Counter()
    for i,g in states.items():
        for name,c in zip(('hasLeader','hasMsg','twoLeaders'),g[3]):
            binding_counts[name]+=c
            if c:truth.add((keys[i],name,keys[i]))
    for s,r,n in rows['Q']:
        proof_counts[r]+=int(n);need(int(n)==int((keys[s],r,keys[s]) in truth),'native property proof truth')
    need(truth==qset,'property truth correspondence')
    initial=keys[rows['BFS_BEGIN'][0][0]];adj=defaultdict(set)
    for s,r,b,t in native:adj[s].add(t)
    dist={initial:0};queue=deque([initial])
    while queue:
        s=queue.popleft()
        for t in adj[s]:
            if t not in dist:dist[t]=dist[s]+1;queue.append(t)
    need(set(dist)==set(keys.values()),'transformer reachability')
    dead={s for s in keys.values() if not adj[s]}
    need(dead=={keys[i] for i,r in srows.items() if r[8]=='true'},'native final vs transformer deadlock')
    completion={(s,'deadlock-completion',s) for s in dead}
    datasets={'actions':actions,'support':tsv(support),'properties':tsv(qset),'completion':tsv(completion)}
    hashes={k:blob(v) for k,v in datasets.items()}
    for k,h in hashes.items():need(h==PINS[k],'frozen '+k+' hash mismatch')
    # State TSV includes a BFS tie-breaking parent chosen by the prior generator;
    # validate exact key/property/depth rows against the reference separately.
    state_projection=tsv((g[0],*(str(v) for v in g[3]),str(dist[g[0]])) for g in states.values())
    need(blob(state_projection)=='49751b94b1ddb2796e44ff0071145569fbdd31ec','frozen state projection')
    return {'status':'PASS_EXACT_NATIVE_CORE_RELATIONS','state_keys':len(states),'direct_and_gts_occurrences':len(native),'labelled_support':len(support),'property_support':len(qset),'deadlock_completion':len(completion),'max_shortest_distance':max(dist.values()),'depth_layers':dict(sorted(Counter(dist.values()).items())),'control_frame_stack_classes':len(ctl),'graph_projections':len(gs),'frozen_relation_git_blobs':hashes,'state_key_property_depth_projection_git_blob':blob(state_projection),'native_property_proofs':dict(proof_counts),'structural_property_bindings':dict(binding_counts),'scope':'Core graph and action projection. Full morphism preservation and property proof quotient mechanism not verified.'}

if __name__=='__main__':
    p=Path(sys.argv[1]);need(hashlib.sha256(p.read_bytes()).hexdigest()==ARTIFACT_SHA,'artifact pin')
    with zipfile.ZipFile(p) as z:
        need(len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None,'ZIP integrity')
        print(json.dumps(compare(z),indent=2,sort_keys=True))
