"""Compare the historical helper and Stage 1 checked record on the same complete records."""
from pathlib import Path
import json
import sys
import probe106 as probe

original = probe.check_records
results = []


def compare(local,env,nodeid,position):
    from test_f2b6_cumulative_extraction_gate import s106_checked_record as checked
    result=original(local,env)
    case,backend,record=local['case'],local['backend'],local['record']
    token=record[0]
    legacy=env['check_record']
    assert checked(case,record,backend)==token
    mutations=[('token',None,(False,*record[1:])),('token',None,(float(token),*record[1:])),
               ('token',None,(None,*record[1:])),('token',None,(-1,*record[1:]))]
    variant=record[4]['variant']
    if type(variant) is int and variant in (0,1):
        mutations.append(('payload','variant',(*record[:4],{'variant':bool(variant)},*record[5:])))
    for j,value in enumerate(record[-1]):
        if type(value) is int and value in (0,1):
            ref=record[-1][:j]+(bool(value),)+record[-1][j+1:]
            mutations.append(('reference',str(j),(*record[:-1],ref)))
    for reason,field,bad in mutations:
        try:
            received=legacy(case,bad,backend,local['engine'])
        except AssertionError as exc:
            assert reason=='token' and str(exc).splitlines()[0]=='C: token range'
            accepted=False
        else:
            assert reason!='token' and received==token
            accepted=True
        try:
            checked(case,bad,backend)
        except ValueError as exc:
            assert type(exc) is ValueError and str(exc)==reason
        else:
            raise AssertionError('accepted change')
        results.append([nodeid,position,backend,token,reason,field,accepted])
    assert checked(case,record,backend)==legacy(case,record,backend,local['engine'])==token
    return result
