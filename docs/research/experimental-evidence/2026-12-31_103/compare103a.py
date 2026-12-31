"""Require identical controls, parameters, replay results and receipts on both trees."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile
from review103 import same


def read(path, digest, commit, tree):
    same(hashlib.sha256(path.read_bytes()).hexdigest(),digest,'archive')
    with zipfile.ZipFile(path) as z:
        data = json.loads(z.read('controls.json'))
    same(data.pop('commit'),commit,'candidate')
    same(data.pop('tree'),tree,'tree')
    same(data['exit'],0,'exit')
    same(len(data['rows']),50,'population')
    return data


if __name__=='__main__':
    first = read(Path(sys.argv[1]),'ef87edef06847bfdc5c99fc661128fa0b9b51b7a080d99b9ae16883f7dfeeacb',
                 'decab27391dba76608cffb40091818c676a5a05f','aa322a52c1232fdbcd8cc857dc535a276a8782b6')
    second = read(Path(sys.argv[2]),'7f3eae493ef9345ea33641baa4b45239972b278a6d0b32dfc70cd368559ed5a3',
                  '14874760a1374aa07d311d84d226fde1212a521d','b109c3b19ddaba42aa4075721735ec4c3da2213a')
    same(first,second,'control evidence changed')
    print('All 50 rows match across revisions')
