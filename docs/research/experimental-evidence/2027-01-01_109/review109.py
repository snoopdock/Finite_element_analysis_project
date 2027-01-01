"""Join exact assertion visits to their historical positions and ordered successor evidence."""
import csv
import json
import sys
import zipfile
from collections import Counter
from baseline109 import HERE, Path, SITES, digest, inventory, load, require

PROBE='277a1ef99288a13571f5c4392de64783f6e8a9a2f7803f334498c3a832febcd7'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage':('a416e5a74cd0bf6ad25213478dfdd65daf1516de','d6739c7763c479719a22c32ab9247ccc52793ca2')}


def same(a,b,label):
    require(json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    raw=(HERE/'baseline109.json').read_bytes()
    require(digest(raw)=='71711a18dabab4217ba33f89277f1adc4ef18f2e7556fda54fadbd8d87f6a06d','baseline')
    with zipfile.ZipFile(path) as z:
        return json.loads(raw),{n:json.loads(z.read(n+'.json')) for n in PINS}


def expected(kind,n,p):
    if kind=='duplicate':
        return [(107,[0]),(108,['fault','list',0])]
    if kind=='missing':
        return [(107,[0]),(109,['returned',1])]
    if kind=='one_shot':
        return [(110,['returned',1]),(111,['unstable_iterator']),(112,[['R']]),(113,[1,1]),(114,[0,0])]
    rows=[(115,[True])]
    if kind=='IMPACT':
        rows.extend([(116,['tuple',['DEFINES','IMPLEMENTED_BY','IMPLEMENTS','MEMBER_OF']]),
                     (116,['tuple',['CALLS','DEPENDS_ON','IMPORTS','INVOKES','TESTS']])])
    elif kind=='DEPENDENCY':
        rows.append((116,['tuple',['DEPENDS_ON','IMPORTS']]))
    else:
        rows.append((116,['NoneType',None]))
    fp='graph:c305083019349fc0a6cf76390fe22db9'
    evidence=['edge:adaf9fb506de12692f31e299','edge:bf84e7daa773971f9c9a385e'][:n]
    rows.extend([(117,[n,n,n]),(118,[p]),(119,[kind.lower(),evidence]),(120,[fp,[fp]*n]),(121,[True])])
    if kind=='PATH':
        rows.append((122,[['b'],1]))
    return rows


def schedule(s,n,p):
    def numeric(key):
        return [[key,False],[key+'_bool',True],[key+'_float',True]]
    def labels(no,yes=()):
        return [[x,False] for x in no]+[[x,True] for x in yes]
    if s==107:
        return numeric('parity_verified_queries')
    if s==108:
        return labels(['end','nonempty'],['none','tuple'])
    if s==109:
        return labels(['end'])+numeric('parity_failures')
    if s in (110,118):
        return labels((['end'] if s==110 else [])+['calls'],['float']+(['bool'] if p<2 else []))
    if s==111:
        return labels(['stable','absent'])
    if s==112:
        return labels(['other','list'])
    if s==113:
        return numeric('queries_failed')+numeric('parity_failures')
    if s==114:
        return numeric('queries_succeeded')+numeric('parity_verified_queries')
    if s==115:
        return labels(['detached'])
    if s==116:
        return labels(['iterator','string'],['wrong_relation','absent_or_empty'])
    if s==117:
        return labels(['requests','calls','expected'],['float'])
    if s==119:
        return labels(['type','empty'],['unrelated'])
    if s==120:
        return labels([],['empty'])+labels(['fingerprint'+str(i) for i in range(n)],['extra','joint_replacement'])
    if s==121:
        return labels(['missing','different'])
    return labels(['entity','int'],['bool','float'])


def inspect_row(row,params,k):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['params'],params,'fixture')
    same(row['restored'],10,'restoration')
    seq=[]
    last=0
    if not row['events']:
        return seq
    name=k.split('[')[-1]
    backend,=[b for b in ('reference','networkx','scipy') if b in name]
    kind,=[v for v in ('one_shot','duplicate','missing','PATH','DEPENDENCY','STRUCTURAL','IMPACT') if v in name]
    require(backend!='reference' or kind.isupper(),'route')
    n=2 if kind=='IMPACT' else 1
    p=0 if backend=='reference' else n
    rows=expected(kind,n,p)
    same([x[1] for x in row['events']],[str(s) for s,_ in rows],'sequence')
    for (pos,s,data,detail),(_,want) in zip(row['events'],rows,strict=True):
        require(type(pos) is int and pos>last and s in SITES,'position')
        last=pos
        same(data[:2],[backend,kind],'route')
        same(data[2],want,'binding')
        same(data[3],schedule(int(s),n,p),'schedule')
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
                     ('2027-01-01_108/occurrences108.csv','13ca2abf9712b95f44156a97275c15c6da00cb659b848681888e6fe7e095aca9')]:
        raw=(HERE.parent/name).read_bytes()
        same(digest(raw),pin,'prior ledger')
        used.update((x['nodeid'],int(x['position'])) for x in csv.DictReader(raw.decode().splitlines()))
    same(len(used),19913,'earlier scope')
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
                require(s in ('114','117') and code==('E' if k.endswith('-E]') else 'W'),'prior link')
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
    same(dict(links),{'W':28,'E':14},'prior links')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'4ac26b6e5656db6fe043039706fb6171abd70df17ebc83702d68cd80da0823a5','cohort')
    totals={k:sum(r[k] for r in ledger) for k in ('isolated_rejected','changes_accepted')}
    report=dict(probe=PROBE,sites=counts,ids=len(keys),relations=relations,reviewed=len(ledger),
                links=links,live_passes=sum(x['live'] for x in ids),historical_gap_controls=totals,
                outside_review=sum(int(r['G']) for r in expected)-len(used)-len(ledger),
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences109.csv',rows),('ids109.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary109.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
