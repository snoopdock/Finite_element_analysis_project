"""Separate early refusal from commit behavior on two trusted fixtures."""
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
import json
import os
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'s187'))
import observe as o
import test_f2k6c2_mutation_conformance as m


def verdict(fn,*args):
    try:
        fn(*args)
    except AssertionError as exc:
        assert str(exc).startswith(('A:','B:'))
        return str(exc).splitlines()[0]
    return 'accepted'


def run(case,selected):
    name='visited_before_exam'
    good,trace=m.observe(case,True)
    m.spec.check_math(case,good)
    m.spec.check_prefix(case,good,trace)
    reached=[]
    module,cls,variants,mark,reverse=m.compile_changed(*m.mutation(name),reached)
    original={key:getattr(cls,key) for key in variants}
    codes={variants[n].__code__:n for n in selected}
    calls=Counter()
    def profile(frame,event,arg):
        if event=='call' and frame.f_code in codes:
            calls[codes[frame.f_code]]+=1
    with ExitStack() as stack:
        stack.enter_context(patch.object(module,'_reach',mark,create=True))
        for key in selected:
            stack.enter_context(patch.object(cls,key,variants[key]))
        previous=sys.getprofile()
        sys.setprofile(profile)
        try:
            actual,events=m.observe(case,True)
        finally:
            sys.setprofile(previous)
    assert all(getattr(cls,key) is fn for key,fn in original.items())
    assert m.observe(case,True)==(good,trace)
    a=verdict(m.spec.check_math,case,actual)
    b=verdict(m.spec.check_prefix,case,actual,events)
    assert isinstance(actual,m.w.TraversalResult)
    assert bool(reached)==('begin' in selected)
    assert bool(calls['commit'])==('commit' in selected and ('begin' not in selected or case.B==2))
    assert bool(calls['begin'])==('begin' in selected)
    assert actual!=good and b.startswith('B:')
    return dict(case=case.identity(),selected=selected,calls=calls,markers=reached,
                original=good.examined_edges,mutant=actual.examined_edges,stop=actual.stop_reason,
                math=a,ordered=b,restored=True,events=events.events)


if __name__=='__main__':
    assert o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    m.production.pin()
    rows=[run(case,selected) for case in (m.CASES['visited_before_exam'],m.spec.motif('M6',B=2))
          for selected in (['begin'],['commit'],['begin','commit'])]
    assert not o.git('status','--porcelain','--untracked-files=no')
    Path(sys.argv[1]).write_text(json.dumps(rows,sort_keys=True,indent=1))
