"""Join exact assertion visits to their historical positions and ordered successor evidence."""
import csv
import json
import sys
import zipfile
from collections import Counter
from baseline107 import HERE, Path, SITES, digest, inventory, load, require

PROBE='9f99c88f977a843a6717c1ec1b91224b0e4986ef402368f749482990b0f9160b'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage':('f06d8b56018f7db99d3aa8b83324d8a44ba18d36','23c5b91654e67add4c54401e43b45840f7db6b57')}


def same(a,b,label):
    require(json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    raw=(HERE/'baseline107.json').read_bytes()
    require(digest(raw)=='85576578a3a989834134e72a9511b180df07d7874c86d8cc65e6db2a1872aef1','baseline')
    with zipfile.ZipFile(path) as z:
        return json.loads(raw),{n:json.loads(z.read(n+'.json')) for n in PINS}


def inspect_row(row,params):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['params'],params,'fixture')
    same(row['restored'],10,'restoration')
    seq=[]
    last=0
    index=-1
    route=None
    prev=None
    for pos,s,data,detail in row['events']:
        require(type(pos) is int and pos>last and s in SITES,'position')
        last=pos
        backend,i,material,trials=data
        require(backend in ('reference','networkx','scipy'),'backend')
        same(material[0],'dict','mapping')
        fields={k[1]:v for k,v in material[1]}
        names={'92':['root','direction','depth','K','B'],'93':['ordinal','direction'],
               '94':['selector'],'95':['native_batches']}[s]
        same([k for k,_ in material[1]],[['str',k] for k in sorted(names)],'field keys')
        same(sorted(fields),sorted(names),'fields')
        if prev is None:
            same(s,'92','start')
        if prev=='93':
            same(s,'94','selector order')
        if prev=='94' and route=='reference':
            same(s,'95','reference order')
        if s=='92':
            same(i,None,'request')
            index=-1
            route=backend
            direction=fields['direction']
        else:
            same(backend,route,'route')
            if s=='93':
                index+=1
                same(fields['ordinal'],['int',index],'ordinal')
                same(fields['direction'],direction,'direction')
            if s=='94':
                same(prev,'93','selector order')
            if s=='95':
                same([prev,backend,fields['native_batches']],['94','reference',['list',[]]],'reference')
            same(i,index,'index')
        schedule=[]
        for name in names:
            kind,value=fields[name]
            schedule.append([name,'ordinary',False])
            if kind=='int':
                require(type(value) is int,'integer')
                if value in (0,1):
                    schedule.append([name,'bool',True])
                if float(value)==value:
                    schedule.append([name,'float',True])
            if s=='95':
                schedule.extend([name,t,True] for t in ('NoneType','bool','int','tuple','dict'))
            if s=='94' and kind!='NoneType':
                same(kind,'tuple','selector')
                schedule.extend([[name,'ordinary',False]]*(1+(len(value)>1)))
        same(trials,schedule,'schedule')
        seq.append([s,data])
        prev=s
    require(prev!='93' and not (prev=='94' and route=='reference'),'order')
    return seq


def review(base,docs):
    orders=inventory()
    prior={r['nodeid']:r for r in load('101/routes.csv','ec28bf9b12b96920b036d9afcf624a21d0e9112c43d136d766d6062362ff2478')}
    used=set()
    for name,pin in [('2026-12-31_104/occurrences104.csv','5a5e0ec84413d9a469b7a60e633b05f417dbfb524773f5990937434f9feca84a'),
                     ('2027-01-01_105/occurrences105.csv','2d331307c616ffc79883aca1962ce0660542f7d2f804b99d92db2e2ea03812a9'),
                     ('2027-01-01_106/occurrences106.csv','60fe2ea9f3201c4df3d64735e3098687d03ca1b73fd6cc2b022e8d9db1cb88f7')]:
        raw=(HERE.parent/name).read_bytes()
        same(digest(raw),pin,'prior ledger')
        used.update((x['nodeid'],int(x['position'])) for x in csv.DictReader(raw.decode().splitlines()))
    same(len(used),18722,'earlier scope')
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
            _,_,(backend,index,material,trials),_=event
            same(code,'G','gap')
            operand=digest(json.dumps(material).encode())
            require((k,pos) not in used,'overlap')
            counts[s]+=1
            gaps+=1
            ledger.append(dict(nodeid=k,position=pos,event_offset=offset,site=s,backend=backend,
                relation=relation,live_position=live[k]['events'][j%len(now)][0] if now else '',
                operand=operand,index=index,isolated_rejected=sum(not t[2] for t in trials),
                aliases_accepted=sum(t[2] for t in trials),credit=0))
        relations[relation]+=1
        ids.append(dict(nodeid=k,historical=len(seq),live=len(now),relation=relation,gaps=gaps,credit=0))
    expected=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in expected if r['site'] in SITES},'sites')
    same(dict(links),{},'prior links')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'5dc0d716d3ff55e4103da515e0ba55f5484363fad93472325a0d3066e3ef7b1d','cohort')
    totals={k:sum(r[k] for r in ledger) for k in ('isolated_rejected','aliases_accepted')}
    report=dict(probe=PROBE,sites=counts,ids=len(keys),relations=relations,reviewed=len(ledger),
                links=links,live_passes=sum(x['live'] for x in ids),historical_gap_controls=totals,
                outside_review=sum(int(r['G']) for r in expected)-len(used)-len(ledger),
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences107.csv',rows),('ids107.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary107.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
