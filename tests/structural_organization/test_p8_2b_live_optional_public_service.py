"""P8.2b: dedicated, live igraph/graph-tool public-service campaign.

No fake library, availability override, simulated worker, native fallback,
or performance ranking. Running without the dedicated campaign is skipped;
the dispatcher rejects every skipped or missing case.
"""
from contextlib import contextmanager
from copy import deepcopy
import gc
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch
import weakref

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from audit_engine.semantic_audit.graph.backend import adapter_traversal as native
from audit_engine.semantic_audit.graph.backend.backend_factory import BackendFactory
from audit_engine.semantic_audit.graph.backend.igraph_adapter import IGraphAdapter
from audit_engine.semantic_audit.graph.backend.graph_tool_adapter import GraphToolAdapter
from graph_engine.algorithms import bounded_traversal as kernel

ROOT = Path(__file__).resolve().parents[2]
BACKEND = os.environ.get("AE46_P8_2B_BACKEND")
pytestmark = pytest.mark.skipif(BACKEND not in ("igraph", "graph-tool"),
                                reason="dedicated P8.2b live native campaign")
BRIDGE = "docs/audit-engine/AE-46-S1.21-P8.2a-Current-Source-Bridge-and-Qualification-51921929705.json"
BRIDGE_BLOB = "a24ccef6a20b0f877fff0903bdf3f37faa23b62a"
ACCEPTED = "275567861176c347b069b1c7b83f0428664acfe1"
NODES = ("A", "B", "C", "D")
EDGES = (
    ("A", "B", "IMPORTS"), ("A", "B", "DEPENDS_ON"), ("B", "C", "IMPORTS"),
    ("C", "B", "IMPORTS"), ("B", "A", "IMPORTS"),
)
CASES = (
    ("structural", QueryType.STRUCTURAL, "A", {"direction": "outgoing"}, ("B",), "completed"),
    ("dependency", QueryType.DEPENDENCY, "A", {"direction": "outgoing", "max_depth": 3}, ("B", "C"), "completed"),
    ("path", QueryType.PATH, "A", {"direction": "outgoing", "target_entity": "C"}, ("C",), "completed"),
    ("impact", QueryType.IMPACT, "A", {"max_depth": 3}, ("B", "C"), "completed"),
    ("incoming", QueryType.STRUCTURAL, "A", {"direction": "incoming"}, ("B",), "completed"),
    ("both", QueryType.STRUCTURAL, "B", {"direction": "both"}, ("A", "C"), "completed"),
    ("isolated", QueryType.STRUCTURAL, "D", {"direction": "both"}, (), "no_match"),
    ("relation", QueryType.DEPENDENCY, "A", {"relation_types": ["DEPENDS_ON"], "max_depth": 3}, ("B",), "completed"),
    ("depth", QueryType.DEPENDENCY, "A", {"max_depth": 1}, ("B",), "completed"),
    ("step_bound", QueryType.DEPENDENCY, "A", {"max_depth": 3, "max_traversal_steps": 1}, ("B",), "incomplete"),
    ("unreachable", QueryType.PATH, "A", {"target_entity": "D"}, (), "no_match"),
)


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=60).strip()


def pin():
    raw = (ROOT / BRIDGE).read_bytes()
    assert blob(raw) == BRIDGE_BLOB
    bridge = json.loads(raw)
    assert git("rev-parse", "HEAD") == os.environ["AE46_SOURCE_SHA"]
    assert bridge["workload"]["nodes"] == list(NODES)
    assert bridge["workload"]["edges"] == [list(e) for e in EDGES]
    assert bridge["workload"]["public_queries"] == [
        {"query": kind.name, "source": [source], "parameters": params, "expected": list(expected)}
        for _, kind, source, params, expected, _ in CASES[:4]
    ]
    # Bind the three corrected modules to reviewed successor blobs.
    revised = {'audit_engine/semantic_audit/graph/analysis/memory.py': '01099ae0037f54e2b792dc7f84efc4dd25f21ba4', 'audit_engine/semantic_audit/graph/analysis/intent_capture.py': '4c34204f9cd9548589a2856df521fc803f0478a7', 'audit_engine/semantic_audit/graph/analysis/results.py': 'b7b06528480550dd56bd93b77c008876347fed21', 'audit_engine/semantic_audit/graph/analysis/observations.py': '3a5a3628fa0515ae59335a22f9549e07164e6d7c'}
    revised.update({'audit_engine/semantic_audit/graph/backend/adapter_traversal.py': 'cfeddb02eb7af30256ad231b242d7ff8ec999716', 'audit_engine/semantic_audit/graph/backend/networkx_traversal.py': '8cc928a2f6d3eec235c41beb5e2305dbea5027da', 'audit_engine/semantic_audit/graph/backend/optional_backend_support.py': '7c45d22632375c9ec1eb872eb943177a63165a80'})
    # P10.7a verified successors for P10.2k, P10.3a and P10.4a.
    revised.update({
        'tests/structural_organization/test_oi10_r4c3p6f4c_native_integrity.py': '694f6fb69322d3682a8e10aa6625383492547987',
        'audit_engine/semantic_audit/evolution/reconciliation.py': '5711411518bc1362293256945a184503fc482247',
        'audit_engine/semantic_audit/evolution/serialization.py': 'e24e39d26dd532a309bfade9e221bafb7972706f',
        'audit_engine/semantic_audit/graph/analysis/serialization.py': '7992545cdfd542df5fd187095c272128627ea667',
    })
    # C09.3 confirmed the P10.7d decision-frame adoption.
    revised["audit_engine/semantic_audit/ae32c/graph_rule_engine.py"] = "f494ada213444c1ce9b348e77d246d2d1f82a119"
    pins = bridge["current_source_pins"]
    assert len(pins) == 46
    for path, oid in pins.items():
        assert blob((ROOT / path).read_bytes()) == revised.get(path, oid), path
    full = bridge["prior_full_engine_pin_manifest"]
    full_raw = (ROOT / full["path"]).read_bytes()
    assert blob(full_raw) == full["blob"]
    pins = json.loads(full_raw)["source_pins"]
    assert len(pins) == 393
    for path, oid in pins.items():
        assert blob((ROOT / path).read_bytes()) == revised.get(path, oid), path
    return bridge


def emit(record, label, value):
    record("p8_2b_" + label, json.dumps({
        "backend": BACKEND, "source": os.environ["AE46_SOURCE_SHA"],
        "accepted_p8_2a": ACCEPTED, "bridge_blob": BRIDGE_BLOB, **value,
    }, sort_keys=True))


@pytest.fixture(scope="module", autouse=True)
def qualification_pin():
    return pin()


def fixture():
    graph = SemanticGraph()
    for node in NODES:
        graph.add_node(SemanticNode(node, "PythonModule", {"path": node + ".py"}))
    for i, (src, dst, rel) in enumerate(EDGES):
        graph.add_edge(SemanticEdge(src, dst, rel, {"ordinal": i}, {"line": i + 1}))
    return graph


def query(case):
    label, kind, source, params, _, _ = case
    return GraphQuery("p82b-" + label, kind, [source], params)


def adapter_class():
    return IGraphAdapter if BACKEND == "igraph" else GraphToolAdapter


def library():
    return importlib.import_module("igraph" if BACKEND == "igraph" else "graph_tool")


@contextmanager
def public_service(graph, parity=True):
    service = SemanticGraphAnalysisService(graph, traversal_backend=BACKEND,
                                           verify_backend_parity=parity)
    try:
        traversal = service.engine.traversal_engine
        assert type(traversal) is native.NativeAdapterGraphTraversalEngine
        assert type(traversal.adapter) is adapter_class()
        assert traversal._uses_native_local_adjacency is True
        assert traversal.native_graph is traversal.adapter.graph
        assert isinstance(traversal.adapter.graph, library().Graph)
        assert graph is not service.engine.graph
        yield service, traversal
    finally:
        service.engine.close()


def expected_ids(node, direction):
    return tuple(i for i, (src, dst, _) in enumerate(EDGES)
                 if (direction in ("outgoing", "both") and src == node)
                 or (direction in ("incoming", "both") and dst == node))


def direct_native_ids(adapter, node, direction):
    """Independent native receiver read, outside the adapter's own counters."""
    graph = adapter.graph
    if BACKEND == "igraph":
        ids = set()
        for mode, value in (("out", "outgoing"), ("in", "incoming")):
            if direction in (value, "both"):
                ids.update(graph.incident(adapter._index[node], mode=mode))
        return {int(graph.es[i]["semantic_occurrence"]): int(i) for i in ids}
    vertex = graph.vertex(adapter._index[node])
    ids = {}
    for value, read in (("outgoing", vertex.out_edges), ("incoming", vertex.in_edges)):
        if direction in (value, "both"):
            for edge in read():
                ids[int(graph.edge_properties["semantic_occurrence"][edge])] = int(graph.edge_index[edge])
    return ids


def delta(before, after):
    assert before.keys() == after.keys()
    values = {k: after[k] - before[k] for k in before}
    assert all(v >= 0 for v in values.values())
    return values


@contextmanager
def observe(traversal):
    """Observe the original implementation, not a substitute native operation.

    The forwarding observer returns the original tuple unmodified. Native
    edge reads used for the independent oracle are separate from its counters.
    Profile Python binding calls; no claim about compiled machine instructions.
    """
    adapter = traversal.adapter
    actual = adapter.iter_adjacent_edge_occurrences
    original_code = actual.__func__.__code__
    observed = {"batches": [], "selected_drives": 0, "parity_drives": 0,
                "actual_adapter_calls": 0, "binding_events": [], "matched_witness_roles": []}
    active = False
    prior = sys.getprofile()

    def profile(frame, event, arg):
        if event == "call" and frame.f_code is kernel.drive.__code__:
            receiver = frame.f_back.f_locals.get("self")
            if receiver is traversal:
                observed["selected_drives"] += 1
            else:
                assert type(receiver) is GraphTraversalEngine
                assert receiver.graph is traversal.graph
                observed["parity_drives"] += 1
        if event == "call" and frame.f_code is original_code:
            assert active and frame.f_locals["self"] is adapter
            observed["actual_adapter_calls"] += 1
        if event == "return" and frame.f_code is native._p6f4c_matches.__code__ and arg is True:
            owned = frame.f_locals["graph"]
            assert owned is traversal.graph or owned is traversal._caller_graph
            observed["matched_witness_roles"].append("owned" if owned is traversal.graph else "caller")
        if active and event == "c_call" and getattr(arg, "__self__", None) is adapter.graph:
            observed["binding_events"].append(getattr(arg, "__name__", "?"))
        if active and event == "call" and frame.f_globals.get("__name__", "").startswith(("graph_tool", "igraph")):
            name = frame.f_code.co_name
            if name in ("incident", "out_edges", "in_edges"):
                observed["binding_events"].append(name)

    def deliver(node, direction):
        nonlocal active
        assert not active
        direction_value = getattr(direction, "value", direction)
        before = adapter.native_adjacency_report()
        active = True
        try:
            records = actual(node, direction)
        finally:
            active = False
        measured = delta(before, adapter.native_adjacency_report())
        ids = expected_ids(node, direction_value)
        direct = direct_native_ids(adapter, node, direction_value)
        assert tuple(sorted(direct)) == ids
        assert type(records) is tuple
        assert tuple(r.occurrence_id for r in records) == ids
        assert measured["native_adjacency_lookups"] == 1
        assert measured["native_edge_occurrences_read"] == len(ids)
        outgoing = "outgoing_incident_edge_lookups" if BACKEND == "igraph" else "outgoing_edge_iterator_lookups"
        incoming = "incoming_incident_edge_lookups" if BACKEND == "igraph" else "incoming_edge_iterator_lookups"
        assert measured[outgoing] == int(direction_value in ("outgoing", "both"))
        assert measured[incoming] == int(direction_value in ("incoming", "both"))
        for r in records:
            i = r.occurrence_id
            src, dst, rel = EDGES[i]
            assert (r.source_id, r.target_id, r.relation_type, r.attributes, r.metadata) == (
                src, dst, rel, {"ordinal": i}, {"line": i + 1})
            assert r.backend_edge_ref == (BACKEND, direct[i], i)
        observed["batches"].append({"node": node, "direction": direction_value,
                                   "occurrences": list(ids), "native_ids": direct,
                                   "adapter_delta": measured})
        return records

    with patch.object(adapter, "iter_adjacent_edge_occurrences", deliver):
        sys.setprofile(profile)
        try:
            yield observed
        finally:
            sys.setprofile(prior)


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def literal_result(graph, result, q, case):
    _, _, _, _, nodes, status = case
    assert result.query_id == q.query_id and result.source_entities == q.source_entities
    assert result.discovered_entities == nodes and result.status.value == status
    canonical = graph.to_dict()
    canonical["nodes"] = sorted(canonical["nodes"], key=lambda n: (n["id"], n["type"], dump(n)))
    canonical["edges"] = sorted(canonical["edges"], key=lambda e: (e["source"], e["target"], e["relation"], dump(e)))
    assert result.graph_fingerprint == "graph:" + hashlib.sha256(dump(canonical).encode()).hexdigest()[:32]
    canonical_records = {}
    for i, (src, dst, rel) in enumerate(EDGES):
        wire = {"source": src, "target": dst, "relation": rel,
                "attributes": {"ordinal": i}, "metadata": {"line": i + 1}}
        canonical_records["edge:" + hashlib.sha256(dump(wire).encode()).hexdigest()[:24]] = wire
    evidence = {item.evidence_id: item for item in result.evidence}
    assert len(evidence) == len(result.evidence)
    if nodes:
        assert evidence and result.observations
    for eid, item in evidence.items():
        wire = canonical_records[eid]
        assert (item.subject_id, item.predicate, item.object_id) == (wire["source"], wire["relation"], wire["target"])
        assert item.verification_status.value == "observed"
        assert item.provenance == {"edge_attributes": wire["attributes"], "edge_metadata": wire["metadata"]}
    for observation in result.observations:
        assert observation.evidence_ids
        for eid in observation.evidence_ids:
            item = evidence[eid]
            assert (observation.subject_id, observation.predicate, observation.object_id) == (
                item.subject_id, item.predicate, item.object_id)


def comparable(result):
    payload = result.to_dict()
    payload["metadata"] = {k: v for k, v in payload["metadata"].items()
                           if not k.startswith("backend_") and k not in ("computation_backend", "computation_algorithm")}
    return payload


def execute_case(case, parity):
    graph = fixture()
    baseline = deepcopy(graph.to_dict())
    q = query(case)
    reference = SemanticGraphAnalysisService(fixture(), traversal_backend="reference")
    try:
        reference_result = reference.analyze(q)
    finally:
        reference.engine.close()
    with public_service(graph, parity) as (service, traversal):
        adapter = traversal.adapter
        before_adapter = adapter.native_adjacency_report()
        before_walk = traversal.native_execution_counter_snapshot()
        with observe(traversal) as observations:
            result = service.analyze(q)
        walk_delta = delta(before_walk, traversal.native_execution_counter_snapshot())
        adapter_delta = delta(before_adapter, adapter.native_adjacency_report())
        literal_result(graph, result, q, case)
        assert comparable(result) == comparable(reference_result)
        assert service.memory.get(result.analysis_id) == result and service.memory.get(result.analysis_id) is not result and len(service.memory) == 1
        assert graph.to_dict() == baseline == service.engine.graph.to_dict()
        batches = observations["batches"]
        counts = result.metadata["backend_analysis_execution"]
        assert result.metadata["computation_backend"] == BACKEND
        assert result.metadata["backend_native_query_mode"] == (
            "igraph_incident_edge_ids" if BACKEND == "igraph" else "graph_tool_vertex_edge_iterators")
        assert counts["walks_attempted"] == counts["walks_succeeded"] == observations["selected_drives"] > 0
        expected_parity = observations["selected_drives"] if parity else 0
        assert counts["parity_verified_walks"] == observations["parity_drives"] == expected_parity
        assert counts["walks_failed"] == counts["parity_failures"] == 0
        assert {"owned", "caller"} <= set(observations["matched_witness_roles"])
        assert observations["actual_adapter_calls"] == len(batches) > 0
        assert counts["native_adjacency_lookups"] == walk_delta["native_adjacency_lookups"] == adapter_delta["native_adjacency_lookups"] == len(batches)
        read_count = sum(len(batch["occurrences"]) for batch in batches)
        assert counts["native_edge_occurrences_read"] == walk_delta["native_edge_occurrences_read"] == adapter_delta["native_edge_occurrences_read"] == read_count
        if case[0] == "isolated":
            assert read_count == 0 and all(b["node"] == "D" for b in batches)
        else:
            assert read_count > 0
        if case[0] == "path":
            assert result.metadata["path_length"] == 2
        if case[0] == "impact":
            assert result.metadata["cycle_analysis_status"] == "complete"
            assert [tuple(c["node_ids"]) for c in result.metadata["dependency_cycles"]] == [("A", "B", "C")]
            assert counts["canonical_cycle_scan"]["computation_backend"] == "python_canonical"
            for key in ("runtime_execution_proven", "severity_assessed", "semantic_correctness_assessed",
                        "automatic_approval_permitted", "authoritative_graph_mutation_permitted"):
                assert result.metadata[key] is False
        return {"result": result.to_dict(), "native_receivers": observations,
                "adapter_delta": adapter_delta, "traversal_delta": walk_delta,
                "independent_literal_oracle": True, "reference_parity": True,
                "internal_parity_enabled": parity, "native_scc_claim": False}


def test_source_and_live_environment(qualification_pin, record_testsuite_property):
    bridge = qualification_pin
    assert sys.version_info[:2] == (3, 11)
    lib = library()
    assert Path(lib.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
    if BACKEND == "graph-tool":
        assert str(lib.__version__).split()[0].startswith("3.9")
    with public_service(fixture()) as (service, traversal):
        details = {"python": sys.version, "prefix": sys.prefix, "module": lib.__file__,
                   "version": str(lib.__version__), "native_type": str(type(traversal.native_graph)),
                   "adapter_type": type(traversal.adapter).__name__,
                   "route": bridge["routes"][BACKEND]["kind"],
                   "current_source_pins": 46, "full_engine_pins": 393}
    emit(record_testsuite_property, "environment", details)


@pytest.mark.parametrize("case", CASES, ids=[case[0] for case in CASES])
def test_live_public_query(case, record_testsuite_property):
    emit(record_testsuite_property, "query_" + case[0], execute_case(case, True))


def test_native_without_internal_parity(record_testsuite_property):
    emit(record_testsuite_property, "without_internal_parity", execute_case(CASES[1], False))


def test_invalid_public_queries_and_no_publication(record_testsuite_property):
    inputs = (
        (GraphQuery("empty", QueryType.DEPENDENCY, []), "at least one"),
        (GraphQuery("absent", QueryType.DEPENDENCY, ["X"]), "absent"),
        (GraphQuery("no-target", QueryType.PATH, ["A"]), "target_entity"),
        (GraphQuery("bad-target", QueryType.PATH, ["A"], {"target_entity": "X"}), "absent"),
        (GraphQuery("duplicate", QueryType.IMPACT, ["A", "A"]), "duplicate"),
    )
    with public_service(fixture()) as (service, traversal):
        first = service.analyze(query(CASES[1]))
        before = first.to_dict()
        counters = traversal.native_execution_counter_snapshot()
        adapter_counters = traversal.adapter.native_adjacency_report()
        rows = []
        for q, message in inputs:
            with pytest.raises(ValueError, match=message):
                service.analyze(q)
            assert traversal.native_execution_counter_snapshot() == counters
            assert traversal.adapter.native_adjacency_report() == adapter_counters
            assert len(service.memory) == 1 and service.memory.get(first.analysis_id).to_dict() == before
            rows.append({"query": q.to_dict(), "refused": True, "native_delta": 0, "prior_preserved": True})
    emit(record_testsuite_property, "rejection", {"cases": rows})


@pytest.mark.parametrize("location", ["caller", "owned", "after_computation"])
def test_mutation_and_prior_result(location, record_testsuite_property):
    graph = fixture()
    with public_service(graph) as (service, traversal):
        first = service.analyze(query(CASES[1]))
        prior = first.to_dict()
        before = traversal.native_execution_counter_snapshot()
        q = GraphQuery("mutation", QueryType.DEPENDENCY, ["A"])
        if location == "after_computation":
            analyzer = service.engine._analyzers[QueryType.DEPENDENCY]
            real = analyzer.analyze
            def mutate(request):
                result = real(request)
                graph.edges[0].metadata["line"] = 777
                return result
            with patch.object(analyzer, "analyze", mutate):
                with pytest.raises(RuntimeError, match="canonical_graph_changed:after_analysis"):
                    service.analyze(q)
            assert delta(before, traversal.native_execution_counter_snapshot())["native_adjacency_lookups"] > 0
        else:
            target = graph if location == "caller" else service.engine.graph
            target.edges[0].metadata["line"] = 999
            code = "canonical_graph_changed" if location == "caller" else "canonical_snapshot_changed"
            with pytest.raises(RuntimeError, match=code + ":before_analysis"):
                service.analyze(q)
            assert traversal.native_execution_counter_snapshot() == before
        assert len(service.memory) == 1 and service.memory.get(first.analysis_id).to_dict() == prior
    emit(record_testsuite_property, "mutation_" + location,
         {"location": location, "refused": True, "prior_preserved": True, "no_new_publication": True})


def test_witness_miss_and_match_exception_use_live_verifier(record_testsuite_property):
    receipts = []
    for mode in ("missing_witness", "match_exception"):
        with public_service(fixture()) as (service, traversal):
            assert traversal._p6f4c_witness is not None
            real = native._snapshot_integrity.matches_witness
            live = native.graph_fingerprint
            calls = []
            faults = []
            def fingerprint(graph):
                calls.append("owned" if graph is traversal.graph else "caller")
                return live(graph)
            def matches(*args, **kwargs):
                if kwargs.get("bindings_current") is native._p6f4c_bindings_current:
                    faults.append(True)
                    raise RuntimeError("controlled native witness match fault")
                return real(*args, **kwargs)
            # Test-only forwarding spy on the live fingerprint; identity
            # mismatch is itself a witness miss, so do not claim fast-path use.
            with patch.object(native, "graph_fingerprint", fingerprint):
                if mode == "missing_witness":
                    traversal._p6f4c_witness = None
                    result = service.analyze(query(CASES[1]))
                else:
                    with patch.object(native._snapshot_integrity, "matches_witness", matches):
                        result = service.analyze(query(CASES[1]))
            assert {"caller", "owned"} <= set(calls)
            assert bool(faults) == (mode == "match_exception")
            assert result.discovered_entities == ("B", "C")
            assert result.metadata["backend_analysis_execution"]["native_adjacency_lookups"] > 0
            receipts.append({"mode": mode, "live_fingerprint_roles": calls, "match_faults": len(faults), "native_result_preserved": True})
    emit(record_testsuite_property, "live_verifier_fallback", {"cases": receipts})


def test_actual_native_projection_corruption(record_testsuite_property):
    with public_service(fixture()) as (service, traversal):
        first = service.analyze(query(CASES[1]))
        prior = first.to_dict()
        graph = traversal.adapter.graph
        if BACKEND == "igraph":
            graph.es[0]["semantic_occurrence"] = 999
        else:
            edge = next(iter(graph.edges()))
            graph.edge_properties["semantic_occurrence"][edge] = 999
        with pytest.raises(native.NativeAdapterProjectionError, match="native_edge_occurrence_invalid"):
            service.analyze(GraphQuery("native-corruption", QueryType.DEPENDENCY, ["A"]))
        assert len(service.memory) == 1 and service.memory.get(first.analysis_id).to_dict() == prior
    emit(record_testsuite_property, "native_corruption", {"actual_native_property_mutated": True,
         "refused": True, "prior_preserved": True})


def test_constructor_failure_and_in_process_release(record_testsuite_property):
    actual_create = BackendFactory.create
    closed = []
    created = []
    def create(factory, backend_name, context):
        adapter = actual_create(factory, backend_name, context)
        assert type(adapter) is adapter_class() and isinstance(adapter.graph, library().Graph)
        created.append(weakref.ref(adapter))
        real_close = getattr(adapter, "close", None)
        real_export = adapter.export
        def export_then_fail():
            native_graph = real_export()
            assert native_graph is adapter.graph
            raise RuntimeError("controlled post-acquisition export failure")
        # In-process adapters do not promise an external resource close.
        # This test-only hook observes orchestration's synchronous close path.
        def close():
            closed.append(True)
            if callable(real_close):
                real_close()
        adapter.export = export_then_fail
        adapter.close = close
        return adapter
    with patch.object(BackendFactory, "create", create):
        with pytest.raises(RuntimeError, match="controlled post-acquisition export failure"):
            SemanticGraphAnalysisService(fixture(), traversal_backend=BACKEND)
    assert len(created) == len(closed) == 1
    gc.collect()
    assert created[0]() is None

    def normal():
        with public_service(fixture()) as (service, traversal):
            ref = weakref.ref(traversal.adapter)
            service.analyze(query(CASES[1]))
        return ref
    released = normal()
    gc.collect()
    assert released() is None
    emit(record_testsuite_property, "lifecycle", {
         "real_adapter_constructed": True, "test_only_close_hook_called_synchronously": True,
         "failed_adapter_python_reference_released": True, "successful_adapter_python_reference_released": True,
         "native_binary_deallocation_claim": False})
