"""Join exact assertion visits to their historical positions and ordered successor evidence."""
import csv
import json
import sys
import zipfile
from collections import Counter
from baseline110 import HERE, Path, SITES, digest, inventory, load, require

PROBE='0df9608ba4ca850a192f04ea48482be986659b124630006ba9a1466b72931fd0'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage':('fa59e3afa25282555d69ac069aa0c5b783101b91','2b1bd7346dbf543aeccf8f44a0e6513d104f57f0')}


def same(a,b,label):
    require(json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    raw=(HERE/'baseline110.json').read_bytes()
    require(digest(raw)=='c09369f5f48847d0f0161972d3d16705b9c1e4e59fff3ee8e242d2061524d5c5','baseline')
    with zipfile.ZipFile(path) as z:
        return json.loads(raw),{n:json.loads(z.read(n+'.json')) for n in PINS}


def schedule(s):
    if s==123:
        return [[k,False] for k in ('swap_equal','repeat','omit','reverse')]
    if s==124:
        calls=[[k,False] for k in ('no_call','two_calls','swap','omit','repeat')]
        for i in range(3):
            labels=['float']+(['bool'] if i<2 else [])+['payload','ref']
            calls.extend([k+str(i),True] for k in labels)
        return calls+[['delivery',True]]
    if s==129:
        return [[k,k not in ('unreached','other')] for k in ('unreached','other','partial','reordered','read_path')]
    keys={125:['queries_attempted'],126:['adjacency_queries_attempted'],
          127:['adjacency_queries_failed','parity_failures'],
          128:['adjacency_queries_succeeded','parity_verified']}
    return [[k+'_'+t,t!='changed'] for k in keys[s] for t in ('changed','bool','float')]


def inspect_row(row,params,k):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['params'],params,'fixture')
    same(row['restored'],10,'restoration')
    seq=[]
    last=0
    if not row['events']:
        return seq
    name=k.split('[')[-1]
    if 'context_' in name:
        backend='networkx'
        fault=int('context_True' in name)
        kind='missing' if fault else 'positive'
        raw=[[i,'a','b','R',{'variant':int(i==2)},{},['a','b',i]] for i in range(3)]
        rows={} if fault else {'123':[[0],[1],[2]]}
        rows.update({'124':[[raw],[['a',list(range(3-fault))]]],'125':[0],'126':[1],
                     '127':[fault]*2,'128':[1-fault]*2})
    else:
        backend,=[b for b in ('networkx','scipy') if b in name]
        kind,=[v for v in ('bypass','ignored_perturbed') if v in name]
        reads=[] if kind=='bypass' else [['a',[0,1]],['b',[3]],['c',[]]]
        rows={'129':[['a','b','c'],True,reads]}
    same([x[1] for x in row['events']],list(rows),'sequence')
    for pos,s,data,detail in row['events']:
        require(type(pos) is int and pos>last and s in SITES,'position')
        last=pos
        same(data[:2],[backend,kind],'route')
        same(data[2],rows[s],'binding')
        same(data[3],schedule(int(s)),'schedule')
        seq.append([s,data])
    return seq


def review(base,docs):
    orders=inventory()
    prior={r['nodeid']:r for r in load('101/routes.csv','ec28bf9b12b96920b036d9afcf624a21d0e9112c43d136d766d6062362ff2478')}
    used=set()
    for name,pin in [('2026-12-31_104/occurrences104.csv','5a5e0ec84413d9a469b7a60e633b05f417dbfb524773f5990937434f9feca84a'),
                     ('2027-01-01_105/occurrences105.csv','2d331307c616ffc79883aca1962ce0660542f7d2f804b99d92db2e2ea03812a9'),
                     ('2027-01-01_106/occurrences106.csv','60fe2ea9f3201c4df3d64735e3098687d03ca1b73fd6cc2b022e8d9db1cb88f7'),
                     ('2027-01-01_107/occurrences107.csv','09f3a25d96dade2cec08df05cea9073823f3bd102ebe66f792ac0cc36a463767'),
                     ('2027-01-01_108/occurrences108.csv','13ca2abf9712b95f44156a97275c15c6da00cb659b848681888e6fe7e095aca9'),
                     ('2027-01-01_109/occurrences109.csv','e49abf952b8529c4a98917bdefc9c5768c91768f4a1d954434b066175ebd8816')]:
        raw=(HERE.parent/name).read_bytes()
        same(digest(raw),pin,'prior ledger')
        used.update((x['nodeid'],int(x['position'])) for x in csv.DictReader(raw.decode().splitlines()))
    same(len(used),20195,'earlier scope')
    live=docs['stage']['rows']
    for epoch,pins in PINS.items():
        d=docs[epoch]
        same([d['commit'],d['tree'],d['exit']],[*pins,0],'revision')
        keys=[k for k in orders if (not k.endswith('-E]') if epoch=='stage' else base[k][0]==epoch)]
        same(sorted(d['rows']),sorted(keys),'selection')
    ledger,ids,counts,links,relations=[],[],Counter(),Counter(),Counter()
    for k,order in sorted(orders.items()):
        epoch,params,explanations=base[k]
        row=docs[epoch]['rows'][k]
        seq=inspect_row(row,params,k)
        events=row['events']
        same([x[:2] for x in events],[x[:2] for x in order],'order')
        same([x[-1] for x in events],explanations,'diagnostic')
        now=[]
        if k not in live:
            relation='historical E'
        else:
            now=inspect_row(live[k],params,k)
            same(sum(not x[0].startswith('<') for x in live[k]['dispatch']),int(prior[k]['registered']),'registered')
            paired='unified_producer' in k and bool(seq)
            same(seq,now*2 if paired else now,'ordered successor')
            relation='two to one' if paired else 'one to one' if seq else 'no visits'
        gaps=0
        for j,((pos,s,code,offset),event) in enumerate(zip(order,events,strict=True)):
            _,_,(backend,kind,material,trials),_=event
            if code!='G':
                require(s in ('126','129') and code==('E' if k.endswith('-E]') else 'W'),'prior link')
                links[code]+=1
                continue
            operand=digest(json.dumps(material).encode())
            require((k,pos) not in used,'overlap')
            counts[s]+=1
            gaps+=1
            ledger.append(dict(nodeid=k,position=pos,event_offset=offset,site=s,backend=backend,kind=kind,
                relation=relation,live_position=live[k]['events'][j%len(now)][0] if now else '',
                operand=operand,isolated_rejected=sum(not t[1] for t in trials),
                changes_accepted=sum(t[1] for t in trials),credit=0))
        relations[relation]+=1
        ids.append(dict(nodeid=k,historical=len(seq),live=len(now),relation=relation,gaps=gaps,credit=0))
    expected=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in expected if r['site'] in SITES},'sites')
    same(dict(links),{'W':12,'E':6},'prior links')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'316f5f6790628c75d123026c9f91a50ff1996c211ee816d7ae8f639bfb485cf8','cohort')
    totals={k:sum(r[k] for r in ledger) for k in ('isolated_rejected','changes_accepted')}
    report=dict(probe=PROBE,sites=counts,ids=len(keys),relations=relations,reviewed=len(ledger),
                links=links,live_passes=sum(x['live'] for x in ids),historical_gap_controls=totals,
                outside_review=sum(int(r['G']) for r in expected)-len(used)-len(ledger),
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences110.csv',rows),('ids110.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary110.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
