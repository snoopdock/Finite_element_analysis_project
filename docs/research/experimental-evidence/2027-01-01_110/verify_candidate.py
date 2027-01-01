"""Check the full candidate replay and separate previously linked controls from gap visits."""
from collections import Counter
import json
import sys
import zipfile
from baseline110 import HERE, Path, require, digest
from review110 import inputs, same, inspect_row

REPLAY='334509a5017f65e448f392bd3fd038a3cdd3c81c9941a720e37274f14f07c0ba'
SHA='dd0e5499622a47278ce70c835f892ff4847c5886'
TREE='88f472d4c6dfa87092eca0c178de4406c8d01f14'


def read(path):
    require(digest(path.read_bytes())==REPLAY,'replay digest')
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read('stage.json'))


def verify(old,current):
    same(current,dict(old,commit=SHA,tree=TREE),'candidate observations')
    same([current['exit'],len(current['rows'])],[0,274],'candidate routes')
    sites=Counter()
    accepted=Counter()
    totals=Counter()
    for key,row in current['rows'].items():
        for site,(_,_,_,trials) in inspect_row(row,old['rows'][key]['params'],key):
            sites[site]+=1
            totals['prior' if site in ('126','129') else 'gap']+=len(trials)
            accepted[site]+=sum(passed for label,passed in trials)
    same(sites,dict(zip(map(str,range(123,130)),[2,4,4,4,4,4,8])),'sites')
    same(accepted,dict(zip(map(str,range(123,130)),[0,48,8,8,16,16,24])),'accepted')
    same(totals,dict(prior=52,gap=136),'trials')
    return dict(candidate=SHA,replay=REPLAY,sites=sites,legacy_accepted=accepted,
                checked_rejected=sum(totals.values()),controls=totals,credit=0)


if __name__=='__main__':
    old=inputs(Path(sys.argv[1]))[1]['stage']
    result=verify(old,read(Path(sys.argv[2])))
    (HERE/'candidate_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
