"""F2k.6B.2a-c — isolated boundary and representation comparisons.

S: guarded mutable sidecar, P: sealed paired sequence.
Both use an explicit exact-receiver trust boundary and historical producers
for unknown subclasses. Neither is installed as production. The real walk,
State and drive remain unchanged; real native adapter reads still execute.
"""
import ast
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass, FrozenInstanceError
from functools import wraps
import hashlib
import inspect
import json
from unittest.mock import patch

import pytest

import test_f2k6b_occurrence_compatibility as char

prior = char.prior
candidate, spec, obs, mut = prior.candidate, prior.spec, prior.obs, prior.mut
kernel, walk, ROOT = char.kernel, char.walk, char.ROOT
ARCHITECTURES = ("S", "P")
TRUSTED = tuple(row[1] for row in candidate.CLASSES.values())
PRODUCERS = tuple((path, module, cls, name)
    for path, (module, cls, names) in candidate.CLASSES.items()
    for name in names if name != "walk")
assert len(PRODUCERS) == 5 and len(TRUSTED) == 3
ORIGINAL = {(cls, name): getattr(cls, name) for _,_,cls,name in PRODUCERS}
DRIVE, WALK = kernel.drive, walk.GraphTraversalEngine.walk
SOURCES = {p: (ROOT/p).read_text(encoding="utf-8") for p in candidate.CLASSES}
BASELINE = "3b3ec0c31155bfa8fa991236c73d2cebe58ff77d"
BASELINE_REPORT = "b9c940f2bf6447b5976adefe87db390e33e35b167209d22fb1fed4f630e5bd9a"


@dataclass(frozen=True)
class OccurrenceRow:
    value: object
    token: object


@dataclass(frozen=True)
class SealedRows:
    """Immutable association/order, not a deep freeze of consumer payloads."""
    records: tuple

    def __iter__(self):
        return (record.value for record in self.records)

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        if isinstance(index, slice):
            # An ordinary list crosses into the untagged compatibility domain.
            return [record.value for record in self.records[index]]
        return self.records[index].value


class PairBuilder:
    """Only trusted construction; its mutable buffer never escapes as rows."""
    def __init__(self):
        self._records = []

    def append_indexed(self, value, token):
        self._records.append(OccurrenceRow(value, token))

    def sort(self, *, key=None, reverse=False):
        self._records.sort(key=(lambda item: key(item.value)) if key is not None
                           else (lambda item: item.value), reverse=reverse)

    def finish(self):
        return SealedRows(tuple(self._records))


def guarded_token(rows, index):
    # A length guard can conservatively give up a damaged batch's provenance.
    # It cannot establish that equal-length positions were never permuted.
    if type(rows) is kernel.IndexedRows and len(rows) == len(rows.tokens):
        return rows.tokens[index]
    return None


def paired_token(rows, index):
    if type(rows) is SealedRows:
        return rows.records[index].token
    return None


def finish(rows):
    return rows.finish()


def finish_map(mapping):
    return {node: rows.finish() for node, rows in mapping.items()}


def emit(record, architecture, key, payload):
    record("f2k6b2_" + architecture + "_" + key, spec.wire({
        "architecture": architecture, "baseline_commit": BASELINE,
        "baseline_report_sha256": BASELINE_REPORT, **payload,
    }))


def source_variants(architecture):
    assert architecture in ARCHITECTURES
    sources = dict(SOURCES)
    if architecture == "P":
        for path, text in sources.items():
            text = text.replace("_traversal_kernel.IndexedRows", "_f2k6b_builder")
            text = candidate.exact(text, "        return candidates\n",
                                   "        return _f2k6b_finish(candidates)\n")
            if path == candidate.REFERENCE:
                text = candidate.exact(text, "        return outgoing, incoming\n",
                    "        return _f2k6b_finish_map(outgoing), _f2k6b_finish_map(incoming)\n")
            if path == candidate.ADAPTER:
                text = candidate.exact(text, "        return dict(outgoing or {}), dict(incoming or {})\n",
                    "        return _f2k6b_finish_map(outgoing or {}), _f2k6b_finish_map(incoming or {})\n")
            sources[path] = text
    # Verify exact unchanged non-producer AST and method signatures.
    for path, (module, cls, methods) in candidate.CLASSES.items():
        before, old = candidate.class_node(SOURCES[path], cls.__name__)
        after, new = candidate.class_node(sources[path], cls.__name__)
        for name in methods:
            if name == "walk":
                continue
            a, z = candidate.method_node(old, name), candidate.method_node(new, name)
            assert ast.dump(a.args) == ast.dump(z.args)
            old.body.remove(a)
            new.body.remove(z)
        assert ast.dump(before) == ast.dump(after)
    return sources


def dispatch(historical, trusted, reach, label):
    @wraps(trusted)
    def boundary(receiver, *args, **kwargs):
        # Deliberately conservative classification. A subclass is NOT
        # automatically entitled to exact occurrence correspondence.
        lane = "trusted" if type(receiver) in TRUSTED else "legacy"
        key = label + ":" + lane
        reach[key] = reach.get(key, 0) + 1
        method = trusted if lane == "trusted" else historical
        return method(receiver, *args, **kwargs)
    return boundary


@contextmanager
def installed(architecture):
    sources = source_variants(architecture)
    prior.verify_historical_sources()
    assert all(getattr(cls, name) is fn for (cls,name),fn in ORIGINAL.items())
    assert kernel.drive is DRIVE and walk.GraphTraversalEngine.walk is WALK
    reach = {}
    with ExitStack() as stack:
        stack.enter_context(patch.object(kernel, "token_at",
                       guarded_token if architecture == "S" else paired_token))
        stack.enter_context(patch.object(candidate, "neutral", kernel))
        for path, (module, cls, methods) in candidate.CLASSES.items():
            if architecture == "P":
                for name, binding in (("_f2k6b_builder", PairBuilder),
                                      ("_f2k6b_finish", finish), ("_f2k6b_finish_map", finish_map)):
                    stack.enter_context(patch.object(module, name, binding, create=True))
        for path, module, cls, name in PRODUCERS:
            historical = candidate.compile_method(prior.PINNED_SOURCES[path], cls, name, module,
                                                  "6b2-legacy")
            trusted = (ORIGINAL[cls,name] if architecture == "S" else
                       candidate.compile_method(sources[path], cls, name, module, "6b2-paired"))
            wrapper = dispatch(historical, trusted, reach, cls.__name__ + "." + name)
            stack.enter_context(patch.object(cls, name, wrapper))
        yield reach
    assert all(getattr(cls, name) is fn for (cls,name),fn in ORIGINAL.items())
    assert kernel.drive is DRIVE and walk.GraphTraversalEngine.walk is WALK


def graph():
    return candidate.legacy.graph([("a","b","R"),("a","c","R"),("a","d","R")])


class Legacy(walk.GraphTraversalEngine):
    pass


def rows_for(engine, node="a"):
    outgoing, incoming = engine._build_adjacency()
    return engine._candidate_edges(node, direction=walk.TraversalDirection.OUTGOING,
            relation_types=None, outgoing=outgoing, incoming=incoming)


def assert_legacy(reach):
    assert reach["GraphTraversalEngine._build_adjacency:legacy"] > 0
    assert reach["GraphTraversalEngine._candidate_edges:legacy"] > 0


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_candidate_source_and_boundary(architecture, record_testsuite_property):
    for path, oid in char.PINS.items():
        assert mut.blob((ROOT/path).read_bytes()) == oid
    sources = source_variants(architecture)
    with installed(architecture) as reach:
        ordinary = rows_for(Legacy(graph()))
        tagged = rows_for(walk.GraphTraversalEngine(graph()))
        assert type(ordinary) is list
        assert type(tagged) is (kernel.IndexedRows if architecture == "S" else SealedRows)
        assert [kernel.token_at(ordinary,i) for i in range(len(ordinary))] == [None]*3
        assert [kernel.token_at(tagged,i) for i in range(len(tagged))] == [0,1,2]
        assert list(ordinary) == list(tagged)
        assert_legacy(reach)
        assert reach["GraphTraversalEngine._build_adjacency:trusted"] == 1
        assert reach["GraphTraversalEngine._candidate_edges:trusted"] == 1
        assert kernel.drive is DRIVE and walk.GraphTraversalEngine.walk is WALK
    material = {"sources": {p: mut.sha(s.encode()) for p,s in sources.items()},
                "dispatch": inspect.getsource(dispatch),
                "representation": inspect.getsource(OccurrenceRow)+inspect.getsource(PairBuilder)+inspect.getsource(SealedRows)+inspect.getsource(finish)+inspect.getsource(finish_map)
                    if architecture == "P" else (ROOT/prior.KERNEL).read_text(),
                "token": inspect.getsource(paired_token if architecture == "P" else guarded_token)}
    emit(record_testsuite_property, architecture, "source_boundary", {
        "candidate_sha256": hashlib.sha256(spec.wire(material).encode()).hexdigest(),
        "source_sha256": material["sources"], "actual_pins": char.PINS,
        "qualification_module_blob": mut.blob((ROOT/"tests/structural_organization/test_f2k6b2_correction_candidates.py").read_bytes()),
        "known_receivers": [cls.__name__ for cls in TRUSTED], "reach": reach,
        "changed_producers": [cls.__name__+"."+name for _,_,cls,name in PRODUCERS],
        "walk_and_driver_unmodified": True, "positive_runtime_edits": 0,
    })


@pytest.mark.parametrize("architecture", ARCHITECTURES)
@pytest.mark.parametrize("name,expected,disposition", char.OPERATIONS, ids=char.IDS)
def test_legacy_container_operations(architecture,name,expected,disposition,record_testsuite_property):
    with installed(architecture) as reach:
        rows = rows_for(Legacy(graph()))
        assert type(rows) is list
        char.change(rows, name, lambda item: item[1])
        actual = [r[1] for r in rows]
        assert actual == ["bcd"[i] for i in expected]
        assert [kernel.token_at(rows,i) for i in range(len(rows))] == [None]*len(rows)
        assert_legacy(reach)
    emit(record_testsuite_property,architecture,"container_"+name,{
        "rows": actual, "historical_disposition":disposition,
        "C": "unknown", "exact_list": True, "reach":reach})


def equal_legacy(architecture,name,*,cap=None,adjacency=False):
    a, ae, at, ax = char.exercise(name,historical=True,cap=cap,adjacency=adjacency)
    assert a is not None and ax is None and not at
    with installed(architecture) as reach:
        b, be, bt, bx = char.exercise(name,cap=cap,adjacency=adjacency)
        assert b == a and be == ae and bx is None
        assert bt == [(None,n) for n in ae]
        assert_legacy(reach)
    return {"effects":be,"tokens":bt,"examined":b.examined_edges,
            "stop":b.stop_reason,"historical_result_equal":True,"reach":reach}


@pytest.mark.parametrize("architecture", ARCHITECTURES)
@pytest.mark.parametrize("name,expected,disposition", char.OPERATIONS, ids=char.IDS)
def test_actual_legacy_override(architecture,name,expected,disposition,record_testsuite_property):
    data = equal_legacy(architecture,name)
    assert data["effects"] == ["bcd"[i] for i in expected]
    emit(record_testsuite_property,architecture,"override_"+name,
         {**data,"previous_disposition":disposition})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
@pytest.mark.parametrize("cap",(2,3))
def test_step_refusal(architecture,cap,record_testsuite_property):
    data = equal_legacy(architecture,"append",cap=cap)
    assert data["examined"]==cap and data["stop"]=="max_traversal_steps"
    emit(record_testsuite_property,architecture,"cap_"+str(cap),data)


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_adjacency_override(architecture,record_testsuite_property):
    data = equal_legacy(architecture,"append",adjacency=True)
    assert data["effects"]==["b","b","c","d"]
    emit(record_testsuite_property,architecture,"adjacency_append",data)


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_legacy_aliased_reversal(architecture,record_testsuite_property):
    case,g = obs.alias_graph()
    class Reverse(Legacy):
        def _build_adjacency(self):
            outgoing,incoming = super()._build_adjacency()
            rows = outgoing["a"]
            assert type(rows) is list and rows[0] is rows[1]
            list.reverse(rows)
            return outgoing,incoming
    with prior.historical_comparison():
        expected = obs.call(Reverse(g),case)
    tokens = []
    real = kernel.State.begin
    def begin(state,token,neighbor):
        p = real(state,token,neighbor)
        if p is not None:
            tokens.append(p.token)
        return p
    with installed(architecture) as reach, patch.object(kernel.State,"begin",begin):
        result = obs.call(Reverse(g),case)
        assert result==expected and tokens==[None,None]
        assert_legacy(reach)
    emit(record_testsuite_property,architecture,"legacy_alias_reverse",{
        "equal":True,"tokens":tokens,"C":"unknown","reach":reach})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
@pytest.mark.parametrize("kind",("list","tuple","slice","copy","iterator"))
def test_untagged_provider(architecture,kind,record_testsuite_property):
    with installed(architecture):
        builder = kernel.IndexedRows() if architecture=="S" else PairBuilder()
        for i in range(3):
            builder.append_indexed((i,str(i)),i)
        rows = builder if architecture=="S" else builder.finish()
        values = {"list":lambda:list(rows),"tuple":lambda:tuple(rows),
                  "slice":lambda:rows[:],"copy":lambda:list(rows).copy(),
                  "iterator":lambda:iter(rows)}[kind]()
        calls = []
        def effect(pending,edge):
            calls.append((pending.token,edge))
            return edge
        result = kernel.drive("r",1,None,None,lambda _:values,effect)
        assert calls==[(None,i) for i in range(3)] and result.examined==3
        assert [h.node for h in result.hits]==["0","1","2"]
    emit(record_testsuite_property,architecture,"untagged_"+kind,{"effects":calls,"C":"unknown"})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_legacy_sort_key_exception(architecture,record_testsuite_property):
    marker = RuntimeError("key sentinel")
    seen=[]
    with installed(architecture):
        rows=rows_for(Legacy(graph()))
        before=list(rows)
        def key(row):
            seen.append(row[1])
            if row[1]=="c":
                raise marker
            return row[1]
        with pytest.raises(RuntimeError) as failure:
            rows.sort(key=key)
        assert failure.value is marker and seen==["b","c"] and rows==before
    emit(record_testsuite_property,architecture,"sort_fault",{"exception_identity":True,"calls":seen})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_legacy_sort_visibility(architecture,record_testsuite_property):
    seen=[]
    with installed(architecture):
        rows=rows_for(Legacy(graph()))
        def key(row):
            seen.append(len(rows))
            return row[1]
        rows.sort(key=key,reverse=True)
        assert seen==[0,0,0] and [r[1] for r in rows]==["d","c","b"]
    emit(record_testsuite_property,architecture,"sort_visibility",{"observed_lengths":seen})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_legacy_exact_type(architecture,record_testsuite_property):
    class Exact(Legacy):
        def _candidate_edges(self,*args,**kwargs):
            rows=super()._candidate_edges(*args,**kwargs)
            assert type(rows) is list
            return rows
    with prior.historical_comparison():
        expected=Exact(graph()).walk("a")
    with installed(architecture) as reach:
        result=Exact(graph()).walk("a")
        assert result==expected
        assert_legacy(reach)
    emit(record_testsuite_property,architecture,"exact_list",{"equal":True,"reach":reach})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
@pytest.mark.parametrize("backend",obs.BACKENDS)
@pytest.mark.parametrize("label,case",obs.CASES,ids=[r[0] for r in obs.CASES])
def test_trusted_actual_correspondence(architecture,backend,label,case,record_testsuite_property):
    with prior.historical_comparison():
        a=obs.make_engine(backend,spec.build_graph(case))
        before=obs.snapshot(a)
        expected=obs.call(a,case)
        original_delta=obs.delta(before,obs.snapshot(a))
    with installed(architecture) as reach:
        b=obs.make_engine(backend,spec.build_graph(case))
        before=obs.snapshot(b)
        cap=candidate.TokenCapture(b,backend,label)
        with cap.installed():
            result=obs.call(b,case)
        delta=obs.delta(before,obs.snapshot(b))
        assert result==expected and delta==original_delta
        checked=obs.check_capture(case,result,cap.exact_row(),backend,b,label+":0")
        assert cap.cap.parity_calls==int(backend!="reference")
        assert any(k.endswith(":trusted") for k in reach)
        assert not any(k.endswith(":legacy") for k in reach)
    emit(record_testsuite_property,architecture,"native_"+backend+"_"+label,{
        "checked":checked,"delta":delta,"rows":cap.rows,"effects":cap.effects,
        "reach":reach,"historical_equal":True})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
@pytest.mark.parametrize("label,case",obs.CASES,ids=[r[0] for r in obs.CASES])
def test_real_igraph(architecture,label,case,record_testsuite_property):
    receipts=[]
    with installed(architecture) as reach:
        prior.test_real_igraph_local_occurrence_and_parity(label,case,
                         lambda key,value:receipts.append((key,json.loads(value))))
    assert len(receipts)==1 and receipts[0][1]["parity_verified"]
    assert reach["NativeAdapterGraphTraversalEngine._candidate_edges:trusted"]>0
    emit(record_testsuite_property,architecture,"igraph_"+label,{
        "receipt":receipts[0][1],"reach":reach})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_trusted_alias_positive(architecture,record_testsuite_property):
    case,g=obs.alias_graph()
    with installed(architecture):
        engine=walk.GraphTraversalEngine(g)
        cap=candidate.TokenCapture(engine,"reference","alias")
        with cap.installed():
            result=obs.call(engine,case)
        checked=obs.check_capture(case,result,cap.exact_row(),"reference",engine,"alias:0")
        assert cap.rows[0]==("a",(0,1)) and [x[0] for x in cap.effects]==[0,1]
    emit(record_testsuite_property,architecture,"trusted_alias",{
        "tokens":cap.effects,"checked":checked})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_trusted_base_list_bypass_discriminator(architecture,record_testsuite_property):
    case,g=obs.alias_graph()
    with installed(architecture):
        rows=rows_for(walk.GraphTraversalEngine(g))
        assert rows[0][0] is rows[1][0]
        before=[kernel.token_at(rows,i) for i in range(len(rows))]
        assert before==[0,1]
        if architecture=="S":
            list.reverse(rows)
            assert [kernel.token_at(rows,i) for i in range(len(rows))]==[0,1]
            disposition="silent wrong token"
        else:
            with pytest.raises(TypeError):
                list.reverse(rows)
            assert [kernel.token_at(rows,i) for i in range(len(rows))]==before
            disposition="ordinary mutation unavailable"
    emit(record_testsuite_property,architecture,"trusted_bypass",{
        "operation":"list.reverse","aliased":True,"before":before,
        "after":[0,1],"disposition":disposition,
        "scope":"adverse trusted-boundary exposure, not a supported legacy operation"})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_trusted_growth_discriminator(architecture,record_testsuite_property):
    with installed(architecture):
        rows=rows_for(walk.GraphTraversalEngine(graph()))
        if architecture=="S":
            rows.append(rows[0])
            assert len(rows)==4
            assert [kernel.token_at(rows,i) for i in range(4)]==[None]*4
            disposition="guard invalidates length mismatch"
        else:
            with pytest.raises(AttributeError):
                rows.append(rows[0])
            assert len(rows)==3 and [kernel.token_at(rows,i) for i in range(3)]==[0,1,2]
            disposition="ordinary mutation unavailable"
    emit(record_testsuite_property,architecture,"trusted_growth",{"disposition":disposition})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_forced_native_fallback_scope(architecture,record_testsuite_property):
    # Deliberate configuration control; not proof that the standard backend
    # selects the fallback. Actual complete native projection still executes.
    case=spec.motif("M3")
    with installed(architecture) as reach:
        engine=obs.ad.NativeAdapterGraphTraversalEngine(spec.build_graph(case),"scipy",verify_parity=False)
        engine._uses_native_local_adjacency=False
        rows=rows_for(engine,case.root)
        expected=spec.incidences(case,case.root)
        assert tuple((kernel.token_at(rows,i),n) for i,(_,n) in enumerate(rows))==tuple(expected)
        result=obs.call(engine,case)
        spec.check_math(case,result)
        assert reach["NativeAdapterGraphTraversalEngine._build_adjacency:trusted"]>0
        assert reach["GraphTraversalEngine._candidate_edges:trusted"]>0
    emit(record_testsuite_property,architecture,"forced_fallback",{
        "scope":"explicit synthetic fallback selection","tokens":expected,
        "examined":result.examined_edges,"reach":reach})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
@pytest.mark.parametrize("backend", ("networkx","scipy","igraph"))
def test_native_legacy_subclass_override(architecture,backend,record_testsuite_property):
    # A legacy subclass is not a trusted exact receiver. Parity is explicitly
    # disabled for the deliberate synthetic extra candidate; actual native
    # retrieval and integrity checks still run.
    base = (obs.nx.NetworkXGraphTraversalEngine if backend=="networkx"
            else obs.ad.NativeAdapterGraphTraversalEngine)
    class Extended(base):
        def _candidate_edges(self,node,**kwargs):
            rows=super()._candidate_edges(node,**kwargs)
            assert type(rows) is list
            if node=="a":
                rows.append(rows[0])
            return rows

    def execute():
        engine = (Extended(graph(),verify_parity=False) if backend=="networkx"
                  else Extended(graph(),backend,verify_parity=False))
        before=obs.snapshot(engine)
        result=engine.walk("a",max_depth=1)
        return result,obs.delta(before,obs.snapshot(engine))

    with prior.historical_comparison():
        original,original_delta=execute()
    tokens=[]
    real=kernel.State.begin
    def begin(state,token,neighbor):
        p=real(state,token,neighbor)
        if p is not None:
            tokens.append((p.token,p.neighbor))
        return p
    with installed(architecture) as reach, patch.object(kernel.State,"begin",begin):
        result,delta=execute()
        assert result==original and delta==original_delta
        assert tokens==[(None,n) for n in ("b","c","d","b")]
        assert result.examined_edges==4 and result.visited_nodes==("b","c","d")
        assert delta["native_adjacency_lookups"]==1 and delta["native_edge_occurrences_read"]==3
        assert delta["queries_succeeded"]==1 and delta["parity_verified_queries"]==0
        assert reach[base.__name__+"._candidate_edges:legacy"]>0
        assert not any(k.endswith(":trusted") for k in reach)
    emit(record_testsuite_property,architecture,"native_legacy_"+backend,{
        "result_equal":True,"tokens":tokens,"delta":delta,"reach":reach,
        "scope":"synthetic native subclass; explicitly parity disabled"})


@pytest.mark.parametrize("architecture", ARCHITECTURES)
def test_trusted_association_storage_discriminator(architecture,record_testsuite_property):
    with installed(architecture):
        if architecture=="S":
            rows=kernel.IndexedRows()
            value=object()
            rows.append_indexed(value,0)
            rows.append_indexed(value,1)
            rows.tokens[:]=[1,0]
            assert rows[0] is rows[1] and [kernel.token_at(rows,i) for i in range(2)]==[1,0]
            disposition="independent lane mutation possible"
        else:
            builder=PairBuilder()
            value=object()
            builder.append_indexed(value,0)
            builder.append_indexed(value,1)
            rows=builder.finish()
            assert rows[0] is rows[1]
            with pytest.raises(FrozenInstanceError):
                rows.records[0].token=1
            with pytest.raises(TypeError):
                rows.records[0]=rows.records[1]
            with pytest.raises(FrozenInstanceError):
                rows.records=tuple(reversed(rows.records))
            builder.append_indexed(value,2)
            builder.sort(key=lambda _:0,reverse=True)
            assert len(rows)==2 and [kernel.token_at(rows,i) for i in range(2)]==[0,1]
            assert len(builder.finish())==3
            disposition="sealed association and detached builder"
    emit(record_testsuite_property,architecture,"association_storage",{
        "disposition":disposition,"scope":"ordinary mutation, not hostile reflection or deep payload immutability"})
