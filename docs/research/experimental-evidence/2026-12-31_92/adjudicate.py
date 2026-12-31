"""S1.92. Apply decisions to named predicates. Never change historical credit."""
from collections import Counter
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent.parent
for directory in ('2026-12-31_89','2026-12-31_91'):
    sys.path.insert(0,str(ROOT/directory))
import review89
from review91 import PINS, read, require, same, sha, wire, review

HIST='HISTORICAL_ONLY_OR_INAPPLICABLE_WITH_REASON'
OPEN='INSUFFICIENT_EVIDENCE'
MATCH='CURRENT_EQUIVALENCE_VERIFIED'
FAIL='CURRENT_BEHAVIOR_FAILS'
E54=('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91')
CURRENT=('7bc0961fbb92ae975de4c3acca74195460813baa','4a29109c227bbb7d47971fba24dfab357166fbbf')
WITNESS='d02dd99ff6e36c839b0cb46d43d4914fef6f70a3d8e366079a1e9eb01f1ec0e1'
CONTROL='504bd2de631845cf1f2434fc9afef2fd5dea1e5ef6c5c6ae4cf7bc67984633e4'
CENSUS='242b0bbecb055ababa04417c0ee33dfcd824aa9f88fdb03aab841d1b151351e6'
QUALIFIED='a64bb9a5d6956e9e41134667133d570928f152bfd0cf60cdd17c3f06445b9c05'
RESIDUAL='a186618f1b6a388fd2dd821f3d8f3aa21d7f82e1fca2a1a564f662216858e8e0'


def verified(data,pin):
    same(sha((json.dumps(data,sort_keys=True,indent=1)+'\n').encode()),pin,'reconstruction')
    return data['rows']


def observations(path,pin,names,keys):
    samples={}
    for name,doc in zip(names,read(path,pin,names),strict=True):
        epoch,mode=name.split('-')
        same((doc['commit'],doc['tree']),E54 if epoch=='e54' else CURRENT,'revision')
        same(doc['mode'],mode,'mode')
        require(set(doc['rows'])==keys,'population')
        samples[name]=doc['rows']
    return samples


def phases(row,passed):
    same(row['outcomes'],dict(setup='passed',call='passed' if passed else 'failed',teardown='passed'),'phase')


def asymmetric(single,both):
    same(single['stops'],[['test_u_reapply_comparative_controls',251]],'comparison site')
    same(both['stops'],[],'symmetric stop')
    p,u=single['emissions']
    a,b=both['emissions']
    same([p[0],u[0],a[0],b[0]],['baseline','actual']*2,'lanes')
    same(a[1:],b[1:],'common output')
    same(u[1:],b[1:],'repeatability')
    require(p[1:]==u[1:] and wire(p[1:])!=wire(u[1:]),'typed difference')


def challenge(key,params,samples,controls):
    paired='unified_producer' in key
    igraph='[igraph_' in key
    clean=samples['measured-clean'][key]['reads'][0]
    same(clean[-2:],[0,0],'original token')
    for batch in (samples,controls):
        for name,rows in batch.items():
            r=rows[key]
            same(r['params'],params,'fixture')
            epoch,mode=name.split('-')
            passed=mode not in ('missing','strict') and not (paired and name=='e54-boolean')
            phases(r,passed)
            expected=clean[:-1]+[{'clean':0,'missing':None}.get(mode,False)]
            if batch is controls:
                lanes=(['P','U'] if mode=='common' else ['U']) if paired and epoch=='e54' else ['single']
                reads=[expected+[lane] for lane in lanes]
            else:
                reads=[expected]
            same(r['reads'],reads,'effect site, position and value')
            same(r['restored'],0 if mode=='clean' else len(reads),'restoration')
            if mode=='missing':
                reason=('TypeError: list indices must be integers or slices, not NoneType' if igraph
                        else 'ObservationUnavailable: C: missing explicit effect token')
                require(reason in r['failure'],'wrong missing-token failure')
            if mode=='strict':
                require('AssertionError: S190: non-integer pending occurrence' in r['failure'],'strict failure')
    if paired:
        asymmetric(controls['e54-boolean'][key],controls['e54-common'][key])
    same(samples['measured-clean'][key]['receipts'],controls['measured-clean'][key]['receipts'],'noninterference')
    return dict(site=clean,missing='null index' if igraph else 'explicit rejection',
                missing_equivalence=OPEN if igraph else MATCH,
                frozen_asymmetric='rejected by P/U equality' if paired else 'accepted',
                frozen_common='accepted' if paired else 'not paired',
                unguarded_exact_type=FAIL,strict_successor='clean accepted, Boolean rejected')


def original_boundary(key,old,current,entry):
    phases(old,True)
    phases(current,False)
    same(old['params'],current['params'],'original parameters')
    require(current['restored'] is True and not current['receipts'],'wrapper boundary')
    if 'comparative_feasibility' in key:
        reason='frozen adjacency rewrite'
        signature='for edge in self.graph.edges:'
    elif 'unified_producer' in key:
        reason='frozen producer rewrite'
        signature='return candidates'
    else:
        reason='normalized production blob'
        signature='338045c173af1ec9cf50734ba344e3fbe4d4ca4a'
    require(signature in current['failure'],'unrelated wrapper failure')
    same(entry['boundary'],'blob' if reason=='normalized production blob' else 'rewrite','location')
    return reason


def decide(paths,ledger_paths):
    census,residual,exceptions,receiver,witness,control=paths
    index=verified(review(census,residual,ledger_paths),
                   '6dcf45e9020859320ea7631d486ce02cff8f8cc5add282b1b1669a2a4b6ac3f6')
    aligned=verified(review89.review(exceptions),
                     '0fbfd537c5a85b916a1f52d23e53e9ed18bbfc5245f0ddd13ee5884c66ec9067')
    entries=json.loads(ledger_paths[0].read_bytes())['rows']
    pairs=json.loads(ledger_paths[-1].read_bytes())['rows']
    a,b,current=read(census,CENSUS,['e46','e54','current'])
    frozen=a['rows']|b['rows']
    mutants,=read(residual,RESIDUAL,['residual'])
    baseline,strict=read(receiver,QUALIFIED,['baseline','strict'])
    keys={k for k,r in pairs.items() if r['scope']=='fault pair'}
    require(len(keys)==47 and keys==set(strict['rows']),'strict group')
    samples=observations(witness,WITNESS,[e+'-'+m for e in ('e54','measured')
                                          for m in ('clean','missing','boolean')],keys)
    controls=observations(control,CONTROL,['e54-boolean','e54-common','measured-clean','measured-strict'],keys)
    results={}
    for key,summary in index.items():
        old=frozen[key]
        entry=entries[key]
        scope=summary['scope']
        reason=original_boundary(key,old,current['rows'][key],entry)
        row=results[key]=dict(scope=scope,source=HIST,source_reason=reason,
            original_failure=entry['junit']['failure_sha256'],entry_blob=entry['entry_blob'],
            fixture=entry['fixture_sha'],epoch=entry['historical'],wrapper=OPEN,
            behavior=OPEN,credit=0)
        if 'producer' in summary:
            row.update(historical_installer=HIST,lane=summary['producer'])
        if scope=='historical E':
            row.update(historical_installer=HIST,counterpart=key[:-2]+'B]',
                       gap='E state non-entry' if not summary['states'] else 'no direct E successor intervention')
        elif scope=='registered methods':
            row['helper_pass_count']=aligned[key]['count']
            if 'exception' in aligned[key]:
                x=aligned[key]['exception']
                row.update(behavior=MATCH,predicate='exception '+x['control'],
                           historical=x['historical'],successor=x['current'])
            else:
                row['gap']='aligned passes without matched negative control'
        elif scope=='producer receipt':
            row['gap']=('storage or provider only' if summary['producer']=='builder/provider only'
                        else 'matching receipt without matched negative control')
        elif scope=='mutation':
            prior=old['receipts'][0][1]['production_receipt']
            successor=mutants['rows'][key]['receipts'][0][1]
            row.update(behavior=MATCH,predicate='ordered mutant rejection and restoration',
                       historical=prior['actual_events'],successor=successor['actual_events'],
                       math=summary['mutation']['math'],executed=summary['executed'],
                       trusted_mutant=summary['mutation']['trusted_mutant'])
        elif scope=='receiver pairs':
            target=baseline['rows'][key]
            phases(target,True)
            same(target['params'],old['params'],'receiver fixture')
            if key in keys:
                test=challenge(key,old['params'],samples,controls)
                phases(strict['rows'][key],False)
                require('S190: non-integer pending occurrence' in strict['rows'][key]['failure'],'qualification')
                same(target['receipts'][1:],samples['measured-clean'][key]['receipts'],'clean receipt')
                row.update(behavior=test['missing_equivalence'],predicate='explicit absent effect rejection',token=test)
                if row['behavior']==OPEN:
                    row['gap']='incidental null index error'
            elif key.endswith('[alias_swap]'):
                original=old['receipts'][0][1]['production_receipt']
                now=target['receipts'][1][1]
                for data in (original,now):
                    same(data['actual_effect_tokens'],[[1,'a','b',1],[0,'a','b',1]],'alias positions')
                    same([data['public_result_equal'],data['explicit_B_C']],[True,'reject'],'alias rejection')
                row.update(behavior=MATCH,predicate='reversed alias positions rejected',
                           historical=original['actual_effect_tokens'],successor=now['actual_effect_tokens'])
            else:
                same(target['receipts'][0][1]['pending'],[],'empty receiver')
                row['gap']='zero examined edges'
        else:
            raise ValueError(scope)
    counts=Counter(r['behavior'] for r in results.values())
    same(dict(counts),{MATCH:58,OPEN:278},'behavior decisions')
    return dict(rows=results,behavior_counts=counts,credit=0,decision='BLOCKED',authority='HOLD')


if __name__=='__main__':
    report=decide(list(map(Path,sys.argv[1:])),[ROOT/name for name in PINS])
    print(json.dumps(report,indent=1,sort_keys=True))
