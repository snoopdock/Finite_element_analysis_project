"""Reconstruct the last receiver predicates and classify narrow coverage by full ID."""
from pathlib import Path
import json
import sys, re, zipfile
ROOT=Path(__file__).resolve().parent.parent
for folder in ('2026-12-30_88','2026-12-31_90','2026-12-31_91'):
    sys.path.insert(0,str(ROOT/folder))
from review90 import receipt
from review91 import read, same, require, sha, wire

PIN='6e643c200275eb2b3cf732ab7f6c2fff20a4510f1c3ab47b86953cda7d6c8587'
HIST=('1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91')
MEASURED=('7bc0961fbb92ae975de4c3acca74195460813baa','4a29109c227bbb7d47971fba24dfab357166fbbf')
SPEC='tests/structural_organization/test_f2k5a_reference_qualification.py'
IG='tests/structural_organization/test_f2k6_production_traversal.py'
PINS={
 'report90':'614f4191c49d4ff2a50e7d395f5b7981e9bd0fb949ed0a2abe3dce662af6ba2a',
 'decisions':'bc51e366b42bda058d1c21e6e9e0965051f8d988163e037a7acb89e682887be8',
 'report93':'0edc723c018ef556e5345e5da3ee8e1bf1cc71294524d7f0fc56189be7a05e0f',
 'report94':'a8229f4f6f159ad15d9f93cf3526ddb9415a0d3d3977d43bdbab321214220e7d',
 'report95':'40c913f8388e0b0c566fbd6ee93cb6b5a02739db669b5122a3ba3b635fd27d1c',
 'report96':'72f802392e8a3be86e239dd9163f631355e7938563b1e80d47d94a85b9bcc3e2'}
MATCH='CURRENT_EQUIVALENCE_VERIFIED'


def ledger(name):
    folder='92' if name=='decisions' else name[-2:]
    path=ROOT/('2026-12-31_'+folder)/(name+'.json')
    if not path.exists():
        path=Path(__file__).with_name(name+'.json')
    require(sha(path.read_bytes())==PINS[name],'ledger')
    return json.loads(path.read_bytes())['rows']


def mutation(events,count,mode):
    if mode=='clean':
        return events
    if count==0:
        same(events,[['candidates','a',[]]],'empty candidate evidence')
        return [] if mode=='first' else events+[['effect',0,'unexpected']]
    require(mode=='first','missing token must stop before comparison')
    altered=json.loads(wire(events))
    effect=next(e for e in altered if e[0]=='effect')
    require(type(effect[1]) is int,'token type')
    effect[1]+=1
    return altered


def attempt(row,lanes,target,mode,baseline,params):
    events,count,steps,hits,reason=baseline
    same(row['params'],params,'fixture')
    same(row['target'],target,'target')
    same(row['outcomes'],dict(setup='passed',call='failed' if target else 'passed',teardown='passed'),'outcome')
    null=bool(count and mode=='second')
    same(row['missing'],[target,0,None] if null else [],'injected position')
    same(row['restored'],null,'pending restoration')
    same(row['passed'],lanes[:-1] if target else lanes,'positive sites')
    reads=[]
    for lane in lanes:
        if null and lane==target:
            break
        after=mutation(events,count,mode if lane==target else 'clean')
        reads.append([lane,events,after,count,steps,hits,reason])
    same(row['reads'],reads,'ordered observations')
    stop=[target,IG,264,'TypeError'] if null else [target,SPEC,345,'AssertionError']
    same(row['stop'],[stop] if target else [],'rejection site')
    if target:
        message='TypeError: list indices must be integers or slices, not NoneType' if null else 'AssertionError: B: ordered candidate/effect events'
        require(message in row['failure'] and not row['receipts'],'wrong rejection')


def verify(path):
    old,dec,guard,e,b,p=map(ledger,PINS)
    empty={k for k,r in old.items() if not r['examined']}
    igraph={k for k,r in old.items() if '[igraph_' in k and r['examined']}
    ids=empty|igraph
    same([len(empty),len(igraph)],[14,6],'population')
    names=['e54-P-clean','e54-P-first','e54-U-first','e54-P-second','e54-U-second',
           'measured-M-clean','measured-M-first','measured-M-second']
    docs=dict(zip(names,read(path,PIN,names),strict=True))
    for name,d in docs.items():
        with zipfile.ZipFile(path) as archive:
            log=archive.read(name+'.log').decode()
        parts=re.split(r'^_+ (test_.*?\]) _+$',log,flags=re.M)
        bodies=dict(zip(parts[1::2],parts[2::2],strict=True))
        if not name.endswith('clean'):
            require(len(bodies)==len(d['rows']),'full log coverage')
            for key,row in d['rows'].items():
                row['failure']=bodies[key.split('::')[-1]].split('=== short test summary')[0]
        epoch,side,mode=name.split('-')
        same([d['commit'],d['tree']],HIST if epoch=='e54' else MEASURED,'revision')
        same([d['epoch'],d['side'],d['mode'],d['exit']],[epoch,side,mode,int(mode!='clean')],'mode')
        require(set(d['rows'])=={k for k in ids if side!='U' or old[k]['route']=='P'},'exact IDs')
        same(d['sources'][SPEC]['blob'],'1f30eb1162f5c1106409d4d853f97d22d215c364','prefix source')
        same(d['sources'][IG]['blob'],'3cc226d392de855a8d73d4056eed3c2f23d64047','effect source')
        for k in d['rows']:
            same(d['sources'][k.split('::')[0]]['blob'],dec[k]['entry_blob'],'entry source')
    results={}
    for k in sorted(ids):
        h=docs['e54-P-clean']['rows'][k]
        m=docs['measured-M-clean']['rows'][k]
        params=h['params']
        same(sha(json.dumps(params,sort_keys=True).encode()),dec[k]['fixture'],'fixture hash')
        same(receipt(k,h,m),(old[k]['route'],old[k]['binding_calls']),'route')
        same(sha(wire(m['receipts'][0]).encode()),old[k]['payload_sha256'],'S1.90 payload')
        base=m['reads'][0]
        events,count,steps,hits,reason=[base[1],*base[3:]]
        same([count,steps,sum(x[0]=='effect' for x in events)],[old[k]['examined']]*3,'effects')
        same(guard[k]['events'],count,'successor reach')
        first=old[k]['route']
        for name,d in docs.items():
            if k not in d['rows']:
                continue
            epoch,side,mode=name.split('-')
            lanes=['M'] if epoch=='measured' else ['B'] if first=='B' else ['P','U']
            target=None if mode=='clean' else 'B' if first=='B' and epoch=='e54' else side
            reached=lanes[:lanes.index(target)+1] if target else lanes
            attempt(d['rows'][k],reached,target,mode,[events,count,steps,hits,reason],params)
        label,returns=m['receipts'][-1]
        same(label,'registered_returns','receiver')
        same([r[1:] for r in returns],[x[1:] for x in events if x[0]=='candidates'],'registered batches')
        row=results[k]=dict(route=first,ordered_events=MATCH,examined=count,steps=steps,hits=hits,
            stop_reason=reason,events=events,credit=0,wrapper='INSUFFICIENT_EVIDENCE')
        if k in empty:
            same([count,steps,hits,reason],[0,0,0,None],'empty result')
            row.update(challenges=['omit batch','invent effect'],token_rejection='not exercised')
        else:
            same(dec[k]['gap'],'incidental null index error','prior gap')
            for epoch,lanes in [('e54',['P','U']),('measured',['single'])]:
                same(guard[k][epoch]['missing'],{side:['missing','test_real_igraph_local_occurrence_and_parity.<locals>.effect',262]
                      for side in lanes},'guarded successor')
            row.update(challenges=['changed position','missing token'],explicit_rejection='CURRENT_BEHAVIOR_FAILS',
                unguarded='TypeError at effect line 264',guarded='S1.93 explicit missing at line 262')
    groups={'S1.92':{k for k,v in dec.items() if v['behavior']==MATCH},
            'S1.94 B':{v['B'] for v in e.values()},'S1.94 E historical':set(e),
            'S1.95':set(b),'S1.96':set(p),'S1.97 empty':empty,'S1.97 igraph':igraph}
    same([len(v) for v in groups.values()],[58,62,62,83,51,14,6],'group sizes')
    require(sum(map(len,groups.values()))==len(dec)==336 and set.union(*groups.values())==set(dec),'partition')
    require(all(v['credit']==0 and v['wrapper']=='INSUFFICIENT_EVIDENCE' for v in dec.values()),'wrapper credit')
    return dict(rows=results,groups={name:dict(ids_sha256=sha(json.dumps(sorted(v)).encode()),count=len(v))
                for name,v in groups.items()},artifact_sha256=PIN,ordered_or_other_named_predicate=274,
                explicit_rejection_failures=6,historical_E=62,open_wrappers=336,credit=0,authority='HOLD',decision='BLOCKED')


if __name__=='__main__':
    print(json.dumps(verify(Path(sys.argv[1])),sort_keys=True,indent=1))
