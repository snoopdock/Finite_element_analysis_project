"""F2b.3 — installed distribution and query-consumer qualification.

Build pinned source in disposable directories; acquire only the runner's
declared base dependency closure as wheels, then install offline. This is
not an all-platform, all-backend or reproducible-build certification.
"""
from __future__ import annotations

import base64
import csv
from email.parser import BytesParser
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

import pytest
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

# Reuse the qualified F1 archive/build/install command helpers without moving
# test paths. F2c permits only the explicitly reviewed two-file member delta.
_f1_spec = importlib.util.spec_from_file_location(
    "ae46_f1_packaging_helpers", Path(__file__).with_name("test_f1_packaging_baseline.py")
)
assert _f1_spec is not None and _f1_spec.loader is not None
f1 = importlib.util.module_from_spec(_f1_spec)
_f1_spec.loader.exec_module(f1)
ROOT = f1.ROOT

QUERY = "audit_engine/semantic_audit/graph/queries/"
QUERY_FILES = {QUERY + n for n in ("__init__.py", "models.py", "results.py", "validation.py")}
REQUIRED = f1.REQUIRED | QUERY_FILES | {
    "audit_engine/semantic_audit/graph/__init__.py",
    "audit_engine/semantic_audit/graph/service.py",
    "audit_engine/semantic_audit/graph/analysis/engine.py",
    "audit_engine/semantic_audit/graph/analysis/results.py",
    "audit_engine/semantic_audit/graph/analysis/serialization.py",
    "audit_engine/semantic_audit/evolution/__init__.py",
    "audit_engine/semantic_audit/evolution/replay.py",
    "audit_engine/semantic_audit/rules/loader.py",
    "audit_engine/semantic_audit/rules/domain_loader.py",
}
REPOSITORY_ONLY = f1.DOMAIN_DATA | {
    "docs/schemas/semantic_graph_analysis_schema.json",
    "specs/contracts/semantic_graph_analysis_contract.yaml",
    "specs/contracts/semantic_replay_contract.yaml",
    "tests/structural_organization/oi10_r3e5_installed_probe.py",
    "tests/structural_organization/test_oi10_r3e5_installed_lifecycle.py",
}
# F1b G3.0.5 run 46840406184 artifact 15583667165; hashes of full sorted
# member lists, including the five authorized F1 graph_engine files.
BASELINE = {
    "sdist": (663, "6497452ee05e700d17c3cd666e54e40cd4938a2c97999390f1d572eaf3744e93"),
    "wheel": (589, "7e204eccf94907468eaceb136c7fffb4efaea16140da058c70b169145aa8a0db"),
}
BASE_NAMES = {"requests", "pyyaml", "cryptography"}
OPTIONAL = {"networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def record_digest(data):
    return "sha256=" + base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("=")


def validate_record(payload, record_name):
    """Check all ordinary wheel files, not only selected query modules."""
    assert record_name in payload
    rows = list(csv.reader(io.StringIO(payload[record_name].decode("utf-8"), newline="")))
    seen = set()
    for row in rows:
        assert len(row) == 3, row
        path, digest, size = row
        assert str(f1.safe_name(path)) == path
        assert path not in seen and path in payload, path
        seen.add(path)
        if path == record_name:
            assert digest == size == ""
        else:
            assert digest == record_digest(payload[path]), path
            assert size == str(len(payload[path])), path
    assert seen == set(payload), sorted(set(payload) - seen)


def synthetic_record():
    name = "sample-1.dist-info/RECORD"
    data = b"query bytes"
    return name, {
        "sample.py": data,
        name: ("sample.py," + record_digest(data) + "," + str(len(data)) + "\n"
               + name + ",,\n").encode(),
    }


def test_f2b3_record_positive_control():
    name, payload = synthetic_record()
    validate_record(payload, name)


@pytest.mark.parametrize("defect", ["missing", "duplicate", "changed_bytes", "wrong_size",
                                    "extra_row", "record_self_hash"])
def test_f2b3_record_negative_controls(defect):
    name, payload = synthetic_record()
    rows = payload[name].decode().splitlines()
    if defect == "missing":
        rows.pop(0)
    elif defect == "duplicate":
        rows.append(rows[0])
    elif defect == "changed_bytes":
        payload["sample.py"] += b"!"
    elif defect == "wrong_size":
        rows[0] = rows[0].rsplit(",", 1)[0] + ",999"
    elif defect == "extra_row":
        rows.append("nonexistent.py,,")
    elif defect == "record_self_hash":
        rows[1] = name + ",sha256=incorrect,0"
    payload[name] = ("\n".join(rows) + "\n").encode()
    with pytest.raises(AssertionError):
        validate_record(payload, name)


@pytest.mark.parametrize("name", ["models.py", "results.py"])
def test_f2b3_leaf_source_stdlib_boundary(name):
    # This proves narrow source imports, NOT independent public package
    # initialization: the legacy graph __init__ still loads the service.
    path = "graph_engine/queries/results.py" if name == "results.py" else QUERY + name
    source = f1.git("show", "HEAD:" + path).decode("utf-8")
    assert f1.stdlib_import_violations(source) == []


def wheel_payload(path):
    with zipfile.ZipFile(path) as archive:
        files = [m for m in archive.infolist() if not m.is_dir()]
        assert sum(m.file_size for m in files) <= f1.MAX_BYTES
        names = [str(f1.safe_name(m.filename)) for m in files]
        assert len(names) == len(set(names))
        assert archive.testzip() is None
        payload = {m.filename: archive.read(m) for m in files}
    records = [n for n in payload if n.endswith(".dist-info/RECORD")]
    assert len(records) == 1
    validate_record(payload, records[0])
    meta = [n for n in payload if n.endswith(".dist-info/METADATA")]
    assert len(meta) == 1
    return payload, BytesParser().parsebytes(payload[meta[0]])


def is_dist_info(path):
    return path.split("/", 1)[0].endswith(".dist-info")


def pinned_base_closure(metadata):
    """Use actual runner versions, validate requirements and evaluate markers.

    No optional extras requested. Fail explicitly if a future base dependency
    requires extras or a direct URL; those require a revised qualification.
    """
    pending = [Requirement(r) for r in metadata.get_all("Requires-Dist", [])]
    direct = [r for r in pending if r.marker is None or r.marker.evaluate({"extra": ""})]
    assert {canonicalize_name(r.name) for r in direct} == BASE_NAMES
    closure = {}
    while pending:
        req = pending.pop()
        if req.marker is not None and not req.marker.evaluate({"extra": ""}):
            continue
        assert not req.extras and req.url is None, str(req)
        name = canonicalize_name(req.name)
        dist = importlib.metadata.distribution(name)
        assert req.specifier.contains(dist.version, prereleases=True), (str(req), dist.version)
        if name in closure:
            assert closure[name] == dist.version
            continue
        closure[name] = dist.version
        pending.extend(Requirement(r) for r in (dist.requires or []))
    assert not (set(closure) & {canonicalize_name(n) for n in OPTIONAL})
    return dict(sorted(closure.items()))


def acquire_wheelhouse(closure, directory, cwd):
    """Only this stage permits index access; no sdists or dependency resolution."""
    directory.mkdir()
    pins = [f"{name}=={version}" for name, version in closure.items()]
    env = {k: v for k, v in os.environ.items()
           if k not in {"PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"} and not k.startswith("PIP_")}
    env["PIP_CONFIG_FILE"] = os.devnull
    args = [sys.executable, "-I", "-m", "pip", "--isolated", "--disable-pip-version-check",
            "--no-cache-dir", "--retries", "2", "--timeout", "20", "download",
            "--index-url", "https://pypi.org/simple", "--only-binary=:all:", "--no-deps",
            "--dest", str(directory), *pins]
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, timeout=360, check=False)
    assert result.returncode == 0, (result.stdout + result.stderr).decode("utf-8", "replace")[-8000:]
    files = sorted(directory.iterdir())
    assert len(files) == len(closure) and all(f.suffix == ".whl" and f.is_file() for f in files)
    report = {}
    for file in files:
        with zipfile.ZipFile(file) as archive:
            members = archive.infolist()
            assert sum(m.file_size for m in members) <= f1.MAX_BYTES
            assert archive.testzip() is None
            names = [m.filename for m in members if m.filename.endswith(".dist-info/METADATA")]
            assert len(names) == 1
            metadata = BytesParser().parsebytes(archive.read(names[0]))
        name = canonicalize_name(metadata["Name"])
        assert name in closure and metadata["Version"] == closure[name] and name not in report
        # Recheck the downloaded wheel's own metadata, not merely the
        # runner's installed metadata. No direct URL/extra can escape the
        # offline installation boundary.
        for raw in metadata.get_all("Requires-Dist", []):
            req = Requirement(raw)
            if req.marker is not None and not req.marker.evaluate({"extra": ""}):
                continue
            assert not req.extras and req.url is None, str(req)
            required_name = canonicalize_name(req.name)
            assert required_name in closure, str(req)
            assert req.specifier.contains(closure[required_name], prereleases=True), str(req)
        report[name] = {"filename": file.name, "version": metadata["Version"],
                        "sha256": f1.digest(file), "bytes": file.stat().st_size}
    assert set(report) == set(closure)
    return report


PROBE = r"""
from copy import deepcopy
import hashlib
import importlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import pickle
import base64
import sys

tier, order, manifest_path, source_root, build_root = sys.argv[1:]
manifest = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
prefix = Path(sys.prefix).resolve()
assert sys.prefix != sys.base_prefix and sys.flags.isolated
assert not Path.cwd().resolve().is_relative_to(Path(source_root).resolve())
for entry in sys.path:
    p = Path(entry).resolve()
    assert not p.is_relative_to(Path(source_root).resolve()), entry
    if p.is_relative_to(Path(build_root).resolve()):
        assert p.is_relative_to(prefix), entry
    if "site-packages" in p.parts or "dist-packages" in p.parts:
        assert p.is_relative_to(prefix), entry
for name in ("networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib"):
    assert importlib.util.find_spec(name) is None, name
for name in ("requests", "yaml", "cryptography"):
    assert (importlib.util.find_spec(name) is None) == (tier == "minimal"), name
dist = importlib.metadata.distribution("fea_pipeline")
assert dist.version == "1.0.0"
for rel, expected in manifest["runtime_sha256"].items():
    path = Path(dist.locate_file(rel)).resolve()
    assert path.is_relative_to(prefix) and path.is_file(), rel
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, rel
assert {str(f) for f in dist.files if str(f).startswith("graph_engine/queries/")} == {
    "graph_engine/queries/__init__.py", "graph_engine/queries/results.py",
    "graph_engine/queries/membership.py",
}
if tier == "complete":
    for name, version in manifest["base_closure"].items():
        assert importlib.metadata.version(name) == version, name

# Three cold orders. Block reverse dependencies during neutral import,
# then remove the guard before deliberately entering the legacy facade.
if order == "neutral-first":
    forbidden = {"audit_engine", "core", "formal", "providers", "decision_memory",
                 "networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib",
                 "requests", "yaml", "cryptography"}
    class Guard:
        def find_spec(self, fullname, path=None, target=None):
            if fullname.split(".")[0] in forbidden:
                raise AssertionError("forbidden neutral import: " + fullname)
            return None
    guard = Guard()
    sys.meta_path.insert(0, guard)
    from graph_engine.queries import GraphQueryResult as First
    from graph_engine.queries.results import GraphQueryResult as Leaf
    assert First is Leaf
    from graph_engine.queries.membership import missing_node_ids
    assert missing_node_ids(type("Graph", (), {"has_node": lambda self, n: n == "a"})(),
                            ["a", " a ", " a "]) == [" a ", " a "]
    assert not ({n.split(".")[0] for n in sys.modules} & forbidden)
    from graph_engine.contracts.selector_preparation import prepare_relation_types
    assert prepare_relation_types(None) is None
    assert type(prepare_relation_types(())) is set
    assert prepare_relation_types(" AB ") == {"A", "B"}
    assert not ({n.split(".")[0] for n in sys.modules} & forbidden)
    from graph_engine.algorithms.strong_components import strongly_connected_components
    from graph_engine.model.semantic_graph import SemanticEdge
    assert strongly_connected_components(["a", "b", "c"], [SemanticEdge("a", "b", "R"), SemanticEdge("b", "a", "R")]) == [["c"], ["a", "b"]]
    assert not ({n.split(".")[0] for n in sys.modules} & forbidden)
    assert Path(sys.modules[strongly_connected_components.__module__].__file__).resolve().is_relative_to(prefix)
    from graph_engine.algorithms import bounded_traversal as neutral_walk
    def scientific_rows(node):
        rows = neutral_walk.PairBuilder()
        for token, neighbor, coefficient in {"x": [(0, "eq", 2), (1, "eq", 3)],
                                             "eq": [(2, "y", 1)], "y": []}[node]:
            rows.append_indexed((coefficient, neighbor), token)
        return rows.finish()
    scientific = neutral_walk.drive("x", None, None, None, scientific_rows, lambda p, edge: edge)
    assert scientific.examined == 3 and not scientific.stopped
    assert [(h.node, h.depth, [e.incidence.token for e in h.path]) for h in scientific.hits] == [
        ("eq", 1, [0]), ("y", 2, [0, 2])]
    bounded = neutral_walk.drive("x", None, 1, None, scientific_rows, lambda p, edge: edge)
    assert bounded.examined == 1 and bounded.stop_reason == "max_traversal_steps"
    assert not ({n.split(".")[0] for n in sys.modules} & forbidden)
    assert Path(neutral_walk.__file__).resolve().is_relative_to(prefix)
    sys.meta_path.remove(guard)
elif order == "leaf-first":
    from audit_engine.semantic_audit.graph.queries.results import GraphQueryResult as First
    assert "audit_engine.semantic_audit.graph.service" in sys.modules
else:
    assert order == "facade-first"
    from audit_engine.semantic_audit.graph.queries import GraphQueryResult as First
from audit_engine.semantic_audit.graph.queries import (
    GraphQuery, GraphQueryResult, GraphQueryValidationError, QueryType, validate_query,
)
from audit_engine.semantic_audit.graph.queries import models, results, validation
from graph_engine.queries import GraphQueryResult as NeutralPublic
from graph_engine.queries.results import GraphQueryResult as NeutralLeaf
assert First is GraphQueryResult is results.GraphQueryResult is NeutralPublic is NeutralLeaf
assert GraphQuery is models.GraphQuery and QueryType is models.QueryType
assert GraphQueryValidationError is validation.GraphQueryValidationError
assert validate_query is validation.validate_query
from graph_engine.queries.membership import missing_node_ids
assert validation.missing_node_ids is missing_node_ids
assert Path(sys.modules[missing_node_ids.__module__].__file__).resolve().is_relative_to(prefix)
assert missing_node_ids(type("Graph", (), {"has_node": lambda self, n: n == "a"})(),
                        ["a", " a ", " a "]) == [" a ", " a "]
assert GraphQueryResult.__module__ == "graph_engine.queries.results"
assert pickle.loads(b"caudit_engine.semantic_audit.graph.queries.results\nGraphQueryResult\n.") is GraphQueryResult
historical = {}
for protocol, item in manifest["historical_pickles"].items():
    data = base64.b64decode(item["base64"], validate=True)
    assert hashlib.sha256(data).hexdigest() == item["sha256"]
    restored = pickle.loads(data)  # solely the controlled, self-generated fixture
    assert type(restored) is GraphQueryResult
    assert restored.to_dict() == {"query_id": "é", "entities": [" a ", "a"],
                                  "relationships": ["R", "R"], "provenance": {"nested": ["old"]}}
    assert restored.entities == (" a ", "a") and restored.relationships == ("R", "R")
    historical[protocol] = item["sha256"]
assert GraphQuery.__module__ == "audit_engine.semantic_audit.graph.queries.models"
assert QueryType.__module__ == "audit_engine.semantic_audit.graph.queries.models"
assert GraphQueryValidationError.__module__ == "audit_engine.semantic_audit.graph.queries.validation"
for obj in (GraphQueryResult, GraphQuery, QueryType, GraphQueryValidationError):
    # Trusted literal global references and self-produced instances only.
    old_global = ("c" + obj.__module__ + "\n" + obj.__name__ + "\n.").encode("ascii")
    assert pickle.loads(old_global) is obj

from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph as LegacyGraph
from graph_engine.contracts.traversal import TraversalDirection
from audit_engine.semantic_audit.graph.analysis import (
    TraversalDirection as LegacyDirection, AnalysisArtifactSerializer,
    GraphAnalysisResult, AnalysisStatus,
)
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
assert LegacyGraph is SemanticGraph and LegacyDirection is TraversalDirection
query = GraphQuery(" q ", "dependency", [" a "], {"relation_types": ["DEPENDS_ON"]})
light = GraphQueryResult("q", ("b",), ("DEPENDS_ON",), {"source": "fixture"})
assert query.to_dict() == {
    "query_id": "q", "query_type": "dependency", "source_entities": ["a"],
    "constraints": {"relation_types": ["DEPENDS_ON"]},
}
assert light.to_dict() == {
    "query_id": "q", "entities": ["b"], "relationships": ["DEPENDS_ON"],
    "provenance": {"source": "fixture"},
}
for obj in (query, light, QueryType.DEPENDENCY):
    for protocol in (0, pickle.HIGHEST_PROTOCOL):
        restored = pickle.loads(pickle.dumps(obj, protocol=protocol))
        assert type(restored) is type(obj) and restored == obj

g = SemanticGraph()
for node in ("a", "b", "c", "d", "isolated"):
    g.add_node(SemanticNode(node, "Module"))
for source, target, rel in (
    ("a", "b", "DEPENDS_ON"), ("a", "c", "SUPPORTED_BY"), ("d", "a", "DEPENDS_ON"),
):
    g.add_edge(SemanticEdge(source, target, rel, {"weight": 1}, {"line": 7}))
snapshot = deepcopy(g.to_dict())
service = SemanticGraphAnalysisService(g, traversal_backend="reference")
from unittest.mock import patch
from graph_engine.contracts.selector_preparation import prepare_relation_types
traversal_module = importlib.import_module("audit_engine.semantic_audit.graph.analysis.traversal")
assert traversal_module.prepare_relation_types is prepare_relation_types
assert Path(sys.modules[prepare_relation_types.__module__].__file__).resolve().is_relative_to(prefix)
selector_effects = []
class ChangingLabel:
    def __str__(self):
        selector_effects.append("str")
        return "SUPPORTED_BY" if len(selector_effects) == 1 else "DEPENDS_ON"
walker = service.engine.traversal_engine
from graph_engine.algorithms import bounded_traversal as neutral_walk
assert traversal_module._traversal_kernel is neutral_walk
assert Path(neutral_walk.__file__).resolve().is_relative_to(prefix)
with patch.object(neutral_walk, "drive", wraps=neutral_walk.drive) as actual_driver, patch.object(
        traversal_module, "prepare_relation_types", wraps=prepare_relation_types) as prepare:
    selected = walker.walk("a", relation_types=(ChangingLabel(),))
    unrestricted = walker.walk("a", relation_types=None)
    empty = walker.walk("a", relation_types=())
assert actual_driver.call_count == 3
assert prepare.call_count == 3 and selector_effects == ["str", "str"]
assert selected.visited_nodes == ("b",) and selected.examined_edges == 1
assert unrestricted.visited_nodes == ("b", "c") and empty.visited_nodes == ()
selector_preparation = {"helper_calls": prepare.call_count, "conversion_effects": selector_effects,
                        "selected": selected.visited_nodes, "all": unrestricted.visited_nodes,
                        "empty": empty.visited_nodes}
traversal_qualification = {"driver_calls": actual_driver.call_count,
                           "kernel_module": neutral_walk.__name__,
                           "source_is_installed": True,
                           "scientific_without_audit": True if order == "neutral-first" else None}
from graph_engine.algorithms.strong_components import strongly_connected_components
impact_module = importlib.import_module("audit_engine.semantic_audit.graph.analysis.impact")
assert impact_module.strongly_connected_components is strongly_connected_components
cycle_graph = SemanticGraph()
for node in ("a", "b"):
    cycle_graph.add_node(SemanticNode(node, "Module"))
for u, v in (("a", "b"), ("b", "a")):
    cycle_graph.add_edge(SemanticEdge(u, v, "DEPENDS_ON"))
cycle_service = SemanticGraphAnalysisService(cycle_graph, traversal_backend="reference")
with patch.object(impact_module, "strongly_connected_components", wraps=strongly_connected_components) as scc:
    cycle_result = cycle_service.analyze(GraphQuery("installed-scc", "impact", ["a"]))
assert scc.call_count == 1
assert cycle_result.metadata["dependency_cycles"][0]["node_ids"] == ["a", "b"]
assert cycle_result.metadata["cycle_analysis_status"] == "complete"
assert Path(sys.modules[strongly_connected_components.__module__].__file__).resolve().is_relative_to(prefix)
scc_qualification = {"helper_calls": scc.call_count, "rows": cycle_result.metadata["dependency_cycles"],
                     "status": cycle_result.metadata["cycle_analysis_status"]}
answers = {}
for kind, constraints, expected, triples in (
    ("structural", {}, ("b", "c"), {("a", "DEPENDS_ON", "b"), ("a", "SUPPORTED_BY", "c")}),
    ("dependency", {}, ("b",), {("a", "DEPENDS_ON", "b")}),
    ("path", {"target_entity": "c"}, ("c",), {("a", "SUPPORTED_BY", "c")}),
    ("impact", {}, ("d",), {("d", "DEPENDS_ON", "a")}),
):
    q = GraphQuery("installed-" + kind, kind, ["a"], constraints)
    result = service.analyze(q)
    assert type(result) is GraphAnalysisResult and result.status is AnalysisStatus.COMPLETED
    assert result.discovered_entities == expected
    assert {(e.subject_id, e.predicate, e.object_id) for e in result.evidence} == triples
    assert all(e.verification_status.value == "observed" for e in result.evidence)
    assert all(e.provenance == {"edge_attributes": {"weight": 1},
                               "edge_metadata": {"line": 7}} for e in result.evidence)
    assert all(o.evidence_ids and set(o.evidence_ids) <= {e.evidence_id for e in result.evidence}
               for o in result.observations)
    assert result.metadata["computation_backend"] == "python_reference_traversal"
    bundle = AnalysisArtifactSerializer.bundle_to_dict([result])
    assert bundle["schema_version"] == "semantic_graph_analysis/v1"
    assert bundle["result_count"] == 1 and bundle["results"] == [result.to_dict()]
    answers[kind] = bundle
assert g.to_dict() == snapshot and len(service.memory) == 4
for bad, message in (
    (GraphQuery("invalid", "path", ["a"]), "PATH queries require constraints['target_entity']."),
    (GraphQuery("invalid", "impact", ["a", "a"]), "IMPACT change sets must not contain duplicate source entities."),
):
    try:
        service.analyze(bad)
    except GraphQueryValidationError as exc:
        assert type(exc) is GraphQueryValidationError and str(exc) == message
    else:
        raise AssertionError("invalid query was admitted")
assert len(service.memory) == 4
replay_report = None
if tier == "complete":
    from audit_engine.semantic_audit.evolution import (
        ReplayStatus, graph_query_from_analysis, replay_analysis,
    )
    from audit_engine.semantic_audit.evolution.replay import graph_query_from_analysis as LeafReplay
    assert LeafReplay is graph_query_from_analysis
    original = service.analyze(query)
    rebuilt = graph_query_from_analysis(original)
    assert type(rebuilt) is GraphQuery and rebuilt.query_type is QueryType.DEPENDENCY
    assert rebuilt.constraints["relation_types"] == ["DEPENDS_ON"]
    same = replay_analysis(original, graph=g, semantic_context=original.semantic_context)
    assert same.status is ReplayStatus.REPLAYED and same.analysis.to_dict() == original.to_dict()
    after = deepcopy(g)
    after.add_edge(SemanticEdge("a", "isolated", "DEPENDS_ON"))
    changed = replay_analysis(original, graph=after, semantic_context=original.semantic_context)
    assert changed.status is ReplayStatus.REPLAYED
    assert changed.analysis.discovered_entities == ("b", "isolated")
    assert changed.analysis.graph_fingerprint != original.graph_fingerprint
    unrestricted = service.analyze(GraphQuery("legacy-filter", "structural", ["a"]))
    divergence = replay_analysis(unrestricted, graph=g, semantic_context=unrestricted.semantic_context)
    assert divergence.status is ReplayStatus.REPLAYED
    assert unrestricted.discovered_entities == ("b", "c")
    assert divergence.analysis.discovered_entities == ()
    # Preserve the measured legacy defect, not a normative fidelity claim.
    impact = service.analyze(GraphQuery("legacy-impact", "impact", ["a"]))
    try:
        graph_query_from_analysis(impact)
    except ValueError as exc:
        assert "Analysis type is not replayable" in str(exc)
    else:
        raise AssertionError("unsupported IMPACT reconstruction accepted")
    replay_report = {"same_snapshot": same.analysis.to_dict(),
                     "successor": changed.analysis.to_dict(),
                     "legacy_filter_loss": True, "impact_rejected": True}
    assert g.to_dict() == snapshot

# Check all imported project modules, including namespace paths; no source
# checkout or copied build tree can satisfy the runtime imports.
project_roots = set(manifest["project_roots"])
for name, module in tuple(sys.modules.items()):
    if name.split(".", 1)[0] not in project_roots:
        continue
    origin = getattr(module, "__file__", None)
    if origin is not None:
        assert Path(origin).resolve().is_relative_to(prefix), (name, origin)
    for path in getattr(module, "__path__", ()):
        assert Path(path).resolve().is_relative_to(prefix), (name, path)
assert not ({n.split(".", 1)[0] for n in sys.modules} &
            {"networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib"})
print(json.dumps({"tier": tier, "order": order, "distribution": dist.version,
                  "defining_modules": {c.__name__: c.__module__ for c in
                      (GraphQuery, QueryType, GraphQueryResult, GraphQueryValidationError,
                       SemanticGraph, TraversalDirection)},
                  "runtime_files_verified": len(manifest["runtime_sha256"]),
                  "answers": answers, "replay": replay_report,
                  "selector_preparation": selector_preparation, "scc_qualification": scc_qualification,
                  "traversal_qualification": traversal_qualification,
                  "historical_pickles": historical,
                  "canonical_pickle": base64.b64encode(pickle.dumps(light, protocol=4)).decode("ascii")}, sort_keys=True))
"""


F2D4_READER_PROBE = r"""
import json, runpy, sys
from pathlib import Path
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis import AnalysisArtifactSerializer
from audit_engine.semantic_audit.graph.queries import GraphQuery
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode

assert sys.flags.isolated
assert Path(sys.prefix).resolve() in Path(sys.modules[SemanticGraph.__module__].__file__).resolve().parents
probe = runpy.run_path(sys.argv[1])
g = SemanticGraph()
g.add_node(SemanticNode("a", "Proposition"))
rows = []
for constraints in ({}, {"relation_types": []}):
    old = SemanticGraphAnalysisService(g).analyze(GraphQuery("q", "structural", ["a"], constraints))
    wire = json.dumps(AnalysisArtifactSerializer.bundle_to_dict([old])).encode()
    assert probe["inspect_legacy_structural"](wire) == "ambiguous unrestricted or empty"
    rows.append(wire)
assert rows[0] == rows[1]
plan, _ = probe["resolve"](dict(operation="neighborhood", sources=["a"], query_id="q"))
wire = probe["canonical"]({"domain":"f2d3/plan/v1", "value":plan})
assert probe["read_plan"](wire, probe["digest"]("plan", plan)) == plan
try:
    probe["inspect_legacy_structural"](wire)
except ValueError as exc:
    assert str(exc) == "v1 projection unavailable"
else:
    raise AssertionError("candidate record passed the v1 delivery guard")
print(json.dumps({"installed_v1_predecessors":2, "distinct_bundles":1,
                  "candidate_plan_roundtrip":True, "v1_delivery":"refused"}))
"""


F2E3_PROBE = r"""
import importlib, json, pickle, runpy, sys, hashlib
from pathlib import Path
legacy = importlib.import_module("audit_engine.semantic_audit.graph.analysis.identity")
assert sys.flags.isolated
assert Path(legacy.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
from graph_engine.model.edge_projection import project_edge_record
from graph_engine.model.semantic_graph import SemanticEdge
assert Path(sys.modules[project_edge_record.__module__].__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
assert legacy.project_edge_record is project_edge_record
edge = SemanticEdge("a", "é", "R", {"n": 1}, {"m": "x"})
record = project_edge_record(edge)
assert legacy.edge_payload(edge) == record
assert record["attributes"] is edge.attributes and record["metadata"] is edge.metadata
wire_edge = '{"attributes":{"n":1},"metadata":{"m":"x"},"relation":"R","source":"a","target":"é"}'
assert legacy.edge_fingerprint(edge) == "edge:" + hashlib.sha256(wire_edge.encode()).hexdigest()[:24]
old = legacy.project_edge_record
calls = []
def spy(e):
    calls.append(e)
    return old(e)
legacy.project_edge_record = spy
try:
    assert legacy.edge_fingerprint(edge) == "edge:" + hashlib.sha256(wire_edge.encode()).hexdigest()[:24]
    assert len(calls) == 1 and calls[0] is edge
finally:
    legacy.project_edge_record = old
probe = runpy.run_path(sys.argv[1])
raw = b'{"x":1}'
known = "ae46-id-exp-v1:graph:" + hashlib.sha256(b"ae46-id-exp/v1\0graph\0"+raw).hexdigest()
assert probe["identify"]("graph",{"x":1}) == known
assert probe["read_verified"](raw,"graph",known) == {"x":1}
old = legacy.deterministic_id("graph",{"x":1},length=32)
try:
    probe["read_verified"](raw,"graph",old)
except probe["Refusal"]:
    pass
else:
    raise AssertionError("legacy identifier passed experimental reader")
for name in ("deterministic_id","edge_payload","edge_fingerprint","graph_fingerprint"):
    f = getattr(legacy,name)
    assert pickle.loads(("c"+legacy.__name__+"\n"+name+"\n.").encode()) is f
    assert pickle.loads(pickle.dumps(f,protocol=4)) is f
# Only the complete base dependency tier claims actual GE-02 reader execution.
result = {"legacy_function_pickles":4,"old_to_experimental":"refused",
          "experimental_id":known,"historical_store":None,"new_to_old":None,
          "edge_projection_wiring":True}
if sys.argv[2] == "complete":
    from audit_engine.semantic_audit.graph.persistent_domain_state import PersistentDomainGraphStore, GraphStoreError
    root = Path(sys.argv[3])
    store = PersistentDomainGraphStore(root)
    verified = store.verify()
    assert verified["status"] == "verified"
    assert verified["graph_fingerprint"] == "graph:f171ca9d4f1eb9be4a4f35f1fcc555c1"
    result["historical_store"] = verified["graph_fingerprint"]
    head = json.loads((root/"HEAD.json").read_bytes())
    receipt = json.loads((root/"commits"/(head["receipt_sha256"]+".json")).read_bytes())
    # Use the same historical graph content, not the unrelated small oracle.
    # This discriminates a codec change from a changed graph.
    view = store.current_view()
    assert legacy.graph_fingerprint(view.graph) == verified["graph_fingerprint"]
    payload = view.graph.to_dict()
    payload["nodes"] = sorted(payload["nodes"], key=lambda x: (
        x["id"], x["type"], legacy._canonical_json(x)))
    payload["edges"] = sorted(payload["edges"], key=lambda x: (
        x["source"], x["target"], x["relation"], legacy._canonical_json(x)))
    graph_id = probe["identify"]("graph", payload)
    graph_wire = probe["canonical"](payload)
    assert probe["read_verified"](graph_wire,"graph",graph_id) == payload
    try:
        probe["read_verified"](graph_wire,"graph",verified["graph_fingerprint"])
    except probe["Refusal"]:
        pass
    else:
        raise AssertionError("historical graph label passed experimental reader")
    result["same_content_experimental_graph"] = graph_id
    receipt["graph_fingerprint"] = graph_id
    def wire(value):
        return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()+b"\n"
    blob = wire(receipt)
    digest = hashlib.sha256(blob).hexdigest()
    (root/"commits"/(digest+".json")).write_bytes(blob)
    head = {"schema_version":"ge02-state-head/v1","receipt_sha256":digest}
    head["head_sha256"] = hashlib.sha256(wire(head)).hexdigest()
    (root/"HEAD.json").write_bytes(wire(head))
    try:
        store.verify()
    except GraphStoreError as exc:
        assert str(exc) == "Graph receipt and snapshot mismatch"
        result["new_to_old"] = "refused"
    else:
        raise AssertionError("old store accepted experimental fingerprint")
print(json.dumps(result,sort_keys=True))
"""


def run_install(wheel, temp, label, tier, wheelhouse, manifest_path):
    environment = temp / ("venv-" + label + "-" + tier)
    outside = temp / ("outside-" + label + "-" + tier)
    outside.mkdir()
    f1.command([sys.executable, "-I", "-m", "venv", environment], outside)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    args = [python, "-I", "-m", "pip", "--isolated", "install", "--no-index",
            "--no-compile"]
    if tier == "minimal":
        args += ["--no-deps"]
    else:
        args += ["--find-links", wheelhouse]
    f1.command([*args, wheel], outside, timeout=240)
    check = None
    if tier == "complete":
        check = f1.command([python, "-I", "-m", "pip", "--isolated", "check"], outside).decode().strip()
    probes = {}
    for order in ("leaf-first", "facade-first", "neutral-first"):
        probes[order] = json.loads(f1.command(
            [python, "-I", "-B", "-c", PROBE, tier, order, manifest_path, ROOT, temp], outside
        ).decode())
    fixture = outside / "candidate_reader.py"
    fixture.write_bytes((Path(__file__).with_name("f2d4_experiment.py")).read_bytes())
    reader = json.loads(f1.command(
        [python, "-I", "-B", "-c", F2D4_READER_PROBE, fixture], outside
    ).decode())
    identity_fixture = outside / "identity_experiment.py"
    identity_fixture.write_bytes(Path(__file__).with_name("f2e3_experiment.py").read_bytes())
    state = outside / "scientific"
    if tier == "complete":
        for rel in ("HEAD.json",
                    "commits/1196f2b4619d9c4624bc154cd958cdc5f1c14b1d90abbc6ee26e56c004400771.json",
                    "objects/b8d639fc22229c8861249483273b28d569dc268e77e22268472aa3ffbbaf9aa6.json"):
            path = state / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(f1.git("show", "HEAD:.graph-state/scientific/" + rel))
    identity_reader = json.loads(f1.command(
        [python, "-I", "-B", "-c", F2E3_PROBE, identity_fixture, tier, state], outside
    ).decode())
    for name in ("f2e3_experiment.py", "f2f3_experiment.py", "f2f3_legacy_probe.py"):
        (outside / name).write_bytes(Path(__file__).with_name(name).read_bytes())
    witness_probe = json.loads(f1.command(
        [python, "-I", "-B", "-c",
         "import sys,json; sys.path.insert(0,sys.argv[1]); from f2f3_legacy_probe import qualify; print(json.dumps(qualify(sys.argv[2],association=sys.argv[3]=='complete',installed=True),sort_keys=True))",
         outside, outside / "witness-projection", tier], outside
    ).decode())
    return {"pip_check": check, "probes": probes, "f2d4_reader": reader,
            "f2f3_reader": witness_probe,
            "f2e3_reader": identity_reader,
            "python": f1.command([python, "-I", "-V"], outside).decode().strip(),
            "pip": f1.command([python, "-I", "-m", "pip", "--version"], outside).decode().strip()}



# Exact old class bytes under its historical name, in an isolated source
# fixture with inert package parents. Not a historical full wheel.
OLD_WRITER = r"""
import base64, hashlib, json, pickle, sys
sys.path.insert(0, sys.argv[1])
from audit_engine.semantic_audit.graph.queries.results import GraphQueryResult
assert GraphQueryResult.__module__ == "audit_engine.semantic_audit.graph.queries.results"
value = GraphQueryResult("é", (" a ", "a"), ("R", "R"), {"nested": ["old"]})
report = {}
for protocol in (0, 4, pickle.HIGHEST_PROTOCOL):
    data = pickle.dumps(value, protocol=protocol)
    report[str(protocol)] = {"sha256": hashlib.sha256(data).hexdigest(),
                             "base64": base64.b64encode(data).decode("ascii")}
print(json.dumps(report, sort_keys=True))
"""

OLD_READER = r"""
import base64, json, pickle, sys
sys.path.insert(0, sys.argv[1])
from audit_engine.semantic_audit.graph.queries.results import GraphQueryResult
data = base64.b64decode(sys.argv[2], validate=True)
try:
    pickle.loads(data)
except ModuleNotFoundError as exc:
    assert exc.name == "graph_engine.queries", exc.name
    print(json.dumps({"unsupported_new_to_old": exc.name}))
else:
    raise AssertionError("new canonical pickle unexpectedly readable in old fixture")
"""


def historical_fixture(pristine, temp):
    old_root = temp / "trusted-historical-source"
    legacy = old_root / (QUERY + "results.py")
    legacy.parent.mkdir(parents=True)
    raw = pristine["graph_engine/queries/results.py"]
    assert hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest() == (
        "1f8999a867e9cafa2e61477866f356462d99a1b3")
    legacy.write_bytes(raw)
    for folder in legacy.parents:
        if folder == old_root:
            break
        (folder / "__init__.py").write_text("", encoding="utf-8")
    (old_root / "graph_engine").mkdir()
    (old_root / "graph_engine/__init__.py").write_bytes(pristine["graph_engine/__init__.py"])
    outside = temp / "historical-outside"
    outside.mkdir()
    report = json.loads(f1.command([sys.executable, "-I", "-S", "-B", "-c",
                                    OLD_WRITER, old_root], outside).decode())
    assert set(report) == {"0", "4", "5"}  # dispatcher CPython 3.11
    return old_root, outside, report


def test_f2b3_clean_installed_query_and_replay_distributions(tmp_path, record_testsuite_property):
    commit = f1.git("rev-parse", "HEAD").decode().strip()
    archive = tmp_path / "source.tar"
    archive.write_bytes(f1.git("archive", "--format=tar", commit))
    first, second = tmp_path / "source-for-sdist", tmp_path / "source-for-wheel"
    f1.unpack_tar(archive, first)
    f1.unpack_tar(archive, second)
    # Capture pristine source before any build generates egg-info/build outputs.
    with tarfile.open(archive, "r:*") as stream:
        pristine = {}
        for member in stream:
            if member.isfile():
                name = str(f1.safe_name(member.name))
                handle = stream.extractfile(member)
                assert handle is not None and name not in pristine
                with handle:
                    pristine[name] = handle.read()
    assert REQUIRED <= set(pristine)
    assert REPOSITORY_ONLY <= set(pristine)
    expected = {p: pristine[p] for p in REQUIRED}
    record_testsuite_property("f2b3_builder", json.dumps({
        "commit": commit, "source_archive_sha256": f1.digest(archive), "python": sys.version,
        "setuptools": importlib.metadata.version("setuptools"),
        "pip": importlib.metadata.version("pip"), "build_isolation": False,
        "dependency_acquisition": "pinned runner base closure, wheel-only PyPI download",
        "install_index_access": False,
    }, sort_keys=True))
    sdist = f1.build(first, tmp_path / "sdist", "build_sdist")
    direct_wheel = f1.build(second, tmp_path / "direct-wheel", "build_wheel")
    expanded = tmp_path / "expanded-sdist"
    f1.unpack_tar(sdist, expanded)
    roots = list(expanded.iterdir())
    assert len(roots) == 1 and roots[0].is_dir()
    source = roots[0]
    names = sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file())
    f1.check_members(names)
    assert REQUIRED <= set(names) and not (REPOSITORY_ONLY & set(names))
    for rel in set(names) & set(pristine):
        assert (source / rel).read_bytes() == pristine[rel], rel
    rebuilt = f1.build(source, tmp_path / "rebuilt-wheel", "build_wheel")
    direct = f1.wheel_manifest(direct_wheel, expected)
    indirect = f1.wheel_manifest(rebuilt, expected)
    direct_payload, direct_meta = wheel_payload(direct_wheel)
    indirect_payload, indirect_meta = wheel_payload(rebuilt)
    runtime = {k: sha(v) for k, v in direct_payload.items() if not is_dist_info(k)}
    other = {k: sha(v) for k, v in indirect_payload.items() if not is_dist_info(k)}
    assert runtime == other
    for rel, digest in runtime.items():
        assert rel in pristine and sha(pristine[rel]) == digest, rel
    for members in (direct["members"], indirect["members"]):
        assert REQUIRED <= set(members) and not (REPOSITORY_ONLY & set(members))
    # Only the explicitly authorized Graph Engine and Audit Engine additions may be removed
    # when reconstructing the unchanged historical member manifests.
    additions = f1.F2C_FILES | f1.F2D5_FILES | f1.F2E4_FILES | f1.F2I3A_FILES | f1.F2J4_FILES | f1.F2K6_FILES | f1.P6F3_FILES | f1.P732_FILES | f1.OI09_R3_1_FILES | f1.OI09_R3_2A_FILES | f1.OI09_R3_2B_FILES | f1.OI09_R3_2C1_FILES | f1.OI09_R3_2C2_FILES | f1.OI10_R2_FILES | f1.OI10_R3C4A_FILES | f1.OI10_R3C4B_FILES | f1.OI10_R3D1_FILES | f1.OI10_R3D2_FILES | f1.OI10_R3D3_FILES | f1.OI10_R3D4_FILES | f1.OI10_R3E2_FILES | f1.OI10_R3E3_FILES | f1.OI10_R3E4_FILES | f1.OI10_R4B_FILES
    assert len(additions) == 29 == sum(map(len, (f1.F2C_FILES, f1.F2D5_FILES, f1.F2E4_FILES, f1.F2I3A_FILES, f1.F2J4_FILES, f1.F2K6_FILES, f1.P6F3_FILES, f1.P732_FILES, f1.OI09_R3_1_FILES, f1.OI09_R3_2A_FILES, f1.OI09_R3_2B_FILES, f1.OI09_R3_2C1_FILES, f1.OI09_R3_2C2_FILES, f1.OI10_R2_FILES, f1.OI10_R3C4A_FILES, f1.OI10_R3C4B_FILES, f1.OI10_R3D1_FILES, f1.OI10_R3D2_FILES, f1.OI10_R3D3_FILES, f1.OI10_R3D4_FILES, f1.OI10_R3E2_FILES, f1.OI10_R3E3_FILES, f1.OI10_R3E4_FILES, f1.OI10_R4B_FILES)))
    report = {
        "commit": commit, "sdist": {"sha256": f1.digest(sdist), "members": names},
        "direct_wheel": direct, "sdist_rebuilt_wheel": indirect,
        "runtime_sha256": runtime, "wheel_record_verified": ["direct", "rebuilt"],
        "repository_only": sorted(REPOSITORY_ONLY),
        "historical_members": BASELINE,
        "authorized_member_additions": sorted(additions),
    }
    record_testsuite_property("f2b3_distribution_manifest", json.dumps(report, sort_keys=True))
    assert additions <= set(names)
    assert len(names) == BASELINE["sdist"][0] + len(additions)
    old_members = set(names) - additions
    assert (len(old_members), f1.member_digest(old_members)) == BASELINE["sdist"]
    for wheel in (direct, indirect):
        assert additions <= set(wheel["members"])
        assert len(wheel["members"]) == BASELINE["wheel"][0] + len(additions)
        old_members = set(wheel["members"]) - additions
        assert (len(old_members), f1.member_digest(old_members)) == BASELINE["wheel"]
    assert direct["metadata_requirements"] == indirect["metadata_requirements"]
    assert canonicalize_name(direct_meta["Name"]) == canonicalize_name(indirect_meta["Name"]) == "fea-pipeline"
    assert direct_meta["Version"] == indirect_meta["Version"] == "1.0.0"
    closure = pinned_base_closure(direct_meta)
    assert pinned_base_closure(indirect_meta) == closure
    old_root, old_outside, historical = historical_fixture(pristine, tmp_path)
    record_testsuite_property("f2c_trusted_historical_pickles", json.dumps(historical, sort_keys=True))
    manifest = tmp_path / "runtime-manifest.json"
    manifest.write_text(json.dumps({
        "runtime_sha256": runtime, "base_closure": closure, "historical_pickles": historical,
        "project_roots": sorted({p.split("/", 1)[0] for p in runtime if "/" in p}),
    }, sort_keys=True), encoding="utf-8")
    wheelhouse = tmp_path / "dependency-wheelhouse"
    # Run minimal probes BEFORE acquisition: graph/query baseline must not
    # depend on network availability or the declared base distributions.
    outcomes = {}
    for label, wheel in (("direct", direct_wheel), ("rebuilt", rebuilt)):
        key = label + "_minimal"
        outcomes[key] = run_install(wheel, tmp_path, label, "minimal", wheelhouse, manifest)
        record_testsuite_property("f2b3_" + key, json.dumps(outcomes[key], sort_keys=True))
    deps = acquire_wheelhouse(closure, wheelhouse, tmp_path)
    record_testsuite_property("f2b3_dependency_wheelhouse", json.dumps(deps, sort_keys=True))
    for label, wheel in (("direct", direct_wheel), ("rebuilt", rebuilt)):
        key = label + "_complete"
        for dep in deps.values():
            assert f1.digest(wheelhouse / dep["filename"]) == dep["sha256"]
        outcomes[key] = run_install(wheel, tmp_path, label, "complete", wheelhouse, manifest)
        for dep in deps.values():
            assert f1.digest(wheelhouse / dep["filename"]) == dep["sha256"]
        record_testsuite_property("f2b3_" + key, json.dumps(outcomes[key], sort_keys=True))
    # Compare all twelve child process payloads (not just exit status); ignore
    # execution-condition labels only. Full replay reports also must match.
    all_probes = [p for run in outcomes.values() for p in run["probes"].values()]
    assert len(all_probes) == 12
    baseline = all_probes[0]
    for probe in all_probes:
        for field in ("distribution", "defining_modules", "runtime_files_verified", "answers",
                      "historical_pickles", "canonical_pickle", "selector_preparation", "scc_qualification"):
            assert probe[field] == baseline[field], field
    traversal_probes = [p["traversal_qualification"] for p in all_probes]
    assert len(traversal_probes) == 12
    assert all(p["driver_calls"] == 3 and p["source_is_installed"] and
               p["kernel_module"] == "graph_engine.algorithms.bounded_traversal" for p in traversal_probes)
    assert sum(p["scientific_without_audit"] is True for p in traversal_probes) == 4
    identity = [r["f2e3_reader"] for r in outcomes.values()]
    assert len(identity) == 4
    assert all(p["edge_projection_wiring"] is True for p in identity)
    assert len({p["experimental_id"] for p in identity}) == 1
    assert all(p["legacy_function_pickles"] == 4 and p["old_to_experimental"] == "refused" for p in identity)
    assert sum(p["new_to_old"] == "refused" for p in identity) == 2
    assert sum(p["historical_store"] is not None for p in identity) == 2
    historical_ids = [p["same_content_experimental_graph"] for p in identity
                      if p["historical_store"] is not None]
    assert len(historical_ids) == 2 and len(set(historical_ids)) == 1
    record_testsuite_property("f2e3_installed_identity_readers", json.dumps(identity, sort_keys=True))
    witness = [r["f2f3_reader"] for r in outcomes.values()]
    assert len(witness) == 4 and all(len(r["cases"]) == 7 for r in witness)
    assert all(r["reconstruction"] == r["reflexive"] == "refused" for r in witness)
    assert sum(all(c["association"] for c in r["cases"]) for r in witness) == 2
    for r in witness[1:]:
        for a,b in zip(witness[0]["cases"] + witness[0]["noninjective_pair"],
                       r["cases"] + r["noninjective_pair"]):
            assert {k:v for k,v in a.items() if k != "association"} == {k:v for k,v in b.items() if k != "association"}
    record_testsuite_property("f2f3_installed_witness_readers", json.dumps(witness,sort_keys=True))
    complete = [p["replay"] for p in all_probes if p["tier"] == "complete"]
    assert len(complete) == 6 and complete[0] is not None
    assert all(p == complete[0] for p in complete)
    assert all(p["replay"] is None for p in all_probes if p["tier"] == "minimal")
    reverse = json.loads(f1.command([sys.executable, "-I", "-S", "-B", "-c", OLD_READER,
                                    old_root, baseline["canonical_pickle"]], old_outside).decode())
    assert reverse == {"unsupported_new_to_old": "graph_engine.queries"}
    record_testsuite_property("f2c_historical_reader_boundary", json.dumps(reverse, sort_keys=True))

    # R3c.5: keep all old minimal and base-closure results intact. Only now
    # extend the two complete environments with a separate pinned native wheel.
    native_house = tmp_path / "r3c5-native-wheelhouse"
    native_version = importlib.metadata.version("networkx")
    native_deps = acquire_wheelhouse({"networkx": native_version}, native_house, tmp_path)
    native_wheel = native_house / native_deps["networkx"]["filename"]
    probe_rel = "tests/structural_organization/oi10_r3c5_installed_probe.py"
    probe_bytes = pristine[probe_rel]
    assert (ROOT / probe_rel).read_bytes() == probe_bytes
    installed = {}
    for label in ("direct", "rebuilt"):
        outside = tmp_path / ("outside-" + label + "-complete")
        environment = tmp_path / ("venv-" + label + "-complete")
        python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        assert f1.digest(native_wheel) == native_deps["networkx"]["sha256"]
        f1.command([python, "-I", "-m", "pip", "--isolated", "install", "--no-index",
                    "--no-deps", "--no-compile", native_wheel], outside, timeout=240)
        check = f1.command([python, "-I", "-m", "pip", "--isolated", "check"], outside).decode().strip()
        copied = outside / "oi10_r3c5_installed_probe.py"
        copied.write_bytes(probe_bytes)
        assert sha(copied.read_bytes()) == sha(probe_bytes)
        result = json.loads(f1.command([python, "-I", "-B", copied, manifest, ROOT, commit], outside).decode())
        assert result["networkx_version"] == native_version
        assert result["commit"] == commit and result["isolated"] is True
        assert set(result["backends"]) == {"reference", "networkx"}
        installed[label] = {"pip_check": check, "result": result}
        record_testsuite_property("oi10_r3c5_installed_" + label, json.dumps(installed[label], sort_keys=True))
        assert f1.digest(native_wheel) == native_deps["networkx"]["sha256"]
    assert installed["direct"]["result"] == installed["rebuilt"]["result"]
    record_testsuite_property("oi10_r3c5_installed_distribution_binding", json.dumps({
        "commit": commit, "probe_sha256": sha(probe_bytes),
        "direct_wheel_sha256": f1.digest(direct_wheel), "rebuilt_wheel_sha256": f1.digest(rebuilt),
        "native_wheels": native_deps, "offline_install": True,
        "equal_detached_results": True, "publication_authorized": False,
    }, sort_keys=True))


    # R3d.5: both previously qualified installed distributions produce durable
    # archives; fresh isolated readers in BOTH builds independently verify each.
    # Parent fixture approval is not authentication of the producer.
    rel = "tests/structural_organization/oi10_r3d5_installed_probe.py"
    probe_bytes = pristine[rel]
    assert (ROOT / rel).read_bytes() == probe_bytes
    produced = {}
    environments = {}
    for label in ("direct", "rebuilt"):
        outside = tmp_path / ("outside-" + label + "-complete")
        environment = tmp_path / ("venv-" + label + "-complete")
        python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        copied = outside / "oi10_r3d5_installed_probe.py"
        copied.write_bytes(probe_bytes)
        assert sha(copied.read_bytes()) == sha(probe_bytes)
        root = tmp_path / ("r3d5-archives-" + label)
        root.mkdir()
        result = json.loads(f1.command([python, "-I", "-B", copied, manifest, ROOT, commit,
                                        "produce", root], outside, timeout=180).decode())
        assert result["commit"] == commit and result["isolated"] is True
        assert result["networkx_version"] == native_version
        assert len(result["cases"]) == 24
        assert len({r["archive_sha256"] for r in result["cases"]}) == 24
        for row in result["cases"]:
            key = row["archive_sha256"]
            data = (root / (key + ".json")).read_bytes()
            assert sha(data) == key and len(data) == row["size"]
            obj = json.loads(data)
            assert sha(json.dumps(obj["link"], sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()) == row["expected_link_sha256"]
            assert sha(json.dumps(obj["predecessor"], sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()) == row["expected_predecessor_sha256"]
        assert {p.name for p in root.iterdir()} == {r["archive_sha256"] + ".json" for r in result["cases"]}
        anchor = tmp_path / ("r3d5-fixture-anchors-" + label + ".json")
        anchor.write_text(json.dumps(result["cases"], sort_keys=True), encoding="utf-8")
        produced[label] = (root, anchor, result)
        environments[label] = (python, copied, outside)
        record_testsuite_property("oi10_r3d5_produced_" + label, json.dumps(result, sort_keys=True))
    readbacks = {}
    for writer, (root, anchors, production) in produced.items():
        anchor_sha = f1.digest(anchors)
        for reader, (python, copied, outside) in environments.items():
            result = json.loads(f1.command([python, "-I", "-B", copied, manifest, ROOT, commit,
                                            "read", root, anchors], outside, timeout=180).decode())
            assert result["commit"] == commit and result["isolated"] is True
            assert result["networkx_version"] == native_version
            assert len(result["cases"]) == 24
            assert result["anchors_sha256"] == anchor_sha
            assert [r["archive_sha256"] for r in result["cases"]] == [r["archive_sha256"] for r in production["cases"]]
            assert f1.digest(anchors) == anchor_sha
            for row in production["cases"]:
                assert f1.digest(root / (row["archive_sha256"] + ".json")) == row["archive_sha256"]
            readbacks[writer, reader] = result
            record_testsuite_property("oi10_r3d5_read_" + writer + "_" + reader,
                                      json.dumps(result, sort_keys=True))
        assert readbacks[writer, "direct"]["cases"] == readbacks[writer, "rebuilt"]["cases"]
    # Independently generated attempts are intentionally different. Compare
    # deterministic semantic and baseline projections, not full envelopes or
    # plans whose descriptors bind fresh execution-attempt identifiers.
    assert [r["semantic"] for r in readbacks["direct", "direct"]["cases"]] == [
        r["semantic"] for r in readbacks["rebuilt", "direct"]["cases"]]
    record_testsuite_property("oi10_r3d5_installed_integration", json.dumps({
        "commit": commit, "probe_sha256": sha(probe_bytes), "native_wheels": native_deps,
        "direct_wheel_sha256": f1.digest(direct_wheel), "rebuilt_wheel_sha256": f1.digest(rebuilt),
        "produced_archives": 48, "independent_readbacks": 96, "build_pairs": 4,
        "same_archive_exact_requirements": True, "independent_attempt_semantics_equal": True,
        "approval_is_fixture_premise": True, "default_activation": "hold",
        "execution_authorized": False, "publication_authorized": False,
        "optimized_omission_authorized": False,
    }, sort_keys=True))


    # R3e.5: reuse the same 48 retained archives, not fresh replacements.
    # Approval is a separate process from each reader; only the parent
    # supplies the exact checked approval file to a reader.
    from test_oi10_r3e5_installed_lifecycle import (
        check_approval, check_readback, same_archive_projection,
        independent_writer_projection,
    )
    rel = "tests/structural_organization/oi10_r3e5_installed_probe.py"
    parent_rel = "tests/structural_organization/test_oi10_r3e5_installed_lifecycle.py"
    lifecycle_probe = pristine[rel]
    assert (ROOT / rel).read_bytes() == lifecycle_probe
    assert (ROOT / parent_rel).read_bytes() == pristine[parent_rel]
    lifecycle_env = {}
    approvals = {}
    required_origins = {"audit_engine/semantic_audit/evolution/" + name + ".py" for name in
                        ("envelope_admission", "envelope_preparation", "envelope_lifecycle")}
    def check_installed_process(report):
        assert report["commit"] == commit and report["isolated"] is True
        assert report["networkx_version"] == native_version
        assert required_origins <= set(report["verified_source"])
        assert all(runtime[k] == v for k,v in report["verified_source"].items())
    for label, (python, _, outside) in environments.items():
        copied = outside / "oi10_r3e5_installed_probe.py"
        copied.write_bytes(lifecycle_probe)
        assert sha(copied.read_bytes()) == sha(lifecycle_probe)
        lifecycle_env[label] = (python, copied, outside)
        root, archive_anchors, production = produced[label]
        result = json.loads(f1.command([python,"-I","-B",copied,manifest,ROOT,commit,
                                        "approve",root,archive_anchors],outside,timeout=240).decode())
        check_installed_process(result)
        assert result["anchors_sha256"] == f1.digest(archive_anchors)
        wanted = [(a, selection) for a in production["cases"] for selection in
                  ("exact_ids","observation_semantics","analysis_scope")]
        assert len(wanted) == len(result["cases"]) == 72
        assert len({a["lifecycle_request_sha256"] for a in result["cases"]}) == 72
        for approval,(archive,selection) in zip(result["cases"],wanted):
            assert approval["selection"] == selection
            check_approval(approval,archive,(root/(archive["archive_sha256"]+".json")).read_bytes())
        approved = tmp_path / ("r3e5-approved-fixtures-" + label + ".json")
        approved.write_text(json.dumps(result["cases"],sort_keys=True),encoding="utf-8")
        approvals[label] = (approved, result)
        record_testsuite_property("oi10_r3e5_approved_"+label,json.dumps(result,sort_keys=True))
    assert len({a["lifecycle_request_sha256"] for _,r in approvals.values() for a in r["cases"]}) == 144
    lifecycle_reads = {}
    invocation_ids = []
    evidence_digests = []
    for writer,(approved,approval_report) in approvals.items():
        root, archive_anchors, production = produced[writer]
        anchor_digest = f1.digest(approved)
        archive_anchor_digest = f1.digest(archive_anchors)
        for reader,(python,copied,outside) in lifecycle_env.items():
            result = json.loads(f1.command([python,"-I","-B",copied,manifest,ROOT,commit,
                                            "read",root,approved],outside,timeout=300).decode())
            check_installed_process(result)
            assert result["anchors_sha256"] == anchor_digest == f1.digest(approved)
            assert archive_anchor_digest == f1.digest(archive_anchors)
            assert len(result["cases"]) == 72
            for row,a in zip(result["cases"],approval_report["cases"]):
                assert row["archive_sha256"] == a["archive"]["archive_sha256"]
                assert all(row[k] == a["archive"][k] for k in ("mode","backend","case"))
                assert row["selection"] == a["selection"]
                check_readback(row,a)
                invocation_ids.append(row["record"]["invocation_id"])
                evidence_digests.append(row["evidence_sha256"])
            assert sum(r["record"]["status"]=="locally_reconciled" for r in result["cases"]) == 20
            assert sum(r["record"]["status"]=="blocked" for r in result["cases"]) == 52
            assert sum(r["calls"][0] for r in result["cases"]) == 20
            sample = next(a for a in approval_report["cases"] if
                a["archive"]["mode"]=="canonical" and a["archive"]["backend"]=="reference" and
                a["archive"]["case"]=="order" and a["selection"]=="exact_ids")
            assert set(result["controls"]) == {"missing","version","capability","exception","interrupt",
                "partial","inconclusive","error","refuted","identity","mutation","descriptor_change",
                "rule","finding","wrong_request","wrong_preparation"}
            for kind,row in result["controls"].items():
                if kind in ("wrong_request","wrong_preparation"):
                    assert row["calls"] == [0,0,0]
                    assert row["refusal"] == ("lifecycle_request_digest" if kind=="wrong_request" else "lifecycle_preparation_digest")
                else:
                    check_readback(row,sample)
                    invocation_ids.append(row["record"]["invocation_id"])
                    evidence_digests.append(row["evidence_sha256"])
            assert sum(r["calls"][0] for r in result["controls"].values()) == 11
            assert {p.name for p in root.iterdir()} == {r["archive_sha256"]+".json" for r in production["cases"]}
            for row in production["cases"]:
                assert f1.digest(root / (row["archive_sha256"] + ".json")) == row["archive_sha256"]
            assert sha(copied.read_bytes()) == sha(lifecycle_probe)
            lifecycle_reads[writer,reader] = result
            record_testsuite_property("oi10_r3e5_read_"+writer+"_"+reader,json.dumps(result,sort_keys=True))
        a,b = (lifecycle_reads[writer,k] for k in ("direct","rebuilt"))
        assert [same_archive_projection(r) for r in a["cases"]] == [same_archive_projection(r) for r in b["cases"]]
        for kind in a["controls"]:
            x,y = a["controls"][kind],b["controls"][kind]
            assert (same_archive_projection(x)==same_archive_projection(y) if "record" in x else x==y)
    assert len(invocation_ids) == len(set(invocation_ids)) == 344
    assert len(evidence_digests) == len(set(evidence_digests)) == 344
    assert [independent_writer_projection(r) for r in lifecycle_reads["direct","direct"]["cases"]] == [
        independent_writer_projection(r) for r in lifecycle_reads["rebuilt","direct"]["cases"]]
    record_testsuite_property("oi10_r3e5_installed_lifecycle",json.dumps({
        "commit":commit,"probe_sha256":sha(lifecycle_probe),"parent_predicate_sha256":sha(pristine[parent_rel]),
        "direct_wheel_sha256":f1.digest(direct_wheel),"rebuilt_wheel_sha256":f1.digest(rebuilt),
        "native_wheels":native_deps,"build_pairs":4,"retained_archives":48,"approved_requests":144,
        "matrix_invocations":288,"matrix_locally_reconciled":80,"matrix_blocked":208,
        "control_records":56,"control_refusals":8,"actual_service_calls_in_lifecycle":124,
        "distinct_invocation_ids":344,"same_archive_equal_except_invocation":True,
        "independent_writer_semantic_projection_equal":True,"archive_and_approval_bytes_unchanged":True,
        "approval_is_fixture_premise":True,"historical_fixture_chain_reconstructed_outside_lifecycle_trace":True,
        "execution_authorized":False,"publication_authorized":False,"currentness_established":False,
        "default_activation":"hold","optimized_omission_authorized":False,
    },sort_keys=True))
