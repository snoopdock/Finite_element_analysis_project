"""Compare every replay field, normalizing only the four live site 61 diagnostics."""
import json
import sys
import zipfile
from copy import deepcopy
from collections import Counter
from review112 import HERE,Path,require,digest,inputs,same,inspect_row,SITES

SHA='7f782694c2fc80c01d08caf58e0c7ca7e6deb3b3'
TREE='4077bcb97b2db84616bed52367cdf070edca626c'
REPLAY='d69f0c0ae166fb0ccf8a3b748e72bc944f579e030e22fd2fe13d4d5070783afb'


def read(path):
    require(digest(path.read_bytes())==REPLAY,'replay digest')
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read('stage.json'))


def verify(old,current):
    expected=deepcopy(old)
    raw=(HERE/'normalized112.json').read_bytes()
    same(digest(raw),'b57f023c0e7afc3577082e68c528397ec90e1438d895e22eecfa8f20079316e0','normalized diagnostics')
    for k,hashes in json.loads(raw).items():
        events=[x for x in expected['rows'][k]['events'] if x[1]=='61']
        for x,h in zip(events,hashes,strict=True):
            x[-1]=h
    same(current,dict(expected,commit=SHA,tree=TREE),'candidate observations')
    same([current['exit'],len(current['rows'])],[0,274],'candidate routes')
    sites=Counter()
    accepted=Counter()
    total=0
    fixtures={}
    for key,row in current['rows'].items():
        fixtures[key]=[[p,s,data[0]] for p,s,data,h in row['events']]
        for site,(_,trials) in inspect_row(row,old['rows'][key]['params'],key):
            sites[site]+=1
            total+=len(trials)
            accepted[site]+=sum(passed for label,passed in trials)
    same(sorted(sites),sorted(SITES),'site coverage')
    same([sum(sites.values()),total,sum(accepted.values())],[4149,12647,4312],'controls')
    same(digest((json.dumps(fixtures,sort_keys=True)+'\n').encode()),'587ba828e4e0b5b13ab614500098bdde6d853c3c5c7bd627ad93567cc40a69de','fixture')
    return dict(candidate=SHA,replay=REPLAY,sites=sites,legacy_accepted=accepted,
                checked_rejected=total,credit=0)


if __name__=='__main__':
    old=inputs(Path(sys.argv[1]))[1]['stage']
    result=verify(old,read(Path(sys.argv[2])))
    (HERE/'candidate_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
