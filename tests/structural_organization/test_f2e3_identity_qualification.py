"""Independent known answers and scoped compatibility probes for F2e.3."""
import hashlib
import importlib
import json
import os
from pathlib import Path
import pickle
import subprocess
import sys
import types

import pytest

from f2e3_experiment import (Refusal, canonical, decode, frame, identify, read_verified,
                             MAX_BYTES, MAX_DEPTH, MAX_ITEMS, MAX_INT)
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge

LEGACY = "audit_engine.semantic_audit.graph.analysis.identity"
FIXTURE = Path(__file__).with_name("f2e3_experiment.py")


def expected(namespace, raw):
    preimage = b"ae46-id-exp/v1\x00" + namespace.encode("ascii") + b"\x00" + raw
    return "ae46-id-exp-v1:" + namespace + ":" + hashlib.sha256(preimage).hexdigest()


@pytest.mark.parametrize("value,wire", [
    (None, b"null"),
    (True, b"true"),
    (False, b"false"),
    (0, b"0"),
    (9007199254740991, b"9007199254740991"),
    (-9007199254740991, b"-9007199254740991"),
    ("é", b'"\xc3\xa9"'),
    ("e\u0301", b'"e\xcc\x81"'),
    ("\x00\b\t\n\f\r\"\\/", br'"\u0000\b\t\n\f\r\"\\/"'),
    ([True, 1, None], b"[true,1,null]"),
    ({"\ue000": 2, "\U00010000": 1}, b'{"\xf0\x90\x80\x80":1,"\xee\x80\x80":2}'),
    ({"z": [{"b": 2, "a": 1}], "a": []}, b'{"a":[],"z":[{"a":1,"b":2}]}'),
])
def test_literal_preimages(value, wire):
    assert canonical(value) == wire
    assert frame("graph", value) == b"ae46-id-exp/v1\0graph\0" + wire
    assert identify("graph", value) == expected("graph", wire)
    assert canonical(read_verified(wire, "graph", expected("graph", wire))) == wire


@pytest.mark.parametrize("raw,reason", [
    (b'{"x":1,"x":2}', "duplicate"),
    (br'{"x":1,"\u0078":2}', "duplicate"),
    (b'{"a":{"x":1,"x":2}}', "duplicate"),
    (b"NaN", "number"), (b"Infinity", "number"), (b"-Infinity", "number"),
    (b"1.0", "number"), (b"1e0", "number"), (b"-0", "integer"),
    (b"9007199254740992", "integer"), (b"-9007199254740992", "integer"),
    (br'"\ud800"', "unicode"), (br'{"\ufdd0":0}', "unicode"),
    (br'"\udbff\udfff"', "unicode"),
    (b'"\xff"', "wire syntax"), (b'\xef\xbb\xbfnull', "wire syntax"),
    (b"null true", "wire syntax"), (b"[", "wire syntax"),
    (b" " * 16385, "size"), (b"[" * 34 + b"0" + b"]" * 34, "depth"),
])
def test_wire_refusal(raw, reason):
    with pytest.raises(Refusal, match="^" + reason + "$"):
        decode(raw)


@pytest.mark.parametrize("value,reason", [
    (1.0, "type"), (-0.0, "type"), (float("nan"), "type"),
    (float("inf"), "type"), ((1,), "type"), ({1}, "type"),
    (b"x", "type"), ({1: "x"}, "string"), (object(), "type"),
    (MAX_INT + 1, "integer"), (-MAX_INT - 1, "integer"),
    ("\ud800", "unicode"), ("\U0001fffe", "unicode"), ({"\uffff": 1}, "unicode"),
])
def test_object_refusal(value, reason):
    with pytest.raises(Refusal, match="^" + reason + "$"):
        canonical(value)


def test_depth_size_item_and_cycle_boundaries():
    value = 0
    for _ in range(MAX_DEPTH):
        value = [value]
    assert decode(canonical(value)) == value
    with pytest.raises(Refusal, match="depth"):
        canonical([value])
    assert len(canonical("x" * (MAX_BYTES - 2))) == MAX_BYTES
    with pytest.raises(Refusal, match="size"):
        canonical("x" * (MAX_BYTES - 1))
    assert decode(canonical([0] * (MAX_ITEMS - 1))) == [0] * (MAX_ITEMS - 1)
    with pytest.raises(Refusal, match="items"):
        canonical([0] * MAX_ITEMS)
    cycle = []
    cycle.append(cycle)
    with pytest.raises(Refusal, match="cycle"):
        canonical(cycle)
    shared = [1]
    assert canonical([shared, shared]) == b"[[1],[1]]"


def test_value_domain_discrimination_and_permutation():
    # Finite model, with the expected JSON preimages independently enumerated.
    cases = [(False,b"false"),(0,b"0"),(True,b"true"),(1,b"1"),
             ("1",b'"1"'),([],b"[]"),({},b"{}"),([0,1],b"[0,1]"),
             ([1,0],b"[1,0]"),({"a":0,"b":1},b'{"a":0,"b":1}')]
    assert len({canonical(v) for v,_ in cases}) == len(cases)
    assert len({identify("graph",v) for v,_ in cases}) == len(cases)
    for v,w in cases:
        assert canonical(v) == w
    assert identify("graph", {"b":1,"a":0}) == expected("graph", b'{"a":0,"b":1}')
    assert identify("edge", [0,1]) != identify("graph",[0,1])
    assert decode(br'"a\"[{}]"') == 'a"[{}]'
    assert decode(br'"\ud800\udc00"') == "\U00010000"


@pytest.mark.parametrize("namespace", ["", "Graph", "a:b", "a\x00b", "é", "a"*65, 1])
def test_namespace_refusal(namespace):
    # All public namespace-bearing boundaries must reject the same input
    # before inspecting an independently inadmissible payload or claim.
    for call in (lambda: frame(namespace, object()),
                 lambda: identify(namespace, None),
                 lambda: identify(namespace, object()),
                 lambda: read_verified(b"not-json", namespace, None)):
        with pytest.raises(Refusal, match="^namespace$"):
            call()


def test_namespace_refusal_precedes_formatting_encoding_and_hashing(monkeypatch):
    module = importlib.import_module("f2e3_experiment")
    calls = []

    class Hostile:
        def __radd__(self, other):
            calls.append("concat")
            raise AssertionError("invalid namespace used in concatenation")

        def __str__(self):
            calls.append("str")
            raise AssertionError("invalid namespace coerced")

    class StringSubclass(str):
        def __radd__(self, other):
            calls.append("concat")
            raise AssertionError("namespace subclass used in concatenation")

    def unexpected(*args, **kwargs):
        calls.append("encoding-or-hash")
        raise AssertionError("invalid namespace reached computation")

    with monkeypatch.context() as m:
        m.setattr(module, "canonical", unexpected)
        # Replace the fixture's module binding, not shared hashlib state.
        m.setattr(module, "hashlib", types.SimpleNamespace(sha256=unexpected))
        for namespace in (Hostile(), StringSubclass("graph"), None, True, 1, b"graph"):
            for call in (lambda: frame(namespace, None),
                         lambda: identify(namespace, None),
                         lambda: read_verified(b"null", namespace, None)):
                with pytest.raises(Refusal, match="^namespace$"):
                    call()
    assert calls == []


def test_namespace_inclusive_boundaries_and_preimage():
    for name in ("a", "a" + "-" * 63, "a0-9"):
        raw = b"null"
        assert frame(name, None) == b"ae46-id-exp/v1\0" + name.encode("ascii") + b"\0" + raw
        claim = expected(name, raw)
        assert identify(name, None) == claim
        assert read_verified(raw, name, claim) is None


def test_reader_version_namespace_and_payload_binding():
    legacy = importlib.import_module(LEGACY)
    raw = b'{"x":1}'
    old = legacy.deterministic_id("graph", {"x":1}, length=32)
    new = expected("graph",raw)
    assert read_verified(b' { "x" : 1 } ', "graph", new) == {"x":1}
    for bad in (old, new.replace("exp-v1", "exp-v2"), new.upper(), expected("edge",raw)):
        with pytest.raises(Refusal, match="version or namespace"):
            read_verified(raw,"graph",bad)
    with pytest.raises(Refusal, match="binding"):
        read_verified(b'{"x":2}', "graph",new)
    # Legacy generic function accepts arbitrary namespaces and slicing.
    # Label syntax alone therefore cannot authenticate the record's codec.
    assert legacy.deterministic_id("ae46-id-exp-v1:graph", {"x":1}, length=64).startswith(
        "ae46-id-exp-v1:graph:")
    assert legacy.deterministic_id("ae46-id-exp-v1:graph", {"x":1}, length=64) != new


def test_content_occurrence_and_execution_preimages():
    a = {"source":"a","target":"b","relation":"R"}
    fingerprint = identify("edge",a)
    one = {"edge":fingerprint,"occurrence":0}
    two = {"edge":fingerprint,"occurrence":1}
    assert identify("occurrence",one) != identify("occurrence",two)
    assert identify("graph",[a,a]) != identify("graph",[a])
    assert identify("execution",{"graph":fingerprint,"operation":"walk"}) != identify(
        "execution",{"graph":fingerprint,"operation":"path"})


def test_legacy_function_global_binding_counterexample(monkeypatch, record_testsuite_property):
    legacy = importlib.import_module(LEGACY)
    facade = importlib.import_module(LEGACY.rsplit(".",1)[0])
    graph = SemanticGraph(nodes=[SemanticNode("a","T")])
    edge = SemanticEdge("a","a","R")
    original_graph = legacy.graph_fingerprint(graph)
    original_edge = legacy.edge_fingerprint(edge)
    # Exact current legacy source, separate module globals. This simulates the
    # natural wholesale relocation plus old aliases without modifying source.
    moved = types.ModuleType("detached_identity")
    path = Path(legacy.__file__)
    exec(compile(path.read_bytes(), str(path), "exec"), moved.__dict__)
    assert moved.graph_fingerprint(graph) == original_graph
    assert moved.edge_fingerprint(edge) == original_edge
    assert facade.graph_fingerprint is legacy.graph_fingerprint
    old_alias = moved.graph_fingerprint
    assert old_alias is moved.graph_fingerprint
    with monkeypatch.context() as m:
        m.setattr(legacy,"deterministic_id",lambda n,p,length=20:"patched:"+n)
        assert facade.graph_fingerprint(graph) == "patched:graph"
        assert legacy.edge_fingerprint(edge) == "patched:edge"
        assert old_alias(graph) == original_graph
        assert moved.edge_fingerprint(edge) == original_edge
    assert legacy.graph_fingerprint(graph) == original_graph
    assert legacy.edge_fingerprint(edge) == original_edge
    record_testsuite_property("f2e3_global_binding",json.dumps({
        "legacy_module_patch_observed":True,"detached_alias_patch_observed":False,
        "decision":"wholesale alias relocation not equivalent for patched legacy globals"}))


def test_trusted_legacy_function_pickle_and_cold_process(record_testsuite_property):
    legacy = importlib.import_module(LEGACY)
    for name in ("deterministic_id","edge_payload","edge_fingerprint","graph_fingerprint"):
        f = getattr(legacy,name)
        trusted = ("c"+LEGACY+"\n"+name+"\n.").encode("ascii")
        assert pickle.loads(trusted) is f
        for protocol in (0,4,pickle.HIGHEST_PROTOCOL):
            assert pickle.loads(pickle.dumps(f,protocol=protocol)) is f
    code = "import runpy,sys; m=runpy.run_path(sys.argv[1]); print(m['identify']('graph',{'z':1,'a':2}))"
    outputs = []
    for seed in ("1","2718"):
        # -I ignores PYTHONHASHSEED; use -S/-B and remove external Python path
        # while retaining the specified seed. Child loads explicit fixture only.
        env = {k:v for k,v in os.environ.items() if not k.startswith("PYTHON")}
        env["PYTHONHASHSEED"] = seed
        out = subprocess.check_output([sys.executable,"-S","-B","-c",code,str(FIXTURE)],
                                      cwd=FIXTURE.parent,env=env,text=True,timeout=30).strip()
        outputs.append(out)
    assert outputs == [expected("graph",b'{"a":2,"z":1}')] * 2
    record_testsuite_property("f2e3_process_identity",json.dumps(outputs))
