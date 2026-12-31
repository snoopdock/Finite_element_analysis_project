"""Independent S1.102 ledger reconciliation. No prior decision code is imported."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PINS = {
    '98/wrappers.csv': '6fd47655424c9a4df40b6068ba7f90feb8da803f9725bca9471f514d5992f9fe',
    '99/obligations.csv': '309304d2ff6e1b491774975533d0c32a737e35eff3d9a0b6b89783f272ebe803',
    '100/occurrences.csv': 'd5c062ca87eb84fad01646ab5e54ee3fde7fdc42493db4235c7102ed2cad0b7b',
    '100/coverage.csv': 'de88c955e5942c27e35e6e32f3748ad99f912b5847caad68440a0c49d20492b1',
    '101/routes.csv': 'ec28bf9b12b96920b036d9afcf624a21d0e9112c43d136d766d6062362ff2478',
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def load():
    tables = []
    for name, pin in PINS.items():
        raw = (ROOT.parent / ('2026-12-31_' + name)).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == pin, name)
        tables.append(list(csv.DictReader(raw.decode().splitlines(keepends=True))))
    return tables


def index(rows, key='nodeid', size=336):
    result = {r[key]: r for r in rows}
    require(len(rows) == len(result) == size, 'population')
    return result


def rebuild(wrappers, obligations, occurrences, coverage, routes):
    w, o, a, r = map(index, (wrappers, obligations, occurrences, routes))
    require(w.keys() == o.keys() == a.keys() == r.keys(), 'identity')
    sites = index(coverage, 'site', 351)
    totals = defaultdict(Counter)
    output = []
    for k in sorted(w):
        h, s, x, y = w[k], o[k], a[k], r[k]
        require(all(row['credit'] == '0' for row in (h,s,x,y)), 'credit')
        require(all(h[t] == s[t] for t in ('source_stop','fixture','original_failure')), 'source')
        e = k.endswith('-E]')
        owner = k[:-2]+'B]' if e else k
        evidence = k[:-2]+'E]' if k.endswith('-B]') else k
        require(owner in w and evidence in w and x['evidence_id'] == evidence and
                all(row['review_id'] == owner for row in (s,x,y)), 'pair')
        require(h['report'] == x['report'] and e == (x['report']=='94-E'), 'report')
        seq = h['frozen_site_order'].split()
        codes = x['codes']
        n = int(h['measured'])
        require(x['site_order'].split() == seq and len(seq) == int(h['frozen']) == len(codes)
                and n == int(h['common_site_prefix']) and codes.startswith('M'*n)
                and 'M' not in codes[n:], 'order')
        links = codes[n:].replace('G','')
        require(links in (['E'] if e else ['PU'] if x['report']=='96' else
                          ['','W'] if x['report']=='92' else ['W','PU'] if x['report']=='97'
                          else ['W']), 'scope')
        visits = []
        gaps = []
        for i,(site,code) in enumerate(zip(seq,codes,strict=True),1):
            totals[site][code] += 1
            if site in ('47','63','91'):
                visits.append([i,site,code])
            if code == 'G':
                gaps.append(i)
        require(gaps and json.loads(y['historical_positions']) == visits, 'visits')
        wrong = k.endswith(('[p7_wrong_mapping-B]','[p7_wrong_mapping-E]','[control_p7_wrong_mapping]'))
        cap = k.endswith('[mutation_false_exact_cap]')
        require(y['historical_caught'] == ('[3]' if wrong or cap else '[]') and
                y['caught'] == ('' if e else '[2]' if cap else '[3]' if wrong else '[]'), 'reason')
        if e:
            require(y['relation']=='historical E only' and not y['route_sha256'], 'E transfer')
        else:
            observed = json.loads(y['visits'])
            passed = [observed[j-1][0] for j in json.loads(y['passes'])]
            paired = 'unified_producer' in k and bool(visits)
            mutation = '[mutation_' in k
            require(y['relation'] == ('paired' if paired else 'mutation' if mutation else 'direct')
                    and [v[1] for v in visits] == (['63'] if mutation else []) + passed*(2 if paired else 1),
                    'route')
        adverse = h['unguarded_failure']
        require(adverse == s['adverse'] == x['adverse'] and
                y['missing'] == {'':'','Boolean':'explicit','Boolean and missing':'incidental'}[adverse],
                'token')
        failed = 'Boolean accepted' if adverse else 'wrong reason accepted' if wrong or cap else ''
        output.append(dict(nodeid=k, owner=owner, historical=s['historical'], successor=s['live_review'],
                           prefix=n, narrow_links=links, unmatched=len(gaps), first_gap=gaps[0],
                           first_site=seq[gaps[0]-1], route=y['relation'], failed_control=failed,
                           missing=y['missing'], common_mode=int(bool(adverse) and 'unified_producer' in k),
                           status='HISTORICAL' if e else 'FAILED' if failed else 'INSUFFICIENT',
                           wrapper='INSUFFICIENT_EVIDENCE', credit=0))
    require(sites.keys()==totals.keys(), 'site set')
    for key, row in sites.items():
        require(totals[key] == Counter({c:int(row[c]) for c in 'MWPUEG'})
                and totals[key].total()==int(row['frozen']), 'site totals')
    return output


def main():
    rows = rebuild(*load())
    decisions = Counter(row['status'] for row in rows)
    require(decisions == {'HISTORICAL':62,'FAILED':50,'INSUFFICIENT':224}, 'partition')
    ledger = ROOT/'disposition.csv'
    with ledger.open('w',encoding='utf8',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    summary = dict(inputs=PINS, ledger=hashlib.sha256(ledger.read_bytes()).hexdigest(),
                   successor=decisions, accepted=0, wrappers_open=len(rows), credit=0,
                   common_mode=sum(x['common_mode'] for x in rows),
                   unmatched=sum(x['unmatched'] for x in rows), decision='BLOCKED', authority='HOLD')
    (ROOT/'summary102.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')


if __name__ == '__main__':
    main()
