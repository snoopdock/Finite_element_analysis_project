"""Recompute the non-producer ASTs and registered signatures from two source checkouts."""
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
BASE = 'audit_engine/semantic_audit/graph/'
CLASSES = {'analysis/traversal.py':'GraphTraversalEngine',
           'backend/adapter_traversal.py':'NativeAdapterGraphTraversalEngine',
           'backend/networkx_traversal.py':'NetworkXGraphTraversalEngine'}


def signature(node):
    return hashlib.sha256(ast.dump(node).encode()).hexdigest()


def inspect(root):
    results = {}
    for suffix,name in CLASSES.items():
        path = BASE+suffix
        raw = (root/path).read_bytes()
        blob = hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        tree = ast.parse(raw)
        cls, = [x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==name]
        methods = {}
        for method in ('_candidate_edges','_build_adjacency','walk'):
            if method == 'walk' and suffix!='analysis/traversal.py':
                continue
            if method == '_build_adjacency' and suffix=='backend/networkx_traversal.py':
                continue
            fn, = [x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name==method]
            methods[name+'.'+method] = signature(fn.args)
            if method!='walk':
                cls.body.remove(fn)
        results[path] = dict(blob=blob,residual=signature(tree),methods=methods)
    return results


if __name__=='__main__':
    data = dict(e54=inspect(Path(sys.argv[1])),stage=inspect(Path(sys.argv[2])))
    (HERE/'sources104.json').write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
