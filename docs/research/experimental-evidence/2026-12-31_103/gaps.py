"""Partition unmatched occurrences by source site and S1.102 status."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import hashlib

HERE = Path(__file__).resolve().parent


def read(name, pin):
    raw = (HERE.parent/('2026-12-31_'+name)).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=pin:
        raise ValueError(name)
    return list(csv.DictReader(raw.decode().splitlines(keepends=True)))


def main():
    statuses = ['FAILED','INSUFFICIENT','HISTORICAL']
    prior = read('102/disposition.csv','ed9e359d1e520ad130b35718c4b59fd71795bcad4f43144d37000c054fcca85e')
    occurrences = read('100/occurrences.csv','d5c062ca87eb84fad01646ab5e54ee3fde7fdc42493db4235c7102ed2cad0b7b')
    sites = read('100/coverage.csv','de88c955e5942c27e35e6e32f3748ad99f912b5847caad68440a0c49d20492b1')
    index = {x['nodeid']:x for x in prior}
    gaps = defaultdict(Counter)
    ids = defaultdict(set)
    for row in occurrences:
        key = row['nodeid']
        decision = index.pop(key)
        assert row['codes'].count('G')==int(decision['unmatched'])
        for site,code in zip(row['site_order'].split(),row['codes'],strict=True):
            if code=='G':
                gaps[site][decision['status']]+=1
                ids[site].add(key)
    assert not index and len(gaps)==314
    columns = ['site','file','blob','line','expression','G']
    with (HERE/'gaps.csv').open('w',newline='',encoding='utf8') as out:
        writer = csv.DictWriter(out,fieldnames=columns+['ids']+statuses,lineterminator='\n')
        writer.writeheader()
        for row in sorted(sites,key=lambda x:-int(x['G'])):
            site = row['site']
            counts = gaps.pop(site,Counter())
            assert counts.total()==int(row['G'])
            if counts:
                writer.writerow({**{k:row[k] for k in columns},'ids':len(ids[site]),
                                 **{s:counts[s] for s in statuses}})
    assert not gaps


if __name__=='__main__':
    main()
