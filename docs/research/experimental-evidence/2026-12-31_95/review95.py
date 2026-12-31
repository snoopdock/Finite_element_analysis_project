"""Reconcile focused production IDs, clean observations and first-hit negative controls."""
from pathlib import Path
from collections import Counter
import json
import sys
from plan95 import target

ROOT=Path(__file__).resolve().parent.parent
for part in ('2026-12-31_89','2026-12-31_91'):
    sys.path.insert(0,str(ROOT/part))
from review89 import split_sites
from review91 import read, require, same, sha, wire

PIN='afc0c7249410dbf564ec614e509787e4b3ecddbd0f6795a748cf502f796807b7'
HIST=('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91')
MEASURED=('7bc0961fbb92ae975de4c3acca74195460813baa','4a29109c227bbb7d47971fba24dfab357166fbbf')


def sample(clean,fault,k,entry):
    a,b=(d['rows'][k] for d in (clean,fault))
    params=a['params']
    label=params['label']
    path,line,name,key=target(label)
    same(k.split('::')[-1],f"test_actual_focused_control[{label}]",'ID')
    if label=='depth_nan':
        import math
        depth=params['args'][1][0][1][1]
        require(type(depth) is float and math.isnan(depth),'raw NaN')
    fixture=json.loads(json.dumps(params),parse_constant=lambda value:{'nonfinite_float':value})
    same(sha(json.dumps(fixture,sort_keys=True,allow_nan=False).encode()),entry['fixture_sha'],'fixture')
    same(params['procedure'],entry['procedure'],'procedure')
    same(b['params'],params,'negative parameters')
    values=a['hit'][4]
    if name=='trace':
        same(values[1],[*values[0],'S195-extra-effect'],'extra effect')
    elif name=='after':
        same(values,['ConversionError' if label.endswith('adjacency') else 'GraphTraversalError','ValueError'],'precedence')
    elif name=='actual':
        same(values,['original','extra field'],'serialized payload')
    elif key or name in ('expected','examined'):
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
    positive=[s[0] for s in split_sites(clean,k,'e54')[0]]
    negative=[s[0] for s in split_sites(fault,k,'e54')[0]]
    site=[path,clean['sources'][path]['blob'],line]
    same(fault['sources'][path],clean['sources'][path],'source')
    same(negative,positive[:positive.index(site)],'failure prefix')
    if clean['mode']=='candidate' and label=='legacy_plain':
        module='tests/structural_organization/test_f2k6b2_correction_candidates.py'
        same(positive.pop(0),[module,'3711651607f9d63f70b96789c35001c25a01f8e5',29],'import site')
        same(clean['sources'][module]['sites']['29'],'assert len(PRODUCERS) == 5 and len(TRUSTED) == 3','import guard')
    return dict(sequence=positive,site=site,expression=clean['sources'][path]['sites'][str(line)],hit=a['hit'][2:5])


def verify(path,case_path,decision_path):
    require(sha(case_path.read_bytes())=='c35fca1f50c259cc090030a070dc8922169a8dfc708bce0eb3c58d6eef5169a7','case ledger')
    require(sha(decision_path.read_bytes())=='bc51e366b42bda058d1c21e6e9e0965051f8d988163e037a7acb89e682887be8','decisions')
    cases=json.loads(case_path.read_bytes())['rows']
    decisions=json.loads(decision_path.read_bytes())['rows']
    ids={k for k,r in decisions.items() if r['scope']=='registered methods' and
         r['behavior']=='INSUFFICIENT_EVIDENCE' and not k.endswith('-B]')}
    same(sha(json.dumps(sorted(ids)).encode()),'cd8ab7ed6a790aad26de1ee7498a7b60318eb44276e2d427c9b53c94c3944628','inventory')
    names=['e54','candidate','e54_fault','candidate_fault']
    docs=read(path,PIN,names)
    for mode,doc in zip(names,docs,strict=True):
        same([doc['commit'],doc['tree']],HIST if mode.startswith('e54') else MEASURED,'revision')
        same([doc['mode'],doc['exit']],[mode,int(mode.endswith('_fault'))],'run')
        require(set(doc['rows'])==ids,'IDs')
    old,now,old_fault,now_fault=docs
    result={}
    for k in sorted(ids):
        entry=cases[k]
        proof=sample(old,old_fault,k,entry)
        same(sample(now,now_fault,k,entry),proof,'successor')
        sequence=proof.pop('sequence')
        same(len(sequence),decisions[k]['helper_pass_count'],'aligned count')
        left,right=old['rows'][k],now['rows'][k]
        (prop,wrapper),=left['receipts']
        (name,receipt),(binding,calls)=right['receipts']
        same(prop,'f2k6_'+left['params']['label'],'production property')
        same(wrapper['historical_property'],name,'property')
        same(wrapper['runtime'],'graph_engine/algorithms/bounded_traversal.py','runtime')
        same(binding,'binding_at_call','binding')
        require(calls and all(type(c[2]) is bool for c in calls),'registered calls')
        same(dict(Counter(c[0] for c in calls)),receipt['reach']['methods'],'method counts')
        x,y=[json.loads(wire(v)) for v in (wrapper['production_receipt'],receipt)]
        same(x.pop('variant_id'),'f4603cafe1c11281c28b5ca1b830144307114f6a1f44c0c86ca37609e928c750','historical variant')
        same(y.pop('variant_id'),'ec1aecfc779b2173cbf5d8b5f620e60bb628f53ac91790dd70d634d51db9a6b9','measured variant')
        if entry['route']=='fault':
            ptr,=entry['difference_paths']
            require(ptr.endswith('/source'),'frame pointer')
            orig,node=x['receipts'],y['receipts']
            for part in ptr.split('/')[1:-1]:
                field=int(part) if isinstance(node,list) else part
                orig,node=orig[field],node[field]
            same(orig['source'],entry['historical_frame'],'frozen frame')
            same(node['source'],entry['production_frame'],'measured frame')
            node['source']=orig['source']
        same(x,y,'full procedure receipt')
        states=x['reach']['state']
        same(states,x['reach']['driver_B'],'driver')
        result[k]=dict(states=states,source_frame=entry['route']=='fault',aligned=len(sequence),
            binding_true=sum(c[2] for c in calls),calls=len(calls),sequence_sha256=sha(wire(sequence).encode()),
            predicate='CURRENT_EQUIVALENCE_VERIFIED',wrapper='INSUFFICIENT_EVIDENCE',credit=0,**proof)
    same(sum(not r['states'] for r in result.values()),8,'nonentry')
    same(sum(r['source_frame'] for r in result.values()),6,'frames')
    return dict(rows=result,artifact_sha256=PIN,credit=0,decision='BLOCKED',authority='HOLD')


if __name__=='__main__':
    print(json.dumps(verify(*map(Path,sys.argv[1:])),sort_keys=True,indent=1))
