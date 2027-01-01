"""Join exact assertion visits to their historical positions and ordered successor evidence."""
import csv
import json
import sys
import zipfile
from collections import Counter
from baseline112 import HERE, Path, SITES, digest, inventory, load, require

PROBE='08df1d41142ab0aeaf2b818a378e6e01716bc283b88aa5b38a27a098525a114c'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage':('b76928edd56e094352b2897584c9f76e81e07606','edc443f3ccde8627d7d873e3890e8ebf9c0b24c8')}


def same(a,b,label):
    require(json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    raw=(HERE/'baseline112.json').read_bytes()
    require(digest(raw)=='12b01c4509e708bf5b071bbb9018402a50c773d9cdd11df8bc0d7dd36e7c0fa1','baseline')
    with zipfile.ZipFile(path) as z:
        return json.loads(raw),{n:json.loads(z.read(n+'.json')) for n in PINS}


def inspect_row(row,params,k,current=False):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['params'],params,'fixture')
    same(row['restored'],10,'restoration')
    seq=[]
    last=0
    for pos,s,(operand,trials),detail in row['events']:
        require(type(pos) is int and pos>last and s in SITES,'position')
        last=pos
        require(len(operand)==64 and all(c in '0123456789abcdef' for c in operand),'operand')
        require(len(set(t[0] for t in trials))==len(trials) and any(t[1] is False for t in trials),'trials')
        for label,accepted in trials:
            require(accepted is label.startswith(('bool','float')),'alias')
        seq.append([s,[operand,trials]])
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
                     ('2027-01-01_110/occurrences110.csv','a7717e6063f9f946ab08ec6204352b423efeb0a7168c4586b4d4b51720463b2d'),
                     ('2027-01-01_111/occurrences111.csv','176b9f85befc6569d8c436ebc2cb34060fcf429691d4453135d2fc294fecd2b4')]:
        raw=(HERE.parent/name).read_bytes()
        same(digest(raw),pin,'prior ledger')
        used.update((x['nodeid'],int(x['position'])) for x in csv.DictReader(raw.decode().splitlines()))
    same(len(used),20283,'earlier scope')
    live=docs['stage']['rows']
    for epoch,pins in PINS.items():
        d=docs[epoch]
        same([d['commit'],d['tree'],d['exit']],[*pins,0],'revision')
        keys=[k for k in orders if (not k.endswith('-E]') if epoch=='stage' else base[k][0]==epoch)]
        same(sorted(d['rows']),sorted(keys),'selection')
    ledger,ids,counts,links,relations=[],[],Counter(),Counter(),Counter()
    prior_links=Counter()
    differences=[]
    for k,order in sorted(orders.items()):
        epoch,params,explanations=base[k]
        row=docs[epoch]['rows'][k]
        seq=inspect_row(row,params,k)
        events=row['events']
        same([x[:2] for x in events],[x[:2] for x in order],'order')
        differences.extend((k,x[0],x[1],y,x[-1]) for x,y in zip(events,explanations,strict=True) if x[-1]!=y)
        now=[]
        mapping={}
        if k not in live:
            relation='historical E'
        else:
            now=inspect_row(live[k],params,k,True)
            same(sum(not x[0].startswith('<') for x in live[k]['dispatch']),int(prior[k]['registered']),'registered')
            if seq==now:
                relation='direct' if seq else 'no visits'
                mapping=dict(enumerate(range(len(now))))
            else:
                mutation='test_actual_focused_control[mutation_' in k
                unified='unified_producer' in k
                removed={'61','62'} if mutation else {'71'}
                idx=[j for j,x in enumerate(seq) if x[0] not in removed]
                extra=len(idx)-len(now)
                require(0<=extra<=len(now) and (extra==len(now) if unified else extra>0 if mutation else extra==0),'route')
                same([seq[j] for j in idx],now[:extra]+now,'ordered successor')
                mapping=dict(zip(idx,list(range(extra))+list(range(len(now))),strict=True))
                relation='repeated prefix' if mutation else 'two passes' if unified else 'observer omitted'
        gaps=0
        for j,((pos,s,code,offset),event) in enumerate(zip(order,events,strict=True)):
            _,_,(operand,trials),_=event
            if code!='G':
                prior_links[code]+=1
                continue
            route='historical E' if k not in live else 'no live visit' if j not in mapping else 'shared' if list(mapping.values()).count(mapping[j])>1 else 'direct'
            links[route]+=1
            require((k,pos) not in used,'overlap')
            counts[s]+=1
            gaps+=1
            ledger.append(dict(nodeid=k,position=pos,event_offset=offset,site=s,kind=relation,
                relation=route,live_position=live[k]['events'][mapping[j]][0] if j in mapping else '',
                operand=operand,isolated_rejected=sum(not t[1] for t in trials),
                changes_accepted=sum(t[1] for t in trials),credit=0))
        relations[relation]+=1
        ids.append(dict(nodeid=k,historical=len(seq),live=len(now),relation=relation,gaps=gaps,credit=0))
    expected=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in expected if r['site'] in SITES},'sites')
    same(dict(prior_links),dict(M=220,P=14,U=14,W=6),'prior links')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'b8ca4f22472f87e698f2b825381ad2c30784e5805572739c60ddd50652a69e0d','cohort')
    same(Counter(x[2] for x in differences),{'61':38},'diagnostic differences')
    same(digest(json.dumps(differences).encode()),'bd6d798ce7868e637832cb467d537be32e352f34fc0b90b1b7f86ee276cbce69','diagnostic pins')
    (HERE/'diagnostics112.json').write_text(json.dumps(differences,indent=2)+'\n')
    totals={k:sum(r[k] for r in ledger) for k in ('isolated_rejected','changes_accepted')}
    report=dict(diagnostic_differences=len(differences),probe=PROBE,sites=counts,ids=len(keys),relations=relations,reviewed=len(ledger),
                links=links,prior_links=prior_links,live_passes=sum(x['live'] for x in ids),historical_gap_controls=totals,
                outside_review=sum(int(r['G']) for r in expected)-len(used)-len(ledger),
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences112.csv',rows),('ids112.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary112.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
