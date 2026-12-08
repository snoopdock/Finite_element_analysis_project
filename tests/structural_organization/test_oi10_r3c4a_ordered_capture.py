"""R3c.4a: live ordered capture correspondence, historical compatibility and refusal."""
import ast
import copy
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.evolution.ordered_admission import read_ordered
from audit_engine.semantic_audit.evolution.intent_replay import encode_bundle, read_bundle
from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c

REV = "ec9b7a198c4f9f0b75ad8055b8a6e63f7eff41ed"
ROOT = Path(__file__).resolve().parents[2]


def scope(g, q, backend="reference"):
    return dict(graph=g, query=q, semantic_context=r1.CTX, backend=backend, producer_revision=REV)


def capture(args):
    raw = ordered.capture_ordered(**args)
    result = read_ordered(raw, expected_sha256=v2.sha256(raw), **args)
    assert not result.reuse_authorized and not result.publication_authorized
    assert not result.producer_authenticated
    assert result.envelope_sha256 == v2.sha256(raw)
    assert result.binding_sha256 == v2.sha256(result.binding_bytes)
    return raw, result


def emit(record, name, **values):
    record("oi10_r3c4a_" + name, json.dumps({"reuse_authorized": False,
         "publication_authorized": False, **values}, sort_keys=True))


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("op", ("path", "dependency", "structural"))
def test_live_capture(op, backend, record_testsuite_property):
    g, _ = r3c.pair("attributes")
    args = scope(g, r3c.query(op, "ordered-" + op), backend)
    before = ordered.ordered_graph_bytes(g)
    raw, result = capture(args)
    legacy = v2.capture_analysis(g, args["query"], semantic_context=r1.CTX, backend=backend)
    assert result.capture.result_bytes == legacy.result_bytes
    assert result.capture.intent_bytes == legacy.intent_bytes
    assert result.capture.receipt_sha256 != legacy.receipt_sha256
    assert read_bundle(encode_bundle(result.capture),
           expected_receipt_sha256=result.capture.receipt_sha256,
           predecessor_graph=g, predecessor_context=r1.CTX) == result.capture
    assert ordered.ordered_graph_bytes(g) == before
    assert json.loads(result.binding_bytes)["ordered_graph_sha256"] == v2.sha256(before)
    emit(record_testsuite_property, op+"_"+backend, binding=json.loads(result.binding_bytes),
         receipt=json.loads(result.capture.receipt_bytes), envelope_sha256=v2.sha256(raw))


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_order_pair(kind, backend, record_testsuite_property):
    left, right = r3c.pair(kind)
    q = r3c.query("path", "ordered-" + kind)
    a, first = capture(scope(left, q, backend))
    b, second = capture(scope(right, q, backend))
    assert first.binding_sha256 != second.binding_sha256
    ar, br = (json.loads(x.capture.receipt_bytes) for x in (first, second))
    assert ar["instance_sha256"] == br["instance_sha256"]
    assert first.capture.result_bytes != second.capture.result_bytes
    field = "edge_attributes" if kind == "attributes" else "edge_metadata"
    for result, variant in ((first, 1), (second, 2)):
        assert json.loads(result.capture.result_bytes)["evidence"][0]["provenance"][field] == {"variant": variant}
    with pytest.raises(ordered.OrderedBindingError, match="execution_binding"):
        read_ordered(a, expected_sha256=v2.sha256(a), **scope(right, q, backend))
    assert read_bundle(encode_bundle(first.capture), expected_receipt_sha256=first.capture.receipt_sha256,
                       predecessor_graph=right, predecessor_context=r1.CTX) == first.capture
    emit(record_testsuite_property, "order_"+kind+"_"+backend, legacy_instance_equal=True,
         ordered_binding_equal=False, wrong_order_refused=True, v2_historical_read_preserved=True)


@pytest.mark.parametrize("kind", ("nodes", "edges", "request", "selector", "context",
                                  "backend", "producer", "nested_array"))
def test_scope_refusal(kind, record_testsuite_property):
    g, _ = r3c.pair("attributes")
    g.edges[0].attributes["nested"] = [1, 2]
    q = r3c.query("path", "scope")
    args = scope(g, q)
    raw, _ = capture(args)
    changed = dict(args)
    if kind in ("nodes", "edges", "nested_array"):
        other = copy.deepcopy(g)
        if kind == "nested_array":
            other.edges[0].attributes["nested"].reverse()
        else:
            getattr(other, kind).reverse()
        changed["graph"] = other
    elif kind == "request":
        changed["query"] = GraphQuery("other", q.query_type, q.source_entities, q.constraints)
    elif kind == "selector":
        changed["query"] = GraphQuery(q.query_id, q.query_type, q.source_entities,
                                      dict(q.constraints, relation_types=[]))
    elif kind == "context":
        changed["semantic_context"] = SemanticContext(relationship_vocabulary_version="other/v1")
    elif kind == "backend":
        changed["backend"] = "networkx"
    else:
        changed["producer_revision"] = "f"*40
    with pytest.raises(ordered.OrderedBindingError, match="execution_binding"):
        read_ordered(raw, expected_sha256=v2.sha256(raw), **changed)
    emit(record_testsuite_property, "scope_"+kind, refused=True)


@pytest.mark.parametrize("kind,reason", [
    ("digest", "envelope_digest"), ("legacy", "envelope_schema"),
    ("noncanonical", "envelope_noncanonical"), ("missing_binding", "envelope_schema"),
    ("binding_digest", "execution_binding"), ("receipt", "nested_capture"),
    ("substitution", "nested_execution_binding"), ("authority", "authority_claim"),
])
def test_envelope_refusal(kind, reason, record_testsuite_property):
    g, _ = r3c.pair("attributes")
    args = scope(g, r3c.query("path", "envelope"))
    raw, result = capture(args)
    value = json.loads(raw)
    if kind == "digest":
        anchor = "0"*64
    else:
        if kind == "legacy":
            raw = encode_bundle(result.capture)
        elif kind == "noncanonical":
            raw = raw + b" "
        else:
            if kind == "missing_binding":
                del value["binding"]
            elif kind == "binding_digest":
                value["binding_sha256"] = "0"*64
            elif kind == "receipt":
                value["capture"]["receipt"]["result_sha256"] = "0"*64
            elif kind == "substitution":
                other, _ = capture(scope(g, r3c.query("path", "other-envelope")))
                value["capture"] = json.loads(other)["capture"]
            elif kind == "authority":
                value["reuse_authorized"] = True
            raw = v2._wire(value)
        anchor = v2.sha256(raw)
    with pytest.raises(ordered.OrderedBindingError, match=reason):
        read_ordered(raw, expected_sha256=anchor, **args)
    emit(record_testsuite_property, "envelope_"+kind, refused=True, reason=reason,
         synthetic_external_anchor=kind != "digest")


@pytest.mark.parametrize("kind,reason", [
    ("float", "graph_value_type"), ("tuple", "graph_value_type"), ("key", "graph_key"),
    ("cycle", "graph_value_limit"), ("duplicate_node", "duplicate_node"),
    ("dangling", "edge_endpoint"), ("subclass", "graph_type"), ("depth", "graph_value_limit"),
])
def test_graph_domain(kind, reason, record_testsuite_property):
    g, _ = r3c.pair("attributes")
    a = g.edges[0].attributes
    if kind == "float":
        a["bad"] = 1.5
    elif kind == "tuple":
        a["bad"] = (1, 2)
    elif kind == "key":
        a[1] = "bad"
    elif kind == "cycle":
        a["bad"] = a
    elif kind == "duplicate_node":
        g.nodes.append(copy.deepcopy(g.nodes[0]))
    elif kind == "dangling":
        g.edges[0].target_id = "missing"
    elif kind == "subclass":
        class Derived(SemanticGraph):
            pass
        g = Derived(g.nodes, g.edges)
    else:
        value = None
        for _ in range(35):
            value = [value]
        a["bad"] = value
    with patch.object(v2, "GraphAnalysisEngine", side_effect=AssertionError("unexpected execution")) as ctor:
        with pytest.raises(ordered.OrderedBindingError, match=reason):
            ordered.capture_ordered(**scope(g, r3c.query("path", "domain")))
        ctor.assert_not_called()
    emit(record_testsuite_property, "domain_"+kind, refused_before_engine=True)


@pytest.mark.parametrize("owner", ("caller", "owned"))
@pytest.mark.parametrize("when", ("before", "after"))
def test_mutation_refusal(owner, when, record_testsuite_property):
    g, _ = r3c.pair("attributes")
    execute = GraphAnalysisEngine.execute
    close = GraphAnalysisEngine.close
    closed = []
    def fault(engine, q):
        target = g if owner == "caller" else engine.graph
        if when == "before":
            target.edges.reverse()
        result = execute(engine, q)
        if when == "after":
            target.edges.reverse()
        return result
    def track(engine):
        closed.append(engine)
        return close(engine)
    with patch.object(GraphAnalysisEngine, "execute", fault), patch.object(GraphAnalysisEngine, "close", track):
        with pytest.raises(ordered.OrderedBindingError, match="ordered_graph_changed"):
            ordered.capture_ordered(**scope(g, r3c.query("path", "mutation")))
    assert len(closed) == 1
    emit(record_testsuite_property, "mutation_"+owner+"_"+when, refused=True, closed=True)


def test_duplicate_repeat(record_testsuite_property):
    left, right = r3c.pair("duplicates")
    q = r3c.query("path", "repeat")
    a, first = capture(scope(left, q))
    b, second = capture(scope(right, q))
    assert first.binding_bytes == second.binding_bytes
    assert first.capture.result_bytes == second.capture.result_bytes
    assert first.capture.receipt_sha256 != second.capture.receipt_sha256 and a != b
    assert len(json.loads(ordered.ordered_graph_bytes(left))["graph"]["edges"]) == 2
    emit(record_testsuite_property, "duplicate_repeat", binding_equal=True, attempt_distinct=True)


def test_backend_scope(record_testsuite_property):
    g, _ = r3c.pair("attributes")
    with pytest.raises(ordered.OrderedBindingError, match="backend_scope"):
        ordered.capture_ordered(**scope(g, r3c.query("path", "backend"), "snap"))
    emit(record_testsuite_property, "backend_scope", refused=True)


def test_responsibility_boundary():
    p = ROOT / "audit_engine/semantic_audit/graph/analysis/ordered_capture.py"
    c = ROOT / "audit_engine/semantic_audit/evolution/ordered_admission.py"
    for path in (p, c):
        parsed = ast.parse(path.read_bytes())
        assert not any(isinstance(n, ast.ImportFrom) and n.module and
                       ("reverification" in n.module or "propagation" in n.module)
                       for n in ast.walk(parsed))
    assert not any(isinstance(n, ast.ImportFrom) and n.module and "evolution" in n.module
                   for n in ast.walk(ast.parse(p.read_bytes())))
