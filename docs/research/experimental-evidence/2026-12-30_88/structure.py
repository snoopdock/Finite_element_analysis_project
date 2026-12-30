"""Protect effective binding, restoration and class closures independently of rewrite syntax."""
import ast
import inspect
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'s187'))
import observe as o
import test_f2k6_production_traversal as p

c=p.candidate
w=c.walk


def function(source,owner,name):
    cls,=[x for x in ast.parse(source).body if isinstance(x,ast.ClassDef) and x.name==owner.__name__]
    method,=[x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name==name]
    return method


def inspect_owner(fn,owner,body):
    uses=any(isinstance(n,ast.Name) and n.id=='super' for n in ast.walk(body))
    cells=inspect.getclosurevars(fn).nonlocals
    if uses or '__class__' in cells:
        assert cells['__class__'] is owner
    return uses


def main():
    assert o.git('rev-parse','HEAD')==os.environ['CANDIDATE']
    p.verify_historical_sources()
    saved=dict(p.PRODUCTION)
    report=dict(commit=o.git('rev-parse','HEAD'),tree=o.git('rev-parse','HEAD^{tree}'),methods={},receivers={})
    for path,(module,owner,methods) in c.CLASSES.items():
        current=(Path.cwd()/path).read_text()
        for name in ('walk','_build_adjacency','_candidate_edges'):
            live=getattr(owner,name)
            original=p.PINNED_SOURCES[path]
            a,b=(function(s,owner,name) for s in (original,current))
            assert ast.dump(a.args)==ast.dump(b.args)
            assert Path(live.__code__.co_filename).resolve()==(Path.cwd()/path).resolve()
            assert live.__globals__ is vars(module)
            old=c.compile_method(original,owner,name,module,'s188-original')
            assert inspect.signature(old)==inspect.signature(live)
            report['methods'][owner.__name__+'.'+name]=dict(source=path,blob=o.git('hash-object',path),
                baseline=c.PINS[path],signature=ast.unparse(b.args),selected=name in methods,
                old_super=inspect_owner(old,owner,a),current_super=inspect_owner(live,owner,b))
    with p.historical_comparison():
        assert all(getattr(cls,n) is not value for (cls,n),value in saved.items())
    assert all(getattr(cls,n) is value for (cls,n),value in saved.items())
    for backend in ('reference','networkx','scipy','igraph'):
        case=c.spec.motif('M3')
        engine=c.obs.make_engine(backend,c.spec.build_graph(case))
        before=c.obs.call(engine,case)
        assert w._binding_policy(engine)
        controls=[]
        for name in ('walk','_build_adjacency','_candidate_edges','context_edges'):
            bound=getattr(engine,name,None)
            with patch.object(engine,name,bound,create=True):
                assert not w._binding_policy(engine)
                assert c.obs.call(engine,case)==before
            assert w._binding_policy(engine)
            controls.append(name if bound is not None else "added "+name)
        for owner in type(engine).__mro__:
            if owner not in w._binding_policy.expected:
                continue
            fn=owner._candidate_edges
            def forward(*args,**kwargs):
                return fn(*args,**kwargs)
            with patch.object(owner,'_candidate_edges',forward):
                assert not w._binding_policy(engine)
                assert c.obs.call(engine,case)==before
            assert w._binding_policy(engine) and owner._candidate_edges is fn
            controls.append(owner.__name__+'._candidate_edges')
        assert c.obs.call(engine,case)==before
        report['receivers'][backend]=dict(rejected_bindings=controls,restored=True,examined=before.examined_edges)
    assert len(report['methods'])==9 and sum(r['selected'] for r in report['methods'].values())==6
    assert not o.git('status','--porcelain','--untracked-files=no')
    Path(sys.argv[1]).write_text(json.dumps(report,indent=2,sort_keys=True))


if __name__=='__main__':
    main()
