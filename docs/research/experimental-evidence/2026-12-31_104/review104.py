"""Reconcile five source checks without executing archived code."""
from collections import Counter
import csv
import json
import sys
import zipfile
from baseline104 import HERE, Path, SITES, digest, inventory, load, require

REVISIONS = {
    'e46': ('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
    'e54': ('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
    'stage': ('14874760a1374aa07d311d84d226fde1212a521d','b109c3b19ddaba42aa4075721735ec4c3da2213a')}
PROBE = 'd2cac8e890c811f52a67569e374a0b0ff31d7b523367a77bc8acc244df9c27ae'
SOURCES = '3b1d370d1815b4e254b70b3bc33d3c79edc3d7c3e05dbd0f6f1406d24addeb71'


def same(x,y,label):
    require(json.dumps(x,sort_keys=True)==json.dumps(y,sort_keys=True),label)


def inputs(probe, sources):
    require(digest(probe.read_bytes())==PROBE and digest(sources.read_bytes())==SOURCES,'archive')
    with zipfile.ZipFile(sources) as z:
        baseline = z.read('baseline104.json')
        require(digest(baseline)=='e7da16ee8ad26b63738cead481807204a746326dc5699100ac43cbbb970b1cba','offsets')
        source = json.loads(z.read('sources104.json'))
    with zipfile.ZipFile(probe) as z:
        return json.loads(baseline),source,{e:json.loads(z.read(e+'.json')) for e in REVISIONS}


def classify(site,data,stack,src):
    caller = stack[1][1]
    if site=='187':
        require(len(data)==3 and stack[0][1]=='exact','rewrite')
        return {'variants':'B/E construction','source_variants':'P construction',
                'mutation_sources':'mutation construction'}[caller]
    if site=='195':
        require(stack[0][1]=='compile_method' and len(data)==2,'compiler')
        label = data[0].split(':')[1]
        if label=='historical-A':
            require(caller=='historical_comparison','A caller')
            return 'A comparison'
        if label.startswith('B-'):
            require(caller=='test_p8_candidate_reached_mutations','mutation caller')
            return 'mutation construction'
        require(caller=='installed' and label in ('B','E','6b2-legacy','6b2-paired','6b2d2a-U'),'variant')
        return label+' compilation'
    require(stack[0][1]=='source_variants','AST owner')
    path = data[0]
    old,new = [src[e][path] for e in ('e54','stage')]
    if site=='284':
        same(data[1],old['residual'],'residual source')
        require(old['residual']!=new['residual'],'residual drift')
        return 'non-producer AST'
    _,name,signature = data
    method, = [m for m in old['methods'] if m.endswith('.'+name)]
    same(signature,old['methods'][method],'frozen signature')
    same(signature,new['methods'][method],'live signature')
    return ('P' if site=='283' else 'U')+' signature'


def review(baseline,src,docs):
    orders = inventory()
    same(sorted(baseline),sorted(orders),'population')
    live = {k for k in orders if not k.endswith('-E]')}
    registry = {name:[p,r['blob'],v] for p,r in src['stage'].items() for name,v in r['methods'].items()}
    require(len(registry)==6,'method count')
    same(docs['stage']['registry'],registry,'registered code')
    for e,(commit,tree) in REVISIONS.items():
        doc = docs[e]
        same([doc['commit'],doc['tree'],doc['exit']],[commit,tree,0],'revision')
        keys = live if e=='stage' else {k for k,x in baseline.items() if x[0]==e}
        same(sorted(doc['rows']),sorted(keys),'selection')
        for k,r in doc['rows'].items():
            same(r['params'],baseline[k][1],'fixture')
            same(r['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
    results,summary,counts,groups = [],[],Counter(),Counter()
    for k,order in sorted(orders.items()):
        epoch,_,details = baseline[k]
        events = docs[epoch]['rows'][k]['events']
        same([x[:2] for x in events],[x[:2] for x in order],'occurrence order')
        same([x[-1] for x in events],details,'historical explanation')
        live_events = docs['stage']['rows'][k]['events'] if k in live else []
        original = []
        gaps = 0
        for (i,s,code,offset),(_,_,data,rejected,stack,_) in zip(order,events,strict=True):
            same(rejected,2 if s=='187' else 1,'adverse count')
            role = classify(s,data,stack,src)
            if role=='A comparison':
                original.append(data)
            if code=='M':
                require(role=='A comparison','prefix')
                continue
            require(code=='G','scope')
            gaps += 1
            counts[s] += 1
            groups[role] += 1
            results.append(dict(nodeid=k,position=i,event_offset=offset,site=s,role=role,
                caller=stack[1][1],line=stack[1][2],rejections=rejected,credit=0))
        for _,s,data,n,stack,_ in live_events:
            require(s=='195' and classify(s,data,stack,src)=='A comparison','successor scope')
            same(n,1,'successor challenge')
        now = [x[2] for x in live_events]
        if k.endswith('-E]'):
            require(not original and not now,'E transfer')
            relation='historical E only'
        elif k.endswith('-B]'):
            require(not original and len(now)==6,'new comparison')
            relation='successor only'
        elif '[mutation_' in k:
            require(len(original)==6 and not now,'mutation comparison')
            relation='prior prefix only'
        elif len(original)==12:
            same(original,now+now,'paired multiplicity')
            relation='two comparisons to one'
        else:
            same(original,now,'comparison identity')
            require(len(now) in (0,6),'method set')
            relation='same comparison' if now else 'neither'
        if now:
            same(sorted('.'.join(v[0][:-1].split(':')[2:]) for v in now),sorted(registry),'comparison methods')
        summary.append(dict(nodeid=k,gaps=gaps,frozen_A=len(original),successor_A=len(now),relation=relation,credit=0))
    gaps = load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    same(dict(counts),{r['site']:int(r['G']) for r in gaps if r['site'] in SITES},'site counts')
    eligible = [r['nodeid'] for r in summary if r['gaps']]
    require(len(eligible)==216 and len(results)==8800 and sum(len(x) for x in orders.values())==9568,'bounds')
    same(digest(json.dumps(eligible).encode()),'ccf3cf623bdab338d65e47e2f19cdb6a97a4114d01ccca0d10053e93d7323487','cohort')
    report = dict(sites=dict(counts),roles=dict(groups),relations=dict(Counter(r['relation'] for r in summary)),
        live_visits=sum(r['successor_A'] for r in summary),prior_prefix=768,
        gap_rejections=sum(r['rejections'] for r in results),selected_ids=len(eligible),
        reviewed=len(results),unreviewed=sum(int(r['G']) for r in gaps)-len(results),
        inputs=[PROBE,SOURCES],credit=0,wrappers_open=336,decision='BLOCKED',authority='HOLD')
    return results,summary,report


def main(probe,sources):
    rows,ids,report = review(*inputs(probe,sources))
    for name,records in [('occurrences104.csv',rows),('ids104.csv',ids)]:
        path = HERE/name
        with path.open('w',encoding='utf8',newline='') as stream:
            writer = csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
        report[name] = digest(path.read_bytes())
    (HERE/'summary104.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
