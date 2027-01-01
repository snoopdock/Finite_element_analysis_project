"""Join occurrence positions to frozen assertions, dynamic calls and prior source evidence."""
import csv
from collections import Counter
import json
import sys
import zipfile
from baseline105 import HERE, Path, SITES, digest, inventory, load, require

PROBE='ba19fad3b8fe392ec7df6fa6333e34b00fc6c5937ef48616dfe7a1b888ad8473'
PINS={
    'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a',{'B':10,'E':10}),
    'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91',{'P':5,'U':5}),
    'stage':('0db666f3ee7a6e7531744f7922cf5802481fc6a7','3d2495b3aa07e6447d168472b47eb0db694777c6',{'historical-A':6})}
ADAPTER='NativeAdapterGraphTraversalEngine'


def same(x,y,label):
    require(json.dumps(x,sort_keys=True)==json.dumps(y,sort_keys=True),label)


def inputs(path):
    require(digest(path.read_bytes())==PROBE,'probe')
    data=(HERE/'baseline105.json').read_bytes()
    require(digest(data)=='e2d2b6b6982aaed00fa90f0dadb1302b88f1999cb1acdf179185f207b0711ae3','baseline')
    with zipfile.ZipFile(path) as archive:
        return json.loads(data),{e:json.loads(archive.read(e+'.json')) for e in PINS}


def route(row,registry):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    same(row['restored'],10,'restoration')
    calls=Counter()
    for name,receiver,owner in row['dispatch']:
        require(type(receiver) is str and bool(receiver),'receiver')
        if name.startswith('<f2k5d:'):
            _,role,cls,method=name[:-1].split(':')
            key=cls+'.'+method
        else:
            role,key='registered',name
        require(key in registry,'unknown method')
        same(owner,ADAPTER if key==ADAPTER+'._candidate_edges' else None,'runtime owner')
        calls[role]+=1
        if owner:
            calls['cell '+role]+=1
    return calls


def closure(events):
    entries=[v for _,s,v,*_ in events if s=='196']
    same(entries,[v for _,s,v,*_ in events if s=='197'],'paired cells')
    for j,(_,s,v,n,stack,_) in enumerate(events):
        if s not in ('196','197'):
            continue
        same(v[1:3],[ADAPTER,'_candidate_edges'],'closure method')
        same(n,1,'closure fault')
        same(stack[1][1],'historical_comparison' if v[0]=='historical-A' else 'installed','caller')
        if s=='196':
            same(events[j+1][1],'197','adjacent checks')
    return entries


def review(base,docs):
    orders=inventory()
    routes={r['nodeid']:r for r in load('101/routes.csv','ec28bf9b12b96920b036d9afcf624a21d0e9112c43d136d766d6062362ff2478')}
    prior={r['nodeid']:r for r in load('104/ids104.csv','6fa33e4458cc8f51f9870e0528cf88e9016651795a3b3245aba83a6c55689073')}
    older={(r['nodeid'],int(r['position'])) for r in load('104/occurrences104.csv','5a5e0ec84413d9a469b7a60e633b05f417dbfb524773f5990937434f9feca84a')}
    registry=docs['stage']['registry']
    same(len(registry),6,'method count')
    live=docs['stage']['rows']
    for e,(commit,tree,unwind) in PINS.items():
        d=docs[e]
        same([d['commit'],d['tree'],d['exit']],[commit,tree,0],'revision')
        same(d['unwind'],unwind,'exception unwind')
        selected=[k for k in orders if (not k.endswith('-E]') if e=='stage' else base[k][0]==e)]
        same(sorted(d['rows']),sorted(selected),'selection')
    ledger,ids,counts,body=[],[],Counter(),Counter()
    for k,order in sorted(orders.items()):
        epoch,params,details=base[k]
        row=docs[epoch]['rows'][k]
        same(row['params'],params,'fixture')
        calls=route(row,registry)
        events=row['events']
        same([x[:2] for x in events],[x[:2] for x in order],'order')
        same([x[-1] for x in events],details,'explanation')
        frozen=closure(events)
        saved_A=[v for v in frozen if v[0]=='historical-A']
        same(len(saved_A)*6,int(prior[k]['frozen_A']),'frozen A multiplicity')
        current=Counter()
        if k in live:
            same(live[k]['params'],params,'successor fixture')
            current=route(live[k],registry)
            same(current['registered'],int(routes[k]['registered']),'registered entries')
            now=live[k]['events']
            cells=closure(now)
            same([v[0] for v in cells],['historical-A']*(int(prior[k]['successor_A'])//6),'current A')
            same(len(now),2*len(cells),'live scope')
            if cells and saved_A:
                same(saved_A,cells*len(saved_A),'A source')
        n=0
        for (i,s,code,offset),(_,_,v,rejections,stack,_) in zip(order,events,strict=True):
            same(rejections,{'189':3,'198':6}.get(s,1),'challenge count')
            role=stack[0][1]
            detail=''
            if s in ('189','190'):
                same(v[0],k[-2],'variant')
            elif s in ('191','192','193','338'):
                path,name,old,new,args,after=v[:6]
                key,=[m for m,r in registry.items() if r[0]==path and m.endswith('.'+name)]
                require(old!=new,'unchanged edit')
                same([args,after],[registry[key][2]]*2,'signature')
                detail=key
                if s=='193':
                    same(v[6:],[registry['GraphTraversalEngine.walk'][4]]*2,'admission')
                if s in ('191','338'):
                    match=new==registry[key][3]
                    same(match,s=='338' and key.startswith('GraphTraversalEngine.'),'body match')
                    body[s+' '+('same' if match else 'different')]+=1
                    detail+=' same' if match else ' different'
            elif s in ('194','339'):
                same(v[1],v[2],'residual')
                detail=v[0]
            elif s in ('196','197'):
                detail=v[0]
            elif s=='198':
                same(v,sorted(registry),'saved set')
            if code=='M':
                require(s in ('196','197') and detail=='historical-A','prefix')
                continue
            require(code=='G' and (k,i) not in older,'transfer')
            counts[s]+=1
            n+=1
            ledger.append(dict(nodeid=k,position=i,event_offset=offset,site=s,helper=role,
                               detail=detail,isolated_rejections=rejections,credit=0))
        ids.append(dict(nodeid=k,gaps=n,frozen_cells=len(frozen),live_route=int(k in live),
                        registered=current['registered'],adapter_entries=current['cell registered'],
                        historical_A_entries=current['cell historical-A'],frozen_calls=json.dumps(calls,sort_keys=True),credit=0))
    expected=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in expected if r['site'] in SITES},'sites')
    keys=[r['nodeid'] for r in ids if r['gaps']]
    same(digest(json.dumps(keys).encode()),'8ef40ba4660f5ca91843a59ab2cc65a1a3c95fa59deda91a2a7eb9ca868f11f1','cohort')
    same([len(ledger),len(keys),sum(map(len,orders.values())),len(older)],[4644,208,4900,8800],'scope')
    report=dict(probe=PROBE,sites=counts,body=body,ids=len(keys),reviewed=len(ledger),
                isolated_rejections=sum(r['isolated_rejections'] for r in ledger),
                outside_review=sum(int(r['G']) for r in expected)-len(older)-len(ledger),
                live={k:[sum(bool(r[k]) for r in ids),sum(r[k] for r in ids)]
                      for k in ('registered','adapter_entries','historical_A_entries')},
                decision='BLOCKED',authority='HOLD',wrappers_open=336,credit=0)
    return ledger,ids,report


def main(path):
    rows,ids,report=review(*inputs(path))
    for name,records in [('occurrences105.csv',rows),('ids105.csv',ids)]:
        out=HERE/name
        with out.open('w',newline='',encoding='utf8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name]=digest(out.read_bytes())
    (HERE/'summary105.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
