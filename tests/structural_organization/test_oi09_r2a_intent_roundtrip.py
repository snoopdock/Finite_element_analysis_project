"""OI-09 R2a: detached bounded intent codec experiment, NOT a production reader.

Independent restricted request normalization versus actual walk arguments.
Reuse F2h.1 observer and F2h.2 typed effective-walk boundary. No new graph engine.
"""
from copy import deepcopy
import hashlib
import json
from unittest.mock import patch

import pytest

import test_f2h1_public_operation_boundary as measured
from test_f2h2_operation_contract import WalkArguments

SCHEMA = "ae46/experimental-analysis-intent/v2"
LIMIT = 65536
KINDS = ("structural", "dependency", "path")
DEFAULTS = {"structural": 1, "dependency": 1, "path": 10}
DEP = ("IMPORTS", "DEPENDS_ON")
Q = measured.old.QUERIES.GraphQuery
Service = measured.service_module.SemanticGraphAnalysisService


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def text_id(value):
    return type(value) is str and bool(value) and value.strip() == value


def effective(request):
    """Restricted candidate normalization, not production admission policy."""
    require(type(request) is dict and set(request) ==
            {"query_id", "query_type", "source_entities", "constraints"}, "request_shape")
    kind = request["query_type"]
    require(type(kind) is str and kind in KINDS, "unsupported_operation")
    require(text_id(request["query_id"]), "query_id")
    sources = request["source_entities"]
    require(type(sources) is list and len(sources) == 1 and text_id(sources[0]), "sources")
    c = request["constraints"]
    keys = {"relation_types", "direction"}
    if kind != "structural":
        keys |= {"max_depth", "max_visited_nodes", "max_traversal_steps"}
    if kind == "path":
        keys.add("target_entity")
    require(type(c) is dict and set(c) <= keys, "constraint_scope")
    target = c.get("target_entity")
    require(kind != "path" or text_id(target), "target")
    direction = c.get("direction")
    direction = "outgoing" if direction is None else direction
    require(type(direction) is str and direction in ("outgoing", "incoming", "both"), "direction")
    relations = c.get("relation_types")
    if relations is None:
        relations = list(DEP) if kind == "dependency" else None
    else:
        if type(relations) is str:
            relations = [relations]
        require(type(relations) is list and all(type(r) is str for r in relations), "relation_domain")
        relations = list(dict.fromkeys(r.strip() for r in relations if r.strip()))
    selector = "ALL" if relations is None else "ONLY" if relations else "NONE"
    depth = c.get("max_depth")
    if depth is None:
        depth = DEFAULTS[kind]
    require((type(depth) is int and depth >= 0) or depth == "unbounded", "depth")
    if depth == "unbounded":
        depth = None
    caps = []
    for key in ("max_visited_nodes", "max_traversal_steps"):
        value = c.get(key)
        require(value is None or (type(value) is int and value >= 1), key)
        caps.append(value)
    return {"operation": kind, "source_entities": list(sources), "target": target,
            "direction": direction, "selector": selector, "ordered_relations": relations or [],
            "depth": {"kind": "UNBOUNDED"} if depth is None else {"kind": "FINITE", "value": depth},
            "visited": caps[0], "steps": caps[1], "normalization": "restricted-legacy-effective/v1"}


def seal(request):
    plan = effective(request)
    raw = wire({"schema": SCHEMA, "request": request, "effective": plan})
    require(len(raw) <= LIMIT, "size_limit")
    return raw


def decode(raw, expected_sha):
    require(type(raw) is bytes and len(raw) <= LIMIT, "size_limit")
    require(digest(raw) == expected_sha, "digest")
    value = json.loads(raw)
    require(type(value) is dict and set(value) == {"schema", "request", "effective"}, "envelope_shape")
    require(value["schema"] == SCHEMA, "schema")
    require(wire(value) == raw, "noncanonical")
    plan = effective(value["request"])
    require(wire(plan) == wire(value["effective"]), "effective_mismatch")
    c = {"direction": plan["direction"],
         "relation_types": None if plan["selector"] == "ALL" else list(plan["ordered_relations"])}
    if plan["operation"] != "structural":
        c["max_depth"] = ("unbounded" if plan["depth"]["kind"] == "UNBOUNDED"
                          else plan["depth"]["value"])
        for src, dst in (("visited", "max_visited_nodes"), ("steps", "max_traversal_steps")):
            if plan[src] is not None:
                c[dst] = plan[src]
    if plan["operation"] == "path":
        c["target_entity"] = plan["target"]
    query = Q(value["request"]["query_id"], plan["operation"], plan["source_entities"], c)
    require(effective(query.to_dict()) == plan, "roundtrip_mismatch")
    return query, plan


def observed(plan, op):
    """Map existing independently observed typed walk, not result parameters."""
    return (op.source, op.direction,
            "ALL" if op.selector == "ALL" else "ONLY" if op.ordered_relations else "NONE",
            list(op.ordered_relations), op.depth, op.visited, op.steps) == (
            plan["source_entities"][0], plan["direction"], plan["selector"], plan["ordered_relations"],
            plan["depth"].get("value"), plan["visited"], plan["steps"])


def run(graph, query, plan, **options):
    service = Service(graph, **options)
    with measured.observe(service) as (trace, walks, snapshots):
        result = service.analyze(query)
    assert trace == measured.expected_trace(query.query_type.value, 1)
    assert len(walks) == 1
    assert observed(plan, WalkArguments.from_observation(walks[0]["bound"]))
    assert ((detached := service.memory.get(result.analysis_id)) is not result and detached == result)
    assert len(service.memory) == 1
    if plan["operation"] == "path":
        assert result.parameters["target_entity"] == plan["target"]
    return result, walks[0]["bound"]


def intent_id(plan):
    return digest(wire({"schema": SCHEMA, "effective": plan}))


def instance_id(plan, result):
    return digest(wire({"schema": "ae46/experimental-semantic-instance/v1",
                        "intent_sha256": intent_id(plan), "graph": result.graph_fingerprint,
                        "context": result.semantic_context.to_dict()}))


def report(record, label, value):
    record("oi09_r2a_" + label, wire(value).decode("ascii"))


# Independent literal fixture: a->b IMPORTS, a->d CALLS, b->c DEPENDS_ON.
# Expected selector, depth, discovered nodes and status are not generated by codec.
CASES = [
    ("struct-missing", "structural", {}, "ALL", 1, ("b", "d"), "completed"),
    ("struct-null", "structural", {"relation_types": None}, "ALL", 1, ("b", "d"), "completed"),
    ("struct-empty", "structural", {"relation_types": []}, "NONE", 1, (), "no_match"),
    ("struct-only", "structural", {"relation_types": " IMPORTS "}, "ONLY", 1, ("b",), "completed"),
    ("struct-incoming", "structural", {"direction": "incoming"}, "ALL", 1, (), "no_match"),
    ("dep-missing", "dependency", {}, "ONLY", 1, ("b",), "completed"),
    ("dep-null", "dependency", {"relation_types": None, "max_depth": None}, "ONLY", 1, ("b",), "completed"),
    ("dep-empty", "dependency", {"relation_types": []}, "NONE", 1, (), "no_match"),
    ("dep-only", "dependency", {"relation_types": [" CALLS ", "CALLS", " "]}, "ONLY", 1, ("d",), "completed"),
    ("dep-zero", "dependency", {"max_depth": 0}, "ONLY", 0, (), "no_match"),
    ("dep-two", "dependency", {"max_depth": 2}, "ONLY", 2, ("b", "c"), "completed"),
    ("dep-unbounded", "dependency", {"max_depth": "unbounded"}, "ONLY", None, ("b", "c"), "completed"),
    ("path-missing", "path", {"target_entity": "c"}, "ALL", 10, ("c",), "completed"),
    ("path-null", "path", {"target_entity": "c", "relation_types": None}, "ALL", 10, ("c",), "completed"),
    ("path-empty", "path", {"target_entity": "c", "relation_types": []}, "NONE", 10, (), "no_match"),
    ("path-only", "path", {"target_entity": "c", "relation_types": ["IMPORTS"]}, "ONLY", 10, (), "no_match"),
    ("path-zero", "path", {"target_entity": "c", "max_depth": 0}, "ALL", 0, (), "no_match"),
    ("path-one", "path", {"target_entity": "c", "max_depth": 1}, "ALL", 1, (), "no_match"),
    ("path-two", "path", {"target_entity": "c", "max_depth": 2}, "ALL", 2, ("c",), "completed"),
    ("path-unbounded", "path", {"target_entity": "c", "max_depth": "unbounded"}, "ALL", None, ("c",), "completed"),
    ("path-step-cap", "path", {"target_entity": "c", "max_traversal_steps": 1}, "ALL", 10, (), "incomplete"),
]


@pytest.mark.parametrize("name,kind,c,selector,depth,hits,status", CASES, ids=[r[0] for r in CASES])
def test_literal_roundtrip(name, kind, c, selector, depth, hits, status, record_testsuite_property):
    graph = measured.graph()
    original = Q(name, kind, ["a"], c)
    raw = seal(original.to_dict())
    reconstructed, plan = decode(raw, digest(raw))
    assert plan["selector"] == selector and plan["depth"].get("value") == depth
    assert plan["depth"]["kind"] == ("UNBOUNDED" if depth is None else "FINITE")
    a, first = run(graph, original, plan)
    b, second = run(graph, reconstructed, plan)
    assert a.discovered_entities == b.discovered_entities == hits
    assert a.status.value == b.status.value == status
    assert first == second and a.to_dict() == b.to_dict()
    assert seal(original.to_dict()) == raw
    report(record_testsuite_property, name, {"request_sha256": digest(raw), "effective": plan,
           "intent_sha256": intent_id(plan), "walk": first, "status": status, "hits": hits})


@pytest.mark.parametrize("kind,length", [("dependency", 2), ("path", 11)])
def test_unbounded_distinguishing_chain(kind, length, record_testsuite_property):
    nodes = tuple("n%02d" % i for i in range(length + 1))
    graph = measured.graph(nodes, [(nodes[i], nodes[i+1], "DEPENDS_ON") for i in range(length)])
    c = {"max_depth": "unbounded", "relation_types": ["DEPENDS_ON"]}
    if kind == "path":
        c["target_entity"] = nodes[-1]
    q = Q("chain", kind, [nodes[0]], c)
    raw = seal(q.to_dict())
    rebuilt, plan = decode(raw, digest(raw))
    a, _ = run(graph, rebuilt, plan)
    assert a.discovered_entities == (nodes[1:] if kind == "dependency" else (nodes[-1],))
    default = Q("chain", kind, [nodes[0]], {k:v for k,v in c.items() if k != "max_depth"})
    b, _ = run(graph, default, effective(default.to_dict()))
    assert b.discovered_entities == ((nodes[1],) if kind == "dependency" else ())
    assert intent_id(plan) != intent_id(effective(default.to_dict()))
    report(record_testsuite_property, "chain_" + kind, {"unbounded": a.discovered_entities,
           "finite_default": b.discovered_entities, "length": length})


@pytest.mark.parametrize("kind", ["structural", "path"])
def test_noninjective_v1_but_distinct_candidate(kind, record_testsuite_property):
    before = measured.graph("ab", [])
    after = measured.graph("ab", [("a", "b", "CALLS")])
    c = {"target_entity": "b"} if kind == "path" else {}
    q1 = Q("ambiguous", kind, ["a"], c)
    q2 = Q("ambiguous", kind, ["a"], {**c, "relation_types": []})
    p1, p2 = (effective(q.to_dict()) for q in (q1,q2))
    a, _ = run(before, q1, p1)
    b, _ = run(before, q2, p2)
    assert wire(a.to_dict()) == wire(b.to_dict())
    assert intent_id(p1) != intent_id(p2)
    assert instance_id(p1, a) != instance_id(p2, b)
    successors = []
    for q in (q1,q2):
        raw = seal(q.to_dict())
        restored, plan = decode(raw, digest(raw))
        result, _ = run(after, restored, plan)
        successors.append(result)
    assert successors[0].discovered_entities == ("b",)
    assert successors[1].discovered_entities == ()
    report(record_testsuite_property, "ambiguous_" + kind,
           {"legacy_equal": True, "candidate_distinct": True, "historical_migration": "not_attempted",
            "successor_hits": [s.discovered_entities for s in successors]})


def test_request_presence_and_default_effective_equivalence(record_testsuite_property):
    variants = [{}, {"relation_types": None}, {"relation_types": list(DEP), "max_depth": 1}]
    raws = [seal(Q("same", "dependency", ["a"], c).to_dict()) for c in variants]
    plans = [decode(raw, digest(raw))[1] for raw in raws]
    assert len(set(raws)) == 3 and len({intent_id(p) for p in plans}) == 1
    report(record_testsuite_property, "request_presence", {"request_count": 3, "intent_count": 1})


def test_source_and_context_instance_binding(record_testsuite_property):
    from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
    graph = measured.graph()
    a, b = [Q("same", "structural", [s], {}) for s in ("a", "b")]
    p, q = [effective(v.to_dict()) for v in (a, b)]
    first, _ = run(graph, a, p)
    second, _ = run(graph, b, q)
    changed, _ = run(graph, a, p, semantic_context=SemanticContext(relationship_vocabulary_version="fixture/v2"))
    assert first.analysis_id == second.analysis_id
    assert instance_id(p, first) != instance_id(q, second)
    assert instance_id(p, first) != instance_id(p, changed)
    report(record_testsuite_property, "instance_binding", {"legacy_equal": True,
           "different_source": True, "different_context": True})


def test_immutable_request_capture(record_testsuite_property):
    relations = ["IMPORTS"]
    q = Q("mutation", "structural", ["a"], {"relation_types": relations})
    raw = seal(q.to_dict())
    relations.clear()
    restored, plan = decode(raw, digest(raw))
    a, _ = run(measured.graph(), restored, plan)
    assert a.discovered_entities == ("b",)
    assert raw != seal(q.to_dict())
    restored.constraints["relation_types"].clear()
    again, plan2 = decode(raw, digest(raw))
    assert plan2 == plan and again.constraints["relation_types"] == ["IMPORTS"]
    report(record_testsuite_property, "immutable_capture", {"captured_sha256": digest(raw), "restored_hits": a.discovered_entities})


BAD = [
    ("unsupported", "impact", {}, "unsupported_operation"),
    ("unknown", "structural", {"max_depth": 2}, "constraint_scope"),
    ("direction", "structural", {"direction": "sideways"}, "direction"),
    ("relation", "structural", {"relation_types": [1]}, "relation_domain"),
    ("depth-bool", "dependency", {"max_depth": True}, "depth"),
    ("depth-negative", "dependency", {"max_depth": -1}, "depth"),
    ("visit-zero", "dependency", {"max_visited_nodes": 0}, "max_visited_nodes"),
    ("steps-bool", "path", {"target_entity": "b", "max_traversal_steps": True}, "max_traversal_steps"),
    ("target-missing", "path", {}, "target"),
]


@pytest.mark.parametrize("name,kind,c,reason", BAD, ids=[r[0] for r in BAD])
def test_restricted_domain_refusal(name, kind, c, reason, record_testsuite_property):
    q = Q("bad", kind, ["a"], c)
    with patch.object(Service, "analyze", side_effect=AssertionError("unexpected analysis")) as spy:
        with pytest.raises(ValueError, match="^" + reason + "$"):
            seal(q.to_dict())
        assert spy.call_count == 0
    report(record_testsuite_property, "refusal_" + name, {"reason": reason, "analysis_calls": 0})


@pytest.mark.parametrize("mutation,reason", [
    ("digest", "digest"), ("schema", "schema"), ("selector", "effective_mismatch"),
    ("source", "effective_mismatch"), ("noncanonical", "noncanonical"), ("oversize", "size_limit"),
])
def test_wire_rejection(mutation, reason, record_testsuite_property):
    raw = seal(Q("wire", "path", ["a"], {"target_entity": "b"}).to_dict())
    value = json.loads(raw)
    expected = digest(raw)
    if mutation == "digest":
        raw += b" "
    elif mutation == "schema":
        value["schema"] = "unknown"
        raw = wire(value)
    elif mutation == "selector":
        value["effective"]["selector"] = "NONE"
        raw = wire(value)
    elif mutation == "source":
        value["effective"]["source_entities"] = ["b"]
        raw = wire(value)
    elif mutation == "noncanonical":
        raw += b" "
    else:
        raw = b" " * (LIMIT + 1)
    if mutation != "digest":
        expected = digest(raw)
    with patch.object(Service, "analyze", side_effect=AssertionError("unexpected analysis")) as spy:
        with pytest.raises(ValueError, match="^" + reason + "$"):
            decode(raw, expected)
        assert spy.call_count == 0
    report(record_testsuite_property, "wire_" + mutation, {"reason": reason, "analysis_calls": 0})
