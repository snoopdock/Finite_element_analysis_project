"""Check complete record control schedules against the pinned pre-change observations."""
from collections import Counter
import json
import sys
import zipfile
from baseline106 import HERE, Path, require, digest
from review106 import inputs, same

REPLAY='c11004d3f622eaeb2eb027ba024e8bebcc2f7b35de7f7acbdac05716332672d7'
SHA='f06d8b56018f7db99d3aa8b83324d8a44ba18d36'
TREE='23c5b91654e67add4c54401e43b45840f7db6b57'


def read(path):
    require(digest(path.read_bytes())==REPLAY,'replay digest')
    with zipfile.ZipFile(path) as z:
        return json.loads(z.read('stage.json')),json.loads(z.read('comparison.json'))


def verify(old,current,rows):
    same(current,dict(old,commit=SHA,tree=TREE),'candidate observations')
    pending={}
    counts=Counter()
    for key,row in old['rows'].items():
        for pos,site,(backend,_,_,aliases),helpers,_ in row['events']:
            if site not in ('74','75'):
                continue
            same(helpers,['token','payload','ref'],'complete')
            counts[backend]+=1
            schedule=[['token',None,False]]*4+[['payload','variant',True]]
            schedule+=[['reference',field.removeprefix('reference'),True] for field in sorted(aliases)]
            pending[key,pos]=(backend,schedule)
    offset=0
    kinds=Counter()
    while offset<len(rows):
        key,pos,backend,token,*_=rows[offset]
        require(type(pos) is int and (key,pos) in pending,'binding')
        require(type(token) is int and token>=0,'token')
        route,schedule=pending.pop((key,pos))
        expected=[[key,pos,route,token,*entry] for entry in schedule]
        same(rows[offset:offset+len(expected)],expected,'schedule')
        offset+=len(expected)
        kinds.update(item[0] for item in schedule)
    require(not pending,'missing controls')
    same(counts,dict(networkx=298,scipy=214),'routes')
    same(kinds,dict(token=2048,payload=512,reference=776),'totals')
    return dict(candidate=SHA,replay=REPLAY,records=counts,legacy_rejected=kinds['token'],
                legacy_accepted=kinds['payload']+kinds['reference'],controls=kinds,
                checked_rejected=len(rows),credit=0)


if __name__=='__main__':
    old=inputs(Path(sys.argv[1]))[1]['stage']
    result=verify(old,*read(Path(sys.argv[2])))
    (HERE/'candidate_summary.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
