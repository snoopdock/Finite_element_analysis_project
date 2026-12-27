"""F2k.6C.1: staged migration and actual U conformance.

Old source pins are not rewritten to pretend prior algorithms still run.
Seven whole modules are restored unchanged; the rest are explicitly held.
Observe adapter delivery, admitted occurrences and actual pending effects
without replacing any guarded producer or walk method.
"""
from collections.abc import Iterator
from contextlib import ExitStack
from dataclasses import replace
import hashlib
from pathlib import Path
from unittest.mock import patch

import pytest
import yaml

import test_f2k5a_reference_qualification as spec
import test_f2k5b_occurrence_observation as obs
import test_f2k6b2e_production_u as production

ROOT, w, k = production.ROOT, production.w, production.k
BASE = "587584a39b9acfeefc3db38cd6e2a264aaf3e626"
REPORT = "06511604dbe6aaeb1206e5c3583b9b2fdf66e504abda329005b4700d9091af7b"
RESTORED = [
    [
        "tests/structural_organization/test_f2b1_specification_conformance.py",
        "62fdffe8124fc36bf64ff33011332795116d4fd3",
        24
    ],
    [
        "tests/structural_organization/test_f2a_query_contract_census.py",
        "2d01635e6c390e23ba85ec676158014306f80c3c",
        3
    ],
    [
        "tests/structural_organization/test_f2b4_query_characterization.py",
        "0d7dd2f2b8cc18cf478161ce62f962ee7744a577",
        110
    ],
    [
        "tests/structural_organization/test_f2b5_computational_characterization.py",
        "768a538c98633241ec763950e46f40a94907b7cc",
        104
    ],
    [
        "tests/structural_organization/test_f2d4_qualification.py",
        "283bff1f3eb51c5db3ee1ac598592494caab40cd",
        60
    ],
    [
        "tests/structural_organization/test_f2d5_membership.py",
        "cc986f749ed9f827d365a68cc930c285a7a2111c",
        10
    ],
    [
        "tests/structural_organization/test_f2e3_identity_qualification.py",
        "3e90d1be54220d9136fc3b852bd8261a111ebe9e",
        61
    ]
]
PENDING = [
    "tests/structural_organization/test_f2d1_query_boundary.py",
    "tests/structural_organization/test_f2e1_identity_boundary.py",
    "tests/structural_organization/test_f2e2_identity_contract.py",
    "tests/structural_organization/test_f2e4_edge_projection.py",
    "tests/structural_organization/test_f2f1_witness_boundary.py",
    "tests/structural_organization/test_f2f2_witness_contract.py",
    "tests/structural_organization/test_f2f3_witness_qualification.py",
    "tests/structural_organization/test_f2f4_extraction_boundary.py",
    "tests/structural_organization/test_f2g1_analyzer_binding.py",
    "tests/structural_organization/test_f2g2_binding_contract.py",
    "tests/structural_organization/test_f2g3_detached_binding.py",
    "tests/structural_organization/test_f2g3_r2_verification_boundary.py",
    "tests/structural_organization/test_f2g3_r3_evidence_bundle.py",
    "tests/structural_organization/test_f2g3_r4_independent_qualification.py",
    "tests/structural_organization/test_f2g4_integration_boundary.py",
    "tests/structural_organization/test_f2h1_public_operation_boundary.py",
    "tests/structural_organization/test_f2h2_operation_contract.py",
    "tests/structural_organization/test_f2h3_operation_bridge.py",
    "tests/structural_organization/test_f2i1_shared_walk_admission.py",
    "tests/structural_organization/test_f2i2_selector_preparation_contract.py",
    "tests/structural_organization/test_f2i3a_selector_extraction.py",
    "tests/structural_organization/test_f2k1_traversal_boundary.py",
    "tests/structural_organization/test_f2k5a_reference_qualification.py",
    "tests/structural_organization/test_f2k5b_occurrence_observation.py",
    "tests/structural_organization/test_f2k5c_mutation_and_exclusion.py",
    "tests/structural_organization/test_f2k5d_comparative_feasibility.py",
    "tests/structural_organization/test_f2k5e_finite_candidate_qualification.py",
    "tests/structural_organization/test_f2k6_production_traversal.py",
    "tests/structural_organization/test_f2k6b_occurrence_compatibility.py",
    "tests/structural_organization/test_f2k6b2_correction_candidates.py",
    "tests/structural_organization/test_f2k6b2d_p_finite_qualification.py",
    "tests/structural_organization/test_f2k6b2d2a_unified_producer.py",
    "tests/structural_organization/test_f2k6b2d2b_effective_binding.py",
    "tests/structural_organization/test_f2k6b2d2c_materialized_candidate.py",
    "tests/structural_organization/test_f2k6b2d2d_operational_qualification.py"
]
BACKENDS = ("reference","networkx","scipy","igraph")
NATIVE = BACKENDS[1:]


def verify_retention_migration(path, historical):
    """Check both current source and the pinned pre-isolation consumer."""
    import test_f2b6_cumulative_extraction_gate as ledger
    assert blob(path) == ledger.p10_2h1_manifest()["after"].get(path, historical)
    assert ledger.blob_id(ledger.p10_2h1_prior(path)) == historical


def blob(path):
    raw = (ROOT/path).read_bytes()
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def emit(record,label,value):
    record("f2k6c1_"+label,spec.wire({"baseline":BASE,
        "baseline_report_sha256":REPORT,"production_source_sha256":production.SOURCE,**value}))


def targets(profile):
    return yaml.safe_load((ROOT/"validation/profiles"/(profile+".yaml")).read_bytes())["target_tests"]


def test_migration_inventory_and_source_pins(record_testsuite_property):
    production.pin()
    prior = targets("G3.0.55")
    previous = set(targets("G3.0.46")) | set(targets("G3.0.54"))
    restored = [row[0] for row in RESTORED]
    assert len(previous-set(prior)) == 42
    assert len(PENDING) == len(set(PENDING)) == 35
    assert len(restored) == len(set(restored)) == 7
    assert set(restored).isdisjoint(PENDING)
    assert set(restored)|set(PENDING) == previous-set(prior)
    assert sum(row[2] for row in RESTORED) == 372
    assert targets("G3.0.56") == prior+restored+[
        "tests/structural_organization/test_f2k6c1_current_conformance.py"]
    for path,sha,count in RESTORED:
        verify_retention_migration(path, sha)
        assert count > 0
    assert all((ROOT/path).is_file() for path in PENDING)
    # Pin reused independent procedures, not the obsolete runtime pins in
    # their historical test entry points.
    assert blob("tests/structural_organization/test_f2k5a_reference_qualification.py") == "1f30eb1162f5c1106409d4d853f97d22d215c364"
    emit(record_testsuite_property,"migration",{"previously_measured_modules":RESTORED,
        "previously_measured_tests":372,"pending_modules":PENDING,
        "historical_xml_sha256":"f06c9761e10f13a010e4d40b688b52192970a54af0af9bf2400d00da6aabe728",
        "historical_archive_sha256":"e1a6c49bccfa89130140a75f8ef13da8cd1a4b855529b91ba8ce50f7c2497deb",
        "current_outcome":"requires independent complete JUnit reconciliation"})


def engine_for(backend,case,parity=False):
    graph = spec.build_graph(case)
    if backend == "reference":
        return w.GraphTraversalEngine(graph)
    if backend == "networkx":
        return obs.nx.NetworkXGraphTraversalEngine(graph,verify_parity=parity)
    return obs.ad.NativeAdapterGraphTraversalEngine(graph,backend,verify_parity=parity)


def snapshot(engine):
    return engine.native_execution_counter_snapshot()


def delta(before,after):
    return None if before is None else {key:after[key]-value for key,value in before.items()}


def observe_delivery(records, completed):
    """Observe the actual delivery without draining a one-shot iterator.

    NetworkX returns an iterator over an already materialized list. The
    consumer still pulls each original record, once and in the original order.
    Publish a completed batch only on exhaustion. Tuple returns keep identity.
    """
    if isinstance(records, Iterator):
        def forward():
            seen = []
            for record in records:
                seen.append(record)
                yield record
            completed(seen)
        return forward()
    completed(records)
    return records


def test_observer_iterator_single_pass_and_identity(record_testsuite_property):
    items = [object(), object(), object()]
    pulled, completed = [], []
    def source():
        for i, item in enumerate(items):
            pulled.append(i)
            yield item
    original = source()
    delivery = observe_delivery(original, lambda rows: completed.append(tuple(rows)))
    assert isinstance(delivery, Iterator)
    assert pulled == completed == []
    received = list(delivery)
    assert pulled == [0,1,2] and len(completed) == 1
    assert len(received) == len(items) == len(completed[0])
    assert all(a is b is c for a,b,c in zip(items,received,completed[0]))
    assert list(delivery) == [] and list(original) == []
    assert len(completed) == 1
    emit(record_testsuite_property,"observer_iterator",{
        "pulls":pulled,"completed_batches":len(completed),"same_objects":True})


def test_observer_tuple_identity(record_testsuite_property):
    original = (object(),object())
    completed = []
    delivery = observe_delivery(original,completed.append)
    assert delivery is original and len(completed) == 1 and completed[0] is original
    emit(record_testsuite_property,"observer_tuple",{"same_batch":True,"completed_batches":1})


def test_observer_partial_delivery_not_completed(record_testsuite_property):
    items = (object(),object())
    pulled,completed = [],[]
    def source():
        for i,item in enumerate(items):
            pulled.append(i)
            yield item
    original = source()
    delivery = observe_delivery(original,completed.append)
    assert next(delivery) is items[0] and pulled == [0] and not completed
    delivery.close()
    assert pulled == [0] and not completed
    original.close()
    emit(record_testsuite_property,"observer_partial",{"pulls":pulled,"completed_batches":0})


def test_observer_iterator_fault_identity(record_testsuite_property):
    marker = RuntimeError("native delivery sentinel")
    item = object()
    completed = []
    def source():
        yield item
        raise marker
    delivery = observe_delivery(source(),completed.append)
    assert next(delivery) is item and not completed
    with pytest.raises(RuntimeError) as caught:
        next(delivery)
    assert caught.value is marker and not completed
    emit(record_testsuite_property,"observer_fault",{"exception_identity":True,"completed_batches":0})


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("label,case",obs.CASES,ids=[label for label,_ in obs.CASES])
def test_actual_trusted_delivery_and_effect(backend,label,case,record_testsuite_property):
    production.pin()
    engine = engine_for(backend,case)
    # Baseline on the same receiver, without observers.
    before = snapshot(engine)
    expected = obs.call(engine,case)
    baseline_delta = delta(before,snapshot(engine))
    before = snapshot(engine)
    events,batches,pending = [],[],[]
    original_admit,original_begin = w._binding_admit,k.State.begin
    original_effect = w.EvidenceRecord.from_edge
    assert w._binding_policy(engine)

    def admit(receiver,node,rows):
        assert receiver is engine and w._binding_policy(receiver)
        result = original_admit(receiver,node,rows)
        assert result is rows and type(rows) is k.SealedRows
        tokens = tuple((k.token_at(rows,i),n) for i,(e,n) in enumerate(rows))
        assert tokens == tuple(spec.incidences(case,node))
        assert all(engine.graph.edges[t] is e for (t,_),(e,_) in zip(tokens,rows))
        events.append(("candidates",node,tokens))
        return result

    def begin(state,token,neighbor):
        p = original_begin(state,token,neighbor)
        if p is not None:
            pending.append((state,p))
        return p

    def effect(cls,edge):
        assert len(pending) == 1
        state,p = pending.pop()
        assert state.pending is p and p.token is not None
        assert engine.graph.edges[p.token] is edge
        value = original_effect(edge)
        events.append(("effect",p.token,value.evidence_id))
        return value

    with ExitStack() as stack:
        stack.enter_context(patch.object(w,"_binding_admit",admit))
        stack.enter_context(patch.object(k.State,"begin",begin))
        stack.enter_context(patch.object(w.EvidenceRecord,"from_edge",classmethod(effect)))
        if backend in NATIVE:
            local = engine.adapter.iter_adjacent_edge_occurrences
            def deliver(node,direction):
                assert w._binding_policy(engine)
                records = local(node,direction)
                assert obs.enum_value(direction) == case.direction
                def completed(delivered):
                    tokens = []
                    for record in delivered:
                        t = record.occurrence_id
                        assert type(t) is int and 0 <= t < len(case.edges)
                        u,v,r,p = case.edges[t]
                        assert (record.source_id,record.target_id,record.relation_type,
                                record.attributes,record.metadata) == (u,v,r,{"variant":p},{})
                        if backend == "networkx":
                            assert record.backend_edge_ref == (u,v,sum(
                                e[:2] == (u,v) for e in case.edges[:t]))
                        elif backend == "scipy":
                            assert record.backend_edge_ref == ("scipy",case.vertices.index(u),
                                case.vertices.index(v),t)
                        else:
                            assert record.backend_edge_ref == ("igraph",t,t)
                        tokens.append(t)
                    independent = tuple(t for t,_ in spec.incidences(replace(case,selector=None),node))
                    assert tuple(tokens) == (independent if backend == "networkx" else tuple(sorted(independent)))
                    batches.append((node,tuple(tokens)))
                return observe_delivery(records,completed)
            stack.enter_context(patch.object(engine.adapter,"iter_adjacent_edge_occurrences",deliver))
        result = obs.call(engine,case)
    assert not pending and w._binding_policy(engine)
    actual_delta = delta(before,snapshot(engine))
    assert result == expected and actual_delta == baseline_delta
    classification = spec.check_math(case,result)
    spec.check_prefix(case,result,spec.Observation(tuple(events),(),()))
    assert sum(event[0] == "effect" for event in events) == result.examined_edges
    if backend in NATIVE:
        assert [node for node,_ in batches] == [e[1] for e in events if e[0] == "candidates"]
        assert actual_delta["native_adjacency_lookups"] == len(batches)
        assert actual_delta["native_edge_occurrences_read"] == sum(len(ids) for _,ids in batches)
        assert actual_delta["queries_attempted"] == actual_delta["queries_succeeded"] == 1
        assert actual_delta["queries_failed"] == actual_delta["parity_failures"] == actual_delta["parity_verified_queries"] == 0
        # Separate parity query, not counted as native delivery evidence.
        parity = engine_for(backend,case,parity=True)
        assert obs.call(parity,case) == result
        assert snapshot(parity)["parity_verified_queries"] == 1
    else:
        assert not batches and actual_delta is None
    emit(record_testsuite_property,"delivery_"+backend+"_"+label,{"actual_events":events,
        "adapter_deliveries":batches,"delta":actual_delta,"math":classification,
        "noninterference":True,"parity_separate":backend in NATIVE,
        "scope":"adapter delivered records and pending effects, not low-level native instructions"})


class BoundaryFault(RuntimeError):
    pass


@pytest.mark.parametrize("backend",BACKENDS)
def test_trusted_effect_before_visited_refusal(backend,record_testsuite_property):
    case = spec.motif("M4",B=1)
    engine = engine_for(backend,case)
    before = snapshot(engine)
    marker = BoundaryFault("effect before visited cap")
    reached,pending = [],[]
    original = k.State.begin
    def begin(state,token,neighbor):
        p = original(state,token,neighbor)
        if p is not None:
            pending.append((state,p))
        return p
    def fail(cls,edge):
        assert w._binding_policy(engine) and len(pending) == 1
        state,p = pending.pop()
        assert state.pending is p and engine.graph.edges[p.token] is edge
        reached.append((p.token,state.examined,len(state.steps),len(state.hits),
                        state.stop_reason,sorted(state.visited)))
        raise marker
    with patch.object(k.State,"begin",begin),patch.object(
            w.EvidenceRecord,"from_edge",classmethod(fail)):
        with pytest.raises(BoundaryFault) as caught:
            obs.call(engine,case)
    assert caught.value is marker and reached == [(0,1,0,0,None,["a"])]
    counts = delta(before,snapshot(engine))
    if counts is not None:
        assert counts["queries_attempted"] == counts["queries_failed"] == 1
        assert counts["queries_succeeded"] == 0
    recovered = obs.call(engine,case)
    assert recovered.examined_edges == 1 and recovered.stop_reason == "max_visited_nodes"
    spec.check_math(case,recovered)
    assert w._binding_policy(engine)
    emit(record_testsuite_property,"effect_fault_"+backend,{"reached":reached,
        "exception_identity":True,"delta":counts,"restored":True})


@pytest.mark.parametrize("backend",NATIVE)
def test_trusted_native_retrieval_before_begin(backend,record_testsuite_property):
    case = spec.motif("M3")
    engine = engine_for(backend,case)
    before = snapshot(engine)
    marker = BoundaryFault("retrieval before examination")
    reached = []
    def fail(node,direction):
        assert w._binding_policy(engine)
        reached.append((node,obs.enum_value(direction)))
        raise marker
    with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",fail),patch.object(
            k.State,"begin",autospec=True,side_effect=AssertionError("unexpected begin")) as begin:
        with pytest.raises(BoundaryFault) as caught:
            obs.call(engine,case)
    assert caught.value is marker and reached == [("a","outgoing")] and begin.call_count == 0
    counts = delta(before,snapshot(engine))
    assert counts["queries_attempted"] == counts["queries_failed"] == 1
    assert counts["queries_succeeded"] == 0
    assert counts["native_adjacency_lookups"] == 1 and counts["native_edge_occurrences_read"] == 0
    recovered = obs.call(engine,case)
    assert recovered.examined_edges == 4
    spec.check_math(case,recovered)
    assert w._binding_policy(engine)
    emit(record_testsuite_property,"retrieval_fault_"+backend,{"reached":reached,
        "exception_identity":True,"begin_calls":0,"delta":counts,"restored":True})
