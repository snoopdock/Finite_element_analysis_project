"""Verify S1.101 without loading or executing any archived source."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
STAGE = ('9c9bc3f370de3aba213263d14f45add439778145','e038e700fcb9afa37dc9dad11a730426e2f9d3c6')
TOKENS = '169703941afd9155607b8ee8007ff233af1fd3de2fd575aeda5bc1269f6059f0'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def wire(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'))


def same(x,y,reason):
    check(wire(x)==wire(y),reason)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path, pin):
    same(sha(path),pin,'input digest')
    with zipfile.ZipFile(path) as z:
        check(len(z.namelist())==len(set(z.namelist())),'duplicate member')
        return {n[:-5]:json.loads(z.read(n)) for n in z.namelist() if n.endswith('.json')}


def phases(row, failed=False):
    same(row['outcomes'],dict(setup='passed',call='failed' if failed else 'passed',
                              teardown='passed'),'phases')


def tokens(docs,positions,rows):
    keys = {k for k,r in rows.items() if r['adverse']}
    same(len(keys),47,'adverse cohort')
    same(len(positions),62,'receiver cohort')
    for name,d in docs.items():
        same([d['commit'],d['tree'],d['exit']],[*STAGE,int(name=='witness-missing')],'token provenance')
        check(set(d['rows'])==(set(positions) if name=='challenge-clean' else keys),'token selection')
    results = {}
    for k,expected in positions.items():
        base = docs['challenge-clean']['rows'][k]
        phases(base)
        clean, = base['attempts']
        same([clean['target'],clean['restored']],[None,0],'clean control')
        same([r[:4] for r in clean['reads']['single']],expected,'position sequence')
        if k not in keys:
            continue
        raw = docs['witness-clean']['rows'][k]
        phases(raw)
        first, = raw['reads']
        same(first[2:], [*expected[0][1:],0,0], 'original token')
        same(first[:2],clean['reads']['single'][0][4:],'effect site')
        incidental = rows[k]['adverse']=='Boolean and missing'
        suffix = ('TypeError: list indices must be integers or slices, not NoneType'
                  if incidental else 'ObservationUnavailable: C: missing explicit effect token')
        for mode,value,reason in [('boolean',False,'non-integer'),('missing',None,'missing')]:
            w,g = [docs[n+'-'+mode]['rows'][k] for n in ('witness','challenge')]
            phases(w,mode=='missing')
            phases(g)
            for row in (raw,w,g):
                same(row['params'],base['params'],'token parameters')
            same([w['reads'],w['restored']],[[first[:-1]+[value]],1],'unguarded injection')
            if mode=='missing':
                check(w['failure'].rstrip().endswith(suffix),'failure mechanism')
            a,restored = g['attempts']
            same(a,dict(target='single',restored=1,reason=reason,
                        reads={'single':[[value,*clean['reads']['single'][0][1:]]]}),'guard')
            same(restored,clean,'post-injection read')
            same(g['receipts'],base['receipts'],'clean replay')
        results[k] = 'incidental' if incidental else 'explicit'
    same(dict(Counter(results.values())),dict(explicit=41,incidental=6),'missing partition')
    return results


PROJECTION = '55dd4ba971ecf50d33d895f04b1104f015541ddcc09b8b99a9ef6b299d61f788'


def projection(results):
    expected = []
    for backend,reason in [('networkx','networkx_projection_semantic_payload_mismatch'),
                           ('scipy','scipy_native_edge_occurrence_semantic_mismatch')]:
        for field in ('attributes','metadata'):
            for kind in ('nested','numeric','signed','key'):
                for reverse in (False,True):
                    expected.append([backend,field,kind,reverse,
                                     [[[0,1],'clean','restored'],[[0,1],reason,'restored']]])
    same(results,expected,'native challenge')
    return len(results)


def clean_receipt(k, value):
    import re
    raw = wire(value)
    if k.endswith('[mutation_fifo_to_lifo]'):
        return re.sub(r'(?<=generator object check_math\.<locals>\.<genexpr> at )0x[0-9a-f]+(?=>)', '@address', raw)
    return raw


def audit(k,r):
    phases(r)
    base,*trials,again = r['attempts']
    same(base,again,'ordered replay')
    same(clean_receipt(k,r['receipts']),clean_receipt(k,r['replayed']),'receipt replay')
    same([base['target'],base['outcome'],base['restored'],base['injected']],
         [0,'returned',True,None],'clean')
    visits = base['visits']
    passes = base['pass_indices']
    same(sorted(passes+base['reject_indices']),list(range(1,len(visits)+1)),'complete visits')
    same([x['target'] for x in trials],passes,'challenge schedule')
    for name,indices in [('passed',passes),('rejected',base['reject_indices'])]:
        same(base[name],[visits[i-1][0] for i in indices],'site outcomes')
    caught = []
    for i,t in zip(passes,trials,strict=True):
        site,n,_ = visits[i-1]
        same(t['visits'][:i],visits[:i],'entry prefix')
        same(t['calls'][:n],base['calls'][:n],'route prefix')
        same([t['injected'],t['restored']],[site,True],'challenge')
        same([j for j in t['pass_indices'] if j<=i],[j for j in passes if j<i],'prior passes')
        same([j for j in t['reject_indices'] if j<=i],
             [j for j in base['reject_indices'] if j<i]+[i],'exact rejection')
        check(t['rejected'][t['reject_indices'].index(i)]==site,'wrong site')
        if t['outcome']=='returned':
            caught.append(i)
        else:
            same(t['outcome'],'assertion','unexpected stop')
    return base,caught


def classify(base):
    calls = base['calls']
    methods = [x for x in calls if len(x)==4]
    check(all(type(x[2]) is bool and type(x[3]) is bool for x in methods),'policy types')
    flags = {x[2] for x in methods}
    return dict(registered=len(methods),binding='mixed' if len(flags)==2 else
                'eligible' if True in flags else 'ineligible' if flags else 'unobserved',
                drive=calls.count(['drive']),begins=calls.count(['State.begin']),
                commits=calls.count(['State.commit']),projection=sum(x[0]=='projection' for x in calls))


def join(docs,rows,effects):
    groups = {'e46':('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a'),
              'e54':('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91'),
              'measured':('7bc0961fbb92ae975de4c3acca74195460813baa','4a29109c227bbb7d47971fba24dfab357166fbbf'),
              'stage':STAGE}
    live = {k for k,r in rows.items() if r['report']!='94-E'}
    check(len(live)==274 and len(rows)==336 and set(groups)==set(docs),'selection')
    for name,pin in groups.items():
        d = docs[name]
        same([d['commit'],d['tree'],d['epoch'],d['exit']],[*pin,name,0],'revision')
        expected = {k for k in rows if (rows[k]['report'].startswith('94'))==(name=='e46')}
        check(set(d['rows'])==(live if name in ('stage','measured') else expected),'ID set')
    result = []
    counts = Counter()
    for k,r in rows.items():
        frozen = docs['e46' if r['report'].startswith('94') else 'e54']['rows'][k]
        h,old_caught = audit(k,frozen)
        select = [(i,s,c) for i,(s,c) in enumerate(zip(r['site_order'].split(),r['codes'],strict=True),1)
                  if s in ('47','63','91')]
        order = [s for i,s,c in select]
        same(h['passed'],order,'historical order')
        counts.update(frozen=len(order),frozen_caught=len(old_caught))
        entry = dict(nodeid=k,review_id=r['review_id'],historical_positions=wire(select),
                     historical_caught=wire(old_caught),missing=effects.get(k,''),credit=0)
        if k in live:
            m = docs['measured']['rows'][k]
            s = docs['stage']['rows'][k]
            for x in (m,s):
                same(x['params'],frozen['params'],'fixture')
            a,caught = audit(k,m)
            b,other = audit(k,s)
            same(m['attempts'],s['attempts'],'measured/stage routes')
            same(caught,other,'escape status')
            if 'unified_producer' in k and order:
                relation = 'paired'
                same(b['passed']*2,order,'paired visits')
            elif '[mutation_' in k:
                relation = 'mutation'
                same(['63']+b['passed'],order,'original A prefix')
            else:
                relation = 'direct'
                same(b['passed'],order,'successor sequence')
            route = classify(b)
            counts.update(measured=len(b['passed']),caught=len(caught),
                          methods=int(bool(route['registered'])),drivers=int(bool(route['drive'])),
                          projection_ids=int(bool(route['projection'])),projection_calls=route['projection'],
                          challenged=int(bool(b['passed'])),previously_rejected=len(b['rejected']))
            entry.update(relation=relation,**route,visits=wire(b['visits']),passes=wire(b['pass_indices']),
                         caught=wire(caught),route_sha256=hashlib.sha256(wire(b['calls']).encode()).hexdigest())
        else:
            entry.update(relation='historical E only')
        result.append(entry)
    return result,dict(counts)


ROUTES = 'e5a4420f297d72fa8a1dfed00bdcab6ea162ac2a9423835f11133aefca8c8465'
REASONS = '2fc183dff7168684575a6c932c92944f985a929e635b8f298c8526ad866414e1'


def reasons(rows,result):
    ids = {r['nodeid'] for r in result if r.get('caught','[]')!='[]'}
    check(set(rows)==ids and len(ids)==3,'caught ids')
    for k,r in rows.items():
        phases(r)
        clean,changed,replay = r['attempts']
        same(clean,replay,'reason restoration')
        mapping = 'wrong_mapping' in k
        names = (['C: keyed reference','C: result binding'] if mapping else
                 ['B: terminal','B: ordered candidate/effect events'])
        for i,record in enumerate((clean,changed)):
            same(record[:2],[bool(i),[329]*2 if mapping else [345]*3],'reason visits')
            same([e[2] for e in record[2]],[names[i]]*(5 if mapping and not i else 2 if mapping else 1),'specific reason')
            same(record[2][0][1],([262,329] if mapping else [350,345])[i],'origin')


def build(paths,output,root=ROOT):
    occurrences = root/'2026-12-31_100/occurrences.csv'
    positions = root/'2026-12-31_93/positions.json'
    same(sha(occurrences),'d5c062ca87eb84fad01646ab5e54ee3fde7fdc42493db4235c7102ed2cad0b7b','occurrences')
    same(sha(positions),'f607cee817c691080cee833e1f0524e76f00f654b58d914f5ca035490c73c639','positions')
    with occurrences.open() as f:
        rows = {r['nodeid']:r for r in csv.DictReader(f)}
    routes,token,native,why = paths
    effects = tokens(read(token,TOKENS),json.loads(positions.read_bytes()),rows)
    result,counts = join(read(routes,ROUTES),rows,effects)
    reasons(read(why,REASONS)['reason'],result)
    counts['native_pairs'] = projection(read(native,PROJECTION)['projection'])
    same([counts[k] for k in ('frozen','frozen_caught','measured','caught','methods','drivers',
                              'projection_ids','challenged','previously_rejected')],
         [471,4,314,3,268,233,140,148,8],'scope')
    output.mkdir(parents=True,exist_ok=True)
    ledger = output/'routes.csv'
    with ledger.open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=sorted(set().union(*(r.keys() for r in result))),lineterminator='\n')
        writer.writeheader()
        writer.writerows(result)
    summary = dict(credit=0,decision='BLOCKED',authority='HOLD',wrappers_open=len(result),
                   binding=dict(Counter(x['binding'] for x in result if 'binding' in x)),
                   counts=counts,missing=dict(Counter(effects.values())),boolean_accepted=len(effects),
                   routes_sha256=sha(ledger),inputs=[ROUTES,TOKENS,PROJECTION,REASONS])
    (output/'summary101.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    build(list(map(Path,sys.argv[1:-1])),Path(sys.argv[-1]))
