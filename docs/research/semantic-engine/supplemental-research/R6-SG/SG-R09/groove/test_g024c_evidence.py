#!/usr/bin/env python3
"""Offline evidence regressions. Synthetic live-format adapter is NOT live evidence."""
import argparse
from pathlib import Path
import verify_g024c as v

p=argparse.ArgumentParser(description=__doc__);p.add_argument('archive',type=Path);p.add_argument('replay_log',type=Path);a=p.parse_args()
r=v.archived(a.archive);P,start,S,A,L,adj,_=v.validate_graph(r);marks=v.independent_marks(S,L,adj);raw=a.replay_log.read_bytes();result=v.check_output(raw,P,start,marks,'ARCHIVE_REPLAY');v.need(result['operator_mismatches']==6,'baseline')
def reject(name,fn):
    try:fn()
    except ValueError as e:print(name,'rejected:',e)
    else:raise RuntimeError(name+' survived')
for name,old,new in [('missing marking',b'MARK\tCTL-01\t0\ttrue\n',b''),('wrong marking',b'MARK\tCTL-01\t0\ttrue',b'MARK\tCTL-01\t0\tfalse'),('wrong Boolean result',b'BOOL\tZmFsc2UgLT4gZmFsc2U=\ttrue\tfalse\tfalse',b'BOOL\tZmFsc2UgLT4gZmFsc2U=\ttrue\ttrue\tfalse'),('missing completion',b'COMPLETE\tARCHIVE_REPLAY\n',b''),('wrong mode',b'MODE\tARCHIVE_REPLAY',b'MODE\tLIVE_GTS')]:
    v.need(old in raw,'mutation anchor');reject(name,lambda:v.check_output(raw.replace(old,new,1),P,start,marks,'ARCHIVE_REPLAY'))
# Adapter uses historical archive values and inferred roles, not observed live role receipts.
# Its only purpose is to exercise live-format parser and relational checks offline.
rows=['MODE\tLIVE_GTS\t5.7.0\t1.8.0_fixture','MODEL\t0\t240\t1164','CLOSURE\tfalse\tfalse\tfalse\t0\t240\t1164']
for x in r['S']:rows.append('\t'.join(['S',x[0],x[10],x[11],x[12],x[13]]))
for k in ['N','E','Q']:rows.extend('\t'.join([k]+x) for x in r[k])
for x in r['T']:rows.append('\t'.join(['T',x[0],x[1],x[2],x[3],'FLAG' if x[3]=='true' else 'BINARY',x[8]]))
fixture='\n'.join(rows).encode();pr=v.records(fixture);p2,st,s2,a2,l2,adj2,roles=v.validate_graph(pr,True);v.need(p2==P and s2==S and a2==A and adj2==adj and roles=={'FLAG':358,'BINARY':806},'synthetic adapter');print('SYNTHETIC live-format preflight only: passed')
for name,old,new in [('native role corruption',b'\ttrue\tFLAG\t',b'\ttrue\tBINARY\t'),('open frontier',b'CLOSURE\tfalse\tfalse\tfalse\t0',b'CLOSURE\tfalse\tfalse\tfalse\t1'),('wrong value algebra',b'\ttrue\tamludDox',b'\tfalse\tamludDox')]:
    v.need(old in fixture,'mutation anchor');reject(name,lambda:v.validate_graph(v.records(fixture.replace(old,new,1)),True))
print('8/8 targeted corruptions rejected; no live execution or frozen-file comparison performed by this test.')
