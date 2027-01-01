"""Re-derive ordered site offsets and diagnostics from the original S1.87 ZIP."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

HERE = Path(__file__).resolve().parent
SITES = tuple(map(str,[*range(51,72),*(s for s in range(138,186) if s not in {145,149,156,164,168,175})]))


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(name, pin):
    raw = (HERE.parent/('2026-12-31_'+name)).read_bytes()
    require(digest(raw)==pin,name)
    return list(csv.DictReader(raw.decode().splitlines(keepends=True)))


def inventory():
    rows = load('100/occurrences.csv','d5c062ca87eb84fad01646ab5e54ee3fde7fdc42493db4235c7102ed2cad0b7b')
    selected = {}
    for row in rows:
        seq = zip(row['site_order'].split(),row['codes'],row['frozen_offsets'].split(),strict=True)
        selected[row['nodeid']] = [[i,s,c,int(offset)] for i,(s,c,offset) in enumerate(seq,1) if s in SITES]
    require(len(selected)==len(rows)==336,'universe')
    return selected


def main(path):
    require(digest(path.read_bytes())=='51f07f0b20605466f644ed05b042264894bccb85d0f09bd620ebcc9e00d93a9e','original')
    sites = {x['site']:x for x in load('100/coverage.csv','de88c955e5942c27e35e6e32f3748ad99f912b5847caad68440a0c49d20492b1')}
    inventory_rows = inventory()
    baseline = {}
    with zipfile.ZipFile(path) as z:
        for epoch in ('e46','e54'):
            doc = json.loads(z.read(epoch+'.json'))
            for k,row in doc['rows'].items():
                observations = []
                for i,s,c,offset in inventory_rows.pop(k):
                    source,line,kind,detail = row['events'][offset]
                    ref = sites[s]
                    require((source,line,kind,doc['sources'][source]['blob'])==
                            (ref['file'],int(ref['line']),'pass',ref['blob']),'source')
                    observations.append(digest(re.sub('0x[0-9a-f]+','ADDRESS',detail).encode()))
                baseline[k] = [epoch,row['params'],observations]
    require(not inventory_rows,'missing ID')
    (HERE/'baseline112.json').write_text(json.dumps(baseline,sort_keys=True,separators=(',',':'))+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
