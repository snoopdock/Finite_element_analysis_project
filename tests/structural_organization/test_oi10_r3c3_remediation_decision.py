"""R3c.3: compare bounded remediation alternatives, no production admission."""
import copy
import json

import pytest

from audit_engine.semantic_audit.evolution.intent_replay import (
    CaptureCatalog, encode_bundle, read_bundle, replay_capture,
)

import test_oi10_r1_path_frontier_characterization as r1
import test_oi10_r3b_frontier_transition as r3b
import test_oi10_r3c1_identity_order as r3c
import test_oi10_r3c2_identity_contract as contracts


def normalize(g):
    # Test-only outer-list canonicalization, NOT a change to graph semantics.
    result = copy.deepcopy(g)
    payload = result.to_dict()
    for name in ("nodes", "edges"):
        ordered = sorted(zip(payload[name], getattr(result, name)),
                         key=lambda item: contracts.wire(item[0]))
        setattr(result, name, [item[1] for item in ordered])
    return result


def emit(record, name, **data):
    record("oi10_r3c3_" + name, json.dumps({
        "production_authorized": False, "planning_authorized": False, **data
    }, sort_keys=True))


def normalized_pair(kind, q, backend):
    left, right = r3c.pair(kind)
    originals = [contracts.wire(g.to_dict()) for g in (left, right)]
    a, b = normalize(left), normalize(right)
    assert a is not left and b is not right
    assert contracts.wire(a.to_dict()) == contracts.wire(b.to_dict())
    for original, normalized in ((left, a), (right, b)):
        assert contracts.representations(original)[:2] == contracts.representations(normalized)[:2]
        assert contracts.wire(normalize(normalized).to_dict()) == contracts.wire(normalized.to_dict())
        assert len(original.edges) == len(normalized.edges)
    ordered_equal = contracts.inputs(left, q, r1.CTX, backend) == contracts.inputs(right, q, r1.CTX, backend)
    assert ordered_equal is (kind == "duplicates")
    old, new = (r3c.run(g, q, backend) for g in (left, right))
    first, second = (r3c.run(g, q, backend) for g in (a, b))
    assert [contracts.wire(g.to_dict()) for g in (left, right)] == originals
    r3c.same_identity(old, first)
    r3c.same_identity(first, second)
    assert r3b.projection(first) == r3b.projection(second)
    return old, new, first, second, ordered_equal


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("op", r3c.OPS)
@pytest.mark.parametrize("kind", r3c.CONTRASTS)
def test_normalized_operation(kind, op, backend, record_testsuite_property):
    q = r3c.query(op, kind + "-" + op + "-canonical")
    old, new, a, b, ordered_equal = normalized_pair(kind, q, backend)
    expected_nodes = {"a"} if op == "impact" else (
        {"b", "c"} if kind == "endpoints" and op != "path" else {"c"})
    for result in (old, new, a, b):
        assert result.status.value == "completed"
        assert set(result.discovered_entities) == expected_nodes
    different = kind in ("attributes", "metadata") and op in ("path", "impact")
    assert (r3b.projection(old) != r3b.projection(new)) is different
    if kind in ("attributes", "metadata") and op == "path":
        assert r3c.variant(a, kind) == r3c.variant(b, kind) == [1]
        assert a.metadata["path_length"] == b.metadata["path_length"] == 1
    # In these fixtures variant 1 precedes variant 2 under the candidate sort.
    assert r3b.projection(a) == r3b.projection(old)
    assert (r3b.projection(b) != r3b.projection(new)) is different
    emit(record_testsuite_property, kind + "_" + op + "_" + backend,
         original_projection_equal=not different, canonical_projection_equal=True,
         ordered_input_equal=ordered_equal, historical_successor_changed=different)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("op", ("path", "dependency"))
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_normalized_budget(kind, op, backend, record_testsuite_property):
    q = r3c.query(op, kind + "-" + op + "-canonical-budget", limited=True)
    old, new, a, b, ordered_equal = normalized_pair(kind, q, backend)
    for result in (a, b):
        assert result.status.value == ("completed" if op == "path" else "incomplete")
        assert result.metadata["truncated"] is True
        assert result.metadata["examined_edges"] == 1
        assert r3c.variant(result, kind) == [1]
    assert r3c.variant(new, kind) == [2]
    assert r3b.projection(old) == r3b.projection(a)
    assert r3b.projection(new) != r3b.projection(b)
    emit(record_testsuite_property, "budget_" + kind + "_" + op + "_" + backend,
         ordered_input_equal=ordered_equal, canonical_projection_equal=True,
         original_projection_equal=False, historical_successor_changed=True)


@pytest.mark.parametrize("backend", r3c.BACKENDS)
@pytest.mark.parametrize("kind", ("attributes", "metadata"))
def test_genuine_capture_predecessor_order_boundary(kind, backend, record_testsuite_property):
    left, right = r3c.pair(kind)
    q = r3c.query("path", kind + "-catalog-order")
    a, ar, av = contracts.capture(left, q, backend)
    b, br, bv = contracts.capture(right, q, backend)
    assert ar["instance_sha256"] == br["instance_sha256"]
    assert a.result_bytes != b.result_bytes
    assert a.receipt_sha256 != b.receipt_sha256
    assert ar["legacy_analysis_id"] == br["legacy_analysis_id"]
    # Independent allowlist is a fixture premise; no receipt is modified.
    catalog = CaptureCatalog([a.receipt_sha256, b.receipt_sha256])
    scope = {"predecessor_graph": right, "predecessor_context": r1.CTX}
    assert read_bundle(encode_bundle(a), expected_receipt_sha256=a.receipt_sha256, **scope) == a
    assert catalog.admit(encode_bundle(a), expected_receipt_sha256=a.receipt_sha256, **scope) == a.receipt_sha256
    assert catalog.admit(encode_bundle(b), expected_receipt_sha256=b.receipt_sha256, **scope) == b.receipt_sha256
    assert len(catalog) == 2
    assert catalog.get(a.receipt_sha256) == a and catalog.get(b.receipt_sha256) == b
    assert set(catalog.receipts_for_legacy_alias(ar["legacy_analysis_id"])) == {a.receipt_sha256, b.receipt_sha256}
    replay = replay_capture(catalog, a.receipt_sha256, **scope,
                            successor_graph=right, successor_context=r1.CTX, backend=backend)
    assert replay.succeeded and replay.status.value == "replayed"
    assert replay.capture is not None
    assert replay.capture.result_bytes == b.result_bytes
    assert replay.capture.result_bytes != a.result_bytes
    assert replay.capture.receipt_sha256 not in (a.receipt_sha256, b.receipt_sha256)
    assert replay.to_dict()["publication_authorized"] is False
    assert replay.to_dict()["incremental_coverage_established"] is False
    assert len(catalog) == 2  # No automatic successor admission.
    assert contracts.inputs(left, q, r1.CTX, backend) != contracts.inputs(right, q, r1.CTX, backend)
    emit(record_testsuite_property, "catalog_" + kind + "_" + backend,
         unordered_predecessor_accepted=True, exact_order_equal=False,
         aliases_retained=2, fresh_replay_matches_successor=True,
         historical_result_reused=False, prior_receipt=ar, other_receipt=br,
         replay=replay.to_dict())


# Normative design feasibility, not measured production compliance.
HARD = {
    "A": (False, False, False, True, False),
    "B": (True, False, True, False, False),
    "C": (True, True, False, False, True),
    "D": (True, True, True, True, True),
}


def eligible(table):
    return tuple(sorted(name for name, gates in table.items() if all(gates)))


def test_decision_is_noncompensatory(record_testsuite_property):
    assert eligible(HARD) == ("D",)
    hold = dict(HARD, D=(True, True, True, False, True))
    assert eligible(hold) == ()
    # Remove H4 only for an explicitly different decision problem; C still
    # fails full binding H3. A contained B+C design is a distinct option.
    interim = dict(HARD, BC=(True, True, True, False, True))
    assert eligible({name: gates[:3] + gates[4:] for name, gates in interim.items()}) == ("BC", "D")
    emit(record_testsuite_property, "decision", criteria=HARD, selected="D",
         containment_first=True, activation=False)


def binding_candidate(before, after):
    # Necessary represented-input correspondence only. No authority,
    # qualification or determinism claim even on equality.
    if before is None or after is None:
        return "missing_binding"
    if before != after:
        return "changed_binding"
    return "requires_independent_qualification"


@pytest.mark.parametrize("kind,expected", [
    ("missing", "missing_binding"), ("order", "changed_binding"),
    ("intent", "changed_binding"), ("context", "changed_binding"),
    ("backend", "changed_binding"), ("producer", "changed_binding"),
    ("exact", "requires_independent_qualification"),
])
def test_binding_prerequisite(kind, expected, record_testsuite_property):
    left, right = r3c.pair("attributes")
    q = r3c.query("path", "binding-" + kind)
    before = contracts.inputs(left, q, r1.CTX, "reference")
    after = before
    if kind == "missing":
        before = None
    elif kind == "order":
        after = contracts.inputs(right, q, r1.CTX, "reference")
    elif kind == "intent":
        # Actual distinct effective selector, not merely a different request ID.
        p, other = contracts.intent_pair("all_none")
        before = contracts.inputs(left, p, r1.CTX, "reference")
        after = contracts.inputs(left, other, r1.CTX, "reference")
    elif kind == "context":
        context = contracts.SemanticContext(relationship_vocabulary_version="oi10-r3c3/v1")
        after = contracts.inputs(left, q, context, "reference")
    elif kind == "backend":
        after = contracts.inputs(left, q, r1.CTX, "networkx")
    elif kind == "producer":
        v = json.loads(before)
        v["producer"] = "different-producer-version"
        after = contracts.wire(v)
    assert binding_candidate(before, after) == expected
    emit(record_testsuite_property, "binding_" + kind, decision=expected,
         reuse_authorized=False)
