"""F2k.6B.2d.2c: finite T2+ and isolated source extraction candidate.

The historical production tree remains authoritative. The overlay is built
from pinned candidate sources, not imported from the tests at runtime.
"""
import ast
import hashlib
import inspect
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch
import zipfile

import pytest

import test_f1_packaging_baseline as f1
import test_f2k6b2d2b_effective_binding as b

u, comp, spec, kernel, walk = b.u, b.comp, b.spec, b.kernel, b.walk
candidate, mut, ROOT = b.candidate, b.mut, b.ROOT
BASE = "195ce226b4b60cf4ab96d7b11f2897c7baba3748"
REPORT = "7daa35c00a930f93a043e8bf39d88ce746234e4d3ad1fb0b738dad604b4a3a59"
KERNEL = "graph_engine/algorithms/bounded_traversal.py"


def emit(record, label, value):
    record("f2k6b2d2c_" + label, spec.wire({"baseline": BASE,
        "baseline_report_sha256": REPORT, **value}))


def finite(label, procedure, arg, expected, record):
    """Use unchanged independent predicates, not the old override observer.

    T2+ must downgrade the old instance-hook observer. Observe actual return,
    adjacency publication, and synchronous effect instead; verify actual
    pending token/edge association against distinct source object positions.
    """
    digest = hashlib.sha256()
    calls = 0
    receipts = []
    with b.installed() as (policy, reach):
        def observe(case):
            nonlocal calls
            graph = spec.build_graph(case)
            engine = walk.GraphTraversalEngine(graph)
            positions = {id(edge): i for i, edge in enumerate(graph.edges)}
            assert len(positions) == len(case.edges)
            independent, carried, raw = [], [], []
            original_admit = walk._binding_admit
            original_finish = walk._f2k6b_finish_map
            original_effect = walk.EvidenceRecord.from_edge

            def finish(mapping):
                result = original_finish(mapping)
                raw.append(tuple(sorted((v, len(rows)) for v, rows in result.items())))
                return result

            def admit(receiver, node, rows):
                assert receiver is engine and policy(receiver)
                result = original_admit(receiver, node, rows)
                assert result is rows and type(rows) is comp.SealedRows
                expected_rows = tuple((positions[id(e)], n) for e, n in rows)
                actual_rows = tuple((kernel.token_at(rows, i), n)
                                    for i, (e, n) in enumerate(rows))
                assert actual_rows == expected_rows
                independent.append(("candidates", node, expected_rows))
                carried.append(("candidates", node, actual_rows))
                return result

            def effect(cls, edge):
                state, _ = candidate.locate_state()
                assert state is not None and state.pending is not None
                pending = state.pending
                assert pending.token == positions[id(edge)]
                assert engine.graph.edges[pending.token] is edge
                value = original_effect(edge)
                independent.append(("effect", positions[id(edge)], value.evidence_id))
                carried.append(("effect", pending.token, pending.neighbor))
                return value

            with patch.object(walk, "_binding_admit", admit), patch.object(
                    walk, "_f2k6b_finish_map", finish), patch.object(
                    walk.EvidenceRecord, "from_edge", classmethod(effect)):
                result = engine.walk(case.root, direction=case.direction,
                    relation_types=case.selector, max_depth=case.depth,
                    max_steps=case.K, max_visited_nodes=case.B)
            assert len(raw) == 2 and policy(engine)
            digest.update(spec.wire((case.identity(), carried)).encode() + b"\n")
            calls += 1
            return result, spec.Observation(tuple(independent), *raw)

        with patch.object(spec, "observe", observe):
            procedure(arg, lambda k, v: receipts.append((k, v)))
        assert calls == expected
        assert reach["GraphTraversalEngine._build_adjacency:trusted"] == calls
        assert not any(key.endswith(":legacy") for key in reach)
    assert len(receipts) == 1 and receipts[0][0] == "f2k5a_" + label
    actual = hashlib.sha256(receipts[0][1].encode()).hexdigest()
    assert actual == u.measured.finite.BASELINE[label]
    assert digest.hexdigest() == u.TRACES[label]
    emit(record, label, {"walks": calls, "independent_receipt": actual,
        "carried_trace_sha256": digest.hexdigest(), "reach": reach})


@pytest.mark.parametrize("shard", spec.SHARDS, ids=[spec.shard_name(s) for s in spec.SHARDS])
def test_final_policy_shard(shard, record_testsuite_property):
    finite("shard_" + spec.shard_name(shard), spec.test_reference_finite_shard,
           shard, len(spec.planned_ids(shard)), record_testsuite_property)


@pytest.mark.parametrize("name", spec.PAIRS)
def test_final_policy_pair(name, record_testsuite_property):
    finite("metamorphic_" + name, spec.test_metamorphic_pair, name, 2,
           record_testsuite_property)


@pytest.mark.parametrize("name", spec.DISTINCTIONS)
def test_final_policy_distinction(name, record_testsuite_property):
    finite("distinction_" + name, spec.test_metamorphic_distinction, name, 2,
           record_testsuite_property)


def overlay():
    """Materialize the five qualified bodies and separate ownership.

    Import-time registration substitutes for test-harness capture. This
    registration lifecycle is new candidate behavior, not measured T2+.
    """
    sources = b.pin()
    sources[candidate.REFERENCE] = b.guarded_walk_source()
    neutral = (ROOT / KERNEL).read_text(encoding="utf-8")
    start = neutral.index("class IndexedRows")
    end = neutral.index("@dataclass(frozen=True)\nclass Pending")
    representation = "\n\n".join(inspect.getsource(x) for x in (
        comp.OccurrenceRow, comp.SealedRows, comp.PairBuilder, u.LegacyBuilder,
        comp.paired_token, comp.finish, comp.finish_map))
    neutral = neutral[:start] + representation + "\n\ndef token_at(rows,index):\n    return paired_token(rows,index)\n\n\n" + neutral[end:]
    binding = inspect.getsource(b.BindingPolicy)
    start = binding.index("    def capture(")
    end = binding.index("    def __call__(")
    binding = binding[:start] + """    def register(self, cls):
        if cls in self.expected:
            raise RuntimeError("duplicate receiver registration")
        self.expected[cls] = {name: inspect.getattr_static(cls, name, MISSING)
                              for name in BINDINGS}

""" + binding[end:]
    binding = binding.replace("for known in comp.TRUSTED", "for known in self.expected")
    assert "comp." not in binding
    helpers = """
import inspect
BINDINGS = ("walk", "_build_adjacency", "_candidate_edges", "context_edges",
            "__getattribute__", "__getattr__")
MISSING = object()

""" + binding + """

_binding_policy = BindingPolicy()
_binding_policy.register(GraphTraversalEngine)
_f2k6b_finish = _traversal_kernel.finish
_f2k6b_finish_map = _traversal_kernel.finish_map

def _unified_builder(receiver):
    if _binding_policy(receiver):
        return _traversal_kernel.PairBuilder()
    return _traversal_kernel.LegacyBuilder()

def _unified_token(receiver, rows, index):
    return _traversal_kernel.paired_token(rows, index) if _binding_policy(receiver) else None

def _binding_admit(receiver, current, rows):
    if type(rows) is _traversal_kernel.SealedRows and not _binding_policy(receiver):
        return list(rows)
    return rows
"""
    sources[candidate.REFERENCE] += "\n" + helpers
    for path in (candidate.ADAPTER, candidate.NETWORKX):
        cls = candidate.CLASSES[path][1].__name__
        sources[path] += """
from audit_engine.semantic_audit.graph.analysis.traversal import (
    _binding_policy, _unified_builder, _unified_token, _f2k6b_finish,
    _f2k6b_finish_map,
)
_binding_policy.register(""" + cls + ")\n"
    sources[KERNEL] = neutral
    for path, source in sources.items():
        ast.parse(source, filename=path)
    return sources


def test_materialized_boundary_structure(record_testsuite_property):
    sources = overlay()
    for path, (_, cls, methods) in candidate.CLASSES.items():
        original = b.guarded_walk_source() if path == candidate.REFERENCE else b.pin()[path]
        _, old = candidate.class_node(original, cls.__name__)
        _, new = candidate.class_node(sources[path], cls.__name__)
        assert ast.dump(old) == ast.dump(new)
    old = ast.parse((ROOT / KERNEL).read_text())
    new = ast.parse(sources[KERNEL])
    definitions = lambda tree: {node.name: ast.dump(node) for node in tree.body
        if isinstance(node, (ast.ClassDef, ast.FunctionDef))}
    before, after = definitions(old), definitions(new)
    for name in ("Pending", "Examination", "Hit", "State", "drive"):
        assert before[name] == after[name]
    assert all(node.module in {"collections", "dataclasses"}
               for node in ast.walk(new) if isinstance(node, ast.ImportFrom))
    assert not any(isinstance(node, ast.Import) for node in ast.walk(new))
    emit(record_testsuite_property, "overlay", {"source_sha256":
        {p: mut.sha(s.encode()) for p, s in sources.items()},
        "producer_bodies": 5, "driver_unchanged": True, "production_changed": False})


NEUTRAL = r"""
import sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
class Guard:
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap", "core", "providers"}:
            raise AssertionError(fullname)
        return None
sys.meta_path.insert(0, Guard())
from graph_engine.algorithms import bounded_traversal as k
assert Path(k.__file__).resolve().is_relative_to(root)
# A scientific mesh dependency incidence fixture, no Audit types or service.
rows = {"element": [("node", "n1", 0), ("node", "n2", 1), ("node", "n1", 2)],
        "n1": [("constraint", "fixed", 3)]}
def provider(node):
    builder = k.PairBuilder()
    for kind, neighbor, token in rows.get(node, []):
        builder.append_indexed((kind, neighbor), token)
    return builder.finish()
def effect(pending, kind):
    return (kind, pending.neighbor)
state = k.drive("element", 2, None, None, provider, effect)
assert [s.incidence.token for s in state.steps] == [0,1,2,3]
assert [(h.node,h.depth) for h in state.hits] == [("n1",1),("n2",1),("fixed",2)]
assert state.examined == 4 and not state.stopped
assert k.drive("element", 2, 1, None, provider, effect).stop_reason == "max_traversal_steps"
assert not any(n.startswith("audit_engine") for n in sys.modules)
print("neutral installed scientific fixture passed")
"""

AUDIT = r"""
import importlib
import sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root))
order = sys.argv[2]
paths = {"reference":"audit_engine.semantic_audit.graph.analysis.traversal",
         "networkx":"audit_engine.semantic_audit.graph.backend.networkx_traversal",
         "adapter":"audit_engine.semantic_audit.graph.backend.adapter_traversal"}
importlib.import_module(paths[order])
from audit_engine.semantic_audit.graph.analysis import traversal as w
from audit_engine.semantic_audit.graph.backend.networkx_traversal import NetworkXGraphTraversalEngine
from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from graph_engine.algorithms import bounded_traversal as k
assert len(w._binding_policy.expected) == 3
g = SemanticGraph(nodes=[SemanticNode(n,"N") for n in ("a","b","c")],
    edges=[SemanticEdge("a","b","R"),SemanticEdge("a","b","R"),SemanticEdge("b","c","R")])
expected = w.GraphTraversalEngine(g).walk("a", max_depth=2)
assert expected.examined_edges == 3 and expected.visited_nodes == ("b","c")
for engine in (w.GraphTraversalEngine(g), NetworkXGraphTraversalEngine(g,verify_parity=True),
               NativeAdapterGraphTraversalEngine(g,"scipy",verify_parity=True),
               NativeAdapterGraphTraversalEngine(g,"igraph",verify_parity=True)):
    assert w._binding_policy(engine)
    out, inc = engine._build_adjacency()
    rows = engine._candidate_edges("a",direction=w.TraversalDirection.OUTGOING,
        relation_types=None,outgoing=out,incoming=inc)
    assert type(rows) is k.SealedRows and [k.token_at(rows,i) for i in range(len(rows))] == [0,1]
    assert engine.walk("a",max_depth=2) == expected
engine = w.GraphTraversalEngine(g)
actual = engine._candidate_edges
def changed(node, **kwargs):
    rows = actual(node, **kwargs)
    assert type(rows) is list
    rows.append(rows[0])
    return rows
engine._candidate_edges = changed
assert not w._binding_policy(engine)
assert engine.walk("a", max_depth=1).examined_edges == 3
for n,m in list(sys.modules.items()):
    if n.split(".")[0] in {"graph_engine","audit_engine"} and getattr(m,"__file__",None):
        assert Path(m.__file__).resolve().is_relative_to(root), (n,m.__file__)
print("installed reference and native candidate passed")
"""


def test_isolated_wheel_candidate(tmp_path, record_testsuite_property):
    source = tmp_path / "source"
    archive = tmp_path / "source.tar"
    archive.write_bytes(f1.git("archive", "--format=tar", "HEAD"))
    f1.unpack_tar(archive, source)
    changes = overlay()
    for path, content in changes.items():
        (source / path).write_text(content, encoding="utf-8")
    wheel = f1.build(source, tmp_path / "wheel", "build_wheel")
    with zipfile.ZipFile(wheel) as z:
        assert z.testzip() is None
        for path, content in changes.items():
            assert z.read(path) == content.encode()
        assert not any(p.startswith("tests/") for p in z.namelist())
    target = tmp_path / "installed"
    outside = tmp_path / "outside"
    outside.mkdir()
    f1.command([sys.executable, "-I", "-m", "pip", "--isolated", "install",
                "--no-index", "--no-deps", "--target", target, wheel], outside, timeout=240)
    neutral = f1.command([sys.executable, "-I", "-S", "-c", NEUTRAL, target],
                         outside, timeout=60).decode()
    native = {}
    for order in ("reference", "networkx", "adapter"):
        native[order] = f1.command([sys.executable, "-I", "-c", AUDIT, target, order],
                                  outside, timeout=120).decode()
    emit(record_testsuite_property, "installed", {"wheel_sha256": f1.digest(wheel),
        "neutral_no_site": neutral, "native_runner_dependencies": native,
        "source_sha256": {p: mut.sha(s.encode()) for p, s in changes.items()},
        "isolated_source_overlay": True, "production_changed": False})
