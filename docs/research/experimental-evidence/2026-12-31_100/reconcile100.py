"""Rebuild the occurrence index from immutable inputs. Never execute evidence."""
from collections import Counter, defaultdict
from pathlib import Path
import csv, hashlib, json, re, sys, zipfile

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = '51f07f0b20605466f644ed05b042264894bccb85d0f09bd620ebcc9e00d93a9e'
PINS = {
    "92/decisions.json": "bc51e366b42bda058d1c21e6e9e0965051f8d988163e037a7acb89e682887be8",
    "94/report94.json": "a8229f4f6f159ad15d9f93cf3526ddb9415a0d3d3977d43bdbab321214220e7d",
    "95/report95.json": "40c913f8388e0b0c566fbd6ee93cb6b5a02739db669b5122a3ba3b635fd27d1c",
    "96/report96.json": "72f802392e8a3be86e239dd9163f631355e7938563b1e80d47d94a85b9bcc3e2",
    "97/report97.json": "e46c85030e8123d758bcf1fb3002c1ef813f44e1f056440abccaf631a3592132",
    "98/sites.csv": "84009daf03cec06808ad680f43707fd8feb780cbca8230253afab27b363be457",
    "98/wrappers.csv": "6fd47655424c9a4df40b6068ba7f90feb8da803f9725bca9471f514d5992f9fe",
    "99/obligations.csv": "309304d2ff6e1b491774975533d0c32a737e35eff3d9a0b6b89783f272ebe803",
}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def wire(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'))


def fingerprint(value):
    return digest(wire(value).encode())


def index(rows, field):
    result = {r[field]: r for r in rows}
    check(len(result) == len(rows), 'duplicate identity')
    return result


def inputs(root):
    values = {}
    for name, pin in PINS.items():
        data = (root / ('2026-12-31_' + name)).read_bytes()
        check(digest(data) == pin, name)
        key = Path(name).stem
        if name.endswith('.csv'):
            values[key] = index(list(csv.DictReader(data.decode().splitlines(keepends=True))),
                                'site' if key == 'sites' else 'nodeid')
        else:
            values[key] = json.loads(data)['rows']
    return values


def trace(doc, key, lookup, sites, expected):
    order, offsets, details = [], [], []
    row = doc['rows'][key]
    for offset, (path, line, kind, *detail) in enumerate(row['events']):
        if kind == 'entered':
            continue
        check(kind == 'pass', 'unknown event')
        source = doc['sources'][path]
        site = lookup[path, source['blob'], line]
        check(source['sites'][str(line)] == sites[site]['expression'], 'statement drift')
        order.append(site)
        offsets.append(offset)
        details.append(detail)
    check(order == expected, 'ordered passes')
    calls = row['calls']
    check(calls[0][:2] == [key.split('::')[0], key.split('::')[1].split('[')[0]], 'entry')
    return offsets, details, calls


def bind(w, order, sites, data):
    key, report = w['nodeid'], w['report']
    evidence_key = key[:-2]+'E]' if report == '94-B' else key
    record = data['decisions' if report == '92' else 'report'+report[:2]][evidence_key]
    context = w['predicate']
    if report == '92':
        if not context.startswith('exception'):
            return [], 'receipt only', evidence_key
        path, helper, line = record['historical']['site']
        check(record['successor']['site'] == [path, helper, line], 'exception context')
        context += ' in ' + helper
        blob = None
    elif report == '96':
        path = 'tests/structural_organization/test_f2k6b2_correction_candidates.py'
        line, blob = record['site'], None
    elif report == '97':
        path = 'tests/structural_organization/test_f2k5a_reference_qualification.py'
        line, blob = 345, None
    else:
        path, blob, line = record['site']
        if report.startswith('94'):
            check(record['B'] == key[:-2]+'B]', 'wrong counterpart')
            context = record['expression']
    matches = [i for i, s in enumerate(order) if sites[s]['file'] == path
               and int(sites[s]['line']) == line]
    paired = report == '96' or (report == '97' and record['route'] != 'B')
    check(len(matches) == 2 if paired else bool(matches), 'lane multiplicity')
    for i in matches:
        s = sites[order[i]]
        check(blob is None or s['blob'] == blob, 'probe source')
        if report in ('94-B', '94-E', '95', '96'):
            check(s['expression'] == context, 'probe text')
    if report == '92':
        check(len(matches) == 1, 'ambiguous exception')
    if report == '97' and not paired:
        check(len(matches) == 1, 'B multiplicity')
    return matches if paired else matches[:1], context, evidence_key


def diagnostic(detail, site):
    """Diagnostic only. Keep repeated identities distinct within one explanation."""
    pattern = r'(?<= at )0x[0-9a-f]+'
    if site == '61':
        pattern += r'|(?<![0-9])[0-9]{14,16}(?=: )'
    labels = {}
    return re.sub(pattern, lambda m: f"@{labels.setdefault(m[0],len(labels))}", wire(detail))


def classify(order, prefix, targets, report):
    check(0 <= prefix < len(order), 'prefix')
    codes = ['M'] * prefix + ['G'] * (len(order)-prefix)
    for j, i in enumerate(targets):
        check(prefix <= i < len(order) and codes[i] == 'G', 'overlap')
        codes[i] = ('E' if report == '94-E' else 'PU'[j] if len(targets) == 2 else 'W')
    return ''.join(codes)


def write(out, name, rows):
    with (out/name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    return digest((out/name).read_bytes())


def build(archive, out, root=ROOT):
    data = inputs(root)
    sites, wrappers, owners = (data[k] for k in ('sites','wrappers','obligations'))
    check(digest(archive.read_bytes()) == ARCHIVE, 'archive')
    with zipfile.ZipFile(archive) as z:
        old, later, now = [json.loads(z.read(n+'.json')) for n in ('e46','e54','current')]
    check(set(wrappers) == set(owners) == set(now['rows']) and len(wrappers) == 336, 'population')
    lookup = {(s['file'],s['blob'],int(s['line'])): k for k,s in sites.items()}
    check(len(lookup) == len(sites) == 351, 'sites')
    counts, rows, totals = defaultdict(Counter), [], Counter()
    for key, w in wrappers.items():
        owner = owners[key]
        for field in ('source_stop','fixture','original_failure','wrapper','credit'):
            check(w[field] == owner[field], 'identity')
        check(owner['adverse'] == w['unguarded_failure'] and w['credit'] == '0', 'disposition')
        report = w['report']
        check(owner['review_id'] == (key[:-2]+'B]' if report == '94-E' else key), 'owner')
        order = w['frozen_site_order'].split()
        n = int(w['measured'])
        doc = old if w['epoch'] == 'e46' else later
        offsets, details, calls = trace(doc, key, lookup, sites, order)
        current, actual, entries = trace(now, key, lookup, sites, order[:n])
        targets, context, evidence = bind(w, order, sites, data)
        codes = classify(order, n, targets, report)
        totals.update(codes)
        for site, code in zip(order,codes,strict=True):
            counts[site][code] += 1
        differences = [i+1 for i in range(n) if wire(details[i]) != wire(actual[i])]
        residual = [i for i in differences if diagnostic(details[i-1],order[i-1])
                    != diagnostic(actual[i-1],order[i-1])]
        totals['residual'] += len(residual)
        totals['detail_changes'] += len(differences)
        totals['receipt_only'] += int(not targets)
        common = 0
        for a,b in zip(calls,entries):
            if a != b:
                break
            common += 1
        rows.append(dict(nodeid=key,review_id=owner['review_id'],report=report,
            evidence_id=evidence,context=context,adverse=owner['adverse'],
            site_order=w['frozen_site_order'],codes=codes,
            frozen_offsets=' '.join(map(str, offsets)),measured_offsets=' '.join(map(str,current)),
            changed_detail_positions=' '.join(map(str,differences)),
            residual_positions=' '.join(map(str,residual)),
            frozen_calls=len(calls),measured_calls=len(entries),common_call_prefix=common,
            frozen_call_sha256=fingerprint(calls),measured_call_sha256=fingerprint(entries),
            stop=wire(now['rows'][key]['events'][-1]),credit=0))
    summary = []
    for site,s in sites.items():
        c = counts[site]
        check(sum(c.values()) == int(s['frozen']) and c['M'] == int(s['measured']), 'site totals')
        summary.append({**s, **{k:c[k] for k in 'MWPUEG'}})
    out.mkdir(exist_ok=True,parents=True)
    files = {name:write(out,name,items) for name,items in
             [('occurrences.csv',rows),('coverage.csv',summary)]}
    result = dict(counts=dict(totals),sites=len(summary),ids=len(rows),
                  sites_with_gap=sum(bool(s['G']) for s in summary),
                  ids_with_gap=sum('G' in r['codes'] for r in rows),
                  files=files,credit=0,decision='BLOCKED',authority='HOLD')
    (out/'summary100.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')


if __name__ == '__main__':
    build(Path(sys.argv[1]), Path(sys.argv[2]))
