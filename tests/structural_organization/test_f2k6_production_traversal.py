"""F2k.6A: actual Alternative B production cut; no test-only positive runtime.

Historical A is reconstructed only for explicit differential/negative controls.
Positive production computations use actual imported class method objects and
the packaged neutral kernel; forwarding observers do not substitute algorithms.
"""
import ast
from contextlib import ExitStack, contextmanager
from functools import wraps
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest

from graph_engine.algorithms import bounded_traversal as kernel
from _f2k6_historical_sources import PINNED_SOURCES
import test_f2k5d_comparative_feasibility as candidate
import test_f2k5e_finite_candidate_qualification as finite

spec, obs, mut = candidate.spec, candidate.obs, candidate.mut
ROOT = spec.ROOT
KERNEL = "graph_engine/algorithms/bounded_traversal.py"
IMPORT = "from graph_engine.algorithms import bounded_traversal as _traversal_kernel\n\n"
BASELINE = "0ecdc677975285aa7f032a6603ffc9ae60316fb1"
VARIANT = "f4603cafe1c11281c28b5ca1b830144307114f6a1f44c0c86ca37609e928c750"
BLOBS = {
    candidate.REFERENCE: "338045c173af1ec9cf50734ba344e3fbe4d4ca4a",
    candidate.NETWORKX: "f7cd9f751bbb789a9a5e538efaf0fcd94ad47589",
    candidate.ADAPTER: "d340c2303438752825aa1c12e37b9b500c69c78a",
}
PRODUCTION = {(cls, name): getattr(cls, name)
              for module, cls, methods in candidate.CLASSES.values() for name in methods}


def normalized_sources():
    rows = {}
    for path in candidate.CLASSES:
        raw = (ROOT / path).read_text(encoding="utf-8")
        assert raw.count(IMPORT) == 1
        rows[path] = raw.replace(IMPORT, "", 1).replace("_traversal_kernel", "_f2k5d_neutral")
        assert mut.blob(rows[path].encode()) == BLOBS[path], path
    assert candidate.variant_id(rows) == VARIANT
    return rows


def verify_historical_sources():
    assert set(PINNED_SOURCES) == set(candidate.CLASSES)
    for path, source in PINNED_SOURCES.items():
        assert mut.blob(source.encode()) == candidate.PINS[path], path


def test_exact_production_cut_and_actual_default_reach(record_testsuite_property):
    verify_historical_sources()
    sources = normalized_sources()
    raw = (ROOT / KERNEL).read_text(encoding="utf-8")
    proto = (ROOT / candidate.NEUTRAL).read_text(encoding="utf-8")
    assert mut.blob(proto.encode()) == "2af1abc869ce4c58c5738f209f49dc847f706a46"
    # Only module docstring differs in the neutral implementation.
    parsed, old = ast.parse(raw), ast.parse(proto)
    parsed.body.pop(0)
    old.body.pop(0)
    assert ast.dump(parsed, include_attributes=False) == ast.dump(old, include_attributes=False)
    assert {n.module for n in ast.walk(parsed) if isinstance(n, ast.ImportFrom)} == {"collections", "dataclasses"}
    assert not any(isinstance(n, ast.Import) for n in ast.walk(parsed))
    for path, (module, cls, methods) in candidate.CLASSES.items():
        assert module._traversal_kernel is kernel
        for name in methods:
            actual = getattr(cls, name)
            assert actual is PRODUCTION[cls, name]
            assert Path(actual.__code__.co_filename).resolve() == ROOT / path
    assert Path(kernel.__file__).resolve() == ROOT / KERNEL
    case = spec.motif("M3")
    with patch.object(kernel, "drive", wraps=kernel.drive) as drive:
        result, trace, _ = spec.qualify(case)
    assert drive.call_count == 1 and result.examined_edges == 4
    record_testsuite_property("f2k6_actual_source_cut", spec.wire({
        "selected_variant": VARIANT, "source_blobs": BLOBS,
        "runtime_source_sha256": {p: mut.sha((ROOT/p).read_bytes()) for p in (*sources, KERNEL)},
        "historical_commit": BASELINE, "actual_driver_calls": drive.call_count,
        "examinations": result.examined_edges, "actual_production_paths": True,
    }))


@contextmanager
def production_observed(architecture):
    assert architecture == "B"
    sources = normalized_sources()
    reach = {"state": 0, "driver_B": 0, "begins": 0, "commits": 0, "methods": {}}
    def counted(fn, key, method=False):
        @wraps(fn)
        def forwarded(*args, **kwargs):
            row = reach["methods"] if method else reach
            row[key] = row.get(key, 0) + 1
            return fn(*args, **kwargs)
        return forwarded

    saved = {(cls, name): getattr(cls, name) for cls, name in PRODUCTION}
    with ExitStack() as stack:
        for (cls, name), fn in PRODUCTION.items():
            stack.enter_context(patch.object(cls, name, counted(fn, cls.__name__ + "." + name, True)))
        for cls, name, key in ((kernel.State, "__init__", "state"), (kernel, "drive", "driver_B"),
                               (kernel.State, "begin", "begins"), (kernel.State, "commit", "commits")):
            stack.enter_context(patch.object(cls, name, counted(getattr(cls, name), key)))
        yield sources, reach
    assert all(getattr(cls, name) is fn for (cls, name), fn in saved.items())


def inverse_selector():
    sel = candidate.selectors
    raw = PINNED_SOURCES[candidate.REFERENCE]
    assert mut.blob(raw.encode()) == sel.NEW_BLOB
    assert raw.count(sel.IMPORT) == raw.count(sel.NEW_BLOCK) == 1
    old = raw.replace(sel.IMPORT, "").replace(sel.NEW_BLOCK, sel.OLD_BLOCK).encode()
    assert mut.blob(old) == sel.OLD_BLOB
    return old


@contextmanager
def historical_comparison():
    """Only original-A comparison and explicitly historical fault controls.

    Inside the procedure's installed('B') block, forward the actual imported
    production methods instead of compiling the positive B variant.
    """
    verify_historical_sources()
    with ExitStack() as stack:
        stack.enter_context(patch.object(candidate, "neutral", kernel))
        stack.enter_context(patch.object(candidate, "NEUTRAL_SOURCE", (ROOT/KERNEL).read_text(encoding="utf-8")))
        stack.enter_context(patch.object(candidate, "installed", production_observed))
        stack.enter_context(patch.object(mut, "baseline_source", lambda: PINNED_SOURCES[candidate.REFERENCE]))
        stack.enter_context(patch.object(candidate.selectors, "old_source", inverse_selector))
        for path, (module, cls, methods) in candidate.CLASSES.items():
            for name in methods:
                assert getattr(cls, name) is PRODUCTION[cls, name]
                original = candidate.compile_method(PINNED_SOURCES[path], cls, name, module, "historical-A")
                stack.enter_context(patch.object(cls, name, original))
        yield
    assert all(getattr(cls, name) is fn for (cls, name), fn in PRODUCTION.items())


def record_production(record, label, rows):
    assert len(rows) == 1, (label, rows)
    key, value = rows[0]
    assert key.startswith("f2k5")
    assert value["architecture"] == "B" and value["variant_id"] == VARIANT
    record("f2k6_" + label, spec.wire({"runtime": KERNEL, "historical_property": key,
                                     "production_receipt": value}))


def finite_run(label, procedure, arg, walks, record):
    rows = []
    with patch.object(candidate, "installed", production_observed):
        finite.exercise("B", label, procedure, arg, walks,
                        lambda key, value: rows.append((key, json.loads(value))))
    record_production(record, label, rows)


@pytest.mark.parametrize("shard", spec.SHARDS, ids=[spec.shard_name(s) for s in spec.SHARDS])
def test_actual_finite_shard(shard, record_testsuite_property):
    finite_run("shard_" + spec.shard_name(shard), spec.test_reference_finite_shard,
               shard, len(spec.planned_ids(shard)), record_testsuite_property)


@pytest.mark.parametrize("name", spec.PAIRS)
def test_actual_metamorphic_pair(name, record_testsuite_property):
    finite_run("metamorphic_" + name, spec.test_metamorphic_pair, name, 2, record_testsuite_property)


@pytest.mark.parametrize("name", spec.DISTINCTIONS)
def test_actual_metamorphic_distinction(name, record_testsuite_property):
    finite_run("distinction_" + name, spec.test_metamorphic_distinction, name, 2, record_testsuite_property)


def focused_rows():
    for backend in obs.BACKENDS:
        for label, case in obs.CASES:
            yield "p6_" + backend + "_" + label, candidate.test_p6_actual_token_correspondence_and_noninterference, (backend, label, case)
    for backend in (*obs.BACKENDS, "reference_owned"):
        yield "alias_" + backend, candidate.test_alias_exact_carried_positions, (backend,)
    yield "legacy_plain", candidate.test_legacy_plain_provider_not_silently_refused, ()
    for label, procedure, args in candidate.CONTROLS:
        yield "control_" + label, candidate.test_qualified_prior_control_on_actual_variant, (label, procedure, args)
    for name in mut.MUTATIONS:
        yield "mutation_" + name, candidate.test_p8_candidate_reached_mutations, (name,)
    for row in candidate.selectors.CASES:
        yield "selector_" + row[0] + "_" + str(row[1]), candidate.test_reference_admission_effect_matrix, row
    for mode in ("adjacency", "visited", "selector_exception_identity"):
        yield "admission_fault_" + mode, candidate.test_competing_admission_faults, (mode,)
    for kind in ("DEPENDENCY", "PATH"):
        yield "replay_" + kind, candidate.test_actual_replay_preserves_serialized_result, (kind,)
    yield "alias_swap", candidate.test_aliased_positional_swap_discriminated, ()
    for row in candidate.DEPTHS:
        yield "depth_" + row[0], candidate.test_unadvertised_legacy_depth_preserved, (row,)
    for row in candidate.PRECEDENCE:
        yield "precedence_" + row[0], candidate.test_exact_admission_precedence, (row,)


FOCUSED = tuple(focused_rows())
assert len(FOCUSED) == 128 and len({r[0] for r in FOCUSED}) == 128


@pytest.mark.parametrize("label,procedure,args", FOCUSED, ids=[r[0] for r in FOCUSED])
def test_actual_focused_control(label, procedure, args, record_testsuite_property):
    rows = []
    with historical_comparison():
        procedure("B", *args, record_testsuite_property=
                  lambda key, value: rows.append((key, json.loads(value))))
    record_production(record_testsuite_property, label, rows)


def test_scientific_consumer_imports_actual_kernel_without_audit(record_testsuite_property):
    # Reuse the measured known-answer program, but import the real module,
    # never load the test-only prototype from a file path.
    old = """spec=importlib.util.spec_from_file_location("neutral_probe",sys.argv[2])
mod=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=mod
spec.loader.exec_module(mod)"""
    assert candidate.STANDALONE.count(old) == 1
    program = candidate.STANDALONE.replace(old,
        "from graph_engine.algorithms import bounded_traversal as mod\n"
        "assert mod.__file__ == sys.argv[2]")
    child = subprocess.run([sys.executable, "-I", "-c", program, str(ROOT), str(ROOT/KERNEL), "B"],
                           text=True, capture_output=True, timeout=30, check=True)
    data = json.loads(child.stdout)
    assert data["audit_loaded"] is False
    record_testsuite_property("f2k6_scientific_consumer", spec.wire(data))


@pytest.mark.parametrize("label,case", obs.CASES, ids=[r[0] for r in obs.CASES])
def test_real_igraph_local_occurrence_and_parity(label, case, record_testsuite_property):
    # This profile requires real igraph; no importorskip or fake backend.
    import igraph
    engine = obs.ad.NativeAdapterGraphTraversalEngine(spec.build_graph(case), "igraph", verify_parity=False)
    assert isinstance(engine.adapter.graph, igraph.Graph)
    original_local = engine.adapter.iter_adjacent_edge_occurrences
    original_candidates = engine._candidate_edges
    original_effect = spec.walk.EvidenceRecord.from_edge
    batches, events, tokens, raw = [], [], [], []
    def local(node, direction):
        rows = original_local(node, direction)
        expected = obs.full_incident(case, node)
        assert tuple(r.occurrence_id for r in rows) == tuple(sorted(t for t, _ in expected))
        for r in rows:
            token = r.occurrence_id
            assert r.backend_edge_ref == ("igraph", token, token)
            assert (r.source_id, r.target_id, r.relation_type, r.attributes, r.metadata) == (
                *case.edges[token][:3], {"variant": case.edges[token][3]}, {})
        batches.append((node, tuple(r.occurrence_id for r in rows)))
        return rows
    def candidates(node, **kwargs):
        rows = original_candidates(node, **kwargs)
        pairs = tuple((kernel.token_at(rows, i), neighbor) for i, (edge, neighbor) in enumerate(rows))
        assert all(engine.graph.edges[token] is edge for (token, _), (edge, _) in zip(pairs, rows))
        events.append(("candidates", node, pairs))
        return rows
    def effect(cls, edge):
        state, _ = candidate.locate_state()
        assert state is not None and state.pending is not None
        token = state.pending.token
        assert engine.graph.edges[token] is edge
        value = original_effect(edge)
        tokens.append(token)
        events.append(("effect", token, value.evidence_id))
        return value
    before = obs.snapshot(engine)
    graph = engine.adapter.graph
    original_incident = graph.incident
    def incident(vertex, mode):
        ids = original_incident(vertex, mode=mode)
        node = case.vertices[vertex]
        expected = {i for i, (u, v, _, _) in enumerate(case.edges)
                    if (mode == "out" and u == node) or (mode == "in" and v == node)}
        assert set(ids) == expected
        raw.append((node, mode, tuple(ids)))
        return ids
    with patch.object(candidate, "neutral", kernel), patch.object(graph, "incident", incident), patch.object(
            engine.adapter, "iter_adjacent_edge_occurrences", local), patch.object(
            engine, "_candidate_edges", candidates), patch.object(
            spec.walk.EvidenceRecord, "from_edge", classmethod(effect)):
        result = obs.call(engine, case)
    spec.check_math(case, result)
    spec.check_prefix(case, result, spec.Observation(tuple(events), (), ()))
    assert len(tokens) == result.examined_edges
    assert [(node, mode) for node, _ in batches for mode in
            (("out", "in") if case.direction == "both" else (("out",) if case.direction == "outgoing" else ("in",)))] == [
                (node, mode) for node, mode, _ in raw]
    counts = obs.delta(before, obs.snapshot(engine))
    assert counts["native_adjacency_lookups"] == len(batches)
    assert counts["native_edge_occurrences_read"] == sum(len(ids) for _, ids in batches)
    parity = obs.make_engine("igraph", spec.build_graph(case))
    assert obs.call(parity, case) == result
    assert obs.snapshot(parity)["parity_verified_queries"] == 1
    record_testsuite_property("f2k6_igraph_" + label, spec.wire({
        "library_version": igraph.__version__, "actual_incident_reads": raw,
        "adapter_batches": batches, "candidate_effect_events": events,
        "counts": counts, "parity_verified": True,
    }))
