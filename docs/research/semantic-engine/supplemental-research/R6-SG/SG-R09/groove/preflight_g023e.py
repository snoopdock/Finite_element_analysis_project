#!/usr/bin/env python3
"""Offline regression of the new evidence checker using the pinned OLD G02.3c archive.
This constructs SYNTHETIC BFS-format records, never native BFS evidence."""
import argparse, zipfile, collections, hashlib
from pathlib import Path
from verify_g023e import verify, check_bounded, check_reference, need

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('archive',type=Path)
args=p.parse_args()
need(hashlib.sha256(args.archive.read_bytes()).hexdigest()=='76eb0973e97671a8e2ec06fc3a050d1180d266d817b37172a74adfd1147e4a85','old artifact identity')
check_reference(Path(__file__).resolve().with_name('historical-strict-dangling-reference-relation.json'))
with zipfile.ZipFile(args.archive) as z:
    old=z.read('native-exploration.log').decode().splitlines()
trans=collections.Counter((p[1],p[3]) for l in old if l.startswith('T\t') for p in [l.split('\t')])
states=[l.split('\t')[1] for l in old if l.startswith('S\t')]
rows=['BFS_PROFILE\t5.7.0\t1.8.0_514\tDEFAULT\ttrue\ttrue\t1000\t10000\tNoStateAcceptor\t0','BFS_STOP\tfalse\tfalse\tfalse\t0\t240\t1164\t0','BFS_BEGIN\t0\t240\t1164\t1164\t240']
rows.extend('DISCOVER\t%d\t%s'%(i,s) for i,s in enumerate(states,1))
for l in old:
    k=l.split('\t')[0]
    if k=='APPLY': rows.append(l.replace('APPLY\t','BFS_EVENT\t',1))
    elif k in {'S','N','E','TYPECHECK','T','W','Q','D'}:rows.append(l)
for s in states:
    for r in ['create-msg','del-proc','discard','discard2','first-proc','forward','leader']:rows.append('C\t%s\t%s\t%d'%(s,r,trans[s,r]))
rows.extend(['BFS_END\t240\t1164\t1164\t240','G02.3E_NATIVE_CLOSED\t240\t1164'])
print('SYNTHETIC FORMAT PREFLIGHT ONLY',verify('\n'.join(rows)))
for k,index,value in [('BFS_STOP',1,'true'),('C',3,'999'),('DISCOVER',2,'999'),('BFS_EVENT',1,'999'),('W',5,'YmFk'),('S',2,'false')]:
    bad=rows.copy();i=next(i for i,x in enumerate(bad) if x.startswith(k+'\t'));p=bad[i].split('\t');p[index]=value;bad[i]='\t'.join(p)
    try:verify('\n'.join(bad))
    except ValueError as exc:print(k,'rejected',exc)
    else:raise RuntimeError('mutation survived '+k)
print(check_bounded('BFS_PROFILE\t5.7.0\t1.8.0_514\tDEFAULT\ttrue\ttrue\t1000\t10000\tAnyStateAcceptor\t1\nBFS_STOP\ttrue\tfalse\ttrue\t1\t1\t0\t1\nBFS_BOUNDED_REJECTED\n'))
