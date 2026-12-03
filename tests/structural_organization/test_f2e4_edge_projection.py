"""F2e.4: exact shallow projection extraction, legacy bindings retained."""
import ast
import hashlib
import importlib
from pathlib import Path
import pickle
import subprocess
import sys

import pytest

from graph_engine.model.edge_projection import project_edge_record
from graph_engine.model.semantic_graph import SemanticEdge
from tools.scan_f1_compatibility import git

ROOT = Path(__file__).resolve().parents[2]
OLD = "audit_engine.semantic_audit.graph.analysis.identity"
FIELDS = ("source_id", "target_id", "relation_type", "attributes", "metadata")
KEYS = ("source", "target", "relation", "attributes", "metadata")


def test_projection_finite_oracle_and_aliases():
    legacy = importlib.import_module(OLD)
    for source in ("a", " a ", "é", "e\u0301"):
        for target in ("b", "é"):
            for relation in ("R", " R "):
                attrs = {"n": [1]}
                meta = {"m": {"x": True}}
                edge = SemanticEdge(source, target, relation, attrs, meta)
                expected = dict(zip(KEYS, (source,target,relation,attrs,meta)))
                one = project_edge_record(edge)
                two = legacy.edge_payload(edge)
                assert one == two == expected
                assert tuple(one) == tuple(two) == KEYS
                assert one is not two and one is not expected
                assert one["attributes"] is two["attributes"] is attrs
                assert one["metadata"] is two["metadata"] is meta
                one["metadata"]["m"]["x"] = False
                assert two["metadata"]["m"]["x"] is False
                one["source"] = "changed"
                assert edge.source_id == source


def test_projection_attribute_order_and_exception_identity():
    legacy = importlib.import_module(OLD)
    sentinel = RuntimeError("sentinel")
    for fail in (*FIELDS, None):
        for project in (project_edge_record, legacy.edge_payload):
            trace = []

            class Edge:
                def __getattribute__(self, key):
                    trace.append(key)
                    if key == fail:
                        raise sentinel
                    return key

            if fail is None:
                assert project(Edge()) == dict(zip(KEYS,FIELDS))
                assert trace == list(FIELDS)
            else:
                with pytest.raises(RuntimeError) as err:
                    project(Edge())
                assert err.value is sentinel
                assert trace == list(FIELDS[:FIELDS.index(fail)+1])


def test_actual_legacy_delegation_and_preserved_patch_order(monkeypatch, record_testsuite_property):
    legacy = importlib.import_module(OLD)
    facade = importlib.import_module(OLD.rsplit(".",1)[0])
    edge = SemanticEdge("a","é","R",{"n":1},{"m":"x"})
    wire = '{"attributes":{"n":1},"metadata":{"m":"x"},"relation":"R","source":"a","target":"é"}'
    expected = "edge:" + hashlib.sha256(wire.encode()).hexdigest()[:24]
    assert legacy.project_edge_record is project_edge_record
    assert facade.edge_fingerprint is legacy.edge_fingerprint
    trace = []
    def spy(value):
        trace.append(value)
        return project_edge_record(value)
    with monkeypatch.context() as m:
        m.setattr(legacy,"project_edge_record",spy)
        assert facade.edge_fingerprint(edge) == expected
        assert len(trace) == 1 and trace[0] is edge
        m.setattr(legacy,"edge_payload",lambda e: {"sentinel": True})
        assert legacy.edge_fingerprint(edge) == "edge:" + hashlib.sha256(b'{"sentinel":true}').hexdigest()[:24]
        assert len(trace) == 1
        m.setattr(legacy,"deterministic_id",lambda n,p,length: (n,p,length))
        assert facade.edge_fingerprint(edge) == ("edge",{"sentinel":True},24)
    assert legacy.edge_fingerprint(edge) == expected
    for name in ("edge_payload","edge_fingerprint","graph_fingerprint","deterministic_id","_canonical_json"):
        function = getattr(legacy,name)
        assert function.__module__ == OLD and function.__globals__ is legacy.__dict__
        assert pickle.loads(("c"+OLD+"\n"+name+"\n.").encode()) is function
    record_testsuite_property("f2e4_actual_leaf_delegation","one call; old globals, qualified names and patch order preserved")


def test_exact_production_delta_and_neutral_dependency():
    import hashlib
    leaf_path = "graph_engine/model/edge_projection.py"
    raw = git(ROOT,"show","HEAD:"+leaf_path)
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == "b0ca1dcc0cf584609277683293964a08f5b219f9"
    leaf = ast.parse(raw)
    assert {node.module for node in ast.walk(leaf) if isinstance(node,ast.ImportFrom)} == {"__future__","typing"}
    assert not any(isinstance(n,ast.Import) for n in ast.walk(leaf))
    path = OLD.replace(".","/")+".py"
    legacy = git(ROOT,"show","HEAD:"+path)
    # Exact inverse of the only two source edits, independently compare old blob.
    restored = legacy.replace(b"\nfrom graph_engine.model.edge_projection import project_edge_record\n",b"")
    assert restored != legacy
    before = b'    return project_edge_record(edge)\n'
    after = b'    return {\n        "source": edge.source_id,\n        "target": edge.target_id,\n        "relation": edge.relation_type,\n        "attributes": edge.attributes,\n        "metadata": edge.metadata,\n    }\n'
    assert restored.count(before) == 1
    restored = restored.replace(before,after)
    assert hashlib.sha1(b"blob "+str(len(restored)).encode()+b"\0"+restored).hexdigest() == "cba61758a5727d24f7494b79c1616b9947c2fa0a"


def test_cold_neutral_import_without_audit(tmp_path):
    code = r'''
import sys
sys.path.insert(0,sys.argv[1])
from graph_engine.model.edge_projection import project_edge_record
from graph_engine.model.semantic_graph import SemanticEdge
assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
edge = SemanticEdge("a","b","R")
assert project_edge_record(edge)["source"] == "a"
assert project_edge_record(edge)["attributes"] is edge.attributes
'''
    subprocess.run([sys.executable,"-I","-S","-B","-c",code,str(ROOT)],cwd=tmp_path,check=True,timeout=30)
