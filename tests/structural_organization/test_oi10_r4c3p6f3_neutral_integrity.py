"""P6f.3: neutral extraction, exact inverse, live fallback and reached faults."""
import ast
import copy
import hashlib
import json
from pathlib import Path
import random

import pytest

from graph_engine.model import snapshot_integrity as neutral
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import identity
from audit_engine.semantic_audit.graph.backend import networkx_traversal as nx
from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
from audit_engine.semantic_audit.graph.queries.models import GraphQuery, QueryType
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = "audit_engine/semantic_audit/graph/backend/networkx_traversal.py"
PIN = "tests/structural_organization/test_f2k6b2e_production_u.py"
PRIOR_TEST = "tests/structural_organization/test_oi10_r4c3p6e3_snapshot_witness.py"
NEUTRAL = "graph_engine/model/snapshot_integrity.py"
MANIFEST = "docs/audit-engine/regression-campaign/p6f3-source-migration.json"
MANIFEST_HASH = "5461747e471826d763cbceb3720b7d71f2a2bf4b45501f21cf8f2445a9a017ee"
HISTORICAL = {
    RUNTIME: "33270448bc6e173973cecbe708b127ac7b3b2d7b3723215a973e54c57b130fe3",
    PIN: "f1c4c256d6e29169502754c8087d34879c714f6ba8c45b0daa22463be6c80c22",
    PRIOR_TEST: "f79fe964be0b3b5b07b446616548cfdf7d60101539294d5d0d80934f8101b919",
}
NEUTRAL_HASH = "8413251cb74b3b585d7282ae15637ad73c38d06df214e296acbf575344a126e3"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def replace_once(raw, old, new):
    assert raw.count(old) == 1
    return raw.replace(old, new, 1)


def reconstruct(raw_manifest, current):
    assert digest(raw_manifest) == MANIFEST_HASH
    manifest = json.loads(raw_manifest)
    assert manifest["schema"] == "oi10-p6f3-source-migration/v1"
    assert manifest["historical_commit"] == "e469dd8852667f641d34505a0e0214af4ad576ed"
    assert manifest["neutral_path"] == NEUTRAL and manifest["neutral_sha256"] == NEUTRAL_HASH
    records = manifest["records"]
    assert len(records) == 3 and {row["path"] for row in records} == set(HISTORICAL)
    assert set(current) == set(HISTORICAL)
    # P6f.4c explicitly reconstructs the exact intermediate U qualification
    # source before the original P6f.3 inverse; its old manifest is unchanged.
    from test_oi10_r4c3p6f4c_native_integrity import inverse_source
    import test_f2b6_cumulative_extraction_gate as ledger
    current = dict(current)
    assert current[RUNTIME] == (ROOT / RUNTIME).read_bytes()
    current[RUNTIME] = ledger.p10_2k_prior(RUNTIME)
    current[PIN] = inverse_source(PIN, current[PIN])
    restored = {}
    for row in records:
        path = row["path"]
        raw = current[path]
        assert digest(raw) == row["new_sha256"]
        assert row["old_sha256"] == HISTORICAL[path]
        for edit in reversed(row["edits"]):
            raw = replace_once(raw, edit["new"].encode(), edit["old"].encode())
        assert digest(raw) == HISTORICAL[path]
        restored[path] = raw
        for edit in row["edits"]:
            raw = replace_once(raw, edit["old"].encode(), edit["new"].encode())
        assert raw == current[path]
    return restored


def historical_sources():
    restored = reconstruct((ROOT / MANIFEST).read_bytes(),
                           {p: (ROOT / p).read_bytes() for p in HISTORICAL})
    return restored[RUNTIME], restored[PIN]


def functions(raw):
    return {n.name: n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)}


def test_migration_and_unchanged_boundary_class(record_testsuite_property):
    restored = reconstruct((ROOT / MANIFEST).read_bytes(),
                           {p: (ROOT / p).read_bytes() for p in HISTORICAL})
    import test_f2b6_cumulative_extraction_gate as ledger
    old, new = restored[RUNTIME], ledger.p10_2k_prior(RUNTIME)
    marker = b"class NetworkXGraphTraversalEngine"
    assert old[old.index(marker):] == new[new.index(marker):]
    assert digest((ROOT / NEUTRAL).read_bytes()) == NEUTRAL_HASH
    # The complete older gate is retained, except the two authorized reads.
    current = (ROOT / PRIOR_TEST).read_bytes()
    assert b"raw, historical_pin = historical_sources()" in current
    assert b"pin = historical_pin" in current
    record_testsuite_property("oi10_p6f3_exact_inverse", json.dumps({
        "historical_sha256": HISTORICAL, "neutral_sha256": NEUTRAL_HASH,
        "runtime_class_bytes_unchanged": True, "exact_bidirectional": True}, sort_keys=True))


@pytest.mark.parametrize("target", ["manifest", RUNTIME, PIN, PRIOR_TEST])
def test_migration_tampering_refused(target):
    raw = (ROOT / MANIFEST).read_bytes()
    current = {p: (ROOT / p).read_bytes() for p in HISTORICAL}
    if target == "manifest":
        raw += b" "
    else:
        current[target] += b" "
    with pytest.raises(AssertionError):
        reconstruct(raw, current)


def test_dependency_direction_and_single_representation():
    raw = (ROOT / NEUTRAL).read_bytes()
    syntax = ast.parse(raw)
    assert not any(isinstance(n, ast.Import) for n in ast.walk(syntax))
    assert [(n.module, n.level) for n in ast.walk(syntax) if isinstance(n, ast.ImportFrom)] == [
        ("graph_engine.model.semantic_graph", 0)]
    assert set(functions(raw)) == {"plain_payload", "freeze_ordered", "equal_ordered",
                                   "capture_witness", "matches_witness"}
    assert nx._p6e_freeze is neutral.freeze_ordered
    assert nx._p6e_equal is neutral.equal_ordered
    assert nx._P6E_UNSUPPORTED is neutral.UNSUPPORTED
    prior, _ = historical_sources()
    old = functions(prior)
    now = functions(raw)
    # Exact original recursive implementation, modulo function-name relocation.
    for before, after in (("_p6e_freeze", "freeze_ordered"), ("_p6e_equal", "equal_ordered")):
        old_source = ast.unparse(old[before]).replace(before, after)
        assert ast.dump(ast.parse(old_source).body[0]) == ast.dump(now[after])


def fixture():
    return SemanticGraph(
        [SemanticNode(str(i), "T", {"nested": [1, True, -0.0, {"a": "é", "b": i}]},
                      {"tags": ["x"]}) for i in range(6)],
        [SemanticEdge(str(i), str(i+1), "R", {"value": i}) for i in range(5)])


def eager_bytes(graph):
    # Independent canonical serialization oracle, original eager tie sort.
    payload = graph.to_dict()
    def wire(value):
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"))
    payload["nodes"] = sorted(payload["nodes"],
        key=lambda n: (n["id"], n["type"], wire(n)))
    payload["edges"] = sorted(payload["edges"],
        key=lambda e: (e["source"], e["target"], e["relation"], wire(e)))
    return wire(payload).encode("utf-8")


@pytest.mark.parametrize("seed", range(16))
def test_generated_fingerprint_and_witness_differential(seed):
    rng = random.Random(seed)
    graph = fixture()
    leaves = [None, False, True, 0, 1, 1.0, -0.0, 0.0, "α", "", [], {}]
    for node in graph.nodes:
        node.attributes["random"] = [copy.deepcopy(rng.choice(leaves)) for _ in range(5)]
    graph.edges.extend([SemanticEdge("0", "0", "R", {"x": seed}),
                        SemanticEdge("0", "1", "R", {"value": 0})])
    before = eager_bytes(graph)
    expected = "graph:" + hashlib.sha256(before).hexdigest()[:32]
    assert identity.graph_fingerprint(graph) == expected
    witness = nx._p6e_capture(graph, expected)
    assert witness is not None
    assert nx._p6e_matches(copy.deepcopy(graph), witness, expected)
    rng.shuffle(graph.nodes)
    rng.shuffle(graph.edges)
    assert eager_bytes(graph) == before
    assert identity.graph_fingerprint(graph) == expected
    if nx._p6e_matches(graph, witness, expected):
        assert eager_bytes(graph) == before
    graph.nodes[0].metadata["tags"].append("different")
    assert not nx._p6e_matches(graph, witness, expected)
    assert eager_bytes(graph) != before
    assert identity.graph_fingerprint(graph) != expected


class IntSubclass(int):
    pass


@pytest.mark.parametrize("kind", ["tuple", "nan", "inf", "numeric_key", "subclass",
                                 "cyclic", "graph_subclass", "record_subclass"])
def test_unsupported_capture_keeps_legacy_disposition(kind):
    graph = fixture()
    if kind == "graph_subclass":
        class DerivedGraph(SemanticGraph):
            pass
        graph = DerivedGraph(graph.nodes, graph.edges)
    elif kind == "record_subclass":
        class DerivedNode(SemanticNode):
            pass
        graph.nodes[0] = DerivedNode("0", "T")
    else:
        values = {"tuple": (1,), "nan": float("nan"), "inf": float("inf"),
                  "numeric_key": {1: "x"}, "subclass": IntSubclass(1)}
        if kind == "cyclic":
            value = []
            value.append(value)
        else:
            value = values[kind]
        graph.nodes[0].attributes["value"] = value
    if kind == "cyclic":
        with pytest.raises(ValueError):
            identity.graph_fingerprint(graph)
        assert nx._p6e_capture(graph, "not-a-digest") is None
    else:
        expected = identity.graph_fingerprint(graph)
        assert nx._p6e_capture(graph, expected) is None
        assert not nx._p6e_matches(graph, None, expected)


@pytest.mark.parametrize("binding", ["native_alias", "canonical_json", "sort_records",
                                      "deterministic_id", "to_dict"])
def test_live_fallback_exception_and_owned_first(binding, monkeypatch):
    engine = nx.NetworkXGraphTraversalEngine(fixture())
    marker = RuntimeError("live original reached")
    reached = []
    def fail(*args, **kwargs):
        reached.append(True)
        raise marker
    if binding == "native_alias":
        monkeypatch.setattr(nx, "graph_fingerprint", fail)
    elif binding == "to_dict":
        monkeypatch.setattr(SemanticGraph, "to_dict", fail)
    else:
        name = {"canonical_json": "_canonical_json", "sort_records": "_sort_graph_records",
                "deterministic_id": "deterministic_id"}[binding]
        monkeypatch.setattr(identity, name, fail)
    with pytest.raises(RuntimeError) as error:
        engine._assert_source_unchanged("caller_changed")
    assert error.value is marker and len(reached) == 1


def test_owned_first_when_both_changed():
    caller = fixture()
    engine = nx.NetworkXGraphTraversalEngine(caller)
    caller.nodes[0].attributes["nested"][0] = 100
    engine.graph.nodes[0].attributes["nested"][0] = 200
    with pytest.raises(nx.BackendProjectionError, match="^canonical_snapshot_changed$"):
        engine._assert_source_unchanged("caller_changed")


@pytest.mark.parametrize("target", ["caller", "owned", "native_off_neighborhood"])
def test_reached_context_boundary_refuses_mutation(target, monkeypatch):
    caller = fixture()
    engine = nx.NetworkXGraphTraversalEngine(caller)
    original = engine.adapter.iter_adjacent_edge_occurrences
    reached = []
    def mutate(*args, **kwargs):
        rows = list(original(*args, **kwargs))
        if target == "native_off_neighborhood":
            engine.native_graph.nodes["5"]["entity_type"] = "changed"
        else:
            graph = caller if target == "caller" else engine.graph
            graph.nodes[-1].metadata["tags"].append("changed")
        reached.append(True)
        return rows
    monkeypatch.setattr(engine.adapter, "iter_adjacent_edge_occurrences", mutate)
    with pytest.raises(nx.BackendProjectionError):
        engine.context_edges("0", direction=TraversalDirection.OUTGOING, operation="p6f3")
    counters = engine.runtime_report()["context_operation_telemetry"]["p6f3"]
    assert reached and counters["adjacency_queries_failed"] == 1
    assert counters["adjacency_queries_succeeded"] == 0


@pytest.mark.parametrize("target", ["caller", "owned"])
def test_outer_before_publish_refuses_reached_metadata_mutation(target, monkeypatch):
    caller = fixture()
    engine = GraphAnalysisEngine(caller, traversal_backend="networkx")
    query = GraphQuery("p6f3-publish", QueryType.STRUCTURAL, ("0",),
                       {"direction": "outgoing", "relation_types": ("R",), "max_depth": 1})
    original = engine.traversal_engine.result_metadata
    reached = []
    def mutate():
        result = original()
        graph = caller if target == "caller" else engine.graph
        graph.nodes[-1].metadata["tags"].append("late")
        reached.append(True)
        return result
    monkeypatch.setattr(engine.traversal_engine, "result_metadata", mutate)
    code = "canonical_graph_changed" if target == "caller" else "canonical_snapshot_changed"
    with pytest.raises(RuntimeError, match="^" + code + ":before_publish$"):
        engine.execute(query)
    assert reached and len(engine.memory) == 0
