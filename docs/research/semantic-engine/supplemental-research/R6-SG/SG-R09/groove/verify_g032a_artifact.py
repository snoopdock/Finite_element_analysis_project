#!/usr/bin/env python3
"""Independent, offline review of the frozen G03.2a successful evidence ZIP.

This reconstructs logged graphs, not GROOVE's in-memory graph objects.
"""
import collections
import hashlib
import json
from pathlib import Path
import sys
import zipfile

EXPECTED_SHA = 'befb64103481119ef02623076b4e9cbe228af428371e44f6e8df5c25f93a78fc'
EXPECTED_BYTES = 33517


def require(condition, message):
    if not condition:
        raise ValueError(message)


def project(rows):
    nodes, edges = {}, []
    for row in rows:
        fields = row.split()
        if fields[0] == 'node':
            require(len(fields) in (3, 4), row)
            _, node, kind, *value = fields
            require(node not in nodes, 'duplicate node ' + node)
            require(not value or value[0].startswith('value='), row)
            nodes[node] = (kind, value[0][6:] if value else None)
        elif fields[0] == 'edge':
            require(len(fields) == 4, row)
            edges.append(tuple(fields[1:]))
        else:
            raise ValueError(row)
    require(len(edges) == len(set(edges)), 'duplicate edge')
    require(all(a in nodes and b in nodes for a, _, b in edges), 'missing endpoint')
    ids, result = {}, set()
    for n, (kind, value) in nodes.items():
        if kind == 'type:int':
            require(value is not None, 'missing integer')
            int(value)
            continue
        require(value is None and kind in ('type:Counter', 'type:Proc', 'type:Msg'), 'unexpected node kind')
        attr = 'count' if kind == 'type:Counter' else 'nr'
        vals = [nodes[b][1] for a, label, b in edges if a == n and label == attr and nodes[b][0] == 'type:int']
        require(len(vals) == 1, 'attribute cardinality')
        ident = 'C' if kind == 'type:Counter' else ('P' if kind == 'type:Proc' else 'M') + vals[0]
        require(ident not in ids.values(), 'duplicate semantic identifier')
        ids[n] = ident
        result.add(ident)
        if ident == 'C':
            result.add('C:count=' + vals[0])
    for a, label, b in edges:
        require(a in ids, 'value source')
        if label in ('nr', 'count'):
            require(nodes[b][0] == 'type:int' and ((label == 'count') == (ids[a] == 'C')), 'invalid attribute')
        elif label.startswith('flag:'):
            require(a == b and ids[a].startswith('P') and label in ('flag:leader', 'flag:follower'), 'invalid flag')
            result.add(ids[a] + ':' + label[5:])
        else:
            require(label in ('has', 'next') and ids[a].startswith('P') and b in ids and ids[b].startswith('M' if label == 'has' else 'P'), 'invalid relation')
            result.add(ids[a] + '>' + label + '>' + ids[b])
    return frozenset(result)


def verify(path):
    data = Path(path).read_bytes()
    require(len(data) == EXPECTED_BYTES and hashlib.sha256(data).hexdigest() == EXPECTED_SHA, 'artifact pin mismatch')
    with zipfile.ZipFile(path) as z:
        require(len(z.namelist()) == len(set(z.namelist())) == 20 and z.testzip() is None, 'ZIP inventory or CRC')
        receipt = json.loads(z.read('admission-receipt.json'))
        require(receipt['status'] == 'PASS_SCOPED_MODERN_DIFFERENTIAL_ADMISSION' and receipt['run']['GITHUB_RUN_ID'] == '49315375706', 'receipt identity')
        require(receipt['javac_exit'] == receipt['native_exit'] == 0 and receipt['grammar_unchanged'], 'native receipt')
        require(json.loads(z.read('grammar-inventory.json')) == json.loads(z.read('grammar-after-inventory.json')), 'grammar mutation')
        lines = z.read('native-admission.log').decode().splitlines()
    raw, claimed = collections.defaultdict(list), {}
    for line in lines:
        if line.startswith('RAW\t'):
            _, name, row = line.split('\t', 2)
            raw[name].append(row)
        elif line.startswith('GRAPH\t'):
            _, name, rows = line.split('\t', 2)
            require(name not in claimed and rows.startswith('[') and rows.endswith(']'), 'projection format')
            claimed[name] = frozenset(rows[1:-1].split(', '))
    require(set(raw) == set(claimed) and len(raw) == 65, 'graph census')
    require(sum(map(len, raw.values())) == 1500, 'raw row census')
    actual = {name: project(rows) for name, rows in raw.items()}
    require(actual == claimed, 'raw/claimed projection mismatch')
    ring = frozenset({'C', 'C:count=4'} | {f'P{i}' for i in range(1, 5)} | {f'P{i}:follower' for i in range(1, 5)} | {f'P{i}>next>P{i % 4 + 1}' for i in range(1, 5)})
    require(actual['start'] == ring, 'initial ring')
    create = {ring | {f'M{i}', f'P{i}>has>M{i}'} for i in range(1, 5)}
    delete = set()
    for i in range(1, 5):
        p, q = (i - 2) % 4 + 1, i % 4 + 1
        delete.add((ring - {f'P{i}', f'P{i}:follower', f'P{p}>next>P{i}', f'P{i}>next>P{q}'}) | {f'P{p}>next>P{q}'})
    for rule, expected in [('create-msg', create), ('del-proc', delete)]:
        targets = [v for k, v in actual.items() if k.startswith('GTS-' + rule + '-')]
        require(len(targets) == 4 and set(targets) == expected, 'initial ' + rule + ' census')
    require(sum(k.startswith('GTS-') for k in actual) == 8, 'initial GTS total')
    return {'status': 'PASS_FROZEN_ARTIFACT_RECONSTRUCTION', 'graphs': len(actual), 'raw_rows': 1500, 'initial_creation_targets': 4, 'initial_deletion_targets': 4, 'artifact_sha256': EXPECTED_SHA}


if __name__ == '__main__':
    print(json.dumps(verify(sys.argv[1]), indent=2, sort_keys=True))
