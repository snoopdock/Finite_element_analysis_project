"""Join exact assertion visits to their historical positions and ordered successor evidence."""
import csv
import json
import sys
import zipfile
from collections import Counter
from baseline111 import HERE, Path, SITES, digest, inventory, load, require

PROBE='b09cb489f9f55fb956d05fb364cafdbc6a28be33862e86ebbabc1d6ce3543755'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage':('dd0e5499622a47278ce70c835f892ff4847c5886','88f472d4c6dfa87092eca0c178de4406c8d01f14')}


def same(a,b,label):
    require(json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    raw=(HERE/'baseline111.json').read_bytes()
    require(digest(raw)=='85b403cc1dcad6af7b9d2bbb422d01b00d7b9db60ac948947c467e714eceef9f','baseline')
    with zipfile.ZipFile(path) as z:
        return json.loads(raw),{n:json.loads(z.read(n+'.json')) for n in PINS}


fixture_bytes=(HERE/'fixtures111.json').read_bytes()
require(digest(fixture_bytes)=='1c4e8153085f407c55d010995ddad8894e34cc6390b3645c596f2d3ecdd02f64','fixture pin')
FIXTURES=json.loads(fixture_bytes)
SCHEDULE={
    '130':('bytes','joint_pin'),
    '131':('absent duplicate','shift replacement'),
    '132':('unchanged','unrelated locations'),
    '133':('extra missing','wrong_body'),
    '134':('extra_change unchanged','wrong_body'),
    '135':('extra','joint_change'),
    '136':('file','name body'),
    '137':('prefix','message type origin'),
}


def inspect_row(row,params,k,current=False):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['params'],params,'fixture')
    same(row['restored'],10,'restoration')
    seq=[]
    last=0
    name=k.split('[')[-1].removesuffix(']')
    label='late_projection' if 'exclusion_C_' in name else name
    expected=FIXTURES.get(label,[])
    if label=='late_projection' and (current or name.startswith('control_')):
        expected=expected[1:]
    if current and label=='late_projection':
        same(row.get('snapshot_blob'),FIXTURES[label][0][1][0],'snapshot')
    same([r[1] for r in row['events']],[x[0] for x in expected],'sequence')
    for (pos,s,data,detail),(_,want) in zip(row['events'],expected,strict=True):
        require(type(pos) is int and pos>last and s in SITES,'position')
        last=pos
        same(data[0],label,'route')
        same(data[1],want,'binding')
        same(data[2],[[key,bool(i)] for i,part in enumerate(SCHEDULE[s]) for key in part.split()],'schedule')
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
                     ('2027-01-01_109/occurrences109.csv','e49abf952b8529c4a98917bdefc9c5768c91768f4a1d954434b066175ebd8816'),
                     ('2027-01-01_110/occurrences110.csv','a7717e6063f9f946ab08ec6204352b423efeb0a7168c4586b4d4b51720463b2d')]:
        raw=(HERE.parent/name).read_bytes()
        same(digest(raw),pin,'prior ledger')
        used.update((x['nodeid'],int(x['position'])) for x in csv.DictReader(raw.decode().splitlines()))
    same(len(used),20222,'earlier scope')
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
            now=inspect_row(live[k],params,k,True)
            same(sum(not x[0].startswith('<') for x in live[k]['dispatch']),int(prior[k]['registered']),'registered')
            shift=int(bool(seq) and seq[0][0]=='130')
            same(seq[shift:],now,'ordered successor')
            relation='snapshot substitution' if shift else 'relocated diagnostic' if seq and seq[0][0]=='137' else 'direct' if seq else 'no visits'
        gaps=0
        for j,((pos,s,code,offset),event) in enumerate(zip(order,events,strict=True)):
            _,_,(kind,material,trials),_=event
            same(code,'G','gap')
            route='historical E' if k not in live else 'snapshot input' if s=='130' else 'relocated diagnostic' if s=='137' else 'direct'
            links[route]+=1
            operand=digest(json.dumps(material).encode())
            require((k,pos) not in used,'overlap')
            counts[s]+=1
            gaps+=1
            ledger.append(dict(nodeid=k,position=pos,event_offset=offset,site=s,kind=kind,
                relation=route,live_position=live[k]['events'][j-shift][0] if now and s!='130' else '',
                operand=operand,isolated_rejected=sum(not t[1] for t in trials),
                changes_accepted=sum(t[1] for t in trials),credit=0))
        relations[relation]+=1
        ids.append(dict(nodeid=k,historical=len(seq),live=len(now),relation=relation,gaps=gaps,credit=0))
    expected=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in expected if r['site'] in SITES},'sites')
    same(dict(links),{'direct':36,'snapshot input':2,'relocated diagnostic':3,'historical E':20},'prior links')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'87d85caacbe2a1f2cf28e738d4cd76c79e44285e92f65455e34c1a9502e35ce3','cohort')
    totals={k:sum(r[k] for r in ledger) for k in ('isolated_rejected','changes_accepted')}
    report=dict(probe=PROBE,sites=counts,ids=len(keys),relations=relations,reviewed=len(ledger),
                links=links,live_passes=sum(x['live'] for x in ids),historical_gap_controls=totals,
                outside_review=sum(int(r['G']) for r in expected)-len(used)-len(ledger),
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences111.csv',rows),('ids111.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary111.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
