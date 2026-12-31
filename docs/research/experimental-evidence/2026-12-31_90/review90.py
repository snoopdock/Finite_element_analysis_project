"""Reconcile S1.90 receiver observations against the pinned e54 record and S1.88."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import zipfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'2026-12-30_88'))
from qualify import classify

CANDIDATE='7bc0961fbb92ae975de4c3acca74195460813baa'
TREE='4a29109c227bbb7d47971fba24dfab357166fbbf'
ENV='a1bc673b5b11c6c002463de2f225dd4667f30a66766667e7eb9f2a8c07e7a82c'
PINS={'history':'51f07f0b20605466f644ed05b042264894bccb85d0f09bd620ebcc9e00d93a9e',
      'experiment':'f9574e35ea5c76d266e9dd9d32066ecff1430cdbf509f47b399eb4fe20ed37c0',
      'qualified':'a64bb9a5d6956e9e41134667133d570928f152bfd0cf60cdd17c3f06445b9c05',
      'pair':'a1308951f5deb5622a41d10ffa0595df17d31b30f78fc10cf3139895cb69420f'}

def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)


def check(ok,label):
    if not ok:
        raise ValueError(label)


def same(left,right,label):
    check(wire(left)==wire(right),label)


def read(path,group,mode):
    check(digest(path.read_bytes())==PINS[group],group)
    with zipfile.ZipFile(path) as archive:
        check(digest(archive.read('dependencies.txt'))==ENV,'environment')
        doc=json.loads(archive.read(mode+'.json'))
    identity=(doc['commit'],doc['tree'])
    expected=('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91')
    check(identity==(expected if mode=='e54' else (CANDIDATE,TREE)),'identity')
    return doc['rows']


def receipt(key,old,new):
    label=key.split('[')[1][:-1]
    (historical,prior),=old['receipts']
    name,payload=new['receipts'][0]
    if 'production_receipt' in prior:
        same(historical,'f2k6_'+label,'historical B label')
        same(name,prior['historical_property'],'property')
        original=prior['production_receipt']
        check(original['variant_id']!=payload['variant_id'],'source variant')
        same(dict(payload,variant_id=original['variant_id']),original,'B payload')
        kind,bindings=new['receipts'][1]
        check(kind=='binding_at_call' and bindings and all(b[2] is True for b in bindings),'trust')
        return 'B',len(bindings)
    same(historical,'f2k6b2d2a_U_control_'+label,'historical U label')
    same(name,'f2k6b2_P_'+label,'P label')
    check(prior['U_procedure_receipt_equal'] is True,'historical P/U')
    same(digest(wire(payload).encode()),prior['live_P_receipt_sha256'],'P digest')
    same({k:v for k,v in payload.items() if k not in ('architecture','baseline_commit','baseline_report_sha256')},
         prior['observations'],'U observations')
    return 'P',0


def outcome(row,passed):
    same(row['outcomes'],dict(setup='passed',call='passed' if passed else 'failed',teardown='passed'),'phase')
    check(not row.get('missing'),'route')


def pairs(history,pair,prior_file):
    check(digest(prior_file.read_bytes())=='30ff2fafacd332dd3b5a664860f8ab9bcae423d4eb577e16e9b1ba5d05d20ed7','ledger')
    ledger=json.loads(prior_file.read_bytes())['rows']
    selected={k for k,r in ledger.items() if 'paired_examined' in r}
    clean=read(pair,'pair','clean')
    forward=read(pair,'pair','forwarded')
    check(len(selected)==62 and selected==set(clean)==set(forward),'inventory')
    frozen=read(history,'history','e54')
    results={}
    for key in sorted(selected):
        h,c,f=frozen[key],clean[key],forward[key]
        same(h['params'],c['params'],'historical fixture')
        same(c['params'],f['params'],'paired fixture')
        outcome(h,True)
        outcome(c,True)
        outcome(f,ledger[key]['inner']=='pass')
        same(classify(f),ledger[key]['inner'],'signature')
        route,bindings=receipt(key,h,c)
        results[key]=dict(route=route,forwarded=classify(f),registered='passed',
                          examined=ledger[key]['paired_examined'],binding_calls=bindings,
                          payload_sha256=digest(wire(c['receipts'][0]).encode()))
    same(dict(Counter(x['route'] for x in results.values())),dict(B=29,P=33),'routes')
    return results,clean


def validate_pending(returns, pending, count):
    check(returns and type(count) is int and count>=0,'scope')
    expected=[]
    for owner,node,batch in returns:
        check(owner and node,'receiver')
        for token,neighbor in batch:
            check(type(token) is int and token>=0,'candidate token')
            expected.append([token,node,neighbor])
    check(len(pending)==count,'examined')
    for token,node,neighbor,depth in pending:
        check(type(token) is int and type(depth) is int,'pending types')
    same([x[:3] for x in pending],expected[:count],'ordered effects')


def fault_check(mode,row,baseline):
    outcome(row,mode=='boolean')
    same(row['params'],baseline['params'],'fault input')
    name,probe=row['receipts'][0]
    same(name,'pending_probe','probe')
    first=baseline['receipts'][0][1]['pending'][0]
    same(first[0],0,'control position')
    value=None if mode=='missing' else False
    same(probe['injected'],[[first[1],0,value]],'injection')
    same(probe['invalid'],[0],'invalid offset')
    same(probe['pending'][0],[value,*first[1:]],'observed effect')
    if mode=='boolean':
        same(probe['pending'][1:],baseline['receipts'][0][1]['pending'][1:],'remaining effects')
        a,b=row['receipts'][1:],baseline['receipts'][1:]
        check(a==b and wire(a)!=wire(b),'equality blind spot')
        return 'missed'
    if mode=='strict':
        check('AssertionError: S190: non-integer pending occurrence' in row['failure'],'wrong rejection')
        return 'strict rejection'
    reason=('TypeError: list indices must be integers or slices, not NoneType'
            if '[igraph_' in row['id'] else 'ObservationUnavailable: C: missing explicit effect token')
    check(reason in row['failure'],'wrong failure')
    return 'null index' if '[igraph_' in row['id'] else 'missing effect'


def review(history,pair,experiment,qualified,prior):
    results,clean=pairs(history,pair,prior)
    baseline=read(experiment,'experiment','baseline')
    check(set(baseline)==set(results),'positive controls')
    qualified_rows=read(qualified,'qualified','baseline')
    check(set(qualified_rows)==set(results),'strict inventory')
    selected=set()
    for key,summary in results.items():
        row=baseline[key]
        for positive in (row,qualified_rows[key]):
            outcome(positive,True)
            same(positive['params'],clean[key]['params'],'positive input')
            same(positive['receipts'][1:],clean[key]['receipts'],'noninterference')
        same(row['receipts'],qualified_rows[key]['receipts'],'strict noninterference')
        name,probe=row['receipts'][0]
        check(name=='pending_probe' and not probe['invalid'] and not probe['injected'],'baseline')
        label,returns=row['receipts'][-1]
        check(label=='registered_returns','return observation')
        validate_pending(returns,probe['pending'],summary['examined'])
        summary['strict_baseline']='passed'
        if key.endswith('[alias_swap]'):
            same([v[0] for v in probe['pending']],[1,0],'reversal')
            summary['scope']='alias reversal'
        elif not summary['examined']:
            summary['scope']='no examined edges'
        else:
            summary['scope']='fault pair'
            selected.add(key)
    check(len(selected)==47,'fault cohort')
    for group,path,mode in [('experiment',experiment,'missing'),('experiment',experiment,'boolean'),
                            ('experiment',experiment,'strict'),('qualified',qualified,'strict')]:
        rows=read(path,group,mode)
        check(set(rows)==selected,'fault inventory')
        for key,row in rows.items():
            disposition=fault_check(mode,dict(row,id=key),baseline[key])
            results[key][group+'_'+mode]=disposition
    same(sum(r['examined'] for r in results.values()),131,'effect total')
    return dict(rows=results,credit=0,authority='HOLD',wrapper='INSUFFICIENT_EVIDENCE')


if __name__=='__main__':
    report=review(*map(Path,sys.argv[1:]),HERE.parent/'2026-12-30_88/report.json')
    print(json.dumps(report,indent=1,sort_keys=True))
