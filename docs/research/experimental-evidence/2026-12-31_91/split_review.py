"""Verify the additional current-source early-stop experiment independently."""
from review91 import Path, read, same, sys, json


def verify(rows):
    calls=[{'begin':1},{'commit':4},{'begin':1},{'begin':2},{'commit':5},{'begin':2,'commit':1}]
    same(len(rows),6,'fixture matrix')
    for i,row in enumerate(rows):
        limit=i//3+1
        same(json.loads(row['case']),['focused','M4' if limit==1 else 'M6','a','outgoing',['R'],
                                      None,None,limit],'fixture identity')
        same(row['selected'],[['begin'],['commit'],['begin','commit']][i%3],'intervention')
        same(row['calls'],calls[i],'method reach')
        same(row['original'],limit,'positive reach')
        same(row['mutant'],[0,4,0,1,5,1][i],'negative reach')
        same(sum(e[0]=='effect' for e in row['events']),row['mutant'],'actual effects')
        same(row['stop'],None if i%3==1 else 'max_visited_nodes','stop')
        same(row['restored'],True,'restoration')
        same(row['math'],'accepted','mathematical verdict')
        same(row['ordered'],'B: ordered candidate/effect events','order verdict')


if __name__=='__main__':
    rows,=read(Path(sys.argv[1]),'a8d019686f60dd4d2118d253abcc5abaf2812b743374bdb583ab80e022055f09',['split'])
    verify(rows)
