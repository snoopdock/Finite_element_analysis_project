"""Adversarial changes to both sides of the review must be rejected."""
from copy import deepcopy
from review112 import review,inputs,Path,sys,require
from verify_candidate import verify,read


def reject(check,*args):
    try:
        check(*args)
    except ValueError:
        return
    raise AssertionError('altered evidence accepted')


base,docs=inputs(Path(sys.argv[1]))
old=docs['stage']
current=read(Path(sys.argv[2]))
review(base,docs)
verify(old,current)
k=next(k for k,row in old['rows'].items() if len(row['events'])>10)
epoch=base[k][0]
for field,value in [(0,False),(1,'999'),(2,['a'*64,[['blind',False]]]),(3,'b'*64)]:
    changed=deepcopy(current)
    changed['rows'][k]['events'][0][field]=value
    reject(verify,old,changed)
    changed=deepcopy(docs)
    changed[epoch]['rows'][k]['events'][0][field]=value
    reject(review,base,changed)
for field,value in [('restored',True),('outcomes',{}),('events',[])]:
    changed=deepcopy(docs)
    changed[epoch]['rows'][k][field]=value
    reject(review,base,changed)
changed=deepcopy(current)
changed['rows'][k]['events'][0][2][1][0][1]=0
reject(verify,old,changed)
reject(verify,old,dict(current,exit=False))
reject(verify,old,dict(current,tree='0'*40))
print('14 evidence perturbations rejected')
