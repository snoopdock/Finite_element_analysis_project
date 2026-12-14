#!/usr/bin/env python3
"""Synthetic full-product fixture built from real archive graph and native translator probes.
These are NOT LTLStrategy results. Exercises verifier separately from live search.
"""
import argparse
from collections import defaultdict,deque
from pathlib import Path
import zipfile
import verify_g024c as v
import verify_g024d as l

p=argparse.ArgumentParser(description=__doc__);p.add_argument('ctl_archive',type=Path);p.add_argument('automaton_log',type=Path);a=p.parse_args()
need=v.need
need(v.sha(a.ctl_archive.read_bytes())=='40bf3aa011bf37134c1c2a9abc23f73b10d7913e97b013c79e28c4eb95169af6','CTL archive pin')
with zipfile.ZipFile(a.ctl_archive) as z:
    need(z.testzip() is None,'ZIP CRC');raw=z.read('live-ctl.log')
need(v.sha(raw)=='6f1c36cf536ccba3bdcbc2a5fb22d0870dc2367ab5c811c1b88a543161c61f51','CTL log pin')
r=v.records(raw);P,start,S,A,L,adj,roles=v.validate_graph(r,True)
model=[(x,y,rule) for x,y,rule,prop,role,label in r['T'] if role=='BINARY'];by={s for s,_,_ in model};model.extend((s,s,'@completion') for s in P if s not in by)
labels={atom:{s for s,x in P.items() if x in val} for atom,val in L.items()};pf=v.records(a.automaton_log.read_bytes())
need(pf['PREFLIGHT_COMPLETE']==[['TRANSLATION_AND_GUARDS_ONLY']],'translator marker')
fixtures={}
for i in range(1,7):
    z=defaultdict(list);ix=str(i)
    for tag in ['B','A','L']:z[tag]=[x[1:] for x in pf['PF_'+tag] if x[0]==ix]
    bstart=next(x[1] for x in pf['PF_START'] if x[0]==ix);g={(int(mask),edge):val for fi,mask,edge,val in pf['PF_G'] if fi==ix}
    for s in P:
        mask=sum(1<<j for j,atom in enumerate(v.ATOMS) if s in labels[atom]);z['G'].extend([s,edge,g[mask,edge]] for edge,_,_,_ in z['A'])
    enabled={(s,e) for s,e,t in z['G'] if t=='true'};byloc=defaultdict(list);out=defaultdict(list)
    for e,b,t,_ in z['A']:byloc[b].append((e,t))
    for s,t,rul in model:out[s].append((t,rul))
    seen={(start,bstart):'0'};q=[(start,bstart)];edges=[]
    for s,b in q:
        for e,t in byloc[b]:
            if (s,e) not in enabled:continue
            for dst,rule in out[s]:
                k=(dst,t)
                if k not in seen:seen[k]=str(len(q));q.append(k)
                edges.append((seen[s,b],seen[k],rule))
    z['P']=[[seen[s,b],s,b,'true','0'] for s,b in q];z['X']=[list(e) for e in edges];want=i in (1,4,5)
    z['PRODUCT']=[['0',bstart,str(len(q)),str(len(edges)),'0',str(len(q)),'false','false',str(not want).lower(),str(int(not want))]]
    # Synthetic one-expansion-per-source ledger; not native search chronology.
    es=defaultdict(list)
    for x,y,rule in edges:es[x].append((y,rule))
    inv={ident:pair for pair,ident in seen.items()}
    for k,(s,b) in enumerate(q,1):
        block=es[seen[s,b]]
        z['STEP'].append([str(k),s,b,'false','0',str(len(block)),str(not want and k==len(q)).lower()])
        for target,rule in block:z['APPEND'].append([str(k),*inv[target],rule])
    if not want:z['RS']=[['0',start]] # synthetic dummy receipt, not a native result path
    verdict,w,pp,stats=l.verify_product(z,set(P),start,model,labels,i);need(verdict==want,'preflight reference verdict')
    if w:l.check_lasso(w,pp,P,i)
    print('SYNTHETIC_PRODUCT',i,verdict,len(q),len(edges),'guard_receipts',stats['guard_receipts']);fixtures[i]=z

def reject(name,mutate,index):
    import copy
    z=copy.deepcopy(fixtures[index]);mutate(z)
    try:l.verify_product(z,set(P),start,model,labels,index)
    except ValueError as e:print(name,'rejected:',e)
    else:raise RuntimeError('mutation survived: '+name)
reject('guard inversion',lambda z:z['G'][0].__setitem__(2,str(z['G'][0][2]!='true').lower()),1)
reject('missing guard',lambda z:z['G'].pop(),1)
reject('missing product edge',lambda z:(z['X'].pop(),z['PRODUCT'][0].__setitem__(3,str(len(z['X'])))),4)
reject('property as progression',lambda z:z['X'][0].__setitem__(2,'hasMsg'),2)
reject('false completion',lambda z:z['X'][0].__setitem__(2,'@completion'),2)
reject('open positive',lambda z:(z['P'][0].__setitem__(3,'false'),z['PRODUCT'][0].__setitem__(4,'1')),1)
reject('missing native result',lambda z:(z['RS'].clear(),z['PRODUCT'][0].__setitem__(9,'0')),2)
reject('wrong verdict',lambda z:z['PRODUCT'][0].__setitem__(8,'false'),2)
reject('unexplained append',lambda z:z['APPEND'].append(z['APPEND'][0][:]),1)
reject('missing step',lambda z:z['STEP'].pop(),1)
reject('closed append',lambda z:z['STEP'][0].__setitem__(3,'true'),1)
print('11/11 negative controls rejected; synthetic product evidence only')
