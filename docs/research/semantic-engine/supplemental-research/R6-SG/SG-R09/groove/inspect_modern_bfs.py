#!/usr/bin/env python3
"""Native G03.3.3 evidence-integrity gate. Does not read mathematical reference files."""
import argparse
from collections import Counter, defaultdict, deque
import json
from pathlib import Path

PROPS = {'hasLeader', 'hasMsg', 'twoLeaders'}
TRANS = {'create-msg', 'del-proc', 'discard', 'discard2', 'first-proc', 'forward', 'leader'}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def verify(text):
    rows = defaultdict(list)
    for line in text.splitlines():
        p = line.split('\t')
        rows[p[0]].append(p[1:])

    def single(tag, length):
        items = rows[tag]
        need(len(items) == 1 and len(items[0]) == length, 'invalid '+tag)
        return items[0]

    def index(tag, length, key):
        d = {}
        for row in rows[tag]:
            need(len(row) == length, 'row width '+tag)
            k = key(row)
            need(k not in d, 'duplicate '+tag+' '+str(k))
            d[k] = row
        return d

    stop = single('STOP', 11)
    need(stop[:5] == ['false', 'false', '0', '0', '0'], 'incomplete exploration')
    start, ns, ne = map(int, single('BFS_BEGIN', 3))
    closed = list(map(int, single('G03.3.3_NATIVE_CLOSED', 3)))
    np = closed[2]
    need(closed == [ns, ne, np] and list(map(int, stop[5:9])) == [ns, ne, ns, ne], 'closure census')
    need(list(map(int, single('BFS_END', 6))) == [ns, ne, ne, np, 0, 0], 'export census')
    need(0 < ns <= 5000 and 0 <= ne <= 30000 and 0 <= np <= 30000, 'caps')
    need(not rows['EXPORT_ERROR'], 'witness export error')
    states = index('S', 17, lambda r:r[0])
    disc = index('DISCOVER', 2, lambda r:r[0])
    need(len(states) == ns and len(disc) == ns and {r[1] for r in disc.values()} == set(states), 'discovered states')
    need(str(start) in states, 'initial state')
    for s, row in states.items():
        need(row[1:8] == ['true','true','true','false','false','false','false'] and row[-1] == 'false', 'state status '+s)

    gs = index('GRAPH', 6, lambda r:tuple(r[:2]))
    nodes = defaultdict(dict)
    edges = defaultdict(dict)
    for row in rows['N']:
        need(len(row)==8, 'node width')
        k=tuple(row[:2]);n=row[2]
        need(k in gs and n not in nodes[k] and row[3] in {'OBJECT','VALUE'} and row[6]=='true', 'node inventory')
        nodes[k][n]=row[3:]
    # Number alone need not identify a simple graph edge; use endpoint/role/label/number.
    for row in rows['E']:
        need(len(row)==7, 'edge width')
        k=tuple(row[:2]);e=tuple(row[2:])
        need(k in gs and e not in edges[k] and e[1] in nodes[k] and e[4] in nodes[k], 'edge inventory')
        edges[k][e]=row
    for k,g in gs.items():
        need(g[4]=='true' and int(g[2])==len(nodes[k]) and int(g[3])==len(edges[k]), 'graph cardinality/type '+str(k))
        triples=[e[1:] for e in edges[k]]
        need(len(triples)==len(set(triples)), 'duplicate simple edge content')

    t = index('T',12,lambda r:r[0])
    p = index('P',3,lambda r:r[0])
    need(len(t)==ne and len(p)==np,'transition/proof inventory')
    need(set(gs)=={('state',s) for s in states}|{('proof-target',i) for i in p},'raw graph denominator')
    event = index('EVENT',5,lambda r:r[0])
    need(len(event)==ne,'listener transition count')
    event_keys=Counter(tuple(r[1:]) for r in event.values())
    trans_keys=Counter((r[1],r[2],r[3],r[5]) for r in t.values())
    need(event_keys==trans_keys,'listener/export multiset')
    adjacency=defaultdict(set)
    rule_counts=Counter()
    for r in t.values():
        _,s,u,name,prop,role,pub,inner,partial,*_=r
        need(s in states and u in states and name in PROPS|TRANS,'transition endpoints/rule')
        need((prop=='true')==(name in PROPS) and role in {'BINARY','FLAG'} and [pub,inner,partial]==['true','false','false'],'transition classification')
        adjacency[s].add(u)
        rule_counts[name]+=1
    reached={str(start)};queue=deque(reached)
    while queue:
        for u in adjacency[queue.popleft()]:
            if u not in reached:
                reached.add(u);queue.append(u)
    need(reached==set(states),'unreachable retained state')
    c=index('C',3,lambda r:(r[0],r[1]))
    q=index('Q',3,lambda r:(r[0],r[1]))
    d=index('D',4,lambda r:(r[0],r[1]))
    need(set(c)=={(s,n) for s in states for n in TRANS},'direct transformer census coverage')
    need(set(q)=={(s,n) for s in states for n in PROPS},'property census coverage')
    need(set(d)=={(s,n) for s in states for n in {'del-proc','discard2'}},'raw dangling census coverage')
    pcount=Counter((r[1],r[2]) for r in p.values())
    need(all(int(r[2])==pcount[k] for k,r in c.items()) and all(k in c for k in pcount),'proof count')
    need(all(int(r[2])>=int(r[3])>=0 and int(r[3])==int(c[k][2]) for k,r in d.items()),'dangling count')
    # Structured witnesses: verify declared map cardinalities and graph-local image references.
    maps=index('MAP',6,lambda r:tuple(r[:3]))
    map_n=defaultdict(list);map_e=defaultdict(list)
    for tag,length,group in [('MN',6,map_n),('ME',11,map_e)]:
        for r in rows[tag]:
            need(len(r)==length and tuple(r[:3]) in maps,'map row')
            group[tuple(r[:3])].append(r[3:])
    property_ids={(s+'-'+name+'-'+str(i)):s for (s,name),r in q.items() for i in range(int(r[2]))}
    expected_maps={('proof',i,'pattern') for i in p}|{('property',i,'pattern') for i in property_ids}|{('transition',i,k) for i in t for k in ('anchor','proof')}
    need(set(maps)==expected_maps,'map coverage')
    def edge_exists(graph,num,src,label,dst):
        return any(e[0]==num and e[1]==src and e[3]==label and e[4]==dst for e in edges[graph])
    guard_values=index('MV',10,lambda r:tuple(r[:4]))
    consumed_guards=set()
    for key,m in maps.items():
        scope,i,kind=key
        s=p[i][1] if scope=='proof' else t[i][1] if scope=='transition' else property_ids[i]
        g=('state',s)
        need(m[3] in {'true','false'} and len(map_n[key])==int(m[4]) and len(map_e[key])==int(m[5]),'map count')
        need(m[3]=='true' or (scope=='transition' and kind=='proof' and int(m[4])+int(m[5])==0),'missing required map')
        need(len({r[0] for r in map_n[key]})==len(map_n[key]),'duplicate rule node image')
        rule=p[i][2] if scope=='proof' else t[i][3] if scope=='transition' else None
        guard_rule=(scope=='proof' and kind=='pattern' or scope=='transition' and kind=='proof') and rule in {'forward','discard','leader'}
        if guard_rule:
            need(sum(r[0]=='6' and r[2]=='Ym9vbA==' for r in map_n[key])==1,'guard rule node coverage')
        for r in map_n[key]:
            if r[1] in nodes[g]:
                continue
            vk=(*key,r[0])
            need(guard_rule and r[0]=='6' and r[2]=='Ym9vbA==' and vk in guard_values,'node image scope')
            need(guard_values[vk][4:]==[r[1],'Ym9vbA==','dHJ1ZQ==','true','dHJ1ZQ==','dHJ1ZQ=='],'guard value evidence')
            consumed_guards.add(vk)
        need(all(edge_exists(g,*r[4:8]) for r in map_e[key]),'edge image scope')
    need(consumed_guards==set(guard_values),'unused or mis-scoped guard evidence')
    morph=index('MORPH',4,lambda r:tuple(r[:2]))
    mn=defaultdict(list);me=defaultdict(list)
    for tag,length,group in [('HN',4,mn),('HE',10,me)]:
        for r in rows[tag]:
            need(len(r)==length and tuple(r[:2]) in morph,'morphism row')
            group[tuple(r[:2])].append(r[2:])
    need(set(morph)=={('proof',i) for i in p}|{('transition',i) for i in t},'morphism coverage')
    for key,m in morph.items():
        scope,i=key
        src=('state',p[i][1] if scope=='proof' else t[i][1])
        dst=('proof-target',i) if scope=='proof' else ('state',t[i][2])
        need(len(mn[key])==int(m[2]) and len(me[key])==int(m[3]),'morphism count')
        need(all(a in nodes[src] and b in nodes[dst] for a,b in mn[key]),'morphism node scope')
        need(all(edge_exists(src,*e[:4]) and edge_exists(dst,*e[4:]) for e in me[key]),'morphism edge scope')
    co=index('COMATCH',3,lambda r:tuple(r[:2]))
    cn=defaultdict(list)
    for r in rows['CN']:
        need(len(r)==4 and tuple(r[:2]) in co,'comatch row')
        cn[tuple(r[:2])].append(r[2:])
    need(set(co)=={('proof',i) for i in p},'comatch coverage')
    for key,m in co.items():
        need(len(cn[key])==int(m[2]),'comatch count')
        for _,value in cn[key]:
            if value=='-':
                continue
            need(value.startswith('[') and value.endswith(']'),'comatch format')
            values=value[1:-1].split(', ') if value!='[]' else []
            need(all(v in nodes[('proof-target',key[1])] for v in values),'comatch node scope')
    reconstructed=index('COMATCH_RECONSTRUCTION',4,lambda r:tuple(r[:2]))
    need(set(reconstructed)=={('proof',i) for i,r in p.items() if r[2]=='create-msg'},
         'creator reconstruction coverage')
    for key,row in reconstructed.items():
        _,i,creator,image=row
        src=('state',p[i][1]);dst=('proof-target',i)
        new_objects={n for n,v in nodes[dst].items() if v[0]=='OBJECT' and n not in nodes[src]}
        need(new_objects=={image} and nodes[dst][image][1]=='TXNn','created Msg identity')
        need([creator,'['+image+']'] in cn[key],'creator comatch reconstruction image')
    return {'status':'PASS_NATIVE_EXPORT_INTEGRITY_NOT_REFERENCE_CORRESPONDENCE',
            'states':ns,'gts_transitions':ne,'direct_applications':np,
            'raw_graphs':len(gs),'structured_maps':len(maps),'morphisms':len(morph),
            'algebraic_guard_images':len(consumed_guards),'comatches':len(co),'creator_reconstructions':len(reconstructed),'missing_transition_proof_maps':sum(r[3]=='false' for r in maps.values()),
            'gts_rule_occurrences':dict(sorted(rule_counts.items())),
            'direct_rule_occurrences':{n:sum(int(r[2]) for k,r in c.items() if k[1]==n) for n in sorted(TRANS)},
            'property_binding_counts':{n:sum(int(r[2]) for k,r in q.items() if k[1]==n) for n in sorted(PROPS)},
            'property_truth_states':{n:sum(int(r[2])>0 for k,r in q.items() if k[1]==n) for n in sorted(PROPS)},
            'reachable_retained_states':len(reached),'open_states':0,
            'scope':'Structural export consistency only; no mathematical reference or native morphism completeness claim.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native_log',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    try:
        result=verify(args.native_log.read_text(encoding='utf-8'))
    except Exception as exc:
        result={'status':'FAIL_NATIVE_EXPORT_INTEGRITY','error':str(exc)}
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0 if result['status'].startswith('PASS_') else 1


if __name__=='__main__':
    raise SystemExit(main())
