"""F2g.3-R2 paired original/corrected finite experiment; not production code."""
from copy import deepcopy
from dataclasses import replace
from enum import Enum
import hashlib
import json
from unittest.mock import patch

import pytest

import test_f2g3_detached_binding as baseline

w, old = baseline.w, baseline.old
Scope, Outcome = baseline.Scope, baseline.Outcome
wire, actual_factory = baseline.wire, baseline.actual_factory
independent_oracle = baseline.independent_oracle


class R2Traversal(baseline.CheckedTraversal):
    """Detect ordinary invocation faults even if the producer catches them.

    Trusted in-process scope only: counters and phase are not tamper-proof.
    "Failed" means admitted but did not complete the checked operation.
    """
    def __init__(self, graph, p, expected):
        super().__init__(graph, p, expected)
        self.phase = "constructing"
        self.attempted = self.admitted = self.completed = 0
        self.rejected = self.failed = 0
        self.first_fault = None

    def check_fault(self):
        w.require(self.first_fault is None, self.first_fault or "latched fault")

    def require_complete(self):
        self.check_fault()
        w.require((self.attempted, self.admitted, self.completed,
                   self.rejected, self.failed, self.calls) == (1, 1, 1, 0, 0, 1),
                  "walk count")

    def walk(self, *args, **kwargs):
        self.attempted += 1
        before = self.calls
        try:
            self.check_fault()
            w.require(self.phase == "executing", "walk phase")
            result = super().walk(*args, **kwargs)
        except Exception as exc:
            delta = self.calls - before
            self.admitted += delta
            if delta:
                self.failed += 1
            else:
                self.rejected += 1
            if self.first_fault is None:
                self.first_fault = str(exc) if isinstance(exc, w.Refusal) else "walk execution error"
            raise
        self.admitted += self.calls - before
        self.completed += 1
        return result


def check_result_types(actual, expected):
    # These are finite public result-type obligations, not arbitrary object isolation.
    for field in ("analysis_type", "status", "semantic_context"):
        w.require(type(getattr(actual, field)) is type(getattr(expected, field)),
                  "result type:" + field)
    for field in ("source_entities", "discovered_entities", "evidence", "observations",
                  "metadata", "parameters"):
        w.require(type(getattr(actual, field)) is type(getattr(expected, field)),
                  "result type:" + field)
    for field in ("evidence", "observations"):
        for left, right in zip(getattr(actual, field), getattr(expected, field)):
            w.require(type(left) is type(right), "result type:" + field + " item")
            if field == "evidence":
                w.require(type(left.verification_status) is type(right.verification_status),
                          "result type:evidence status")


class R2Runner(baseline.DetachedRunner):
    """Keep the original runner intact as a paired experimental control."""
    def _execute(self, graph, plan, kind, run, context):
        w.label(run)
        w.require(run not in self._records, "run already published")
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
        # Single insertion of owned bytes, no external memory transaction claim.
        self._records[run] = (receipt, result_wire)
        return Outcome("completed", result=result, receipt=receipt)



class StatusAlias(str, Enum):
    COMPLETED = "completed"


class EvidenceStatusAlias(str, Enum):
    OBSERVED = "observed"


FAULTS = [
    ("backend_metadata", "final projection"),
    ("extra_metadata", "final projection"),
    ("operation_enum", "result type:analysis_type"),
    ("status_enum", "result type:status"),
    ("evidence_enum", "result type:evidence status"),
    ("observation_subclass", "result type:observations item"),
    ("caught_wrong_intent", "effective walk intent"),
    ("caught_duplicate", "walk count"),
    ("constructor_walk", "walk phase"),
]


def fault_factory(fault):
    def factory(scope):
        analyzer = actual_factory("structural")(scope)
        real = analyzer.analyze
        if fault == "constructor_walk":
            result = real(old.query_for("structural", w.opened(scope.plan)))
            analyzer.analyze = lambda q: result
            return analyzer

        def analyze(q):
            if fault == "caught_wrong_intent":
                with pytest.raises(w.Refusal, match="effective walk intent"):
                    scope.traversal.walk("e")
                # Original accepts this second attempt; R2 refuses it too.
            result = real(q)
            if fault == "backend_metadata":
                original = scope.traversal.result_metadata()
                scope.traversal.result_metadata = lambda: {
                    **original, "computation_backend": "forged_native"}
            elif fault == "extra_metadata":
                original = scope.traversal.result_metadata()
                scope.traversal.result_metadata = lambda: {
                    **original, "unauthorized_approval": True}
            elif fault == "operation_enum":
                result = replace(result, analysis_type=old.ENGINE.QueryType.STRUCTURAL)
            elif fault == "status_enum":
                result = replace(result, status=StatusAlias.COMPLETED)
            elif fault == "evidence_enum":
                first, *rest = result.evidence
                result = replace(result, evidence=(replace(
                    first, verification_status=EvidenceStatusAlias.OBSERVED), *rest))
            elif fault == "observation_subclass":
                first, *rest = result.observations
                alias = type("ObservationAlias", (type(first),), {})
                result = replace(result, observations=(alias(**vars(first)), *rest))
            elif fault == "caught_duplicate":
                with pytest.raises(w.Refusal, match="walk count"):
                    real(q)
            return result
        analyzer.analyze = analyze
        return analyzer
    return factory


@pytest.mark.parametrize("fault,reason", FAULTS)
def test_original_accepts_and_r2_refuses_same_fault(fault, reason, record_testsuite_property):
    first = baseline.DetachedRunner({"structural": fault_factory(fault)})
    second = R2Runner({"structural": fault_factory(fault)})
    with patch("builtins.input", side_effect=AssertionError("interactive prompt")):
        before = first.execute(old.fixture(), old.plan(), "structural", "paired")
        after = second.execute(old.fixture(), old.plan(), "structural", "paired")
    assert before.status == "completed" and first.record("paired") is not None
    assert (after.status, after.reason, after.result, after.receipt) == (
        "refused", reason, None, b"")
    assert second.record("paired") is None and len(second) == 0
    record_testsuite_property("f2g3_r2_fault_" + fault, json.dumps({
        "original": before.status, "corrected": after.status,
        "reason": after.reason}, sort_keys=True))


@pytest.mark.parametrize("index", range(len(baseline.CASES)))
def test_r2_retains_actual_consumer_bytes_and_receipt(index, tmp_path, record_testsuite_property):
    kind, p, status = baseline.CASES[index]
    g = old.fixture()
    captured = []
    def factory(scope):
        captured.append(scope.traversal)
        return actual_factory(kind)(scope)
    first = baseline.DetachedRunner(baseline.factories())
    second = R2Runner({kind: factory})
    prior = first.execute(g, p, kind, "case")
    current = second.execute(g, p, kind, "case")
    assert prior.status == current.status == "completed"
    assert current.result.status.value == status
    expected = old.ENGINE.GraphAnalysisEngine(old.old_graph(w.capture(g, w.default_context()))).execute(
        old.query_for(kind, p))
    assert prior.result.to_dict() == current.result.to_dict() == expected.to_dict()
    writer = old.WRITER.AnalysisArtifactSerializer
    actual_file = writer.write_bundle([current.result], tmp_path / "r2.json")
    expected_file = writer.write_bundle([expected], tmp_path / "legacy.json")
    assert actual_file.read_bytes() == expected_file.read_bytes()
    assert first.record("case") == second.record("case")
    assert prior.receipt == current.receipt
    assert len(captured) == 1
    tr = captured[0]
    assert (tr.attempted, tr.admitted, tr.completed, tr.rejected, tr.failed,
            tr.phase, tr.first_fault) == (1, 1, 1, 0, 0, "checking", None)
    record_testsuite_property("f2g3_r2_projection_" + str(index), json.dumps({
        "receipt": json.loads(current.receipt),
        "legacy_bundle_sha256": hashlib.sha256(actual_file.read_bytes()).hexdigest(),
        "analysis_status": status}, sort_keys=True))


@pytest.mark.parametrize("fault", ["wrong_intent", "execution_error"])
def test_accounting_is_monotone_when_failure_is_caught(fault):
    snapshot = w.capture(old.fixture(), w.default_context())
    p = old.plan()
    plan = w.seal_plan(snapshot, p)
    raw, claim = w.walk(snapshot, plan, "counter")
    tr = R2Traversal(old.old_graph(snapshot), p,
                     old.old_walk(snapshot, plan, "counter", raw, claim))
    tr.phase = "executing"
    if fault == "wrong_intent":
        with pytest.raises(w.Refusal, match="effective walk intent"):
            tr.walk("e")
        counts = (1, 0, 0, 1, 0)
        reason = "effective walk intent"
    else:
        with patch.object(old.TRAVERSAL.GraphTraversalEngine, "walk",
                          side_effect=RuntimeError("controlled failure")):
            with pytest.raises(RuntimeError, match="controlled failure"):
                tr.walk("a")
        counts = (1, 1, 0, 0, 1)
        reason = "walk execution error"
    assert (tr.attempted, tr.admitted, tr.completed, tr.rejected, tr.failed) == counts
    with pytest.raises(w.Refusal, match=reason):
        tr.walk("a")
    assert (tr.attempted, tr.admitted, tr.completed, tr.rejected, tr.failed) == (
        counts[0]+1, counts[1], counts[2], counts[3]+1, counts[4])
    assert tr.first_fault == reason
    with pytest.raises(w.Refusal, match=reason):
        tr.require_complete()
