"""Reconstruct the required S1.103 schedule independently of the probe."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent


def same(actual, expected, label):
    if json.dumps(actual,sort_keys=True) != json.dumps(expected,sort_keys=True):
        raise ValueError(label)


def verify(d, selected, positions):
    same(d['commit'], 'decab27391dba76608cffb40091818c676a5a05f', 'revision')
    same(d['tree'], 'aa322a52c1232fdbcd8cc857dc535a276a8782b6', 'tree')
    same(d['exit'], 0, 'exit')
    same(sorted(d['rows']), sorted(selected), 'selection')
    pins = (HERE/'baseline.json').read_bytes()
    same(hashlib.sha256(pins).hexdigest(),'1a51b444b5773eb4812b3afab7e6347faf0570038b9199b110ea1c99a42a607d','baseline pins')
    baseline = json.loads(pins)
    same(sorted(baseline),sorted(selected),'baseline selection')
    counts = Counter()
    for key,row in d['rows'].items():
        same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'),'phases')
        clean,*adverse,replay = row['attempts']
        same(clean,replay,'restoration')
        if not clean['receipt']:
            raise ValueError('missing receipt')
        payload = json.dumps([row['params'],clean['receipt']],sort_keys=True).encode()
        same(hashlib.sha256(payload).hexdigest(),baseline[key],'prior receipt')
        if key in positions:
            visits = [x[0] for x in positions[key]]
            planned = [('boolean',1,'non-integer'),('missing',1,'missing')]
            planned.extend(('wrong',i,'wrong position') for i in range(1,len(visits)+1))
            restored = 1
        else:
            cap = key.endswith('[mutation_false_exact_cap]')
            visits = ['pass','B: terminal','pass'] if cap else ['pass','C: keyed reference']
            planned = [('substitute',0,'B: ordered candidate/effect events' if cap else 'C: result binding')]
            restored = 0
        same(clean,dict(mode='clean',target=0,restored=0,visits=visits,receipt=clean['receipt']),'baseline')
        same(adverse,[dict(mode=m,target=t,reason=r,restored=restored) for m,t,r in planned],'challenges')
        counts.update(m for m,t,r in planned)
    return dict(counts)


def main(path):
    def read(name,pin):
        data = (HERE.parent/('2026-12-31_'+name)).read_bytes()
        same(hashlib.sha256(data).hexdigest(),pin,name)
        return data.decode()
    ledger = read('102/disposition.csv','ed9e359d1e520ad130b35718c4b59fd71795bcad4f43144d37000c054fcca85e')
    selected = {r['nodeid'] for r in csv.DictReader(ledger.splitlines()) if r['status']=='FAILED'}
    positions = json.loads(read('93/positions.json','732d30054e6548a95cdda2e9ba2d37e7331e3987cdc9a5285548e5aa7cb2c7a2'))
    with zipfile.ZipFile(path) as archive:
        data = json.loads(archive.read('controls.json'))
    counts = verify(data,selected,positions)
    same(counts,dict(boolean=47,missing=47,wrong=129,substitute=3),'totals')
    summary = dict(controls=len(selected),adverse=counts,clean_replays=len(selected),
                   credit=0,wrappers_open=336,decision='BLOCKED',authority='HOLD',
                   archive_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    (HERE/'summary103.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
