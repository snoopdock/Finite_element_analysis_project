"""P6e: exact historical test migration and observed guard boundaries."""
import ast
import hashlib
import json
from pathlib import Path
from time import perf_counter

import pytest

ROOT = Path(__file__).resolve().parents[2]
RECORD = "docs/audit-engine/regression-campaign/p6e-test-migration.json"
RECORD_BLOB = "4023fed05efe606791623d052de884ac053baaa0"
EDGE = "tests/structural_organization/test_f2e4_edge_projection.py"
C2 = "tests/structural_organization/test_f2k6c2_mutation_conformance.py"
HISTORICAL = {
    EDGE: ("04cfb7fe5bda05b5fa1fb52f0ae36e2be4e6b565", "test_exact_production_delta_and_neutral_dependency"),
    C2: ("faf255f72cd388d47f6d01ee2a8f01e2d5af5022", "test_migration_inventory"),
}


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def read_record(raw):
    assert blob(raw) == RECORD_BLOB, "migration_record_identity"
    doc = json.loads(raw)
    assert doc["schema"] == "oi10-r4c3-p6e-test-migration/v1"
    rows = doc["records"]
    assert len(rows) == len(HISTORICAL)
    assert {r["path"] for r in rows} == set(HISTORICAL)
    return {r["path"]: r for r in rows}


def reconcile(path, expected, current, record_raw):
    records = read_record(record_raw)
    assert path in HISTORICAL, "migration_path"
    row = records[path]
    assert (expected, row["scope"]) == HISTORICAL[path]
    assert row["historical_blob"] == expected
    assert blob(current) == row["current_blob"], "current_test_identity"
    old, new = row["old_span"].encode("utf-8"), row["new_span"].encode("utf-8")
    assert old != new and current.count(new) == 1, "inverse_span"
    historical = current.replace(new, old, 1)
    assert blob(historical) == expected, "historical_test_identity"
    assert historical.count(old) == 1 and historical.replace(old, new, 1) == current
    # Independently require that only the authorized test procedure changes.
    before, after = ast.parse(historical), ast.parse(current)
    for syntax in (before, after):
        selected = [n for n in syntax.body if isinstance(n, ast.FunctionDef)
                    and n.name == row["scope"]]
        assert len(selected) == 1
        syntax.body.remove(selected[0])
    assert ast.dump(before) == ast.dump(after), "unexpected_procedure_delta"
    return historical


def verify_migration(path, expected):
    import test_f2b6_cumulative_extraction_gate as ledger
    current = (ROOT / path).read_bytes()
    if path == C2:
        assert blob(current) == ledger.p10_2h1_manifest()["after"][path]
        current = ledger.p10_2h1_prior(path)
    return reconcile(path, expected, current, (ROOT / RECORD).read_bytes())


@pytest.mark.parametrize("path", [EDGE, C2])
def test_exact_bidirectional_migration(path, record_testsuite_property):
    expected, scope = HISTORICAL[path]
    raw = (ROOT / RECORD).read_bytes()
    current = (ROOT / path).read_bytes()
    restored = verify_migration(path, expected)
    assert restored != current and blob(restored) == expected
    row = read_record(raw)[path]
    record_testsuite_property("oi10_p6e_migration_" + Path(path).stem, json.dumps({
        "path": path, "historical_blob": expected, "current_blob": blob(current),
        "record_blob": blob(raw), "procedure": scope,
        "historical_commit": row["historical_commit"], "exact_forward_inverse": True,
        "historical_outcome_reused": False,
    }, sort_keys=True))


@pytest.mark.parametrize("fault", ["record", "current", "historical", "path"])
def test_migration_refuses_tampering(fault):
    raw = (ROOT / RECORD).read_bytes()
    current = (ROOT / EDGE).read_bytes()
    path, expected = EDGE, HISTORICAL[EDGE][0]
    if fault == "record":
        raw += b" "
    elif fault == "current":
        current += b"\n# unauthorized change\n"
    elif fault == "historical":
        expected = "0" * 40
    else:
        path = "not-authorized.py"
    with pytest.raises(AssertionError):
        reconcile(path, expected, current, raw)


def _fixture():
    from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    return SemanticGraph(nodes=[SemanticNode(str(i), "T", {"nested": [i]}) for i in range(6)],
                         edges=[SemanticEdge(str(i), str(i+1), "R") for i in range(5)])


def test_networkx_guard_cost_is_observed_not_waived(monkeypatch, record_testsuite_property):
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as native
    from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
    caller = _fixture()
    engine = native.NetworkXGraphTraversalEngine(caller)
    original = native.graph_fingerprint
    counts = {"owned": 0, "caller": 0}
    elapsed = {"owned": 0.0, "caller": 0.0}

    def observed(graph):
        assert graph is engine.graph or graph is caller
        label = "owned" if graph is engine.graph else "caller"
        started = perf_counter()
        try:
            return original(graph)
        finally:
            counts[label] += 1
            elapsed[label] += perf_counter() - started

    with monkeypatch.context() as mp:
        mp.setattr(native, "graph_fingerprint", observed)
        before = engine.native_execution_counter_snapshot()
        result = engine.walk("0", max_depth=5)
        after = engine.native_execution_counter_snapshot()
    assert result == GraphTraversalEngine(engine.graph).walk("0", max_depth=5)
    lookups = after["native_adjacency_lookups"] - before["native_adjacency_lookups"]
    assert lookups >= 1 and counts["owned"] == counts["caller"] > lookups
    record_testsuite_property("oi10_p6e_guard_observation", json.dumps({
        "native_adjacency_lookups": lookups, "fingerprint_calls": counts,
        "inclusive_seconds": elapsed, "finite_fixture": True,
        "timing_acceptance_threshold": None, "parity": True,
    }, sort_keys=True))


@pytest.mark.parametrize("target", ["caller", "owned", "native"])
def test_networkx_mutation_guards_remain_reachable(target):
    from audit_engine.semantic_audit.graph.backend import networkx_traversal as native
    caller = _fixture()
    engine = native.NetworkXGraphTraversalEngine(caller)
    if target == "caller":
        caller.nodes[0].attributes["nested"].append("mutated")
    elif target == "owned":
        engine.graph.nodes[0].attributes["nested"].append("mutated")
    else:
        engine.native_graph.nodes["0"]["entity_type"] = "mutated"
    with pytest.raises(native.BackendProjectionError):
        engine.walk("0", max_depth=5)
