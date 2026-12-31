"""Reconcile S1.89 evidence without importing any artifact member."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sha = lambda b: hashlib.sha256(b).hexdigest()


def wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def equal(x, y, label):
    check(wire(x)==wire(y), label)


def split_sites(doc, key, epoch):
    """Separate explicitly identified setup and source checks, preserving all offsets."""
    retained, separate = [], []
    entry = key.split('::')[0]
    for index,(file,line,kind,*detail) in enumerate(doc['rows'][key]['events']):
        if kind!='pass' or file==entry:
            continue
        blob = doc['sources'][file]['blob']
        if epoch=='e46' and line in EXCEPTIONS.get(blob, ()):
            separate.append([index,file,blob,line])
        else:
            retained.append(([file,blob,line],index,detail))
    return retained, separate


EXCEPTIONS = {
    '3cc226d392de855a8d73d4056eed3c2f23d64047': (51,53,115,116,118,138,142),
    '3711651607f9d63f70b96789c35001c25a01f8e5': (29,),
    'd6a42f4eec9ef76f3ac88bbe2d17b90566c168be': (42,44,45,47),
    '863b41b08397dadd145119a8f45e5e07f4f091d1': (48,),
}


def compare(a, b, key, epoch):
    old, new = a['rows'][key], b['rows'][key]
    equal(old['params'],new['params'],'fixture')
    x, left = split_sites(a,key,epoch)
    y, right = split_sites(b,key,epoch)
    check(x and y, 'empty helper sequence')
    equal([s[0] for s in x],[s[0] for s in y],key)
    return dict(count=len(x), historical_separate=left, current_separate=right,
                differing_offsets=[[l[1],r[1]] for l,r in zip(x,y) if wire(l[2])!=wire(r[2])],
                long_offsets=[[l[1],r[1]] for l,r in zip(x,y)
                              if any(len(v)>=1200 for v in l[2]+r[2])])


FORWARD = ['tests/structural_organization/test_f2k6_production_traversal.py',
           'production_observed.<locals>.counted.<locals>.forwarded',98]


def exception(old, now, past_fault, current_fault):
    a, = old['exceptions']
    b, = now['exceptions']
    check(a['frames'].count(FORWARD)==1, 'forwarding frame')
    equal(dict(a,frames=[f for f in a['frames'] if f!=FORWARD]), b, 'propagation')
    kind = 'identity' if a['marker'] else 'message'
    for baseline, fault in ((old,past_fault),(now,current_fault)):
        equal(fault['params'],baseline['params'],'fault fixture')
        equal(fault['exceptions'],[dict(baseline['exceptions'][0],injected=kind)],'fault target')
        equal(fault['rejected'],[a['site']],'rejection site')
        equal(fault['outcomes'],dict(setup='passed',call='failed',teardown='passed'),'rejection')
    return dict(control=kind, historical=a, current=b)


def review(path):
    equal(sha(path.read_bytes()),'8f1f82520a72dd76d9a5fe6b28b9f61ddb2dd16175bf9dc98596dd5eaf1781ff','archive')
    z=zipfile.ZipFile(path)
    equal(sha(z.read('dependencies.txt')),'a1bc673b5b11c6c002463de2f225dd4667f30a66766667e7eb9f2a8c07e7a82c','environment')
    trees=dict(e46='123468e18bb6a889b22ec703ea66ab00fce7337a',
               e54='12760070c4f874e5df075c81627a1c53cae44c91',
               candidate='4a29109c227bbb7d47971fba24dfab357166fbbf')
    def read(name):
        d=json.loads(z.read(name+'.json'))
        equal(d['mode'],name,'mode')
        equal(d['tree'],trees[name.removesuffix('_fault')],'source')
        equal(d['exit'],int(name.endswith('_fault')),'exit')
        return d
    current=read('candidate')
    faults=[read(m+'_fault')['rows'] for m in ['e54','candidate']]
    result={}
    for epoch in ['e46','e54']:
        history=read(epoch)
        for key,row in history['rows'].items():
            check(key not in result,'duplicate')
            candidate=current['rows'][key]
            for sample in [row,candidate]:
                equal(sample['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'baseline')
            check(candidate['receipts'][-1][0]=='binding_at_call' and candidate['receipts'][-1][1],'reach')
            out=compare(history,current,key,epoch)
            if 'exceptions' in row or 'exceptions' in candidate:
                out['exception']=exception(row,candidate,faults[0][key],faults[1][key])
            result[key]=dict(epoch=epoch,**out)
    equal(sorted(result),sorted(current['rows']),'cohort')
    equal(dict(Counter(x['epoch'] for x in result.values())),dict(e46=62,e54=91),'sizes')
    targets={k:x['exception']['control'] for k,x in result.items() if 'exception' in x}
    equal(dict(Counter(targets.values())),dict(identity=1,message=7),'fault types')
    for fault in faults:
        equal(sorted(fault),sorted(targets),'controls')
    equal([sum(len(x[n]) for x in result.values()) for n in ('historical_separate','current_separate')],
          [34,955],'source and setup')
    equal(sum(x['count'] for x in result.values()),6579,'aligned sites')
    return dict(rows=result,authority='HOLD',credit=0,wrapper='INSUFFICIENT_EVIDENCE')


if __name__=='__main__':
    print(json.dumps(review(Path(sys.argv[1])),sort_keys=True,indent=1))
