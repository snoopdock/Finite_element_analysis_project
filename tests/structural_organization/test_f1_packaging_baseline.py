"""F1b post-relocation distribution contract, compared to G3.0.2 baseline.

Trusted pinned source, disposable builds and installs, no dependency downloads.
Historical absence-of-GE checks remain available at the G3.0.2 tested commit.
"""
from __future__ import annotations

import ast
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import tomllib
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]
MODEL = "audit_engine/semantic_audit/core/semantic_graph.py"
ENUM = "audit_engine/semantic_audit/graph/analysis/models.py"
SCHEMAS = {
    "audit_engine/decision_ledger/schemas/" + name
    for name in ("ledger-event-v1.schema.json", "evidence-bundle-v1.schema.json",
                 "trust-configuration-v1.schema.json")
}
DOMAIN_DATA = {"graph_engine/impact_schema.json", "graph_engine/impact_profiles/GE-03.yaml"}
GE_FILES = {"graph_engine/__init__.py", "graph_engine/model/__init__.py",
            "graph_engine/model/semantic_graph.py", "graph_engine/contracts/__init__.py",
            "graph_engine/contracts/traversal.py"}
F2C_FILES = {"graph_engine/queries/__init__.py", "graph_engine/queries/results.py"}
F2D5_FILES = {"graph_engine/queries/membership.py"}
F2E4_FILES = {"graph_engine/model/edge_projection.py"}
F2I3A_FILES = {"graph_engine/contracts/selector_preparation.py"}
F2J4_FILES = {"graph_engine/algorithms/__init__.py", "graph_engine/algorithms/strong_components.py"}
F2K6_FILES = {"graph_engine/algorithms/bounded_traversal.py"}
P6F3_FILES = {"graph_engine/model/snapshot_integrity.py"}
P732_FILES = {"graph_engine/model/versioned_snapshot.py"}
OI09_R3_1_FILES = {"audit_engine/semantic_audit/graph/analysis/intent_capture.py"}
OI09_R3_2A_FILES = {"audit_engine/semantic_audit/evolution/intent_replay.py"}
OI09_R3_2B_FILES = {"audit_engine/semantic_audit/evolution/legacy_intent.py"}
OI09_R3_2C1_FILES = {"audit_engine/semantic_audit/evolution/intent_execution.py"}
OI09_R3_2C2_FILES = {"audit_engine/semantic_audit/evolution/intent_archive.py"}
OI10_R2_FILES = {"audit_engine/semantic_audit/evolution/conservative_path.py"}
OI10_R3C4A_FILES = {"audit_engine/semantic_audit/graph/analysis/ordered_capture.py", "audit_engine/semantic_audit/evolution/ordered_admission.py"}
OI10_R3C4B_FILES = {"audit_engine/semantic_audit/graph/analysis/canonical_capture.py", "audit_engine/semantic_audit/evolution/canonical_admission.py"}
OI10_R3D1_FILES = {"audit_engine/semantic_audit/evolution/envelope_catalog.py"}
OI10_R3D2_FILES = {"audit_engine/semantic_audit/evolution/envelope_replay.py"}
OI10_R3D3_FILES = {"audit_engine/semantic_audit/evolution/envelope_link.py", "audit_engine/semantic_audit/evolution/envelope_archive.py"}
OI10_R3D4_FILES = {"audit_engine/semantic_audit/evolution/envelope_planning.py"}
OI10_R3E2_FILES = {"audit_engine/semantic_audit/evolution/envelope_admission.py"}
OI10_R3E3_FILES = {"audit_engine/semantic_audit/evolution/envelope_preparation.py"}
OI10_R3E4_FILES = {"audit_engine/semantic_audit/evolution/envelope_lifecycle.py"}
OI10_R4B_FILES = {"audit_engine/semantic_audit/integration/envelope_route_assessment.py"}
REQUIRED = {MODEL, ENUM} | SCHEMAS | GE_FILES | F2C_FILES | F2D5_FILES | F2E4_FILES | F2I3A_FILES | F2J4_FILES | F2K6_FILES | P6F3_FILES | P732_FILES | OI09_R3_1_FILES | OI09_R3_2A_FILES | OI09_R3_2B_FILES | OI09_R3_2C1_FILES | OI09_R3_2C2_FILES | OI10_R2_FILES | OI10_R3C4A_FILES | OI10_R3C4B_FILES | OI10_R3D1_FILES | OI10_R3D2_FILES | OI10_R3D3_FILES | OI10_R3D4_FILES | OI10_R3E2_FILES | OI10_R3E3_FILES | OI10_R3E4_FILES | OI10_R4B_FILES
# Sorted JSON member-list digests from verified G3.0.2 artifact 15565334736.
BASELINE_WHEEL_MEMBERS = "6a2debdb0dda3159f9154f500ca4a2df00b548149ae5428dc79e640b4a1ef2e5"
BASELINE_SDIST_MEMBERS = "e8bd0389a804898c50dbddb83428fbdafe463b1d4a894ec7d8bee4026aa20aa6"


def member_digest(names):
    return hashlib.sha256(json.dumps(sorted(names), separators=(",", ":"),
                                     ensure_ascii=True).encode()).hexdigest()

MAX_BYTES = 128 * 1024 * 1024


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def command(args, cwd, timeout=180):
    env = {k: v for k, v in os.environ.items()
           if k not in {"PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"} and not k.startswith("PIP_")}
    env.update(PIP_NO_INDEX="1", PIP_DISABLE_PIP_VERSION_CHECK="1",
               PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([str(x) for x in args], cwd=cwd, env=env, capture_output=True,
                       timeout=timeout, check=False)
    assert p.returncode == 0, (
        f"{args[:4]} failed ({p.returncode}):\n"
        + (p.stdout + b"\n" + p.stderr).decode("utf-8", "replace")[-8000:]
    )
    return p.stdout


def git(*args):
    return command(["git", "-C", ROOT, *args], ROOT)


def safe_name(name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or "\\" in name or ".." in p.parts or not p.parts:
        raise ValueError(f"unsafe archive member: {name!r}")
    return p


def unpack_tar(archive, target):
    """Extract only ordinary file/dir entries, never links/devices."""
    target.mkdir()
    with tarfile.open(archive, "r:*") as stream:
        seen = set()
        total = 0
        for member in stream:
            path = safe_name(member.name)
            if path in seen:
                raise ValueError(f"duplicate archive path: {path}")
            seen.add(path)
            destination = target.joinpath(*path.parts)
            if member.isdir():
                destination.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                total += member.size
                if total > MAX_BYTES:
                    raise ValueError("archive byte budget exceeded")
                destination.parent.mkdir(parents=True, exist_ok=True)
                source = stream.extractfile(member)
                if source is None:
                    raise ValueError(f"unreadable archive member: {path}")
                with source, destination.open("xb") as out:
                    shutil.copyfileobj(source, out)
            else:
                raise ValueError(f"nonregular archive member: {path}")
        return sorted(str(p) for p in seen)


def stdlib_import_violations(source):
    """Narrow static guard for the standalone model/enum source files only."""
    violations = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                violations.append((node.lineno, "relative import"))
                continue
            modules = [node.module or ""]
        else:
            continue
        for module in modules:
            if module.split(".")[0] not in sys.stdlib_module_names:
                violations.append((node.lineno, module))
    return sorted(violations)


def test_f1_narrow_stdlib_boundary_with_negative_controls():
    assert stdlib_import_violations("from dataclasses import dataclass\nimport enum") == []
    assert stdlib_import_violations("import audit_engine\nfrom networkx import Graph") == [
        (1, "audit_engine"), (2, "networkx"),
    ]
    assert stdlib_import_violations("from .other import X") == [(1, "relative import")]
    for rel in sorted(GE_FILES | F2D5_FILES | F2E4_FILES | F2I3A_FILES | {"graph_engine/queries/results.py"}):
        assert stdlib_import_violations(git("show", "HEAD:" + rel).decode("utf-8")) == []
    init = git("show", "HEAD:graph_engine/algorithms/__init__.py").decode("utf-8")
    assert stdlib_import_violations(init) == []
    leaf = git("show", "HEAD:graph_engine/algorithms/strong_components.py").decode("utf-8")
    violations = stdlib_import_violations(leaf)
    assert violations == [(4, "graph_engine.model.semantic_graph")]
    assert any(isinstance(n, ast.ImportFrom) and n.module == "graph_engine.model.semantic_graph"
               and [(a.name, a.asname) for a in n.names] == [("SemanticEdge", None)]
               for n in ast.walk(ast.parse(leaf)))
    witness = git("show", "HEAD:graph_engine/model/snapshot_integrity.py").decode("utf-8")
    imports = [n for n in ast.walk(ast.parse(witness)) if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert len(imports) == 1 and isinstance(imports[0], ast.ImportFrom)
    assert imports[0].module == "graph_engine.model.semantic_graph" and imports[0].level == 0
    assert [(a.name, a.asname) for a in imports[0].names] == [
        ("SemanticGraph", None), ("SemanticNode", None), ("SemanticEdge", None)]


@pytest.mark.parametrize("name", ["../outside", "/absolute", "a/../../outside", "a\\b"])
def test_f1_archive_path_guard(name):
    with pytest.raises(ValueError):
        safe_name(name)


def test_f1_existing_package_configuration_is_characterized():
    config = tomllib.loads(git("show", "HEAD:pyproject.toml").decode())
    packages = config["tool"]["setuptools"]["packages"]["find"]
    assert packages["namespaces"] is True
    assert "audit_engine*" in packages["include"]
    assert {p for p in packages["include"] if p.startswith("graph_engine")} == {
        "graph_engine", "graph_engine.model", "graph_engine.contracts", "graph_engine.queries",
        "graph_engine.algorithms"
    }
    assert config["tool"]["setuptools"]["exclude-package-data"]["graph_engine"] == [
        "impact_schema.json", "impact_profiles/*", "impact_profiles/**/*"
    ]
    assert "graph-core" in config["project"]["optional-dependencies"]
    assert "graph-igraph" in config["project"]["optional-dependencies"]
    manifest = git("show", "HEAD:MANIFEST.in").decode()
    assert "include audit_engine/decision_ledger/schemas/*.json" in manifest
    assert "prune audit_engine/decision_ledger/records" in manifest
    assert "exclude graph_engine/impact_schema.json" in manifest
    assert "prune graph_engine/impact_profiles" in manifest
    for path in DOMAIN_DATA:
        assert git("show", "HEAD:" + path)


def build(source, output, kind):
    output.mkdir()
    code = (
        "import sys; from setuptools import build_meta; "
        "getattr(build_meta, sys.argv[1])(sys.argv[2])"
    )
    command([sys.executable, "-I", "-c", code, kind, output], source, timeout=240)
    files = list(output.iterdir())
    assert len(files) == 1, [p.name for p in files]
    return files[0]


def wheel_manifest(path, expected):
    with zipfile.ZipFile(path) as archive:
        members = archive.infolist()
        names = [str(safe_name(m.filename)) for m in members if not m.is_dir()]
        assert len(names) == len(set(names))
        assert sum(m.file_size for m in members) <= MAX_BYTES
        assert archive.testzip() is None
        check_members(names)
        for rel, content in expected.items():
            assert archive.read(rel) == content, rel
        metadata = [n for n in names if n.endswith(".dist-info/METADATA")]
        assert len(metadata) == 1
        data = archive.read(metadata[0]).decode("utf-8")
        assert "Provides-Extra: graph-core" in data
        assert "Provides-Extra: graph-igraph" in data
        # The dependency contract is recorded rather than inferring it from installed libs.
        return {"sha256": digest(path), "members": sorted(names),
                "metadata_requirements": [s for s in data.splitlines()
                                          if s.startswith(("Requires-Dist:", "Provides-Extra:", "Requires-Python:"))],
                "compiled_or_cache_members": [n for n in names if n.endswith(".pyc") or "/__pycache__/" in n]}


def check_members(names):
    names = set(names)
    assert REQUIRED <= names, sorted(REQUIRED - names)
    assert not any(n.startswith("audit_engine/decision_ledger/records/") for n in names)
    assert {n for n in names if n.startswith("graph_engine/")} == GE_FILES | F2C_FILES | F2D5_FILES | F2E4_FILES | F2I3A_FILES | F2J4_FILES | F2K6_FILES | P6F3_FILES | P732_FILES
    assert not any(n.endswith(".pyc") or "/__pycache__/" in n for n in names)
    assert not (DOMAIN_DATA & names)


INSTALL_PROBE = r"""
import hashlib
import importlib.metadata
import importlib.util
import json
from pathlib import Path
import pickle
import sys
assert sys.prefix != sys.base_prefix
for name in ("networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib"):
    assert importlib.util.find_spec(name) is None, name
order = sys.argv[1]
if order == "new-first":
    from graph_engine.model import snapshot_integrity
    assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
    from graph_engine.model.edge_projection import project_edge_record
    assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
    from graph_engine.queries.membership import missing_node_ids
    assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
    from graph_engine.contracts.traversal import TraversalDirection as CanonicalDirection
    assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
    assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
    from audit_engine.semantic_audit.core import semantic_graph as legacy
else:
    assert order == "old-first"
    from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection as OldDirection
    from graph_engine.contracts.traversal import TraversalDirection as CanonicalDirection
    assert OldDirection is CanonicalDirection
    from audit_engine.semantic_audit.core import semantic_graph as legacy
    from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from graph_engine.model import snapshot_integrity
witness_file = Path(snapshot_integrity.__file__).resolve()
assert witness_file.is_relative_to(Path(sys.prefix).resolve())
assert hashlib.sha256(witness_file.read_bytes()).hexdigest() == "8413251cb74b3b585d7282ae15637ad73c38d06df214e296acbf575344a126e3"
from graph_engine.queries.membership import missing_node_ids
assert missing_node_ids(type('Graph', (), {'has_node': lambda self, n: n == 'a'})(), ['a', ' b ', ' b ']) == [' b ', ' b ']
assert Path(sys.modules[missing_node_ids.__module__].__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
for cls in (SemanticGraph, SemanticNode, SemanticEdge):
    assert getattr(legacy, cls.__name__) is cls
    assert cls.__module__ == "graph_engine.model.semantic_graph"
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection, VerificationStatus
from audit_engine.semantic_audit.graph.analysis import TraversalDirection as PublicDirection
assert PublicDirection is TraversalDirection is CanonicalDirection
assert CanonicalDirection.__module__ == "graph_engine.contracts.traversal"
assert [x.value for x in CanonicalDirection] == ["outgoing", "incoming", "both"]
assert json.dumps(CanonicalDirection.BOTH) == '"both"'
assert TraversalDirection("both") is TraversalDirection.BOTH
assert VerificationStatus.OBSERVED.value == "observed"
graph = SemanticGraph()
graph.add_node(SemanticNode("a", "T"))
graph.add_edge(SemanticEdge("a", "a", "R"))
assert graph.to_dict() == {"nodes": [{"id": "a", "type": "T", "attributes": {}, "metadata": {}}],
                           "edges": [{"source": "a", "target": "a", "relation": "R",
                                      "attributes": {}, "metadata": {}}]}
payload = snapshot_integrity.plain_payload(graph, SemanticGraph.to_dict)
witness = snapshot_integrity.freeze_ordered(payload)
assert snapshot_integrity.equal_ordered(payload, witness)
graph.nodes[0].attributes["changed"] = True
assert not snapshot_integrity.equal_ordered(graph.to_dict(), witness)
assert pickle.loads(b"caudit_engine.semantic_audit.core.semantic_graph\nSemanticGraph\n.") is SemanticGraph
assert pickle.loads(b"caudit_engine.semantic_audit.graph.analysis.models\nTraversalDirection\n.") is TraversalDirection
for cls in (SemanticGraph, SemanticNode, SemanticEdge, TraversalDirection):
    module = sys.modules[cls.__module__]
    assert Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()), module.__file__
assert not ({"networkx", "scipy", "igraph", "graph_tool", "snap", "rdflib"} & set(sys.modules))
print(json.dumps({"distribution": importlib.metadata.version("fea_pipeline"),
                  "defining_modules": {cls.__name__: cls.__module__ for cls in
                                       (SemanticGraph, SemanticNode, SemanticEdge, TraversalDirection)},
                  "optional_backends_absent": True, "legacy_imports": "passed",
                  "snapshot_integrity_installed_sha256": hashlib.sha256(witness_file.read_bytes()).hexdigest(),
                  "snapshot_integrity_mutation_probe": "passed"}, sort_keys=True))
"""


def install_probe(wheel, temp, label):
    environment = temp / ("venv-" + label)
    outside = temp / ("outside-" + label)
    outside.mkdir()
    command([sys.executable, "-I", "-m", "venv", environment], outside)
    python = environment / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    command([python, "-I", "-m", "pip", "--isolated", "install", "--no-index",
             "--no-deps", "--no-compile", wheel], outside)
    return {order: json.loads(command([python, "-I", "-c", INSTALL_PROBE, order], outside).decode())
            for order in ("new-first", "old-first")}


# Same independent probe in isolated source, direct-wheel and rebuilt-wheel
# processes. Explicit source insertion occurs only in the source cell.
P733_PROBE = r"""
import hashlib, importlib.util, json, math, sys, time
from pathlib import Path
from dataclasses import replace
root = Path(sys.argv[1]).resolve() if sys.argv[1] != "-" else Path(sys.prefix).resolve()
source = sys.argv[1] != "-"
order = sys.argv[2]
assert sys.prefix != sys.base_prefix
if source:
    sys.path.insert(0,str(root))
name = "graph_engine.model.versioned_snapshot"
assert name not in sys.modules
if order == "legacy-first":
    from audit_engine.semantic_audit.core import semantic_graph as legacy
    assert name not in sys.modules
else:
    assert order == "neutral-first"
    from graph_engine.model.semantic_graph import SemanticGraph
    assert name not in sys.modules
    assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
from graph_engine.model import versioned_snapshot as v
from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
if order == "neutral-first":
    assert not any(n == "audit_engine" or n.startswith("audit_engine.") for n in sys.modules)
    from audit_engine.semantic_audit.core import semantic_graph as legacy
assert legacy.SemanticGraph is SemanticGraph
assert legacy.SemanticNode is SemanticNode and legacy.SemanticEdge is SemanticEdge
for module in (v,sys.modules[SemanticGraph.__module__],legacy):
    assert Path(module.__file__).resolve().is_relative_to(root)
for name in ("networkx","scipy","igraph","graph_tool","snap","rdflib"):
    assert importlib.util.find_spec(name) is None and name not in sys.modules
start=time.perf_counter()
def tag(x):
    if x is None:return ["null"]
    if type(x) is bool:return ["bool",x]
    if type(x) is int:return ["int",str(x)]
    if type(x) is float:return ["float",x.hex()]
    if type(x) is str:return ["str",x]
    if type(x) is list:return ["list",[tag(y) for y in x]]
    if type(x) is dict:return ["map",[[tag(k),tag(y)] for k,y in x.items()]]
    raise AssertionError("oracle type")
def wire(rows):
    return json.dumps(tag(rows),ensure_ascii=True,separators=(",",":")).encode("ascii")
def refusal(fn):
    try:fn()
    except v.SnapshotRefusal:return
    raise AssertionError("expected typed refusal")
attrs={"vals":[True,1,1.0,-0.0,0.0,None,"é𝄞"],"z":{},"a":[]}
nodes=[["a","T",attrs,{}],["b","T",{},{}]]
edges=[["a","b","R",attrs,{}],["a","a","loop",{},{}],["a","b","R",attrs,{}]]
g=SemanticGraph([SemanticNode(*r) for r in nodes],[SemanticEdge(*r) for r in edges])
expected=wire([nodes,edges]);raw=v.encode_working_graph(g)
assert raw==expected and v.encode_working_graph(v.decode_graph(raw))==expected
clone=v.decode_graph(raw)
assert clone.nodes[0].attributes is not clone.edges[0].attributes
assert clone.edges[0] is not clone.edges[2]
assert math.copysign(1,clone.nodes[0].attributes["vals"][3])==-1
reg=v.SnapshotRegistry();owner=reg.open("pilot",raw);s0=owner.capture()
assert s0.version.digest==hashlib.sha256(b"graph-engine/ordered-snapshot/v1\0"+raw).hexdigest()
assert s0.occurrences==tuple((s0.version,i) for i in range(3))
foreign=v.SnapshotRegistry().open("pilot",raw).capture()
assert foreign.version==s0.version
token,work=owner.checkout();assert token is s0.version
work.nodes[0].attributes["changed"]=True
changed=v.encode_working_graph(work)
assert owner.capture() is s0 and changed!=raw
for fn in (lambda:reg.open("pilot",raw),lambda:reg.open("invalid",g),
           lambda:owner.commit(foreign.version,1,raw),
           lambda:owner.commit(replace(token),1,raw),
           lambda:owner.commit(token,True,raw),
           lambda:owner.commit(token,2,raw),
           lambda:owner.commit(token,1,b"bad")):
    refusal(fn);assert owner.capture() is s0
s1=owner.commit(token,1,raw)
assert s1 is not s0 and s1.version!=s0.version and s1.raw==s0.raw
assert owner.commit(token,1,raw) is s1
refusal(lambda:owner.commit(token,1,changed))
assert owner.capture() is s1
s2=owner.commit(s1.version,2,changed)
refusal(lambda:owner.commit(token,1,raw))
assert owner.capture() is s2
def graph(x):return SemanticGraph([SemanticNode("n","t",{"x":x})],[])
def nested(n):
    x=None
    for _ in range(n):x=[x]
    return x
padding=262144-len(wire([[["n","t",{"x":""},{}]],[]]))
limits=[]
for label,good,bad in (("depth",nested(12),nested(13)),
                       ("values",[None]*4086,[None]*4087),
                       ("integer",2**4096-1,2**4096),
                       ("bytes","x"*padding,"x"*(padding+1))):
    want=wire([[["n","t",{"x":good},{}]],[]])
    over=wire([[["n","t",{"x":bad},{}]],[]])
    assert v.encode_working_graph(graph(good))==want
    assert v.encode_working_graph(v.decode_graph(want))==want
    refusal(lambda:v.encode_working_graph(graph(bad)))
    refusal(lambda:v.decode_graph(over))
    limits.append([label,len(want),len(over)])
assert limits[-1][1:]==[262144,262145]
malformed=[raw+b" ",bytearray(raw),b"["*5000,b'["int",1]',
           b'["map",[[["str","x"],["null"]],[["str","x"],["null"]]]]',
           b'["str","\\ud800"]',wire([[["a","T",{},{}],["a","T",{},{}]],[]]),
           wire([[["a","T",{},{}]],[["a","b","R",{},{}]]])]
for bad in malformed:refusal(lambda:v.decode_graph(bad))
# Legacy graph remains mutable and class-identical; opt-in is detached.
g.nodes[0].attributes["legacy"]=True
assert g.to_dict()["nodes"][0]["attributes"]["legacy"] is True
assert v.encode_working_graph(v.decode_graph(s0.raw))==expected
print(json.dumps({"semantic":{"module_sha256":hashlib.sha256(Path(v.__file__).read_bytes()).hexdigest(),
      "wire_sha256":hashlib.sha256(raw).hexdigest(),"digest":s0.version.digest,
      "occurrences":len(s0.occurrences),"limits":limits,"malformed_refusals":len(malformed),
      "owner_preflight_refusals":7,"foreign_equal_token_refused":True,"retry_identity":True,
      "final_revision":s2.version.revision,"legacy_identity":True,"optional_backends_absent":True,
      "explicit_import_only":True,"source_stability_inferred":False},
      "elapsed_seconds":time.perf_counter()-start},sort_keys=True))
"""


def p733_probe_matrix(temp, source, expected):
    results={}
    for label,mode,src in (("source","direct",str(source.resolve())),
                           ("direct-wheel","direct","-"),
                           ("rebuilt-wheel","rebuilt","-")):
        environment=temp/("venv-"+mode)
        outside=temp/("outside-"+mode)
        python=environment/("Scripts/python.exe" if os.name=="nt" else "bin/python")
        for order in ("neutral-first","legacy-first"):
            key=label+"/"+order
            results[key]=json.loads(command([python,"-I","-c",P733_PROBE,src,order],outside).decode())
    assert len(results)==6
    semantics=[r["semantic"] for r in results.values()]
    assert all(s==semantics[0] for s in semantics)
    assert semantics[0]["module_sha256"]==hashlib.sha256(expected["graph_engine/model/versioned_snapshot.py"]).hexdigest()
    assert all(r["elapsed_seconds"]>=0 for r in results.values())
    return {"semantics":semantics[0],"observations":{k:r["elapsed_seconds"] for k,r in results.items()},
            "source_and_installed_equivalent":True,"wheel_builds_reused":True,
            "claim":"bounded single-process fixture qualification, not general resource or backend performance proof"}


def test_f1_clean_distribution_baseline(tmp_path, record_testsuite_property):
    # Reconstruct the exact tracked source, not a mutable checkout or cached build.
    commit = git("rev-parse", "HEAD").decode().strip()
    expected = {p: git("show", commit + ":" + p) for p in REQUIRED}
    record_testsuite_property("f1_package_builder", json.dumps({
        "commit": commit, "python": sys.version,
        "setuptools": importlib.metadata.version("setuptools"),
        "pip": importlib.metadata.version("pip"),
        "wheel": next((d.version for d in importlib.metadata.distributions()
                       if d.metadata["Name"].lower() == "wheel"), None),
        "build_isolation": False, "dependency_downloads": False,
    }, sort_keys=True))
    archive = tmp_path / "source.tar"
    archive.write_bytes(git("archive", "--format=tar", commit))
    first = tmp_path / "source-for-sdist"
    second = tmp_path / "source-for-wheel"
    unpack_tar(archive, first)
    unpack_tar(archive, second)
    for source in (first, second):
        for p, content in expected.items():
            assert (source / p).read_bytes() == content
        for p in DOMAIN_DATA:
            assert (source / p).is_file()
    sdist = build(first, tmp_path / "sdist", "build_sdist")
    direct_wheel = build(second, tmp_path / "direct-wheel", "build_wheel")
    expanded = tmp_path / "expanded-sdist"
    unpack_tar(sdist, expanded)
    roots = list(expanded.iterdir())
    assert len(roots) == 1 and roots[0].is_dir()
    source = roots[0]
    names = sorted(p.relative_to(source).as_posix() for p in source.rglob("*") if p.is_file())
    check_members(names)
    for p, content in expected.items():
        assert (source / p).read_bytes() == content
    rebuilt = build(source, tmp_path / "rebuilt-wheel", "build_wheel")
    direct = wheel_manifest(direct_wheel, expected)
    indirect = wheel_manifest(rebuilt, expected)
    report = {
        "commit": commit, "source_archive_sha256": digest(archive),
        "sdist": {"sha256": digest(sdist), "members": names,
                  "compiled_or_cache_members": [n for n in names if n.endswith(".pyc") or "/__pycache__/" in n]},
        "direct_wheel": direct, "sdist_rebuilt_wheel": indirect,
        "wheel_member_difference": {
            "direct_only": sorted(set(direct["members"]) - set(indirect["members"])),
            "rebuilt_only": sorted(set(indirect["members"]) - set(direct["members"])),
        },
        "direct_install": install_probe(direct_wheel, tmp_path, "direct"),
        "sdist_rebuilt_install": install_probe(rebuilt, tmp_path, "rebuilt"),
    }
    record_testsuite_property("f1_distribution_baseline", json.dumps(report, sort_keys=True))
    assert direct["metadata_requirements"] == indirect["metadata_requirements"]
    # Compare exact old membership after removing the five F1 and two F2c additions.
    # Builder/metadata layout drift is a reviewable failure, not silently normalized.
    assert member_digest(set(names) - GE_FILES - F2C_FILES - F2D5_FILES - F2E4_FILES - F2I3A_FILES - F2J4_FILES - F2K6_FILES - P6F3_FILES - P732_FILES - OI09_R3_1_FILES - OI09_R3_2A_FILES - OI09_R3_2B_FILES - OI09_R3_2C1_FILES - OI09_R3_2C2_FILES - OI10_R2_FILES - OI10_R3C4A_FILES - OI10_R3C4B_FILES - OI10_R3D1_FILES - OI10_R3D2_FILES - OI10_R3D3_FILES - OI10_R3D4_FILES - OI10_R3E2_FILES - OI10_R3E3_FILES - OI10_R3E4_FILES - OI10_R4B_FILES) == BASELINE_SDIST_MEMBERS
    for wheel in (direct, indirect):
        assert member_digest(set(wheel["members"]) - GE_FILES - F2C_FILES - F2D5_FILES - F2E4_FILES - F2I3A_FILES - F2J4_FILES - F2K6_FILES - P6F3_FILES - P732_FILES - OI09_R3_1_FILES - OI09_R3_2A_FILES - OI09_R3_2B_FILES - OI09_R3_2C1_FILES - OI09_R3_2C2_FILES - OI10_R2_FILES - OI10_R3C4A_FILES - OI10_R3C4B_FILES - OI10_R3D1_FILES - OI10_R3D2_FILES - OI10_R3D3_FILES - OI10_R3D4_FILES - OI10_R3E2_FILES - OI10_R3E3_FILES - OI10_R3E4_FILES - OI10_R4B_FILES) == BASELINE_WHEEL_MEMBERS
    baseline_config = ["Requires-Python: >=3.11", "Requires-Dist: requests<3.0.0,>=2.31.0",
                       "Requires-Dist: pyyaml<7.0.0,>=6.0.0", "Requires-Dist: cryptography<47.0.0,>=44.0.0",
                       "Provides-Extra: dev", 'Requires-Dist: pytest>=7.0.0; extra == "dev"',
                       "Provides-Extra: graph-core", 'Requires-Dist: networkx<4.0,>=3.2; extra == "graph-core"',
                       'Requires-Dist: scipy<2.0,>=1.11; extra == "graph-core"',
                       'Requires-Dist: igraph<2.0,>=0.11; extra == "graph-core"',
                       "Provides-Extra: graph-igraph", 'Requires-Dist: igraph<2.0,>=0.11; extra == "graph-igraph"']
    assert sorted(direct["metadata_requirements"]) == sorted(baseline_config)
    qualification = p733_probe_matrix(tmp_path, first, expected)
    record_testsuite_property("oi10_p7_3_3_installed_source_equivalence", json.dumps(qualification, sort_keys=True))
    # This experiment intentionally does not equate archive bytes or assert
    # whole-repository installation correctness from four import probes.
