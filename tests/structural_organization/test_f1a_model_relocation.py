"""F1a relocation: single ownership, cold import and historical object controls."""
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
NEW = "graph_engine.model.semantic_graph"
OLD = "audit_engine.semantic_audit.core.semantic_graph"
NAMES = ("SemanticNode", "SemanticEdge", "SemanticGraph")
MODEL_PATH = "graph_engine/model/semantic_graph.py"
MODEL_BLOB = "b174b838bec42b8a34f721afc0b52ee8824dd975"
ENUM_BLOB = "bc26e77adb702ff141ff253cea6ec1497e9f9a4a"


def git_blob(path):
    return subprocess.check_output(["git", "-C", str(ROOT), "show", "HEAD:" + path],
                                   timeout=30)


def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def isolated(code, *args, cwd):
    p = subprocess.run([sys.executable, "-I", "-c", code, *map(str, args)],
                       cwd=cwd, capture_output=True, text=True, timeout=30)
    assert p.returncode == 0, p.stdout + "\n" + p.stderr
    return p.stdout


def test_f1a_exact_relocation_and_unchanged_domain_data():
    assert blob_id(git_blob(MODEL_PATH)) == MODEL_BLOB
    assert (ROOT / MODEL_PATH).read_bytes() == git_blob(MODEL_PATH)
    # F1b advances the enum-location invariant without discarding the
    # historical F1a baseline: reconstruct the exact old source and hash it.
    legacy = git_blob("audit_engine/semantic_audit/graph/analysis/models.py")
    neutral = git_blob("graph_engine/contracts/traversal.py")
    alias = b"\nfrom graph_engine.contracts.traversal import TraversalDirection\n"
    assert legacy.count(alias) == 1
    marker = b"class TraversalDirection(str, Enum):\n"
    assert neutral.count(marker) == 1
    reconstructed = legacy.replace(alias, b"", 1) + b"\n\n" + neutral[neutral.index(marker):]
    assert blob_id(reconstructed) == ENUM_BLOB
    assert blob_id(git_blob("graph_engine/impact_schema.json")) == "1954e8e3849a18c7c5139f2cee0ceaf19df9dc59"
    assert blob_id(git_blob("graph_engine/impact_profiles/GE-03.yaml")) == "5402c2bd9281e696475de1142487a84d2969d1be"


def legacy_facade_violations(source):
    """F1a facade is inert except for old stdlib imports and canonical aliases."""
    expected = set(NAMES)
    names = set()
    for node in ast.parse(source).body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        if not isinstance(node, ast.ImportFrom) or node.level:
            return ["non-import facade behavior"]
        if node.module == NEW:
            if any(a.asname is not None for a in node.names):
                return ["renamed canonical export"]
            names.update(a.name for a in node.names)
        elif node.module not in {"dataclasses", "typing"}:
            return ["unexpected dependency"]
    return [] if names == expected else ["missing or additional canonical export"]


def test_f1a_facade_shape_and_negative_controls():
    source = git_blob("audit_engine/semantic_audit/core/semantic_graph.py").decode()
    assert legacy_facade_violations(source) == []
    assert legacy_facade_violations(source + "\nclass SemanticGraph: pass\n")
    assert legacy_facade_violations(source + "\nSemanticGraph = object\n")
    assert legacy_facade_violations("from graph_engine.model.semantic_graph import SemanticGraph\n")


COLD = r"""
import importlib
import importlib.abc
import json
import sys
sys.path.insert(0, sys.argv[1])
order = sys.argv[2]
forbidden = {"audit_engine", "networkx", "scipy", "igraph", "graph_tool", "snap",
             "rdflib", "providers", "core", "formal", "supervisor"}
attempts = []
class Guard(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.split(".")[0] in forbidden:
            attempts.append(fullname)
            raise ImportError("F1a forbidden import: " + fullname)
guard = Guard()
if order == "new-first":
    sys.meta_path.insert(0, guard)
    new = importlib.import_module("graph_engine.model.semantic_graph")
    assert attempts == []
    assert not ({n.split(".")[0] for n in sys.modules} & forbidden)
    sys.meta_path.remove(guard)
    old = importlib.import_module("audit_engine.semantic_audit.core.semantic_graph")
else:
    assert order == "old-first"
    old = importlib.import_module("audit_engine.semantic_audit.core.semantic_graph")
    new = importlib.import_module("graph_engine.model.semantic_graph")
for name in ("SemanticNode", "SemanticEdge", "SemanticGraph"):
    assert getattr(new, name) is getattr(old, name)
    assert getattr(new, name).__module__ == "graph_engine.model.semantic_graph"
# Incidental old public imports and wildcard-visible names are retained.
for name in ("dataclass", "field", "Any", "Dict", "List", "Optional"):
    assert getattr(new, name) is getattr(old, name)
assert not ({"networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib"} & set(sys.modules))
print(json.dumps({"order": order, "identity": True, "forbidden_attempts": attempts}))
"""


@pytest.mark.parametrize("order", ["new-first", "old-first"])
def test_f1a_cold_import_identity_and_independence(order, tmp_path):
    result = json.loads(isolated(COLD, ROOT, order, cwd=tmp_path))
    assert result == {"order": order, "identity": True, "forbidden_attempts": []}


def test_f1a_runtime_guard_detects_injected_import(tmp_path):
    # Positive proof of sensitivity of the same guard: synthetic package, no actual
    # audit implementation imported. The process must fail at the injected attempt.
    package = tmp_path / "graph_engine" / "model"
    package.mkdir(parents=True)
    (package.parent / "__init__.py").write_text("", encoding="utf-8")
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "semantic_graph.py").write_text("import audit_engine\n", encoding="utf-8")
    p = subprocess.run([sys.executable, "-I", "-c", COLD, str(tmp_path), "new-first"],
                       cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert p.returncode != 0
    assert "F1a forbidden import: audit_engine" in p.stderr


def test_f1a_trusted_old_object_pickle_to_new_class(tmp_path):
    # The exact old Git blob now lives at the new path; reconstruct it at the
    # historical module name in a separate process. No external pickle loaded.
    old_root = tmp_path / "old-source"
    legacy_file = old_root / "audit_engine/semantic_audit/core/semantic_graph.py"
    legacy_file.parent.mkdir(parents=True)
    raw = git_blob(MODEL_PATH)
    assert blob_id(raw) == MODEL_BLOB
    legacy_file.write_bytes(raw)
    for folder in (old_root / "audit_engine", old_root / "audit_engine/semantic_audit",
                   legacy_file.parent):
        (folder / "__init__.py").write_text("", encoding="utf-8")
    payload = tmp_path / "trusted-old-fixture.pickle"
    isolated(r"""
import pickle, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
assert SemanticGraph.__module__ == "audit_engine.semantic_audit.core.semantic_graph"
g = SemanticGraph()
g.add_node(SemanticNode("a", "T", {"x": [1]}, {"origin": "old"}))
g.add_edge(SemanticEdge("a", "a", "R", {}, {"line": 1}))
g.add_edge(SemanticEdge("a", "a", "R", {}, {"line": 1}))
Path(sys.argv[2]).write_bytes(pickle.dumps(g, protocol=4))
""", old_root, payload, cwd=tmp_path)
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    value = pickle.loads(payload.read_bytes())
    assert type(value) is SemanticGraph
    assert type(value.nodes[0]) is SemanticNode
    assert all(type(e) is SemanticEdge for e in value.edges)
    assert value.to_dict() == {
        "nodes": [{"id": "a", "type": "T", "attributes": {"x": [1]}, "metadata": {"origin": "old"}}],
        "edges": [{"source": "a", "target": "a", "relation": "R", "attributes": {},
                   "metadata": {"line": 1}}] * 2,
    }
    assert pickle.loads(pickle.dumps(value, protocol=4)) == value
    # New-to-old unpickling is outside the support boundary: new qualified names
    # are truthful and are not spoofed to pretend the class still lives in AE.
