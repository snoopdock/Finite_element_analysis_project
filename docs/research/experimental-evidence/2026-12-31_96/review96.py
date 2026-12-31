"""Reconcile producer IDs, clean observations and first-hit negative controls."""
from pathlib import Path
from collections import Counter
import json
import sys
from plan96 import target

ROOT=Path(__file__).resolve().parent.parent
for part in ('2026-12-31_89','2026-12-31_91'):
    sys.path.insert(0,str(ROOT/part))
from review91 import read, require, same, sha, wire

PIN="0fe7fefd4363f60160b88db7004752a5ee7d4a072f87dcaba78204cd420b6e33"
HIST=('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91')
MEASURED=('7bc0961fbb92ae975de4c3acca74195460813baa','4a29109c227bbb7d47971fba24dfab357166fbbf')
P='tests/structural_organization/test_f2k6b2_correction_candidates.py'
U='tests/structural_organization/test_f2k6b2d2a_unified_producer.py'
HIST_TAG={'legacy/U':'6b2-legacy','paired/U':'6b2-paired'}
MEASURED_TAG={'legacy/U':'legacy','paired/U':'trusted'}


def delta(line,change):
    before,after=change
    if line==269:
        require(type(before) is int and before in (2,3),'cap')
        same(after,before+1,'examined')
    elif line==370:
        same(change,['TraversalResult',None],'legacy comparison')
    elif line==443:
        same(change,[[0,1],[1,0]],'reverse')
    elif line in (463,560):
        same(change,[3 if line==463 else 2,0],'truncated rows')
    elif line==478:
        require(bool(before),'fallback rows')
        same(after,[],'removed incidences')
    else:
        same(after,[*before,'extra'],'added witness')


def check_attempt(row,lanes,inject,line,params,change):
    same(row['params'],params,'parameters')
    same(row['restored'],True,'restoration')
    failed=inject!='clean'
    same(row['outcomes'],dict(setup='passed',call='failed' if failed else 'passed',teardown='passed'),'phase')
    same(row['passes'],lanes[:-1] if failed else lanes,'positive assertion')
    same(row['rejections'],[[inject,line]] if failed else [],'assertion site')
    same([hit[:2] for hit in row['hits']],[[l,change] for l in lanes],'witness')
    if failed:
        require('assert ' in row['failure'] and not row['receipts'],'negative witness')
    return row['producers']


def ledger(path,pin):
    require(sha(path.read_bytes())==pin,'ledger')
    return json.loads(path.read_bytes())['rows']


def verify(path,cases,decisions,prior,census):
    frozen,=read(census,'242b0bbecb055ababa04417c0ee33dfcd824aa9f88fdb03aab841d1b151351e6',['e54'])
    same([frozen['commit'],frozen['tree']],HIST,'census revision')
    cases=ledger(cases,'c35fca1f50c259cc090030a070dc8922169a8dfc708bce0eb3c58d6eef5169a7')
    decisions=ledger(decisions,'bc51e366b42bda058d1c21e6e9e0965051f8d988163e037a7acb89e682887be8')
    prior=ledger(prior,'c61289ddfeb5407f06d465a7aa70ced1ae4f4e25d0e81b167ab66ce613f8a841')
    ids={k for k,v in decisions.items() if v['scope']=='producer receipt'}
    same(sha(json.dumps(sorted(ids)).encode()),'5a6dd10adcd8eac72b1fc98821a03fbdadb9da27e6da55a472fb4ad7b691c711','IDs')
    names=['e54-clean','e54-P','e54-U','measured-clean','measured-M']
    docs=read(path,PIN,names)
    for name,doc in zip(names,docs,strict=True):
        epoch,inject=name.split('-')
        same([doc['epoch'],doc['inject'],doc['exit']],[epoch,inject,int(inject!='clean')],'execution')
        same([doc['commit'],doc['tree']],HIST if epoch=='e54' else MEASURED,'revision')
        require(set(doc['rows'])==ids,'population')
        same(doc['sources'][P]['blob'],'3711651607f9d63f70b96789c35001c25a01f8e5','procedure blob')
        same(doc['sources'][U]['blob'],'e4add8beddd1a6b3765839cc4d746edcc1ada3a4','entry blob')
        same(doc['sources'],docs[0]['sources'],'source sites')
    result={}
    for k in sorted(ids):
        h,p,u,m,f=[d['rows'][k] for d in docs]
        params=h['params']
        label=params['label']
        same(k,U+'::test_u_reapply_comparative_controls['+label+']','case ID')
        same(sha(json.dumps(params,sort_keys=True).encode()),cases[k]['fixture_sha'],'fixture')
        same(params['procedure'],cases[k]['procedure'],'procedure')
        line,local=target(label)
        change=h['hits'][0][1]
        delta(line,change)
        lane=decisions[k]['lane']
        hist=check_attempt(h,['P','U'],'clean',line,params,change)
        current=check_attempt(m,['M'],'clean',line,params,change)
        for row,lanes,inject,positive in ((p,['P'],'P',h),(u,['P','U'],'U',h),(f,['M'],'M',m)):
            negative=check_attempt(row,lanes,inject,line,params,change)
            same(row['hits'],positive['hits'][:len(lanes)],'prefix reach')
            same(negative,positive['producers'][:row['hits'][-1][-1]],'producer prefix')
        same(h['pair'],[m['receipts'],m['receipts']],'P/U/M receipt')
        same(p['pair'],[[],[]],'P stop')
        same(u['pair'],[m['receipts'],[]],'U stop')
        (prop,payload),=m['receipts']
        same(prop,'f2k6b2_P_'+label,'property')
        (_,outer),=h['receipts']
        digest=sha(wire(payload).encode())
        same(digest,prior[k]['sha256'],'prior receipt')
        same(outer['live_P_receipt_sha256'],digest,'live receipt')
        same(outer['U_procedure_receipt_equal'],True,'wrapper equality')
        same(outer['observations'],{a:b for a,b in payload.items() if a not in
             ('architecture','baseline_commit','baseline_report_sha256')},'U observations')
        archived=frozen['rows'][k]
        same(archived['params'],params,'archived fixture')
        same(archived['receipts'],h['receipts'],'historical replay')
        counts={key:n for key,n in archived['calls'].items() if ':historical-A:' not in key}
        scope=classify(label,lane,h,m,counts)
        if 'reach' in payload:
            same(dict(Counter(method+':'+tag for tag,method in current)),payload['reach'],'reach counters')
        result[k]=dict(scope=scope,method_order=[method for _,method in current],
                       before_assertion=m['hits'][0][2],site=line,local=local,
                       assertion=h_source(docs[0],line),change=change,receipt_sha256=digest,
                       predicate='CURRENT_EQUIVALENCE_VERIFIED',wrapper='INSUFFICIENT_EVIDENCE',credit=0)
    same(dict(Counter(v['scope'] for v in result.values())),
         dict(legacy=42,trusted=3,builder=1,untagged=5),'scope')
    return dict(rows=result,artifact_sha256=PIN,credit=0,authority='HOLD',decision='BLOCKED')


def h_source(doc,line):
    return doc['sources'][P]['sites'][str(line)]


def classify(label,lane,h,m,counts):
    history,current=h['producers'],m['producers']
    observed=Counter('<f2k5d:'+tag+':'+fn.replace('.',':')+'>' for tag,fn in history)
    same(dict(observed),counts,'S1.91 independent call census')
    pre=m['hits'][0][2]
    same([x[2] for x in h['hits']],[pre,len(current)+pre],'reach at assertion')
    if lane=='builder/provider only':
        require(label=='association_storage' or label.startswith('untagged_'),'scope mismatch')
        same([history,current,pre],[[],[],0],'unexpected graph producer')
        return 'builder' if label=='association_storage' else 'untagged'
    require(type(pre) is int and 0<pre<=len(current),'no actual producer')
    methods=[fn for _,fn in current]
    same(current,[[MEASURED_TAG[lane],fn] for fn in methods],'receiver policy')
    same(history,[[tag,fn] for tag in (HIST_TAG[lane],'6b2d2a-U') for fn in methods],'method order')
    return MEASURED_TAG[lane]


if __name__=='__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),sort_keys=True,indent=1))
