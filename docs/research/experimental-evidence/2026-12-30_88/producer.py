"""Secondary comparisons on the seven pinned inputs to qualify.py."""
import json
import sys
import zipfile
from pathlib import Path
from qualify import HERE, encode, require, review, same, sha


def compare_pair(old, pair):
    observation = pair['clean']
    rows = [[node, [p[0] for p in batch]] for node,batch in observation['batches']]
    effects = observation['effects']
    if 'actual_effect_tokens' in old:
        swap, = pair['extra']
        same(swap['negative'], [[e[0], e[2]] for e in old['actual_effect_tokens']])
        same(swap['positive'], [[e[0], e[2]] for e in effects])
        same(swap['positive'], [[0,'b'],[1,'b']])
        same(swap['negative'], list(reversed(swap['positive'])))
        same([old['explicit_B_C'],swap['position_discriminator']], ['reject','reject'])
        same([old['public_result_equal'],swap['public_equal'],swap['restored']], [True]*3)
        return 'alias reversal rejected'
    if 'receipt' in old:
        events = old['receipt']['candidate_effect_events']
        require(all(e[0] in ('candidates','effect') for e in events), 'igraph event')
        same([e[1:] for e in events if e[0]=='candidates'], observation['batches'])
        same([e[1] for e in events if e[0]=='effect'], [e[0] for e in effects])
        same(old['receipt']['parity_verified'], True)
        same(observation['delta']['parity_verified_queries'], 1)
        return 'igraph batches and effect indices'
    same(old['checked']['examined'], observation['examined'])
    same(old['checked']['stop'], observation['stop'])
    if 'tokens' in old:
        same(old['tokens'], effects)
        return 'trusted alias effects'
    same(old.get('candidate_tokens',old.get('rows')), rows)
    same(old.get('effect_tokens',old.get('effects')), effects)
    if 'delta' in old:
        same(old['delta'], observation['delta'])
        return 'rows effects stop counters'
    return 'alias rows effects stop'


def producer_receipt(label, old, current):
    (name, payload), = current
    same(name, 'f2k6b2_P_' + label)
    same(payload['architecture'], 'P')
    same(old['candidate'], 'U')
    same(old['U_procedure_receipt_equal'], True)
    digest = sha(encode(payload).encode())
    same(digest, old['live_P_receipt_sha256'])
    same({k:v for k,v in payload.items() if k not in
          ('architecture','baseline_commit','baseline_report_sha256')}, old['observations'])
    return digest


def compare(directory, prior):
    manifest = json.loads((HERE/'manifest.json').read_bytes())
    report = review(directory, prior, manifest)
    same(sha((json.dumps(report, sort_keys=True, indent=1)+'\n').encode()),
         '30ff2fafacd332dd3b5a664860f8ab9bcae423d4eb577e16e9b1ba5d05d20ed7')

    def read(artifact, member):
        with zipfile.ZipFile(directory / f'{artifact}.zip') as z:
            return json.loads(z.read(member+'.json'))['rows']

    history = read(18251226582,'e54')
    current = read(18254656716,'current')
    binding = read(18253678982,'binding')
    output = {}
    for key in sorted(set(current) - {k for k,r in report['rows'].items() if 'identity_probe' in r}):
        (_,old), = history[key]['receipts']
        if key in binding:
            scope = compare_pair(old.get('production_receipt',old.get('observations')), binding[key])
            output[key] = dict(scope=scope, examined=binding[key]['clean']['examined'])
        else:
            same(current[key]['outcomes']['call'],'passed')
            label = key.split('[')[1][:-1]
            digest = producer_receipt(label, old, current[key]['receipts'])
            output[key] = dict(scope='P receipt digest and U observations',sha256=digest)
    same(len(output),113)
    return dict(rows=output,wrapper='INSUFFICIENT_EVIDENCE',credit=0)


if __name__ == '__main__':
    print(json.dumps(compare(Path(sys.argv[1]), HERE.parent/'s187/cases.json'), sort_keys=True, indent=1))
