"""F2k.5a: independent finite reference qualification; no production extraction.

The mathematical oracle uses relational images, the ordered specification
uses layer batches, and the actual reference walk is called unchanged with
forwarding test observers. A/B are not native execution attestation (C).
Only distinct-object fixtures in the admitted mathematical domain here.
"""
from dataclasses import dataclass, replace
import hashlib
import importlib
import itertools
import json
from pathlib import Path
from unittest.mock import patch

import pytest

ROOT = Path(__file__).resolve().parents[2]
walk = importlib.import_module("audit_engine.semantic_audit.graph." + "analysis.traversal")
model = importlib.import_module("graph_engine.model." + "semantic_graph")
DIRECTIONS = ("outgoing", "incoming", "both")
SELECTORS = (None, (), ("R",), ("X",), ("R", "X"))
CAPS = ((None, None), (1, None), (2, None), (None, 1), (None, 2), (1, 1))
MOTIFS = {
    "M1": ("abc", ()),
    "M2": ("ab", (("a","a","R",0), ("a","a","R",0), ("a","a","X",1), ("a","b","R",0))),
    "M3": ("abc", (("a","b","R",0), ("a","b","R",0), ("a","b","R",1), ("b","c","R",0))),
    "M4": ("abc", (("a","b","R",1), ("a","b","R",0), ("a","b","R",0), ("b","c","R",0))),
    "M5": ("abc", (("b","a","R",0), ("a","b","R",0), ("c","a","X",0), ("a","c","R",0), ("b","c","X",0))),
    "M6": ("abcd", (("a","b","R",0), ("a","c","R",0), ("b","d","R",0), ("c","d","R",0), ("d","a","R",0))),
    "M7": ("abcde", (("a","b","R",0), ("a","c","R",0), ("b","d","R",0), ("c","e","R",0), ("e","d","R",0))),
    "M8": ("abcde", (("a","b","R",0), ("a","c","R",0), ("b","e","R",0), ("c","d","R",0), ("e","a","R",0), ("d","d","X",0))),
}
# P1: 2+16+512 masks; P2: 2+16 masks; P3: eight motifs.
SHARDS = (
    (("P1", 1, 0, 2), ("P1", 2, 0, 16))
    + tuple(("P1", 3, lo, lo + 64) for lo in range(0, 512, 64))
    + (("P2", 1, 0, 2),)
    + tuple(("P2", 2, lo, lo + 4) for lo in range(0, 16, 4))
    + tuple(("P3", name, 0, 1) for name in MOTIFS)
)
SOURCE_PINS = {
    "audit_engine/semantic_audit/graph/analysis/traversal.py": "76b32561681fbc2d65ede06e3d9a3fab984bda7c",
    "audit_engine/semantic_audit/graph/analysis/evidence.py": "0f3ad4ed9a9ea29af99c6e71bfa1a36f5bba0ee2",
    "audit_engine/semantic_audit/graph/analysis/identity.py": "6f6e9c5599ecf0cd1523c3b2eebe645d924fbac8",
    "graph_engine/model/semantic_graph.py": "b174b838bec42b8a34f721afc0b52ee8824dd975",
    "graph_engine/model/edge_projection.py": "b0ca1dcc0cf584609277683293964a08f5b219f9",
    "graph_engine/contracts/selector_preparation.py": "b5235b6a841a3d42788f050227b282c88dc8a481",
    "graph_engine/contracts/traversal.py": "717b062a1f8153a558e86ab1f2378c26610a0bdd",
}


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(wire(value).encode("utf-8")).hexdigest()


def emit(record, key, value):
    record("f2k5a_" + key, wire(value))


@dataclass(frozen=True)
class Case:
    family: str
    key: str
    vertices: tuple
    edges: tuple
    root: str
    direction: str = "outgoing"
    selector: tuple | None = ("R",)
    depth: int | None = None
    K: int | None = None
    B: int | None = None

    def identity(self):
        return wire((self.family, self.key, self.root, self.direction,
                     self.selector, self.depth, self.K, self.B))


def shard_name(shard):
    family, n, lo, hi = shard
    return f"{family}-{n}-{lo}-{hi}"


def planned_ids(shard):
    """Manifest specification: Cartesian product of declared parameter domains.
    Independent of graph construction, walk execution and predicate outcomes.
    """
    family, n, lo, hi = shard
    if family == "P3":
        values = itertools.product((n,), ("a",), DIRECTIONS, SELECTORS,
                                   (0, 1, 2, None), CAPS)
    else:
        bounds = ((None, None),) if family == "P1" else tuple(
            (k,b) for k,b in itertools.product(
                (*range(1, 2*n*n + 1), None), (*range(1,n + 1), None))
            if (k,b) != (None,None))
        values = itertools.product(tuple(f"{n}:{m}" for m in range(lo,hi)),
                                   tuple(str(i) for i in range(n)), DIRECTIONS,
                                   (("R",),), (*range(n), None), bounds)
    return {wire((family, key, root, direction, selector, depth, k, b))
            for key,root,direction,selector,depth,(k,b) in values}


def cases(shard):
    family, n, lo, hi = shard
    if family == "P3":
        vertices, edges = MOTIFS[n]
        for direction in DIRECTIONS:
            for selector in SELECTORS:
                for depth in (0, 1, 2, None):
                    for k,b in CAPS:
                        yield Case(family,n,tuple(vertices),edges,"a",direction,selector,depth,k,b)
        return
    vertices = tuple(map(str, range(n)))
    for mask in range(lo,hi):
        edges = tuple((u,v,"R",0) for i,u in enumerate(vertices)
                      for j,v in enumerate(vertices) if mask & (1 << (i*n+j)))
        for root in vertices:
            for direction in DIRECTIONS:
                for depth in (*range(n), None):
                    if family == "P1":
                        yield Case(family,f"{n}:{mask}",vertices,edges,root,direction,("R",),depth)
                    else:
                        for b in (*range(1,n+1),None):
                            for k in (*range(1,2*n*n+1),None):
                                if k is not None or b is not None:
                                    yield Case(family,f"{n}:{mask}",vertices,edges,root,
                                               direction,("R",),depth,k,b)


def motif(name, **changes):
    vertices, edges = MOTIFS[name]
    return replace(Case("focused",name,tuple(vertices),edges,"a"), **changes)


def payload(row):
    u,v,r,p = row
    return {"source":u,"target":v,"relation":r,"attributes":{"variant":p},"metadata":{}}


def edge_id(row):
    # Independent declared wire projection; no production identity helper.
    return "edge:" + digest(payload(row))[:24]


def expected_graph_id(case):
    nodes = [{"id":v,"type":"T","attributes":{},"metadata":{}} for v in case.vertices]
    edges = [payload(e) for e in case.edges]
    return "graph:" + digest({
        "nodes":sorted(nodes,key=lambda x:(x["id"],x["type"],wire(x))),
        "edges":sorted(edges,key=lambda x:(x["source"],x["target"],x["relation"],wire(x))),
    })[:32]


def build_graph(case):
    graph = model.SemanticGraph()
    for v in case.vertices:
        graph.add_node(model.SemanticNode(v, "T"))
    for u,v,r,p in case.edges:
        graph.add_edge(model.SemanticEdge(u,v,r,{"variant":p},{}))
    return graph


def support_distances(case):
    """Certificate A oracle: Boolean support, repeated relational image.
    Independent of ordered incidence enumerator, queue, and evidence IDs.
    """
    pairs = set()
    for u,v,r,_ in case.edges:
        if case.selector is not None and r not in case.selector:
            continue
        if case.direction != "incoming":
            pairs.add((u,v))
        if case.direction != "outgoing":
            pairs.add((v,u))
    distance = {case.root:0}
    reached = {case.root}
    for depth in range(1,len(case.vertices)):
        image = {v for u,v in pairs if u in reached} - reached
        if not image:
            break
        distance.update({v:depth for v in image})
        reached |= image
    return distance


def check_math(case, result):
    """Full A only on exhaustion; A_partial for a legitimate claimed cap.
    This predicate alone does not establish that a claimed cap is legitimate.
    """
    distance = support_distances(case)
    found = {h.node_id:h.depth for h in result.hits}
    assert len(found) == len(result.hits) and case.root not in found, "A: vertex domain"
    radius = {v:d for v,d in distance.items() if v != case.root
              and (case.depth is None or d <= case.depth)}
    assert all(v in radius and radius[v] == d for v,d in found.items()), "A: distance"
    if not result.truncated:
        assert found == radius, "A: closure"
    for hit in result.hits:
        assert len(hit.path) == hit.depth, "A: path length"
        current = case.root
        for depth, step in enumerate(hit.path,1):
            assert step.traversed_from == current and step.depth == depth, "A: path continuity"
            u,v,r = step.source_id,step.target_id,step.relation_type
            assert any(row[:3] == (u,v,r) for row in case.edges), "A: edge membership"
            assert case.selector is None or r in case.selector, "A: eligibility"
            nxt = step.traversed_to
            assert ((case.direction != "incoming" and (u,v) == (current,nxt))
                    or (case.direction != "outgoing" and (v,u) == (current,nxt))), "A: orientation"
            assert distance.get(nxt) == depth, "A: parent descent"
            current = nxt
        assert current == hit.node_id, "A: path target"
    return "partial" if result.truncated else "full"


def incidences(case, current):
    """Independent positional incidence list, tie order = source position.
    For BOTH a loop is one incidence, a nonloop can occur at both endpoints.
    """
    rows = []
    for token,(u,v,r,_) in enumerate(case.edges):
        if case.selector is not None and r not in case.selector:
            continue
        if current == u and case.direction in ("outgoing","both"):
            rows.append((token,v))
        elif current == v and case.direction in ("incoming","both"):
            rows.append((token,u))
    return tuple(sorted(rows,key=lambda x:(
        x[1],case.edges[x[0]][2],case.edges[x[0]][0],case.edges[x[0]][1],x[0])))


def step_value(case, token, current, neighbor, depth):
    u,v,r,_ = case.edges[token]
    return (u,v,r,current,neighbor,edge_id(case.edges[token]),depth)


def actual_step(step):
    return (step.source_id,step.target_id,step.relation_type,step.traversed_from,
            step.traversed_to,step.evidence_id,step.depth)


def prefix_spec(case):
    """Layer-batch specification, not a second call to the production FIFO.
    Model candidate-return and synchronous evidence events; terminal marker,
    discoveries and parent paths are checked against the actual public result.
    It does not claim to observe private queue/depth-skip microsteps.
    """
    layer = (case.root,)
    paths = {case.root:()}
    events, steps, examined_tokens = [], [], []
    stop = None
    depth = 0
    while layer and (case.depth is None or depth < case.depth):
        next_layer = []
        for current in layer:
            ordered = incidences(case,current)
            events.append(("candidates",current,ordered))
            for token,neighbor in ordered:
                if case.K is not None and len(steps) == case.K:
                    stop = "max_traversal_steps"
                    break
                value = step_value(case,token,current,neighbor,depth+1)
                events.append(("effect",token,value[5]))
                steps.append(value)
                examined_tokens.append(token)
                if neighbor in paths:
                    continue
                if case.B is not None and len(paths) == case.B:
                    stop = "max_visited_nodes"
                    break
                paths[neighbor] = (*paths[current],value)
                next_layer.append(neighbor)
            if stop is not None:
                break
        if stop is not None:
            break
        layer = tuple(next_layer)
        depth += 1
    hits = tuple(sorted(((v,len(p),p) for v,p in paths.items() if v != case.root),
                        key=lambda h:(h[1],h[0])))
    # Content-deduplicated evidence is a projection, not occurrence identity.
    by_id = {}
    for token in examined_tokens:
        row = case.edges[token]
        u,v,r,p = row
        eid = edge_id(row)
        by_id[eid] = {"evidence_id":eid,"subject_id":u,"predicate":r,"object_id":v,
                      "verification_status":"observed","source_kind":"semantic_edge",
                      "provenance":{"edge_attributes":{"variant":p},"edge_metadata":{}}}
    return tuple(events),tuple(steps),hits,stop,tuple(by_id[k] for k in sorted(by_id))


@dataclass(frozen=True)
class Observation:
    events: tuple
    raw_outgoing: tuple
    raw_incoming: tuple


def observe(case):
    """Forwarding instrumentation of actual class instance, no replacement runner.
    Object identity maps to source position only after distinct-object assertion.
    Alias positions and native C explicitly remain F2k.5b.
    """
    graph = build_graph(case)
    positions = {id(edge):i for i,edge in enumerate(graph.edges)}
    assert len(positions) == len(case.edges)
    engine = walk.GraphTraversalEngine(graph)
    actual_candidates = engine._candidate_edges
    actual_build = engine._build_adjacency
    actual_effect = walk.EvidenceRecord.from_edge
    events, raw = [], []

    def build():
        outgoing,incoming = actual_build()
        raw.append((tuple(sorted((v,len(rows)) for v,rows in outgoing.items())),
                    tuple(sorted((v,len(rows)) for v,rows in incoming.items()))))
        return outgoing,incoming

    def candidates(node, **kwargs):
        rows = actual_candidates(node, **kwargs)
        events.append(("candidates",node,tuple((positions[id(e)],v) for e,v in rows)))
        return rows

    def effect(cls, edge):
        record = actual_effect(edge)
        events.append(("effect",positions[id(edge)],record.evidence_id))
        return record

    engine._build_adjacency = build
    engine._candidate_edges = candidates
    with patch.object(walk.EvidenceRecord,"from_edge",classmethod(effect)):
        result = engine.walk(case.root,direction=case.direction,relation_types=case.selector,
                             max_depth=case.depth,max_steps=case.K,max_visited_nodes=case.B)
    assert len(raw) == 1, "B: reference adjacency build count"
    return result,Observation(tuple(events),*raw[0])


def check_prefix(case, result, observed):
    events,steps,hits,reason,evidence = prefix_spec(case)
    assert observed.events == events, "B: ordered candidate/effect events"
    assert tuple(actual_step(s) for s in result.steps) == steps, "B: ordered steps"
    assert tuple((h.node_id,h.depth,tuple(actual_step(s) for s in h.path))
                 for h in result.hits) == hits, "B: parent and presentation"
    assert result.examined_edges == len(steps), "B: examination count"
    assert result.truncated is (reason is not None) and result.stop_reason == reason, "B: terminal"
    assert tuple(e.to_dict() for e in result.evidence) == evidence, "B: evidence projection"
    assert result.start_node == case.root and result.direction.value == case.direction, "B: input"
    assert result.graph_fingerprint == expected_graph_id(case), "B: snapshot content identity"


def qualify(case):
    result,observed = observe(case)
    classification = check_math(case,result)
    check_prefix(case,result,observed)
    return result,observed,classification


def test_source_and_independence_anchors(record_testsuite_property):
    for path,sha in SOURCE_PINS.items():
        raw = (ROOT/path).read_bytes()
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest() == sha
    # The independent mathematical and specification functions use only
    # declarative case rows; the producer imports occur solely at build/observe.
    import ast
    source = ast.parse(Path(__file__).read_text(encoding="utf-8"))
    independent = {"support_distances","check_math","incidences","prefix_spec",
                   "step_value","edge_id","expected_graph_id","check_prefix"}
    for node in source.body:
        if isinstance(node,ast.FunctionDef) and node.name in independent:
            assert not any(isinstance(n,ast.Name) and n.id in {"walk","model"}
                           for n in ast.walk(node)), node.name
    emit(record_testsuite_property,"source_pins",SOURCE_PINS)


def test_declared_manifest_partition(record_testsuite_property):
    all_ids = set()
    counts = {"P1":0,"P2":0,"P3":0}
    for shard in SHARDS:
        ids = planned_ids(shard)
        assert not all_ids.intersection(ids)
        all_ids.update(ids)
        counts[shard[0]] += len(ids)
    assert counts == {"P1":18732,"P2":7548,"P3":2880}
    assert len(all_ids) == 29160 and len(SHARDS) == 23
    # A separate full-domain union, not derived from SHARDS, prevents an
    # equal-sized omission/substitution of mask intervals.
    whole = set()
    for family, ns in (("P1",(1,2,3)),("P2",(1,2))):
        for n in ns:
            whole.update(planned_ids((family,n,0,2**(n*n))))
    for motif_id in ("M1","M2","M3","M4","M5","M6","M7","M8"):
        whole.update(planned_ids(("P3",motif_id,0,1)))
    assert all_ids == whole
    emit(record_testsuite_property,"manifest",{
        "counts":counts,"unique":len(all_ids),"sha256":digest(sorted(all_ids)),
        "shards":{shard_name(s):{"count":len(planned_ids(s)),
                                 "sha256":digest(sorted(planned_ids(s)))} for s in SHARDS}})


@pytest.mark.parametrize("shard",SHARDS,ids=[shard_name(s) for s in SHARDS])
def test_reference_finite_shard(shard,record_testsuite_property):
    expected = planned_ids(shard)
    completed = set()
    outcomes = {"full":0,"partial":0}
    events = examined = discoveries = 0
    for case in cases(shard):
        ident = case.identity()
        assert ident in expected and ident not in completed, ident
        if case.family in ("P1","P2"):
            n,mask = map(int,case.key.split(":"))
            assert case.vertices == tuple(str(i) for i in range(n)), ident
            positions = {int(u)*n+int(v) for u,v,r,p in case.edges}
            assert len(positions) == len(case.edges), ident
            assert all(u in case.vertices and v in case.vertices and r=="R" and p==0
                       for u,v,r,p in case.edges), ident
            assert sum(2**i for i in positions) == mask, ident
        else:
            assert (case.vertices,case.edges) == (tuple(MOTIFS[case.key][0]),MOTIFS[case.key][1]), ident
        try:
            result,trace,kind = qualify(case)
        except Exception as exc:
            raise AssertionError(f"F2k.5a case {ident}: {exc}") from exc
        completed.add(ident)
        outcomes[kind] += 1
        events += len(trace.events)
        examined += result.examined_edges
        discoveries += len(result.hits)
    assert completed == expected
    assert sum(outcomes.values()) == len(expected)
    emit(record_testsuite_property,"shard_"+shard_name(shard),{
        "planned":len(expected),"completed":len(completed),"A":outcomes["full"],
        "A_partial":outcomes["partial"],"B":len(completed),
        "captured_candidate_effect_events":events,"examined":examined,"discoveries":discoveries,
        "planned_sha256":digest(sorted(expected)),"completed_sha256":digest(sorted(completed))})


def distances(result):
    return {result.start_node:0,**{h.node_id:h.depth for h in result.hits}}


def renamed(case):
    mapping = dict(zip(case.vertices,reversed(case.vertices)))
    return replace(case,vertices=tuple(mapping[v] for v in case.vertices),
                   edges=tuple((mapping[u],mapping[v],r,p) for u,v,r,p in case.edges),
                   root=mapping[case.root]),mapping


def transpose(case):
    return replace(case,edges=tuple((v,u,r,p) for u,v,r,p in case.edges),
                   direction="incoming")


def duplicate(case):
    return replace(case,edges=(case.edges[0],*case.edges))


def added_x(case):
    return replace(case,edges=(*case.edges,("a","b","X",1)))


def isolated(case):
    return replace(case,vertices=(*case.vertices,"f"))


PAIRS = ("rename","reorder","duplicate","transpose","depth","isolate",
         "ineligible","extend_step","extend_visited")


@pytest.mark.parametrize("name",PAIRS)
def test_metamorphic_pair(name,record_testsuite_property):
    if name == "rename":
        before = motif("M6")
        after,mapping = renamed(before)
    elif name == "reorder":
        before,after = motif("M3"),motif("M4")
    elif name == "duplicate":
        before = motif("M3")
        after = duplicate(before)
    elif name == "transpose":
        before = motif("M5")
        after = transpose(before)
    elif name == "depth":
        before,after = motif("M6",depth=1),motif("M6",depth=2)
    elif name == "isolate":
        before = motif("M7")
        after = isolated(before)
    elif name == "ineligible":
        before = motif("M5")
        after = added_x(before)
    elif name == "extend_step":
        before,after = motif("M6",K=1),motif("M6",K=2)
    else:
        before,after = motif("M6",B=1),motif("M6",B=2)
    a,_,_ = qualify(before)
    b,_,_ = qualify(after)
    if name == "rename":
        assert {mapping[v]:d for v,d in distances(a).items()} == distances(b)
    elif name == "depth":
        assert distances(a).items() < distances(b).items()
    elif name in ("extend_step","extend_visited"):
        assert distances(a).items() <= distances(b).items()
        assert a.steps == b.steps[:len(a.steps)]
    else:
        assert distances(a) == distances(b)
    if name == "duplicate":
        assert b.examined_edges == a.examined_edges+1
    emit(record_testsuite_property,"metamorphic_"+name,{
        "walks":2,"before":distances(a),"after":distances(b),
        "examined":[a.examined_edges,b.examined_edges]})


DISTINCTIONS = ("tie_parent","duplicate_cap","renamed_parent","transpose_orientation",
                "ineligible_raw_index","isolated_identity")


@pytest.mark.parametrize("name",DISTINCTIONS)
def test_metamorphic_distinction(name,record_testsuite_property):
    if name == "tie_parent":
        before,after = motif("M3"),motif("M4")
    elif name == "duplicate_cap":
        before = motif("M3",K=4)
        after = duplicate(before)
    elif name == "renamed_parent":
        before = motif("M6")
        after,mapping = renamed(before)
    elif name == "transpose_orientation":
        before = motif("M5")
        after = transpose(before)
    elif name == "ineligible_raw_index":
        before = motif("M5")
        after = added_x(before)
    else:
        before = motif("M7")
        after = isolated(before)
    a,ta,_ = qualify(before)
    b,tb,_ = qualify(after)
    if name == "tie_parent":
        assert a.graph_fingerprint == b.graph_fingerprint
        assert a.hits[0].path != b.hits[0].path
    elif name == "duplicate_cap":
        assert "c" in distances(a) and "c" not in distances(b)
        assert not a.truncated and b.stop_reason == "max_traversal_steps"
    elif name == "renamed_parent":
        pa = next(h.path[-1].traversed_from for h in a.hits if h.node_id == "d")
        pb = next(h.path[-1].traversed_from for h in b.hits if h.node_id == mapping["d"])
        assert mapping[pa] != pb
    elif name == "transpose_orientation":
        assert a.steps[0].source_id == b.steps[0].target_id
        assert a.steps[0].target_id == b.steps[0].source_id
        assert a.steps[0].evidence_id != b.steps[0].evidence_id
    elif name == "ineligible_raw_index":
        assert a.steps == b.steps and ta.events == tb.events
        assert dict(tb.raw_outgoing)["a"] == dict(ta.raw_outgoing)["a"]+1
        assert a.graph_fingerprint != b.graph_fingerprint
    else:
        assert distances(a) == distances(b) and a.graph_fingerprint != b.graph_fingerprint
    emit(record_testsuite_property,"distinction_"+name,{"walks":2,"distinguished":True})


CONTROLS = ("bad_distance","missing_closure","bad_orientation","omit_non_tree",
            "collapse_parallel","duplicate_loop","swap_order","alternate_parent",
            "premature_visited","false_exact_cap","missing_candidate","wrong_evidence")


@pytest.mark.parametrize("name",CONTROLS)
def test_independent_checker_controls(name,record_testsuite_property):
    # Offline corrupted results/traces, NOT reached implementation mutations.
    # A true result/observation must first pass both independent predicates.
    case = motif("M6")
    if name in ("collapse_parallel","wrong_evidence"):
        case = motif("M3")
    elif name == "duplicate_loop":
        case = motif("M2",direction="both")
    elif name == "premature_visited":
        case = motif("M4",B=1)
    elif name == "false_exact_cap":
        case = Case("focused","one",("a","b"),(("a","b","R",0),),"a",K=1)
    good,trace,_ = qualify(case)
    bad = good
    bad_trace = trace
    rejects_a = name in ("bad_distance","missing_closure","bad_orientation")
    if name == "bad_distance":
        bad = replace(good,hits=(replace(good.hits[0],depth=2),*good.hits[1:]))
    elif name == "missing_closure":
        bad = replace(good,hits=good.hits[:-1])
    elif name == "bad_orientation":
        h = good.hits[0]
        s = h.path[0]
        bad = replace(good,hits=(replace(h,path=(replace(s,source_id=s.target_id,
                                                       target_id=s.source_id),)),*good.hits[1:]))
    elif name == "omit_non_tree":
        # Last examination returns to an already visited root.
        bad = replace(good,steps=good.steps[:-1],examined_edges=good.examined_edges-1)
    elif name == "collapse_parallel":
        bad = replace(good,steps=(good.steps[0],*good.steps[2:]),examined_edges=good.examined_edges-1)
    elif name == "duplicate_loop":
        bad = replace(good,steps=(good.steps[0],*good.steps),examined_edges=good.examined_edges+1)
    elif name == "swap_order":
        bad = replace(good,steps=(good.steps[1],good.steps[0],*good.steps[2:]))
    elif name == "alternate_parent":
        h = next(h for h in good.hits if h.node_id == "d")
        alternate = (next(s for s in good.steps if s.traversed_from=="a" and s.traversed_to=="c"),
                     next(s for s in good.steps if s.traversed_from=="c" and s.traversed_to=="d"))
        assert h.path != alternate
        bad = replace(good,hits=tuple(replace(x,path=alternate) if x.node_id=="d" else x for x in good.hits))
    elif name == "premature_visited":
        bad = replace(good,steps=(),examined_edges=0,evidence=())
    elif name == "false_exact_cap":
        bad = replace(good,truncated=True,stop_reason="max_traversal_steps")
    elif name == "missing_candidate":
        first = trace.events[0]
        assert first[0]=="candidates" and len(first[2])>1
        bad_trace = replace(trace,events=((first[0],first[1],first[2][:-1]),*trace.events[1:]))
    else:
        bad = replace(good,evidence=good.evidence[:-1])
    if rejects_a:
        with pytest.raises(AssertionError,match="A:"):
            check_math(case,bad)
    else:
        check_math(case,bad)
    with pytest.raises(AssertionError,match="B:"):
        check_prefix(case,bad,bad_trace)
    emit(record_testsuite_property,"checker_control_"+name,{
        "A":"reject" if rejects_a else "accept","B":"reject",
        "scope":"offline result/trace control","positive_walks":1})
