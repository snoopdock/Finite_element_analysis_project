"""F2g.3 bounded detached analyzer binding, not production orchestration."""
from copy import deepcopy
from dataclasses import dataclass, replace
import hashlib
import json
from types import MappingProxyType
from unittest.mock import patch

import pytest

import f2f3_experiment as w
import f2f3_legacy_probe as old
from test_f2f3_witness_qualification import independent_oracle


def wire(value):
    # v1 comparison bytes, not a new strict witness or persistence codec.
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def actual_factory(kind):
    # Legacy consumer supplies concrete classes; no candidate-wide mutable registry.
    cls = {"structural": old.ENGINE.StructuralAnalyzer,
           "dependency": old.ENGINE.DependencyAnalyzer,
           "path": old.ENGINE.PathAnalyzer}[kind]
    return lambda scope: cls(scope.graph, traversal_engine=scope.traversal)


@dataclass(frozen=True)
class Scope:
    graph: object
    traversal: object
    context: object
    snapshot: bytes
    plan: bytes
    kind: str
    run: str


@dataclass(frozen=True)
class Outcome:
    status: str
    reason: str = ""
    result: object = None
    receipt: bytes = b""


class CheckedTraversal(old.TRAVERSAL.GraphTraversalEngine):
    """Actual reference walk with bounded argument/result comparison."""
    def __init__(self, graph, p, expected):
        super().__init__(graph)
        self.p = deepcopy(p)
        self.expected = deepcopy(expected)
        self.calls = 0

    def walk(self, start_node, *, direction=old.TRAVERSAL.TraversalDirection.OUTGOING,
             relation_types=None, max_depth=1, max_visited_nodes=None, max_steps=None):
        args = old.old_args(self.p)
        w.require(self.calls == 0, "walk count")
        w.require(start_node == self.p["source"] and direction == args["direction"]
                  and (None if relation_types is None else tuple(sorted(relation_types))) == args["relation_types"]
                  and (max_depth, max_visited_nodes, max_steps) ==
                  (args["max_depth"], args["max_visited_nodes"], args["max_steps"]),
                  "effective walk intent")
        self.calls += 1
        result = super().walk(start_node, direction=direction, relation_types=relation_types,
                              max_depth=max_depth, max_visited_nodes=max_visited_nodes,
                              max_steps=max_steps)
        w.require(result == self.expected, "walk projection")
        return result


class DetachedRunner:
    """Trusted synchronous test harness; not a sandbox or durable transaction."""
    def __init__(self, factories):
        self.factories = MappingProxyType(dict(factories))
        self._records = {}
        self._busy = False

    def record(self, run):
        return self._records.get(run)

    def __len__(self):
        return len(self._records)

    def execute(self, graph, plan, kind, run, context=None):
        if self._busy:
            return Outcome("refused", "interleaved call")
        self._busy = True
        try:
            return self._execute(graph, plan, kind, run,
                                 w.default_context() if context is None else context)
        except w.Refusal as exc:
            return Outcome("refused", str(exc))
        except Exception as exc:
            return Outcome("error", type(exc).__name__)
        finally:
            self._busy = False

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
        traversal = CheckedTraversal(owned, p, expected_walk)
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
        guard()
        w.require(getattr(analyzer, "graph", None) is owned and
                  getattr(analyzer, "traversal", None) is traversal, "analyzer binding")
        w.require(traversal.native_execution_counter_snapshot() is None, "reference counter scope")
        primitive = analyzer.analyze(query)
        guard()
        w.require(analyzer.graph is owned and analyzer.traversal is traversal, "analyzer binding")
        w.require(traversal.calls == 1, "walk count")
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
        w.require(wire(primitive.to_dict()) == wire(expected.to_dict()), "result projection")
        result = replace(primitive, metadata={**primitive.metadata, **traversal.result_metadata()},
                         semantic_context=interpretation,
                         analysis_id=old.ENGINE.make_analysis_id(
                             analysis_type=primitive.analysis_type, query_id=primitive.query_id,
                             graph_fingerprint=primitive.graph_fingerprint,
                             parameters=primitive.parameters, semantic_context=interpretation))
        guard()
        result_wire = wire(result.to_dict())
        receipt = wire({"schema": "f2g3-binding-receipt/v1", "run": run,
                        "kind": kind, "snapshot_id": witness["snapshot_id"],
                        "plan_id": witness["plan_id"], "context_id": witness["context_id"],
                        "witness_id": witness_id,
                        "legacy_projection_sha256": hashlib.sha256(result_wire).hexdigest(),
                        "native_counters": None, "scope": "reference fixture projection"})
        # Single insertion of owned bytes, no external memory transaction claim.
        self._records[run] = (receipt, result_wire)
        return Outcome("completed", result=result, receipt=receipt)


def factories():
    return {kind: actual_factory(kind) for kind in ("structural", "dependency", "path")}


CASES = [
    ("structural", old.plan(direction="both"), "completed"),
    ("structural", old.plan(relations=[]), "no_match"),
    ("dependency", old.plan(direction="both", relations=["R"], depth=w.UNBOUNDED, visited=1), "incomplete"),
    ("path", old.plan(target="b", depth=w.UNBOUNDED, steps=2), "completed"),
    ("path", old.plan(target="e", depth=1), "no_match"),
    ("path", old.plan(target="d", depth=w.UNBOUNDED), "completed"),
    ("path", old.plan(source="d", target="a", direction="incoming", depth=w.UNBOUNDED), "completed"),
]


@pytest.mark.parametrize("index", range(len(CASES)))
def test_actual_consumer_projection_and_machine_disposition(index, tmp_path, record_testsuite_property):
    kind, p, status = CASES[index]
    g = old.fixture()
    runner = DetachedRunner(factories())
    with patch("builtins.input", side_effect=AssertionError("interactive prompt")):
        outcome = runner.execute(g, p, kind, "case")
    assert outcome.status == "completed" and outcome.result.status.value == status
    expected = old.ENGINE.GraphAnalysisEngine(old.old_graph(w.capture(g, w.default_context()))).execute(
        old.query_for(kind, p))
    assert outcome.result.to_dict() == expected.to_dict()
    writer = old.WRITER.AnalysisArtifactSerializer
    actual_file = writer.write_bundle([outcome.result], tmp_path / "candidate.json")
    expected_file = writer.write_bundle([expected], tmp_path / "legacy.json")
    assert actual_file.read_bytes() == expected_file.read_bytes()
    receipt, payload = runner.record("case")
    assert receipt == outcome.receipt and payload == wire(expected.to_dict())
    r = json.loads(receipt)
    assert r["legacy_projection_sha256"] == hashlib.sha256(payload).hexdigest()
    assert r["native_counters"] is None and len(runner) == 1
    record_testsuite_property("f2g3_projection_" + str(index), json.dumps({
        "receipt": r, "legacy_bundle_sha256": hashlib.sha256(actual_file.read_bytes()).hexdigest(),
        "analysis_status": status}, sort_keys=True))


@pytest.mark.parametrize("fault,reason", [
    ("wrong_graph_binding", "analyzer binding"),
    ("wrong_traversal_binding", "analyzer binding"),
    ("wrong_query", "query correspondence"),
    ("wrong_operation", "operation correspondence"),
    ("wrong_source", "source correspondence"),
    ("foreign_graph", "graph correspondence"),
    ("forged_body", "result projection"),
    ("forged_context", "result projection"),
    ("owned_graph_mutation", "owned snapshot drift"),
    ("context_drift", "context version"),
    ("request_drift", "request drift"),
    ("wrong_walk_intent", "effective walk intent"),
    ("duplicate_walk", "walk count"),
    ("zero_walk", "walk count"),
    ("counter_scope", "reference counter scope"),
])
def test_faults_refused_before_publication(fault, reason):
    g, p = old.fixture(), old.plan()
    mapping = factories()

    def factory(scope):
        analyzer = actual_factory("structural")(scope)
        real = analyzer.analyze
        if fault == "wrong_graph_binding":
            analyzer.graph = old.old_graph(scope.snapshot)
        if fault == "wrong_traversal_binding":
            analyzer.traversal = old.TRAVERSAL.GraphTraversalEngine(scope.graph)

        def analyze(q):
            if fault == "zero_walk":
                return None
            if fault == "wrong_walk_intent":
                return scope.traversal.walk("e")
            result = real(q)
            if fault == "wrong_query":
                return replace(result, query_id="foreign")
            if fault == "wrong_operation":
                return replace(result, analysis_type=old.ENGINE.QueryType.DEPENDENCY)
            if fault == "wrong_source":
                return replace(result, source_entities=("e",))
            if fault == "foreign_graph":
                return replace(result, graph_fingerprint="graph:foreign")
            if fault == "forged_body":
                return replace(result, discovered_entities=("e",))
            if fault == "forged_context":
                return replace(result, semantic_context=old.CONTEXT.SemanticContext(
                    relationship_vocabulary_version="future"))
            if fault == "owned_graph_mutation":
                scope.graph.edges.reverse()
            if fault == "context_drift":
                object.__setattr__(scope.context, "relationship_vocabulary_version", "future")
            if fault == "request_drift":
                q.constraints["direction"] = "incoming"
            if fault == "duplicate_walk":
                real(q)
            if fault == "counter_scope":
                scope.traversal.native_execution_counter_snapshot = lambda: {"queries_attempted": 1}
            return result
        analyzer.analyze = analyze
        return analyzer

    mapping["structural"] = factory
    runner = DetachedRunner(mapping)
    with patch("builtins.input", side_effect=AssertionError("interactive prompt")):
        result = runner.execute(g, p, "structural", "fault")
    assert (result.status, result.reason) == ("refused", reason)
    assert result.result is None and runner.record("fault") is None and len(runner) == 0


@pytest.mark.parametrize("fault,reason", [
    ("missing_route", "missing route"), ("impact", "projection scope"),
    ("invalid_plan", "source membership"), ("context", "context version"),
    ("caller_mutation", "caller scope drift"),
])
def test_admission_and_caller_scope_refusal(fault, reason):
    g, p, context = old.fixture(), old.plan(), w.default_context()
    mapping, kind = factories(), "structural"
    if fault == "missing_route":
        mapping.pop(kind)
    if fault == "impact":
        kind = "impact"
    if fault == "invalid_plan":
        p["source"] = "missing"
    if fault == "context":
        context["relationship_vocabulary_version"] = "future"
    if fault == "caller_mutation":
        def mutate(scope):
            g["edges"].reverse()
            return actual_factory(kind)(scope)
        mapping[kind] = mutate
    result = DetachedRunner(mapping).execute(g, p, kind, "admit", context)
    assert (result.status, result.reason, result.result) == ("refused", reason, None)


def test_fresh_binding_frozen_registry_reuse_and_owned_publication():
    calls = []
    mapping = factories()

    def factory(scope):
        analyzer = actual_factory("structural")(scope)
        calls.append((scope, analyzer))
        return analyzer

    mapping["structural"] = factory
    runner = DetachedRunner(mapping)
    mapping.clear()
    g, p = old.fixture(), old.plan()
    first = runner.execute(g, p, "structural", "first")
    second = runner.execute(g, p, "structural", "second")
    assert first.status == second.status == "completed"
    assert len(calls) == 2 and calls[0][1] is not calls[1][1]
    assert calls[0][0].graph is not calls[1][0].graph
    assert calls[0][0].traversal is not calls[1][0].traversal
    assert first.result.to_dict() == second.result.to_dict()
    assert first.receipt != second.receipt
    saved = runner.record("first")
    first.result.metadata["changed"] = True
    assert runner.record("first") == saved
    assert runner.execute(g, p, "structural", "first").reason == "run already published"
    assert len(runner) == 2 and len(calls) == 2


def test_exception_and_reentrant_call_have_terminal_outcomes_and_recovery():
    calls = []
    mapping = factories()
    runner = None

    def factory(scope):
        if not calls:
            calls.append(runner.execute(old.fixture(), old.plan(), "structural", "inner"))
            raise RuntimeError("controlled failure")
        return actual_factory("structural")(scope)

    mapping["structural"] = factory
    runner = DetachedRunner(mapping)
    first = runner.execute(old.fixture(), old.plan(), "structural", "outer")
    assert (first.status, first.reason) == ("error", "RuntimeError")
    assert (calls[0].status, calls[0].reason) == ("refused", "interleaved call")
    assert len(runner) == 0
    recovered = runner.execute(old.fixture(), old.plan(), "structural", "outer")
    assert recovered.status == "completed" and len(runner) == 1
