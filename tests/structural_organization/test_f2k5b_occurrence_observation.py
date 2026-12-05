"""F2k.5b: scoped actual reference/native observation, not hostile attestation.

Test-only forwarding observations at actual adapter raw-operation, record,
candidate, synchronous effect and shared-walk return boundaries. No new
production witness, selector repair, or alternative traversal implementation.
"""
from collections import Counter
from contextlib import ExitStack, contextmanager
from dataclasses import replace
import hashlib
import importlib
from importlib.metadata import version
from unittest.mock import patch

import pytest

import test_f2k5a_reference_qualification as spec

walk = spec.walk
model = spec.model
prefix = "audit_engine.semantic_audit.graph."
nx = importlib.import_module(prefix + "backend.networkx_traversal")
ad = importlib.import_module(prefix + "backend.adapter_traversal")
service_module = importlib.import_module(prefix + "service")
queries = importlib.import_module(prefix + "queries")
BACKENDS = ("reference", "networkx", "scipy")
NATIVE = BACKENDS[1:]
PINS = {
    **spec.SOURCE_PINS,
    "audit_engine/semantic_audit/graph/backend/networkx_traversal.py": "4d790feecd44f45d0b12141c02723b4bf030a75d",
    "audit_engine/semantic_audit/graph/backend/adapter_traversal.py": "7abf3a93e397db94ec80ad1024cc28c38566d85a",
    "audit_engine/semantic_audit/graph/backend/adapter_interface.py": "544a17ccba56c7cf29d3b7bf0d2d919f9977bae9",
    "audit_engine/semantic_audit/graph/backend/networkx_adapter.py": "3b770bc3fb54820cd4190114e0fc8eab39003f93",
    "audit_engine/semantic_audit/graph/backend/scipy_adapter.py": "023b66efe032f5878919c4789404e5d83a19edeb",
    "audit_engine/semantic_audit/graph/backend/optional_backend_support.py": "b20807023eaf0b1d71c1c21a1c5dfdf8f59ac16d",
    "audit_engine/semantic_audit/graph/analysis/engine.py": "ffd87a826eb67fe40f6a9a25d2b501410bc38511",
    "audit_engine/semantic_audit/graph/service.py": "835eb3eaebe64135cc2bd3d9938598241e4e8b33",
    "tests/structural_organization/test_f2k5a_reference_qualification.py": "1f30eb1162f5c1106409d4d853f97d22d215c364",
}


def emit(record, key, payload):
    record("f2k5b_" + key, spec.wire(payload))


def make_engine(backend, graph):
    if backend == "reference":
        return walk.GraphTraversalEngine(graph)
    if backend == "networkx":
        return nx.NetworkXGraphTraversalEngine(graph)
    return ad.NativeAdapterGraphTraversalEngine(graph, backend)


def parity_error(backend):
    return nx.BackendParityError if backend == "networkx" else ad.NativeAdapterParityError


def projection_error(backend):
    return nx.BackendProjectionError if backend == "networkx" else ad.NativeAdapterProjectionError


def delta(before, after):
    return None if before is None else {k:after[k]-v for k,v in before.items()}


def snapshot(engine):
    return engine.native_execution_counter_snapshot()


def call(engine, case, **overrides):
    options = dict(direction=case.direction, relation_types=case.selector,
                   max_depth=case.depth, max_steps=case.K, max_visited_nodes=case.B)
    options.update(overrides)
    return engine.walk(case.root, **options)


def enum_value(value):
    return getattr(value, "value", value)


def record_value(record):
    return (record.occurrence_id, record.source_id, record.target_id,
            record.relation_type, dict(record.attributes), dict(record.metadata),
            record.backend_edge_ref)


def positions(graph):
    groups = {}
    for i,edge in enumerate(graph.edges):
        groups.setdefault(id(edge), []).append(i)
    return {key:tuple(ids) for key,ids in groups.items()}


class ObservationUnavailable(AssertionError):
    """The claimed observed correspondence is not established."""


class Capture:
    """One synchronous test harness; actual production methods still execute.

    Native raw hook is scoped to the adapter's local adjacency invocation:
    NetworkX _edge_record sees keyed edge reads (including repeated loop
    encounters), SciPy _occurrences_for_pair sees sparse coordinate/count
    arguments and side-channel returns, not individual C/Fortran operations.
    Native parity is separately counted and never relabelled as native effects.
    """
    def __init__(self, engine, backend, label):
        self.engine, self.backend, self.label = engine, backend, label
        self.positions = positions(engine.graph)
        self.calls = []
        self.parity_calls = 0
        self.current = None
        self.local = None
        self.raw = None

    @contextmanager
    def installed(self):
        engine = self.engine
        actual_walk = walk.GraphTraversalEngine.walk
        actual_candidates = engine._candidate_edges
        actual_effect = walk.EvidenceRecord.from_edge
        cap = self

        def shared(instance, *args, **kwargs):
            if instance is not engine:
                cap.parity_calls += 1
                return actual_walk(instance,*args,**kwargs)
            assert cap.current is None, "observer reentrancy unsupported"
            root = args[0] if args else kwargs["start_node"]
            selector = kwargs.get("relation_types")
            stable_selector = selector is None or isinstance(selector,(list,tuple,set,frozenset))
            # Never iterate the legacy one-shot selector in the observer.
            selector_input = (None if selector is None else tuple(sorted(selector))) if stable_selector else "unstable_iterator"
            graph_order = spec.digest({"vertices":[n.node_id for n in instance.graph.nodes],
                "edges":[{"source":e.source_id,"target":e.target_id,"relation":e.relation_type,
                          "attributes":e.attributes,"metadata":e.metadata} for e in instance.graph.edges]})
            row = {"id":f"{cap.label}:{len(cap.calls)}", "backend":cap.backend,
                   "snapshot_order":graph_order,"selector_input":selector_input,"root":root,
                   "direction":enum_value(kwargs.get("direction","outgoing")),
                   "depth":kwargs.get("max_depth",1), "K":kwargs.get("max_steps"),
                   "B":kwargs.get("max_visited_nodes"), "expansions":[],
                   "events":[], "end":None}
            cap.calls.append(row)
            cap.current = row
            try:
                result = actual_walk(instance,*args,**kwargs)
                row["end"] = "returned"
                row["result"] = result
                return result
            except Exception as exc:
                row["end"] = "fault"
                row["error"] = (type(exc).__name__,str(exc))
                raise
            finally:
                cap.current = None

        def candidate(node, **kwargs):
            if cap.current is None:
                return actual_candidates(node,**kwargs)
            row = {"ordinal":len(cap.current["expansions"]), "node":node,
                   "direction":enum_value(kwargs["direction"]),
                   "selector":None if kwargs["relation_types"] is None
                                  else tuple(sorted(kwargs["relation_types"])),
                   "native_batches":[], "candidates":None}
            cap.current["expansions"].append(row)
            cap.local = row
            try:
                values = actual_candidates(node,**kwargs)
                row["candidates"] = tuple((cap.positions[id(e)],v) for e,v in values)
                cap.current["events"].append(("candidates",node,row["candidates"]))
                return values
            finally:
                cap.local = None

        def effect(cls, edge):
            # Parity's base walk executes after the selected base walk returns.
            result = actual_effect(edge)
            if cap.current is not None:
                cap.current["events"].append(("effect",cap.positions[id(edge)],result.evidence_id))
            return result

        with ExitStack() as stack:
            stack.enter_context(patch.object(walk.GraphTraversalEngine,"walk",shared))
            stack.enter_context(patch.object(engine,"_candidate_edges",candidate))
            stack.enter_context(patch.object(walk.EvidenceRecord,"from_edge",classmethod(effect)))
            if cap.backend != "reference":
                adapter = engine.adapter
                actual_local = adapter.iter_adjacent_edge_occurrences
                hook_name = "_edge_record" if cap.backend=="networkx" else "_occurrences_for_pair"
                actual_raw = getattr(adapter,hook_name)

                def raw_hook(*args,**kwargs):
                    result = actual_raw(*args,**kwargs)
                    if cap.raw is not None:
                        if cap.backend == "networkx":
                            cap.raw.append(("keyed",args[0],args[1],args[2],record_value(result)))
                        else:
                            cap.raw.append(("pair",int(args[0]),int(args[1]),int(args[2]),
                                            tuple(record_value(r) for r in result)))
                    return result

                def local(node,direction):
                    if cap.local is None:
                        return actual_local(node,direction)
                    batch = {"node":node,"direction":enum_value(direction),"raw":[],
                             "returned":None,"end":None}
                    cap.local["native_batches"].append(batch)
                    cap.raw = batch["raw"]
                    try:
                        rows = actual_local(node,direction)
                        # NetworkX's actual method eagerly forms a list and
                        # returns its iterator. Materialize once and forward the
                        # same record objects via an iterator (no sorting/edit).
                        # SciPy's actual tuple is forwarded unchanged.
                        if cap.backend == "networkx":
                            rows = tuple(rows)
                            forwarded = iter(rows)
                        else:
                            forwarded = rows
                        batch["returned"] = tuple(record_value(r) for r in rows)
                        batch["end"] = "returned"
                        return forwarded
                    except Exception as exc:
                        batch["end"] = "fault"
                        batch["error"] = (type(exc).__name__,str(exc))
                        raise
                    finally:
                        cap.raw = None

                stack.enter_context(patch.object(adapter,hook_name,raw_hook))
                stack.enter_context(patch.object(adapter,"iter_adjacent_edge_occurrences",local))
            yield self


def positional_events(row):
    """Translate only uniquely mapped objects; do not guess aliased tokens."""
    out = []
    for event in row["events"]:
        if event[0] == "candidates":
            if any(len(ids)!=1 for ids,_ in event[2]):
                raise ObservationUnavailable("C: ambiguous candidate object position")
            out.append(("candidates",event[1],tuple((ids[0],v) for ids,v in event[2])))
        else:
            if len(event[1])!=1:
                raise ObservationUnavailable("C: ambiguous examination object position")
            out.append(("effect",event[1][0],event[2]))
    return tuple(out)


def full_incident(case,node):
    return spec.incidences(replace(case,selector=None),node)


def check_record(case, record, backend, engine):
    token,u,v,r,attributes,metadata,ref = record
    assert type(token) is int and 0<=token<len(case.edges), "C: token range"
    assert (u,v,r,attributes,metadata) == (*case.edges[token][:3],
            {"variant":case.edges[token][3]},{}), "C: occurrence payload"
    if backend=="networkx":
        # Native keys assigned in canonical pair-position order.
        key = sum(e[:2]==(u,v) for e in case.edges[:token])
        assert ref == (u,v,key), "C: keyed reference"
    else:
        assert ref == ("scipy",case.vertices.index(u),
                       case.vertices.index(v),token), "C: sparse reference"
    return token


def check_batch(case, expansion, backend, engine):
    batches = expansion["native_batches"]
    assert len(batches)==1, "C: missing or duplicate local native call"
    batch = batches[0]
    if batch["end"]!="returned" or batch["returned"] is None:
        raise ObservationUnavailable("C: incomplete native return")
    node = expansion["node"]
    assert (batch["node"],batch["direction"])==(node,case.direction), "C: request binding"
    expected = full_incident(case,node)
    tokens = tuple(check_record(case,r,backend,engine) for r in batch["returned"])
    expected_ids = tuple(t for t,_ in expected)
    # NetworkX normalizes by candidate key incl occurrence ID, SciPy by ID.
    assert tokens == (expected_ids if backend=="networkx" else tuple(sorted(expected_ids))), "C: delivered occurrence order/membership"
    raw_expected = []
    for i,(u,v,r,p) in enumerate(case.edges):
        if case.direction in ("outgoing","both") and u==node:
            raw_expected.append(i)
        if case.direction in ("incoming","both") and v==node:
            raw_expected.append(i)
    if backend=="networkx":
        raw_tokens = []
        for kind,u,v,key,record in batch["raw"]:
            assert kind=="keyed"
            token=check_record(case,record,backend,engine)
            assert (u,v,key)==record[-1], "C: raw key/record"
            raw_tokens.append(token)
        assert Counter(raw_tokens)==Counter(raw_expected), "C: raw keyed reads"
    else:
        index = engine.adapter.node_to_index
        assert index=={v:i for i,v in enumerate(case.vertices)}, "C: canonical node-position mapping"
        expected_pairs = Counter()
        for u,v in set(e[:2] for e in case.edges):
            count=sum(e[:2]==(u,v) for e in case.edges)
            repeat=int(case.direction in ("outgoing","both") and u==node)+int(
                case.direction in ("incoming","both") and v==node)
            if repeat:
                expected_pairs[(index[u],index[v],count)] += repeat
        actual_pairs=Counter()
        raw_tokens=[]
        for kind,i,j,count,records in batch["raw"]:
            assert kind=="pair"
            actual_pairs[(i,j,count)]+=1
            ids=tuple(check_record(case,r,backend,engine) for r in records)
            assert len(ids)==count and all(r[-1][1:3]==(i,j) for r in records), "C: pair/side-channel"
            raw_tokens.extend(ids)
        assert actual_pairs==expected_pairs, "C: raw sparse pairs"
        assert Counter(raw_tokens)==Counter(raw_expected), "C: side-channel multiplicity"
    # Independently check selected delivered positions -> actual candidate
    # sequence, rather than trust the producer's record list as eligibility.
    eligible = spec.incidences(case,node)
    assert expansion["candidates"]==tuple(((t,),v) for t,v in eligible), "C: delivered/candidate correlation"


def check_capture(case, result, row, backend, engine, expected_id):
    assert row["id"]==expected_id and row["backend"]==backend, "C: walk binding"
    assert row["snapshot_order"]==spec.digest({"vertices":list(case.vertices),
            "edges":[spec.payload(e) for e in case.edges]}), "C: snapshot order binding"
    assert row["selector_input"]==(None if case.selector is None else tuple(sorted(case.selector))), "C: selector binding"
    if row["end"]!="returned" or "result" not in row:
        raise ObservationUnavailable("C: missing successful end")
    assert row["result"] is result, "C: result binding"
    assert (row["root"],row["direction"],row["depth"],row["K"],row["B"])==(
        case.root,case.direction,case.depth,case.K,case.B), "C: input binding"
    for i,expansion in enumerate(row["expansions"]):
        assert expansion["ordinal"]==i and expansion["direction"]==case.direction, "C: expansion binding"
        assert expansion["selector"]==(None if case.selector is None else tuple(sorted(case.selector))), "C: effective selector"
        if backend!="reference":
            check_batch(case,expansion,backend,engine)
        else:
            assert not expansion["native_batches"], "C: reference native claim"
    events=positional_events(row)
    spec.check_math(case,result)
    spec.check_prefix(case,result,spec.Observation(events,(),()))
    return {"scope":"actual local raw-hook/adapter/candidate/effect" if backend!="reference"
                    else "actual reference candidate/effect",
            "expansions":len(row["expansions"]),
            "native_calls":sum(len(e["native_batches"]) for e in row["expansions"]),
            "raw_operations":sum(len(b["raw"]) for e in row["expansions"] for b in e["native_batches"]),
            "returned_occurrences":sum(len(b["returned"]) for e in row["expansions"] for b in e["native_batches"]),
            "examined":result.examined_edges,"discoveries":len(result.hits),
            "stop":result.stop_reason}


def serial_row(row):
    # Keep actual ordered events and raw mappings, not object addresses or
    # inferred private queue transitions. The public result is checked above.
    return {k:v for k,v in row.items() if k!="result"}


CASES = (
    ("isolated",spec.motif("M1")),
    ("both_loops",spec.motif("M2",direction="both")),
    ("step_cap",spec.motif("M3",K=1)),
    ("visited_cap",spec.motif("M4",B=1)),
    ("incoming",spec.motif("M5",direction="incoming")),
    ("empty_selector",spec.motif("M5",direction="both",selector=())),
    ("diamond",spec.motif("M6")),
    ("depth_two",spec.motif("M8",depth=2)),
)


def test_pinned_observation_sources(record_testsuite_property):
    for path,sha in PINS.items():
        raw=(spec.ROOT/path).read_bytes()
        assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==sha
    emit(record_testsuite_property,"source_pins",{"blobs":PINS,
        "libraries":{name:version(name) for name in NATIVE},
        "scope":"test harness; source-bound, not adversarial attestation"})


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("label,case",CASES,ids=[label for label,_ in CASES])
def test_p6_forwarding_observer_noninterference(backend,label,case,record_testsuite_property):
    engine=make_engine(backend,spec.build_graph(case))
    baseline_before=snapshot(engine)
    original=call(engine,case)
    baseline_delta=delta(baseline_before,snapshot(engine))
    before=snapshot(engine)
    cap=Capture(engine,backend,label)
    with cap.installed():
        result=call(engine,case)
    actual_delta=delta(before,snapshot(engine))
    assert result==original and actual_delta==baseline_delta
    assert len(cap.calls)==1 and cap.parity_calls==int(backend!="reference")
    summary=check_capture(case,result,cap.calls[0],backend,engine,label+":0")
    if actual_delta is not None:
        assert actual_delta["native_adjacency_lookups"]==summary["native_calls"]
        assert actual_delta["native_edge_occurrences_read"]==summary["returned_occurrences"]
        assert actual_delta["queries_attempted"]==actual_delta["queries_succeeded"]==actual_delta["parity_verified_queries"]==1
        assert actual_delta["queries_failed"]==actual_delta["parity_failures"]==0
    emit(record_testsuite_property,"p6_"+backend+"_"+label,{
        "case":case.identity(),"pair_equal":True,"parity_calls":cap.parity_calls,
        "summary":summary,"delta":actual_delta,"trace":serial_row(cap.calls[0])})


def alias_graph():
    case=spec.Case("P5","alias",("a","b"),(("a","b","R",0),)*2,"a")
    graph=spec.build_graph(replace(case,edges=case.edges[:1]))
    graph.add_edge(graph.edges[0])
    assert len(graph.edges)==2 and graph.edges[0] is graph.edges[1]
    return case,graph


@pytest.mark.parametrize("backend",BACKENDS)
def test_p5_same_object_positions(backend,record_testsuite_property):
    case,graph=alias_graph()
    engine=make_engine(backend,graph)
    cap=Capture(engine,backend,"alias")
    with cap.installed():
        result=call(engine,case)
    expected=call(make_engine(backend,spec.build_graph(case)),case)
    assert result==expected and result.examined_edges==2 and len(result.evidence)==1
    spec.check_math(case,result)
    if backend=="reference":
        assert engine.graph.edges[0] is engine.graph.edges[1]
        with pytest.raises(ObservationUnavailable,match="ambiguous"):
            check_capture(case,result,cap.calls[0],backend,engine,"alias:0")
        disposition="inconclusive_exact_position"
    else:
        assert engine.graph is not graph and engine.graph.edges[0] is not engine.graph.edges[1]
        check_capture(case,result,cap.calls[0],backend,engine,"alias:0")
        disposition="owned_distinct_positions_correlated"
    emit(record_testsuite_property,"p5_alias_"+backend,{"disposition":disposition,
        "input_alias":True,"owned_alias":engine.graph.edges[0] is engine.graph.edges[1],
        "examined":result.examined_edges,"evidence":len(result.evidence),
        "trace":serial_row(cap.calls[0])})


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("label",("equal_payload","reverse_ties","both_endpoints"))
def test_p5_distinct_occurrence_controls(backend,label,record_testsuite_property):
    if label=="equal_payload":
        cases=(spec.Case("P5","equal",("a","b"),(("a","b","R",0),)*2,"a"),)
    elif label=="reverse_ties":
        cases=(spec.motif("M3"),spec.motif("M4"))
    else:
        cases=(spec.Case("P5","both",("a","b"),(("a","b","R",0),),"a",direction="both"),)
    outputs=[]
    for i,case in enumerate(cases):
        engine=make_engine(backend,spec.build_graph(case))
        cap=Capture(engine,backend,label+str(i))
        with cap.installed():
            result=call(engine,case)
        summary=check_capture(case,result,cap.calls[0],backend,engine,label+str(i)+":0")
        outputs.append((result,summary,serial_row(cap.calls[0])))
    if label=="equal_payload":
        assert outputs[0][0].examined_edges==2 and len(outputs[0][0].evidence)==1
    elif label=="reverse_ties":
        a,b=(o[0] for o in outputs)
        assert a.graph_fingerprint==b.graph_fingerprint and a.hits[0].path!=b.hits[0].path
    else:
        result=outputs[0][0]
        assert result.examined_edges==2 and tuple(s.traversed_from for s in result.steps)==("a","b")
    emit(record_testsuite_property,"p5_"+backend+"_"+label,{
        "walks":len(outputs),"summaries":[x[1] for x in outputs],"traces":[x[2] for x in outputs]})


def test_p5_reference_service_owned_alias(record_testsuite_property):
    case,graph=alias_graph()
    service=service_module.SemanticGraphAnalysisService(graph)
    engine=service.engine.traversal_engine
    assert engine.graph is not graph and engine.graph.edges[0] is not graph.edges[0]
    assert engine.graph.edges[0] is engine.graph.edges[1]
    cap=Capture(engine,"reference","owned-alias")
    with cap.installed():
        result=call(engine,case)
    assert result.examined_edges==2 and len(result.evidence)==1
    with pytest.raises(ObservationUnavailable,match="ambiguous"):
        check_capture(case,result,cap.calls[0],"reference",engine,"owned-alias:0")
    emit(record_testsuite_property,"p5_owned_alias",{"owned_copy":True,"alias_preserved":True,
        "position_disposition":"inconclusive","trace":serial_row(cap.calls[0])})


@pytest.mark.parametrize("backend",NATIVE)
@pytest.mark.parametrize("fault",("duplicate","missing"))
def test_p5_native_occurrence_fault(backend,fault,record_testsuite_property):
    case=spec.motif("M3")
    engine=make_engine(backend,spec.build_graph(case))
    actual=engine.adapter.iter_adjacent_edge_occurrences
    reached=[]
    def changed(node,direction):
        rows=list(actual(node,direction))
        if node=="a":
            reached.append(tuple(r.occurrence_id for r in rows))
            rows=rows+rows[:1] if fault=="duplicate" else rows[:-1]
        return iter(rows) if backend=="networkx" else tuple(rows)
    before=snapshot(engine)
    cap=Capture(engine,backend,fault)
    with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",changed):
        with cap.installed():
            with pytest.raises(projection_error(backend) if fault=="duplicate" else parity_error(backend)):
                call(engine,case)
    counts=delta(before,snapshot(engine))
    assert reached==[(0,1,2)] and counts["queries_failed"]==1 and counts["queries_succeeded"]==0
    assert counts["parity_verified_queries"]==0
    if fault=="duplicate":
        assert cap.calls[0]["end"]=="fault" and not cap.calls[0]["events"]
    else:
        # A local omission can produce a base result, but the outer native
        # wrapper refuses it after parity: do not call it successful publication.
        assert cap.calls[0]["end"]=="returned" and counts["parity_failures"]==1
        with pytest.raises(AssertionError,match="C: delivered"):
            check_capture(case,cap.calls[0]["result"],cap.calls[0],backend,engine,fault+":0")
    emit(record_testsuite_property,"p5_"+backend+"_"+fault,{
        "reached":reached,"outer":"failed","delta":counts,"trace":serial_row(cap.calls[0])})


@pytest.mark.parametrize("backend",NATIVE)
def test_p5_one_shot_selector_parity_preserved(backend,record_testsuite_property):
    case=spec.motif("M3")
    engine=make_engine(backend,spec.build_graph(case))
    cap=Capture(engine,backend,"one-shot")
    before=snapshot(engine)
    with cap.installed():
        with pytest.raises(parity_error(backend)):
            call(engine,case,relation_types=iter(("R",)))
    counts=delta(before,snapshot(engine))
    assert cap.calls[0]["end"]=="returned" and cap.parity_calls==1
    assert cap.calls[0]["selector_input"]=="unstable_iterator"
    assert cap.calls[0]["expansions"][0]["selector"]==("R",)
    assert counts["queries_failed"]==counts["parity_failures"]==1
    assert counts["queries_succeeded"]==counts["parity_verified_queries"]==0
    emit(record_testsuite_property,"p5_"+backend+"_one_shot",{
        "disposition":"legacy_F2i3B_failure_preserved","delta":counts,"trace":serial_row(cap.calls[0])})


@pytest.mark.parametrize("backend",BACKENDS)
@pytest.mark.parametrize("kind",("STRUCTURAL","DEPENDENCY","PATH","IMPACT"))
def test_p6_actual_service_consumers(backend,kind,record_testsuite_property):
    case=spec.Case("P6","service",("a","b","c","d"),
                   (("a","b","IMPORTS",0),("b","a","IMPORTS",0)),"a")
    graph=spec.build_graph(case)
    service=service_module.SemanticGraphAnalysisService(graph,traversal_backend=backend)
    engine=service.engine.traversal_engine
    qtype=getattr(queries.QueryType,kind)
    assert service.engine._analyzers[qtype].traversal is engine
    # Capture admitted stable selector from actual walk boundary separately
    # from candidate observations, including depth-zero/no candidate cases.
    requests=[]
    # Do not capture a pre-patch bound reference walk for reference backend:
    # instance wrapper dispatches through the currently installed class method.
    def requested_dynamic(*args,**kwargs):
        selector=kwargs.get("relation_types")
        assert selector is None or isinstance(selector,(list,tuple,set,frozenset))
        requests.append(replace(case,root=args[0] if args else kwargs["start_node"],
            direction=enum_value(kwargs.get("direction","outgoing")),
            selector=None if selector is None else tuple(sorted(selector)),
            depth=kwargs.get("max_depth",1),K=kwargs.get("max_steps"),B=kwargs.get("max_visited_nodes")))
        return type(engine).walk(engine,*args,**kwargs)
    label=backend+"-"+kind
    cap=Capture(engine,backend,label)
    with cap.installed(),patch.object(engine,"walk",requested_dynamic):
        report=service.analyze(queries.GraphQuery("f2k5b-"+kind,qtype,("a",),
                  {"target_entity":"b"} if kind=="PATH" else {}))
    expected=2 if kind=="IMPACT" else 1
    assert len(requests)==len(cap.calls)==expected
    assert cap.parity_calls==expected*int(backend!="reference")
    summaries=[check_capture(c,row["result"],row,backend,engine,f"{label}:{i}")
               for i,(c,row) in enumerate(zip(requests,cap.calls))]
    assert report.analysis_type.value==kind.lower() and report.evidence
    assert all(row["result"].graph_fingerprint==report.graph_fingerprint for row in cap.calls)
    assert service.memory.get(report.analysis_id)==report
    if kind=="PATH":
        assert report.discovered_entities==("b",) and report.metadata["path_length"]==1
    emit(record_testsuite_property,"p6_service_"+label,{"walks":expected,
        "status":report.status.value,"summaries":summaries,
        "traces":[serial_row(row) for row in cap.calls]})


@pytest.mark.parametrize("fault",(False,True),ids=("positive","missing"))
def test_p6_networkx_context_seam(fault,record_testsuite_property):
    case=spec.motif("M3")
    engine=make_engine("networkx",spec.build_graph(case))
    actual=engine.adapter.iter_adjacent_edge_occurrences
    calls=[]
    def observed(node,direction):
        rows=tuple(actual(node,direction))
        calls.append(tuple(record_value(r) for r in rows))
        return iter(rows[:-1] if fault else rows)
    before=snapshot(engine)
    with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",observed):
        if fault:
            with pytest.raises(nx.BackendParityError,match="context_adjacency_parity_mismatch"):
                engine.context_edges("a",direction="outgoing",relation_types={"R"},operation="f2k5b")
        else:
            edges=engine.context_edges("a",direction="outgoing",relation_types={"R"},operation="f2k5b")
            assert tuple(positions(engine.graph)[id(e)] for e in edges)==((0,),(1,),(2,))
    assert len(calls)==1 and tuple(r[0] for r in calls[0])==(0,1,2)
    counts=delta(before,snapshot(engine))
    context=engine._metrics["context_operation_telemetry"]["f2k5b"]
    assert counts["queries_attempted"]==0
    assert context["adjacency_queries_attempted"]==1
    assert context["adjacency_queries_failed"]==context["parity_failures"]==int(fault)
    assert context["adjacency_queries_succeeded"]==context["parity_verified"]==int(not fault)
    emit(record_testsuite_property,"p6_context_"+str(fault),{
        "normalized_adapter_return":calls,"outer_failed":fault,"context":context,"walk_delta":counts})


@pytest.mark.parametrize("backend",NATIVE)
@pytest.mark.parametrize("mode",("bypass","ignored_perturbed"))
def test_p7_actual_operation_counterexample(backend,mode,record_testsuite_property):
    case=spec.motif("M3")
    engine=make_engine(backend,spec.build_graph(case))
    original=call(engine,case)
    actual_local=engine.adapter.iter_adjacent_edge_occurrences
    def perturbed(node,direction):
        rows=tuple(actual_local(node,direction))
        if node=="a":
            rows=rows[:-1]
        return iter(rows) if backend=="networkx" else rows
    reached=[]
    def bypass(node,**kwargs):
        reached.append(node)
        if mode=="ignored_perturbed":
            # Actual native read returns perturbed records to the candidate
            # seam, but the deliberately incorrect variant discards them.
            tuple(engine.adapter.iter_adjacent_edge_occurrences(node,kwargs["direction"]))
        out,inc=walk.GraphTraversalEngine._build_adjacency(engine)
        return walk.GraphTraversalEngine._candidate_edges(engine,node,direction=kwargs["direction"],
                       relation_types=kwargs["relation_types"],outgoing=out,incoming=inc)
    cap=Capture(engine,backend,mode)
    with ExitStack() as stack:
        stack.enter_context(patch.object(engine,"_candidate_edges",bypass))
        if mode=="ignored_perturbed":
            stack.enter_context(patch.object(engine.adapter,"iter_adjacent_edge_occurrences",perturbed))
        stack.enter_context(cap.installed())
        result=call(engine,case)
    assert reached and result==original
    spec.check_math(case,result)
    spec.check_prefix(case,result,spec.Observation(positional_events(cap.calls[0]),(),()))
    with pytest.raises(AssertionError,match="C: missing|C: delivered"):
        check_capture(case,result,cap.calls[0],backend,engine,mode+":0")
    emit(record_testsuite_property,"p7_"+backend+"_"+mode,{
        "A":"accept","B":"accept","C":"reject","reached":reached,
        "trace":serial_row(cap.calls[0])})


@pytest.mark.parametrize("mode",("cross_walk","missing_end","missing_batch","wrong_mapping"))
def test_p7_capture_disposition(mode,record_testsuite_property):
    case=spec.motif("M3")
    engine=make_engine("networkx",spec.build_graph(case))
    cap=Capture(engine,"networkx","binding")
    with cap.installed():
        result=call(engine,case)
    row=cap.calls[0]
    check_capture(case,result,row,"networkx",engine,"binding:0")
    # Explicit offline observation corruptions, not native source mutations.
    from copy import deepcopy
    changed=deepcopy(serial_row(row))
    changed["result"]=result
    if mode=="cross_walk":
        changed["id"]="previous:0"
    elif mode=="missing_end":
        changed["end"]=None
    elif mode=="missing_batch":
        changed["expansions"][0]["native_batches"][0]["end"]=None
        changed["expansions"][0]["native_batches"][0]["returned"]=None
    else:
        batch=changed["expansions"][0]["native_batches"][0]
        records=batch["returned"]
        batch["returned"]=((records[0][0],*records[0][1:-1],("a","b",999)),*records[1:])
    disposition="inconclusive" if mode in ("missing_end","missing_batch") else "reject"
    error=ObservationUnavailable if disposition=="inconclusive" else AssertionError
    with pytest.raises(error,match="C:"):
        check_capture(case,result,changed,"networkx",engine,"binding:0")
    spec.check_math(case,result)
    spec.check_prefix(case,result,spec.Observation(positional_events(row),(),()))
    emit(record_testsuite_property,"p7_capture_"+mode,{"A":"accept","B":"accept",
        "C":disposition,"scope":"offline capture corruption"})
