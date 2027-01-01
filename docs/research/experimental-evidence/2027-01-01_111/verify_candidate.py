"""Check full candidate equality and the added snapshot and relocated diagnostic evidence."""
from collections import Counter
import json
import sys
import zipfile
from baseline111 import HERE, Path, require, digest
from review111 import inputs, same, inspect_row

REPLAY='68fdedd567db1eec1ab8b94012461fc24f0bd2629c8d05193bb76554ba1971e7'
DIRECT='7b05054e733a5b8f7ad0b875bc2760348ab1f468066262920c7cf0d32e26e110'
SHA='b76928edd56e094352b2897584c9f76e81e07606'
TREE='edc443f3ccde8627d7d873e3890e8ebf9c0b24c8'


def read(path):
    require(digest(path.read_bytes())==REPLAY,'replay digest')
    with zipfile.ZipFile(path) as z:
        require(z.read('recipe.log').startswith(b'Verified source, four progressive edits'),'recipe')
        return json.loads(z.read('stage.json'))


def verify(old,current):
    same(current,dict(old,commit=SHA,tree=TREE),'candidate observations')
    same([current['exit'],len(current['rows'])],[0,274],'candidate routes')
    sites=Counter()
    accepted=Counter()
    total=0
    for key,row in current['rows'].items():
        for site,(_,_,trials) in inspect_row(row,old['rows'][key]['params'],key,True):
            sites[site]+=1
            total+=len(trials)
            accepted[site]+=sum(passed for label,passed in trials)
    same(sites,dict(zip(map(str,range(131,138)),[16,4,4,4,4,4,3])),'sites')
    same(accepted,dict(zip(map(str,range(131,138)),[32,8,4,4,4,8,9])),'accepted')
    same([total,sum(accepted.values())],[132,69],'trials')
    return dict(candidate=SHA,replay=REPLAY,direct=DIRECT,sites=sites,legacy_accepted=accepted,
                checked_rejected=total,credit=0)


def compare_direct(docs,path):
    require(digest(path.read_bytes())==DIRECT,'direct digest')
    reduced=json.loads(json.dumps(docs))
    for row in reduced['stage']['rows'].values():
        row.pop('snapshot_blob',None)
        row['events']=[e for e in row['events'] if e[1]!='137']
    with zipfile.ZipFile(path) as z:
        for epoch,doc in reduced.items():
            same(doc,json.loads(z.read(epoch+'.json')),'direct projection')


if __name__=='__main__':
    docs=inputs(Path(sys.argv[1]))[1]
    compare_direct(docs,Path(sys.argv[3]))
    result=verify(docs['stage'],read(Path(sys.argv[2])))
    (HERE/'candidate_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
