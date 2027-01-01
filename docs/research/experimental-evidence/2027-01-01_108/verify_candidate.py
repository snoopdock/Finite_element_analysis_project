"""Verify signatures, trial schedules and the link to the preliminary endpoint-only probe."""
from collections import Counter
import json
import sys
import zipfile
from baseline108 import HERE, Path, require, digest
from review108 import inputs, same, inspect_row, PINS

REPLAY='a2603b90ca37ba40ffd96d7c7b275edb47a26fa2badf3fbd6aa4281ff07c4ca0'
PRE='9ca99c9d9ad3220e95e43603572ee183fc04d78a60886ef9b9c1e7bb437bb5ae'
SHA='a416e5a74cd0bf6ad25213478dfdd65daf1516de'
TREE='d6739c7763c479719a22c32ab9247ccc52793ca2'


def read(path):
    require(digest(path.read_bytes())==REPLAY,'replay digest')
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read('stage.json'))


def coarse(doc):
    reduced=json.loads(json.dumps(doc))
    for row in reduced['rows'].values():
        for _,s,data,_ in row['events']:
            value=data[1]
            if s=='101':
                for _,path in value:
                    for step in path:
                        del step[3:]
            if s=='102':
                value[1]=[step[0] for step in value[1]]
            if s in ('97','100','105'):
                value[1]=len(value[1])
                data[2]=[trial for trial in data[2] if trial[0]!='other_evidence']
    return reduced


def verify(old,current):
    same(current,dict(old,commit=SHA,tree=TREE),'candidate observations')
    same([current['exit'],len(current['rows'])],[0,274],'candidate routes')
    sites=Counter()
    accepted=Counter()
    total=0
    for key,row in current['rows'].items():
        for site,(_,_,trials) in inspect_row(row,old['rows'][key]['params']):
            sites[site]+=1
            total+=len(trials)
            accepted.update(label for label,passed in trials if passed)
    same(sites,dict(zip(map(str,range(96,106)),[17,6,2,4,6,6,6,2,2,2])),'site counts')
    same(accepted,dict(wrong_source=27,float_count=20,extra_position=10,other_evidence=8,
                       empty_path=6,swap_paths=6),'accepted')
    same(total,211,'total')
    return dict(candidate=SHA,replay=REPLAY,preliminary=PRE,sites=sites,legacy_accepted=accepted,
                checked_rejected=total,credit=0)


if __name__=='__main__':
    docs=inputs(Path(sys.argv[1]))[1]
    result=verify(docs['stage'],read(Path(sys.argv[2])))
    pre=Path(sys.argv[3])
    require(digest(pre.read_bytes())==PRE,'preliminary digest')
    with zipfile.ZipFile(pre) as z:
        for epoch in PINS:
            same(coarse(docs[epoch]),json.loads(z.read(epoch+'.json')),'preliminary projection')
    (HERE/'candidate_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
