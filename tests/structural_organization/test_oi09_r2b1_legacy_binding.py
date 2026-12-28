"""OI-09 R2b.1: detached legacy recovery and joint provenance experiment.

Only trusted fixture anchors, never automatic inference of historical intent.
No production reader, executor patch, publication or lifecycle authorization.
"""
import json
from pathlib import Path
import subprocess
from unittest.mock import patch

import pytest

import test_oi09_r2a_intent_roundtrip as candidate

Q, Service = candidate.Q, candidate.Service
wire, digest, require = candidate.wire, candidate.digest, candidate.require
graph = candidate.measured.graph
ROOT = Path(__file__).resolve().parents[2]
PRODUCER = "b2b038257fb299c4ab0b162896cc6df6624e80d0"
SCHEMA = "ae46/experimental-legacy-binding/v1"
PINS = {
    "audit_engine/semantic_audit/graph/analysis/path.py": "66baeaa9a651c99ccf106de4dd67caef2a364d6a",
    "audit_engine/semantic_audit/graph/analysis/structural.py": "f056140e633d6df41e6fa2f10d18e588e2d3f93f",
    "audit_engine/semantic_audit/graph/analysis/dependency.py": "516f0dc2eaaea40b46573d2df74554a40811df87",
    "audit_engine/semantic_audit/graph/analysis/helpers.py": "303bf586465d173cbce01104303d396c64bcb57a",
    "audit_engine/semantic_audit/graph/analysis/engine.py": "ffd87a826eb67fe40f6a9a25d2b501410bc38511",
    "audit_engine/semantic_audit/graph/analysis/results.py": "ddbfebe12ef4519afb25f17559ef6432862ccddc",
    "audit_engine/semantic_audit/graph/analysis/serialization.py": "7c260855ce25be31faa6d24498a47e9a24181ccd",
}


def graph_bytes(g):
    return wire(g.to_dict())


def legacy_parameters(plan):
    p = {"relation_types": plan["ordered_relations"], "direction": plan["direction"],
         "max_depth": plan["depth"].get("value")}
    if plan["operation"] == "path":
        p["target_entity"] = plan["target"]
    for field, key in (("visited", "max_visited_nodes"), ("steps", "max_traversal_steps")):
        if plan[field] is not None:
            p[key] = plan[field]
    return p


def binding(result_raw, snapshot_raw, context_raw, request_raw=None):
    """Fixture producer-side joint capture. Its digest must be held separately."""
    return wire({"schema": SCHEMA, "producer": PRODUCER, "producer_blobs": PINS,
                 "result_sha256": digest(result_raw), "snapshot_sha256": digest(snapshot_raw),
                 "context_sha256": digest(context_raw),
                 "request_sha256": None if request_raw is None else digest(request_raw)})


def capture(g, q, *, original):
    plan = candidate.effective(q.to_dict())
    envelope = candidate.seal(q.to_dict()) if original else None
    result, _ = candidate.run(g, q, plan)
    result_raw = wire(result.to_dict())
    snapshot_raw = graph_bytes(g)
    context_raw = wire(result.semantic_context.to_dict())
    receipt = binding(result_raw, snapshot_raw, context_raw, envelope)
    return result, (result_raw, snapshot_raw, context_raw, receipt, digest(receipt), envelope)


def recover(result_raw, snapshot_raw, context_raw, receipt, anchor, envelope=None):
    """Recover only restricted effective intent; anchor is an external premise.

    Artifact-only reconstruction of original request is deliberately not claimed.
    """
    require(digest(receipt) == anchor, "binding_digest")
    b = json.loads(receipt)
    require(wire(b) == receipt and set(b) == {
        "schema", "producer", "producer_blobs", "result_sha256", "snapshot_sha256",
        "context_sha256", "request_sha256"}, "binding_shape")
    require(b["schema"] == SCHEMA and b["producer"] == PRODUCER
            and b["producer_blobs"] == PINS, "producer_scope")
    require(b["result_sha256"] == digest(result_raw), "result_binding")
    require(b["snapshot_sha256"] == digest(snapshot_raw), "snapshot_binding")
    require(b["context_sha256"] == digest(context_raw), "context_binding")
    require(b["request_sha256"] == (None if envelope is None else digest(envelope)), "request_binding")
    r = json.loads(result_raw)
    require(wire(r) == result_raw and r["schema_version"] == "semantic_graph_analysis/v1", "result_schema")
    require(wire(r["semantic_context"]) == context_raw, "result_context")
    kind = r["analysis_type"]
    require(kind in candidate.KINDS, "unsupported_operation")
    p = r["parameters"]
    keys = {"relation_types", "direction", "max_depth"}
    if kind == "path":
        keys.add("target_entity")
    allowed = keys if kind == "structural" else keys | {"max_visited_nodes", "max_traversal_steps"}
    require(type(p) is dict and keys <= set(p) <= allowed, "parameter_scope")
    require(type(p["relation_types"]) is list, "legacy_selector_domain")
    require(p["max_depth"] is None or type(p["max_depth"]) is int, "legacy_depth_domain")
    require(kind != "structural" or p["max_depth"] == 1, "legacy_structural_depth")
    if envelope is not None:
        q, plan = candidate.decode(envelope, b["request_sha256"])
        require(q.query_id == r["query_id"] and q.query_type.value == kind
                and list(q.source_entities) == r["source_entities"], "request_result_scope")
        require(wire(legacy_parameters(plan)) == wire(p), "request_result_parameters")
        return q, plan, "bound_original"
    # This refusal applies even to positive historical matches. No result-only
    # inference from observed relations, status, evidence or the old graph.
    require(not (kind in ("structural", "path") and p["relation_types"] == []), "ambiguous_intent")
    c = dict(p)
    if kind == "structural":
        del c["max_depth"]
    elif c["max_depth"] is None:
        c["max_depth"] = "unbounded"
    q = Q(r["query_id"], kind, r["source_entities"], c)
    plan = candidate.effective(q.to_dict())
    require(wire(legacy_parameters(plan)) == wire(p), "legacy_parameter_roundtrip")
    return q, plan, "effective_only"


def emit(record, label, value):
    record("oi09_r2b1_" + label, wire(value).decode("ascii"))


def test_producer_blob_scope(record_testsuite_property):
    # Reuse the exact inverse tree ledger: a depth-one checkout need not
    # contain the producer commit or any historical blobs.
    import test_f2b6_cumulative_extraction_gate as ledger
    current = ledger.tree_rows()
    failed, producer = ledger.oi09_r2a_producer_rows(current)
    assert ledger.git_tree(failed) == "bd1ab6013ed40786e1baf49e4a7892134f7c53aa"
    assert ledger.git_tree(producer) == "ecbd3cb8b3b6d1bd95a69ad88abd290676b082f4"
    producer_by_path = {path: (mode, oid) for path, mode, oid in producer}
    current_by_path = {path: (mode, oid) for path, mode, oid in current}
    current_pins = dict(PINS)
    assert PINS[ledger.R4_2A_ENGINE_PATH] == ledger.R4_2A_HISTORICAL_ENGINE_BLOB
    # The intermediate R4.2a pin remains immutable; verify both inverses below.
    current_pins[ledger.R4_2A_ENGINE_PATH] = ledger.P6F4B_ENGINE_BLOB
    successors = ledger.p10_2h1_manifest()["after"] | ledger.p10_4a_manifest()["after"]
    current_pins.update({p: successors[p] for p in PINS if p in successors})
    for path, oid in PINS.items():
        assert producer_by_path[path] == ("100644", oid), path
        assert current_by_path[path] == ("100644", current_pins[path]), path
        committed = subprocess.check_output(["git", "show", "HEAD:" + path], cwd=ROOT)
        working = (ROOT / path).read_bytes()
        assert committed == working and ledger.blob_id(committed) == current_pins[path], path
        if path == ledger.R4_2A_ENGINE_PATH:
            intermediate = ledger.p6f4b_inverse_engine(committed)
            assert ledger.blob_id(intermediate) == ledger.R4_2A_CURRENT_ENGINE_BLOB
            historical = ledger.r4_2a_inverse_engine(intermediate)
        else:
            historical = ledger.p10_2h1_prior(path)
        assert ledger.blob_id(historical) == oid, path
    emit(record_testsuite_property, "producer_pins", {
        "producer": PRODUCER, "producer_tree": ledger.git_tree(producer),
        "failed_tree": ledger.git_tree(failed), "blobs": PINS,
        "current_blobs": current_pins, "engine_inverse_verified": True,
        "method": "exact_inverse_tree_and_committed_and_worktree_bytes",
        "historical_objects_required": False})


RECOVERABLE = [
    ("structural-only", "structural", {"relation_types": ["IMPORTS"]}, ("b",)),
    ("dependency-default", "dependency", {}, ("b",)),
    ("dependency-empty", "dependency", {"relation_types": []}, ()),
    ("dependency-unbounded", "dependency", {"max_depth": "unbounded"}, ("b", "c")),
    ("path-only", "path", {"target_entity": "c", "relation_types": ["IMPORTS", "DEPENDS_ON"]}, ("c",)),
    ("path-unbounded", "path", {"target_entity": "c", "relation_types": ["IMPORTS", "DEPENDS_ON"],
                               "max_depth": "unbounded"}, ("c",)),
]


@pytest.mark.parametrize("name,kind,c,hits", RECOVERABLE, ids=[v[0] for v in RECOVERABLE])
def test_recover_effective_only(name, kind, c, hits, record_testsuite_property):
    g = graph()
    original = Q(name, kind, ["a"], c)
    old, parts = capture(g, original, original=False)
    q, plan, route = recover(*parts)
    successor, _ = candidate.run(g, q, plan)
    assert route == "effective_only"
    assert successor.discovered_entities == old.discovered_entities == hits
    assert successor.to_dict() == old.to_dict()
    assert wire(old.to_dict()) == parts[0]
    assert plan == candidate.effective(original.to_dict())
    emit(record_testsuite_property, name, {"route": route, "selector": plan["selector"],
         "depth": plan["depth"], "hits": hits, "original_request_recovered": False})


@pytest.mark.parametrize("kind", ["structural", "path"])
@pytest.mark.parametrize("edges", [False, True], ids=["edgeless", "positive"])
def test_ambiguous_without_bound_original(kind, edges, record_testsuite_property):
    g = graph("ab", [("a", "b", "CALLS")] if edges else [])
    c = {"target_entity": "b"} if kind == "path" else {}
    old, parts = capture(g, Q("ambiguous", kind, ["a"], c), original=False)
    assert old.discovered_entities == (("b",) if edges else ())
    with patch.object(Service, "analyze", side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(ValueError, match="^ambiguous_intent$"):
            recover(*parts)
        assert spy.call_count == 0
    assert wire(old.to_dict()) == parts[0]
    emit(record_testsuite_property, "ambiguous_%s_%s" % (kind, edges),
         {"reason": "ambiguous_intent", "prior_hits": old.discovered_entities, "analysis_calls": 0})


@pytest.mark.parametrize("kind", ["structural", "path"])
@pytest.mark.parametrize("empty", [False, True], ids=["all", "none"])
def test_bound_original_distinguishes_successor(kind, empty, record_testsuite_property):
    before = graph("ab", [])
    after = graph("ab", [("a", "b", "CALLS")])
    c = {"target_entity": "b"} if kind == "path" else {}
    if empty:
        c["relation_types"] = []
    original = Q("same", kind, ["a"], c)
    old, parts = capture(before, original, original=True)
    q, plan, route = recover(*parts)
    successor, _ = candidate.run(after, q, plan)
    fresh, _ = candidate.run(after, original, candidate.effective(original.to_dict()))
    assert route == "bound_original"
    assert plan["selector"] == ("NONE" if empty else "ALL")
    assert successor.discovered_entities == (() if empty else ("b",))
    assert successor.to_dict() == fresh.to_dict()
    assert wire(old.to_dict()) == parts[0]
    emit(record_testsuite_property, "bound_%s_%s" % (kind, empty),
         {"route": route, "selector": plan["selector"], "hits": successor.discovered_entities,
          "binding_sha256": parts[4]})


FAULTS = [
    ("binding-byte", "binding_digest"), ("producer", "producer_scope"),
    ("result", "result_binding"), ("snapshot", "snapshot_binding"),
    ("context", "context_binding"), ("request-swap", "request_binding"),
    ("rehashed-source", "request_result_scope"), ("rehashed-parameters", "request_result_parameters"),
]


@pytest.mark.parametrize("fault,reason", FAULTS, ids=[v[0] for v in FAULTS])
def test_binding_refusal(fault, reason, record_testsuite_property):
    g = graph()
    old, parts = capture(g, Q("bind", "structural", ["a"], {"relation_types": ["IMPORTS"]}), original=True)
    result, snapshot, context, receipt, anchor, envelope = parts
    if fault == "binding-byte":
        receipt += b" "
    elif fault == "producer":
        value = json.loads(receipt)
        value["producer"] = "0" * 40
        receipt = wire(value)
        anchor = digest(receipt)
    elif fault == "result":
        result += b" "
    elif fault == "snapshot":
        snapshot = graph_bytes(graph("abcd", []))
    elif fault == "context":
        context += b" "
    elif fault == "request-swap":
        envelope = candidate.seal(Q("bind", "structural", ["a"], {"relation_types": []}).to_dict())
    else:
        # Simulated replacement of external anchor: exercise inner semantic
        # correspondence, not an attack against an immutable trusted digest.
        q = Q("bind", "structural", ["b"] if fault == "rehashed-source" else ["a"],
              {"relation_types": ["IMPORTS"] if fault == "rehashed-source" else []})
        envelope = candidate.seal(q.to_dict())
        receipt = binding(result, snapshot, context, envelope)
        anchor = digest(receipt)
    with patch.object(Service, "analyze", side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(ValueError, match="^" + reason + "$"):
            recover(result, snapshot, context, receipt, anchor, envelope)
        assert spy.call_count == 0
    assert wire(old.to_dict()) == parts[0]
    emit(record_testsuite_property, "refusal_" + fault, {"reason": reason, "analysis_calls": 0})


def test_equal_artifact_does_not_authorize_swapped_joint_capture(record_testsuite_property):
    g = graph("ab", [])
    a, left = capture(g, Q("same", "path", ["a"], {"target_entity": "b"}), original=True)
    b, right = capture(g, Q("same", "path", ["a"], {"target_entity": "b", "relation_types": []}), original=True)
    assert left[0] == right[0] and a.analysis_id == b.analysis_id
    assert left[4] != right[4]
    assert recover(*left)[1]["selector"] == "ALL"
    assert recover(*right)[1]["selector"] == "NONE"
    with patch.object(Service, "analyze", side_effect=AssertionError("unexpected execution")) as spy:
        with pytest.raises(ValueError, match="^request_binding$"):
            recover(*left[:5], right[5])
        with pytest.raises(ValueError, match="^binding_digest$"):
            recover(*right[:4], left[4], right[5])
        assert spy.call_count == 0
    emit(record_testsuite_property, "equal_artifact_distinct_anchors",
         {"artifact_equal": True, "joint_anchors_distinct": True, "swaps_rejected": 2})
