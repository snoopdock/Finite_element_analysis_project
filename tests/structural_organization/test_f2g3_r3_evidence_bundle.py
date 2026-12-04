"""F2g.3-R3 finite evidence retention/readback; no production persistence API."""
from copy import deepcopy
from dataclasses import dataclass, replace
import hashlib
import json
from unittest.mock import patch

import pytest

import test_f2g3_r2_verification_boundary as r2

baseline, w, old = r2.baseline, r2.w, r2.old
Scope, Outcome = r2.Scope, r2.Outcome
wire, actual_factory = r2.wire, r2.actual_factory
independent_oracle = r2.independent_oracle
R2Traversal, check_result_types = r2.R2Traversal, r2.check_result_types

NAMES = ("request", "snapshot", "plan", "witness", "result", "receipt")
LIMITS = (16384, 16384, 16384, 16384, 65536, 4096)
MAX_TOTAL = 131072
MAX_MANIFEST = 4096
MAX_RECORDS = 8
VERSION = "f2g3-r3-evidence/v1"
DOMAIN = b"f2g3-r3-evidence/v1\0"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class EvidenceBundle:
    parts: tuple
    manifest: bytes


def check_parts(parts):
    w.require(type(parts) is tuple and len(parts) == len(NAMES), "component set")
    for value, cap in zip(parts, LIMITS):
        w.require(type(value) is bytes, "component type")
        w.require(0 < len(value) <= cap, "component size")
    w.require(sum(map(len, parts)) <= MAX_TOTAL, "bundle size")


def manifest_for(parts):
    check_parts(parts)
    return wire({"schema": VERSION, "projection_contract": "legacy-reference-fixture/v1",
                 "parts": [{"role": name, "bytes": len(raw), "sha256": sha(raw)}
                           for name, raw in zip(NAMES, parts)]})


def seal(parts):
    return EvidenceBundle(parts, manifest_for(parts))


def bundle_id(bundle):
    return sha(DOMAIN + bundle.manifest)


def verify_bundle(bundle, expected_id, run, kind):
    """Read from owned bytes only, no original factory/runner or caller graph.

    A digest supplied by a trusted caller binds bytes, not authorization.
    Even a consistently rehashed contradictory record must fail semantics.
    """
    w.label(run)
    w.require(type(bundle) is EvidenceBundle, "bundle type")
    w.require(type(bundle.manifest) is bytes and 0 < len(bundle.manifest) <= MAX_MANIFEST,
              "manifest size or type")
    w.require(bundle.manifest == manifest_for(bundle.parts), "manifest correspondence")
    w.require(type(expected_id) is str and bundle_id(bundle) == expected_id, "bundle identity")
    request, snapshot, plan, raw, result, receipt = bundle.parts
    s, p = w.opened(snapshot), w.opened(plan)
    w.require(w.capture(s["graph"], s["context"]) == snapshot, "snapshot correspondence")
    w.require(w.seal_plan(snapshot, p) == plan, "plan correspondence")
    query = old.query_for(kind, p)
    graph = old.old_graph(snapshot)
    old.QUERIES.validate_query(query, graph)
    w.require(request == wire(query.to_dict()), "request correspondence")
    witness_id = w.identify("computational-witness", w.opened(raw))
    value = w.verify(snapshot, plan, run, raw, witness_id)
    events, hits, stop, target, count = independent_oracle(s["graph"], p)
    w.require([(e["occurrence"], e["from"], e["to"], e["depth"], e["disposition"])
               for e in value["events"]] == events, "oracle events")
    w.require([(h["node"], h["depth"], tuple(h["path"])) for h in value["hits"]] == hits
              and (value["termination"], value["target_outcome"], value["visited_count"],
                   value["examined_count"]) == (stop, target, count, len(events)), "oracle outcome")
    # Separate actual legacy reference route; shared implementation, not formal independence.
    expected = old.ENGINE.GraphAnalysisEngine(
        graph, semantic_context=old.CONTEXT.SemanticContext(**s["context"])).execute(query)
    w.require(result == wire(expected.to_dict()), "result correspondence")
    expected_receipt = wire({"schema": "f2g3-binding-receipt/v1", "run": run,
                             "kind": kind, "snapshot_id": value["snapshot_id"],
                             "plan_id": value["plan_id"], "context_id": value["context_id"],
                             "witness_id": witness_id, "legacy_projection_sha256": sha(result),
                             "native_counters": None, "scope": "reference fixture projection"})
    w.require(receipt == expected_receipt, "receipt correspondence")
    return result


class R3Runner(r2.R2Runner):
    """Retain the accepted R2 comparison and atomically insert one finite record."""
    def evidence(self, run):
        return self._records.get(run)

    def record(self, run):
        b = self.evidence(run)
        return None if b is None else (b.parts[5], b.parts[4])

    def _execute(self, graph, plan, kind, run, context):
        w.label(run)
        w.require(run not in self._records, "run already published")
        w.require(len(self._records) < MAX_RECORDS, "retention limit")
        snapshot = w.capture(graph, context)
        plan_wire = w.seal_plan(snapshot, plan)
        p = w.opened(plan_wire)
        # query_for refuses IMPACT and incompatible plan/query projections.
        query = old.query_for(kind, p)
        factory = self.factories.get(kind)
        w.require(callable(factory), "missing route")
        owned = old.old_graph(snapshot)
        interpretation = old.CONTEXT.SemanticContext(**w.opened(snapshot)["context"])
        old.QUERIES.validate_query(query, owned)
        request_wire = wire(query.to_dict())
        raw, witness_id = w.walk(snapshot, plan_wire, run)
        witness = w.verify(snapshot, plan_wire, run, raw, witness_id)
        expected_walk = old.old_walk(snapshot, plan_wire, run, raw, witness_id)
        # Independently supplied fixture oracle; shared legacy projection below.
        events, hits, stop, target, count = independent_oracle(w.opened(snapshot)["graph"], p)
        w.require([(e["occurrence"], e["from"], e["to"], e["depth"], e["disposition"])
                   for e in witness["events"]] == events, "oracle events")
        w.require([(h["node"], h["depth"], tuple(h["path"])) for h in witness["hits"]] == hits
                  and (witness["termination"], witness["target_outcome"], witness["visited_count"],
                       witness["examined_count"]) == (stop, target, count, len(events)), "oracle outcome")
        traversal = R2Traversal(owned, p, expected_walk)
        scope = Scope(owned, traversal, interpretation, snapshot, plan_wire, kind, run)

        def guard():
            w.require(scope.graph is owned and scope.traversal is traversal and
                      scope.context is interpretation and traversal.graph is owned and
                      scope.snapshot == snapshot and scope.plan == plan_wire and
                      scope.kind == kind and scope.run == run, "scope drift")
            w.require(w.capture(owned.to_dict(), interpretation.to_dict()) == snapshot,
                      "owned snapshot drift")
            w.require(w.capture(graph, context) == snapshot and w.seal_plan(snapshot, plan) == plan_wire,
                      "caller scope drift")
            w.require(wire(query.to_dict()) == request_wire, "request drift")

        guard()
        analyzer = factory(scope)
        traversal.check_fault()
        guard()
        w.require(getattr(analyzer, "graph", None) is owned and
                  getattr(analyzer, "traversal", None) is traversal, "analyzer binding")
        w.require(traversal.native_execution_counter_snapshot() is None, "reference counter scope")
        traversal.phase = "executing"
        try:
            primitive = analyzer.analyze(query)
        finally:
            traversal.phase = "checking"
        traversal.check_fault()
        guard()
        w.require(analyzer.graph is owned and analyzer.traversal is traversal, "analyzer binding")
        traversal.require_complete()
        w.require(traversal.native_execution_counter_snapshot() is None, "reference counter scope")
        w.require(type(primitive) is old.ENGINE.GraphAnalysisResult, "result type")
        w.require(primitive.query_id == query.query_id, "query correspondence")
        w.require(primitive.analysis_type.value == kind, "operation correspondence")
        w.require(primitive.source_entities == query.source_entities, "source correspondence")
        w.require(primitive.graph_fingerprint == old.IDENTITY.graph_fingerprint(owned),
                  "graph correspondence")
        # Expected projection from independently checked witness, not factory output.
        check_graph = old.old_graph(snapshot)
        check_traversal = old.TRAVERSAL.GraphTraversalEngine(check_graph)
        check_scope = Scope(check_graph, check_traversal,
                            old.CONTEXT.SemanticContext(**w.default_context()),
                            snapshot, plan_wire, kind, run)
        checker = actual_factory(kind)(check_scope)
        with patch.object(check_traversal, "walk", return_value=expected_walk) as check_call:
            expected = checker.analyze(old.query_for(kind, p))
            w.require(check_call.call_count == 1, "checker walk count")
        check_result_types(primitive, expected)
        w.require(wire(primitive.to_dict()) == wire(expected.to_dict()), "result projection")
        result = replace(primitive, metadata={**primitive.metadata, **traversal.result_metadata()},
                         semantic_context=interpretation,
                         analysis_id=old.ENGINE.make_analysis_id(
                             analysis_type=primitive.analysis_type, query_id=primitive.query_id,
                             graph_fingerprint=primitive.graph_fingerprint,
                             parameters=primitive.parameters, semantic_context=interpretation))
        # Independently derive final legacy metadata and identity from the checker route.
        expected_final = replace(expected, metadata={**expected.metadata, **check_traversal.result_metadata()},
                                 semantic_context=check_scope.context,
                                 analysis_id=old.ENGINE.make_analysis_id(
                                     analysis_type=expected.analysis_type, query_id=expected.query_id,
                                     graph_fingerprint=expected.graph_fingerprint,
                                     parameters=expected.parameters, semantic_context=check_scope.context))
        guard()
        traversal.require_complete()
        w.require(traversal.native_execution_counter_snapshot() is None, "reference counter scope")
        check_result_types(result, expected_final)
        result_wire = wire(result.to_dict())
        w.require(result_wire == wire(expected_final.to_dict()), "final projection")
        receipt = wire({"schema": "f2g3-binding-receipt/v1", "run": run,
                        "kind": kind, "snapshot_id": witness["snapshot_id"],
                        "plan_id": witness["plan_id"], "context_id": witness["context_id"],
                        "witness_id": witness_id,
                        "legacy_projection_sha256": hashlib.sha256(result_wire).hexdigest(),
                        "native_counters": None, "scope": "reference fixture projection"})
        bundle = seal((request_wire, snapshot, plan_wire, raw, result_wire, receipt))
        # Readback verification is before the only publication; no factory callback after it.
        verify_bundle(bundle, bundle_id(bundle), run, kind)
        self._records[run] = bundle
        return Outcome("completed", result=result, receipt=receipt)



def published(index=0):
    kind, original_plan, _ = baseline.CASES[index]
    p = deepcopy(original_plan)  # Each publication owns a fresh caller fixture.
    g = old.fixture()
    runner = R3Runner(baseline.factories())
    outcome = runner.execute(g, p, kind, "bundle")
    assert outcome.status == "completed", outcome
    bundle = runner.evidence("bundle")
    return runner, bundle, kind, p, g, outcome


@pytest.mark.parametrize("index", range(len(baseline.CASES)))
def test_recover_complete_record_without_caller_or_factory(index, tmp_path, record_testsuite_property):
    runner, bundle, kind, p, g, outcome = published(index)
    expected = r2.R2Runner(baseline.factories()).execute(g, p, kind, "bundle")
    assert expected.status == "completed"
    assert outcome.result.to_dict() == expected.result.to_dict()
    assert outcome.receipt == expected.receipt
    assert runner.record("bundle") == (expected.receipt, wire(expected.result.to_dict()))
    assert verify_bundle(bundle, bundle_id(bundle), "bundle", kind) == bundle.parts[4]
    # Transport bytes into a fresh record; no retained caller/factory dependencies.
    recovered = EvidenceBundle(tuple(bytes(bytearray(v)) for v in bundle.parts),
                               bytes(bytearray(bundle.manifest)))
    g["edges"].clear()
    p["relations"] = {"tag": "SET", "values": []}
    outcome.result.metadata["changed"] = True
    assert recovered == bundle
    with patch("builtins.input", side_effect=AssertionError("interactive prompt")):
        assert verify_bundle(recovered, bundle_id(bundle), "bundle", kind) == bundle.parts[4]
    writer = old.WRITER.AnalysisArtifactSerializer
    path = writer.write_bundle([expected.result], tmp_path / "legacy.json")
    record_testsuite_property("f2g3_r3_bundle_" + str(index), json.dumps({
        "bundle_id": bundle_id(bundle), "manifest": json.loads(bundle.manifest),
        "receipt": json.loads(bundle.parts[5]), "legacy_bundle_sha256": sha(path.read_bytes()),
        "analysis_status": expected.result.status.value}, sort_keys=True))


@pytest.mark.parametrize("index", range(len(NAMES)), ids=NAMES)
@pytest.mark.parametrize("mode,reason", [("missing", "component size"), ("changed", "manifest correspondence")])
def test_missing_or_changed_component_refused(index, mode, reason):
    _, bundle, kind, _, _, _ = published()
    parts = list(bundle.parts)
    parts[index] = b"" if mode == "missing" else parts[index] + b" "
    tampered = replace(bundle, parts=tuple(parts))
    with pytest.raises(w.Refusal, match="^" + reason + "$"):
        verify_bundle(tampered, bundle_id(bundle), "bundle", kind)


@pytest.mark.parametrize("index,reason", [
    (0, "request correspondence"), (1, "witness correspondence"),
    (2, "request correspondence"), (3, "witness correspondence"),
    (4, "result correspondence"), (5, "receipt correspondence"),
], ids=NAMES)
def test_consistently_rehashed_contradictions_refused(index, reason):
    if index == 3:
        # A dedicated one-edge known-answer instance, not a positional CASES
        # fixture. Establish the mutation precondition before fault injection.
        kind = "structural"
        g = {"nodes": [old.node("a"), old.node("b")],
             "edges": [old.edge("a", "b")]}
        p = old.plan(source="a", direction="outgoing", depth=1)
        runner = R3Runner(baseline.factories())
        outcome = runner.execute(g, p, kind, "bundle")
        assert outcome.status == "completed", outcome
        bundle = runner.evidence("bundle")
        assert verify_bundle(bundle, bundle_id(bundle), "bundle", kind) == bundle.parts[4]
        events = w.opened(bundle.parts[3])["events"]
        assert [(e["occurrence"], e["from"], e["to"], e["disposition"])
                for e in events] == [(0, "a", "b", "DISCOVERED")]
    else:
        _, bundle, kind, p, g, _ = published()
    parts = list(bundle.parts)
    if index == 0:
        value = json.loads(parts[index])
        value["query_id"] = "foreign"
        parts[index] = wire(value)
    elif index == 1:
        g["edges"].reverse()
        parts[index] = w.capture(g, w.default_context())
    elif index == 2:
        parts[index] = w.seal_plan(parts[1], old.plan(direction="incoming"))
    elif index == 3:
        value = w.opened(parts[index])
        value["events"][0]["occurrence"] = 99
        parts[index] = w.canonical(value)
        # Bind the receipt to the forged witness too, not only the manifest.
        receipt = json.loads(parts[5])
        receipt["witness_id"] = w.identify("computational-witness", value)
        parts[5] = wire(receipt)
        assert w.opened(parts[index])["events"][0]["occurrence"] == 99
    elif index == 4:
        value = json.loads(parts[index])
        value["metadata"]["computation_backend"] = "forged_native"
        parts[index] = wire(value)
    else:
        value = json.loads(parts[index])
        value["native_counters"] = {}
        parts[index] = wire(value)
    forged = seal(tuple(parts))
    assert bundle_id(forged) != bundle_id(bundle)
    # Integrity check alone would pass; give the newly recomputed manifest ID.
    with pytest.raises(w.Refusal, match="^" + reason + "$"):
        verify_bundle(forged, bundle_id(forged), "bundle", kind)


@pytest.mark.parametrize("fault,reason", [
    ("id", "bundle identity"), ("run", "witness correspondence"),
    ("kind", "projection scope"),
])
def test_external_binding_refused(fault, reason):
    _, bundle, kind, _, _, _ = published()
    with pytest.raises(w.Refusal, match="^" + reason + "$"):
        verify_bundle(bundle, "0"*64 if fault == "id" else bundle_id(bundle),
                      "foreign" if fault == "run" else "bundle",
                      "impact" if fault == "kind" else kind)


def test_capacity_refuses_without_eviction_or_new_factory_invocation():
    calls = []
    def factory(scope):
        calls.append(scope.run)
        return actual_factory("structural")(scope)
    runner = R3Runner({"structural": factory})
    for i in range(MAX_RECORDS):
        assert runner.execute(old.fixture(), old.plan(), "structural", "run-" + str(i)).status == "completed"
    before = tuple(runner.evidence("run-" + str(i)) for i in range(MAX_RECORDS))
    result = runner.execute(old.fixture(), old.plan(), "structural", "overflow")
    assert (result.status, result.reason) == ("refused", "retention limit")
    assert len(calls) == len(runner) == MAX_RECORDS
    assert runner.evidence("overflow") is None
    assert before == tuple(runner.evidence("run-" + str(i)) for i in range(MAX_RECORDS))
    assert runner.execute(old.fixture(), old.plan(), "structural", "run-0").reason == "run already published"


@pytest.mark.parametrize("defect,reason", [
    ("type", "component type"), ("size", "component size"),
])
def test_component_admission_bounds(defect, reason):
    _, bundle, _, _, _, _ = published()
    parts = list(bundle.parts)
    parts[0] = bytearray(parts[0]) if defect == "type" else b"x" * (LIMITS[0]+1)
    with pytest.raises(w.Refusal, match="^" + reason + "$"):
        seal(tuple(parts))


def test_reader_refusal_prevents_publication_and_prior_record_survives():
    runner, bundle, kind, p, g, _ = published()
    with patch(__name__ + ".verify_bundle", side_effect=w.Refusal("controlled readback failure")):
        result = runner.execute(g, p, kind, "failed")
    assert (result.status, result.reason) == ("refused", "controlled readback failure")
    assert runner.evidence("failed") is None and len(runner) == 1
    assert runner.evidence("bundle") == bundle
    assert runner.execute(g, p, kind, "failed").status == "completed"
    assert len(runner) == 2
