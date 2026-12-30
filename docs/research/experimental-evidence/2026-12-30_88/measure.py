"""Reapply frozen inner procedures. Never impersonate the obsolete source variant."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'s187'))
import observe as o


def measure(item,record):
    import test_f2k6_production_traversal as p
    import test_f2k6b2_correction_candidates as comp
    c,k=p.candidate,p.kernel
    args=item.callspec.params
    label=args['label']
    fn=args['procedure']
    p.verify_historical_sources()
    saved=dict(p.PRODUCTION)
    assert all(getattr(cls,n) is f for (cls,n),f in saved.items())
    try:
        if 'unified_producer' in item.nodeid:
            @contextmanager
            def measured(flavor):
                assert flavor=='P'
                reach={}
                sites={f.__code__:cls.__name__+'.'+n for (cls,n),f in comp.ORIGINAL.items()}
                assert len(sites)==5
                previous=sys.getprofile()
                def profile(frame,event,arg):
                    if event=='call' and frame.f_code in sites:
                        obj=frame.f_locals[frame.f_code.co_varnames[0]]
                        lane='trusted' if comp.walk._binding_policy(obj) else 'legacy'
                        key=sites[frame.f_code]+':'+lane
                        reach[key]=reach.get(key,0)+1
                sys.setprofile(profile)
                try:
                    yield reach
                finally:
                    sys.setprofile(previous)
            with patch.object(comp,'installed',measured),patch.object(c,'neutral',k),patch.object(comp,'PairBuilder',k.PairBuilder):
                fn('P',*args['args'],record_testsuite_property=record)
        else:
            # The stored variant digest describes the current code, never the frozen B pin.
            with patch.object(p,'normalized_sources',lambda:comp.SOURCES),p.historical_comparison():
                if 'architecture' in args:
                    assert args['architecture']=='B'
                    item.obj(**args,record_testsuite_property=record)
                else:
                    fn('B',*args['args'],record_testsuite_property=record)
    finally:
        assert all(getattr(cls,n) is f for (cls,n),f in saved.items())
        assert k.drive is comp.DRIVE and sys.getprofile() is None


if __name__=='__main__':
    o.current=measure
    o.Observer.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(o.Observer.pytest_pyfunc_call)
    ids={key for key,v in o.ledger(85)['catalog']['audit'].items()
         if v[1]=='composite' and not key.endswith('-E]') and '[mutation_' not in key}
    assert len(ids)==266 and o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    assert not o.git('status','--porcelain','--untracked-files=no')
    plugin=o.Observer('inner',ids)
    paths=sorted({i.split('::')[0] for i in ids})
    code=pytest.main(['-q','--tb=short','-p','no:cacheprovider','-o','enable_assertion_pass_hook=true',*paths],plugins=[plugin])
    assert not o.git('status','--porcelain','--untracked-files=no')
    Path(sys.argv[1]).write_text(json.dumps(dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),
        python=sys.version,rows=plugin.rows,sources=plugin.sources,exit=int(code)),sort_keys=True))
    assert code in (0,1) and set(plugin.rows)==ids
    for row in plugin.rows.values():
        assert row['outcomes']['setup']==row['outcomes']['teardown']=='passed'
        assert row['outcomes']['call'] in ('passed','failed') and not row.get('missing')
