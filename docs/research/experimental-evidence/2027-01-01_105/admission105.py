"""Compare the reference walk boundary on frozen A and current production methods."""
from pathlib import Path
import json
import sys
import subprocess

ROOT=Path.cwd()
sys.path[:0] = [str(ROOT),str(ROOT/'tests/structural_organization')]
import test_f2k6_production_traversal as p
spec = p.candidate.spec
walk = spec.walk


def observe():
    engine=walk.GraphTraversalEngine(spec.build_graph(spec.motif('M3')))
    rows=[]
    for root,args,message in [
        ('missing',dict(direction='invalid'),'direction must be outgoing, incoming, or both.'),
        ('missing',dict(max_depth=-1),"Traversal start node is absent from graph: 'missing'"),
        ('a',dict(max_depth=-1,max_steps=0),'max_depth must be non-negative or None.'),
        ('a',dict(max_visited_nodes=False,max_steps=0),'max_visited_nodes must be a positive integer or None.'),
        ('a',dict(max_visited_nodes=0),'max_visited_nodes must be a positive integer or None.'),
        ('a',dict(max_steps=True),'max_steps must be a positive integer or None.'),
        ('a',dict(max_steps=0),'max_steps must be a positive integer or None.')]:
        try:
            engine.walk(root,**args)
        except walk.GraphTraversalError as exc:
            assert type(exc) is walk.GraphTraversalError and str(exc)==message
        else:
            raise AssertionError(args)
        rows.append([root,args,message])
    seen=[]
    class Relation:
        def __str__(self):
            seen.append('R')
            return ' R '
    def count(**kw):
        return engine.walk('a',**kw).examined_edges
    positive=[count(max_depth=0),count(direction='outgoing',relation_types=[Relation()]),
              count(relation_types=['  ']),count(relation_types=None)]
    assert positive==[0,3,0,3] and seen==['R','R']
    return dict(errors=rows,examined=positive,conversions=seen)


if __name__=='__main__':
    assert __debug__
    head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    assert head==sys.argv[1]
    clean=observe()
    with p.historical_comparison():
        assert walk.GraphTraversalEngine.walk.__code__.co_filename.startswith('<f2k5d:historical-A:')
        old=observe()
    assert all(getattr(cls,n) is fn for (cls,n),fn in p.PRODUCTION.items())
    assert clean==old==observe()
    Path(sys.argv[2]).write_text(json.dumps(dict(commit=head,results=clean),sort_keys=True))
    print('Seven exact rejections and four accepted walks agree before, during and after comparison')
