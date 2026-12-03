"""Consumer-owned projection experiment against actual existing producers/readers."""
import hashlib
import importlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

import f2f3_experiment as w

MODEL = importlib.import_module("graph_engine.model.semantic_graph")
ANALYSIS = "audit_engine.semantic_audit.graph.analysis."
TRAVERSAL = importlib.import_module(ANALYSIS + "traversal")
EVIDENCE = importlib.import_module(ANALYSIS + "evidence")
IDENTITY = importlib.import_module(ANALYSIS + "identity")
CONTEXT = importlib.import_module(ANALYSIS + "context")
ENGINE = importlib.import_module(ANALYSIS + "engine")
WRITER = importlib.import_module(ANALYSIS + "serialization")
QUERIES = importlib.import_module("audit_engine.semantic_audit.graph.queries")


def node(n):
    return {"id": n, "type": "T", "attributes": {}, "metadata": {}}


def edge(a, b, r="R", n=1):
    return {"source": a, "target": b, "relation": r,
            "attributes": {"n": n}, "metadata": {}}


def fixture():
    return {"nodes": [node(n) for n in "abcde"],
            "edges": [edge("a","b"), edge("a","b"), edge("a","b",n=2),
                      edge("a","a"), edge("a","c","S"), edge("b","d"),
                      edge("c","d"), edge("d","a"), edge("c","b","S"),
                      edge("b","a")]}


def plan(source="a", target=None, direction="outgoing", relations=None,
         depth=1, visited=w.UNBOUNDED, steps=w.UNBOUNDED):
    return {"version": w.PLAN, "source": source, "target": target,
            "direction": direction,
            "relations": {"tag": "ALL"} if relations is None else
                         {"tag": "SET", "values": relations},
            "depth": depth, "visited": visited, "steps": steps}


def old_graph(snapshot):
    g = w.opened(snapshot)["graph"]
    return MODEL.SemanticGraph(
        nodes=[MODEL.SemanticNode(n["id"], n["type"], n["attributes"], n["metadata"])
               for n in g["nodes"]],
        edges=[MODEL.SemanticEdge(e["source"], e["target"], e["relation"],
                                  e["attributes"], e["metadata"]) for e in g["edges"]])


def old_walk(snapshot, plan_wire, run_id, raw, claim):
    value = w.verify(snapshot, plan_wire, run_id, raw, claim)
    graph = old_graph(snapshot)
    p = w.opened(plan_wire)
    steps, evidence = [], {}
    for event in value["events"]:
        record = EVIDENCE.EvidenceRecord.from_edge(graph.edges[event["occurrence"]])
        evidence[record.evidence_id] = record
        steps.append(TRAVERSAL.TraversalStep(event["source"], event["target"],
                     event["relation"], event["from"], event["to"],
                     record.evidence_id, event["depth"]))
    hits = tuple(TRAVERSAL.TraversalHit(h["node"], h["depth"],
                 tuple(steps[i] for i in h["path"])) for h in value["hits"])
    stop = {"EXHAUSTED": None, "STEP_LIMIT": "max_traversal_steps",
            "VISITED_LIMIT": "max_visited_nodes"}[value["termination"]]
    return TRAVERSAL.TraversalResult(
        p["source"], TRAVERSAL.TraversalDirection(p["direction"]),
        IDENTITY.graph_fingerprint(graph), hits, tuple(steps),
        tuple(evidence[k] for k in sorted(evidence)),
        stop is not None, stop, value["examined_count"])


def old_args(p):
    return {"direction": TRAVERSAL.TraversalDirection(p["direction"]),
            "relation_types": None if p["relations"]["tag"] == "ALL" else
                              tuple(p["relations"]["values"]),
            "max_depth": w.bound(p["depth"]), "max_visited_nodes": w.bound(p["visited"]),
            "max_steps": w.bound(p["steps"])}


def query_for(kind, p):
    args = old_args(p)
    if kind == "structural":
        w.require(p["target"] is None and p["depth"] == 1
                  and p["visited"] == p["steps"] == w.UNBOUNDED, "projection scope")
    elif kind == "dependency":
        w.require(p["target"] is None and p["relations"]["tag"] == "SET",
                  "projection scope")
    elif kind == "path":
        w.require(p["target"] is not None, "projection scope")
    else:
        raise w.Refusal("projection scope")
    constraints = {"direction": p["direction"]}
    if args["relation_types"] is not None:
        constraints["relation_types"] = list(args["relation_types"])
    if kind != "structural":
        constraints["max_depth"] = "unbounded" if args["max_depth"] is None else args["max_depth"]
        if args["max_visited_nodes"] is not None:
            constraints["max_visited_nodes"] = args["max_visited_nodes"]
        if args["max_steps"] is not None:
            constraints["max_traversal_steps"] = args["max_steps"]
    if kind == "path":
        constraints["target_entity"] = p["target"]
    return QUERIES.GraphQuery("detached-fixture-" + kind, kind, [p["source"]], constraints)


def compare(kind, graph_dict, p, directory, association=False):
    snapshot = w.capture(graph_dict, w.default_context())
    plan_wire = w.seal_plan(snapshot, p)
    raw, claim = w.walk(snapshot, plan_wire, "fixture-run")
    value = w.verify(snapshot, plan_wire, "fixture-run", raw, claim)
    graph = old_graph(snapshot)
    legacy_walk = old_walk(snapshot, plan_wire, "fixture-run", raw, claim)
    args = old_args(p)
    reference = TRAVERSAL.GraphTraversalEngine(graph).walk(p["source"], **args)
    assert legacy_walk == reference
    query = query_for(kind, p)
    context = CONTEXT.SemanticContext(**w.default_context())
    assert context.fingerprint == value["context_id"]
    original = ENGINE.GraphAnalysisEngine(graph, semantic_context=context).execute(query)
    engine = ENGINE.GraphAnalysisEngine(graph, semantic_context=context)

    def use_detached(start_node, *, direction=TRAVERSAL.TraversalDirection.OUTGOING,
                     relation_types=None, max_depth=1, max_visited_nodes=None, max_steps=None):
        assert start_node == p["source"]
        assert direction == args["direction"]
        assert (None if relation_types is None else tuple(sorted(relation_types))) == args["relation_types"]
        assert (max_depth, max_visited_nodes, max_steps) == (
            args["max_depth"], args["max_visited_nodes"], args["max_steps"])
        return legacy_walk

    # Only the detached traversal result is substituted, not a hypothetical
    # serializer. The existing analyzer/engine and writer consume the result.
    with patch.object(engine.traversal_engine, "walk", side_effect=use_detached) as call:
        projected = engine.execute(query)
        assert call.call_count == 1
    assert projected.to_dict() == original.to_dict()
    writer = WRITER.AnalysisArtifactSerializer
    directory.mkdir(parents=True, exist_ok=True)
    old_file = writer.write_bundle([original], directory / "old.json")
    new_file = writer.write_bundle([projected], directory / "projected.json")
    assert old_file.read_bytes() == new_file.read_bytes()
    assert json.loads(new_file.read_text(encoding="utf-8")) == writer.bundle_to_dict([original])
    if association:
        binding = importlib.import_module("audit_engine.semantic_audit.ae13.bindings")
        registry = binding.admit_analysis(original, graph=graph)
        assert binding.admit_analysis(projected, graph=graph) == registry
        assert binding.verify_registry(registry, projected, graph=graph)
    try:
        w.reconstruct_legacy(writer.bundle_to_dict([original]))
    except w.Refusal as exc:
        assert str(exc) == "legacy_witness_unrecoverable"
    else:
        raise AssertionError("legacy reconstruction falsely admitted")
    return {"witness_id": claim, "snapshot_id": value["snapshot_id"],
            "wire_sha256": hashlib.sha256(old_file.read_bytes()).hexdigest(),
            "status": original.status.value, "outcome": value["target_outcome"],
            "termination": value["termination"], "events": value["examined_count"],
            "observations": len(original.observations), "association": association}


def qualify(directory, association=False, installed=False):
    directory = Path(directory)
    g = fixture()
    cases = [
        ("structural", plan(direction="both")),
        ("structural", plan(relations=[])),
        ("dependency", plan(direction="both", relations=["R"], depth=w.UNBOUNDED, visited=1)),
        ("path", plan(target="b", depth=w.UNBOUNDED, steps=2)),
        ("path", plan(target="e", depth=1)),
        ("path", plan(target="d", depth=w.UNBOUNDED)),
        ("path", plan(source="d", target="a", direction="incoming", depth=w.UNBOUNDED)),
    ]
    rows = [compare(kind, g, p, directory / str(i), association)
            for i, (kind, p) in enumerate(cases)]
    assert [(x["status"], x["termination"], x["outcome"]) for x in rows] == [
        ("completed", "EXHAUSTED", "NOT_REQUESTED"),
        ("no_match", "EXHAUSTED", "NOT_REQUESTED"),
        ("incomplete", "VISITED_LIMIT", "NOT_REQUESTED"),
        ("completed", "STEP_LIMIT", "FOUND"),
        ("no_match", "EXHAUSTED", "NOT_FOUND"),
        ("completed", "EXHAUSTED", "FOUND"),
        ("completed", "EXHAUSTED", "FOUND"),
    ]
    # Distinct exact ordered snapshots, same legacy analysis bytes.
    a = {"nodes": [node(n) for n in "abc"], "edges": [edge("a","b"), edge("a","c")]}
    b = {"nodes": a["nodes"], "edges": list(reversed(a["edges"]))}
    left = compare("structural", a, plan(), directory / "left", association)
    right = compare("structural", b, plan(), directory / "right", association)
    assert left["witness_id"] != right["witness_id"] and left["snapshot_id"] != right["snapshot_id"]
    assert (directory / "left/old.json").read_bytes() == (directory / "right/old.json").read_bytes()
    # Existing path semantics are non-reflexive; prospective scope refuses.
    old = ENGINE.GraphAnalysisEngine(old_graph(w.capture(g, w.default_context()))).execute(
        QUERIES.GraphQuery("reflexive", "path", ["a"], {"target_entity": "a"}))
    assert old.status.value == "no_match"
    try:
        w.seal_plan(w.capture(g, w.default_context()), plan(target="a"))
    except w.Refusal as exc:
        assert str(exc) == "reflexive target unsupported"
    else:
        raise AssertionError("reflexive plan admitted")
    if installed:
        prefix = Path(sys.prefix).resolve()
        assert sys.flags.isolated and sys.prefix != sys.base_prefix
        for module in (MODEL, TRAVERSAL, EVIDENCE, IDENTITY, CONTEXT, ENGINE, WRITER, QUERIES):
            assert Path(module.__file__).resolve().is_relative_to(prefix)
        assert not Path(w.__file__).resolve().is_relative_to(prefix)
        # Controlled literal qualified-name references; no arbitrary archive.
        import pickle
        for cls in (TRAVERSAL.TraversalStep, TRAVERSAL.TraversalHit,
                    TRAVERSAL.TraversalResult, EVIDENCE.EvidenceRecord,
                    CONTEXT.SemanticContext, WRITER.AnalysisArtifactSerializer):
            ref = ("c" + cls.__module__ + "\n" + cls.__name__ + "\n.").encode("ascii")
            assert pickle.loads(ref) is cls
    return {"cases": rows, "noninjective_pair": [left, right],
            "reflexive": "refused", "reconstruction": "refused"}
