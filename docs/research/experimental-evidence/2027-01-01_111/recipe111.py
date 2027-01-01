"""Rebuild the four recorded replacements from literals. Never execute a source fixture."""
import ast
import hashlib
import json
from pathlib import Path
import sys


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def literal(path,name):
    node,=[n for n in ast.parse(path.read_bytes()).body if isinstance(n,ast.Assign)
           and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)]
    return ast.literal_eval(node.value)


def build(root):
    d=root/'tests/structural_organization'
    raw=literal(d/'_f2k6_historical_sources.py','PINNED_SOURCES')['audit_engine/semantic_audit/graph/analysis/traversal.py']
    changes=literal(d/'test_f2k5c_mutation_and_exclusion.py','LATE_PROJECTION')
    source=raw.encode()
    blob=hashlib.sha1(b'blob '+str(len(source)).encode()+b'\0'+source).hexdigest()
    assert blob=='76b32561681fbc2d65ede06e3d9a3fab984bda7c'
    rows=[['130',[blob,blob]]]
    edits=[]
    text=raw
    for i,(old,new) in enumerate(changes):
        left,match,right=text.partition(old)
        assert match and old not in right
        line=1+left.count('\n')
        rows.append(['131',[i,digest(text),digest(old),digest(new),1,line]])
        edits.append(dict(line=line,before=old,after=new))
        text=left+new+right
    assert [e['line'] for e in edits]==[236,261,270,293]
    rows.append(['132',[digest(raw),digest(text),digest(json.dumps(edits,sort_keys=True))]])
    def parse(value):
        module=ast.parse(value)
        cls,=[c for c in module.body if isinstance(c,ast.ClassDef) and c.name=='GraphTraversalEngine']
        methods={m.name:ast.dump(m) for m in cls.body if isinstance(m,ast.FunctionDef)}
        walk,=[m for m in cls.body if isinstance(m,ast.FunctionDef) and m.name=='walk']
        cls.body.remove(walk)
        return methods,digest(ast.dump(module)),digest(ast.dump(walk))
    old,a,_=parse(raw)
    new,b,method=parse(text)
    assert old.keys()==new.keys() and {k for k in old if old[k]!=new[k]}=={'walk'} and a==b
    for site in ('133','134'):
        rows.append([site,['walk',digest(json.dumps(old,sort_keys=True)),digest(json.dumps(new,sort_keys=True))]])
    rows.append(['135',[a,b]])
    rows.append(['136',['<f2k5c:late_projection>']*2+['walk',True,method]])
    return rows


if __name__=='__main__':
    assert __debug__ and sys.version_info[:2]==(3,11)
    rows=build(Path(sys.argv[1]))
    expected=json.loads(Path(__file__).with_name('fixtures111.json').read_bytes())
    assert json.dumps(rows)==json.dumps(expected['late_projection'])
    print('Verified source, four progressive edits, isolated walk and method AST')
