"""Reconcile the candidate replay against the pre-change observation archive."""
from collections import Counter
import json
import sys
import zipfile
from baseline107 import HERE, Path, require, digest
from review107 import inputs, same, inspect_row

REPLAY='a2b456fc0071958cf2487203fba59a738e68d97001712b3ff4ee7a01c8ace7d9'
SHA='1593da0f19d13667fddc489df157869f77f91ced'
TREE='031b9fb12ecf4d118cc4f85d7d248cfe4be3d5b6'


def read(path):
    require(digest(path.read_bytes())==REPLAY,'replay digest')
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read('stage.json'))


def verify(old,current):
    same(current,dict(old,commit=SHA,tree=TREE),'candidate observations')
    same([current['exit'],len(current['rows'])],[0,274],'candidate routes')
    sites=Counter()
    controls=Counter()
    for key,row in current['rows'].items():
        for site,(_,_,_,trials) in inspect_row(row,old['rows'][key]['params']):
            sites[site]+=1
            for field,label,passed in trials:
                controls['ordinary' if not passed else 'batch' if field=='native_batches' else label]+=1
    same(sites,{'92':142,'93':266,'94':266,'95':80},'site counts')
    same(controls,dict(ordinary=1860,batch=400,bool=256,float=338),'controls')
    return dict(candidate=SHA,replay=REPLAY,sites=sites,controls=controls,
                legacy_accepted=sum(controls.values())-controls['ordinary'],
                checked_rejected=sum(controls.values()),credit=0)


if __name__=='__main__':
    old=inputs(Path(sys.argv[1]))[1]['stage']
    result=verify(old,read(Path(sys.argv[2])))
    (HERE/'candidate_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
