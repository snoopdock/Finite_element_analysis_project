"""S1.98. Reconcile the pinned observation archive without executing its contents."""
import csv
import json
from collections import Counter
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'2026-12-31_97'))
from review97 import ledger, same, require, sha, wire, read, HIST, MEASURED, MATCH

ARCHIVE='51f07f0b20605466f644ed05b042264894bccb85d0f09bd620ebcc9e00d93a9e'
E46=('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a')
HISTORICAL='HISTORICAL_ONLY_OR_INAPPLICABLE_WITH_REASON'
FAIL='CURRENT_BEHAVIOR_FAILS'
OPEN='INSUFFICIENT_EVIDENCE'
BOUNDARIES={
 'test_qualified_prior_control_on_actual_variant':('frozen adjacency rewrite',55,'for edge in self.graph.edges:'),
 'test_actual_focused_control':('normalized production blob',45,'338045c173af1ec9cf50734ba344e3fbe4d4ca4a'),
 'test_u_reapply_comparative_controls':('frozen producer rewrite',55,'return candidates')}


def inputs(root):
    result=[]
    for file,pin in [('s187/cases.json','c35fca1f50c259cc090030a070dc8922169a8dfc708bce0eb3c58d6eef5169a7'),
                     ('2026-12-31_97/report97.json','e46c85030e8123d758bcf1fb3002c1ef813f44e1f056440abccaf631a3592132')]:
        data=(root/file).read_bytes()
        same(sha(data),pin,'input ledger')
        result.append(json.loads(data)['rows'])
    return (*result,*(ledger(n) for n in ['decisions','report93','report94','report95','report96']))


def source_stop(k,row,decision):
    reason,line,signature=BOUNDARIES[k.split('::')[1].split('[')[0]]
    path='tests/structural_organization/'+('test_f2k6_production_traversal.py' if line==45 else 'test_f2k5d_comparative_feasibility.py')
    same(row['outcomes'],dict(setup='passed',call='failed',teardown='passed'),'current phase')
    same(row['events'][-1][:3],[path,line,'entered'],'last entry')
    require(signature in row['failure'] and not row['receipts'],'failure signature')
    same([decision['source_reason'],decision['source'],decision['wrapper'],decision['credit']],
         [reason,HISTORICAL,OPEN,0],'source scope')
    return reason


def check_token(d,guard,ordered):
    token=d['token']
    same(token['unguarded_exact_type'],FAIL,'exact type')
    same(guard['measured']['boolean']['single'][0],'non-integer','successor')
    paired=token['frozen_common']=='accepted'
    same([token['frozen_asymmetric'],token['frozen_common']],
         ['rejected by P/U equality','accepted'] if paired else ['accepted','not paired'],'symmetric challenge')
    if token['missing']=='null index':
        same(ordered['explicit_rejection'],FAIL,'null index')
        same(guard['measured']['missing']['single'][0],'missing','guard scope')
        return 'Boolean and missing'
    same(token['missing_equivalence'],MATCH,'explicit check')
    return 'Boolean'


def allocate(dec,last,e,f,p):
    groups={}
    def put(k,step,predicate):
        require(k in dec and k not in groups,'overlap or foreign ID')
        groups[k]=(step,predicate)
    for k,d in dec.items():
        if d['behavior']==MATCH:
            put(k,'92',d['predicate'])
    for k,r in e.items():
        same(r['B'],k[:-2]+'B]','paired ID')
        same([r['predicate'],r['E_installation']],[MATCH,HISTORICAL],'paired result')
        put(k,'94-E','historical installation')
        put(r['B'],'94-B',r['expression'])
    for step,rows,field in [('95',f,'expression'),('96',p,'assertion'),('97',last,None)]:
        for k,r in rows.items():
            same(r['predicate' if field else 'ordered_events'],MATCH,'predicate')
            put(k,step,r[field] if field else 'ordered candidate/effect events')
    require(set(groups)==set(dec),'missing ID')
    return groups


def trace(doc,row,sites):
    seq=[]
    for path,line,kind,*detail in row['events']:
        if kind!='pass':
            continue
        source=doc['sources'][path]
        key=(path,source['blob'],line)
        statement=source['sites'][str(line)]
        same(sites.setdefault(key,statement),statement,'assertion text')
        seq.append(key)
    return seq


def compare(h,c):
    prefix=0
    for a,b in zip(h,c):
        if a!=b:
            break
        prefix+=1
    return dict(frozen=len(h),measured=len(c),common_site_prefix=prefix,
                absent_sites=len(set(h)-set(c)),additional_sites=len(set(c)-set(h)),
                frozen_order=sha(wire(h).encode()),measured_order=sha(wire(c).encode()))


def build(archive,out,root=ROOT):
    cases,last,dec,guards,e,f,p=inputs(root)
    groups=allocate(dec,last,e,f,p)
    a,b,c=read(archive,ARCHIVE,['e46','e54','current'])
    for doc,rev,status in [(a,E46,0),(b,HIST,0),(c,MEASURED,1)]:
        same([doc['commit'],doc['tree'],doc['exit']],[*rev,status],'revision')
    require(len(dec)==336 and set(cases)==set(dec)==set(c['rows'])==set(a['rows'])|set(b['rows'])
            and set(a['rows']).isdisjoint(b['rows']),'population')
    sites={}
    rows=[]
    counts={}
    orders={}
    for k in sorted(dec):
        entry,d=cases[k],dec[k]
        epoch='e46' if k in a['rows'] else 'e54'
        doc=a if epoch=='e46' else b
        old,new=doc['rows'][k],c['rows'][k]
        same(old['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'historical phase')
        same(old['params'],new['params'],'parameters')
        fixture=json.loads(wire(old['params']),parse_constant=lambda value:{'nonfinite_float':value})
        same(sha(json.dumps(fixture,sort_keys=True).encode()),d['fixture'],'fixture')
        same([epoch,d['fixture'],d['entry_blob'],d['original_failure']],
             [entry['historical'],entry['fixture_sha'],entry['entry_blob'],entry['junit']['failure_sha256']],'provenance')
        for item in (doc,c):
            same(item['sources'][k.split('::')[0]]['blob'],d['entry_blob'],'entry blob')
        reason=source_stop(k,new,d)
        hist,now=trace(doc,old,sites),trace(c,new,sites)
        require(now==hist[:len(now)] and len(now)<len(hist),'ordered site prefix')
        orders[k]=hist
        x,y=Counter(hist),Counter(now)
        for site in set(x)|set(y):
            tally=counts.setdefault(site,Counter())
            tally.update(frozen=x[site],measured=y[site],frozen_ids=int(site in x),
                         measured_ids=int(site in y),absent_ids=int(site in x and site not in y))
        step,predicate=groups[k]
        adverse=check_token(d,guards[k],last.get(k,{})) if 'token' in d else ''
        rows.append(dict(nodeid=k,epoch=epoch,source_stop=reason,report=step,predicate=predicate,
                         unguarded_failure=adverse,wrapper=OPEN,credit=0,entry_blob=d['entry_blob'],
                         fixture=d['fixture'],original_failure=d['original_failure'],**compare(hist,now)))
    same(dict(Counter(r['unguarded_failure'] for r in rows)),{'':289,'Boolean':41,'Boolean and missing':6},'failures')
    numbers={k:i for i,k in enumerate(sorted(sites),1)}
    for row in rows:
        seq=[numbers[t] for t in orders[row['nodeid']]]
        row['frozen_site_order']=' '.join(map(str,seq))
        row['missing_site_ids']=' '.join(map(str,sorted(set(seq)-set(seq[:row['measured']]))))
    site_rows=[dict(site=numbers[k],file=k[0],blob=k[1],line=k[2],expression=sites[k],**counts[k]) for k in sorted(sites)]
    out.mkdir(exist_ok=True,parents=True)
    hashes={}
    for name,table in [('wrappers.csv',rows),('sites.csv',site_rows)]:
        path=out/name
        with path.open('w',encoding='utf-8',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(table[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(table)
        hashes[name]=sha(path.read_bytes())
    same(sum(r['absent_ids'] for r in site_rows),sum(r['absent_sites'] for r in rows),'incidence totals')
    summary=dict(files=hashes,archive=ARCHIVE,wrappers=len(rows),credit=0,decision='BLOCKED',authority='HOLD',
        groups=dict(Counter(r['report'] for r in rows)),stops=dict(Counter(r['source_stop'] for r in rows)),
        unguarded_ids=sha(json.dumps(sorted(r['nodeid'] for r in rows if r['unguarded_failure'])).encode()),
        boolean=47,missing_subset=6,sites=len(sites),
        sites_with_absent_ids=sum(bool(r['absent_ids']) for r in site_rows),
        frozen_only=sum(not r['measured'] for r in site_rows),measured_only=sum(not r['frozen'] for r in site_rows),
        shared=sum(bool(r['frozen'] and r['measured']) for r in site_rows),
        ids_with_absent_sites=sum(bool(r['absent_sites']) for r in rows),
        totals={key:sum(r[key] for r in rows) for key in ('frozen','measured','common_site_prefix','absent_sites','additional_sites')})
    (out/'summary98.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
