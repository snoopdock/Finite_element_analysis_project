"""Subtract individual positions, retaining unreviewed positions even within a reviewed test."""
from collections import Counter
from pathlib import Path
import csv
from baseline111 import HERE,load,require


def remaining():
    source=load('100/occurrences.csv','d5c062ca87eb84fad01646ab5e54ee3fde7fdc42493db4235c7102ed2cad0b7b')
    sites=load('103/gaps.csv','e5b3da006de07a396b10190de80ae153882c19320a8fccb76adec288211f4921')
    todo={(r['nodeid'],i):s for r in source
          for i,(s,c) in enumerate(zip(r['site_order'].split(),r['codes'],strict=True),1) if c=='G'}
    require(Counter(todo.values())=={r['site']:int(r['G']) for r in sites},'inventory')
    for n in range(104,112):
        date='2026-12-31' if n==104 else '2027-01-01'
        with (HERE.parent/f'{date}_{n}'/f'occurrences{n}.csv').open() as f:
            for r in csv.DictReader(f):
                require(todo.pop((r['nodeid'],int(r['position'])))==r['site'],'position')
    require(len(todo)==16359,'remainder')
    counts=Counter(todo.values())
    rows=[dict(file=r['file'],site=r['site'],line=r['line'],remaining=counts[r['site']])
          for r in sites if counts[r['site']]]
    rows.sort(key=lambda r:(-r['remaining'],int(r['site'])))
    return rows


if __name__=='__main__':
    rows=remaining()
    with (HERE/'remaining111.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),'sites remaining')
