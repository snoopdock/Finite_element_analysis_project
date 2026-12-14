#!/usr/bin/env python3
"""Independent post-native comparison for G03.4c. Never used to guide exploration."""
from collections import Counter, defaultdict, deque
from pathlib import Path
import json, sys
from compare_modern_core import graph, dec, need, blob, tsv

HERE=Path(__file__).resolve().parent
PINS={
    'g034a-temporal-contract.json':'277b6d43dc660fb46e1abfe83c5d3b787f5fc392',
    'g034b-reference-summary.json':'2f957c022c29b332b880dbac98f1a9df37bf9b93',
    'g034b-reference-certificates.json':'ba155ce4f592ae75b1a167a000091401002002be',
    'modern-reachable-states.tsv':'f4d9b4a7326cc3d37a65a855233656d8bd11fa90',
    'modern-reachable-actions.tsv':'91f74937e9d296bde24142bdc0868f638d967ad7',
    'modern-reachable-support.tsv':'c68692a4c9edaa78fb8644dd4d9c984a67f51817',
    'modern-reachable-properties.tsv':'930ff557f5e2dbb4035be7659214ddf70f14e634',
    'modern-reachable-completion.tsv':'7d362ef862ce3152d97277021307be348a9f6919'}
def pinned():
    data={}
    for p,h in PINS.items():
        raw=(HERE/p).read_bytes();need(blob(raw)==h,'reference blob '+p);data[p]=raw.decode('utf-8')
    return data

def unique(rows,key,label):
    out={}
    for r in rows:
        k=key(r);need(k not in out,'duplicate '+label);out[k]=r
    return out

def exact_set(observed,expected,label):
    need(len(observed)==len(set(observed)),label+' duplicate state')
    missing=sorted(set(expected)-set(observed));extra=sorted(set(observed)-set(expected))
    return {'match':not missing and not extra,'missing':missing,'extra':extra}

def compare_marker(row,sats,keys,root,formula,expected,raw_ast=None):
    route,id,text,parsed,converted,count,initial=row
    need(dec(text)==formula,'formula identity '+id)
    p,f=dec(parsed),dec(converted)
    need(bool(p) and bool(f),'missing AST '+id)
    if raw_ast is not None:
        need(p==f==raw_ast,'raw Boolean operator not preserved '+id)
    need(all(s in keys for s in sats),'foreign SAT state '+id)
    actual=[keys[s] for s in sats]
    need(len(sats)==int(count) and initial in {'true','false'} and (initial=='true')==(root in sats),'SAT cardinality/root '+id)
    out=exact_set(actual,expected,route+'/'+id)
    return {'route':route,'id':id,'formula':formula,'parsed_ast':p,'ctl_ast':f,'count':len(actual),'initial':initial=='true','expected_count':len(expected),'expected_initial':keys[root] in expected,**out}

def check_facade(rows,states,transitions,root,dead):
    fac=unique(rows['FACADE'],lambda x:x[0],'facade')
    need(set(fac)=={'A_RAW','T'},'facade route coverage')
    need(fac['A_RAW'][1]=='nl.utwente.groove.verify.CTLModelFacade$GTSFacade' and fac['T'][1]=='ModernCtl$Totalized','facade implementation')
    nodes=defaultdict(list);edges=defaultdict(list);props=defaultdict(list)
    for route,i,ix in rows['F_NODE']:nodes[route].append((i,ix))
    for route,tid,s,t,role,prop in rows['F_EDGE']:edges[route].append((tid,s,t,role,dec(prop)))
    for route,i,p in rows['F_PROP']:props[route].append((i,dec(p)))
    need(set(nodes)==set(edges)==set(fac) and set(props)<=set(fac),'facade row route')
    byroute={}
    for route in fac:
        need(fac[route][2:]==[root,str(len(states))],'facade root/count')
        need(len(nodes[route])==len(states) and {s for s,_ in nodes[route]}==states and {int(i) for _,i in nodes[route]}==set(range(len(states))),'facade index coverage')
        em=unique(edges[route],lambda x:x[0],'facade edge')
        need(set(em)==set(transitions)|(set('C-'+s for s in dead) if route=='T' else set()),'facade edge coverage '+route)
        for tid,(_,s,t,r,p) in em.items():
            if tid in transitions:
                tr=transitions[tid];need([s,t,r]==[tr[1],tr[2],tr[5]],'facade native edge incidence/role')
            else:
                need(tid=='C-'+s and s==t and s in dead and r=='BINARY','completion domain/role')
        byroute[route]=em
    need(Counter(nodes['T'])==Counter(nodes['A_RAW']) and Counter(props['T'])==Counter(props['A_RAW']),'facade changed native nodes/observations')
    need(all(byroute['A_RAW'][t]==byroute['T'][t] for t in transitions),'facade changed native edge proposition')
    return {p:{'exposed_edges':len(e),'binary_occurrences':sum(v[3]=='BINARY' for v in e.values()),'completion':sum(t.startswith('C-') for t in e)} for p,e in byroute.items()}

def verify(log,data):
    rows=defaultdict(list)
    for line in log.splitlines():
        a=line.split('\t');rows[a[0]].append(a[1:])
    need(not rows['CTL_ERROR'],'native CTL error')
    need(len(rows['CTL_BEGIN'])==len(rows['CTL_END'])==len(rows['STOP'])==1,'native complete markers')
    root,n,e=rows['CTL_BEGIN'][0]
    stop=rows['STOP'][0];need(stop[:5]==['false','false','0','0','0'] and stop[5:9]==[n,e,n,e],'native stop/closure')
    need(rows['CTL_END']==[[n,e,'33','0',n,e]],'native final inventory')
    st=unique(rows['S'],lambda x:x[0],'state')
    need(len(st)==int(n) and root in st,'state census')
    need(all(r[1:8]==['true','true','true','false','false','false','false'] and r[-1]=='false' for r in st.values()),'state closure flags')
    ctl={tuple(r[9:15]) for r in st.values()}
    need(len(ctl)==2 and len({(c[0],c[2]) for c in ctl})==1 and all(dec(v)=='[]' for c in ctl for v in c[-2:]),'control projection')
    need(all(('final' in dec(r[12]))==(r[8]=='true') for r in st.values()),'control final classification')
    ns=defaultdict(list);es=defaultdict(list)
    for r in rows['N']:ns[tuple(r[:2])].append(r[2:])
    for r in rows['E']:es[tuple(r[:2])].append(r[2:])
    gs={}
    for scope,i,nc,ec,ok,_ in rows['GRAPH']:
        k=(scope,i);need(scope=='state' and i not in gs and ok=='true' and len(ns[k])==int(nc) and len(es[k])==int(ec),'typed graph inventory')
        gs[i]=graph(ns[k],es[k])
    need(set(gs)==set(st) and set(ns)==set(es)=={('state',s) for s in st},'graph coverage')
    keys={i:g[0] for i,g in gs.items()};need(len(set(keys.values()))==len(keys),'canonical key bijection')
    refstates={r.split('\t')[0]:r.split('\t')[:5] for r in data['modern-reachable-states.tsv'].splitlines()}
    need(set(keys.values())==set(refstates) and keys[root]=='1234|0|0000','frozen carrier/root')
    seen=unique(rows['DISCOVER'],lambda r:r[0],'listener state')
    need(len(seen)==len(st) and Counter(r[1] for r in seen.values())==Counter(st.keys()),'listener state identity')
    events=unique(rows['EVENT'],lambda r:r[0],'listener event')
    trans=unique(rows['T'],lambda r:r[0],'transition')
    need(len(trans)==int(e) and Counter(tuple(r[1:]) for r in events.values())==Counter((r[1],r[2],r[3],r[5]) for r in trans.values()),'listener occurrence census')
    mn=defaultdict(list);mv=defaultdict(list);me=defaultdict(list)
    for tag,d in [('MN',mn),('MV',mv),('ME',me)]:
        for r in rows[tag]:d[tuple(r[:3])].append(r[3:])
    maps=unique(rows['MAP'],lambda r:tuple(r[:3]),'map')
    need(set(maps)=={('transition',t,'proof') for t in trans},'proof coverage')
    need((set(mn)|set(me)|set(mv))<=set(maps),'foreign map rows')
    actions=[];props=[];adj=defaultdict(set)
    for tid,(_,s,t,r,prop,role) in trans.items():
        need(s in keys and t in keys,'transition endpoints')
        k=('transition',tid,'proof');decl=maps[k]
        need(decl[3:] == ['true',str(len(mn[k])),str(len(me[k]))],'map cardinality')
        _,p,m,_,typ,attrs,values=gs[s]
        match={rk:(hid,dec(ty)) for rk,hid,ty in mn[k]}
        need(len(match)==len(mn[k]),'duplicate rule node')
        for rk,(hid,ty) in match.items():
            if hid in typ:need(typ[hid]==ty,'rule image type')
            else:need(rk=='6' and ty=='bool' and mv[k]==[[rk,hid,'Ym9vbA==','dHJ1ZQ==','true','dHJ1ZQ==','dHJ1ZQ==']],'guard evidence')
        hostedges={(no,a,dec(l),b) for no,a,_,l,b in es['state',s]}
        for no,a,l,b,hno,u,hl,v in me[k]:
            need(a in match and b in match and (hno,u,dec(hl),v) in hostedges and match[a][0]==u and match[b][0]==v and dec(l)==dec(hl),'match edge incidence/label')
        if prop=='true':
            need(role=='FLAG' and s==t and r in {'hasLeader','hasMsg','twoLeaders'},'property role')
            need(r!='twoLeaders' and set(match)=={'0'},'property proof signature')
            h=match['0'][0]
            need((r=='hasLeader' and h in p and gs[s][3][0]==1 and p[h]==min(p.values())) or (r=='hasMsg' and h in m),'property representative')
            props.append((keys[s],r,keys[t]));continue
        need(prop=='false' and role=='BINARY','transformer role')
        if r=='create-msg':
            need(set(match)=={'1','4'} and p[match['1'][0]]==values[match['4'][0]],'creator binding')
            b=[p[match['1'][0]]]
        elif r=='del-proc':
            need(set(match)=={'0','1','2'},'deletion binding')
            b=[p[match[j][0]] for j in ('0','1','2')]
        else:
            need(r in {'forward','discard','leader'} and set(match)=={'0','1','2','3','4','6'},'message binding')
            b=[p[match['0'][0]],m[match['1'][0]],p[match['2'][0]]]
            need(values[match['3'][0]]==b[1] and values[match['4'][0]]==b[2] and {'forward':b[1]<b[2],'discard':b[1]>b[2],'leader':b[1]==b[2]}[r],'numeric guard')
        actions.append((keys[s],r,','.join(map(str,b)),keys[t]));adj[s].add(t)
    need(tsv(actions)==data['modern-reachable-actions.tsv'].encode(),'exact transformer occurrence relation')
    need(tsv(set((s,r,t) for s,r,b,t in actions))==data['modern-reachable-support.tsv'].encode(),'exact transformer support')
    need(tsv(props)==data['modern-reachable-properties.tsv'].encode(),'exact property relation')
    dead={s for s in st if not adj[s]}
    need(dead=={s for s,r in st.items() if r[8]=='true'},'final/deadlock identity')
    need(tsv((keys[s],'deadlock-completion',keys[s]) for s in dead)==data['modern-reachable-completion.tsv'].encode(),'completion domain')
    depths={root:0};queue=deque([root])
    while queue:
        s=queue.popleft()
        for t in adj[s]:
            if t not in depths:depths[t]=depths[s]+1;queue.append(t)
    need(set(depths)==set(st),'transformer reachability')
    need(all([keys[s],*(str(v) for v in gs[s][3]),str(depths[s])]==refstates[keys[s]] for s in st),'state property/depth projection')
    fac=check_facade(rows,set(st),trans,root,dead)
    m=json.loads(data['g034a-temporal-contract.json']);cert=json.loads(data['g034b-reference-certificates.json']);summary=json.loads(data['g034b-reference-summary.json'])
    need(cert['ctl']==summary['ctl'] and cert['state_order']==sorted(keys.values()),'reference certificates')
    formula={f['id']:f['text'] for f in m['formulas']+m['deadlock_probes']}
    expected={}
    for c in cert['ctl']:
        if c['profile'] not in {'A_RAW','T'} or c['id'] in {'CTL-07','CTL-08'}:continue
        ss={cert['state_order'][i] for a,b in cert['sets'][c['set']] for i in range(a,b+1)}
        need(len(ss)==c['count'] and (keys[root] in ss)==c['initial'],'reference set count')
        expected[c['profile'],c['id']]=(formula[c['id']],ss,None,None)
    for route in ('A_RAW','T'):
        for i,p in enumerate(('hasLeader','hasMsg','twoLeaders')):
            expected[route,'ATOM-'+p]=(p,{keys[s] for s in st if gs[s][3][i]>0},None,None)
    for c in m['boolean_controls']:
        p,op,q=c['raw'].split();ast={'->':'IMPLIES','<-':'FOLLOWS','<->':'EQUIV'}[op]+'('+p.upper()+','+q.upper()+')'
        for kind in ('raw','safe'):
            standard=set(keys.values()) if c['standard'] else set()
            expected['A_RAW',c['id']+'-'+kind]=(c[kind],standard,ast if kind=='raw' else None,c['source_prediction_raw'] if kind=='raw' else None)
    actual=unique(rows['CTL'],lambda r:tuple(r[:2]),'CTL result')
    need(set(actual)==set(expected) and len(actual)==54,'exact native cell coverage')
    sat=defaultdict(list)
    for route,id,s in rows['SAT']:sat[route,id].append(s)
    need(set(sat)<=set(actual),'foreign SAT row')
    results=[];raw_mismatches=[];other_mismatches=[];prediction_deltas=[]
    for k,(f,ss,ast,pred) in expected.items():
        result=compare_marker(actual[k],sat[k],keys,root,f,ss,ast)
        if pred is not None:
            prediction_set=set(keys.values()) if pred else set()
            result['source_prediction_match']=set(keys[s] for s in sat[k])==prediction_set
            if not result['match']:raw_mismatches.append(k[1])
            if not result['source_prediction_match']:prediction_deltas.append(k[1])
        elif not result['match']:other_mismatches.append('/'.join(k))
        results.append(result)
    return {'status':'PASS_SCOPED_CTL_WITH_EXPLICIT_RAW_OPERATOR_DISPOSITION' if not other_mismatches and not prediction_deltas else 'REVIEW_NATIVE_CTL_DISCREPANCY','state_keys':len(keys),'native_occurrences':len(trans),'transformer_occurrences':len(actions),'property_occurrences':len(props),'facades':fac,'cells':results,'primary':12,'deadlock_probes':12,'atoms':6,'raw_boolean':12,'safe_boolean':12,'raw_mismatches':raw_mismatches,'other_mismatches':other_mismatches,'source_prediction_deltas':prediction_deltas,'scope':'Actual GTS A_RAW and explicitly completed facade T only. Raw mismatches not qualified. No LTL or derived-atom native claim.'}

if __name__=='__main__':
    result=verify(Path(sys.argv[1]).read_text(),pinned())
    Path(sys.argv[2]).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cells'},indent=2,sort_keys=True))
    raise SystemExit(0 if result['status'].startswith('PASS_') else 1)
