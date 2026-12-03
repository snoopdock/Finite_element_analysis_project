"""Independent finite oracles and adversarial qualification of detached witness."""
import ast
from copy import deepcopy
import hashlib
import itertools
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

import f2f3_experiment as w
import f2f3_legacy_probe as old


def execute(graph, plan, run="run-1"):
    s = w.capture(graph, w.default_context())
    p = w.seal_plan(s, plan)
    raw, claim = w.walk(s, p, run)
    return s, p, raw, claim, w.verify(s, p, run, raw, claim)


def independent_oracle(graph, p):
    """Layer scan, no adjacency index or candidate execution/identity helpers."""
    source = p["source"]
    reached = {source: ()}
    pending = [source]
    events = []
    level = 0
    stop = "EXHAUSTED"
    while pending and stop == "EXHAUSTED":
        if type(p["depth"]) is int and level >= p["depth"]:
            break
        next_layer = []
        for current in pending:
            eligible = []
            for i, e in enumerate(graph["edges"]):
                if p["relations"]["tag"] == "SET" and e["relation"] not in p["relations"]["values"]:
                    continue
                a, b = e["source"], e["target"]
                # Direct predicate on each physical occurrence; loop included once.
                if a == current and p["direction"] != "incoming":
                    destination = b
                elif b == current and p["direction"] != "outgoing":
                    destination = a
                else:
                    continue
                eligible.append(((destination, e["relation"], a, b, i), i, destination))
            for _, index, destination in sorted(eligible):
                if type(p["steps"]) is int and len(events) == p["steps"]:
                    stop = "STEP_LIMIT"
                    break
                if destination in reached:
                    disposition = "ALREADY_VISITED"
                elif type(p["visited"]) is int and len(reached) == p["visited"]:
                    disposition = "VISITED_LIMIT_REFUSAL"
                else:
                    disposition = "DISCOVERED"
                    reached[destination] = reached[current] + (len(events),)
                    next_layer.append(destination)
                events.append((index, current, destination, level + 1, disposition))
                if disposition == "VISITED_LIMIT_REFUSAL":
                    stop = "VISITED_LIMIT"
                    break
            if stop != "EXHAUSTED":
                break
        pending = next_layer
        level += 1
    hits = sorted(((n, len(path), path) for n, path in reached.items() if n != source),
                  key=lambda h: (h[1], h[0]))
    target = p["target"]
    outcome = ("NOT_REQUESTED" if target is None else "FOUND" if target in reached
               else "NOT_FOUND" if stop == "EXHAUSTED" else "UNKNOWN")
    return events, hits, stop, outcome, len(reached)


@pytest.mark.parametrize("direction,relations,depth,budget", list(itertools.product(
    ("outgoing", "incoming", "both"), (None, ["R"], []), (0, 1, w.UNBOUNDED),
    ((w.UNBOUNDED, w.UNBOUNDED), (1, w.UNBOUNDED), (w.UNBOUNDED, 2)))))
def test_finite_layer_oracle(direction, relations, depth, budget):
    g = old.fixture()
    p = old.plan(target="d", direction=direction, relations=relations, depth=depth,
                 visited=budget[0], steps=budget[1])
    _, _, _, _, result = execute(g, p)
    events, hits, stop, outcome, count = independent_oracle(g, p)
    assert [(e["occurrence"], e["from"], e["to"], e["depth"], e["disposition"])
            for e in result["events"]] == events
    assert [(h["node"], h["depth"], tuple(h["path"])) for h in result["hits"]] == hits
    assert [e["ordinal"] for e in result["events"]] == list(range(len(events)))
    for e in result["events"]:
        source_edge = g["edges"][e["occurrence"]]
        assert (e["source"], e["target"], e["relation"]) == (
            source_edge["source"], source_edge["target"], source_edge["relation"])
    assert (result["termination"], result["target_outcome"], result["visited_count"],
            result["examined_count"]) == (stop, outcome, count, len(events))


def literal_id(namespace, raw):
    return "ae46-id-exp-v1:" + namespace + ":" + hashlib.sha256(
        b"ae46-id-exp/v1\0" + namespace.encode("ascii") + b"\0" + raw).hexdigest()


def test_literal_bindings_and_authority_separation():
    context = (b'{"analysis_contract_version":"semantic_graph_analysis_contract/v2",'
               b'"graph_schema_version":"semantic_graph/v1","projection_contract_version":null,'
               b'"relationship_vocabulary_version":"open-vocabulary/v1","schema_version":"semantic_context/v1"}')
    snapshot = (b'{"context":' + context +
                b',"graph":{"edges":[],"nodes":[{"attributes":{},"id":"a","metadata":{},"type":"T"}]},'
                b'"version":"f2f3-snapshot/v1"}')
    plan = (b'{"depth":1,"direction":"outgoing","relations":{"tag":"ALL"},"source":"a",'
            b'"steps":"UNBOUNDED","target":null,"version":"f2f3-plan/v1","visited":"UNBOUNDED"}')
    s, p, raw, claim, value = execute({"nodes": [old.node("a")], "edges": []}, old.plan())
    assert s == snapshot and p == plan
    assert value["snapshot_id"] == literal_id("witness-snapshot", snapshot)
    assert value["plan_id"] == literal_id("witness-plan", plan)
    assert value["context_id"] == "semantic-context:" + hashlib.sha256(context).hexdigest()[:24]
    assert claim == literal_id("computational-witness", raw)
    assert value["events"] == value["hits"] == []
    assert value["visited_count"] == 1 and value["termination"] == "EXHAUSTED"
    assert set(value) == {"version", "snapshot_id", "plan_id", "context_id", "run_id",
                          "events", "hits", "examined_count", "visited_count",
                          "termination", "target_outcome", "execution"}
    assert value["execution"]["parity"] == "not_claimed"


def test_duplicate_occurrences_tie_permutation_and_repeated_examination():
    g = {"nodes": [old.node(n) for n in "abc"],
         "edges": [old.edge("a","b"), old.edge("a","b"), old.edge("a","b",n=2),
                   old.edge("a","a"), old.edge("b","c")]}
    p = old.plan(direction="both", depth=w.UNBOUNDED)
    _, _, _, _, value = execute(g, p)
    ab = [e for e in value["events"] if e["from"] == "a" and e["to"] == "b"]
    assert [e["occurrence"] for e in ab] == [0, 1, 2]
    assert ab[0]["edge_content_id"] == ab[1]["edge_content_id"] != ab[2]["edge_content_id"]
    literal_edge = b'{"attributes":{"n":1},"metadata":{},"relation":"R","source":"a","target":"b"}'
    assert ab[0]["edge_content_id"] == literal_id("witness-edge", literal_edge)
    assert sum(e["occurrence"] == 3 for e in value["events"]) == 1
    assert sum(e["occurrence"] == 0 for e in value["events"]) == 2
    assert value["hits"][0]["path"] == [ab[0]["ordinal"]]
    swapped = deepcopy(g)
    swapped["edges"][0], swapped["edges"][2] = swapped["edges"][2], swapped["edges"][0]
    _, _, _, _, other = execute(swapped, p)
    assert other["snapshot_id"] != value["snapshot_id"]
    assert other["events"][ab[0]["ordinal"]]["edge_content_id"] == ab[2]["edge_content_id"]


def test_detached_ownership_and_run_binding():
    graph, plan = old.fixture(), old.plan()
    s, p, raw, claim, value = execute(graph, plan)
    graph["edges"][0]["attributes"]["n"] = 999
    plan["direction"] = "incoming"
    value["events"][0]["to"] = "forged"
    assert w.walk(s, p, "run-1") == (raw, claim)
    assert w.verify(s, p, "run-1", raw, claim)["events"][0]["to"] != "forged"
    other, other_id = w.walk(s, p, "run-2")
    assert other != raw and other_id != claim
    with pytest.raises(w.Refusal, match="witness correspondence"):
        w.verify(s, p, "run-2", raw, claim)


@pytest.mark.parametrize("key,value,reason", [
    ("extra", True, "plan shape"), ("version", "future", "plan version"),
    ("direction", "sideways", "direction"), ("relations", {"tag":"ALL","values":[]}, "selector"),
    ("relations", {"tag":"SET","values":["R","R"]}, "selector order or duplicate"),
    ("depth", True, "limit:depth"), ("depth", -1, "limit:depth"),
    ("depth", w.MAX_NODES+1, "limit:depth"), ("visited", 0, "limit:visited"),
    ("steps", 1.0, "type"), ("source", "missing", "source membership"),
    ("target", "a", "reflexive target unsupported"),
])
def test_plan_refusals(key, value, reason):
    s = w.capture(old.fixture(), w.default_context())
    p = old.plan()
    p[key] = value
    with pytest.raises(w.Refusal, match="^" + reason + "$"):
        w.seal_plan(s, p)


@pytest.mark.parametrize("defect,reason", [
    ("context","context version"), ("extra","graph shape"), ("duplicate","duplicate node"),
    ("dangling","dangling edge"), ("relation","label"), ("float","type"),
    ("nodes","graph bound"), ("edges","graph bound"),
])
def test_snapshot_refusals(defect, reason):
    graph, context = old.fixture(), w.default_context()
    if defect == "context": context["schema_version"] = "future"
    elif defect == "extra": graph["extra"] = 1
    elif defect == "duplicate": graph["nodes"].append(deepcopy(graph["nodes"][0]))
    elif defect == "dangling": graph["edges"][0]["target"] = "missing"
    elif defect == "relation": graph["edges"][0]["relation"] = " R "
    elif defect == "float": graph["edges"][0]["attributes"]["n"] = 0.1
    elif defect == "nodes": graph["nodes"] = [old.node(str(i)) for i in range(w.MAX_NODES+1)]
    elif defect == "edges": graph["edges"] = [old.edge("a","b") for _ in range(w.MAX_EDGES+1)]
    with pytest.raises(w.Refusal, match="^" + reason + "$"):
        w.capture(graph, context)


@pytest.mark.parametrize("defect", ["ordinal","occurrence","orientation","depth","disposition",
    "content","missing","duplicate","hit_path","count","termination","outcome","backend","extra"])
def test_rehashed_contradictions_refused(defect):
    s,p,_,_,value = execute(old.fixture(), old.plan(target="b",depth=w.UNBOUNDED))
    e = value["events"][0]
    if defect == "ordinal": e["ordinal"] = 99
    elif defect == "occurrence": e["occurrence"] = 99
    elif defect == "orientation": e["from"] = "e"
    elif defect == "depth": e["depth"] = 99
    elif defect == "disposition": e["disposition"] = "DISCOVERED"
    elif defect == "content": e["edge_content_id"] = "forged"
    elif defect == "missing": value["events"].pop()
    elif defect == "duplicate": value["events"].append(deepcopy(e))
    elif defect == "hit_path": value["hits"][0]["path"] = [99]
    elif defect == "count": value["examined_count"] += 1
    elif defect == "termination": value["termination"] = "STEP_LIMIT"
    elif defect == "outcome": value["target_outcome"] = "UNKNOWN"
    elif defect == "backend": value["execution"]["backend"] = "native"
    elif defect == "extra": value["approval"] = True
    raw = w.canonical(value)
    claim = literal_id("computational-witness", raw)
    with pytest.raises(w.Refusal, match="^witness correspondence$"):
        w.verify(s,p,"run-1",raw,claim)


def test_wrong_external_bindings_and_noncanonical_wire():
    s,p,raw,claim,_ = execute(old.fixture(),old.plan())
    with pytest.raises(w.Refusal, match="witness digest"):
        w.verify(s,p,"run-1",raw,"0"*64)
    with pytest.raises(w.Refusal, match="noncanonical wire"):
        w.verify(s,p,"run-1",b" "+raw,claim)
    other_graph = old.fixture()
    other_graph["edges"].reverse()
    other = w.capture(other_graph,w.default_context())
    with pytest.raises(w.Refusal, match="witness correspondence"):
        w.verify(other,p,"run-1",raw,claim)
    other_plan = w.seal_plan(s,old.plan(direction="incoming"))
    with pytest.raises(w.Refusal, match="witness correspondence"):
        w.verify(s,other_plan,"run-1",raw,claim)


def test_exact_budget_boundary_and_discovery_vs_examination():
    g = {"nodes":[old.node(n) for n in "abc"], "edges":[old.edge("a","b")]}
    _,_,_,_,x = execute(g,old.plan(target="b",steps=1))
    assert (x["termination"],x["target_outcome"]) == ("EXHAUSTED","FOUND")
    g["edges"].append(old.edge("a","c"))
    _,_,_,_,x = execute(g,old.plan(target="b",steps=1))
    assert (x["termination"],x["target_outcome"]) == ("STEP_LIMIT","FOUND")
    _,_,_,_,x = execute(g,old.plan(target="c",steps=1))
    assert (x["termination"],x["target_outcome"]) == ("STEP_LIMIT","UNKNOWN")
    _,_,_,_,x = execute(g,old.plan(target="b",visited=1))
    assert x["termination"] == "VISITED_LIMIT" and x["hits"] == []
    assert x["events"][0]["disposition"] == "VISITED_LIMIT_REFUSAL" and x["visited_count"] == 1


def test_existing_writer_and_consumer_projection(tmp_path,record_testsuite_property):
    report = old.qualify(tmp_path, association=True)
    root = Path(__file__).resolve().parents[2]
    schema = Draft202012Validator(json.loads(
        (root/"docs/schemas/semantic_graph_analysis_schema.json").read_text(encoding="utf-8")))
    for path in sorted(tmp_path.glob("*/projected.json")):
        schema.validate(json.loads(path.read_text(encoding="utf-8")))
    assert len(list(tmp_path.glob("*/projected.json"))) == 9
    record_testsuite_property("f2f3_source_projection",json.dumps(report,sort_keys=True))


def test_detached_source_dependency_boundary():
    syntax = ast.parse(Path(w.__file__).read_bytes())
    assert {node.module for node in ast.walk(syntax) if isinstance(node,ast.ImportFrom)} == {
        "collections", "f2e3_experiment"}
    assert {alias.name for node in ast.walk(syntax) if isinstance(node,ast.Import)
            for alias in node.names} == {"hashlib","json"}
