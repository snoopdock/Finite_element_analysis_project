"""Reconcile the corrected tree against the complete predecessor observation document."""
from collections import Counter
import json
import sys
import zipfile
from baseline109 import HERE, Path, require, digest
from review109 import inputs, same, inspect_row

REPLAY='37670349420b54e6f76f35eba5165b9162899fd76924ef83e8fb8ba0ec6d477a'
SHA='fa59e3afa25282555d69ac069aa0c5b783101b91'
TREE='2b1bd7346dbf543aeccf8f44a0e6513d104f57f0'


def read(path):
    require(digest(path.read_bytes())==REPLAY,'replay digest')
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read('stage.json'))


def verify(old,current):
    same(current,dict(old,commit=SHA,tree=TREE),'candidate observations')
    same([current['exit'],len(current['rows'])],[0,274],'candidate routes')
    sites=Counter()
    accepted=Counter()
    total=0
    for key,row in current['rows'].items():
        for site,(_,_,_,trials) in inspect_row(row,old['rows'][key]['params'],key):
            sites[site]+=1
            total+=len(trials)
            accepted[site]+=sum(passed for label,passed in trials)
    same(sites,dict(zip(map(str,range(107,123)),[8,4,4,4,4,4,4,4,24,30,24,24,24,24,24,6])),'sites')
    same(accepted,dict(zip(map(str,range(107,123)),[16,8,8,8,0,0,16,16,0,60,24,44,24,72,0,12])),'accepted')
    same([total,sum(accepted.values())],[690,308],'trials')
    return dict(candidate=SHA,replay=REPLAY,sites=sites,legacy_accepted=accepted,
                checked_rejected=total,credit=0)


if __name__=='__main__':
    old=inputs(Path(sys.argv[1]))[1]['stage']
    result=verify(old,read(Path(sys.argv[2])))
    (HERE/'candidate_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
