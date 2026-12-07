"""R2b.3 detached codec + real optional-native and installed runtime.

The copied experimental functions are test harness code, not installed product.
No claim of production provenance authentication or a new replay API.
"""
import hashlib
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch
import zipfile

import pytest

import test_f1_packaging_baseline as packaging
import test_f2k6d1_optional_native as prior
import test_f2k6d2_native_integrity as operation
import test_oi09_r2a_intent_roundtrip as candidate
import test_oi09_r2b1_legacy_binding as legacy

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService as Service
from audit_engine.semantic_audit.graph.queries import GraphQuery as Q
from audit_engine.semantic_audit.graph.analysis import traversal as traversal
from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
from audit_engine.semantic_audit.evolution.reconciliation import reconcile_analysis

ROOT, BACKEND = prior.ROOT, prior.BACKEND
pytestmark = pytest.mark.skipif(BACKEND not in ("graph-tool", "snap"), reason="separate optional-native campaign")

# Literal oracle: a->b IMPORTS; b->c DEPENDS_ON; successor adds a->c IMPORTS.
CASES = [
    ("struct_all", "structural", {}, ("b",), ("b", "c"), "ALL", 1),
    ("struct_none", "structural", {"relation_types": []}, (), (), "NONE", 1),
    ("dep_unbounded", "dependency", {"max_depth": "unbounded"}, ("b", "c"), ("b", "c"), "ONLY", None),
    ("path_all", "path", {"target_entity": "c"}, ("c",), ("c",), "ALL", 10),
    ("path_none", "path", {"target_entity": "c", "relation_types": []}, (), (), "NONE", 10),
    ("path_unbounded", "path", {"target_entity": "c", "relation_types": ["IMPORTS", "DEPENDS_ON"],
                               "max_depth": "unbounded"}, ("c",), ("c",), "ONLY", None),
]


def fixture(successor):
    rows = [("a", "b", "IMPORTS"), ("b", "c", "DEPENDS_ON")]
    if successor:
        rows.append(("a", "c", "IMPORTS"))
    return SemanticGraph(nodes=[SemanticNode(n, "T") for n in "abc"],
                         edges=[SemanticEdge(a, b, r) for a, b, r in rows])


def measure(g, q, plan, backend):
    service = Service(g, traversal_backend=backend)
    engine = service.engine.traversal_engine
    cid = None
    if backend != "reference":
        assert type(engine) is NativeAdapterGraphTraversalEngine
        assert engine.backend_name == backend and engine.verify_parity
        assert engine._uses_native_local_adjacency and traversal._binding_policy(engine)
        if backend == "snap":
            assert engine.adapter.is_isolated_worker
            cid = Path(engine.adapter._container_id_file).read_text().strip()
    calls = []
    real = engine.walk
    signature = inspect.signature(traversal.GraphTraversalEngine.walk)
    def observed(*args, **kwargs):
        b = signature.bind(engine, *args, **kwargs)
        b.apply_defaults()
        v = b.arguments
        calls.append((v["start_node"], v["direction"].value, v["relation_types"],
                      v["max_depth"], v["max_visited_nodes"], v["max_steps"]))
        return real(*args, **kwargs)
    try:
        with patch.object(engine, "walk", side_effect=observed):
            result = service.analyze(q)
        expected = (plan["source_entities"][0], plan["direction"],
                    None if plan["selector"] == "ALL" else tuple(plan["ordered_relations"]),
                    plan["depth"].get("value"), plan["visited"], plan["steps"])
        assert calls == [expected]
        assert service.memory.get(result.analysis_id) is result and len(service.memory) == 1
        if plan["operation"] == "path":
            assert result.parameters["target_entity"] == plan["target"]
        if backend != "reference":
            assert result.metadata["computation_backend"] == backend
            c = result.metadata["backend_analysis_execution"]
            assert c["walks_attempted"] == c["walks_succeeded"] == c["parity_verified_walks"] == 1
            assert c["walks_failed"] == c["parity_failures"] == 0
            if plan["selector"] != "NONE":
                assert c["native_adjacency_lookups"] > 0 and c["native_edge_occurrences_read"] > 0
        return result, calls[0]
    finally:
        if cid is not None:
            engine.adapter.close()
            assert engine.adapter._process is None
            assert subprocess.run(["docker", "inspect", cid], capture_output=True, timeout=30).returncode != 0


def exercise(case, backend):
    name, kind, constraints, before_hits, after_hits, selector, depth = case
    before, after = fixture(False), fixture(True)
    q = Q("oi09-r2b3-" + name, kind, ["a"], constraints)
    request = candidate.seal(q.to_dict())
    plan = candidate.effective(q.to_dict())
    assert plan["selector"] == selector and plan["depth"].get("value") == depth
    old, old_call = measure(before, q, plan, backend)
    ref, ref_call = measure(before, q, plan, "reference")
    assert old.discovered_entities == ref.discovered_entities == before_hits
    assert old_call == ref_call and old.analysis_id == ref.analysis_id
    assert candidate.instance_id(plan, old) == candidate.instance_id(plan, ref)
    assert reconcile_analysis(old, ref).disposition.value == "analysis_equivalent"
    assert candidate.digest(candidate.wire(old.to_dict())) != candidate.digest(candidate.wire(ref.to_dict()))
    r, s, c = (candidate.wire(old.to_dict()), legacy.graph_bytes(before),
               candidate.wire(old.semantic_context.to_dict()))
    receipt = legacy.binding(r, s, c, request)
    anchor = candidate.digest(receipt)
    rebuilt, restored, route = legacy.recover(r, s, c, receipt, anchor, request)
    assert restored == plan and route == "bound_original"
    actual, actual_call = measure(after, rebuilt, restored, backend)
    direct, direct_call = measure(after, q, plan, "reference")
    assert actual_call == direct_call == old_call
    assert actual.discovered_entities == direct.discovered_entities == after_hits
    assert actual.status.value == direct.status.value == ("completed" if after_hits else "no_match")
    assert actual.observations == direct.observations and actual.evidence == direct.evidence
    assert reconcile_analysis(actual, direct).disposition.value == "analysis_equivalent"
    assert candidate.instance_id(plan, actual) == candidate.instance_id(plan, direct)
    assert candidate.instance_id(plan, old) != candidate.instance_id(plan, actual)
    assert r == candidate.wire(old.to_dict())
    refusals = []
    with patch.object(Service, "analyze", side_effect=AssertionError("unexpected analysis")) as spy:
        try:
            legacy.recover(r, s, c, receipt + b" ", anchor, request)
        except ValueError as exc:
            assert str(exc) == "binding_digest"
            refusals.append(str(exc))
        else:
            raise AssertionError("altered receipt admitted")
        if kind in ("structural", "path") and selector in ("ALL", "NONE"):
            missing = legacy.binding(r, s, c)
            try:
                legacy.recover(r, s, c, missing, candidate.digest(missing))
            except ValueError as exc:
                assert str(exc) == "ambiguous_intent"
                refusals.append(str(exc))
            else:
                raise AssertionError("unbound original admitted")
        assert spy.call_count == 0
    return {"case": name, "plan": plan, "before_hits": before_hits, "after_hits": after_hits,
            "old_call": old_call, "successor_call": actual_call,
            "binding_sha256": anchor, "request_sha256": candidate.digest(request),
            "old_semantic_instance": candidate.instance_id(plan, old),
            "new_semantic_instance": candidate.instance_id(plan, actual),
            "native_result_sha256": candidate.digest(candidate.wire(actual.to_dict())),
            "reference_result_sha256": candidate.digest(candidate.wire(direct.to_dict())),
            "native_counters_before": old.metadata["backend_analysis_execution"],
            "native_counters_after": actual.metadata["backend_analysis_execution"],
            "refusals": refusals, "refusal_analysis_calls": 0,
            "snapshot_changed": True, "route": route}


def emit(record, label, value):
    record("oi09_r2b3_" + label, candidate.wire({"source": os.environ["AE46_SOURCE_SHA"],
        "backend": BACKEND, **value}).decode("ascii"))


@pytest.mark.parametrize("case", CASES, ids=[c[0] for c in CASES])
def test_native_bound_intent(case, record_testsuite_property):
    prior.pin()
    emit(record_testsuite_property, case[0], exercise(case, BACKEND))


# Copy the *actual* qualified candidate functions verbatim into a detached
# test harness. No test module, package or checkout path is imported by child.
def detached_probe():
    prefix = """import hashlib,inspect,json,sys,sysconfig,subprocess,types
from pathlib import Path
from unittest.mock import patch
target=Path(sys.argv[1]).resolve()
checkout=Path(sys.argv[2]).resolve()
backend=sys.argv[3]
deps=sorted(set(sysconfig.get_path(name) for name in ("purelib","platlib")))
sys.path[:0]=[str(target)]+deps
assert not any(Path(p).resolve().is_relative_to(checkout) for p in sys.path if p)
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService as Service
from audit_engine.semantic_audit.graph.queries import GraphQuery as Q
from audit_engine.semantic_audit.graph.analysis import traversal as traversal
from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
from audit_engine.semantic_audit.evolution.reconciliation import reconcile_analysis
"""
    csrc = "\n".join(inspect.getsource(getattr(candidate, n)) for n in
        ("require", "wire", "digest", "text_id", "effective", "seal", "decode", "intent_id", "instance_id"))
    lsrc = "\n".join(inspect.getsource(getattr(legacy, n)) for n in
        ("graph_bytes", "legacy_parameters", "binding", "recover"))
    cvars = {n: getattr(candidate, n) for n in ("SCHEMA", "LIMIT", "KINDS", "DEFAULTS", "DEP")}
    lvars = {n: getattr(legacy, n) for n in ("PRODUCER", "SCHEMA", "PINS")}
    setup = (
        "candidate=types.ModuleType('detached_candidate')\n"
        "candidate.__dict__.update(Q=Q,json=json,hashlib=hashlib)\n"
        "candidate.__dict__.update(" + repr(cvars) + ")\n"
        "exec(compile(" + repr(csrc) + ",'detached_candidate','exec'),candidate.__dict__)\n"
        "legacy=types.ModuleType('detached_legacy')\n"
        "legacy.__dict__.update(Q=Q,json=json,candidate=candidate,wire=candidate.wire,digest=candidate.digest,require=candidate.require)\n"
        "legacy.__dict__.update(" + repr(lvars) + ")\n"
        "exec(compile(" + repr(lsrc) + ",'detached_legacy','exec'),legacy.__dict__)\n"
    )
    body = "\n".join(inspect.getsource(f) for f in (fixture, measure, exercise))
    tail = """
values=[exercise(case,backend) for case in CASES]
origins={}
for name,module in tuple(sys.modules.items()):
    filename=getattr(module,'__file__',None)
    if filename:
        path=Path(filename).resolve()
        assert not path.is_relative_to(checkout),(name,str(path))
        if name.split('.')[0] in ('audit_engine','graph_engine'):
            assert path.is_relative_to(target),(name,str(path))
            origins[name]=str(path)
assert origins and not any(n.startswith('test_oi09') for n in sys.modules)
print(json.dumps({'cases':values,'origins':origins,'explicit_dependency_paths':deps,
                  'no_checkout_imports':True,'candidate_in_wheel':False},sort_keys=True))
"""
    return prefix + setup + body + "\nCASES=" + repr(CASES) + "\n" + tail


def test_installed_bound_intent(tmp_path, record_testsuite_property):
    prior.pin()
    archive, source = tmp_path / "source.tar", tmp_path / "source"
    archive.write_bytes(packaging.git("archive", "--format=tar", "HEAD"))
    packaging.unpack_tar(archive, source)
    wheel = packaging.build(source, tmp_path / "wheel", "build_wheel")
    runtime = {p: b for p, b in {**prior.PINS, **legacy.PINS}.items()
               if p.startswith(("audit_engine/", "graph_engine/"))}
    with zipfile.ZipFile(wheel) as z:
        assert z.testzip() is None and not any(p.startswith("tests/") for p in z.namelist())
        assert all(z.read(p) == (ROOT / p).read_bytes() for p in runtime)
    target, outside = tmp_path / "target", tmp_path / "outside"
    outside.mkdir()
    packaging.command([sys.executable, "-I", "-m", "pip", "--isolated", "install",
                       "--no-index", "--no-deps", "--target", target, wheel], outside, timeout=240)
    assert all((target / p).read_bytes() == (ROOT / p).read_bytes() for p in runtime)
    probe = detached_probe()
    value = json.loads(packaging.command([sys.executable, "-I", "-S", "-c", probe,
                                          target, ROOT, BACKEND], outside, timeout=300))
    assert len(value["cases"]) == len(CASES) and value["no_checkout_imports"]
    emit(record_testsuite_property, "installed", {"wheel_sha256": packaging.digest(wheel),
         "probe_sha256": hashlib.sha256(probe.encode()).hexdigest(),
         "codec_source_blobs": {"r2a": "67c2bc41d87207acd6266772bc34ff8824a48019",
                                "r2b1": "f54566467ec85e7fd3c3c85ce7fc0e1fb52f2a1b"},
         "runtime_blobs": runtime, "probe": value,
         "scope": "installed runtime plus detached copied experimental functions; not installed production codec"})
