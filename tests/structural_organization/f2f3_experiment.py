"""F2f.3 detached finite witness experiment; not a production codec or API."""
from collections import deque
import hashlib

from f2e3_experiment import Refusal, canonical, decode, identify

MAX_NODES = 12
MAX_EDGES = 20
MAX_EVENTS = 2 * MAX_EDGES
MAX_LABEL = 64
UNBOUNDED = "UNBOUNDED"
SNAPSHOT = "f2f3-snapshot/v1"
PLAN = "f2f3-plan/v1"
WITNESS = "f2f3-witness/v1"
# Immutable registry, one exact supported context tuple.
_CONTEXT = (
    ("schema_version", "semantic_context/v1"),
    ("graph_schema_version", "semantic_graph/v1"),
    ("relationship_vocabulary_version", "open-vocabulary/v1"),
    ("projection_contract_version", None),
    ("analysis_contract_version", "semantic_graph_analysis_contract/v2"),
)


def default_context():
    return dict(_CONTEXT)


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


def shape(value, keys, reason):
    require(type(value) is dict and set(value) == set(keys), reason)


def label(value):
    require(type(value) is str and 0 < len(value) <= MAX_LABEL
            and value == value.strip(), "label")


def opened(raw):
    value = decode(raw)
    require(canonical(value) == raw, "noncanonical wire")
    return value


def check_snapshot(value):
    shape(value, ("version", "graph", "context"), "snapshot shape")
    require(value["version"] == SNAPSHOT, "snapshot version")
    require(value["context"] == default_context(), "context version")
    graph = value["graph"]
    shape(graph, ("nodes", "edges"), "graph shape")
    nodes, edges = graph["nodes"], graph["edges"]
    require(type(nodes) is list and 1 <= len(nodes) <= MAX_NODES
            and type(edges) is list and len(edges) <= MAX_EDGES, "graph bound")
    ids = set()
    for node in nodes:
        shape(node, ("id", "type", "attributes", "metadata"), "node shape")
        label(node["id"])
        label(node["type"])
        require(node["id"] not in ids, "duplicate node")
        ids.add(node["id"])
        require(type(node["attributes"]) is dict and type(node["metadata"]) is dict,
                "payload shape")
    for edge in edges:
        shape(edge, ("source", "target", "relation", "attributes", "metadata"),
              "edge shape")
        for key in ("source", "target", "relation"):
            label(edge[key])
        require(edge["source"] in ids and edge["target"] in ids, "dangling edge")
        require(type(edge["attributes"]) is dict and type(edge["metadata"]) is dict,
                "payload shape")
    return ids


def capture(graph, context):
    # The strict codec checks types/size/depth/items before semantic admission.
    # Return bytes, not a shallow frozen wrapper around caller-owned objects.
    raw = canonical({"version": SNAPSHOT, "graph": graph, "context": context})
    check_snapshot(opened(raw))
    return raw


def check_plan(value, ids):
    shape(value, ("version", "source", "target", "direction", "relations",
                  "depth", "visited", "steps"), "plan shape")
    require(value["version"] == PLAN, "plan version")
    label(value["source"])
    require(value["source"] in ids, "source membership")
    if value["target"] is not None:
        label(value["target"])
        require(value["target"] in ids, "target membership")
        require(value["target"] != value["source"], "reflexive target unsupported")
    require(value["direction"] in ("outgoing", "incoming", "both"), "direction")
    selector = value["relations"]
    require(type(selector) is dict, "selector")
    if selector.get("tag") == "ALL":
        shape(selector, ("tag",), "selector")
    elif selector.get("tag") == "SET":
        shape(selector, ("tag", "values"), "selector")
        values = selector["values"]
        require(type(values) is list and len(values) <= MAX_EDGES, "selector")
        for relation in values:
            label(relation)
        require(values == sorted(set(values)), "selector order or duplicate")
    else:
        raise Refusal("selector")
    for key, low, high in (("depth", 0, MAX_NODES),
                           ("visited", 1, MAX_NODES), ("steps", 1, MAX_EVENTS)):
        limit = value[key]
        require(limit == UNBOUNDED or (type(limit) is int and low <= limit <= high),
                "limit:" + key)


def seal_plan(snapshot, plan):
    ids = check_snapshot(opened(snapshot))
    raw = canonical(plan)
    check_plan(opened(raw), ids)
    return raw


def bound(value):
    return None if value == UNBOUNDED else value


def walk(snapshot, plan, run_id):
    label(run_id)
    s, p = opened(snapshot), opened(plan)
    ids = check_snapshot(s)
    check_plan(p, ids)
    graph = s["graph"]
    edges = graph["edges"]
    source, target = p["source"], p["target"]
    depth_limit, visit_limit, step_limit = (bound(p[k]) for k in ("depth", "visited", "steps"))
    relations = p["relations"]
    permitted = None if relations["tag"] == "ALL" else set(relations["values"])
    adjacency = {node: [] for node in ids}
    for index, edge in enumerate(edges):
        a, b, r = edge["source"], edge["target"], edge["relation"]
        if permitted is not None and r not in permitted:
            continue
        if p["direction"] in ("outgoing", "both"):
            adjacency[a].append((b, r, a, b, index))
        if p["direction"] in ("incoming", "both") and not (p["direction"] == "both" and a == b):
            adjacency[b].append((a, r, a, b, index))
    for candidates in adjacency.values():
        candidates.sort()
    snapshot_id = identify("witness-snapshot", s)
    plan_id = identify("witness-plan", p)
    # Legacy context preimage, supported tuple is ASCII; retain explicit null.
    import json
    legacy_context_wire = json.dumps(s["context"], sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode("ascii")
    context_id = "semantic-context:" + hashlib.sha256(legacy_context_wire).hexdigest()[:24]
    queue = deque([(source, 0, [])])
    seen = {source}
    events, hits = [], []
    termination = "EXHAUSTED"
    while queue and termination == "EXHAUSTED":
        current, depth, path = queue.popleft()
        if depth_limit is not None and depth >= depth_limit:
            continue
        for neighbor, relation, a, b, index in adjacency[current]:
            if step_limit is not None and len(events) >= step_limit:
                termination = "STEP_LIMIT"
                break
            ordinal = len(events)
            if neighbor in seen:
                disposition = "ALREADY_VISITED"
            elif visit_limit is not None and len(seen) >= visit_limit:
                disposition = "VISITED_LIMIT_REFUSAL"
            else:
                disposition = "DISCOVERED"
            events.append({"ordinal": ordinal, "occurrence": index,
                           "edge_content_id": identify("witness-edge", edges[index]),
                           "source": a, "target": b, "relation": relation,
                           "from": current, "to": neighbor, "depth": depth + 1,
                           "disposition": disposition})
            if disposition == "VISITED_LIMIT_REFUSAL":
                termination = "VISITED_LIMIT"
                break
            if disposition == "DISCOVERED":
                seen.add(neighbor)
                next_path = path + [ordinal]
                hits.append({"node": neighbor, "depth": depth + 1, "path": next_path})
                queue.append((neighbor, depth + 1, next_path))
    require(len(events) <= MAX_EVENTS, "event bound")
    hits.sort(key=lambda hit: (hit["depth"], hit["node"]))
    outcome = ("NOT_REQUESTED" if target is None else "FOUND" if target in seen
               else "NOT_FOUND" if termination == "EXHAUSTED" else "UNKNOWN")
    payload = {"version": WITNESS, "snapshot_id": snapshot_id, "plan_id": plan_id,
               "context_id": context_id, "run_id": run_id, "events": events,
               "hits": hits, "examined_count": len(events), "visited_count": len(seen),
               "termination": termination, "target_outcome": outcome,
               "execution": {"backend": "detached_python_reference_experiment",
                             "counter_scope": "admitted_walk_examinations",
                             "parity": "not_claimed"}}
    return canonical(payload), identify("computational-witness", payload)


def verify(snapshot, plan, run_id, raw, claimed_id):
    # Independently supplied snapshot, plan and run are required; an internally
    # consistent hash is not enough. This validator recomputes with the producer,
    # so independent known-answer and finite-oracle tests remain indispensable.
    value = opened(raw)
    require(type(claimed_id) is str and claimed_id == identify("computational-witness", value),
            "witness digest")
    expected, expected_id = walk(snapshot, plan, run_id)
    require(raw == expected and claimed_id == expected_id, "witness correspondence")
    return value


def reconstruct_legacy(_legacy_projection):
    # Do not parse arbitrary archived object payloads or infer lost history.
    raise Refusal("legacy_witness_unrecoverable")
