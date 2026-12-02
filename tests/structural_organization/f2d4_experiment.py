"""Experimental F2d.3 reader and planner. Test fixture only, integer JSON subset."""

import hashlib
import json


SAFE = 2**53 - 1
DEFAULTS = dict(direction="outgoing", relations="all", depth=1, visited=8, steps=12)


def reject(reason):
    raise ValueError(reason)


def integer(token):
    if token == "-0" or abs(int(token)) > SAFE:
        reject("integer representation")
    return int(token)


def members(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            reject("duplicate member")
        result[key] = value
    return result


def check_string(value):
    value.encode("utf-8", "strict")
    if any(0xFDD0 <= ord(ch) <= 0xFDEF or ord(ch) & 0xFFFF in (0xFFFE, 0xFFFF) for ch in value):
        reject("Unicode noncharacter")


def ordered(value):
    if isinstance(value, dict):
        if any(type(key) is not str for key in value):
            reject("member name")
        for key in value:
            check_string(key)
        return {key: ordered(value[key]) for key in sorted(value, key=lambda s: s.encode("utf-16be"))}
    if isinstance(value, list):
        return [ordered(item) for item in value]
    if type(value) is str:
        check_string(value)
    elif value is not None and type(value) is not bool and not (type(value) is int and abs(value) <= SAFE):
        reject("nonportable value")
    return value


def canonical(value):
    return json.dumps(ordered(value), ensure_ascii=False, separators=(",", ":")).encode()


def decode(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=members, parse_int=integer,
                     parse_float=reject, parse_constant=reject)
    return ordered(obj)


def digest(kind, value):
    return hashlib.sha256(canonical({"domain": "f2d3/" + kind + "/v1", "value": value})).hexdigest()


def identifier(value):
    return isinstance(value, str) and bool(value.strip())


def resolve(request, defaults=DEFAULTS, *, allow_unbounded_depth=True):
    """Fixed finite-budget profiles. Return a detached plan and field origins."""
    q = decode(canonical(request))
    required = {"query_id", "operation", "sources"}
    if not isinstance(q, dict) or not required <= q.keys() or not identifier(q["query_id"]):
        reject("request")
    op = q["operation"]
    if op not in ("neighborhood", "reachability", "path"):
        reject("operation")
    operands = {"target"} if op == "path" else set()
    if q.keys() - required - DEFAULTS.keys() != operands:
        reject("operation fields")
    if type(q["sources"]) is not list or len(q["sources"]) != 1 or not identifier(q["sources"][0]):
        reject("source")
    plan = {"operation": op, "sources": q["sources"]}
    if op == "path":
        if not identifier(q["target"]):
            reject("target")
        plan["target"] = q["target"]
    origins = {}
    for key in DEFAULTS:
        if key in q:
            value, origin = q[key], "caller"
        elif op == "neighborhood" and key == "depth":
            value, origin = 1, "operation"
        elif key in defaults:
            value, origin = defaults[key], "profile"
        else:
            reject("missing default")
        plan[key], origins[key] = value, origin
    if plan["direction"] not in ("outgoing", "incoming", "both"):
        reject("direction")
    rel = plan["relations"]
    if rel != "all":
        if type(rel) is not dict or set(rel) != {"only"} or type(rel["only"]) is not list:
            reject("relations")
        if not all(identifier(s) for s in rel["only"]):
            reject("relation label")
        plan["relations"] = {"only": sorted(set(rel["only"]))}
    depth = plan["depth"]
    if depth == "unbounded":
        if not allow_unbounded_depth or op == "neighborhood":
            reject("depth policy")
    elif type(depth) is not int or depth < 0 or (op == "neighborhood" and depth != 1):
        reject("depth")
    for key, ceiling in (("visited", 8), ("steps", 12)):
        if type(plan[key]) is not int or not 1 <= plan[key] <= ceiling:
            reject("budget policy")
    return plan, origins


def execute(walker, plan):
    """Adapter for the existing reference walk, with exact-label capability refusal."""
    start = plan["sources"][0]
    for node in plan["sources"] + ([plan["target"]] if "target" in plan else []):
        if not walker.graph.has_node(node):
            reject("absent operand")
    rel = plan["relations"]
    labels = None if rel == "all" else rel["only"]
    if labels and any(label != label.strip() for label in labels):
        reject("unsupported exact label")
    return walker.walk(start, direction=plan["direction"], relation_types=labels,
                       max_depth=None if plan["depth"] == "unbounded" else plan["depth"],
                       max_visited_nodes=plan["visited"], max_steps=plan["steps"])


def read_plan(raw, expected):
    record = decode(raw)
    if not isinstance(record, dict) or record.get("domain") != "f2d3/plan/v1":
        reject("unsupported version")
    if set(record) != {"domain", "value"} or digest("plan", record["value"]) != expected:
        reject("digest mismatch")
    plan = record["value"]
    if not isinstance(plan, dict) or "query_id" in plan:
        reject("invalid plan")
    checked, _ = resolve(dict(plan, query_id="reader-validation"))
    if canonical(plan) != canonical(checked):
        reject("noncanonical plan")
    return checked


def verify_observation(plan, observed, result, snapshot):
    """Check independent call-boundary observations before releasing results."""
    start, call = observed
    expected_relations = None if plan["relations"] == "all" else plan["relations"]["only"]
    expected_depth = None if plan["depth"] == "unbounded" else plan["depth"]
    if (start != plan["sources"][0] or call != dict(
        direction=plan["direction"], relation_types=expected_relations, max_depth=expected_depth,
        max_visited_nodes=plan["visited"], max_steps=plan["steps"],
    )):
        reject("walk discrepancy")
    if (result.start_node != start or result.graph_fingerprint != snapshot
            or result.direction.value != plan["direction"]):
        reject("result binding")


def inspect_legacy_structural(raw):
    """Classify the single-result v1 fixture without filling missing history."""
    record = decode(raw)
    if record.get("schema_version") != "semantic_graph_analysis/v1":
        reject("v1 projection unavailable")
    if record.get("result_count") != 1 or len(record["results"]) != 1:
        reject("outside experiment")
    result = record["results"][0]
    if result["analysis_type"] != "structural" or result["parameters"]["relation_types"] != []:
        reject("outside experiment")
    return "ambiguous unrestricted or empty"


def load_plan(records, expected):
    if expected not in records:
        reject("unavailable evidence")
    return read_plan(records[expected], expected)
