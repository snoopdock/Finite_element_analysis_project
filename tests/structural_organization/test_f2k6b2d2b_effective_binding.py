"""F2k.6B.2d.2b: U with effective-binding compatibility policy (T2+).

T1 is the measured exact-class U comparator. T2 checks selected effective
bindings and the relevant owner lineage; T2+ additionally relinquishes sealed
provenance at the actual walk provider return when the receiver is unqualified.
Not a hostile-runtime security boundary. No production modification.
"""
import ast
from contextlib import ExitStack, contextmanager
from functools import wraps
import hashlib
import inspect
import json
from unittest.mock import patch

import pytest

import test_f2k6b2d2a_unified_producer as u

comp, prior, candidate = u.comp, u.prior, u.candidate
spec, obs, mut, kernel, walk, ROOT = u.spec, u.obs, u.mut, u.kernel, u.walk, u.ROOT
U_ID = "286789f5adadf4f3fb0566c7189dc4bb5a53c108b93512231b518584f61fc20a"
U_PATH = "tests/structural_organization/test_f2k6b2d2a_unified_producer.py"
U_BLOB = "e4add8beddd1a6b3765839cc4d746edcc1ada3a4"
U_SOURCE = {
    candidate.REFERENCE:"f44cbc426e1a02fb6c836e07b9f11f0c82fba213f66c6a03d9e17dad9f5b8008",
    candidate.ADAPTER:"296e5a25cab770142b68fa5aae56ebfbc0a86c6a1eab01eb4e1f2ea80a314d2d",
    candidate.NETWORKX:"9cc7c5aa206f087b165c8edf5371173083b1e63a70b46c41206648f6f823a52a",
}
BASELINE = "fc64870851fac0c054fc5d93c6ce3f04be8ad829"
REPORT = "214f61d23842fe91d26a179daa262baa41c34bd5ca2611b71ce0d2da42b648af"
BACKENDS = ("reference","networkx","scipy","igraph")
NATIVE = BACKENDS[1:]
BINDINGS = ("walk","_build_adjacency","_candidate_edges","context_edges",
            "__getattribute__","__getattr__")
MISSING = object()


class BindingPolicy:
    """Static identity of selected effective bindings, not wrapper claims.

    Capture the test candidate's installed class bodies once. No user callback
    or descriptor is evaluated to classify the known ordinary receivers.
    Recheck at each construction decision and at the provider return.
    """
    def __init__(self):
        self.expected={}

    def capture(self):
        assert not self.expected
        self.expected={cls:{name:inspect.getattr_static(cls,name,MISSING)
                           for name in BINDINGS} for cls in comp.TRUSTED}

    def __call__(self,receiver):
        cls=type(receiver)
        if not any(cls is known for known in comp.TRUSTED):
            return False
        # Exact known classes have ordinary instance dictionaries. Never
        # classify unknown subclasses by inspecting their custom attributes.
        if any(name in object.__getattribute__(receiver,"__dict__") for name in BINDINGS):
            return False
        for owner in cls.__mro__:
            if owner not in self.expected:
                continue
            for name,expected in self.expected[owner].items():
                if inspect.getattr_static(owner,name,MISSING) is not expected:
                    return False
        return True


def pin():
    assert mut.blob((ROOT/U_PATH).read_bytes())==U_BLOB
    sources=u.source_variants()
    assert {p:mut.sha(s.encode()) for p,s in sources.items()}==U_SOURCE
    assert u.material_id(sources)==U_ID
    return sources


def guarded_walk_source():
    sources=pin()
    base=sources[candidate.REFERENCE]
    old="        def provider(current):\n            return self._candidate_edges("
    new="        def provider(current):\n            rows = self._candidate_edges("
    changed=candidate.exact(base,old,new)
    end="                incoming=incoming,\n            )\n\n        def project("
    replacement="                incoming=incoming,\n            )\n            return _binding_admit(self, current, rows)\n\n        def project("
    changed=candidate.exact(changed,end,replacement)
    assert changed.replace(replacement,end).replace(new,old)==base
    a,old_class=candidate.class_node(base,walk.GraphTraversalEngine.__name__)
    z,new_class=candidate.class_node(changed,walk.GraphTraversalEngine.__name__)
    before=candidate.method_node(old_class,"walk")
    after=candidate.method_node(new_class,"walk")
    assert ast.dump(before.args)==ast.dump(after.args)
    old_class.body.remove(before)
    new_class.body.remove(after)
    assert ast.dump(a)==ast.dump(z)
    return changed


def admit(policy,receiver,current,rows):
    # Do not eagerly consume ordinary lists, iterators or custom providers.
    # Only the exact sealed representation is converted at this boundary.
    if type(rows) is comp.SealedRows and not policy(receiver):
        return list(rows)
    return rows


def material():
    source=guarded_walk_source()
    return hashlib.sha256(spec.wire({"U":U_ID,"walk_source":mut.sha(source.encode()),
        "policy":inspect.getsource(BindingPolicy)+inspect.getsource(admit),
        "bindings":BINDINGS}).encode()).hexdigest()


def emit(record,label,data):
    record("f2k6b2d2b_T2plus_"+label,spec.wire({"U_material":U_ID,
        "candidate_sha256":material(),"baseline_commit":BASELINE,
        "baseline_report_sha256":REPORT,**data}))


@contextmanager
def installed():
    source=guarded_walk_source()
    policy=BindingPolicy()
    # U's five authoritative producer bodies are unchanged. Only its
    # classification function is substituted, and the walk provider guard
    # is compiled under the actual reference class binding.
    with patch.object(u,"trusted",policy),u.installed("P") as reach:
        with ExitStack() as stack:
            stack.enter_context(patch.object(walk,"_binding_admit",
                lambda receiver,current,rows:admit(policy,receiver,current,rows),create=True))
            fn=candidate.compile_method(source,walk.GraphTraversalEngine,"walk",walk,"6b2d2b-T2plus")
            stack.enter_context(patch.object(walk.GraphTraversalEngine,"walk",fn))
            policy.capture()
            stack.enter_context(patch.object(candidate.selectors,"old_source",prior.inverse_selector))
            stack.enter_context(patch.object(mut,"fault_state",candidate.actual_fault_state))
            yield policy,reach
    assert walk.GraphTraversalEngine.walk is comp.WALK and kernel.drive is comp.DRIVE


def engine_for(backend,graph,parity=False):
    if backend=="reference":
        return walk.GraphTraversalEngine(graph)
    if backend=="networkx":
        return obs.nx.NetworkXGraphTraversalEngine(graph,verify_parity=parity)
    return obs.ad.NativeAdapterGraphTraversalEngine(graph,backend,verify_parity=parity)


def test_source_and_binding_policy(record_testsuite_property):
    source=guarded_walk_source()
    with installed() as (policy,reach):
        reference=engine_for("reference",comp.graph())
        assert policy(reference) and not policy(comp.Legacy(comp.graph()))
        rows=comp.rows_for(reference)
        assert type(rows) is comp.SealedRows
        assert [kernel.token_at(rows,i) for i in range(len(rows))]==[0,1,2]
        assert walk.GraphTraversalEngine.walk.__code__.co_filename.startswith("<f2k5d:6b2d2b-T2plus:")
        assert kernel.drive is comp.DRIVE
        assert len(policy.expected)==3
    emit(record_testsuite_property,"source",{"U_source_sha256":U_SOURCE,
        "walk_variant_sha256":mut.sha(source.encode()),"producer_bodies":5,
        "unchanged_neutral_driver":True,"selected_bindings":BINDINGS,"reach":reach})


def direct_observation(backend,case,g,policy):
    engine=engine_for(backend,g)
    before=obs.snapshot(engine)
    original_admit=walk._binding_admit
    original_effect=walk.EvidenceRecord.from_edge
    events=[]
    def admission(receiver,node,rows):
        assert receiver is engine and policy(receiver)
        result=original_admit(receiver,node,rows)
        assert result is rows and type(rows) is comp.SealedRows
        tokens=tuple((kernel.token_at(rows,i),n) for i,(e,n) in enumerate(rows))
        assert all(engine.graph.edges[t] is e for (t,_),(e,_) in zip(tokens,rows))
        events.append(("candidates",node,tokens))
        return result
    def effect(cls,edge):
        state,_=candidate.locate_state()
        assert state is not None and state.pending is not None
        token=state.pending.token
        assert token is not None and engine.graph.edges[token] is edge
        result=original_effect(edge)
        events.append(("effect",token,result.evidence_id))
        return result
    with patch.object(walk,"_binding_admit",admission),patch.object(
            walk.EvidenceRecord,"from_edge",classmethod(effect)):
        result=obs.call(engine,case)
    spec.check_math(case,result)
    spec.check_prefix(case,result,spec.Observation(tuple(events),(),()))
    assert policy(engine)
    return result,events,obs.delta(before,obs.snapshot(engine))


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("label,case",obs.CASES,ids=[r[0] for r in obs.CASES])
def test_trusted_direct_correspondence(backend,label,case,record_testsuite_property):
    with u.installed("P"):
        old=engine_for(backend,spec.build_graph(case))
        before=obs.snapshot(old)
        expected=obs.call(old,case)
        old_delta=obs.delta(before,obs.snapshot(old))
    with installed() as (policy,reach):
        result,events,delta=direct_observation(backend,case,spec.build_graph(case),policy)
        assert result==expected and delta==old_delta
        if backend!="reference":
            parity_engine=engine_for(backend,spec.build_graph(case),parity=True)
            assert obs.call(parity_engine,case)==expected
            assert obs.snapshot(parity_engine)["parity_verified_queries"]==1
        assert any(k.endswith(":trusted") for k in reach)
        assert not any(k.endswith(":legacy") for k in reach)
    emit(record_testsuite_property,"trusted_"+backend+"_"+label,{"actual_events":events,
        "delta":delta,"U_equal":True,"parity_verified":backend!="reference","reach":reach,
        "observer":"provider return and actual pending effect; guarded methods not replaced"})


def test_trusted_reference_alias(record_testsuite_property):
    case,g=obs.alias_graph()
    with installed() as (policy,reach):
        result,events,delta=direct_observation("reference",case,g,policy)
    assert [e[1] for e in events if e[0]=="effect"]==[0,1]
    assert result.examined_edges==2 and len(result.evidence)==1
    emit(record_testsuite_property,"trusted_alias",{"actual_events":events,
        "same_object_distinct_positions":True,"reach":reach})


@contextmanager
def observe_begins(tokens):
    original=kernel.State.begin
    def begin(state,token,neighbor):
        p=original(state,token,neighbor)
        if p is not None:
            tokens.append((p.token,p.neighbor))
        return p
    with patch.object(kernel.State,"begin",begin):
        yield


def extension_run(backend,mode):
    engine=engine_for(backend,comp.graph())
    actual=engine._candidate_edges if mode=="instance" else type(engine)._candidate_edges
    received=[]
    if mode=="instance":
        @wraps(actual)
        def changed(node,**kwargs):
            rows=actual(node,**kwargs)
            received.append(type(rows).__name__)
            assert type(rows) is list
            rows.append(rows[0])
            return rows
        ctx=patch.object(engine,"_candidate_edges",changed)
    else:
        @wraps(actual)
        def changed(receiver,node,**kwargs):
            rows=actual(receiver,node,**kwargs)
            received.append(type(rows).__name__)
            assert type(rows) is list
            rows.append(rows[0])
            return rows
        ctx=patch.object(type(engine),"_candidate_edges",changed)
    before=obs.snapshot(engine)
    with ctx:
        result=engine.walk("a",max_depth=1)
    return result,obs.delta(before,obs.snapshot(engine)),received


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("mode",("instance","class"))
def test_effective_binding_override(backend,mode,record_testsuite_property):
    with prior.historical_comparison():
        expected,old_delta,received=extension_run(backend,mode)
    tokens=[]
    with installed() as (policy,reach),observe_begins(tokens):
        actual,delta,rows=extension_run(backend,mode)
        assert actual==expected and delta==old_delta and received==rows==["list"]
        assert tokens==[(None,n) for n in ("b","c","d","b")]
        assert actual.examined_edges==4 and any(k.endswith(":legacy") for k in reach)
        # Native construction can legitimately enter before the override.
        assert policy(engine_for(backend,comp.graph()))
    emit(record_testsuite_property,"override_"+backend+"_"+mode,{"historical_equal":True,
        "delta":delta,"returned_type":rows,"tokens":tokens,"reach":reach,
        "wrapper_has_wrapped":True,"scope":"parity disabled for deliberate synthetic candidate"})


def test_reference_adjacency_instance_override(record_testsuite_property):
    def execute():
        engine=walk.GraphTraversalEngine(comp.graph())
        original=engine._build_adjacency
        def extend():
            out,inc=original()
            assert type(out["a"]) is list
            out["a"].append(out["a"][0])
            return out,inc
        with patch.object(engine,"_build_adjacency",extend):
            return engine.walk("a",max_depth=1)
    with prior.historical_comparison():
        expected=execute()
    tokens=[]
    with installed() as (policy,reach),observe_begins(tokens):
        result=execute()
    assert result==expected and tokens==[(None,n) for n in ("b","b","c","d")]
    emit(record_testsuite_property,"adjacency_override",{"historical_equal":True,
        "tokens":tokens,"reach":reach})


def test_late_selector_override(record_testsuite_property):
    def execute(expect_sealed):
        engine=walk.GraphTraversalEngine(comp.graph())
        original=engine._candidate_edges
        observed=[]
        def changed(node,**kwargs):
            observed.append(type(kwargs["outgoing"]["a"]).__name__)
            rows=original(node,**kwargs)
            assert type(rows) is list
            rows.append(rows[0])
            return rows
        def selector():
            # Admission prepares this after the adjacency has been built.
            engine._candidate_edges=changed
            yield "R"
        try:
            result=engine.walk("a",relation_types=selector(),max_depth=1)
        finally:
            del engine._candidate_edges
        assert observed==["SealedRows" if expect_sealed else "list"]
        return result,observed
    with prior.historical_comparison():
        expected,_=execute(False)
    tokens=[]
    with installed() as (policy,reach),observe_begins(tokens):
        result,observed=execute(True)
    assert result==expected and tokens==[(None,n) for n in ("b","c","d","b")]
    assert reach["GraphTraversalEngine._build_adjacency:trusted"]==1
    assert reach["GraphTraversalEngine._candidate_edges:legacy"]==1
    emit(record_testsuite_property,"late_selector",{"historical_equal":True,
        "input_adjacency":observed,"tokens":tokens,"reach":reach})


@pytest.mark.parametrize("mode",("exact_instance","unknown_subclass"))
def test_forged_sealed_provider_is_downgraded(mode,record_testsuite_property):
    case,g=obs.alias_graph()
    expected=obs.call(walk.GraphTraversalEngine(g),case)
    def execute():
        engine=(walk.GraphTraversalEngine(g) if mode=="exact_instance" else comp.Legacy(g))
        def forged(node,**kwargs):
            if node!="a":
                assert node=="b"
                return []
            return comp.SealedRows(tuple(comp.OccurrenceRow((g.edges[t],"b"),t) for t in (1,0)))
        with patch.object(engine,"_candidate_edges",forged):
            return obs.call(engine,case)
    raw=[]
    with u.installed("P"),observe_begins(raw):
        baseline=execute()
    assert baseline==expected and raw==[(1,"b"),(0,"b")]
    corrected=[]
    with installed(),observe_begins(corrected):
        actual=execute()
    assert actual==expected and corrected==[(None,"b"),(None,"b")]
    emit(record_testsuite_property,"sealed_override_"+mode,{"U_T1_tokens":raw,
        "T2plus_tokens":corrected,"public_equal":True,"C":"unknown",
        "scope":"explicit forged exact sealed return; not hostile-runtime attestation"})


def test_legacy_iterator_not_eagerly_materialized(record_testsuite_property):
    def execute():
        engine=walk.GraphTraversalEngine(comp.graph())
        original=engine._candidate_edges
        yielded=[]
        def override(node,**kwargs):
            rows=original(node,**kwargs)
            assert type(rows) is list
            def values():
                for row in rows:
                    yielded.append(row[1])
                    yield row
            return values()
        with patch.object(engine,"_candidate_edges",override):
            result=engine.walk("a",max_depth=1,max_steps=1)
        return result,yielded
    with prior.historical_comparison():
        expected,old=execute()
    tokens=[]
    with installed(),observe_begins(tokens):
        result,new=execute()
    assert result==expected and old==new==["b","c"] and tokens==[(None,"b")]
    emit(record_testsuite_property,"iterator",{"historical_equal":True,
        "yielded":new,"tokens":tokens,"stop":result.stop_reason})


def test_existing_forward_observer_is_not_exempt(record_testsuite_property):
    case=spec.motif("M3")
    tokens=[]
    with installed() as (policy,reach),observe_begins(tokens):
        engine=walk.GraphTraversalEngine(spec.build_graph(case))
        cap=obs.Capture(engine,"reference","binding-observer")
        assert policy(engine)
        with cap.installed():
            assert not policy(engine)
            result=obs.call(engine,case)
        assert policy(engine)
        spec.check_prefix(case,result,spec.Observation(obs.positional_events(cap.calls[0]),(),()))
    assert len(tokens)==4 and all(t is None for t,_ in tokens)
    assert reach["GraphTraversalEngine._build_adjacency:legacy"]==1
    emit(record_testsuite_property,"observer_downgrade",{"tokens":tokens,
        "ordered_public_behavior":"qualified","C":"unknown","reach":reach,
        "instrumentation_exemption":False})


def test_static_binding_does_not_invoke_descriptor(record_testsuite_property):
    with installed() as (policy,reach):
        engine=walk.GraphTraversalEngine(comp.graph())
        invoked=[]
        class Sentinel:
            def __get__(self,*args):
                invoked.append(True)
                raise RuntimeError("descriptor sentinel")
        with patch.object(walk.GraphTraversalEngine,"_candidate_edges",Sentinel()):
            assert not policy(engine) and invoked==[]
        assert policy(engine)
    emit(record_testsuite_property,"descriptor",{"descriptor_invocations":invoked,
        "restored_trust":True,"scope":"classification only; actual provider lookup not suppressed"})


# Reapply existing independent admission and fault procedures. Those using
# old method-replacing Capture are deliberately LEGACY under T2+, not trusted
# correspondence evidence. No special recognition of __wrapped__/Mock.
CONTROLS=tuple(row for row in candidate.CONTROLS
               if row[0].startswith(("p8_","admission_","p5_one_shot_"))
               or (row[0].startswith("p5_") and row[0].endswith(("_duplicate","_missing"))))
assert len(CONTROLS)==23


@pytest.mark.parametrize("label,procedure,args",CONTROLS,ids=[r[0] for r in CONTROLS])
def test_prior_fault_and_native_admission(label,procedure,args,record_testsuite_property):
    receipts=[]
    with installed() as (policy,reach):
        procedure(*args,record_testsuite_property=lambda k,v:receipts.append((k,json.loads(v))))
    assert receipts
    emit(record_testsuite_property,"prior_"+label,{"procedure":procedure.__name__,
        "receipts":receipts,"reach":reach,
        "scope":"original independent fault/admission predicates; instrumented methods may downgrade"})


@pytest.mark.parametrize("row",candidate.selectors.CASES,ids=[
    r[0] if r[1] else "zero-depth" for r in candidate.selectors.CASES])
def test_reference_selector_inverse(row,record_testsuite_property):
    receipts=[]
    with installed() as (policy,reach),patch.object(kernel,"drive",wraps=kernel.drive) as driver:
        candidate.selectors.test_actual_reference_matches_inverse(*row,
            lambda k,v:receipts.append((k,json.loads(v))))
        assert driver.call_count==int(row[-1] is None)
    assert len(receipts)==1
    emit(record_testsuite_property,"selector_"+row[0]+"_"+str(row[1]),{
        "receipts":receipts,"driver_calls":driver.call_count,"reach":reach})


@pytest.mark.parametrize("mode",("adjacency","visited","selector_exception_identity"))
def test_competing_admission_fault(mode,record_testsuite_property):
    with installed() as (policy,reach),patch.object(kernel,"drive",wraps=kernel.drive) as driver:
        if mode=="selector_exception_identity":
            candidate.selectors.test_fresh_mutable_set_and_original_exception_identity()
        else:
            candidate.selectors.test_failed_prior_phase_never_prepares(mode)
        assert driver.call_count==0
    emit(record_testsuite_property,"admission_fault_"+mode,{"driver_calls":0,"reach":reach})


@pytest.mark.parametrize("row",candidate.DEPTHS,ids=[r[0] for r in candidate.DEPTHS])
def test_legacy_depth(row,record_testsuite_property):
    receipts=[]
    with installed() as (policy,reach):
        candidate.admission.test_direct_legacy_depth_domain(*row,
            record_testsuite_property=lambda k,v:receipts.append((k,json.loads(v))))
    assert len(receipts)==1
    emit(record_testsuite_property,"depth_"+row[0],{"receipts":receipts,"reach":reach})


@pytest.mark.parametrize("row",candidate.PRECEDENCE,ids=[r[0] for r in candidate.PRECEDENCE])
def test_competing_fault_precedence(row,record_testsuite_property):
    receipts=[]
    with installed() as (policy,reach),patch.object(kernel,"drive",wraps=kernel.drive) as driver:
        candidate.admission.test_reference_competing_fault_precedence(*row,
            record_testsuite_property=lambda k,v:receipts.append((k,json.loads(v))))
        assert driver.call_count==0
    assert len(receipts)==1
    emit(record_testsuite_property,"precedence_"+row[0],{
        "receipts":receipts,"driver_calls":0,"reach":reach})


@pytest.mark.parametrize("backend",BACKENDS)
def test_trusted_effect_failure_without_method_replacement(backend,record_testsuite_property):
    case=spec.motif("M4",B=1)
    marker=mut.BoundaryFault("trusted effect sentinel")
    reached=[]
    with installed() as (policy,reach):
        engine=engine_for(backend,spec.build_graph(case))
        before=obs.snapshot(engine)
        def fail(cls,edge):
            assert policy(engine)
            state,_=candidate.locate_state()
            assert state is not None and state.pending is not None
            assert engine.graph.edges[state.pending.token] is edge
            reached.append((state.pending.token,state.examined,len(state.steps),len(state.hits),
                            state.stop_reason,sorted(state.visited)))
            raise marker
        with patch.object(walk.EvidenceRecord,"from_edge",classmethod(fail)):
            with pytest.raises(mut.BoundaryFault) as failure:
                obs.call(engine,case)
        assert failure.value is marker and reached==[(0,1,0,0,None,["a"])]
        delta=obs.delta(before,obs.snapshot(engine))
        if delta is not None:
            assert delta["queries_failed"]==1 and delta["queries_succeeded"]==0
        restored=obs.call(engine,case)
        spec.check_math(case,restored)
        assert not any(k.endswith(":legacy") for k in reach)
    emit(record_testsuite_property,"trusted_effect_"+backend,{"reached":reached,
        "exception_identity":True,"delta":delta,"restored":True,"reach":reach})


@pytest.mark.parametrize("backend",NATIVE)
def test_trusted_native_retrieval_failure_without_method_replacement(backend,record_testsuite_property):
    case=spec.motif("M3")
    marker=mut.BoundaryFault("trusted native retrieval sentinel")
    reached=[]
    with installed() as (policy,reach):
        engine=engine_for(backend,spec.build_graph(case))
        before=obs.snapshot(engine)
        def fail(node,direction):
            assert policy(engine)
            reached.append((node,obs.enum_value(direction)))
            raise marker
        with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",fail),patch.object(
                kernel.State,"begin",autospec=True,side_effect=AssertionError("unexpected begin")) as begin:
            with pytest.raises(mut.BoundaryFault) as failure:
                obs.call(engine,case)
        assert failure.value is marker and reached==[("a","outgoing")] and begin.call_count==0
        delta=obs.delta(before,obs.snapshot(engine))
        assert delta["queries_failed"]==1 and delta["queries_succeeded"]==0
        assert delta["native_adjacency_lookups"]==1 and delta["native_edge_occurrences_read"]==0
        restored=obs.call(engine,case)
        spec.check_math(case,restored)
        assert not any(k.endswith(":legacy") for k in reach)
    emit(record_testsuite_property,"trusted_retrieval_"+backend,{"reached":reached,
        "exception_identity":True,"begin_calls":0,"delta":delta,"restored":True,"reach":reach})
