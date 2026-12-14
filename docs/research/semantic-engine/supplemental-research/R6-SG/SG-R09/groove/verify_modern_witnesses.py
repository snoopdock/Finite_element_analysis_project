#!/usr/bin/env python3
"""G03.3.4b scoped witness verification on the qualified original grammar.
Run with compare_modern_core.py in the same directory. No JVM invocation.
"""
import json, hashlib, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path
from compare_modern_core import ARTIFACT_SHA, compare, graph, dec, need

# Rule-local signatures of the reachable compiled LHS (numbers scoped by rule).
LHS={
 'create-msg':({'1':'Proc','4':'int'}, [('1','nr','4')]),
 'del-proc':({'0':'Proc','1':'Proc','2':'Proc'}, [('0','next','1'),('1','next','2'),('1','follower','1')]),
 'forward':({'0':'Proc','1':'Msg','2':'Proc','3':'int','4':'int','6':'bool'}, [('0','has','1'),('0','next','2'),('2','follower','2'),('1','nr','3'),('2','nr','4')]),
 'discard':({'0':'Proc','1':'Msg','2':'Proc','3':'int','4':'int','6':'bool'}, [('0','has','1'),('0','next','2'),('1','nr','3'),('2','nr','4')]),
 'leader':({'0':'Proc','1':'Msg','2':'Proc','3':'int','4':'int','6':'bool'}, [('0','has','1'),('0','next','2'),('2','follower','2'),('1','nr','3'),('2','nr','4')]),
 'hasMsg':({'0':'Msg'}, []), 'hasLeader':({'0':'Proc'}, [('0','leader','0')])}
ANCHOR={ 'create-msg':({'1','4'},[]), 'del-proc':({'0','1','2'},[]), 'forward':({'0','1','2'},[('0','has','1')]), 'discard':({'1'},[]), 'leader':({'0','1','2'},[('0','next','2'),('2','follower','2')]), 'hasMsg':(set(),[]), 'hasLeader':(set(),[]) }

def verify(z):
    core=compare(z)
    rows=defaultdict(list)
    for line in z.read('builtin-bfs.log').decode().splitlines():
        a=line.split('\t');rows[a[0]].append(a[1:])
    ns=defaultdict(list);es=defaultdict(list)
    for r in rows['N']:ns[tuple(r[:2])].append(r[2:])
    for r in rows['E']:es[tuple(r[:2])].append(r[2:])
    graphs={}
    for k in ns:
        key,p,m,_,typ,attrs,values=graph(ns[k],es[k])
        sem={n:(t,values[n] if t=='int' else attrs[n]) for n,t in typ.items()}
        inv={v:n for n,v in sem.items()};need(len(inv)==len(sem),'semantic node identity')
        edges={ (no,a,dec(label),b):role for no,a,role,label,b in es[k]}
        by_content={(a,l,b):e for e in edges for _,a,l,b in [e]}
        need(len(edges)==len(by_content)==len(es[k]),'edge identity')
        graphs[k]=(key,sem,inv,edges,by_content)
    def grouped(tag,n):
        g=defaultdict(list)
        for r in rows[tag]:g[tuple(r[:n])].append(r[n:])
        return g
    mn=grouped('MN',3);me=grouped('ME',3);mv=grouped('MV',3)
    hn=grouped('HN',2);he=grouped('HE',2);cn=grouped('CN',2)
    p={i:(s,r) for i,s,r in rows['P']};t={r[0]:r[1:] for r in rows['T']}
    counts=Counter();properties=Counter();matches={};direct={};sym=Counter();property_maps={}
    def check_match(k,source,rule,anchor=False):
        _,sem,_,edges,_=source
        nodetypes,triples=LHS[rule]
        if anchor:
            keys,triples=ANCHOR[rule];nodetypes={i:nodetypes[i] for i in keys}
        nodes={i:(v,dec(ty)) for i,v,ty in mn[k]}
        need(len(nodes)==len(mn[k]) and {i:t for i,(v,t) in nodes.items()}==nodetypes,'rule node signature '+str(k))
        for i,(v,ty) in nodes.items():
            if ty=='bool':need(v not in sem and mv[k]==[[i,v,'Ym9vbA==','dHJ1ZQ==','true','dHJ1ZQ==','dHJ1ZQ==']],'guard witness')
            else:need(v in sem and sem[v][0]==ty,'node image type')
        mapped={}
        for e,a,l,b,f,u,h,v in me[k]:
            l=dec(l);h=dec(h);rk=(a,l,b);hk=(f,u,h,v)
            need(rk not in mapped and hk in edges and l==h and u==nodes[a][0] and v==nodes[b][0],'match edge incidence/label')
            need(edges[hk]==('FLAG' if l in {'follower','leader'} else 'BINARY'),'match edge role');mapped[rk]=hk
        need(set(mapped)==set(triples),'match edge signature')
        counts['anchor_maps' if anchor else 'full_pattern_maps']+=1
        counts['match_edge_entries']+=len(mapped)
        return {i:v for i,(v,_) in nodes.items()},mapped
    def effect(rule,n,e,src,dst):
        # Exact erased LHS edges, including implicit incident-edge deletion.
        _,ss,_,se,_=src;_,ds,di,de,dc=dst
        erased=set();removed=set()
        if rule=='del-proc':removed.add(n['1'])
        if rule in {'discard','leader'}:removed.add(n['1'])
        if rule=='forward':erased.add(e['0','has','1'])
        if rule=='leader':erased.update([e['0','next','2'],e['2','follower','2']])
        erased.update(k for k in se if k[1] in removed or k[3] in removed)
        # Value nodes may be garbage collected; surviving values have same sort/value.
        nodemap={a:di[v] for a,v in ss.items() if a not in removed and v in di}
        need({a for a in ss if a not in nodemap and ss[a][0]!='int'}==removed,'removed object domain')
        emap={}
        for k in se:
            if k in erased:continue
            _,a,l,b=k
            need(a in nodemap and b in nodemap,'surviving edge endpoints')
            triple=(nodemap[a],l,nodemap[b]);need(triple in dc,'surviving edge absent');emap[k]=dc[triple]
        return nodemap,emap
    def check_morph(k,src,dst,n,e,rule):
        _,ss,_,se,_=src;_,ds,_,de,_=dst
        nm=dict(hn[k]);need(len(nm)==len(hn[k]) and len(set(nm.values()))==len(nm),'morphism injectivity nodes')
        em={}
        for a,b,l,c,x,y,h,w in he[k]:
            u=(a,b,dec(l),c);v=(x,y,dec(h),w)
            need(u not in em and u in se and v in de and u[2]==v[2] and se[u]==de[v] and nm.get(b)==y and nm.get(c)==w,'morphism edge incidence/label/role');em[u]=v
        need(len(set(em.values()))==len(em),'morphism edge injectivity')
        need(all(a in ss and b in ds and ss[a]==ds[b] for a,b in nm.items()),'morphism semantic identity')
        en,ee=effect(rule,n,e,src,dst)
        need(nm==en and em==ee,'morphism exact surviving domain/image '+str(k))
        counts['morphisms']+=1;counts['morphism_node_entries']+=len(nm);counts['morphism_edge_entries']+=len(em)
        return nm,em
    def binding_key(s,rule,n):
        sem=graphs['state',s][1]
        # discard anchor is message only; full pattern still checked.
        return (s,rule,tuple(sorted((i,sem[v]) for i,v in n.items() if i!='6')))
    for i,(s,rule) in p.items():
        src=graphs['state',s];dst=graphs['proof-target',i]
        n,e=check_match(('proof',i,'pattern'),src,rule)
        nm,em=check_morph(('proof',i),src,dst,n,e,rule)
        expected={a:[nm[n[a]]] for a in ANCHOR[rule][0] if n[a] in nm}
        if rule=='create-msg':
            new=set(dst[2])-set(src[2]);need(new=={('Msg',src[1][n['1']][1])},'created object identity');expected['2']=[dst[2][next(iter(new))]]
        actual={a:json.loads(v) for a,v in cn['proof',i]}
        actual={a:[str(v) for v in vs] for a,vs in actual.items()}
        need(len(actual)==len(cn['proof',i]) and actual==expected,'exact selected comatch')
        counts['comatches']+=1;counts['comatch_entries']+=len(actual)
        key=binding_key(s,rule,n);need(key not in direct,'duplicate direct match binding');direct[key]=(dst,nm,em)
    for i,r in t.items():
        s,u,rule,prop,role,pub,inner,partial,symmetry,*_=r;src=graphs['state',s];dst=graphs['state',u]
        n,e=check_match(('transition',i,'proof'),src,rule)
        an,ae=check_match(('transition',i,'anchor'),src,rule,True)
        need(all(n[a]==b for a,b in an.items()) and all(e[a]==b for a,b in ae.items()),'anchor restriction')
        nm,em=check_morph(('transition',i),src,dst,n,e,rule)
        if prop=='true':
            need(s==u and not an and not ae and all(a==b for a,b in nm.items()) and all(a==b for a,b in em.items()),'property identity witness')
            k=(s,rule);need(k not in property_maps,'duplicate property event');property_maps[k]=n
        else:
            key=binding_key(s,rule,n);need(key in direct and key not in matches,'transition/direct proof bijection');matches[key]=i
            dd,dn,de=direct[key];need(dd[0]==dst[0] and set(dd[2])==set(dst[2]),'collapse node correspondence')
            iso={a:dst[2][v] for a,v in dd[1].items()}
            ie={f:dst[4][iso[a],l,iso[b]] for f in dd[3] for _,a,l,b in [f]}
            need(len(ie)==len(dst[3]) and all(dd[3][a]==dst[3][b] for a,b in ie.items()),'collapse edge isomorphism')
            need({a:iso[b] for a,b in dn.items()}==nm and {a:ie[b] for a,b in de.items()}==em,'morphism commutation under target isomorphism')
            sym[(rule,symmetry)]+=1;counts['collapse_commuting_diagrams']+=1
    need(set(matches)==set(direct),'direct/transition coverage')
    for s,rule,num in rows['Q']:
        src=graphs['state',s];sem=src[1];edges=src[3]
        candidates={i for i,(t,v) in sem.items() if t=='Msg'} if rule=='hasMsg' else {a for _,a,l,b in edges if l=='leader'} if rule=='hasLeader' else set()
        properties[(rule,len(candidates))]+=1
        need(int(num)==int(bool(candidates)),'property proof truth')
        if candidates:
            n,e=check_match(('property',s+'-'+rule+'-0','pattern'),src,rule)
            need(n['0'] in candidates and property_maps[s,rule]['0'] in candidates,'property representative membership')
            counts['property_representatives']+=1;counts['property_representative_agreement']+=int(n==property_maps[s,rule])
        else:need((s,rule) not in property_maps,'false property event')
    return {'status':'PASS_SCOPED_WITNESS_SEMANTICS','counts':dict(sorted(counts.items())), 'symmetry_by_rule':{r+'|'+s:v for (r,s),v in sorted(sym.items())},'property_candidate_histogram':{r+'|'+str(n):v for (r,n),v in sorted(properties.items())},'scope':'Original grammar reachable typed graphs; selected comatch not full RHS map; isomorphism reconstructed from unique semantic IDs, not native internal iso object; source explains relevance pruning, no new native alternative enumeration.'}

if __name__=='__main__':
    path=Path(sys.argv[1]);need(hashlib.sha256(path.read_bytes()).hexdigest()==ARTIFACT_SHA,'artifact pin')
    with zipfile.ZipFile(path) as z:
        need(len(set(z.namelist()))==len(z.namelist()) and z.testzip() is None,'ZIP integrity')
        print(json.dumps(verify(z),indent=2,sort_keys=True))
