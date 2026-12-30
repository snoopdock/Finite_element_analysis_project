"""Look up ordered helper assertion events for the 153 registered-method probes."""
import json
from pathlib import Path
import sys
import re
import zipfile
from qualify import HERE, same, sha, encode


def helpers(doc, key):
    source = doc['sources']
    return [[file, source[file]['blob'], line, explanation]
            for file, line, status, *explanation in doc['rows'][key]['events']
            if status == 'pass' and file != key.split('::')[0]]


def witnesses(directory):
    def read(artifact, digest, member):
        path = directory / f'{artifact}.zip'
        same(sha(path.read_bytes()),digest)
        with zipfile.ZipFile(path) as z:
            return json.loads(z.read(member+'.json'))

    now = read(18253649208,'97713f4c7f5094aa7ec00802554ceed2ae82657ed4b1cd69c1048b28f9d35ef3','unwrapped')
    result = {}
    for epoch in ('e46','e54'):
        old = read(18251226582,'51f07f0b20605466f644ed05b042264894bccb85d0f09bd620ebcc9e00d93a9e',epoch)
        for key in sorted(set(old['rows']) & set(now['rows'])):
            same(old['rows'][key]['params'], now['rows'][key]['params'])
            a,b = helpers(old,key), helpers(now,key)
            row = result[key] = dict(epoch=epoch, counts=[len(a),len(b)])
            if not a or [v[:3] for v in a] != [v[:3] for v in b]:
                row['alignment']='unavailable'
                continue
            row['alignment']='ordered pass sites'
            row['different']=[i for i,(l,r) in enumerate(zip(a,b)) if encode(l)!=encode(r)]
            def mask(event):
                return re.sub(r"0x[0-9a-f]{12}\b", "HEX12", encode(event))
            row["hex_only"]=[i for i in row["different"] if mask(a[i])==mask(b[i])]
            for i in sorted(set(row['different']) - set(row['hex_only'])):
                left, right = mask(a[i]), mask(b[i])
                path, _, line, _ = a[i]
                if (path.endswith('test_f2i1_shared_walk_admission.py') and line == 203 or
                    path.endswith('test_f2i3a_selector_extraction.py') and line == 205):
                    reduced, count = re.subn(r'tblen=(\d+)>',lambda m:f'tblen={int(m[1])-1}>',left)
                    same([reduced,count],[right,1])
                    label = 'traceback one frame shorter'
                elif path.endswith('test_f2k5a_reference_qualification.py') and line == 311:
                    pattern = r'(?<=\{| )\d{15}(?=: [01])'
                    def decimal_ids(text):
                        return re.subn(pattern,'DECIMAL',text)
                    same(decimal_ids(left),decimal_ids(right))
                    same(decimal_ids(left)[1],2)
                    label = 'two decimal dictionary keys'
                else:
                    same([path.split('/')[-1],line],['test_f2k5d_comparative_feasibility.py',607])
                    same(['/e54/' in left, '/measured/' in right],[True,True])
                    label = 'checkout paths visible in abbreviated receipt'
                row.setdefault('other',{})[str(i)] = label
            row['absent']=[i for i,(l,r) in enumerate(zip(a,b)) if not all(l[3]) or not all(r[3]) or not l[3] or not r[3]]
            row['at_limit']=[i for i,(l,r) in enumerate(zip(a,b)) if any(len(str(x))>=1200 for x in l[3]+r[3])]
        del old
    same(len(result),153)
    return result


if __name__ == '__main__':
    print(json.dumps(witnesses(Path(sys.argv[1])),sort_keys=True,indent=1))
