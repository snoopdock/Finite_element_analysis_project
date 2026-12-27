"""F2h.2 finite contract examples, not a runner, production API or wire codec.

Read already measured argument facts. Do not normalize a public request here,
predict an IMPACT plan, replace the actual walk or confer publication authority.
"""
from dataclasses import dataclass
import json

import pytest

import test_f2h1_public_operation_boundary as measured

old = measured.old


@dataclass(frozen=True)
class WalkArguments:
    source: str
    direction: str
    selector: str
    ordered_relations: tuple
    depth: int | None
    visited: int | None
    steps: int | None

    @classmethod
    def from_observation(cls, bound):
        source, direction, relations, depth, visited, steps = bound
        if type(source) is not str or not source or source.strip() != source:
            raise ValueError("source")
        if type(direction) is not str or direction not in ("outgoing", "incoming", "both"):
            raise ValueError("direction")
        if relations is not None and (
            type(relations) is not tuple or
            any(type(r) is not str or not r or r.strip() != r for r in relations)
            or len(set(relations)) != len(relations)
        ):
            raise ValueError("relations")
        if depth is not None and (type(depth) is not int or depth < 0):
            raise ValueError("depth")
        for label, value in (("visited", visited), ("steps", steps)):
            if value is not None and (type(value) is not int or value < 1):
                raise ValueError(label)
        return cls(source, direction, "ALL" if relations is None else "SET",
                   () if relations is None else relations, depth, visited, steps)

    def effective_key(self):
        # Graph operation equality only: no snapshot, attempt, context, identity,
        # ordering, projection, or execution equality claim.
        return (self.source, self.direction, self.selector,
                frozenset(self.ordered_relations), self.depth, self.visited, self.steps)


def normalized_request_bytes(query):
    # Local fixture comparison encoding only. Not a general legacy encoder:
    # broader Python values, resource ceilings and authorization remain open.
    return json.dumps(query.to_dict(), sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def observe(request, graph=None, **options):
    service = measured.service_module.SemanticGraphAnalysisService(
        measured.graph() if graph is None else graph, **options)
    with measured.observe(service) as (trace, walks, snapshots):
        result = service.analyze(request)
    assert ((detached := service.memory.get(result.analysis_id)) is not result and detached == result)
    assert trace == measured.expected_trace(request.query_type.value, len(walks),
                                            request.query_type.value == "impact")
    return result, [WalkArguments.from_observation(w["bound"]) for w in walks]


def test_selector_distinction_and_normalized_request_identity(record_testsuite_property):
    variants = [measured.public("same", "structural", c)
                for c in ({}, {"relation_types":None}, {"relation_types":[]})]
    records = [observe(q) for q in variants]
    a,b,c = [ops[0] for _,ops in records]
    assert a == b == WalkArguments("a","outgoing","ALL",(),1,None,None)
    assert c == WalkArguments("a","outgoing","SET",(),1,None,None)
    assert a.effective_key() != c.effective_key()
    assert len({normalized_request_bytes(q) for q in variants}) == 3
    assert len({r.analysis_id for r,_ in records}) == 1
    assert [r.discovered_entities for r,_ in records] == [("b","d"),("b","d"),()]
    record_testsuite_property("f2h2_selector_classes", json.dumps({
        "same_legacy_id": records[0][0].analysis_id,
        "distinct_normalized_requests": 3, "distinct_effective_operations": 2,
        "selectors":[a.selector,b.selector,c.selector]},sort_keys=True))


def test_ordered_relations_not_semantic_set_identity(record_testsuite_property):
    q1 = measured.public("ordered","dependency",{"relation_types":["CALLS","IMPORTS"]})
    q2 = measured.public("ordered","dependency",{"relation_types":["IMPORTS","CALLS"]})
    a,aa = observe(q1)
    b,bb = observe(q2)
    assert aa[0].ordered_relations == ("CALLS","IMPORTS")
    assert bb[0].ordered_relations == ("IMPORTS","CALLS")
    assert aa[0] != bb[0] and aa[0].effective_key() == bb[0].effective_key()
    assert a.discovered_entities == b.discovered_entities == ("b","d")
    assert a.observations == b.observations and a.evidence == b.evidence
    assert a.analysis_id != b.analysis_id
    record_testsuite_property("f2h2_relation_order",json.dumps({
        "same_operation_key":True,"different_legacy_ids":[a.analysis_id,b.analysis_id]},sort_keys=True))


def test_explicit_depth_zero_and_unbounded_not_default():
    qs = [measured.public("depth","path",{"target_entity":"c",**c})
          for c in ({},{"max_depth":0},{"max_depth":"unbounded"})]
    observed = [observe(q) for q in qs]
    assert [ops[0].depth for _,ops in observed] == [10,0,None]
    assert [r.status.value for r,_ in observed] == ["completed","no_match","completed"]
    assert len({ops[0].effective_key() for _,ops in observed}) == 3


def test_public_normalization_snapshot_does_not_inherit_nested_alias():
    relations = ["IMPORTS"]
    q = old.QUERIES.GraphQuery(" original ","dependency",[" a ",""],
                               {"relation_types":relations})
    captured = normalized_request_bytes(q)
    assert json.loads(captured) == {"query_id":"original","query_type":"dependency",
                                    "source_entities":["a"],"constraints":{"relation_types":["IMPORTS"]}}
    a,aa = observe(q)
    relations.clear()
    b,bb = observe(q)
    assert json.loads(captured)["constraints"]["relation_types"] == ["IMPORTS"]
    assert captured != normalized_request_bytes(q)
    assert aa[0].ordered_relations == ("IMPORTS",) and bb[0].ordered_relations == ()
    assert a.discovered_entities == ("b",) and b.discovered_entities == ()
    assert a.query_id == b.query_id == "original"


@pytest.mark.parametrize("index,value,reason", [
    (1,"sideways","direction"),(2,("R","R"),"relations"),
    (3,True,"depth"),(4,0,"visited"),(5,True,"steps"),
], ids=["direction","duplicate-relation","bool-depth","zero-visited","bool-steps"])
def test_typed_effective_argument_refusal(index,value,reason):
    args = measured.call()
    assert WalkArguments.from_observation(args).selector == "ALL"
    args[index] = value
    with pytest.raises(ValueError,match="^"+reason+"$"):
        WalkArguments.from_observation(args)


def test_dynamic_impact_sequence_has_consumer_phase_not_flat_intent(record_testsuite_property):
    graph = measured.graph("amcd", (("a","m","DEFINES"),("c","m","IMPORTS"),("d","a","CALLS")))
    q = measured.public("actual-impact","impact",{"max_depth":"2","max_visited_nodes":12,
                                                 "max_traversal_steps":12},("a",))
    r,ops = observe(q,graph)
    assert ops == [WalkArguments("a","both","SET",measured.OWN,1,3,3),
                   WalkArguments("a","incoming","SET",measured.IMPACT,2,11,11),
                   WalkArguments("m","incoming","SET",measured.IMPACT,2,10,10)]
    assert r.query_id == "actual-impact" and r.parameters["max_depth"] == "2"
    assert r.metadata["ownership_seed_count"] == 2
    assert r.metadata["cycle_analysis_status"] == "complete"
    # Audit owns these phase labels. GE sees ordered individual operations,
    # not a mandate to resolve ownership, distribute change sets or scan SCCs.
    record_testsuite_property("f2h2_impact_sequence",json.dumps({
        "request":q.to_dict(),"operations":[o.__dict__ for o in ops],
        "consumer_phases":["ownership","reverse","reverse"],"canonical_cycle_scan":True},sort_keys=True))


def test_attempt_with_invalid_arguments_is_not_admitted_operation(record_testsuite_property):
    q = measured.public("failed-attempt","dependency",{"max_traversal_steps":True})
    service = measured.service_module.SemanticGraphAnalysisService(
        measured.graph(),traversal_backend="networkx",verify_backend_parity=True)
    with measured.observe(service) as (trace,walks,snapshots):
        with pytest.raises(old.TRAVERSAL.GraphTraversalError,match="max_steps must be a positive integer"):
            service.analyze(q)
    assert len(walks) == 1 and len(service.memory) == 0 and len(snapshots) == 1
    assert "publish" not in trace
    with pytest.raises(ValueError,match="^steps$"):
        WalkArguments.from_observation(walks[0]["bound"])
    after = service.engine.traversal_engine.native_execution_counter_snapshot()
    before = snapshots[0]
    assert after["queries_attempted"]-before["queries_attempted"] == 1
    assert after["queries_failed"]-before["queries_failed"] == 1
    assert after["queries_succeeded"]-before["queries_succeeded"] == 0
    record_testsuite_property("f2h2_failed_attempt",json.dumps({
        "attempt":walks[0],"admitted_example":False,"publication":False,
        "test_observed_counter_delta":{k:after[k]-before[k] for k in before}},sort_keys=True))


def test_caller_id_and_context_are_not_neutral_walk_arguments():
    q1 = measured.public("caller-one","structural",{})
    q2 = measured.public("caller-two","structural",{})
    context = old.CONTEXT.SemanticContext(relationship_vocabulary_version="fixture-vocabulary/v2")
    a,aa = observe(q1)
    b,bb = observe(q2,semantic_context=context)
    assert aa == bb and aa[0].effective_key() == bb[0].effective_key()
    assert normalized_request_bytes(q1) != normalized_request_bytes(q2)
    assert a.query_id != b.query_id and a.analysis_id != b.analysis_id
    assert a.semantic_context.fingerprint != b.semantic_context.fingerprint
    assert b.semantic_context is context
