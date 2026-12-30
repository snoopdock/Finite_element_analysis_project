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
    from contextlib import ExitStack
    observations=[]
    @contextmanager
    def clean(architecture):
        assert architecture=='B'
        counts=dict(state=0,driver_B=0,begins=0,commits=0,methods={})
        functions={f.__code__:(cls.__name__+'.'+n,n) for (cls,n),f in saved.items()}
        kernel={k.State.__init__.__code__:'state',k.drive.__code__:'driver_B',
                k.State.begin.__code__:'begins',k.State.commit.__code__:'commits'}
        def profile(frame,event,arg):
            if event!='call':
                return
            code=frame.f_code
            if code in kernel:
                counts[kernel[code]]+=1
            if code in functions:
                name,method=functions[code]
                receiver=frame.f_locals[code.co_varnames[0]]
                observations.append((name,type(receiver).__name__,comp.walk._binding_policy(receiver)))
                counts['methods'][name]=counts['methods'].get(name,0)+1
        with ExitStack() as stack:
            for (cls,n),f in saved.items():
                stack.enter_context(patch.object(cls,n,f))
            assert all(getattr(cls,n) is f for (cls,n),f in saved.items())
            previous=sys.getprofile()
            sys.setprofile(profile)
            try:
                yield comp.SOURCES,counts
            finally:
                sys.setprofile(previous)
    with p.historical_comparison(), patch.object(c,'installed',clean):
        if 'architecture' in args:
            assert args['architecture']=='B'
            item.obj(**args,record_testsuite_property=record)
        else:
            fn('B',*args['args'],record_testsuite_property=record)
    assert all(getattr(cls,n) is f for (cls,n),f in saved.items())
    assert k.drive is comp.DRIVE and sys.getprofile() is None
    record('binding_at_call',json.dumps(observations))


if __name__=='__main__':
    o.current=measure
    o.Observer.pytest_pyfunc_call=pytest.hookimpl(tryfirst=True)(o.Observer.pytest_pyfunc_call)
    ids={key for key,v in o.ledger(85)['catalog']['audit'].items()
         if v[1]=='composite' and not key.endswith('-E]') and '[mutation_' not in key}
    ids={key for key in ids if 'unified_producer' not in key and '[alias_' not in key and '[p6_' not in key}
    assert len(ids)==153 and o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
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
