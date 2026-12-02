"""F1b: neutral direction ownership, compatibility and known-answer traversal."""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import pickle
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
LEGACY = "audit_engine.semantic_audit.graph.analysis.models"
CANONICAL = "graph_engine.contracts.traversal"
OLD_PATH = LEGACY.replace(".", "/") + ".py"
NEW_PATH = CANONICAL.replace(".", "/") + ".py"
OLD_BLOB = "bc26e77adb702ff141ff253cea6ec1497e9f9a4a"
ALIAS = b"\nfrom graph_engine.contracts.traversal import TraversalDirection\n"
MARKER = b"class TraversalDirection(str, Enum):\n"
EXPECTED_BODY = (
    MARKER + b'    OUTGOING = "outgoing"\n    INCOMING = "incoming"\n    BOTH = "both"\n'
)


def git_blob(path):
    return subprocess.check_output(["git", "-C", str(ROOT), "show", "HEAD:" + path],
                                   timeout=30)


def historical_source():
    old, new = git_blob(OLD_PATH), git_blob(NEW_PATH)
    assert old.count(ALIAS) == 1
    assert new.count(MARKER) == 1
    assert new[new.index(MARKER):] == EXPECTED_BODY
    reconstructed = old.replace(ALIAS, b"", 1) + b"\n\n" + EXPECTED_BODY
    assert hashlib.sha1(b"blob " + str(len(reconstructed)).encode("ascii") + b"\0"
                        + reconstructed).hexdigest() == OLD_BLOB
    return reconstructed


def isolated(code, *args, cwd):
    p = subprocess.run([sys.executable, "-I", "-c", code, *map(str, args)],
                       cwd=cwd, capture_output=True, text=True, timeout=30)
    assert p.returncode == 0, p.stdout + "\n" + p.stderr
    return p.stdout


def test_f1b_exact_definition_and_residual_audit_source(record_testsuite_property):
    historical_source()
    for path in (OLD_PATH, NEW_PATH, "graph_engine/contracts/__init__.py",
                 "graph_engine/__init__.py"):
        assert (ROOT / path).read_bytes() == git_blob(path)
    tree = ast.parse(git_blob(NEW_PATH))
    assert len(tree.body) == 3 and ast.get_docstring(tree)
    imp, cls = tree.body[1:]
    assert isinstance(imp, ast.ImportFrom) and imp.module == "enum" and imp.level == 0
    assert [(a.name, a.asname) for a in imp.names] == [("Enum", None)]
    assert isinstance(cls, ast.ClassDef) and cls.name == "TraversalDirection"
    assert [ast.unparse(b) for b in cls.bases] == ["str", "Enum"]
    assert cls.decorator_list == [] and cls.keywords == []
    for path in ("graph_engine/__init__.py", "graph_engine/contracts/__init__.py"):
        initializer = ast.parse(git_blob(path))
        assert len(initializer.body) == 1 and ast.get_docstring(initializer)
    record_testsuite_property("f1b_contract_source", json.dumps({
        "reconstructed_legacy_blob": OLD_BLOB, "canonical_module": CANONICAL,
        "residual_source_exact": True, "enum_body_exact": True,
    }, sort_keys=True))


COLD = r"""
import importlib
import importlib.abc
import json
import sys
sys.path.insert(0, sys.argv[1])
order = sys.argv[2]
forbidden = {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap",
             "rdflib", "providers", "core", "formal", "supervisor", "decision_memory"}
attempts = []
class Guard(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in forbidden:
            attempts.append(fullname)
            raise ImportError("F1b forbidden import: " + fullname)
guard = Guard()
if order == "new-first":
    sys.meta_path.insert(0, guard)
    new = importlib.import_module("graph_engine.contracts.traversal")
    assert attempts == []
    assert not ({n.split(".")[0] for n in sys.modules} & forbidden)
    assert "graph_engine.model.semantic_graph" not in sys.modules
    sys.meta_path.remove(guard)
    old = importlib.import_module("audit_engine.semantic_audit.graph.analysis.models")
else:
    assert order == "old-first"
    old = importlib.import_module("audit_engine.semantic_audit.graph.analysis.models")
    new = importlib.import_module("graph_engine.contracts.traversal")
public = importlib.import_module("audit_engine.semantic_audit.graph.analysis")
D = new.TraversalDirection
assert D is old.TraversalDirection is public.TraversalDirection
assert D.__module__ == "graph_engine.contracts.traversal"
assert D.__qualname__ == "TraversalDirection"
assert list(D.__members__) == ["OUTGOING", "INCOMING", "BOTH"]
assert old.Enum is new.Enum
for name in ("AnalysisType", "AnalysisStatus", "VerificationStatus"):
    cls = getattr(old, name)
    assert getattr(public, name) is cls
    assert cls.__module__ == "audit_engine.semantic_audit.graph.analysis.models"
    assert not hasattr(new, name)
assert "TraversalDirection" in public.__all__
assert not ({"networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib"} & set(sys.modules))
print(json.dumps({"order": order, "identity": True, "forbidden_attempts": attempts}))
"""


@pytest.mark.parametrize("order", ["new-first", "old-first"])
def test_f1b_cold_import_identity_and_independence(order, tmp_path):
    assert json.loads(isolated(COLD, ROOT, order, cwd=tmp_path)) == {
        "order": order, "identity": True, "forbidden_attempts": [],
    }


def test_f1b_guard_detects_injected_reverse_dependency(tmp_path):
    package = tmp_path / "graph_engine" / "contracts"
    package.mkdir(parents=True)
    (package.parent / "__init__.py").write_text("", encoding="utf-8")
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "traversal.py").write_text("import audit_engine\n", encoding="utf-8")
    p = subprocess.run([sys.executable, "-I", "-c", COLD, str(tmp_path), "new-first"],
                       cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert p.returncode != 0
    assert "F1b forbidden import: audit_engine" in p.stderr


def test_f1b_enum_value_and_string_semantics():
    from graph_engine.contracts.traversal import TraversalDirection as D
    from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection as Old
    assert D is Old
    for name, value in (("OUTGOING", "outgoing"), ("INCOMING", "incoming"), ("BOTH", "both")):
        member = D[name]
        assert type(member) is D and isinstance(member, str)
        assert member is D(value) is Old[name]
        assert member == value and hash(member) == hash(value)
        assert str(member) == "TraversalDirection." + name
        assert repr(member) == "<TraversalDirection." + name + ": " + repr(value) + ">"
        assert json.dumps(member) == json.dumps(value)
        assert {member: 1}[value] == 1
    with pytest.raises(ValueError, match="is not a valid TraversalDirection"):
        D("unknown")


def test_f1b_trusted_historical_enum_pickles(tmp_path):
    # Reconstruct the verified historical source in an inert temporary package.
    # Only pickle data generated by this test is ever loaded.
    old_root = tmp_path / "old-source"
    legacy_file = old_root / OLD_PATH
    legacy_file.parent.mkdir(parents=True)
    legacy_file.write_bytes(historical_source())
    folder = legacy_file.parent
    while folder != old_root:
        (folder / "__init__.py").write_text("", encoding="utf-8")
        folder = folder.parent
    isolated(r"""
import pickle, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection as D
assert D.__module__ == "audit_engine.semantic_audit.graph.analysis.models"
for protocol in (0, 4):
    Path(sys.argv[2], "old-" + str(protocol)).write_bytes(pickle.dumps((D, tuple(D)), protocol))
""", old_root, tmp_path, cwd=tmp_path)
    from graph_engine.contracts.traversal import TraversalDirection as D
    for protocol in (0, 4):
        cls, members = pickle.loads((tmp_path / ("old-" + str(protocol))).read_bytes())
        assert cls is D
        assert all(a is b for a, b in zip(members, tuple(D), strict=True))
        cls, members = pickle.loads(pickle.dumps((D, tuple(D)), protocol))
        assert cls is D
        assert all(a is b for a, b in zip(members, tuple(D), strict=True))


@pytest.mark.parametrize("value,visited,edges", [
    ("outgoing", ("b",), [("a", "a"), ("a", "b"), ("a", "b")]),
    ("incoming", ("c",), [("a", "a"), ("c", "a")]),
    ("both", ("b", "c"), [("a", "a"), ("a", "b"), ("a", "b"), ("c", "a")]),
])
def test_f1b_known_answer_direction_and_occurrences(value, visited, edges):
    from graph_engine.contracts.traversal import TraversalDirection as D
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    from audit_engine.semantic_audit.graph.analysis import GraphTraversalEngine
    from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection as Old
    graph = SemanticGraph()
    for node in ("a", "b", "c", "isolated"):
        graph.add_node(SemanticNode(node, "ArbitraryType"))
    for source, target in (("a", "b"), ("a", "b"), ("c", "a"), ("a", "a")):
        graph.add_edge(SemanticEdge(source, target, "R"))
    graph.add_edge(SemanticEdge("a", "isolated", "FILTERED"))
    before = graph.to_dict()
    engine = GraphTraversalEngine(graph)
    for direction in (D(value), Old(value), value):
        result = engine.walk("a", direction=direction, relation_types=("R",), max_depth=1)
        assert result.direction is D(value)
        assert result.visited_nodes == visited
        assert [(step.source_id, step.target_id) for step in result.steps] == edges
        assert result.examined_edges == len(edges)
        assert not result.truncated and result.stop_reason is None
    assert graph.to_dict() == before
