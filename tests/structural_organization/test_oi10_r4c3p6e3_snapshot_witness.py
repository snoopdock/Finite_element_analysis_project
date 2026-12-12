"""P6e.3: exact ordered snapshot witness; original fingerprint fallback."""
import copy
import hashlib
import json
from pathlib import Path
import sys

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticEdge, SemanticGraph, SemanticNode
from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
from audit_engine.semantic_audit.graph.analysis import identity
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = "audit_engine/semantic_audit/graph/backend/networkx_traversal.py"
PRODUCTION_TEST = "tests/structural_organization/test_f2k6b2e_production_u.py"
OLD_HASH = "4717bc7ec3410aeeb874dd00d6ce7c78818fb6d51daf46ddc531336ae0c5640c"
NEW_HASH = "33270448bc6e173973cecbe708b127ac7b3b2d7b3723215a973e54c57b130fe3"
OLD_PIN_TEST = "2d111cff82fd2ac4bb1d93102c1548255e302508bb364c773d3f1b6aa9714422"


def exact_replace(raw, before, after):
    assert raw.count(before) == 1
    return raw.replace(before, after, 1)


def test_exact_runtime_and_production_test_inverse(record_testsuite_property):
    from test_oi10_r4c3p6f3_neutral_integrity import historical_sources
    raw, historical_pin = historical_sources()
    assert hashlib.sha256(raw).hexdigest() == NEW_HASH
    start = raw.index(b"# P6e.3 exact ordered witness;")
    end = raw.index(b"class NetworkXGraphTraversalEngine", start)
    assert raw[start:end].endswith(b"# End P6e.3 ordered witness.\n\n\n")
    restored = raw[:start] + raw[end:]
    restored = exact_replace(restored,
        b"        self._p6e_witness = _p6e_capture(graph, self._source_fingerprint)\n", b"")
    for graph in (b"self.graph", b"self._caller_graph"):
        before = (b"        if (not _p6e_matches(" + graph +
                  b", self._p6e_witness, self._source_fingerprint)\n"
                  b"                and graph_fingerprint(" + graph +
                  b") != self._source_fingerprint):")
        after = b"        if graph_fingerprint(" + graph + b") != self._source_fingerprint:"
        restored = exact_replace(restored, before, after)
    assert hashlib.sha256(restored).hexdigest() == OLD_HASH
    pin = historical_pin
    assert hashlib.sha256(pin).hexdigest() == "f1c4c256d6e29169502754c8087d34879c714f6ba8c45b0daa22463be6c80c22"
    pin = exact_replace(pin, b"    # P6e.3 candidate: historical identity independently reconstructed by the new gate.\n", b"")
    pin = exact_replace(pin, NEW_HASH.encode(), OLD_HASH.encode())
    assert hashlib.sha256(pin).hexdigest() == OLD_PIN_TEST
    record_testsuite_property("oi10_p6e3_runtime_inverse", json.dumps({
        "runtime_old_sha256": OLD_HASH, "runtime_new_sha256": NEW_HASH,
        "old_pin_test_sha256": OLD_PIN_TEST, "exact_inverse": True,
    }, sort_keys=True))


def fixture():
    return SemanticGraph(
        nodes=[SemanticNode(str(i), "T", {"nested": [1, True, -0.0, {"a": "é", "b": i}]})
               for i in range(6)],
        edges=[SemanticEdge(str(i), str(i+1), "R", {"value": i}) for i in range(5)],
    )


def test_actual_unchanged_guards_use_exact_witness(monkeypatch, record_testsuite_property):
    caller = fixture()
    engine = nx.NetworkXGraphTraversalEngine(caller)
    assert engine._p6e_witness is not None
    matched = []
    original = nx._p6e_matches

    def observed(graph, witness, expected):
        result = original(graph, witness, expected)
        matched.append(("caller" if graph is caller else "owned", result))
        return result

    fallback = []
    fingerprint_code = nx.graph_fingerprint.__code__
    guard_code = engine._assert_source_unchanged.__func__.__code__

    def observe_calls(frame, event, arg):
        if (event == "call" and frame.f_code is fingerprint_code
                and frame.f_back is not None and frame.f_back.f_code is guard_code):
            fallback.append(1)

    before = engine.native_execution_counter_snapshot()
    assert sys.getprofile() is None
    with monkeypatch.context() as mp:
        mp.setattr(nx, "_p6e_matches", observed)
        sys.setprofile(observe_calls)
        try:
            result = engine.walk("0", max_depth=5)
        finally:
            sys.setprofile(None)
    after = engine.native_execution_counter_snapshot()
    assert result == GraphTraversalEngine(engine.graph).walk("0", max_depth=5)
    assert after["native_adjacency_lookups"] - before["native_adjacency_lookups"] == 5
    assert matched.count(("caller", True)) == matched.count(("owned", True)) == 12
    assert len(matched) == 24 and not fallback
    record_testsuite_property("oi10_p6e3_actual_witness_calls", json.dumps({
        "native_adjacency_lookups": 5, "exact_witness_hits": len(matched),
        "guard_full_fingerprint_calls": len(fallback), "parity": True,
        "timing_acceptance_threshold": None,
    }, sort_keys=True))


@pytest.mark.parametrize("target", ["caller", "owned"])
@pytest.mark.parametrize("fault", ["int_to_bool", "bool_to_int", "signed_zero", "nested",
                                    "edge_payload", "duplicate_edge"])
def test_mutation_forces_legacy_refusal(target, fault, monkeypatch):
    caller = fixture()
    engine = nx.NetworkXGraphTraversalEngine(caller)
    graph = caller if target == "caller" else engine.graph
    nested = graph.nodes[0].attributes["nested"]
    if fault == "int_to_bool":
        nested[0] = True
    elif fault == "bool_to_int":
        nested[1] = 1
    elif fault == "signed_zero":
        nested[2] = 0.0
    elif fault == "nested":
        nested[3]["a"] = "changed"
    elif fault == "edge_payload":
        graph.edges[0].attributes["value"] = 99
    else:
        graph.edges.append(copy.deepcopy(graph.edges[0]))
    assert not nx._p6e_matches(graph, engine._p6e_witness, engine._source_fingerprint)
    assert identity.graph_fingerprint(graph) != engine._source_fingerprint
    expected = "caller_changed" if target == "caller" else "canonical_snapshot_changed"
    # Actual production guard, with its normal live binding, not a substitute.
    with pytest.raises(nx.BackendProjectionError, match="^" + expected + "$"):
        engine._assert_source_unchanged("caller_changed")


@pytest.mark.parametrize("order", ["nodes", "edges", "mapping"])
def test_order_only_changes_fall_back_without_false_refusal(order):
    caller = fixture()
    engine = nx.NetworkXGraphTraversalEngine(caller)
    if order == "nodes":
        caller.nodes.reverse()
    elif order == "edges":
        caller.edges.reverse()
    else:
        inner = caller.nodes[0].attributes["nested"][3]
        inner["a"] = inner.pop("a")
    assert not nx._p6e_matches(caller, engine._p6e_witness, engine._source_fingerprint)
    assert identity.graph_fingerprint(caller) == engine._source_fingerprint
    engine._assert_source_unchanged("caller_changed")


@pytest.mark.parametrize("value", [(1, 2), float("nan"), {1: "value"}, float("inf")])
def test_unsupported_json_values_do_not_create_witness(value):
    graph = fixture()
    graph.nodes[0].attributes["unsupported"] = value
    expected = identity.graph_fingerprint(graph)
    assert nx._p6e_capture(graph, expected) is None
    assert not nx._p6e_matches(graph, None, expected)


@pytest.mark.parametrize("binding", ["native_alias", "canonical_json"])
def test_patched_original_verifier_is_not_bypassed(binding, monkeypatch):
    engine = nx.NetworkXGraphTraversalEngine(fixture())
    marker = RuntimeError("legacy verifier reached")

    def fail(*args, **kwargs):
        raise marker

    if binding == "native_alias":
        monkeypatch.setattr(nx, "graph_fingerprint", fail)
    else:
        monkeypatch.setattr(identity, "_canonical_json", fail)
    with pytest.raises(RuntimeError) as error:
        engine._assert_source_unchanged("caller_changed")
    assert error.value is marker


def test_witness_does_not_override_changed_expected_digest():
    engine = nx.NetworkXGraphTraversalEngine(fixture())
    engine._source_fingerprint = "graph:" + "0" * 32
    with pytest.raises(nx.BackendProjectionError, match="^canonical_snapshot_changed$"):
        engine._assert_source_unchanged("caller_changed")


@pytest.mark.parametrize("target", ["caller", "owned"])
def test_reached_mid_query_mutation_is_refused(target, monkeypatch):
    caller = fixture()
    engine = nx.NetworkXGraphTraversalEngine(caller)
    graph = caller if target == "caller" else engine.graph
    original = engine.adapter.iter_adjacent_edge_occurrences
    reached = []

    def mutate(*args, **kwargs):
        rows = list(original(*args, **kwargs))
        graph.nodes[-1].attributes["nested"][0] = False
        reached.append(True)
        return rows

    before = engine.native_execution_counter_snapshot()
    monkeypatch.setattr(engine.adapter, "iter_adjacent_edge_occurrences", mutate)
    with pytest.raises(nx.BackendProjectionError):
        engine.walk("0", max_depth=5)
    after = engine.native_execution_counter_snapshot()
    assert reached
    assert after["queries_failed"] - before["queries_failed"] == 1
    assert after["queries_succeeded"] == before["queries_succeeded"]
