"""Reconcile exact B and E IDs, clean observations and first-hit negative controls."""
from pathlib import Path
import json
import sys
from plan import target

ROOT=Path(__file__).resolve().parent.parent
for part in ('2026-12-31_89','2026-12-31_91'):
    sys.path.insert(0,str(ROOT/part))
from review89 import split_sites
from review91 import alternative, read, require, same, sha, wire

PIN='df4cda5146a197aca13f529e04338f091d660069b9b13af4d2283fd569778027'
HIST=('0ecdc677975285aa7f032a6603ffc9ae60316fb1','123468e18bb6a889b22ec703ea66ab00fce7337a')
MEASURED=('7bc0961fbb92ae975de4c3acca74195460813baa','4a29109c227bbb7d47971fba24dfab357166fbbf')


def sample(clean,fault,k,entry):
    a,b=(d['rows'][k] for d in (clean,fault))
    params=a['params']
    label=params['label']
    path,line,name,key=target(label)
    same(k.split('::')[-1],f"test_qualified_prior_control_on_actual_variant[{label}-{params['architecture']}]",'ID')
    same(sha(json.dumps(params,sort_keys=True).encode()),entry['fixture_sha'],'fixture')
    same(params['procedure'],entry['procedure'],'procedure')
    same(b['params'],params,'negative parameters')
    values=a['hit'][4]
    if key or name=='expected':
        require(type(values[0]) is int and values[0]>=0,'counter')
        same(values[1],values[0]+1,'increment')
    elif name=='tree':
        same(values,[[['a','b'],['a','c']],[['a','c'],['a','b']]],'order')
    elif name=='reached':
        same(values,[1,0],'reach')
    else:
        same(values,['TraversalResult',None],'result substitution')
    for d,r,negative in ((clean,a,False),(fault,b,True)):
        same(d['sources'][k.split('::')[0]]['blob'],entry['entry_blob'],'entry blob')
        same(r['outcomes'],dict(setup='passed',call='failed' if negative else 'passed',teardown='passed'),'outcome')
        same(r['hit'],[path,line,name,key,a['hit'][4],negative],'witness')
        same(r.get('rejected',[]),[[path,line]] if negative else [],'specific rejection')
    require(not b['receipts'] and 'assert ' in b['failure'],'negative outcome')
    positive=[s[0] for s in split_sites(clean,k,'e46')[0]]
    negative=[s[0] for s in split_sites(fault,k,'e46')[0]]
    site=[path,clean['sources'][path]['blob'],line]
    same(fault['sources'][path],clean['sources'][path],'source')
    same(negative,positive[:positive.index(site)],'failure prefix')
    if clean['mode']=='candidate' and label=='p5_alias_old_reference':
        module='tests/structural_organization/test_f2k6_production_traversal.py'
        same(positive.pop(0),[module,'3cc226d392de855a8d73d4056eed3c2f23d64047',203],'import check')
        same(clean['sources'][module]['sites']['203'],
             'assert len(FOCUSED) == 128 and len({r[0] for r in FOCUSED}) == 128','import predicate')
    return dict(sequence=positive,site=site,expression=clean['sources'][path]['sites'][str(line)],hit=a['hit'][2:5])


def verify(path,case_path,decision_path):
    require(sha(case_path.read_bytes())=='c35fca1f50c259cc090030a070dc8922169a8dfc708bce0eb3c58d6eef5169a7','case ledger')
    require(sha(decision_path.read_bytes())=='bc51e366b42bda058d1c21e6e9e0965051f8d988163e037a7acb89e682887be8','decisions')
    cases=json.loads(case_path.read_bytes())['rows']
    decisions=json.loads(decision_path.read_bytes())['rows']
    pairs={k:v['counterpart'] for k,v in decisions.items() if k.endswith('-E]')}
    require(len(pairs)==len(set(pairs.values()))==62,'population')
    names=['e46','candidate','e46_fault','candidate_fault']
    docs=read(path,PIN,names)
    for mode,doc in zip(names,docs,strict=True):
        frozen=mode.startswith('e46')
        same([doc['commit'],doc['tree']],HIST if frozen else MEASURED,'revision')
        same([doc['mode'],doc['exit']],[mode,int(mode.endswith('_fault'))],'run')
        require(set(doc['rows'])==set(pairs.values())|(set(pairs) if frozen else set()),'IDs')
    old,now,old_fault,now_fault=docs
    result={}
    for e,b in pairs.items():
        same(b,e[:-2]+'B]','counterpart')
        proof=sample(old,old_fault,e,cases[e])
        same(sample(old,old_fault,b,cases[b]),proof,'historical B')
        same(sample(now,now_fault,b,cases[b]),proof,'successor B')
        same(len(proof.pop('sequence')),decisions[b]['helper_pass_count'],'aligned count')
        left,right,current=old['rows'][b],old['rows'][e],now['rows'][b]
        states=alternative(left,right,cases[e])
        x,y=left['receipts'][0][1],current['receipts'][0][1]
        same(current['receipts'][-1][0],'binding_at_call','binding')
        require(current['receipts'][-1][1],'actual calls')
        same(x['reach'],y['reach'],'B reach')
        for field in ('architecture','procedure','service_full_serialized_equal'):
            same(x[field],y[field],field)
        actual=json.loads(wire(y['receipts']))
        if cases[b]['route']=='fault':
            ptr,=cases[b]['difference_paths']
            require(ptr.endswith('/source'),'frame pointer')
            orig,node=x['receipts'],actual
            for part in ptr.split('/')[1:-1]:
                field=int(part) if isinstance(node,list) else part
                orig,node=orig[field],node[field]
            same(orig['source'],cases[b]['historical_frame'],'frozen frame')
            same(node['source'],cases[b]['production_frame'],'measured frame')
            node['source']=orig['source']
        same(x['receipts'],actual,'nested receipts')
        label=left['params']['label']
        nonentry=label.startswith('context_') or (label.startswith('admission_') and label.endswith('_invalid'))
        same(states==0,nonentry,'state applicability')
        require(type(states) is int and states>=0,'reach type')
        result[e]=dict(B=b,states=states,source_frame=cases[e]['route']=='fault',
                       E_installation='HISTORICAL_ONLY_OR_INAPPLICABLE_WITH_REASON',
                       applicability='non-entry' if nonentry else 'shared helper on B',
                       predicate='CURRENT_EQUIVALENCE_VERIFIED',wrapper='INSUFFICIENT_EVIDENCE',
                       credit=0,**proof)
    same(sum(not r['states'] for r in result.values()),4,'nonentry')
    same(sum(r['source_frame'] for r in result.values()),6,'frames')
    return dict(rows=result,artifact_sha256=PIN,credit=0,decision='BLOCKED',authority='HOLD')


if __name__=='__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),sort_keys=True,indent=1))
