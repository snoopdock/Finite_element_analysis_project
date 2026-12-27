"""P6f.4c: exact general-native source refinement and independent legacy oracle."""
import ast
import copy
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import subprocess
from types import ModuleType, SimpleNamespace

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import identity, traversal
from audit_engine.semantic_audit.graph.backend import adapter_traversal as native
from graph_engine.model import snapshot_integrity as neutral

ROOT = Path(__file__).resolve().parents[2]
ADAPTER = "audit_engine/semantic_audit/graph/backend/adapter_traversal.py"
U = "tests/structural_organization/test_f2k6b2e_production_u.py"
NEUTRAL_TEST = "tests/structural_organization/test_oi10_r4c3p6f3_neutral_integrity.py"
MANIFEST = "docs/audit-engine/regression-campaign/p6f4c-adapter-migration.json"
MANIFEST_BLOB = "441cc17bbf312daa0396f5e5fd683b9d1c27f2a3"
MANIFEST_SHA256 = "8a4b647c78f9db6946f0f26a383d999fcc50b0c6fbf8ea673baee4ff0840b53f"
BASE = "d6c9516a20b95d59a6cd0c4260fc66102545285d"
BASE_TREE = "8f43bb163adb89180a473c69cfa108bdc759fd23"
PINS = {
    ADAPTER: (
        "2bb6f60d2bf95de788bbd1da74fb52d0c6fa5002", "b004a3671501be2e4a8a39841a22eea3588e5fc9",
        "07291bdf723ac8ab64da143ce014a512f335650fa9f82a252afcc9c3f09c606f",
        "1b569e6e93b480400a0200cf2491b2a147681cee1376d88faf975ae1909a7301", 4,
    ),
    U: (
        "0501fd7f92ecdb6d8e3eb3c1a02decbf9c7e96d6", "7f5f8d93a4ebbbb6ab430878b644710ffe054777",
        "bd7cc77a4d8e728d0c64aebdc55d668d05721d587e6548c1805eda48b014a34f",
        "f8306bbee393d6039655a5ede15fb180399218dc42a1b5dbf4b074baa9836308", 4,
    ),
    NEUTRAL_TEST: (
        "61dd683d2eff3b8ef214e9b1b449263aee9e12bb", "c7d09aa2f507789070bc3379e316f46029693603",
        "3449894e63a1b9ff4346890aaa232b54a10987cae96ec3b0b1fea14118e8e5bc",
        "6d382f66108a0fb89851df9933b0a5b091788bd448b00fcf636d1d5d3249e3f9", 1,
    ),
}
REAL = ("scipy", "igraph")
PROTOCOL = (("graph-tool", False), ("snap", True), ("snap", False))


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def replace_once(raw, old, new):
    assert old != new and raw.count(old) == 1
    return raw.replace(old, new, 1)


def inverse_source(path, raw, manifest_raw=None):
    """Check current and intermediate byte identities, exact inverse and forward."""
    if path in (U, NEUTRAL_TEST):
        import test_f2b6_cumulative_extraction_gate as ledger
        assert raw == (ROOT / path).read_bytes()
        raw = ledger.p10_2k1_prior(path)
    if path == ADAPTER and blob(raw) == "cfeddb02eb7af30256ad231b242d7ff8ec999716":
        import test_f2b6_cumulative_extraction_gate as ledger
        assert raw == (ROOT / path).read_bytes()
        raw = ledger.p10_2k_prior(path)
    if manifest_raw is None:
        manifest_raw = (ROOT / MANIFEST).read_bytes()
    assert blob(manifest_raw) == MANIFEST_BLOB and sha(manifest_raw) == MANIFEST_SHA256
    doc = json.loads(manifest_raw)
    assert doc["schema"] == "oi10-p6f4c-adapter-and-consumer-migration/v1"
    assert (doc["historical_commit"], doc["historical_tree"]) == (BASE, BASE_TREE)
    assert len(doc["records"]) == 3 and {row["path"] for row in doc["records"]} == set(PINS)
    row = next(r for r in doc["records"] if r["path"] == path)
    old_blob, new_blob, old_sha, new_sha, count = PINS[path]
    assert (row["historical_blob"], row["current_blob"], row["historical_sha256"],
            row["current_sha256"], len(row["edits"])) == (old_blob, new_blob, old_sha, new_sha, count)
    assert blob(raw) == new_blob and sha(raw) == new_sha
    restored = raw
    for edit in reversed(row["edits"]):
        restored = replace_once(restored, edit["new"].encode(), edit["old"].encode())
    assert blob(restored) == old_blob and sha(restored) == old_sha
    forward = restored
    for edit in row["edits"]:
        forward = replace_once(forward, edit["old"].encode(), edit["new"].encode())
    assert forward == raw
    return restored


def test_exact_migrations(record_testsuite_property):
    for path in (*PINS, MANIFEST):
        raw = (ROOT / path).read_bytes()
        assert raw == subprocess.check_output(["git", "show", "HEAD:" + path], cwd=ROOT)
        if path in PINS:
            inverse_source(path, raw)
    # The original SOURCE literal remains in the new qualification module,
    # separate from the current effective identity used for checkout/wheel.
    def original_source(raw):
        return next(ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
                    if isinstance(n, ast.Assign) and isinstance(n.value, ast.Dict)
                    and any(isinstance(t, ast.Name) and t.id == "SOURCE" for t in n.targets))
    raw = (ROOT / U).read_bytes()
    assert original_source(raw) == original_source(inverse_source(U, raw))
    record_testsuite_property("p6f4c_exact_source_chain", json.dumps({
        "predecessor": BASE, "predecessor_tree": BASE_TREE,
        "pins": PINS, "forward_inverse": True, "old_source_literal_preserved": True,
    }, sort_keys=True))


@pytest.mark.parametrize("target", [MANIFEST, *PINS])
def test_migration_refuses_tampering(target):
    raw = (ROOT / MANIFEST).read_bytes()
    path = ADAPTER if target == MANIFEST else target
    source = (ROOT / path).read_bytes()
    if target == MANIFEST:
        raw += b" "
    else:
        source += b" "
    with pytest.raises(AssertionError):
        inverse_source(path, source, raw)


def methods(raw):
    cls = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef)
               and n.name == "NativeAdapterGraphTraversalEngine")
    return {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}


def test_static_boundary_and_dependency_contract():
    raw = (ROOT / ADAPTER).read_bytes()
    import test_f2b6_cumulative_extraction_gate as ledger
    assert blob(raw) == ledger.p10_2k_manifest()["after"][ADAPTER]
    raw = ledger.p10_2k_prior(ADAPTER)
    old = inverse_source(ADAPTER, raw)
    before, after = methods(old), methods(raw)
    assert before.keys() == after.keys()
    for name in before.keys() - {"__init__", "_assert_source_unchanged"}:
        assert ast.dump(before[name]) == ast.dump(after[name]), name
    # In particular, retain every native projection, parity, local-adjacency,
    # counter and cleanup statement; only the source guard is refined.
    assert raw[raw.index(b"    def _build_adjacency("):] == old[old.index(b"    def _build_adjacency("):]
    constructor = ast.unparse(after["__init__"])
    assert constructor.index("self._build_adjacency()") < constructor.index("_p6f4c_capture(")
    assert constructor.index("if backend_name not in") < constructor.index("graph_fingerprint(graph)")
    guard = after["_assert_source_unchanged"]
    assert len(guard.body) == 3 and isinstance(guard.body[0], ast.Assign)
    for branch, role in zip(guard.body[1:], ("graph", "_caller_graph")):
        assert isinstance(branch.test, ast.BoolOp) and isinstance(branch.test.op, ast.And)
        assert [ast.unparse(x) for x in branch.test.values] == [
            f"not _p6f4c_matches(self.{role}, captured, self._source_fingerprint)",
            f"graph_fingerprint(self.{role}) != self._source_fingerprint"]
        assert len(branch.body) == 1 and isinstance(branch.body[0], ast.Raise)
    assert native._snapshot_integrity is neutral
    assert not any(isinstance(n, ast.ImportFrom) and n.module
                   and ("networkx" in n.module or n.module.split(".")[0] in
                        {"scipy", "igraph", "graph_tool", "snap"})
                   for n in ast.walk(ast.parse(raw)))


@contextmanager
def historical_native():
    # Execute exact independently reconstructed bytes. The old class registers
    # its actual binding policy, so the differential is not a legacy-path overlay.
    module = ModuleType(native.__package__ + "._p6f4c_baseline")
    module.__package__ = native.__package__
    expected = traversal._binding_policy.expected
    previous = dict(expected)
    try:
        exec(compile(inverse_source(ADAPTER, (ROOT / ADAPTER).read_bytes()),
                     str(ROOT / ADAPTER), "exec"), module.__dict__)
        assert module.NativeAdapterGraphTraversalEngine in expected
        yield module
    finally:
        expected.clear()
        expected.update(previous)


def graph(seed=0):
    return SemanticGraph(
        [SemanticNode(str(i), "T", {"nested": [1, True, -0.0, {"b": i, "a": "é"}]},
                      {"tags": ["stable"]}) for i in range(6)],
        [SemanticEdge("0", "0", "R"), SemanticEdge("0", "1", "R", {"value": seed}),
         SemanticEdge("0", "1", "R", {"value": seed}), SemanticEdge("1", "2", "R"),
         SemanticEdge("2", "0", "S"), SemanticEdge("4", "5", "R")])


def walk(engine, seed=0):
    return engine.walk("0", direction="both", relation_types=("R", "S"),
                       max_depth=2, max_steps=3 if seed else 20, max_visited_nodes=4)


@pytest.mark.parametrize("backend", REAL)
@pytest.mark.parametrize("parity", [True, False])
@pytest.mark.parametrize("seed", [0, 1])
def test_real_native_differential(backend, parity, seed, record_testsuite_property):
    with historical_native() as old:
        prior = old.NativeAdapterGraphTraversalEngine(graph(seed), backend, verify_parity=parity)
        try:
            current = native.NativeAdapterGraphTraversalEngine(graph(seed), backend, verify_parity=parity)
            try:
                assert current._p6f4c_witness is not None
                assert walk(current, seed) == walk(prior, seed)
                assert current.result_metadata() == prior.result_metadata()
                assert current._metrics == prior._metrics
                counters = current.native_execution_counter_snapshot()
                assert counters == prior.native_execution_counter_snapshot()
                assert counters["native_adjacency_lookups"] > 0
                assert counters["parity_verified_queries"] == int(parity)
                record_testsuite_property("p6f4c_real_" + backend + "_" + str(parity) + "_" + str(seed),
                                          json.dumps(counters, sort_keys=True))
            finally:
                current.close()
        finally:
            prior.close()


@pytest.mark.parametrize("backend", REAL)
@pytest.mark.parametrize("parity", [True, False])
def test_all_reached_source_roles(backend, parity, monkeypatch, record_testsuite_property):
    caller = graph()
    original = native._p6f4c_matches
    observations = []
    def observe(g, captured, expected):
        hit = original(g, captured, expected)
        observations.append(("caller" if g is caller else "owned", hit))
        return hit
    monkeypatch.setattr(native, "_p6f4c_matches", observe)
    engine = native.NativeAdapterGraphTraversalEngine(caller, backend, verify_parity=parity)
    try:
        assert observations == [("owned", False), ("caller", False)] * 2
        observations.clear()
        walk(engine)
        # A1,A2,A3,A5,A6 conditional,A7 (two),A8; A4 is not a source guard.
        assert observations == [("owned", True), ("caller", True)] * (8 if parity else 7)
        record_testsuite_property("p6f4c_reached_" + backend + "_" + str(parity),
                                  json.dumps({"initial_live_roles": 4, "walk_hits": len(observations)}))
    finally:
        engine.close()


class ProtocolFixture:
    """Explicit projection/worker protocol double, not a native library claim."""
    def __init__(self, source, isolated=False, fail_export=False):
        self.payload = native.make_projection(source)
        self.is_isolated_worker = isolated
        self.fail_export = fail_export
        self.closed = 0
        self.events = []

    def export(self):
        self.events.append("export")
        if self.fail_export:
            raise RuntimeError("export fixture")
        return object()

    def refresh_native_audit(self):
        self.events.append("refresh")

    def iter_native_nodes(self):
        self.events.append("nodes")
        return copy.deepcopy(self.payload.nodes)

    def iter_native_edges(self):
        self.events.append("edges")
        return copy.deepcopy(self.payload.edges)

    def iter_adjacent_edge_occurrences(self, node_id, direction):
        self.events.append("local")
        value = getattr(direction, "value", direction)
        return [SimpleNamespace(occurrence_id=e["occurrence"], source_id=e["source"],
                                target_id=e["target"], relation_type=e["relation"],
                                attributes=copy.deepcopy(e["attributes"]),
                                metadata=copy.deepcopy(e["metadata"]))
                for e in self.payload.edges
                if ((value in ("outgoing", "both") and e["source"] == node_id)
                    or (value in ("incoming", "both") and e["target"] == node_id))]

    def close(self):
        self.closed += 1


def install_protocol(monkeypatch, modules, *, isolated=False, available=True,
                     approved=True, fail_export=False):
    created = []
    registry = SimpleNamespace(get=lambda name: {"capabilities": {
        "available": available, "semantic_traversal": approved}})
    for module in modules:
        monkeypatch.setattr(module, "create_default_registry", lambda: registry)
    def execute(self, requirements, context, *, preferred_backend=None):
        adapter = ProtocolFixture(context.graph, isolated, fail_export)
        created.append(adapter)
        return SimpleNamespace(output=adapter)
    monkeypatch.setattr(native.BackendPipeline, "execute", execute)
    return created


@pytest.mark.parametrize("backend,isolated", PROTOCOL)
@pytest.mark.parametrize("parity", [True, False])
def test_optional_protocol_differential(backend, isolated, parity, monkeypatch, record_testsuite_property):
    with historical_native() as old, monkeypatch.context() as m:
        adapters = install_protocol(m, [native, old], isolated=isolated)
        prior = old.NativeAdapterGraphTraversalEngine(graph(), backend, verify_parity=parity)
        try:
            current = native.NativeAdapterGraphTraversalEngine(graph(), backend, verify_parity=parity)
            try:
                assert current._p6f4c_witness is not None
                assert walk(current) == walk(prior)
                assert current._metrics == prior._metrics
                assert current.native_execution_counter_snapshot() == prior.native_execution_counter_snapshot()
                assert adapters[0].events == adapters[1].events
                assert ("local" in adapters[1].events) == (backend == "graph-tool" or isolated)
                record_testsuite_property("p6f4c_protocol_" + backend + "_" + str(isolated) + "_" + str(parity),
                                          "protocol_fixture_only")
            finally:
                current.close()
        finally:
            prior.close()
        assert [a.closed for a in adapters] == [1, 1]


def mutate(target):
    target.nodes[-1].metadata["tags"].append("drift")


@pytest.mark.parametrize("role", ["caller", "owned"])
@pytest.mark.parametrize("boundary,code", [
    ("A1", "before_native_query"), ("A2", "after_native_projection"),
    ("A3", "during_native_projection_read"), ("A5", "during_native_query"),
    ("A6", "during_reference_check"), ("A7before", "after_native_projection"),
    ("A7after", "during_native_projection_read"), ("A8", "after_native_query"),
])
def test_reached_source_mutation(role, boundary, code, monkeypatch, record_testsuite_property):
    caller = graph()
    engine = native.NativeAdapterGraphTraversalEngine(caller, "scipy", verify_parity=True)
    target = caller if role == "caller" else engine.graph
    reached = []
    def drift():
        mutate(target)
        reached.append(boundary)
    try:
        if boundary == "A1":
            drift()
        elif boundary in ("A2", "A7before", "A8"):
            original = engine._build_adjacency
            builds = []
            def build():
                builds.append(True)
                if (boundary == "A2" and len(builds) == 1) or (boundary == "A7before" and len(builds) == 2):
                    drift()
                result = original()
                if boundary == "A8" and len(builds) == 2:
                    drift()
                return result
            monkeypatch.setattr(engine, "_build_adjacency", build)
        elif boundary in ("A3", "A7after"):
            original = engine.adapter.iter_native_edges
            reads = []
            def edges():
                result = list(original())
                reads.append(True)
                if len(reads) == (1 if boundary == "A3" else 2):
                    drift()
                return result
            monkeypatch.setattr(engine.adapter, "iter_native_edges", edges)
        else:
            original = traversal.GraphTraversalEngine.walk
            def wrapped(receiver, *args, **kwargs):
                result = original(receiver, *args, **kwargs)
                if (boundary == "A5" and receiver is engine) or (boundary == "A6" and receiver is not engine):
                    drift()
                return result
            monkeypatch.setattr(traversal.GraphTraversalEngine, "walk", wrapped)
        error = "canonical_snapshot_changed" if role == "owned" else "canonical_graph_changed_" + code
        with pytest.raises(native.NativeAdapterProjectionError, match="^" + error + "$"):
            walk(engine)
        assert reached == [boundary]
        counters = engine.native_execution_counter_snapshot()
        assert (counters["queries_attempted"], counters["queries_succeeded"], counters["queries_failed"]) == (1, 0, 1)
        record_testsuite_property("p6f4c_mutation_" + boundary + "_" + role, error)
    finally:
        engine.close()


def test_A4_local_projection_corruption_still_refused(monkeypatch):
    engine = native.NativeAdapterGraphTraversalEngine(graph(), "scipy", verify_parity=False)
    try:
        monkeypatch.setattr(engine.adapter, "iter_adjacent_edge_occurrences",
                            lambda *args: [SimpleNamespace(occurrence_id=-1)])
        with pytest.raises(native.NativeAdapterProjectionError, match="^scipy_native_edge_occurrence_invalid$"):
            walk(engine)
        assert engine._metrics["queries_failed"] == 1 and engine._metrics["queries_succeeded"] == 0
    finally:
        engine.close()


@pytest.mark.parametrize("role", ["caller", "owned"])
@pytest.mark.parametrize("phase", ["pre", "post"])
def test_A0_initial_audit_is_live_and_closes(role, phase, monkeypatch):
    created = install_protocol(monkeypatch, [native], isolated=True)
    caller = graph()
    original = native.NativeAdapterGraphTraversalEngine._build_adjacency
    calls = []
    def capture(*args):
        calls.append(True)
        raise AssertionError("capture must not precede initial audit")
    monkeypatch.setattr(native, "_p6f4c_capture", capture)
    def build(engine):
        target = caller if role == "caller" else engine.graph
        if phase == "pre":
            mutate(target)
        else:
            read = engine.adapter.iter_native_edges
            def edges():
                values = read()
                mutate(target)
                return values
            monkeypatch.setattr(engine.adapter, "iter_native_edges", edges)
        return original(engine)
    monkeypatch.setattr(native.NativeAdapterGraphTraversalEngine, "_build_adjacency", build)
    error = ("canonical_snapshot_changed" if role == "owned" else
             "canonical_graph_changed_" + ("after_native_projection" if phase == "pre" else "during_native_projection_read"))
    with pytest.raises(native.NativeAdapterProjectionError, match="^" + error + "$"):
        native.NativeAdapterGraphTraversalEngine(caller, "snap")
    assert len(created) == 1 and created[0].closed == 1 and calls == []


@pytest.mark.parametrize("error_type", [ValueError, TypeError, RuntimeError, MemoryError, KeyboardInterrupt])
def test_capture_failure_disposition(error_type, monkeypatch):
    created = install_protocol(monkeypatch, [native], isolated=True)
    marker = error_type("optimization-only capture")
    def capture(*args):
        assert created[0].events == ["export", "refresh", "nodes", "edges"]
        raise marker
    monkeypatch.setattr(native, "_p6f4c_capture", capture)
    if error_type is KeyboardInterrupt:
        with pytest.raises(KeyboardInterrupt) as caught:
            native.NativeAdapterGraphTraversalEngine(graph(), "snap")
        assert caught.value is marker and created[0].closed == 1
    else:
        engine = native.NativeAdapterGraphTraversalEngine(graph(), "snap")
        try:
            assert engine._p6f4c_witness is None and created[0].closed == 0
            assert engine._assert_source_unchanged("fallback") is None
            mutate(engine.graph)
            with pytest.raises(native.NativeAdapterProjectionError, match="^canonical_snapshot_changed$"):
                engine._assert_source_unchanged("fallback")
        finally:
            engine.close()
        assert created[0].closed == 1


@pytest.mark.parametrize("stage", ["invalid", "digest", "clone", "unavailable", "unapproved", "export"])
def test_constructor_failure_precedes_capture(stage, monkeypatch):
    created = install_protocol(monkeypatch, [native], available=stage != "unavailable",
                               approved=stage != "unapproved", fail_export=stage == "export")
    calls = []
    marker = RuntimeError("prior operation")
    def capture(*args):
        calls.append(True)
    def fail(*args):
        raise marker
    monkeypatch.setattr(native, "_p6f4c_capture", capture)
    if stage in ("invalid", "digest"):
        monkeypatch.setattr(native, "graph_fingerprint", fail)
    elif stage == "clone":
        monkeypatch.setattr(native, "_clone_validated_graph", fail)
    backend = "not-a-backend" if stage == "invalid" else "snap"
    expected = {"invalid": ValueError, "digest": RuntimeError, "clone": RuntimeError,
                "unavailable": native.BackendUnavailableError, "unapproved": native.BackendUnavailableError,
                "export": RuntimeError}[stage]
    with pytest.raises(expected) as caught:
        native.NativeAdapterGraphTraversalEngine(graph(), backend)
    if stage in ("digest", "clone"):
        assert caught.value is marker
    if stage == "invalid":
        assert str(caught.value) == "Unsupported native adapter traversal backend: 'not-a-backend'"
    if stage == "unavailable":
        assert "not installed or discoverable" in str(caught.value)
    if stage == "unapproved":
        assert "not approved for semantic traversal" in str(caught.value)
    assert calls == []
    assert [a.closed for a in created] == ([1] if stage == "export" else [])


@pytest.mark.parametrize("role", ["caller", "owned"])
def test_reorder_is_not_itself_refusal(role):
    caller = graph()
    engine = native.NativeAdapterGraphTraversalEngine(caller, "scipy")
    try:
        target = caller if role == "caller" else engine.graph
        target.nodes.reverse()
        assert identity.graph_fingerprint(target) == engine._source_fingerprint
        assert not native._p6f4c_matches(target, engine._p6f4c_witness, engine._source_fingerprint)
        assert engine._assert_source_unchanged("reorder") is None
    finally:
        engine.close()


@pytest.mark.parametrize("index,value", [(0, True), (0, 1.0), (2, 0.0)])
def test_typed_source_mutation_owned_first(index, value):
    caller = graph()
    engine = native.NativeAdapterGraphTraversalEngine(caller, "scipy")
    try:
        engine.graph.nodes[0].attributes["nested"][index] = value
        mutate(caller)
        with pytest.raises(native.NativeAdapterProjectionError, match="^canonical_snapshot_changed$"):
            engine._assert_source_unchanged("caller")
    finally:
        engine.close()


@pytest.mark.parametrize("binding", ["local", "canonical_json", "sort_records", "deterministic_id",
                                    "to_dict", "json_dumps", "sha256"])
def test_live_fallback_exception_not_swallowed(binding, monkeypatch):
    engine = native.NativeAdapterGraphTraversalEngine(graph(), "scipy")
    marker = RuntimeError("live original verifier")
    calls = []
    def fail(*args, **kwargs):
        calls.append(True)
        raise marker
    module, name = {
        "local": (native, "graph_fingerprint"), "canonical_json": (identity, "_canonical_json"),
        "sort_records": (identity, "_sort_graph_records"), "deterministic_id": (identity, "deterministic_id"),
        "to_dict": (SemanticGraph, "to_dict"), "json_dumps": (identity.json, "dumps"),
        "sha256": (identity.hashlib, "sha256"),
    }[binding]
    try:
        with monkeypatch.context() as m:
            m.setattr(module, name, fail)
            with pytest.raises(RuntimeError) as caught:
                engine._assert_source_unchanged("binding")
            assert caught.value is marker and calls == [True]
    finally:
        engine.close()


@pytest.mark.parametrize("error_type", [MemoryError, KeyboardInterrupt])
def test_optimization_match_fault_has_explicit_disposition(error_type, monkeypatch):
    engine = native.NativeAdapterGraphTraversalEngine(graph(), "scipy")
    marker = error_type("optional match")
    def fail(*args, **kwargs):
        raise marker
    try:
        monkeypatch.setattr(neutral, "matches_witness", fail)
        if error_type is KeyboardInterrupt:
            with pytest.raises(KeyboardInterrupt) as caught:
                engine._assert_source_unchanged("match")
            assert caught.value is marker
        else:
            assert engine._assert_source_unchanged("match") is None
            mutate(engine.graph)
            with pytest.raises(native.NativeAdapterProjectionError, match="^canonical_snapshot_changed$"):
                engine._assert_source_unchanged("match")
    finally:
        engine.close()


class IntSubclass(int):
    pass


@pytest.mark.parametrize("kind", ["tuple", "numeric_key", "subclass"])
def test_unsupported_content_preserves_original_verifier(kind, monkeypatch):
    install_protocol(monkeypatch, [native], isolated=True)
    caller = graph()
    caller.nodes[0].attributes["extra"] = {"tuple": (1,), "numeric_key": {1: "x"}, "subclass": IntSubclass(1)}[kind]
    engine = native.NativeAdapterGraphTraversalEngine(caller, "snap")
    original = native.graph_fingerprint
    calls = []
    def spy(g):
        calls.append(g)
        return original(g)
    try:
        assert engine._p6f4c_witness is None
        monkeypatch.setattr(native, "graph_fingerprint", spy)
        assert engine._assert_source_unchanged("unsupported") is None
        assert len(calls) == 2 and calls[0] is engine.graph and calls[1] is caller
    finally:
        engine.close()
