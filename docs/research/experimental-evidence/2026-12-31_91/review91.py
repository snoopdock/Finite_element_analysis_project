"""Reconcile immutable observations without running code from archives."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

ROOT=Path(__file__).resolve().parent.parent
PINS={
 's187/cases.json':'c35fca1f50c259cc090030a070dc8922169a8dfc708bce0eb3c58d6eef5169a7',
 '2026-12-30_88/report.json':'30ff2fafacd332dd3b5a664860f8ab9bcae423d4eb577e16e9b1ba5d05d20ed7',
 '2026-12-30_88/producer.json':'c61289ddfeb5407f06d465a7aa70ced1ae4f4e25d0e81b167ab66ce613f8a841',
 '2026-12-31_89/report89.json':'0fbfd537c5a85b916a1f52d23e53e9ed18bbfc5245f0ddd13ee5884c66ec9067',
 '2026-12-31_90/report90.json':'614f4191c49d4ff2a50e7d395f5b7981e9bd0fb949ed0a2abe3dce662af6ba2a'}
PRODUCERS=sorted(['GraphTraversalEngine._build_adjacency','GraphTraversalEngine._candidate_edges',
 'NativeAdapterGraphTraversalEngine._build_adjacency','NativeAdapterGraphTraversalEngine._candidate_edges',
 'NetworkXGraphTraversalEngine._candidate_edges'])
ALL=sorted(PRODUCERS+['GraphTraversalEngine.walk'])
P='test_f2k6b2_correction_candidates.py'
U='test_f2k6b2d2a_unified_producer.py'
ENV='a1bc673b5b11c6c002463de2f225dd4667f30a66766667e7eb9f2a8c07e7a82c'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def wire(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'))


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def same(a,b,reason):
    require(wire(a)==wire(b),reason)


def read(path,pin,names):
    require(sha(path.read_bytes())==pin,'archive digest')
    with zipfile.ZipFile(path) as z:
        require(sha(z.read('dependencies.txt'))==ENV,'environment')
        return [json.loads(z.read(n+'.json')) for n in names]


def pair(row,receipt,label):
    installs=[t for t in row['installations'] if t[0] in (P,U)]
    same(installs,[[P,'installed',PRODUCERS],[U,'installed',PRODUCERS]],'installation order')
    left,right=row['pairs']
    same([left[0],right[0]],['baseline','actual'],'procedure order')
    same(left[1:],right[1:],'P/U pair')
    same(left[1],'f2k6b2_P_'+label,'procedure identity')
    same(left[2],receipt['live_P_receipt_sha256'],'recorded digest')
    same(sha(wire(left[3]).encode()),left[2],'raw P digest')
    same(receipt['U_procedure_receipt_equal'],True,'historical equality')
    same({k:v for k,v in left[3].items() if k not in ('architecture','baseline_commit','baseline_report_sha256')},
         receipt['observations'],'observations')


def alternative(b,e,info):
    same(dict(b['params'],architecture='E'),e['params'],'E fixture')
    x,y=[r['receipts'][0][1] for r in (b,e)]
    same([x['architecture'],y['architecture']],['B','E'],'variants')
    require(x['variant_id']!=y['variant_id'],'distinct source')
    rx,ry=x['reach'],y['reach']
    same(rx['driver_B'],rx['state'],'driver B reach')
    same(dict(rx,driver_B=0),ry,'E reach')
    copy=json.loads(wire(y))
    if info['route']=='fault':
        ptr,=info['difference_paths']
        require(ptr.endswith('/source'),'source path')
        a,c=x['receipts'],copy['receipts']
        for field in ptr.split('/')[1:-1]:
            key=int(field) if isinstance(a,list) else field
            a,c=a[key],c[key]
        same(c['source'],info['historical_frame'],'E frame')
        require(a['source']!=c['source'],'distinct frames')
        c['source']=a['source']
    same(dict(copy,architecture='B',variant_id=x['variant_id'],reach=rx),x,'paired observations')
    return rx['state']


def mutant(name,old,current):
    require(old['reached'] and all(t[0]==name for t in old['reached']),'mutation activation')
    for field in ('methods','case','actual_events','reached','restored_equal','B'):
        same(old[field],current[field],field)
    require(old['restored_equal'] is True and old['B'][0]=='reject','restoration and order')
    a,b=old['A'],current['A']
    if name=='fifo_to_lifo':
        pattern=r'(?<=<genexpr> at )0x[0-9a-f]+(?=>)'
        a,b=[(v[0],re.subn(pattern,'ADDR',v[1])) for v in (a,b)]
        same(a[1][1],1,'generator display')
    same(a,b,'mathematical verdict')
    same(a[0],'reject' if name in ('fifo_to_lifo','mark_on_pop','reverse_direction') else 'accept','verdict')
    return dict(math=a[0],order='reject',trusted_mutant=current['mutant_trusted'])


def producer_lane(label,calls):
    lanes={k.split(':')[1] for k in calls}-{'historical-A'}
    if label=='association_storage' or label.startswith('untagged_'):
        require(not lanes,'unexpected producer')
        return 'builder/provider only'
    require(lanes in ({'6b2-legacy','6b2d2a-U'},{'6b2-paired','6b2d2a-U'}),'missing producer')
    return 'legacy/U' if '6b2-legacy' in lanes else 'paired/U'


def review(probe,residual,paths):
    records=[]
    for path,pin in zip(paths,PINS.values(),strict=True):
        data=path.read_bytes()
        same(sha(data),pin,'ledger')
        records.append(json.loads(data)['rows'])
    initial,prior,producer,identity,paired=records
    e46,e54,candidate=read(probe,'242b0bbecb055ababa04417c0ee33dfcd824aa9f88fdb03aab841d1b151351e6',
                            ['e46','e54','current'])
    current_mut,=read(residual,'a186618f1b6a388fd2dd821f3d8f3aa21d7f82e1fca2a1a564f662216858e8e0',['residual'])
    same([d['commit'] for d in (e46,e54,candidate,current_mut)],
         ['0ecdc677975285aa7f032a6603ffc9ae60316fb1','1a169dfbd543458676b499a22d96b5e1cbeccfa2']+
         ['7bc0961fbb92ae975de4c3acca74195460813baa']*2,'revision')
    a,b,c=e46['rows'],e54['rows'],candidate['rows']
    require(len(a)==124 and len(b)==212 and set(a).isdisjoint(b) and
            set(a)|set(b)==set(c)==set(initial)==set(prior),'full inventory')
    require(set(paired)<set(producer) and set(identity).isdisjoint(producer),'overlap')
    result={}
    for key,h in sorted((a|b).items()):
        v=c[key]
        same(h['params'],v['params'],'fixture')
        same(initial[key]['historical'],'e46' if key in a else 'e54','epoch')
        for d,status in [(h,'passed'),(v,'failed')]:
            same(d['restored'],True,'method restoration')
            same(d['outcomes'],dict(setup='passed',call=status,teardown='passed'),'phase')
            require(set(d['calls'])<={x[0] for x in d['compiled']},'unbound call')
        require(not v['pairs'] and not v['receipts'] and
                all(x.startswith('<f2k5d:historical-A:') for x in v['calls']),'current reach')
        label=h['params']['label']
        entry=initial[key]
        out=result[key]=dict(boundary=entry['boundary'],current='failed',
            historical_A_calls=sum(v['calls'].values()),original=entry['original'],
            wrapper='INSUFFICIENT_EVIDENCE',prior_inner=prior[key]['inner'])
        (_,payload),=h['receipts']
        if key in a:
            arch=h['params']['architecture']
            require('for edge in self.graph.edges:' in v['failure'],'B/E source stop')
            same([x for x in h['installations'] if x[0]=='test_f2k5d_comparative_feasibility.py'],
                 [['test_f2k5d_comparative_feasibility.py','installed',ALL]],'six methods')
            methods={'.'.join(k[:-1].split(':')[2:]):n for k,n in h['calls'].items()}
            require(methods and all(k.startswith('<f2k5d:'+arch+':') for k in h['calls']),'compiled code')
            same(methods,payload['reach']['methods'],'independent reach')
            out['calls']=sum(methods.values())
            if arch=='E':
                out['states']=alternative(a[key[:-2]+'B]'],h,entry)
                out['scope']='historical E'
                out['source_difference']=entry['route']=='fault'
        elif 'unified_producer' in key:
            require('return candidates' in v['failure'],'P/U source stop')
            pair(h,payload,label)
            out['producer']=producer_lane(label,h['calls'])
            out['pair_sha256']=payload['live_P_receipt_sha256']
        else:
            require('338045c173af1ec9cf50734ba344e3fbe4d4ca4a' in v['failure'],'source pin')
            if label.startswith('mutation_'):
                name=label.removeprefix('mutation_')
                old=payload['production_receipt']
                row=current_mut['rows'][key]
                same(row['params'],h['params'],'mutation fixture')
                same(row['outcomes']['call'],'passed','successor')
                methods=[k[:-1].split(':')[-1] for k in h['calls'] if k.startswith('<f2k5d:B-'+name+':')]
                compiled=[k[:-1].split(':')[-1] for k,_ in h['compiled'] if k.startswith('<f2k5d:B-'+name+':')]
                same(sorted(compiled),sorted(old['methods']),'mutated methods compiled')
                if name=='visited_before_exam':
                    same(methods,['begin'],'early stop')
                    same([e[0] for e in old['actual_events']],['candidates'],'no effect')
                    same(row['receipts'][0][1]['examined_mutant'],0,'pre-examination stop')
                else:
                    same(sorted(methods),sorted(compiled),'mutated methods reached')
                out.update(compiled=sorted(compiled),executed=sorted(methods))
                out['mutation']=mutant(name,old,row['receipts'][0][1])
                out['scope']='mutation'
        if key in identity:
            out.update(scope='registered methods',aligned=identity[key]['count'])
        if key in paired:
            out.update(scope='receiver pairs',examined=paired[key]['examined'])
        elif key in producer:
            same(producer[key]['sha256'],out['pair_sha256'],'P successor digest')
            out['scope']='producer receipt'
        same('scope' in out,True,'coverage')
    same(dict(Counter(x['scope'] for x in result.values())),
         {'historical E':62,'mutation':8,'registered methods':153,'receiver pairs':62,'producer receipt':51},'partition')
    same(dict(Counter(x['producer'] for x in result.values() if 'producer' in x)),
         {'paired/U':36,'legacy/U':42,'builder/provider only':6},'producer roles')
    return dict(rows=result,authority='HOLD',credit=0,decision='BLOCKED')


if __name__=='__main__':
    print(json.dumps(review(Path(sys.argv[1]),Path(sys.argv[2]),[ROOT/p for p in PINS]),sort_keys=True,indent=1))
