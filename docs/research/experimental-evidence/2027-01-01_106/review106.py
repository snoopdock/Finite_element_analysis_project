"""Join exact assertion visits to their historical positions and ordered successor evidence."""
import csv
import json
import sys
import zipfile
from collections import Counter
from baseline106 import HERE, Path, SITES, digest, inventory, load, require

PROBE='b2f108ce830cd4c5db12c1f63322fa0878e6ce4cb70350cb085f1c954d4802f5'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage':('8f66b214ba8fcc4224229ed14aaf120c6ed7a7b2','ea360516e1ff103ad775e10c053bc651547fa6c3')}


def same(a,b,label):
    require(json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    raw=(HERE/'baseline106.json').read_bytes()
    require(digest(raw)=='074de01d8c90981576caed17f189d15703929302388cc69e7046b68eb6fd17e8','baseline')
    with zipfile.ZipFile(path) as z:
        return json.loads(raw),{n:json.loads(z.read(n+'.json')) for n in PINS}


def inspect_row(row,params):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['params'],params,'fixture')
    same(row['restored'],10,'restoration')
    seq=[]
    last=0
    for position,s,data,helper,detail in row['events']:
        require(type(position) is int and position>last and s in SITES,'position')
        last=position
        backend,material,n,aliases=data
        require(backend in ('reference','networkx','scipy') and len(material)==64,'operands')
        if int(s)<=87:
            require(backend!='reference','backend')
        if int(s) in (74,79,80,81):
            same(backend,'networkx','keyed')
        if int(s) in (75,82,83,84,85,86):
            same(backend,'scipy','sparse')
        expected=[5,5,3,4,2,2,None,1,3,1,1,1,None,1,1,1,2,1,1,2][int(s)-72]
        if expected is None:
            require(type(n) is int and 1<=n<=3,'variable challenges')
        else:
            same(n,expected,'challenge schedule')
        same(helper,['token','payload','ref'] if s in ('74','75') else [],'helper checks')
        allowed={'73':{'payload'},'74':{'reference2'},'75':{'reference1','reference2','reference3'}}
        require(set(aliases)<=allowed.get(s,set()) and all(x is True for x in aliases.values()),'coercion')
        if s=='73':
            same(aliases,{'payload':True},'variant')
            require(seq and seq[-1][0]=='72' and seq[-1][1][:2]==data[:2],'token association')
        if s in ('74','75'):
            require(seq and seq[-1][0]=='73' and seq[-1][1][:2]==data[:2],'record association')
        seq.append([s,data])
    return seq


def review(base,docs):
    orders=inventory()
    prior={r['nodeid']:r for r in load('101/routes.csv','ec28bf9b12b96920b036d9afcf624a21d0e9112c43d136d766d6062362ff2478')}
    used=set()
    for name,pin in [('2026-12-31_104/occurrences104.csv','5a5e0ec84413d9a469b7a60e633b05f417dbfb524773f5990937434f9feca84a'),
                     ('2027-01-01_105/occurrences105.csv','2d331307c616ffc79883aca1962ce0660542f7d2f804b99d92db2e2ea03812a9')]:
        raw=(HERE.parent/name).read_bytes()
        same(digest(raw),pin,'prior ledger')
        used.update((x['nodeid'],int(x['position'])) for x in csv.DictReader(raw.decode().splitlines()))
    same(len(used),13444,'earlier scope')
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
            _,_,(backend,operand,faults,aliases),helpers,_=event
            if code!='G':
                require(s=='91' and code==('E' if k.endswith('-E]') else 'W'),'prior link')
                links[code]+=1
                continue
            require((k,pos) not in used,'overlap')
            counts[s]+=1
            gaps+=1
            ledger.append(dict(nodeid=k,position=pos,event_offset=offset,site=s,backend=backend,
                relation=relation,live_position=live[k]['events'][j%len(now)][0] if now else '',
                operand=operand,isolated_rejected=faults,record_rejected=len(helpers),
                bool_accepted=len(aliases),credit=0))
        relations[relation]+=1
        ids.append(dict(nodeid=k,historical=len(seq),live=len(now),relation=relation,gaps=gaps,credit=0))
    expected=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in expected if r['site'] in SITES},'sites')
    same(dict(links),{'W':34,'E':17},'prior links')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'5dc0d716d3ff55e4103da515e0ba55f5484363fad93472325a0d3066e3ef7b1d','cohort')
    totals={k:sum(r[k] for r in ledger) for k in ('isolated_rejected','record_rejected','bool_accepted')}
    report=dict(probe=PROBE,sites=counts,ids=len(keys),relations=relations,reviewed=len(ledger),
                links=links,live_passes=sum(x['live'] for x in ids),historical_gap_controls=totals,
                outside_review=sum(int(r['G']) for r in expected)-len(used)-len(ledger),
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences106.csv',rows),('ids106.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary106.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
