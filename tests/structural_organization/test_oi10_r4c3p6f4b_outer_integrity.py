"""P6f.4b: outer guard refinement against the exact pre-integration engine."""
import ast
import copy
import hashlib
from pathlib import Path
import random
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import engine as outer, identity
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
from graph_engine.model import snapshot_integrity as neutral
import test_f2b6_cumulative_extraction_gate as history

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / history.R4_2A_ENGINE_PATH
BACKENDS = ("reference", "networkx")


def old_engine():
    # Offline exact historical bytes, not a reconstruction of intended behavior.
    raw = history.p6f4b_inverse_engine(ENGINE.read_bytes())
    module = ModuleType("audit_engine.semantic_audit.graph.analysis._p6f4b_baseline")
    module.__package__ = outer.__package__
    exec(compile(raw, str(ENGINE), "exec"), module.__dict__)
    return module


def graph():
    return SemanticGraph(
        [SemanticNode(str(i), "T", {"nested": [1, True, -0.0, {"a": "é", "b": i}]},
                      {"tags": ["x"]}) for i in range(6)],
        [SemanticEdge(str(i), str(i+1), "R", {"value": i}) for i in range(5)]
        + [SemanticEdge("0", "0", "R"), SemanticEdge("0", "1", "R", {"value": 0})])


def query():
    return GraphQuery("p6f4b", QueryType.STRUCTURAL, ("0",),
                      {"direction": "outgoing", "relation_types": ("R",), "max_depth": 1})


def test_exact_engine_migration(record_testsuite_property):
    raw = ENGINE.read_bytes()
    restored = history.p6f4b_inverse_engine(raw)
    assert history.blob_id(restored) == history.R4_2A_CURRENT_ENGINE_BLOB
    # The older lifecycle migration remains independently executable.
    assert history.blob_id(history.r4_2a_inverse_engine(raw)) == history.R4_2A_HISTORICAL_ENGINE_BLOB
    record_testsuite_property("p6f4b_exact_engine_inverse", history.blob_id(restored))


@pytest.mark.parametrize("target", ["manifest", "source"])
def test_migration_tampering_refused(target):
    raw = ENGINE.read_bytes()
    manifest = (ROOT / history.P6F4B_ENGINE_MIGRATION).read_bytes()
    if target == "source":
        raw += b" "
    else:
        manifest += b" "
    with pytest.raises(AssertionError):
        history.p6f4b_inverse_engine(raw, manifest)


def test_control_flow_and_neutral_dependency():
    raw = ENGINE.read_bytes()
    old = history.p6f4b_inverse_engine(raw)
    # Original execute and close methods are byte-for-byte identical; all
    # dispatch, validation, metadata, counters, result and publication preserved.
    assert raw[raw.index(b"    def execute("):] == old[old.index(b"    def execute("):]
    assert raw[raw.index(b"    def close("):raw.index(b"    def _assert_snapshot_unchanged(")] == (
        old[old.index(b"    def close("):old.index(b"    def _assert_snapshot_unchanged(")])
    cls = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef)
               and n.name == "GraphAnalysisEngine")
    guard = next(n for n in cls.body if isinstance(n, ast.FunctionDef)
                 and n.name == "_assert_snapshot_unchanged")
    assert len(guard.body) == 3 and isinstance(guard.body[0], ast.Assign)
    for branch, role in zip(guard.body[1:], ("graph", "_caller_graph")):
        assert isinstance(branch, ast.If) and isinstance(branch.test, ast.BoolOp)
        assert isinstance(branch.test.op, ast.And) and len(branch.test.values) == 2
        assert ast.unparse(branch.test.values[0]) == (
            f"not _p6f4b_matches(self.{role}, captured, self._source_fingerprint)")
        assert ast.unparse(branch.test.values[1]) == (
            f"graph_fingerprint(self.{role}) != self._source_fingerprint")
        assert len(branch.body) == 1 and isinstance(branch.body[0], ast.Raise)
    assert not any(isinstance(n, ast.ImportFrom) and n.module
                   and n.module.split(".")[0] in {"networkx", "scipy", "igraph", "graph_tool"}
                   for n in ast.walk(ast.parse(raw)))
    assert outer._snapshot_integrity is neutral


@pytest.mark.parametrize("backend", BACKENDS)
@pytest.mark.parametrize("seed", range(4))
def test_result_differential(backend, seed):
    g = graph()
    rng = random.Random(seed)
    for node in g.nodes:
        node.attributes["extra"] = [copy.deepcopy(rng.choice([None, True, 1, 1.0, -0.0, "α", {}]))
                                    for _ in range(4)]
    legacy = old_engine().GraphAnalysisEngine(copy.deepcopy(g), traversal_backend=backend)
    current = outer.GraphAnalysisEngine(copy.deepcopy(g), traversal_backend=backend)
    try:
        assert current._p6f4b_witness is not None
        assert current.execute(query()).to_dict() == legacy.execute(query()).to_dict()
        assert len(current.memory) == len(legacy.memory) == 1
        assert current.graph.to_dict() == legacy.graph.to_dict()
    finally:
        current.close()
        legacy.close()


@pytest.mark.parametrize("backend", BACKENDS)
def test_all_reached_roles_use_exact_witness(backend, monkeypatch, record_testsuite_property):
    caller = graph()
    engine = outer.GraphAnalysisEngine(caller, traversal_backend=backend)
    original = outer._p6f4b_matches
    observations = []
    def observe(g, captured, expected):
        hit = original(g, captured, expected)
        observations.append(("owned" if g is engine.graph else "caller", hit))
        return hit
    monkeypatch.setattr(outer, "_p6f4b_matches", observe)
    try:
        engine.execute(query())
        assert observations == [("owned", True), ("caller", True)] * 3
        assert len(engine.memory) == 1
        record_testsuite_property("p6f4b_exact_outer_hits_" + backend, "6/6")
    finally:
        engine.close()


@pytest.mark.parametrize("backend", BACKENDS)
@pytest.mark.parametrize("boundary", ["before_analysis", "after_analysis", "before_publish"])
@pytest.mark.parametrize("role", ["caller", "owned"])
def test_reached_mutation_refuses_publication(backend, boundary, role, monkeypatch):
    caller = graph()
    engine = outer.GraphAnalysisEngine(caller, traversal_backend=backend)
    target = caller if role == "caller" else engine.graph
    reached = []
    def mutate():
        target.nodes[-1].metadata["tags"].append("drift")
        reached.append(True)
    if boundary == "before_analysis":
        mutate()
    elif boundary == "after_analysis":
        analyzer = engine._analyzers[QueryType.STRUCTURAL]
        original = analyzer.analyze
        def analyze(q):
            result = original(q)
            mutate()
            return result
        monkeypatch.setattr(analyzer, "analyze", analyze)
    else:
        original = engine.traversal_engine.result_metadata
        def metadata():
            result = original()
            mutate()
            return result
        monkeypatch.setattr(engine.traversal_engine, "result_metadata", metadata)
    code = "canonical_graph_changed" if role == "caller" else "canonical_snapshot_changed"
    try:
        with pytest.raises(RuntimeError, match=f"^{code}:{boundary}$"):
            engine.execute(query())
        assert reached == [True] and len(engine.memory) == 0
    finally:
        engine.close()


@pytest.mark.parametrize("backend", BACKENDS)
def test_owned_first_and_validation_order(backend):
    caller = graph()
    engine = outer.GraphAnalysisEngine(caller, traversal_backend=backend)
    caller.nodes[0].attributes["nested"][0] = 100
    engine.graph.nodes[0].attributes["nested"][0] = 200
    try:
        with pytest.raises(RuntimeError, match="^canonical_snapshot_changed:before_analysis$"):
            engine.execute(None)
        assert len(engine.memory) == 0
    finally:
        engine.close()


@pytest.mark.parametrize("role", ["caller", "owned"])
def test_reorder_is_legacy_equivalent(role, monkeypatch):
    caller = graph()
    engine = outer.GraphAnalysisEngine(caller)
    target = caller if role == "caller" else engine.graph
    target.nodes.reverse()
    target.edges.reverse()
    assert identity.graph_fingerprint(target) == engine._source_fingerprint
    assert not outer._p6f4b_matches(target, engine._p6f4b_witness, engine._source_fingerprint)
    assert engine._assert_snapshot_unchanged("reorder") is None


@pytest.mark.parametrize("value", [True, 1.0])
def test_numeric_type_mutation(value):
    engine = outer.GraphAnalysisEngine(graph())
    engine.graph.nodes[0].attributes["nested"][0] = value
    with pytest.raises(RuntimeError, match="^canonical_snapshot_changed:typed$"):
        engine._assert_snapshot_unchanged("typed")


def test_signed_zero_mutation():
    engine = outer.GraphAnalysisEngine(graph())
    engine.graph.nodes[0].attributes["nested"][2] = 0.0
    with pytest.raises(RuntimeError, match="^canonical_snapshot_changed:typed$"):
        engine._assert_snapshot_unchanged("typed")


class IntSubclass(int):
    pass


@pytest.mark.parametrize("kind", ["tuple", "nan", "inf", "numeric_key", "subclass",
                                 "graph_subclass", "record_subclass"])
def test_unsupported_payload_uses_live_legacy_guard(kind, monkeypatch):
    g = graph()
    if kind == "graph_subclass":
        class Derived(SemanticGraph):
            pass
        g = Derived(g.nodes, g.edges)
    elif kind == "record_subclass":
        class DerivedNode(SemanticNode):
            pass
        g.nodes[0] = DerivedNode("0", "T")
    else:
        g.nodes[0].attributes["extra"] = {"tuple": (1,), "nan": float("nan"),
            "inf": float("inf"), "numeric_key": {1: "x"}, "subclass": IntSubclass(1)}[kind]
    baseline = old_engine().GraphAnalysisEngine(copy.deepcopy(g))
    current = outer.GraphAnalysisEngine(g)
    assert current._p6f4b_witness is None
    assert baseline._assert_snapshot_unchanged("unsupported") is None
    original = outer.graph_fingerprint
    calls = []
    def spy(value):
        calls.append(value)
        return original(value)
    monkeypatch.setattr(outer, "graph_fingerprint", spy)
    assert current._assert_snapshot_unchanged("unsupported") is None
    assert len(calls) == 2 and calls[0] is current.graph and calls[1] is g


@pytest.mark.parametrize("binding", ["local", "canonical_json", "sort_records", "deterministic_id",
                                    "to_dict", "json_dumps", "sha256"])
def test_original_live_error_is_not_swallowed(binding, monkeypatch):
    engine = outer.GraphAnalysisEngine(graph())
    assert engine._p6f4b_witness is not None
    marker = RuntimeError("live original reached")
    calls = []
    def fail(*args, **kwargs):
        calls.append(True)
        raise marker
    module, name = {
        "local": (outer, "graph_fingerprint"), "canonical_json": (identity, "_canonical_json"),
        "sort_records": (identity, "_sort_graph_records"), "deterministic_id": (identity, "deterministic_id"),
        "to_dict": (SemanticGraph, "to_dict"), "json_dumps": (identity.json, "dumps"),
        "sha256": (identity.hashlib, "sha256"),
    }[binding]
    with monkeypatch.context() as m:
        m.setattr(module, name, fail)
        with pytest.raises(RuntimeError) as caught:
            engine._assert_snapshot_unchanged("binding")
    assert caught.value is marker and calls == [True]


@pytest.mark.parametrize("error_type", [ValueError, TypeError, RuntimeError, MemoryError])
def test_optional_capture_failure_preserves_constructor(error_type, monkeypatch):
    def fail(*args):
        raise error_type("optimization only")
    monkeypatch.setattr(outer, "_p6f4b_capture", fail)
    caller = graph()
    engine = outer.GraphAnalysisEngine(caller)
    assert engine._p6f4b_witness is None
    original = outer.graph_fingerprint
    calls = []
    def spy(value):
        calls.append(value)
        return original(value)
    monkeypatch.setattr(outer, "graph_fingerprint", spy)
    engine._assert_snapshot_unchanged("capture")
    assert len(calls) == 2 and calls[0] is engine.graph and calls[1] is caller


@pytest.mark.parametrize("stage", ["initial_fingerprint", "deepcopy", "invalid_backend", "analyzer"])
def test_original_constructor_failure_precedes_capture(stage, monkeypatch):
    marker = RuntimeError(stage)
    capture = Mock(side_effect=AssertionError("capture must not run"))
    monkeypatch.setattr(outer, "_p6f4b_capture", capture)
    def fail(*args, **kwargs):
        raise marker
    if stage == "initial_fingerprint":
        monkeypatch.setattr(outer, "graph_fingerprint", fail)
    elif stage == "deepcopy":
        monkeypatch.setattr(outer.copy, "deepcopy", fail)
    elif stage == "invalid_backend":
        with pytest.raises(ValueError, match="Unsupported semantic graph traversal backend"):
            outer.GraphAnalysisEngine(graph(), traversal_backend="unknown")
        capture.assert_not_called()
        return
    else:
        traversal = SimpleNamespace(graph=graph(), close=Mock())
        monkeypatch.setattr(outer, "_create_traversal_engine", lambda *a, **k: traversal)
        monkeypatch.setattr(outer, "StructuralAnalyzer", fail)
    with pytest.raises(RuntimeError) as caught:
        outer.GraphAnalysisEngine(graph())
    assert caught.value is marker
    capture.assert_not_called()
    if stage == "analyzer":
        traversal.close.assert_called_once_with()


def test_patched_binding_at_construction_is_not_blessed(monkeypatch):
    caller = graph()
    original = outer.graph_fingerprint
    calls = []
    def spy(value):
        calls.append(value)
        return original(value)
    monkeypatch.setattr(outer, "graph_fingerprint", spy)
    engine = outer.GraphAnalysisEngine(caller)
    assert len(calls) == 1 and calls[0] is caller
    assert engine._p6f4b_witness is None
    engine._assert_snapshot_unchanged("patched")
    assert len(calls) == 3 and calls[1] is engine.graph and calls[2] is caller


def test_cyclic_initial_payload_keeps_original_exception(monkeypatch):
    g = graph()
    cyclic = []
    cyclic.append(cyclic)
    g.nodes[0].attributes["extra"] = cyclic
    capture = Mock(side_effect=AssertionError("capture must not run"))
    monkeypatch.setattr(outer, "_p6f4b_capture", capture)
    with pytest.raises(ValueError) as before:
        old_engine().GraphAnalysisEngine(g)
    with pytest.raises(ValueError) as after:
        outer.GraphAnalysisEngine(g)
    assert str(before.value) == str(after.value)
    capture.assert_not_called()


def test_custom_projection_no_extra_calls():
    calls = []
    class Derived(SemanticGraph):
        def to_dict(self):
            calls.append(self)
            return super().to_dict()
    base = graph()
    caller = Derived(base.nodes, base.edges)
    baseline = old_engine().GraphAnalysisEngine(caller)
    assert len(calls) == 1
    calls.clear()
    current = outer.GraphAnalysisEngine(caller)
    assert len(calls) == 1 and current._p6f4b_witness is None
    current._assert_snapshot_unchanged("custom")
    assert len(calls) == 3
