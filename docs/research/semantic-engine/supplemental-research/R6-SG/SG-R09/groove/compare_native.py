#!/usr/bin/env python3
"""Read native G02.3c evidence; compare without substituting expected counts for closure."""
import argparse
import base64
from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
REFERENCE_BLOB='502296b81330c12f25c8f73930865018dbff3468'
I=set(range(1,5))
PROPS={'hasLeader','hasMsg','twoLeaders'}
TRANS={'create-msg','forward','discard','leader'}
def need(ok,msg):
    if not ok: raise ValueError(msg)
def dec(s):
    return base64.b64decode(s,validate=True).decode('utf-8')
def git_blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def load_reference(path):
    data=path.read_bytes()
    need(git_blob(data)==REFERENCE_BLOB,'reference blob identity mismatch')
    return json.loads(data)
def project(nodes,edges):
    need(len(nodes)==len(set(nodes)), 'duplicate node identity')
    values={}
    objs={}
    for i,(kind,typ,val,family) in nodes.items():
        need(family=='true','wrong host algebra')
        if kind=='VALUE':
            need(typ.lower()=='int' and val in {'1','2','3','4'},'unexpected value node '+str((i,typ,val)))
            values[i]=int(val)
        else:
            need(kind=='OBJECT' and typ in {'Proc','Msg','Counter'},'unexpected object')
            objs[i]=typ
    need(sorted(values.values())==[1,2,3,4],'noncanonical integer carrier')
    need(len(edges)==len(set(edges)),'duplicate raw edge')
    for a,role,label,b in edges:
        need(a in nodes and b in nodes,'unbound endpoint')
    ids={}
    expected=set()
    for i,typ in objs.items():
        label='count' if typ=='Counter' else 'nr'
        es=[(a,r,l,b) for a,r,l,b in edges if a==i and r=='BINARY' and l==label]
        need(len(es)==1 and es[0][3] in values,'invalid numerical attribute')
        nr=values[es[0][3]]
        if typ=='Counter':
            need(nr==4,'counter changed'); key='C'
        else:key=('P' if typ=='Proc' else 'M')+str(nr)
        need(key not in ids.values(),'duplicate semantic identity '+key)
        ids[i]=key;expected.add(es[0])
    need(set(ids.values()) >= {'C','P1','P2','P3','P4'},'process population changed')
    rev={v:k for k,v in ids.items()}
    flags={}
    for i,key in ids.items():
        if key.startswith('P'):
            es=[e for e in edges if e[0]==i and e[1]=='FLAG']
            need(len(es)==1 and es[0][2] in {'leader','follower'} and es[0][3]==i,'invalid flags')
            flags[key]=es[0][2];expected.add(es[0])
    leaders={k for k,v in flags.items() if v=='leader'}
    need(leaders in [set(),{'P1'}],'unexpected leader configuration')
    phase=int(bool(leaders))
    for j in I:
        if j==4 and phase: continue
        expected.add((rev['P'+str(j)],'BINARY','next',rev['P'+str(j%4+1)]))
    owners=[0]*4
    for i,key in ids.items():
        if key.startswith('M'):
            j=int(key[1:])
            es=[e for e in edges if e[1:3]==('BINARY','has') and e[3]==i]
            need(len(es)==1 and ids.get(es[0][0],'').startswith('P'),'invalid message ownership')
            owner=int(ids[es[0][0]][1:])
            need(j<=owner<=4,'numerical owner invariant')
            owners[j-1]=owner;expected.add(es[0])
    # Explicit type loops may occur in host representation; no arbitrary extra edges.
    for e in edges:
        a,r,l,b=e
        if r=='NODE_TYPE':
            need(a==b and objs.get(a)==l,'unexpected type loop');expected.add(e)
    need(set(edges)==expected,'edge carrier differs')
    return ','.join(map(str,[phase]+owners))
def arc_message(source,target):
    a=list(map(int,source.split(',')));b=list(map(int,target.split(',')))
    changes=[j for j in range(1,5) if a[j]!=b[j]]
    need(len(changes)==1,'not a single-message delta')
    return changes[0]
def compare(log,ref):
    states={};nodes=defaultdict(dict);edges=defaultdict(list);trans=[];qs=defaultdict(dict);ds=defaultdict(dict);types={};wit=[];applies=[];header=[];footer=[];marker=[]
    for line in log.splitlines():
        p=line.split('\t');t=p[0]
        if t=='S':
            need(len(p)==17 and p[1] not in states,'bad state record');states[p[1]]=p[2:]
        elif t=='N':
            need(len(p)==8 and p[2] not in nodes[p[1]],'bad node record')
            nodes[p[1]][p[2]]=(p[3],dec(p[4]),dec(p[5]) if p[5]!='-' else '',p[6])
        elif t=='E':
            need(len(p)==6,'bad edge record');edges[p[1]].append((p[2],p[3],dec(p[4]),p[5]))
        elif t=='T':
            need(len(p)==11,'bad transition record');trans.append(p[1:])
        elif t=='W':wit.append(p[1:])
        elif t=='APPLY':applies.append(p[1:])
        elif t=='TYPECHECK':
            need(p[1] not in types,'duplicate type receipt');types[p[1]]=p[2]
        elif t=='Q':
            need(p[2] not in qs[p[1]],'duplicate property receipt');qs[p[1]][p[2]]=int(p[3])
        elif t=='D':
            need(p[2] not in ds[p[1]],'duplicate obstruction receipt');ds[p[1]][p[2]]=(int(p[3]),int(p[4]))
        elif t=='BEGIN_EXPORT':header.append(p[1:])
        elif t=='END_EXPORT':footer.append(p[1:])
        elif t=='G02.3C_NATIVE_CLOSED':marker.append(p[1:])
    need(len(header)==len(footer)==len(marker)==1,'missing native closure evidence')
    start,ns,nt,na,nr,complete=header[0]
    need(complete=='true' and footer[0]==[ns,nt,na,nr,'true'] and marker[0]==[ns,nt,na,nr],'closure markers disagree')
    need(len(states)==int(ns) and len(trans)==int(nt) and len(applies)==int(na) and start in states,'native inventory counts disagree')
    need(set(nodes)==set(edges)==set(types)==set(qs)==set(ds)==set(states),'state evidence coverage')
    need(all(v==['true','true','true','false','false','false','false'] for v in [s[:7] for s in states.values()]) and all(s[-1]=='false' for s in states.values()),'native state not closed/done/present or trial')
    need(all(v=='true' for v in types.values()),'type check failed')
    need(len(wit)==len(trans) and Counter(tuple(w[:3]) for w in wit)==Counter((t[0],t[1],t[2]) for t in trans),'transition witness coverage')
    projections={};invalid={}
    for i in states:
        try: projections[i]=project(nodes[i],edges[i])
        except ValueError as exc: invalid[i]=str(exc)
    fibres=defaultdict(list)
    for i,k in projections.items():fibres[k].append(i)
    reference_states={s['key']:s for s in ref['states']}
    reference_arcs={(a['source'],a['rule'],a['message'],a['target']) for a in ref['arcs']}
    ref_out=defaultdict(set)
    for arc in reference_arcs:ref_out[arc[0]].add(arc)
    native_arcs=set(); per_state=defaultdict(set); adjacency=defaultdict(set);properties=Counter();transformers=Counter();anomalies=[]
    for t in trans:
        a,b,rule,prop,is_rule,real,internal,partial=t[:8]
        need(a in states and b in states,'unknown transition endpoint')
        adjacency[a].add(b)
        if [is_rule,real,internal,partial]!=['true','true','false','false']:anomalies.append(['transition class',a,b,rule,t[3:8]])
        if prop=='true':
            properties[rule]+=1
            if rule not in PROPS or a!=b:anomalies.append(['property transition',a,b,rule])
        else:
            transformers[rule]+=1
            if rule not in TRANS:anomalies.append(['unexpected transformer',a,b,rule])
            if a in projections and b in projections:
                try:
                    arc=(projections[a],rule,arc_message(projections[a],projections[b]),projections[b])
                    native_arcs.add(arc);per_state[a].add(arc)
                except ValueError as exc:anomalies.append(['delta',a,b,rule,str(exc)])
    reach={start};queue=deque([start])
    while queue:
        for t in adjacency[queue.popleft()]:
            if t not in reach:reach.add(t);queue.append(t)
    need(reach==set(states),'native states not reachable in exported graph')
    differences=[]
    for i,k in projections.items():
        actual=per_state[i];expected=ref_out[k]
        if actual!=expected:differences.append({'id':i,'projection':k,'missing':sorted(expected-actual),'extra':sorted(actual-expected)})
        if k not in reference_states or set(qs[i])!=PROPS or any(bool(qs[i][p])!=reference_states[k]['properties'][p] for p in PROPS):anomalies.append(['property observation mismatch',i,k,qs[i]])
        if set(ds[i])!={'del-proc','discard2'} or any(v[1]!=0 for v in ds[i].values()):anomalies.append(['blocked rule admission',i,ds[i]])
    if projections.get(start)!='0,0,0,0,0':anomalies.append(['initial projection mismatch',start,projections.get(start)])
    applied=Counter((a[1],a[2],a[3]) for a in applies)
    stored=Counter((t[0],t[1],t[2]) for t in trans)
    if set(applied)!=set(stored):anomalies.append(['application/export incidence mismatch',sorted(set(applied)-set(stored)),sorted(set(stored)-set(applied))])
    missing_states=sorted(set(reference_states)-set(fibres));extra_states=sorted(set(fibres)-set(reference_states))
    missing_arcs=sorted(reference_arcs-native_arcs);extra_arcs=sorted(native_arcs-reference_arcs)
    aligned=not any([invalid,missing_states,extra_states,missing_arcs,extra_arcs,differences,anomalies])
    return {'native_closed_export':True,'native_states':len(states),'native_transitions':len(trans),'applications':int(na),'rounds':int(nr),'native_transformer_counts':dict(transformers),'property_transition_counts':dict(properties),'native_projected_states':len(fibres),'native_distinct_projected_transformer_arcs':len(native_arcs),'nontrivial_fibres':{k:v for k,v in fibres.items() if len(v)>1},'prime_frame_ids':sorted(set(s[7] for s in states.values())),'actual_frame_ids':sorted(set(s[8] for s in states.values())),'invalid_projections':invalid,'missing_states':missing_states,'extra_states':extra_states,'missing_arcs':missing_arcs,'extra_arcs':extra_arcs,'per_native_state_differences':differences,'anomalies':anomalies,'raw_blocked_candidates':{r:sum(v[r][0] for v in ds.values()) for r in ['del-proc','discard2']},'property_observations':{p:sum(bool(v[p]) for v in qs.values()) for p in sorted(PROPS)},'native_transformer_deadlocks':sorted(i for i in states if not any(t[0]==i and t[3]!='true' for t in trans)),'native_zero_outdegree':sorted(i for i in states if not adjacency[i]),'start_projection':projections.get(start),'projected_relation_agrees':aligned,'scope':'Preliminary G02.3c comparison; G02.3d/e independent reconciliation pending.'}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('log',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args()
    result=compare(a.log.read_text(),load_reference(HERE/'historical-strict-dangling-reference-relation.json'))
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in {'missing_arcs','extra_arcs','per_native_state_differences'}},indent=2))
    raise SystemExit(0 if result['projected_relation_agrees'] else 2)
