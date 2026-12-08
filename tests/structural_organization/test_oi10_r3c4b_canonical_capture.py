"""R3c.4b: explicit canonical computation, legacy preservation, detached correspondence."""
import ast
import copy
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticEdge
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis import ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.evolution.canonical_admission import read_canonical
from audit_engine.semantic_audit.evolution.ordered_admission import read_ordered

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3c1_identity_order as r3c

REV = "8ed84467d74a9e9c171b9add148b6a2f1bbc5d4e"
ROOT = Path(__file__).resolve().parents[2]


def scope(graph, query, backend="reference"):
    return dict(graph=graph, query=query, semantic_context=r1.CTX,
                backend=backend, producer_revision=REV)


def capture(args):
    raw = canonical.capture_canonical(**args)
    result = read_canonical(raw, expected_sha256=v2.sha256(raw), **args)
    assert result.envelope_sha256 == v2.sha256(raw)
    assert result.computation_sha256 == v2.sha256(result.computation_bytes)
    assert not result.reuse_authorized and not result.publication_authorized
    assert not result.producer_authenticated
    assert not result.ordered.reuse_authorized and not result.ordered.publication_authorized
    return raw, result, json.loads(result.ordered.capture.result_bytes)


def emit(record, name, **values):
    record("oi10_r3c4b_" + name, json.dumps({"reuse_authorized": False,
           "publication_authorized": False, **values}, sort_keys=True))


def pair_results(left, right, q, backend):
    originals = [ordered.ordered_graph_bytes(g) for g in (left, right)]
    a, first, av = capture(scope(left, q, backend))
    b, second, bv = capture(scope(right, q, backend))
    assert first.computation_bytes == second.computation_bytes
    assert first.computation_sha256 == second.computation_sha256
    assert first.ordered.capture.result_bytes == second.ordered.capture.result_bytes
    assert first.ordered.capture.receipt_sha256 != second.ordered.capture.receipt_sha256
    assert a != b
    assert (first.source_binding_sha256 == second.source_binding_sha256) is (originals[0] == originals[1])
    assert [ordered.ordered_graph_bytes(g) for g in (left, right)] == originals
    assert av["semantic_context"]["analysis_contract_version"] == canonical.CANONICAL_CONTEXT
    assert av["semantic_context"]["relationship_vocabulary_version"] == r1.CTX.relationship_vocabulary_version
    if originals[0] != originals[1]:
        with pytest.raises(ordered.OrderedBindingError, match="canonical_source_binding"):
            read_canonical(a, expected_sha256=v2.sha256(a), **scope(right, q, backend))
    if backend == "networkx":
        counts = av["metadata"]["backend_analysis_execution"]
        assert counts["walks_succeeded"] == counts["parity_verified_walks"] == 1
        assert counts["walks_failed"] == counts["parity_failures"] == 0
    return first, second, av, bv


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("op", ("path", "dependency", "structural"))
@pytest.mark.parametrize("kind", r3c.CONTRASTS)
def test_canonical_permutations(kind, op, backend, record_testsuite_property):
    left, right = r3c.pair(kind)
    q = r3c.query(op, "canonical-" + kind + "-" + op)
    first, second, av, bv = pair_results(left, right, q, backend)
    old = v2.capture_analysis(left, q, semantic_context=r1.CTX, backend=backend)
    prior = json.loads(old.result_bytes)
    assert av["graph_fingerprint"] == prior["graph_fingerprint"]
    assert av["analysis_id"] != prior["analysis_id"]
    assert av["status"] == bv["status"] == "completed"
    expected_nodes = {"b", "c"} if kind == "endpoints" and op != "path" else {"c"}
    assert set(av["discovered_entities"]) == expected_nodes
    if kind in ("attributes", "metadata") and op == "path":
        field = "edge_attributes" if kind == "attributes" else "edge_metadata"
        assert av["evidence"][0]["provenance"][field] == {"variant": 1}
        reversed_old = v2.capture_analysis(right, q, semantic_context=r1.CTX, backend=backend)
        assert json.loads(reversed_old.result_bytes)["evidence"][0]["provenance"][field] == {"variant": 2}
    emit(record_testsuite_property, kind+"_"+op+"_"+backend,
         same_computation=True, same_result=True, legacy_alias_separated=True,
         same_source=first.source_binding_sha256 == second.source_binding_sha256,
         result=av)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("op", ("path", "dependency"))
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_canonical_budget(kind, op, backend, record_testsuite_property):
    left, right = r3c.pair(kind)
    q = r3c.query(op, "canonical-budget-" + kind + "-" + op, limited=True)
    _, _, av, _ = pair_results(left, right, q, backend)
    assert av["status"] == ("completed" if op == "path" else "incomplete")
    assert av["metadata"]["truncated"] is True
    assert av["metadata"]["examined_edges"] == 1
    assert av["metadata"]["stop_reason"] == "max_traversal_steps"
    field = "edge_attributes" if kind == "attributes" else "edge_metadata"
    assert av["evidence"][0]["provenance"][field] == {"variant": 1}
    emit(record_testsuite_property, "budget_"+kind+"_"+op+"_"+backend, result=av)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("direction", ("outgoing", "incoming", "both"))
def test_multihop_direction(direction, backend, record_testsuite_property):
    edges = [("a","b",r1.I,{"variant":2}), ("a","b",r1.I,{"variant":1}),
             ("b","c",r1.I), ("a","a",r1.I), ("a","c",r1.D)]
    if direction in ("incoming", "both"):
        edges = [(e[1],e[0],*e[2:]) for e in edges]
    left = r1.graph(edges)
    right = copy.deepcopy(left)
    right.nodes.reverse()
    right.edges.reverse()
    q = GraphQuery("canonical-direction-"+direction,"path",["a"],
                   {"target_entity":"c","direction":direction,"relation_types":[r1.I],"max_depth":2})
    _, _, av, _ = pair_results(left, right, q, backend)
    literal = [(e.source_id,e.target_id,e.relation_type) for e in left.edges]
    assert r1.literal_distance(literal,direction,2) == av["metadata"]["path_length"] == 2
    assert av["status"] == "completed"
    assert any(e["provenance"].get("edge_attributes") == {"variant":1} for e in av["evidence"])
    assert not any(e["provenance"].get("edge_attributes") == {"variant":2} for e in av["evidence"])
    emit(record_testsuite_property, "direction_"+direction+"_"+backend, result=av, distance=2)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
def test_duplicate_selfloop_occurrences(backend, record_testsuite_property):
    left = r1.graph([("a","c",r1.I,{"variant":2}),("a","a",r1.I),
                     ("a","c",r1.I,{"variant":1}),("a","c",r1.I,{"variant":1})])
    right = copy.deepcopy(left)
    right.edges.reverse()
    q = GraphQuery("canonical-multiplicity","dependency",["a"],
                   {"direction":"both","relation_types":[r1.I],"max_depth":1})
    _, _, av, _ = pair_results(left, right, q, backend)
    normalized = canonical.normalize_graph(left)
    assert len(normalized.edges) == 4
    assert av["metadata"]["examined_edges"] == 4
    assert av["status"] == "completed" and set(av["discovered_entities"]) == {"c"}
    if backend == "networkx":
        assert av["metadata"]["backend_analysis_execution"]["native_edge_occurrences_read"] >= 4
    emit(record_testsuite_property, "multiplicity_"+backend, edge_occurrences=4,
         examined_edges=av["metadata"]["examined_edges"], result=av)


@pytest.mark.parametrize("kind,reason", [
    ("digest","canonical_envelope_digest"), ("legacy_ordered","canonical_envelope_schema"),
    ("noncanonical","canonical_envelope_noncanonical"), ("policy","canonical_computation_binding"),
    ("source","canonical_source_binding"), ("computation_digest","canonical_computation_binding"),
    ("nested_digest","canonical_nested_digest"), ("authority","canonical_authority_claim"),
])
def test_envelope_refusal(kind, reason, record_testsuite_property):
    graph, _ = r3c.pair("attributes")
    args = scope(graph, r3c.query("path","canonical-refusal"))
    raw, _, _ = capture(args)
    value = json.loads(raw)
    if kind == "digest":
        anchor = "0"*64
    else:
        if kind == "legacy_ordered":
            raw = v2._wire(value["ordered_capture"])
        elif kind == "noncanonical":
            raw += b" "
        else:
            if kind == "policy":
                value["computation"]["normalization"] = "other/v1"
                value["computation_sha256"] = v2.sha256(v2._wire(value["computation"]))
            elif kind == "source":
                value["source_binding_sha256"] = "0"*64
            elif kind == "computation_digest":
                value["computation_sha256"] = "0"*64
            elif kind == "nested_digest":
                value["ordered_capture_sha256"] = "0"*64
            elif kind == "authority":
                value["reuse_authorized"] = True
            raw = v2._wire(value)
        anchor = v2.sha256(raw)
    with pytest.raises(ordered.OrderedBindingError, match=reason):
        read_canonical(raw, expected_sha256=anchor, **args)
    emit(record_testsuite_property, "refusal_"+kind, reason=reason, refused=True)


@pytest.mark.parametrize("kind,reason", [
    ("context","canonical_context_scope"), ("impact","intent_scope:unsupported_operation"),
    ("backend","backend_scope"),
])
def test_unsupported_scope(kind, reason, record_testsuite_property):
    graph, _ = r3c.pair("attributes")
    args = scope(graph, r3c.query("path","canonical-domain"))
    if kind == "context":
        args["semantic_context"] = SemanticContext(analysis_contract_version="custom/v3")
    elif kind == "impact":
        args["query"] = r3c.query("impact","canonical-domain")
    else:
        args["backend"] = "snap"
    with patch.object(ordered,"capture_ordered",side_effect=AssertionError("unexpected execution")) as call:
        with pytest.raises(ordered.OrderedBindingError, match=reason):
            canonical.capture_canonical(**args)
        call.assert_not_called()
    emit(record_testsuite_property, "scope_"+kind, refused_before_execution=True)


@pytest.mark.parametrize("name", ("nodes","edges"))
def test_source_mutation_refusal(name, record_testsuite_property):
    graph, _ = r3c.pair("attributes")
    real = ordered.capture_ordered
    def changed(*args, **kwargs):
        result = real(*args, **kwargs)
        getattr(graph,name).reverse()
        return result
    with patch.object(ordered,"capture_ordered",side_effect=changed):
        with pytest.raises(ordered.OrderedBindingError, match="canonical_source_changed"):
            canonical.capture_canonical(**scope(graph,r3c.query("path","canonical-mutation")))
    emit(record_testsuite_property,"mutation_"+name, refused=True)


def test_normalization_copy_idempotence_and_nested_order(record_testsuite_property):
    graph, _ = r3c.pair("attributes")
    graph.edges[0].attributes["nested"] = {"b":[2,1],"a":[True,None]}
    before = ordered.ordered_graph_bytes(graph)
    normalized = canonical.normalize_graph(graph)
    again = canonical.normalize_graph(normalized)
    assert ordered.ordered_graph_bytes(normalized) == ordered.ordered_graph_bytes(again)
    match = next(e for e in normalized.edges if e.attributes.get("variant") == 1)
    assert match.attributes["nested"] == {"b":[2,1],"a":[True,None]}
    match.attributes["nested"]["b"].append(3)
    assert ordered.ordered_graph_bytes(graph) == before
    assert ordered.ordered_graph_bytes(normalized) != ordered.ordered_graph_bytes(again)
    emit(record_testsuite_property,"normalization_isolation", idempotent=True, detached=True)


def test_responsibility_and_version_boundary():
    for path in (ROOT / "audit_engine/semantic_audit/graph/analysis/canonical_capture.py", ROOT / "audit_engine/semantic_audit/evolution/canonical_admission.py"):
        parsed = ast.parse(path.read_bytes())
        assert not any(isinstance(n, ast.ImportFrom) and n.module and
                       ("reverification" in n.module or "propagation" in n.module or "memory" in n.module)
                       for n in ast.walk(parsed))
    assert canonical.BASE_CONTEXT != canonical.CANONICAL_CONTEXT
    assert canonical.SCHEMA != ordered.SCHEMA
    graph, _ = r3c.pair("attributes")
    args = scope(graph,r3c.query("path","schema-boundary"))
    raw, _, _ = capture(args)
    with pytest.raises(ordered.OrderedBindingError, match="envelope_schema"):
        read_ordered(raw,expected_sha256=v2.sha256(raw),**args)
