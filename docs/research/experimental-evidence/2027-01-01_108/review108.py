"""Join exact assertion visits to their historical positions and ordered successor evidence."""
import csv
import json
import sys
import zipfile
from collections import Counter
from baseline108 import HERE, Path, SITES, digest, inventory, load, require

PROBE='e77b3eec2c4ce11ef4959be5d06d7e2ea9e09d899d34db9bd488f875091dc365'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage':('1593da0f19d13667fddc489df157869f77f91ced','031b9fb12ecf4d118cc4f85d7d248cfe4be3d5b6')}


def same(a,b,label):
    require(json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    raw=(HERE/'baseline108.json').read_bytes()
    require(digest(raw)=='b20a10a0ea15359203af41890734733433117bc9918290cff0d6ff8f2cc27685','baseline')
    with zipfile.ZipFile(path) as z:
        return json.loads(raw),{n:json.loads(z.read(n+'.json')) for n in PINS}


EDGE=['a','b','R',{'variant':0},{}]
FIRST='edge:97da501141ba4d16d7fdca94'
SECOND='edge:3102d64f6862a6482de13356'
FP='graph:74aff156ea9bd4390e996893b07ad3e4'
MATERIAL={
    '96':[2,True,True,True,[EDGE,EDGE]],
    '97':[2,[FIRST],True],
    '98':[2,True,True,True,[EDGE,EDGE]],
    '99':[2,False,False,False,[EDGE,EDGE]],
    '100':[2,[FIRST],None],
    '101':[[FP,[['a','b','R',eid,1]]] for eid in (FIRST,SECOND)],
    '102':[2,[['a','b',FIRST],['b','a',FIRST]]],
    '103':[2,False,True,False,[EDGE,EDGE]],
    '104':[2,False,True,False,[EDGE,EDGE]],
    '105':[2,[FIRST],None],
}


def schedule(s):
    if s in ('96','98','99','103','104'):
        labels={'99':['merge','reuse_graph'],'103':['reuse_graph','reuse_input']}.get(s,['split'])
        return [[x,False] for x in labels]+[['extra_position',s!='96'],['wrong_source',True]]
    if s=='101':
        return [['fingerprint',False],['same_path',False],['empty_path',True],['swap_paths',True]]
    trials=[['count',False],['float_count',True]]
    if s=='102':
        return trials+[['reverse',False],['missing_step',False]]
    return trials+[['empty',False],['duplicate',False],['other_evidence',s!='97']]+(
        [['expected',False]] if s=='97' else [])


def inspect_row(row,params):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['params'],params,'fixture')
    same(row['restored'],10,'restoration')
    seq=[]
    last=0
    for pos,s,data,detail in row['events']:
        require(type(pos) is int and pos>last and s in SITES,'position')
        last=pos
        backend,material,trials=data
        allowed={'96':['fixture'],'98':['reference'],'99':['networkx','scipy'],
                 '103':['reference'],'104':['reference'],'105':['reference']}
        require(backend in allowed.get(s,['networkx','scipy','reference']),'backend')
        same(material,MATERIAL[s],'material')
        same(trials,schedule(s),'schedule')
        seq.append([s,data])
    return seq


def review(base,docs):
    orders=inventory()
    prior={r['nodeid']:r for r in load('101/routes.csv','ec28bf9b12b96920b036d9afcf624a21d0e9112c43d136d766d6062362ff2478')}
    used=set()
    for name,pin in [('2026-12-31_104/occurrences104.csv','5a5e0ec84413d9a469b7a60e633b05f417dbfb524773f5990937434f9feca84a'),
                     ('2027-01-01_105/occurrences105.csv','2d331307c616ffc79883aca1962ce0660542f7d2f804b99d92db2e2ea03812a9'),
                     ('2027-01-01_106/occurrences106.csv','60fe2ea9f3201c4df3d64735e3098687d03ca1b73fd6cc2b022e8d9db1cb88f7'),
                     ('2027-01-01_107/occurrences107.csv','09f3a25d96dade2cec08df05cea9073823f3bd102ebe66f792ac0cc36a463767')]:
        raw=(HERE.parent/name).read_bytes()
        same(digest(raw),pin,'prior ledger')
        used.update((x['nodeid'],int(x['position'])) for x in csv.DictReader(raw.decode().splitlines()))
    same(len(used),19841,'earlier scope')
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
        seq=inspect_row(row,params)
        events=row['events']
        same([x[:2] for x in events],[x[:2] for x in order],'order')
        same([x[-1] for x in events],explanations,'diagnostic')
        now=[]
        if k not in live:
            relation='historical E'
        else:
            now=inspect_row(live[k],params)
            same(sum(not x[0].startswith('<') for x in live[k]['dispatch']),int(prior[k]['registered']),'registered')
            paired='unified_producer' in k and bool(seq)
            same(seq,now*2 if paired else now,'ordered successor')
            relation='two to one' if paired else 'one to one' if seq else 'no visits'
        gaps=0
        for j,((pos,s,code,offset),event) in enumerate(zip(order,events,strict=True)):
            _,_,(backend,material,trials),_=event
            if code!='G':
                same([s,code],['96','M'],'prior link')
                links[code]+=1
                continue
            operand=digest(json.dumps(material).encode())
            require((k,pos) not in used,'overlap')
            counts[s]+=1
            gaps+=1
            ledger.append(dict(nodeid=k,position=pos,event_offset=offset,site=s,backend=backend,
                relation=relation,live_position=live[k]['events'][j%len(now)][0] if now else '',
                operand=operand,isolated_rejected=sum(not t[1] for t in trials),
                changes_accepted=sum(t[1] for t in trials),credit=0))
        relations[relation]+=1
        ids.append(dict(nodeid=k,historical=len(seq),live=len(now),relation=relation,gaps=gaps,credit=0))
    expected=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in expected if r['site'] in SITES},'sites')
    same(dict(links),{'M':6},'prior links')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'994af1979b16a573ebf1af1c4a8ea81e6005e06b0d6fe7ca6e5123ee9c505f40','cohort')
    totals={k:sum(r[k] for r in ledger) for k in ('isolated_rejected','changes_accepted')}
    report=dict(probe=PROBE,sites=counts,ids=len(keys),relations=relations,reviewed=len(ledger),
                links=links,live_passes=sum(x['live'] for x in ids),historical_gap_controls=totals,
                outside_review=sum(int(r['G']) for r in expected)-len(used)-len(ledger),
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences108.csv',rows),('ids108.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary108.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
