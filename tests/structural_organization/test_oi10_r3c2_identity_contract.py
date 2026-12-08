"""R3c.2: bounded identity relations and real capture contrasts, not admission."""
import copy
import hashlib
import itertools
import json

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticEdge
from audit_engine.semantic_audit.graph.analysis import SemanticContext
from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
from audit_engine.semantic_audit.graph.analysis.intent_capture import (
    capture_analysis, read_intent, seal_intent,
)
from audit_engine.semantic_audit.graph.queries import GraphQuery

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c


def wire(value):
    # Restricted literal test representation, not JCS or arbitrary wire admission.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def representations(g):
    v = g.to_dict()
    structure = {"nodes": sorted((n["id"], n["type"]) for n in v["nodes"]),
                 "edges": sorted((e["source"], e["target"], e["relation"]) for e in v["edges"])}
    content = {key: sorted(wire(row).decode("ascii") for row in v[key])
               for key in ("nodes", "edges")}
    return wire(structure), wire(content), wire(v)


def inputs(g, q, context, backend):
    # Explicitly declared fixture input record, not runtime attestation.
    return wire({"schema": "oi10-r3c2-declared-input/v1", "graph": g.to_dict(),
                 "request": q.to_dict(), "context": context.to_dict(),
                 "backend": backend, "verify_backend_parity": True,
                 "producer": "08d95029eecca045210ba891a01693e2e78062a8"})


def capture(g, q, backend="reference", context=r1.CTX):
    c = capture_analysis(g, q, semantic_context=context, backend=backend)
    receipt, result = json.loads(c.receipt_bytes), json.loads(c.result_bytes)
    assert receipt["result_sha256"] == digest(c.result_bytes)
    assert receipt["intent_envelope_sha256"] == digest(c.intent_bytes)
    assert receipt["legacy_analysis_id"] == result["analysis_id"]
    assert receipt["legacy_graph_fingerprint"] == result["graph_fingerprint"]
    assert receipt["publication_authorized"] is False
    assert receipt["producer_authenticated"] is False
    return c, receipt, result


def emit(record, name, **data):
    record("oi10_r3c2_" + name, json.dumps({"planning_authorized": False, **data}, sort_keys=True))


@pytest.mark.parametrize("kind,expected", [
    ("attributes", (True, True, False)), ("metadata", (True, True, False)),
    ("duplicates", (True, True, True)), ("endpoints", (True, True, False)),
    ("nodes", (True, True, False)), ("attribute_change", (True, False, False)),
    ("duplicate_remove", (False, False, False)), ("relation_change", (False, False, False)),
])
def test_graph_identity_partition(kind, expected, record_testsuite_property):
    if kind in r3c.CONTRASTS:
        left, right = r3c.pair(kind)
    else:
        left, right = r3c.pair("duplicates" if kind == "duplicate_remove" else "attributes")
        right = copy.deepcopy(left)
        if kind == "attribute_change":
            right.edges[0].attributes["variant"] = 9
        elif kind == "duplicate_remove":
            right.edges.pop()
        else:
            right.edges[0].relation_type = r1.D
    a, b = representations(left), representations(right)
    actual = tuple(x == y for x, y in zip(a, b))
    assert actual == expected
    assert (graph_fingerprint(left) == graph_fingerprint(right)) is expected[1]
    assert not actual[2] or actual[1]
    assert not actual[1] or actual[0]
    emit(record_testsuite_property, "graph_" + kind, structural_equal=actual[0],
         content_equal=actual[1], ordered_equal=actual[2])


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_logical_instance_not_result_identity(kind, backend, record_testsuite_property):
    left, right = r3c.pair(kind)
    q = r3c.query("path", kind + "-capture")
    a, ar, av = capture(left, q, backend)
    b, br, bv = capture(right, q, backend)
    for key in ("instance_sha256", "snapshot_sha256", "intent_sha256", "context_sha256",
                "legacy_graph_fingerprint", "legacy_analysis_id"):
        assert ar[key] == br[key], key
    assert a.intent_bytes == b.intent_bytes
    assert ar["attempt_id"] != br["attempt_id"]
    assert a.result_bytes != b.result_bytes and ar["result_sha256"] != br["result_sha256"]
    assert ar["observed_walk"] == br["observed_walk"]
    assert inputs(left, q, r1.CTX, backend) != inputs(right, q, r1.CTX, backend)
    field = "edge_attributes" if kind == "attributes" else "edge_metadata"
    assert av["evidence"][0]["provenance"][field] == {"variant": 1}
    assert bv["evidence"][0]["provenance"][field] == {"variant": 2}
    assert av["metadata"]["path_length"] == bv["metadata"]["path_length"] == 1
    emit(record_testsuite_property, "capture_" + kind + "_" + backend,
         same_instance=True, same_snapshot=True, same_walk_intent=True,
         same_artifact=False, old_receipt=ar, new_receipt=br, old_result=av, new_result=bv)


def intent_pair(kind):
    qid, source = "oi10-r3c2-intent", "a"
    c = {"target_entity": "c", "direction": "outgoing", "max_depth": 10}
    q = GraphQuery(qid, "path", [source], c)
    d = dict(c)
    if kind == "query_id":
        qid += "-other"
    elif kind == "default":
        d.pop("direction")
        d.pop("max_depth")
    elif kind == "all_none":
        d["relation_types"] = []
    elif kind == "budget":
        d["max_traversal_steps"] = 1
    elif kind == "relation_order":
        q = GraphQuery(qid, "path", [source], dict(c, relation_types=[r1.I, r1.D]))
        d["relation_types"] = [r1.D, r1.I]
    elif kind == "source":
        source = "b"
    return q, GraphQuery(qid, "path", [source], d)


@pytest.mark.parametrize("kind,equal", [
    ("query_id", True), ("default", True), ("all_none", False),
    ("budget", False), ("relation_order", False), ("source", False),
])
def test_request_and_effective_intent(kind, equal, record_testsuite_property):
    q, p = intent_pair(kind)
    raw, other = seal_intent(q), seal_intent(p)
    _, a = read_intent(raw, digest(raw))
    _, b = read_intent(other, digest(other))
    assert raw != other
    assert (wire(a.to_dict()) == wire(b.to_dict())) is equal
    assert (a.intent_sha256 == b.intent_sha256) is equal
    if kind == "all_none":
        assert (a.selector, b.selector) == ("ALL", "NONE")
        assert a.legacy_parameters() == b.legacy_parameters()
    emit(record_testsuite_property, "intent_" + kind, request_equal=False,
         effective_equal=equal, old=a.to_dict(), new=b.to_dict())


def test_real_legacy_selector_alias(record_testsuite_property):
    g = r1.graph([r1.AC])
    q, p = intent_pair("all_none")
    a, ar, av = capture(g, q)
    b, br, bv = capture(g, p)
    assert ar["snapshot_sha256"] == br["snapshot_sha256"]
    assert ar["legacy_analysis_id"] == br["legacy_analysis_id"]
    assert av["parameters"] == bv["parameters"]
    assert ar["intent_sha256"] != br["intent_sha256"]
    assert ar["instance_sha256"] != br["instance_sha256"]
    assert av["status"] == "completed" and bv["status"] == "no_match"
    assert a.result_bytes != b.result_bytes
    emit(record_testsuite_property, "legacy_selector_alias", old_receipt=ar, new_receipt=br,
         old_status=av["status"], new_status=bv["status"])


@pytest.mark.parametrize("kind", ("repeat_and_backend", "context"))
def test_attempt_backend_context_boundaries(kind, record_testsuite_property):
    g = r1.graph([r1.AC])
    q = r3c.query("path", "attempt-" + kind)
    a, ar, av = capture(g, q)
    if kind == "repeat_and_backend":
        b, br, bv = capture(g, q)
        assert a.result_bytes == b.result_bytes
        assert ar["attempt_id"] != br["attempt_id"]
        assert ar["instance_sha256"] == br["instance_sha256"]
        assert ar["result_sha256"] == br["result_sha256"]
        c, cr, cv = capture(g, q, "networkx")
        assert ar["instance_sha256"] == cr["instance_sha256"]
        assert ar["legacy_analysis_id"] == cr["legacy_analysis_id"]
        assert a.result_bytes != c.result_bytes
        assert ar["backend"] != cr["backend"]
        assert inputs(g, q, r1.CTX, "reference") != inputs(g, q, r1.CTX, "networkx")
        assert av["evidence"] == cv["evidence"]
        emit(record_testsuite_property, kind, repeat_receipt=br, native_receipt=cr,
             first_receipt=ar, same_repeat_artifact=True, cross_backend_artifact_equal=False)
    else:
        context = SemanticContext(relationship_vocabulary_version="oi10-r3c2-context/v1")
        b, br, bv = capture(g, q, context=context)
        assert ar["snapshot_sha256"] == br["snapshot_sha256"]
        assert ar["intent_sha256"] == br["intent_sha256"]
        assert ar["context_sha256"] != br["context_sha256"]
        assert ar["instance_sha256"] != br["instance_sha256"]
        assert ar["legacy_analysis_id"] != br["legacy_analysis_id"]
        assert a.result_bytes != b.result_bytes
        assert inputs(g, q, r1.CTX, "reference") != inputs(g, q, context, "reference")
        emit(record_testsuite_property, kind, first_receipt=ar, second_receipt=br)


def test_finite_permutation_quotient(record_testsuite_property):
    edges = [SemanticEdge("a", "c", r1.I, {"variant": 1}),
             SemanticEdge("a", "c", r1.I, {"variant": 2}),
             SemanticEdge("a", "b", r1.I)]
    q = r3c.query("path", "finite-quotient")
    rows = []
    for order in itertools.permutations(range(3)):
        g = r1.graph([])
        for i in order:
            g.add_edge(copy.deepcopy(edges[i]))
        s, m, ordered = representations(g)
        actual = r3c.run(g, q, "reference")
        first = next(i for i in order if i in (0, 1)) + 1
        assert actual.metadata["path_length"] == 1
        assert actual.evidence[0].provenance["edge_attributes"] == {"variant": first}
        rows.append((s, m, ordered, actual.analysis_id, wire(actual.to_dict()), first))
    assert len(rows) == 6
    assert tuple(len({r[i] for r in rows}) for i in range(6)) == (1, 1, 6, 1, 2, 2)
    # Check refinement and equivalence laws on this finite population, not all graphs.
    for a, b, c in itertools.product(rows, repeat=3):
        for i in range(5):
            assert a[i] == a[i]
            assert (a[i] == b[i]) == (b[i] == a[i])
            if a[i] == b[i] == c[i]:
                assert a[i] == c[i]
        if a[2] == b[2]:
            assert a[1] == b[1] and a[4] == b[4]
        if a[1] == b[1]:
            assert a[0] == b[0]
    emit(record_testsuite_property, "finite_quotient", permutations=6,
         structural_classes=1, content_classes=1, ordered_classes=6,
         legacy_analysis_classes=1, full_result_classes=2, distance_classes=1)
