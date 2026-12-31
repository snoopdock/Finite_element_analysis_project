"""Reconstruct S1.93 from original ZIP bytes, without importing the probe."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent


def same(left,right):
    assert json.dumps(left,sort_keys=True)==json.dumps(right,sort_keys=True)


def check(row,expected,lanes,mode,baseline):
    same(row['outcomes'],dict(setup='passed',call='passed',teardown='passed'))
    same(row['params'],baseline['params'])
    same(row['receipts'],baseline['receipts'])
    targets=[] if mode=='clean' else lanes
    same([a['target'] for a in row['attempts']],targets+[None])
    for attempt in row['attempts']:
        target=attempt['target']
        assert set(attempt['reads'])==set(lanes)
        same(attempt['restored'],int(target is not None))
        if target:
            assert attempt['reason']==('missing' if mode=='missing' else 'non-integer')
        else:
            assert 'reason' not in attempt
        for lane,reads in attempt['reads'].items():
            wanted=expected
            if target==lane:
                same(expected[0][0],0)
                wanted=[[None if mode=='missing' else False,*expected[0][1:]]]
            elif target and lanes.index(lane)>lanes.index(target):
                wanted=[]
            same([r[:4] for r in reads],wanted)
            for r in reads:
                assert len(r)==6 and type(r[5]) is int and r[5]>0
                assert r[4] in {'TokenCapture.installed.<locals>.effect',
                                 'test_real_igraph_local_occurrence_and_parity.<locals>.effect'}


def review(*paths):
    assert __debug__ and len(paths)==3
    pins=['a64bb9a5d6956e9e41134667133d570928f152bfd0cf60cdd17c3f06445b9c05',
          'd02dd99ff6e36c839b0cb46d43d4914fef6f70a3d8e366079a1e9eb01f1ec0e1',
          'e437411331d8913b1dc72ee537ff9ec75729973084db28a636a6120f5282c936']
    for path,pin in zip(paths,pins):
        assert sha256(Path(path).read_bytes()).hexdigest()==pin
    old,frozen,new=map(ZipFile,paths)
    assert sha256(new.read('dependencies.txt')).hexdigest()=='a1bc673b5b11c6c002463de2f225dd4667f30a66766667e7eb9f2a8c07e7a82c'
    assert sha256((HERE/'guard.py').read_bytes()).hexdigest()=='3b4c52d0f4513172366c1a866a850f350fd651adca378e4a901d49b8ce577712'
    measured=json.loads(old.read('baseline.json'))['rows']
    positions={k:r['receipts'].pop(0)[1]['pending'] for k,r in measured.items()}
    same(positions,json.loads((HERE/'positions.json').read_bytes()))
    e54=json.loads(frozen.read('e54-clean.json'))['rows']
    assert set(e54)=={k for k,v in positions.items() if v and 'alias_swap' not in k}
    assert (len(measured),len(e54),sum(map(len,positions.values())))==(62,47,131)
    rows={k:dict(events=len(v),credit=0) for k,v in positions.items()}
    for revision,baseline,commit,tree in [
        ('measured',measured,'7bc0961fbb92ae975de4c3acca74195460813baa','4a29109c227bbb7d47971fba24dfab357166fbbf'),
        ('e54',e54,'1a169dfbd543458676b499a22d96b5e1cbeccfa2','12760070c4f874e5df075c81627a1c53cae44c91')]:
        for mode in ('clean','missing','boolean'):
            data=json.loads(new.read(f'{revision}-{mode}.json'))
            same([data[k] for k in ('commit','tree','mode','exit')],[commit,tree,mode,0])
            assert set(data['rows'])==set(baseline if mode=='clean' else e54)
            for k,row in data['rows'].items():
                lanes=['P','U'] if revision=='e54' and 'unified_producer' in k else ['single']
                check(row,positions[k],lanes,mode,baseline[k])
                attempts=row['attempts']
                if mode=='clean':
                    rows[k][revision]=dict(lanes=lanes,receipts_equal=True)
                else:
                    result={}
                    for a in attempts[:-1]:
                        lane=a['target']
                        site=a['reads'][lane][0][4:]
                        same(site,attempts[-1]['reads'][lane][0][4:])
                        assert ('igraph' in site[0])==('[igraph_' in k)
                        result[lane]=[a['reason'],*site]
                    rows[k][revision][mode]=result
    assert sum('[igraph_' in k for k in e54)==6
    assert sum(len(rows[k]['e54']['lanes']) for k in e54)==72
    return dict(rows=rows,archives=pins,credit=0,decision='BLOCKED',authority='HOLD')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    print(json.dumps(review(*sys.argv[1:]),sort_keys=True,indent=2))
