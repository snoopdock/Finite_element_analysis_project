"""F2k.6C.4 — explicit historical disposition and current production gaps.

Historical source-bound cases remain historical, not claimed current passes.
Current controls use real U code; no historical/candidate install overlay.
"""
from contextlib import contextmanager
from dataclasses import replace
import hashlib
import importlib
from unittest.mock import patch

import pytest

import test_f2k6c3_consumer_conformance as prior
import test_f2k6c1_current_conformance as first
import test_f2k6c2_mutation_conformance as second
import test_f2k6b2e_production_u as production
import test_f2k6b_occurrence_compatibility as char
import test_f2k6b2d2b_effective_binding as binding
import test_f2k5c_mutation_and_exclusion as exclusion
import test_f2i3a_selector_extraction as selector

ROOT,w,k,spec,obs = prior.ROOT,prior.w,prior.k,prior.spec,prior.obs
BASE = "4d3dfd43da8ee70ae4a4dbc9aab01786d94595ea"
REPORT = "1b3fa39c8f08d129f79d61bd06223fa0d14fe9558853e5c57354a2ee0a9851ce"
DISPOSITIONS = [
    [
        "tests/structural_organization/test_f2i3a_selector_extraction.py",
        "d6a42f4eec9ef76f3ac88bbe2d17b90566c168be",
        35,
        "G3.0.46",
        "freeze historical source inverse and comparative mutants; selector freshness re-executed; G3.0.58 selector/admission controls"
    ],
    [
        "tests/structural_organization/test_f2k5a_reference_qualification.py",
        "1f30eb1162f5c1106409d4d853f97d22d215c364",
        52,
        "G3.0.46",
        "freeze old runtime pins; G3.0.55 finite 38 procedures; manifest and 12 offline oracle controls re-executed"
    ],
    [
        "tests/structural_organization/test_f2k5b_occurrence_observation.py",
        "5b2bc5c4f373a48b759af2ea403957bed03ade32",
        66,
        "G3.0.46",
        "freeze historical source pins and alias-inconclusive old observer; G3.0.56 delivery, G3.0.58 consumer and native faults; re-execute four capture corruption and four actual-operation counterexamples"
    ],
    [
        "tests/structural_organization/test_f2k5c_mutation_and_exclusion.py",
        "863b41b08397dadd145119a8f45e5e07f4f091d1",
        21,
        "G3.0.46",
        "freeze old monolithic variants and late-projection exclusion; G3.0.57 eight mutations, G3.0.56 effects/retrieval, current final integrity/publication and tree-only controls"
    ],
    [
        "tests/structural_organization/test_f2k5d_comparative_feasibility.py",
        "7616499f5f794b1446602129ee5635e07dae18aa",
        260,
        "G3.0.46",
        "freeze historical architecture comparison; G3.0.55 production source/finite/installed, G3.0.56 delivery, G3.0.58 consumer/replay, current alias and legacy controls"
    ],
    [
        "tests/structural_organization/test_f2k5e_finite_candidate_qualification.py",
        "a4cb4d308f7f6b4b3d661f276b64ca550ca66594",
        76,
        "G3.0.46",
        "freeze two alternative candidate finite campaigns; G3.0.55 actual U finite evidence"
    ],
    [
        "tests/structural_organization/test_f2k6_production_traversal.py",
        "3cc226d392de855a8d73d4056eed3c2f23d64047",
        176,
        "G3.0.54",
        "freeze previous production cut and source pins; G3.0.55 actual U finite and wheel; G3.0.56–58 trusted native and consumers"
    ],
    [
        "tests/structural_organization/test_f2k6b_occurrence_compatibility.py",
        "e581250a731395a9bcce6a5598a66c5ef7a3da12",
        45,
        "G3.0.54",
        "freeze obsolete IndexedRows defect characterization; current ordinary list operation, step-cap, untagged return and alias controls"
    ],
    [
        "tests/structural_organization/test_f2k6b2_correction_candidates.py",
        "3711651607f9d63f70b96789c35001c25a01f8e5",
        170,
        "G3.0.54",
        "freeze S/P comparisons including rejected S and storage mutants; current ordinary list/native subclasses, alias swap and trusted production receipts"
    ],
    [
        "tests/structural_organization/test_f2k6b2d_p_finite_qualification.py",
        "c72387b31e105e0c473401f29edf13f6118ad7e8",
        66,
        "G3.0.54",
        "freeze P-specific compilation and observer calibration; G3.0.55 finite, G3.0.57 mutation, G3.0.58 consumers/replay"
    ],
    [
        "tests/structural_organization/test_f2k6b2d2a_unified_producer.py",
        "e4add8beddd1a6b3765839cc4d746edcc1ada3a4",
        126,
        "G3.0.54",
        "freeze T1 experiment and documented defect; G3.0.55 source, G3.0.56 actual admission, current effective-binding and forged-return controls"
    ],
    [
        "tests/structural_organization/test_f2k6b2d2b_effective_binding.py",
        "e940489e624ef9f8dd379418e8e6d62c7dd0883b",
        105,
        "G3.0.54",
        "freeze experimental installation and preproduction receipts; direct current binding overrides, late selector, iterator, descriptor, forged returns, G3.0.56–58 fault/selector controls"
    ],
    [
        "tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py",
        "8b22f6ac2e47f68a63fc7b0ef1b88c7fbf84eb6e",
        40,
        "G3.0.54",
        "freeze overlay wheel construction; G3.0.55 actual production wheel and finite receipts"
    ],
    [
        "tests/structural_organization/test_f2k6b2d2d_operational_qualification.py",
        "b830f8587d7d706057e996bee0e9a30b9b367bc7",
        25,
        "G3.0.54",
        "freeze overlay operational setup; G3.0.55 actual production operational receipts; OI resource and telemetry limitations remain"
    ]
]
BACKENDS = first.BACKENDS
NATIVE = first.NATIVE


def emit(record,label,value):
    record("f2k6c4_"+label,spec.wire({"baseline":BASE,
        "baseline_report_sha256":REPORT,"production_source_sha256":production.SOURCE,**value}))


def test_historical_disposition_inventory(record_testsuite_property):
    production.pin()
    # Current census source is a deliberate count refinement; exact inverse
    # to the measured predecessor is checked by the cumulative tree gate.
    from test_f2b6_cumulative_extraction_gate import F2K6C4_REFINEMENT_ORIGINALS
    assert F2K6C4_REFINEMENT_ORIGINALS["tests/structural_organization/test_f2k6c3_consumer_conformance.py"] == "247e405a5201fe24a1137e82dfb69eb60e9b93de"
    assert first.blob("tests/structural_organization/test_f2k6c3_consumer_conformance.py") == prior.git(ROOT,"rev-parse","HEAD:tests/structural_organization/test_f2k6c3_consumer_conformance.py").decode().strip()
    full = {row[0] for row in first.RESTORED+second.RESTORED}|{prior.WHOLE[0]}
    partial = {row[0] for row in prior.PARTIAL}
    frozen = {row[0] for row in DISPOSITIONS}
    original = (set(first.targets("G3.0.46"))|set(first.targets("G3.0.54")))-set(first.targets("G3.0.55"))
    assert len(full)==20 and len(partial)==8 and len(frozen)==14
    assert not (full&partial or full&frozen or partial&frozen)
    assert full|partial|frozen == original and frozen==set(prior.PENDING)
    assert sum(row[2] for row in DISPOSITIONS)==1263
    for path,sha,count,profile,reason in DISPOSITIONS:
        assert first.blob(path)==sha and count>0 and reason
        assert path in first.targets(profile)
    excluded = [(path,name) for path,_,_,names in prior.PARTIAL for name in names]
    assert len(excluded)==9
    assert first.targets("G3.0.59")==first.targets("G3.0.58")+[
        "tests/structural_organization/test_f2k6c4_historical_disposition.py"]
    emit(record_testsuite_property,"inventory",{"whole_current":sorted(full),
        "partial_current":sorted(partial),"frozen_module_dispositions":DISPOSITIONS,
        "frozen_partial_procedures":excluded,"historical_module_count":42,
        "frozen_module_historical_cases":1263,"historical_partial_frozen_cases":9,
        "historical_xml":{"G3.0.46":"f06c9761e10f13a010e4d40b688b52192970a54af0af9bf2400d00da6aabe728",
                          "G3.0.54":"94c7eb7e81091f2363f7959576e2872f0e2a9a07e9e4bcf2b762fb6503d9aee2"},
        "scope":"disposition is not equivalence of every historical case or broad regression"})


def test_current_selector_leaf():
    assert first.blob("graph_engine/contracts/selector_preparation.py")==selector.LEAF_BLOB
    selector.test_fresh_mutable_set_and_original_exception_identity()


def test_finite_manifest_current(record_testsuite_property):
    spec.test_declared_manifest_partition(record_testsuite_property)


@pytest.mark.parametrize("name",spec.CONTROLS)
def test_current_offline_ab_controls(name,record_testsuite_property):
    spec.test_independent_checker_controls(name,record_testsuite_property)


@pytest.mark.parametrize("mode",("cross_walk","missing_end","missing_batch","wrong_mapping"))
def test_current_offline_capture_controls(mode,record_testsuite_property):
    obs.test_p7_capture_disposition(mode,record_testsuite_property)


@pytest.mark.parametrize("backend",obs.NATIVE)
@pytest.mark.parametrize("mode",("bypass","ignored_perturbed"))
def test_current_actual_operation_counterexample(backend,mode,record_testsuite_property):
    obs.test_p7_actual_operation_counterexample(backend,mode,record_testsuite_property)


def test_current_native_tree_exclusion(record_testsuite_property):
    exclusion.test_alt_d_actual_networkx_tree_only_exclusion(record_testsuite_property)


@contextmanager
def observe_begins():
    tokens=[]
    original=k.State.begin
    def begin(state,token,neighbor):
        p=original(state,token,neighbor)
        if p is not None:
            tokens.append((p.token,p.neighbor))
        return p
    with patch.object(k.State,"begin",begin):
        yield tokens


@pytest.mark.parametrize("name,expected,disposition",char.OPERATIONS,ids=char.IDS)
def test_current_legacy_container_operations(name,expected,disposition,record_testsuite_property):
    result,effects,tokens,error=char.exercise(name)
    neighbors=["bcd"[i] for i in expected]
    assert error is None and result is not None
    assert effects==neighbors and result.examined_edges==len(neighbors)
    assert [s.traversed_to for s in result.steps]==neighbors
    assert tokens==[(None,n) for n in neighbors]
    emit(record_testsuite_property,"legacy_"+name,{"historical_defect":disposition,
        "effects":effects,"tokens":tokens,"examined":result.examined_edges})


@pytest.mark.parametrize("cap",(2,3))
def test_current_legacy_step_refusal(cap,record_testsuite_property):
    result,effects,tokens,error=char.exercise("append",cap=cap)
    assert error is None and result is not None and result.truncated
    assert result.stop_reason=="max_traversal_steps" and result.examined_edges==cap
    assert effects==list("bcd")[:cap] and tokens==[(None,n) for n in effects]
    emit(record_testsuite_property,"legacy_cap_"+str(cap),{"effects":effects,"tokens":tokens})


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("mode",("instance","class"))
def test_current_effective_binding_override(backend,mode,record_testsuite_property):
    with observe_begins() as tokens:
        result,delta,rows=binding.extension_run(backend,mode)
    assert rows==["list"] and tokens==[(None,n) for n in "bcdb"]
    assert result.examined_edges==4 and result.visited_nodes==("b","c","d")
    if delta is not None:
        assert delta["queries_attempted"]==delta["queries_succeeded"]==1
        assert delta["native_adjacency_lookups"]==1 and delta["native_edge_occurrences_read"]==3
        assert delta["queries_failed"]==delta["parity_verified_queries"]==0
    assert w._binding_policy(binding.engine_for(backend,binding.comp.graph()))
    emit(record_testsuite_property,"binding_"+backend+"_"+mode,{"tokens":tokens,"rows":rows,"delta":delta})


@pytest.mark.parametrize("backend",NATIVE)
def test_current_native_subclass(backend,record_testsuite_property):
    base=obs.nx.NetworkXGraphTraversalEngine if backend=="networkx" else obs.ad.NativeAdapterGraphTraversalEngine
    class Extended(base):
        def _candidate_edges(self,node,**kwargs):
            rows=super()._candidate_edges(node,**kwargs)
            assert type(rows) is list
            if node=="a":
                rows.append(rows[0])
            return rows
    graph=binding.comp.graph()
    engine=Extended(graph,verify_parity=False) if backend=="networkx" else Extended(graph,backend,verify_parity=False)
    assert not w._binding_policy(engine)
    before=first.snapshot(engine)
    with observe_begins() as tokens:
        result=engine.walk("a",max_depth=1)
    delta=first.delta(before,first.snapshot(engine))
    assert tokens==[(None,n) for n in "bcdb"] and result.examined_edges==4
    assert result.visited_nodes==("b","c","d")
    assert delta["native_adjacency_lookups"]==1 and delta["native_edge_occurrences_read"]==3
    assert delta["queries_succeeded"]==1 and delta["parity_verified_queries"]==0
    emit(record_testsuite_property,"subclass_"+backend,{"tokens":tokens,"delta":delta})


@pytest.mark.parametrize("mode",("exact_instance","unknown_subclass"))
def test_current_forged_return(mode,record_testsuite_property):
    case,graph=obs.alias_graph()
    expected=obs.call(w.GraphTraversalEngine(graph),case)
    engine=w.GraphTraversalEngine(graph) if mode=="exact_instance" else binding.comp.Legacy(graph)
    def forged(node,**kwargs):
        return k.SealedRows(tuple(k.OccurrenceRow((graph.edges[t],"b"),t) for t in (1,0))) if node=="a" else []
    with patch.object(engine,"_candidate_edges",forged),observe_begins() as tokens:
        assert not w._binding_policy(engine)
        result=obs.call(engine,case)
    assert result==expected and tokens==[(None,"b"),(None,"b")]
    emit(record_testsuite_property,"forged_"+mode,{"tokens":tokens,"public_equal":True})


def test_current_late_selector_override(record_testsuite_property):
    engine=w.GraphTraversalEngine(binding.comp.graph())
    actual=engine._candidate_edges
    seen=[]
    def changed(node,**kwargs):
        seen.append(type(kwargs["outgoing"]["a"]).__name__)
        rows=actual(node,**kwargs)
        assert type(rows) is list
        rows.append(rows[0])
        return rows
    def values():
        engine._candidate_edges=changed
        yield "R"
    try:
        with observe_begins() as tokens:
            result=engine.walk("a",relation_types=values(),max_depth=1)
    finally:
        del engine._candidate_edges
    assert seen==["SealedRows"] and tokens==[(None,n) for n in "bcdb"]
    assert result.examined_edges==4 and w._binding_policy(engine)
    emit(record_testsuite_property,"late_selector",{"adjacency":seen,"tokens":tokens})


def test_current_legacy_iterator(record_testsuite_property):
    engine=w.GraphTraversalEngine(binding.comp.graph())
    actual=engine._candidate_edges
    yielded=[]
    def changed(node,**kwargs):
        rows=actual(node,**kwargs)
        assert type(rows) is list
        def values():
            for row in rows:
                yielded.append(row[1])
                yield row
        return values()
    with patch.object(engine,"_candidate_edges",changed),observe_begins() as tokens:
        result=engine.walk("a",max_depth=1,max_steps=1)
    assert yielded==["b","c"] and tokens==[(None,"b")]
    assert result.stop_reason=="max_traversal_steps" and result.examined_edges==1
    emit(record_testsuite_property,"legacy_iterator",{"yielded":yielded,"tokens":tokens})


def test_current_static_descriptor(record_testsuite_property):
    engine=w.GraphTraversalEngine(binding.comp.graph())
    invoked=[]
    class Sentinel:
        def __get__(self,*args):
            invoked.append(True)
            raise RuntimeError("descriptor sentinel")
    with patch.object(w.GraphTraversalEngine,"_candidate_edges",Sentinel()):
        assert not w._binding_policy(engine) and invoked==[]
    assert w._binding_policy(engine)
    emit(record_testsuite_property,"descriptor",{"invocations":invoked,"restored":True})


def test_current_adjacency_override(record_testsuite_property):
    engine=w.GraphTraversalEngine(binding.comp.graph())
    actual=engine._build_adjacency
    def changed():
        out,inc=actual()
        assert type(out["a"]) is list
        out["a"].append(out["a"][0])
        return out,inc
    with patch.object(engine,"_build_adjacency",changed),observe_begins() as tokens:
        result=engine.walk("a",max_depth=1)
    assert tokens==[(None,n) for n in "bbcd"] and result.examined_edges==4
    assert w._binding_policy(engine)
    emit(record_testsuite_property,"adjacency_override",{"tokens":tokens})


@pytest.mark.parametrize("kind",("list","tuple","slice","copy","iterator"))
def test_current_untagged_provider(kind,record_testsuite_property):
    builder=k.PairBuilder()
    for i in range(3):
        builder.append_indexed((i,str(i)),i)
    sealed=builder.finish()
    values={"list":lambda:list(sealed),"tuple":lambda:tuple(sealed),
        "slice":lambda:sealed[:],"copy":lambda:list(sealed).copy(),
        "iterator":lambda:iter(sealed)}[kind]()
    effects=[]
    def effect(pending,edge):
        effects.append((pending.token,edge))
        return edge
    result=k.drive("r",1,None,None,lambda _:values,effect)
    assert effects==[(None,i) for i in range(3)] and result.examined==3
    assert [h.node for h in result.hits]==["0","1","2"]
    emit(record_testsuite_property,"untagged_"+kind,{"effects":effects})


def test_current_reference_final_fingerprint_fault(record_testsuite_property):
    case=spec.motif("M3")
    engine=first.engine_for("reference",case)
    baseline=obs.call(engine,case)
    marker=RuntimeError("final fingerprint")
    reached=[]
    def fail(graph):
        assert graph is engine.graph
        reached.append(True)
        raise marker
    with patch.object(w,"graph_fingerprint",fail),prior.observe_drives() as calls:
        with pytest.raises(RuntimeError) as caught:
            obs.call(engine,case)
    assert caught.value is marker and reached==[True] and len(calls)==1
    assert calls[0]["state"].examined==baseline.examined_edges==4
    assert len(calls[0]["state"].hits)==2 and obs.call(engine,case)==baseline
    emit(record_testsuite_property,"final_fingerprint",{"drive":prior.describe(calls[0]),"exception_identity":True})


@pytest.mark.parametrize("backend",NATIVE)
def test_current_native_final_integrity(backend,record_testsuite_property):
    case=spec.motif("M3")
    graph=spec.build_graph(case)
    engine=(obs.nx.NetworkXGraphTraversalEngine(graph) if backend=="networkx"
            else obs.ad.NativeAdapterGraphTraversalEngine(graph,backend))
    baseline=obs.call(engine,case)
    actual=engine._assert_source_unchanged
    final=("canonical_graph_changed_after_networkx_query" if backend=="networkx"
           else "canonical_graph_changed_after_native_query")
    reached=[]
    def changed(boundary):
        if boundary==final:
            reached.append(boundary)
            graph.edges[0].attributes["variant"]=99
        return actual(boundary)
    before=first.snapshot(engine)
    try:
        with patch.object(engine,"_assert_source_unchanged",changed),prior.observe_drives() as calls:
            with pytest.raises(obs.projection_error(backend),match="^"+final+"$"):
                obs.call(engine,case)
        delta=first.delta(before,first.snapshot(engine))
        assert reached==[final] and len(calls)==2
        assert all(r["state"].examined==baseline.examined_edges for r in calls)
        assert delta["queries_attempted"]==delta["queries_failed"]==delta["parity_verified_queries"]==1
        assert delta["queries_succeeded"]==0
    finally:
        graph.edges[0].attributes["variant"]=0
    assert obs.call(engine,case)==baseline and w._binding_policy(engine)
    emit(record_testsuite_property,"integrity_"+backend,{"reached":reached,"delta":delta,
        "drives":[prior.describe(r) for r in calls],"recovered":True})


def test_current_publication_collision(record_testsuite_property):
    case=spec.Case("P8","publish",("a","b"),(("a","b","IMPORTS",0),),"a")
    graph=spec.build_graph(case)
    query=obs.queries.GraphQuery("f2k6c4-publish",obs.queries.QueryType.STRUCTURAL,("a",),{})
    service=obs.service_module.SemanticGraphAnalysisService(graph)
    result=service.analyze(query)
    conflict=replace(result,metadata={**result.metadata,"f2k6c4_conflict":True})
    target=obs.service_module.SemanticGraphAnalysisService(graph)
    target.memory.record(conflict)
    actual=target.memory.record
    reached=[]
    def attempt(candidate):
        reached.append(candidate)
        return actual(candidate)
    with patch.object(target.memory,"record",attempt),prior.observe_drives() as calls:
        with pytest.raises(ValueError,match=r"^Analysis identity collision with different content:"):
            target.analyze(query)
    assert len(calls)==1 and calls[0]["state"] is not None
    assert len(reached)==1 and reached[0].to_dict()==result.to_dict()
    assert target.memory.get(conflict.analysis_id)==conflict and len(target.memory)==1
    emit(record_testsuite_property,"publication_collision",{"drive":prior.describe(calls[0]),"prior_preserved":True})


def test_current_alias_swap_discriminator(record_testsuite_property):
    case,graph=obs.alias_graph()
    engine=w.GraphTraversalEngine(graph)
    with observe_begins() as positive:
        baseline=obs.call(engine,case)
    assert positive==[(0,"b"),(1,"b")]
    actual=k.token_at
    reached=[]
    def swapped(rows,index):
        value=actual(rows,index)
        if type(rows) is k.SealedRows and len(rows)==2:
            reached.append(value)
            return actual(rows,1-index)
        return value
    with patch.object(k,"token_at",swapped),observe_begins() as negative:
        mutated=obs.call(engine,case)
    assert reached==[0,1] and negative==[(1,"b"),(0,"b")]
    assert mutated==baseline and w._binding_policy(engine)
    assert negative!=positive
    with observe_begins() as restored:
        assert obs.call(engine,case)==baseline
    assert restored==positive
    emit(record_testsuite_property,"alias_swap",{"positive":positive,"negative":negative,
        "public_equal":True,"position_discriminator":"reject","restored":True})
