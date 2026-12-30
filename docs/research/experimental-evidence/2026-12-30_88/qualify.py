"""Reconcile immutable S1.87 and S1.88 ZIPs by full ID. No archive code is executed."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

HERE = Path(__file__).resolve().parent
sha = lambda data: hashlib.sha256(data).hexdigest()


def encode(x):
    return json.dumps(x, sort_keys=True, allow_nan=True, separators=(',', ':'))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def same(a, b):
    require(encode(a) == encode(b), 'typed witness mismatch')


def paired(row, args):
    same(row['args'], args)
    require(row['restored'] is True, 'receiver restoration')
    projections = []
    for name in ('clean', 'wrapped'):
        r = row[name]
        trusted = name == 'clean'
        require(r['trust'] is trusted and r['batches'], 'trust')
        tokens = [t for _, batch in r['batches'] for t, _ in batch]
        tokens.extend(e[0] for e in r['effects'])
        require(all(type(t) is int if trusted else t is None for t in tokens), 'token')
        same(r['examined'], len(r['effects']))
        candidates = [[t,n,v] for n,batch in r['batches'] for t,v in batch]
        same(candidates[:r['examined']], [e[:3] for e in r['effects']])
        projections.append([[[node, [v for _, v in batch]] for node, batch in r['batches']],
                            [e[1:] for e in r['effects']], r['stop'], r['delta']])
    same(*projections)
    return row['clean']['examined']


def fault(old, new, info):
    # The only permitted substitution is the recorded frame at the one indexed leaf.
    ptr, = info['difference_paths']
    require(ptr in ('/0/1/original_state/source', '/0/1/reached/0/state/source',
                    '/0/1/reached/0/source'), 'source path')
    copy = json.loads(encode(old))
    node = copy
    for part in ptr.split('/')[1:-1]:
        node = node[int(part)] if isinstance(node, list) else node[part]
    same(node['source'], info['historical_frame'])
    require(node['source'] != info['production_frame'], 'missing source difference')
    node['source'] = info['production_frame']
    same(copy, new)
    return ptr


def mutation(old, new):
    pattern = r'(?<=<genexpr> at )0x[0-9a-f]+(?=>)'
    for record in (old, new):
        verdict, detail = record['A']
        require(verdict == 'reject' and detail.startswith('A: distance\n'), 'distance')
        require(record['B'][0] == 'reject', 'order')
    a, b = [re.subn(pattern, 'ADDR', r['A'][1]) for r in (old, new)]
    require(a == b and a[1] == 1 and old['A'] != new['A'], 'generator address')
    for key in ('B', 'actual_events', 'case', 'reached', 'restored_equal'):
        same(old[key], new[key])


def classify(row):
    if row['outcomes']['call'] == 'passed':
        return 'pass'
    reasons = {'missing explicit candidate token': 'token absent',
               'list indices must be integers or slices, not NoneType': 'null index',
               "has no attribute 'tokens'": 'token attribute absent',
               'assert any(k.endswith(":trusted")': 'trusted reach absent',
               'assert not any(k.endswith(":legacy")': 'legacy reach present'}
    reason, = [v for k, v in reasons.items() if k in row['failure']]
    return reason


def sites(doc, key):
    # Keep order and repeats. Pass explanations can be abbreviated.
    return [[file, doc['sources'][file]['blob'], line] for file, line, status, *_ in
            doc['rows'][key]['events'] if status == 'pass' and file != key.split('::')[0]]


def review(directory, prior, manifest):
    raw = prior.read_bytes()
    same(sha(raw), 'c35fca1f50c259cc090030a070dc8922169a8dfc708bce0eb3c58d6eef5169a7')
    index = json.loads(raw)
    pins = {18251226582:'51f07f0b20605466f644ed05b042264894bccb85d0f09bd620ebcc9e00d93a9e',
            18252206858:'9b89652a6a456db17388e37e15b740034c23e01761efe049f431e46d447747a8',
            18251581427:'a186618f1b6a388fd2dd821f3d8f3aa21d7f82e1fca2a1a564f662216858e8e0'}
    same([r['artifact'] for r in manifest], [18253678982,18254656716,18253649208,18256137131])
    pins.update({r['artifact']: r['sha256'] for r in manifest})
    for artifact, digest in pins.items():
        same(sha((directory / f'{artifact}.zip').read_bytes()), digest)

    def read(artifact, member, candidate=True):
        with zipfile.ZipFile(directory / f'{artifact}.zip') as z:
            same(sha(z.read('dependencies.txt')), index['environment'])
            doc = json.loads(z.read(member + '.json'))
        if candidate:
            same(doc['commit'], index['candidate'])
        return doc

    current = read(18254656716, 'current')
    binding = read(18253678982, 'binding')
    clean = read(18253649208, 'unwrapped')
    structure = read(18256137131, 'structure')
    faults = read(18252206858, 'fault')
    residual = read(18251581427, 'residual')
    for doc in (binding, clean, structure, faults, residual):
        same(doc['tree'], current['tree'])
    same({k:len(v['rejected_bindings']) for k,v in structure['receivers'].items()
          if v['restored'] is True}, dict(reference=5, networkx=6, scipy=6, igraph=6))
    c, b, u = [doc['rows'] for doc in (current, binding, clean)]
    rows = index['rows']
    same(sorted(c), sorted(k for k in rows if not k.endswith('-E]') and '[mutation_' not in k))
    require(len(rows)==336 and len(c)==266 and len(b)==62 and len(u)==153 and
            set(b).isdisjoint(u) and set(b)|set(u) <= set(c), 'population')
    result = {}
    for epoch in ('e46', 'e54'):
        history = read(18251226582, epoch, False)
        for key, info in rows.items():
            if info['historical'] != epoch:
                continue
            h = history['rows'][key]
            out = result[key] = dict(boundary=info['boundary'], wrapper='INSUFFICIENT_EVIDENCE',
                                     inner='excluded', prior=info['route'])
            same(h['outcomes']['call'], 'passed')
            if key in c:
                same(h['params'], c[key]['params'])
                out['inner'] = classify(c[key])
                require(out['inner']=='pass' or key in b, 'unpaired failure')
                if key in b:
                    out['paired_examined'] = paired(b[key], h['params']['args'])
                if key in u:
                    same(u[key]['params'], h['params'])
                    same(u[key]['outcomes']['call'], 'passed')
                    out['identity_probe'] = 'pass'
                    historical = h['receipts'][0][1]
                    original = historical.get('production_receipt', historical)
                    actual, binding_log = u[key]['receipts']
                    same(binding_log[0], 'binding_at_call')
                    same(actual[0], historical.get('historical_property', h['receipts'][0][0]))
                    same(sorted(original), sorted(actual[1]))
                    out['different_fields'] = sorted(name for name in original
                        if encode(original[name]) != encode(actual[1][name]))
                    out['binding_calls'] = len(binding_log[1])
                    require(binding_log[1], 'no receiver calls')
                    if info['route'] == 'fault':
                        fault(original['receipts'], actual[1]['receipts'], info)
                    else:
                        same(out['different_fields'], ['variant_id'])
                before = sites(history, key)
                after = sites(clean if key in u else current, key)
                out['helper_pass_sites'] = [len(before), len(after), bool(before and before == after)]
            if info['route']=='fault' or not info['match']:
                record = h['receipts'][0][1]
                old = record.get('production_receipt', record)
                probe = (faults if info['route']=='fault' else residual)['rows'][key]
                same(probe['params'], h['params'])
                same(probe['outcomes']['call'], 'passed')
                if info['route']=='fault':
                    out['source_only'] = fault(old['receipts'], probe['receipts'], info)
                else:
                    require(key.endswith('[mutation_fifo_to_lifo]'), 'unknown disagreement')
                    mutation(old, probe['receipts'][0][1])
                    out['distance_diagnostic'] = 'generator address only'
        del history
    same(dict(Counter(r['inner'] for r in result.values())),
         {'excluded':70,'pass':212,'token absent':41,'null index':6,'token attribute absent':1,
          'trusted reach absent':4,'legacy reach present':2})
    same(sorted(k for k,v in result.items() if 'source_only' in v), sorted(faults['rows']))
    return dict(candidate=index['candidate'], tree=current['tree'], credit=0,
                authority='HOLD', decision='BLOCKED', rows=result)


if __name__ == '__main__':
    report = review(Path(sys.argv[1]), HERE.parent/'s187/cases.json',
                    json.loads((HERE/'manifest.json').read_bytes()))
    print(json.dumps(report, sort_keys=True, indent=1))
