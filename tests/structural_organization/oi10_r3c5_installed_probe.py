"""Detached installed R3c.5 probe; standalone stdlib harness, actual product APIs."""
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import sys
import sysconfig

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.evolution.ordered_admission import read_ordered
from audit_engine.semantic_audit.evolution.canonical_admission import read_canonical
from audit_engine.semantic_audit.evolution.intent_execution import _materialize
from audit_engine.semantic_audit.graph.analysis.memory import GraphAnalysisMemory


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def graph(order):
    return SemanticGraph([SemanticNode(n, "Module") for n in "abc"],
                         [SemanticEdge("a", "c", "IMPORTS", {"variant": v}) for v in order])


def refusal(fn, reason):
    try:
        fn()
    except ordered.OrderedBindingError as exc:
        assert str(exc) == reason, str(exc)
    else:
        raise AssertionError("expected refusal: " + reason)


def run(backend, commit):
    left, right = graph((1, 2)), graph((2, 1))
    context = SemanticContext()
    query = GraphQuery("detached-r3c5", "path", ["a"],
                       {"target_entity": "c", "relation_types": ["IMPORTS"], "max_depth": 1})
    args = dict(query=query, semantic_context=context, backend=backend, producer_revision=commit)
    originals = [ordered.ordered_graph_bytes(g) for g in (left, right)]
    a = canonical.capture_canonical(left, **args)
    b = canonical.capture_canonical(right, **args)
    ar = read_canonical(a, expected_sha256=sha(a), graph=left, **args)
    br = read_canonical(b, expected_sha256=sha(b), graph=right, **args)
    assert ar.computation_bytes == br.computation_bytes
    assert ar.source_binding_sha256 != br.source_binding_sha256
    assert ar.ordered.capture.result_bytes == br.ordered.capture.result_bytes
    assert ar.ordered.capture.receipt_sha256 != br.ordered.capture.receipt_sha256
    refusal(lambda: read_canonical(a, expected_sha256=sha(a), graph=right, **args),
            "canonical_source_binding")
    ordinary = ordered.capture_ordered(right, **args)
    order = read_ordered(ordinary, expected_sha256=sha(ordinary), graph=right, **args)
    refusal(lambda: read_ordered(ordinary, expected_sha256=sha(ordinary), graph=left, **args),
            "execution_binding")
    actual = json.loads(ar.ordered.capture.result_bytes)
    legacy = json.loads(order.capture.result_bytes)
    assert actual["status"] == legacy["status"] == "completed"
    assert actual["metadata"]["path_length"] == legacy["metadata"]["path_length"] == 1
    assert actual["evidence"][0]["provenance"]["edge_attributes"] == {"variant": 1}
    assert legacy["evidence"][0]["provenance"]["edge_attributes"] == {"variant": 2}
    assert actual["analysis_id"] != legacy["analysis_id"]
    ctx = canonical.canonical_context(context)
    typed, _, _ = _materialize(ar.ordered.capture, canonical.normalize_graph(left), ctx)
    memory = GraphAnalysisMemory()
    memory.record(typed)
    assert memory.get(typed.analysis_id, current_graph_fingerprint=typed.graph_fingerprint,
                      current_semantic_context_fingerprint=context.fingerprint) is None
    assert not ar.reuse_authorized and not ar.publication_authorized
    assert not order.reuse_authorized and not order.publication_authorized
    assert [ordered.ordered_graph_bytes(g) for g in (left, right)] == originals
    counts = actual["metadata"].get("backend_analysis_execution")
    if backend == "networkx":
        assert counts["walks_succeeded"] == counts["parity_verified_walks"] == 1
        assert counts["native_adjacency_lookups"] == 1
        assert counts["native_edge_occurrences_read"] == 2 and counts["parity_failures"] == 0
    else:
        assert counts is None
    return {"canonical_result_sha256": sha(ar.ordered.capture.result_bytes),
            "ordered_result_sha256": sha(order.capture.result_bytes),
            "canonical_computation_sha256": ar.computation_sha256,
            "source_bindings": [ar.source_binding_sha256, br.source_binding_sha256],
            "canonical_witness": 1, "ordered_witness": 2, "wrong_source_refused": True,
            "attempts_distinct": True, "native_counts": counts, "publication_authorized": False}


def main():
    manifest, checkout, commit = Path(sys.argv[1]), Path(sys.argv[2]).resolve(), sys.argv[3]
    assert sys.flags.isolated == 1
    assert sys.prefix != sys.base_prefix
    assert not Path.cwd().resolve().is_relative_to(checkout)
    assert all(not Path(p or ".").resolve().is_relative_to(checkout) for p in sys.path)
    hashes = json.loads(manifest.read_text(encoding="utf-8"))["runtime_sha256"]
    dist = md.distribution("fea-pipeline")
    direct_url = json.loads(dist.read_text("direct_url.json") or "{}")
    assert not direct_url.get("dir_info", {}).get("editable", False)
    backends = {name: run(name, commit) for name in ("reference", "networkx")}
    lib = Path(sysconfig.get_paths()["purelib"]).resolve()
    verified = {}
    for name, module in sorted(sys.modules.items()):
        if not (name == "audit_engine" or name.startswith("audit_engine.") or
                name == "graph_engine" or name.startswith("graph_engine.")):
            continue
        origin = getattr(module, "__file__", None)
        if origin is None:
            continue
        path = Path(origin).resolve()
        assert path.is_relative_to(lib), (name, str(path))
        relative = path.relative_to(lib).as_posix()
        assert relative in hashes and sha(path.read_bytes()) == hashes[relative], relative
        verified[relative] = hashes[relative]
    required = ("audit_engine/semantic_audit/graph/analysis/ordered_capture.py",
                "audit_engine/semantic_audit/graph/analysis/canonical_capture.py",
                "audit_engine/semantic_audit/evolution/ordered_admission.py",
                "audit_engine/semantic_audit/evolution/canonical_admission.py")
    assert set(required) <= set(verified)
    print(json.dumps({"commit": commit, "isolated": True, "distribution": dist.version,
                      "networkx_version": md.version("networkx"), "verified_source": verified,
                      "backends": backends}, sort_keys=True))


if __name__ == "__main__":
    main()
