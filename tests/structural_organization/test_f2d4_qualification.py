"""Independent finite expectations for the F2d.3 design and the actual reference route."""

import json
import sqlite3

import pytest

from graph_engine.model.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from audit_engine.semantic_audit.graph.queries import GraphQuery
from audit_engine.semantic_audit.graph import SemanticGraphAnalysisService

from f2d4_experiment import DEFAULTS, canonical, decode, digest, execute, load_plan, read_plan, resolve


def query(op="neighborhood", **options):
    return dict(query_id="q", operation=op, sources=["a"], **options)


def graph(edges=(), ids=("a", "b", "c", "d")):
    g = SemanticGraph()
    for node in ids:
        g.add_node(SemanticNode(node, "Proposition"))
    for source, target, label in edges:
        g.add_edge(SemanticEdge(source, target, label))
    return g


def observer(g, monkeypatch):
    walker = GraphTraversalEngine(g)
    real = walker.walk
    calls = []

    def spy(start, **options):
        calls.append((start, options))
        return real(start, **options)

    monkeypatch.setattr(walker, "walk", spy)
    return walker, calls


def test_indistinguishable_legacy_records_and_successor(monkeypatch):
    before, after = graph(), graph([("a", "b", "R")])
    v1 = [GraphQuery("q", "structural", ["a"], opts) for opts in ({}, {"relation_types": []})]
    old = [SemanticGraphAnalysisService(before).analyze(q).to_dict() for q in v1]
    assert old[0] == old[1]
    assert [SemanticGraphAnalysisService(after).analyze(q).discovered_entities for q in v1] == [("b",), ()]
    qs = [query(), query(relations="all"), query(relations={"only": []})]
    plans = [resolve(q)[0] for q in qs]
    assert len({digest("request", q) for q in qs}) == 3
    assert [digest("plan", p) for p in plans] == [
        "8ff51695e696aa71d670a9de1ecf61b8116668ca03aacf5cb1cb38f9d8027031",
        "8ff51695e696aa71d670a9de1ecf61b8116668ca03aacf5cb1cb38f9d8027031",
        "d0889a57b80730031aa10f13b4c4cf1f75a24c31b2e61d7e296a39df7121caa7",
    ]
    for g, hits in ((before, [(), (), ()]), (after, [("b",), ("b",), ()])):
        walker, calls = observer(g, monkeypatch)
        assert [execute(walker, p).visited_nodes for p in plans] == hits
        assert [args["relation_types"] for _, args in calls] == [None, None, []]
        assert all(args["max_visited_nodes"] == 8 and args["max_steps"] == 12 for _, args in calls)


@pytest.mark.parametrize("opts,depth,hits", [
    ({}, 1, ("b",)), ({"depth": 0}, 0, ()), ({"depth": 2}, 2, ("b", "c")),
    ({"depth": "unbounded"}, None, ("b", "c", "d")),
])
def test_depth_against_chain(opts, depth, hits, monkeypatch):
    walker, calls = observer(graph([("a","b","R"), ("b","c","R"), ("c","d","R")]), monkeypatch)
    plan, _ = resolve(query("reachability", **opts))
    result = execute(walker, plan)
    assert result.visited_nodes == hits and not result.truncated
    assert calls == [("a", dict(direction="outgoing", relation_types=None,
                                max_depth=depth, max_visited_nodes=8, max_steps=12))]


@pytest.mark.parametrize("opts", [
    {"depth": None}, {"depth": True}, {"depth": "1"}, {"depth": 2},
    {"steps": 0}, {"visited": 9}, {"steps": "unbounded"}, {"visited": False},
    {"relations": None}, {"direction": ""}, {"unknown": 1}, {"target": "b"},
])
def test_invalid_or_inadmissible_request(opts):
    with pytest.raises(ValueError):
        resolve(query(**opts))


@pytest.mark.parametrize("raw", [
    b'{"a":1,"a":2}', b'{"a":{"b":1,"b":2}}', b'-0', b'1.0', b'1e0',
    b'9007199254740992', b'NaN', b'"\\ud800"', bytes([0xff]),
])
def test_invalid_wire_tokens(raw):
    with pytest.raises(ValueError):
        decode(raw)


def test_native_mapping_and_wire_are_different_evidence():
    assert resolve(query(depth=1))[0]["depth"] == 1
    assert json.loads('{"depth":2,"depth":1}') == {"depth": 1}
    with pytest.raises(ValueError, match="duplicate"):
        decode(b'{"depth":2,"depth":1}')
    assert canonical({"\ue000":1, "\U00010000":2}) == '{"𐀀":2,"":1}'.encode()
    assert resolve(query(relations={"only":["𐀀",""]}))[0]["relations"] == {"only":["","𐀀"]}


def test_profiles_and_immutable_capture():
    science = dict(DEFAULTS, relations={"only":["SUPPORTED_BY"]})
    software = dict(DEFAULTS, relations={"only":["IMPORTS"]})
    assert resolve(query(), science)[0] != resolve(query(), software)[0]
    q = query(relations={"only":["R","A","R"]})
    captured = canonical(q)
    plan, origins = resolve(q, science)
    assert resolve(q, software)[0] == plan
    assert (origins["relations"], origins["depth"], origins["steps"]) == ("caller","operation","profile")
    q["relations"]["only"][:] = ["A","R"]
    assert captured != canonical(q) and resolve(q)[0] == plan
    q["sources"][0] = "d"
    assert resolve(q)[0] != plan and plan["sources"] == ["a"]


def test_capability_refusal_and_exact_operands(monkeypatch):
    walker, calls = observer(graph([(" a ","b","R")], ids=(" a ","b")), monkeypatch)
    q = query()
    with pytest.raises(ValueError, match="absent operand"):
        execute(walker, resolve(q)[0])
    q["sources"] = [" a "]
    q["relations"] = {"only":[" R "]}
    with pytest.raises(ValueError, match="exact label"):
        execute(walker, resolve(q)[0])
    assert not calls
    del q["relations"]
    assert execute(walker, resolve(q)[0]).visited_nodes == ("b",)
    assert calls[0][0] == " a "


@pytest.mark.parametrize("target,found", [("b", True), ("c", False)])
def test_witness_and_exhaustion_are_independent(target, found):
    p, _ = resolve(query("path", target=target, steps=1))
    r = execute(GraphTraversalEngine(graph([("a","b","R"), ("a","c","R")])), p)
    assert (target in r.visited_nodes) is found
    assert r.truncated and r.stop_reason == "max_traversal_steps" and r.examined_edges == 1


def test_legacy_structural_limit_is_not_enforceable_via_analyzer():
    g = graph([("a","b","R"), ("a","c","R")])
    actual = SemanticGraphAnalysisService(g).analyze(
        GraphQuery("q", "structural", ["a"], {"max_visited_nodes": 1}))
    assert actual.discovered_entities == ("b","c")
    plan, _ = resolve(query(visited=1))
    result = execute(GraphTraversalEngine(g), plan)
    assert result.truncated and result.visited_nodes == () and result.stop_reason == "max_visited_nodes"


def test_verified_plan_requires_available_matching_record():
    p, _ = resolve(query())
    raw = canonical({"domain":"f2d3/plan/v1","value":p})
    key = digest("plan", p)
    assert read_plan(raw, key) == p
    with pytest.raises(ValueError, match="unsupported version"):
        read_plan(raw.replace(b"plan/v1", b"plan/v9"), key)
    with pytest.raises(ValueError, match="digest mismatch"):
        read_plan(raw.replace(b'"a"', b'"b"'), key)
    invalid = dict(p, steps=0)
    with pytest.raises(ValueError, match="budget policy"):
        read_plan(canonical({"domain":"f2d3/plan/v1","value":invalid}), digest("plan", invalid))
    with pytest.raises(ValueError, match="unavailable evidence"):
        load_plan({}, key)
    assert load_plan({key: raw}, key) == p


def test_atomic_publication_fixture_and_conflict(tmp_path):
    """Check one storage strategy under rollback, retry and occurrence conflict."""
    with sqlite3.connect(tmp_path / "records.db") as db:
        db.execute("CREATE TABLE payload (digest TEXT PRIMARY KEY, body BLOB)")
        db.execute("CREATE TABLE occurrence (id TEXT PRIMARY KEY, digest TEXT)")
        p, _ = resolve(query())
        raw = canonical({"domain":"f2d3/plan/v1","value":p})
        key = digest("plan", p)

        def publish(body, expected, interrupt=False):
            read_plan(body, expected)
            with db:
                db.execute("INSERT OR IGNORE INTO payload VALUES (?,?)", (expected, body))
                if interrupt:
                    raise RuntimeError("interrupted")
                prior = db.execute("SELECT digest FROM occurrence WHERE id='run'").fetchone()
                if prior and prior != (expected,):
                    raise ValueError("occurrence conflict")
                db.execute("INSERT OR IGNORE INTO occurrence VALUES ('run',?)", (expected,))

        with pytest.raises(RuntimeError):
            publish(raw, key, interrupt=True)
        assert db.execute("SELECT COUNT(*) FROM payload").fetchone() == (0,)
        publish(raw, key)
        publish(raw, key)
        altered = dict(p, sources=["b"])
        with pytest.raises(ValueError, match="occurrence conflict"):
            publish(canonical({"domain":"f2d3/plan/v1","value":altered}), digest("plan", altered))
        assert list(db.execute("SELECT * FROM payload")) == [(key, raw)]
        assert list(db.execute("SELECT * FROM occurrence")) == [("run", key)]


@pytest.mark.parametrize("defect", ["none", "limit", "source", "snapshot", "direction"])
def test_check_observed_execution_before_publication(monkeypatch, defect):
    from dataclasses import replace
    from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
    from graph_engine.contracts.traversal import TraversalDirection
    from f2d4_experiment import verify_observation

    g = graph([("a","b","R")])
    snapshot = graph_fingerprint(g)
    walker, calls = observer(g, monkeypatch)
    plan, _ = resolve(query())
    result = execute(walker, plan)
    start, call = calls[0]
    if defect == "limit":
        call = dict(call, max_steps=None)
    if defect == "source":
        result = replace(result, start_node="b")
    if defect == "snapshot":
        result = replace(result, graph_fingerprint="other")
    if defect == "direction":
        result = replace(result, direction=TraversalDirection.INCOMING)
    published = []

    def publish():
        verify_observation(plan, (start, call), result, snapshot)
        published.append(result.visited_nodes)

    if defect == "none":
        publish()
        assert published == [("b",)]
    else:
        with pytest.raises(ValueError, match="discrepancy|binding"):
            publish()
        assert not published


@pytest.mark.parametrize("dimension,changes", [
    ("query_id", "REP"), ("sources", "RLEP"), ("target","RLEP"),
    ("snapshot","EP"), ("context","EP"), ("backend","EP"), ("occurrence","EP"),
    ("witness","P"),
])
def test_digest_discrimination(dimension, changes):
    """Synthetic identity sensitivity, independent of production identity fields."""
    def ids(q, facts, witness):
        plan, _ = resolve(q)
        req, instruction = digest("request", q), digest("plan", plan)
        occurrence = digest("execution", dict(request=req, plan=instruction, **facts))
        pub = digest("publication", dict(execution=occurrence, witness=witness))
        return {"R":req, "L":instruction, "E":occurrence, "P":pub}

    q = query("path", target="c")
    facts = dict(snapshot="s1", context="c1", backend="reference", occurrence="r1")
    before = ids(q, facts, "edge1")
    if dimension in q:
        q[dimension] = ["b"] if dimension == "sources" else "new"
    if dimension in facts:
        facts[dimension] = "new"
    after = ids(q, facts, "edge2" if dimension == "witness" else "edge1")
    assert {k for k in before if before[k] != after[k]} == set(changes)


@pytest.mark.parametrize("raw", [b'"\\ufffe"', b'{"\\ufdd0":1}', b'"\\udbff\\udfff"'])
def test_noncharacters_in_values_and_keys(raw):
    with pytest.raises(ValueError, match="noncharacter"):
        decode(raw)


def test_profile_defaults_reach_the_walk(monkeypatch):
    walker, calls = observer(graph([("a","b","SUPPORTED_BY"), ("a","c","IMPORTS")]), monkeypatch)
    for label, expected in (("SUPPORTED_BY", ("b",)), ("IMPORTS", ("c",))):
        defaults = dict(DEFAULTS, relations={"only":[label]})
        assert execute(walker, resolve(query(), defaults)[0]).visited_nodes == expected
        explicit = query(relations={"only":["SUPPORTED_BY"]})
        assert execute(walker, resolve(explicit, defaults)[0]).visited_nodes == ("b",)
    assert [opts["relation_types"] for _, opts in calls] == [
        ["SUPPORTED_BY"], ["SUPPORTED_BY"], ["IMPORTS"], ["SUPPORTED_BY"]]


def test_significant_label_loss_has_a_discriminating_graph(monkeypatch):
    walker, calls = observer(graph([("a","b"," R "), ("a","c","R")]), monkeypatch)
    assert walker.walk("a", relation_types=[" R "]).visited_nodes == ("c",)
    assert len(calls) == 1
    with pytest.raises(ValueError, match="unsupported exact label"):
        execute(walker, resolve(query(relations={"only":[" R "]}))[0])
    assert len(calls) == 1


@pytest.mark.parametrize("overrides", [
    {"sources":[]}, {"sources":["a","a"]}, {"sources":["a","b"]}, {"sources":"a"},
    {"sources":[" "]}, {"operation":"path"}, {"operation":"path","target":None},
    {"operation":"impact"},
])
def test_operand_and_operation_admission(overrides):
    with pytest.raises(ValueError):
        resolve(dict(query(), **overrides))
