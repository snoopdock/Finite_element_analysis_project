"""F2k.5c: source-local reached falsifiers and actual boundary failures.

No production edits. The actual class is temporarily patched with one
source-derived compiled method, using original defining globals plus a reach
marker. Independent A/B checks and scoped C hooks from .5a/.5b remain fixed.
"""
import ast
from contextlib import contextmanager
from dataclasses import replace
import difflib
import hashlib
import inspect
import sys
from unittest.mock import patch

import networkx
import pytest

import test_f2k5a_reference_qualification as spec
import test_f2k5b_occurrence_observation as obs

walk = spec.walk
ROOT = spec.ROOT
PATH = ROOT / "audit_engine/semantic_audit/graph/analysis/traversal.py"
BASE_BLOB = "76b32561681fbc2d65ede06e3d9a3fab984bda7c"
PINS = {
    **obs.PINS,
    "tests/structural_organization/test_f2k5b_occurrence_observation.py": "5b2bc5c4f373a48b759af2ea403957bed03ade32",
    "audit_engine/semantic_audit/graph/analysis/memory.py": "ae0977ccddbb861de731976eb3fe9f1589b68707",
    "audit_engine/semantic_audit/graph/analysis/results.py": "ddbfebe12ef4519afb25f17559ef6432862ccddc",
}


def emit(record,key,payload):
    record("f2k5c_"+key,spec.wire(payload))


def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def baseline_source():
    raw=PATH.read_bytes()
    assert blob(raw)==BASE_BLOB
    return raw.decode("utf-8")


# Each change is an exact, uniquely matched source block. The marker is
# deliberately situated at the changed transition, not just method entry.
VISITED_BLOCK = """                if max_visited_nodes is not None and len(visited) >= max_visited_nodes:
                    truncated = True
                    stop_reason = "max_visited_nodes"
                    stop = True
                    break

"""
LOOP_GUARD = """                if not (
                    direction is TraversalDirection.BOTH
                    and edge.source_id == node_id
                    and edge.target_id == node_id
                )
                and (relation_types is None or edge.relation_type in relation_types)"""
MUTATIONS = {
    "fifo_to_lifo": ("walk", (
        ("            current, depth, path = queue.popleft()",
         "            if len(queue) > 1:\n                _f2k5c_reach('fifo_to_lifo', tuple(item[0] for item in queue))\n            current, depth, path = queue.pop()"),
    )),
    "mark_on_pop": ("walk", (
        ("            current, depth, path = queue.popleft()",
         "            current, depth, path = queue.popleft()\n            visited.add(current)"),
        ("                visited.add(neighbor)",
         "                _f2k5c_reach('mark_on_pop', current, neighbor)"),
    )),
    "collapse_parallel": ("_candidate_edges", (
        ("        return candidates\n\n    def walk(",
         """        unique = {}
        for edge, neighbor in candidates:
            key = (neighbor, edge.relation_type, edge.source_id, edge.target_id)
            if key in unique:
                _f2k5c_reach('collapse_parallel', node_id, neighbor)
            unique.setdefault(key, (edge, neighbor))
        return list(unique.values())

    def walk("""),
    )),
    "duplicate_both_loop": ("_candidate_edges", (
        (LOOP_GUARD,
         """                if (not (
                    direction is TraversalDirection.BOTH
                    and edge.source_id == node_id
                    and edge.target_id == node_id
                ) or _f2k5c_reach('duplicate_both_loop', node_id))
                and (relation_types is None or edge.relation_type in relation_types)"""),
    )),
    "reverse_direction": ("walk", (
        ("                direction=direction,\n                relation_types=normalized_relations,",
         "                direction=_f2k5c_reverse(direction),\n                relation_types=normalized_relations,"),
    )),
    "step_off_by_one": ("walk", (
        ("                if max_steps is not None and examined_edges >= max_steps:",
         "                if max_steps is not None and examined_edges == max_steps:\n                    _f2k5c_reach('step_off_by_one', current, neighbor, examined_edges)\n                if max_steps is not None and examined_edges > max_steps:"),
    )),
    "visited_before_exam": ("walk", (
        (VISITED_BLOCK,""),
        ("                examined_edges += 1",
         """                if neighbor not in visited and max_visited_nodes is not None and len(visited) >= max_visited_nodes:
                    _f2k5c_reach('visited_before_exam', current, neighbor)
                    truncated = True
                    stop_reason = "max_visited_nodes"
                    stop = True
                    break
                examined_edges += 1"""),
    )),
    "false_exact_cap": ("walk", (
        ("        hits.sort(key=lambda hit: (hit.depth, hit.node_id))",
         """        if not truncated and max_steps is not None and examined_edges == max_steps:
            _f2k5c_reach('false_exact_cap', examined_edges)
            truncated = True
            stop_reason = "max_traversal_steps"
        hits.sort(key=lambda hit: (hit.depth, hit.node_id))"""),
    )),
}

CASES = {
    "fifo_to_lifo": spec.motif("M7"),
    "mark_on_pop": spec.motif("M6"),
    "collapse_parallel": spec.motif("M3"),
    "duplicate_both_loop": spec.motif("M2",direction="both"),
    "reverse_direction": spec.motif("M5"),
    "step_off_by_one": spec.motif("M3",K=1),
    "visited_before_exam": spec.motif("M4",B=1),
    "false_exact_cap": spec.Case("P8","exact",("a","b"),(("a","b","R",0),),"a",K=1),
}

A_REJECT = {"fifo_to_lifo","mark_on_pop","reverse_direction"}


def compile_variant(method,changes,label):
    original=baseline_source()
    modified=original
    locations=[]
    for old,new in changes:
        assert modified.count(old)==1, (label,old)
        # Exact source line in the progressively edited module.
        locations.append({"line":modified[:modified.index(old)].count("\n")+1,
                          "before":old,"after":new})
        modified=modified.replace(old,new,1)
    assert modified!=original
    original_ast=ast.parse(original)
    modified_ast=ast.parse(modified)
    original_class=next(n for n in original_ast.body if isinstance(n,ast.ClassDef)
                        and n.name=="GraphTraversalEngine")
    modified_class=next(n for n in modified_ast.body if isinstance(n,ast.ClassDef)
                        and n.name=="GraphTraversalEngine")
    original_methods={n.name:ast.dump(n,include_attributes=False)
                      for n in original_class.body if isinstance(n,ast.FunctionDef)}
    modified_methods={n.name:ast.dump(n,include_attributes=False)
                      for n in modified_class.body if isinstance(n,ast.FunctionDef)}
    assert original_methods.keys()==modified_methods.keys()
    assert {n for n in original_methods if original_methods[n]!=modified_methods[n]}=={method}
    # Ensure no other AST changes outside the one method.
    old_method=next(n for n in original_class.body if isinstance(n,ast.FunctionDef) and n.name==method)
    new_method=next(n for n in modified_class.body if isinstance(n,ast.FunctionDef) and n.name==method)
    original_class.body.remove(old_method)
    modified_class.body.remove(new_method)
    assert ast.dump(original_ast,include_attributes=False)==ast.dump(modified_ast,include_attributes=False)
    future=next(n for n in modified_ast.body if isinstance(n,ast.ImportFrom) and n.module=="__future__")
    namespace=dict(vars(walk))
    reached=[]
    def marker(name,*values):
        reached.append((name,*values))
        return True
    def reverse(direction):
        marker("reverse_direction",direction.value)
        return {"outgoing":walk.TraversalDirection.INCOMING,
                "incoming":walk.TraversalDirection.OUTGOING,
                "both":walk.TraversalDirection.BOTH}[direction.value]
    namespace.update(_f2k5c_reach=marker,_f2k5c_reverse=reverse,
                     _f2k5c_edge_id=walk.EvidenceRecord.from_edge.__func__.__globals__["edge_fingerprint"])
    filename=f"<f2k5c:{label}>"
    module=ast.Module(body=[future,new_method],type_ignores=[])
    exec(compile(module,filename,"exec"),namespace)
    variant=namespace[method]
    assert variant.__code__.co_filename==filename
    return variant,reached,{
        "base_blob":BASE_BLOB,"variant_blob":blob(modified.encode("utf-8")),
        "variant_sha256":sha(modified.encode("utf-8")),"method":method,
        "locations":locations,
        "diff":"".join(difflib.unified_diff(original.splitlines(True),modified.splitlines(True),
                              fromfile="pinned/traversal.py",tofile=f"test-only/{label}/traversal.py")),
        "scope":"one method compiled from exact source variant; original defining globals copied",
    }


def classify_a(case,result):
    try:
        scope=spec.check_math(case,result)
        return ("accept",scope)
    except AssertionError as exc:
        assert str(exc).startswith("A:"), str(exc)
        return ("reject",str(exc))


def reject_b(case,result,trace):
    with pytest.raises(AssertionError,match=r"^B:") as error:
        spec.check_prefix(case,result,trace)
    return str(error.value)


def summary(result):
    return {"hits":[h.to_dict() for h in result.hits],
            "steps":[s.to_dict() for s in result.steps],
            "examined":result.examined_edges,"stop":result.stop_reason,
            "truncated":result.truncated}


def test_p8_source_pins_and_dependency_inventory(record_testsuite_property):
    for path,digest in PINS.items():
        raw=(ROOT/path).read_bytes()
        assert blob(raw)==digest, path
    assert inspect.getsourcefile(walk.GraphTraversalEngine)==str(PATH)
    assert set(MUTATIONS)==set(CASES) and len(MUTATIONS)==8
    emit(record_testsuite_property,"dependency_inventory",{
        "pins":PINS,
        "A":"independent set-image support and shortest path predicates",
        "B":"independent layer-batch positional prefix, actual candidate/effect observations",
        "C":"actual source-bound local adapter and raw-hook correspondence",
        "shared":["Python interpreter","pytest","case/contract definitions",
                  "observer harness and public result fields","JSON/hash primitives"],
        "limits":["not exhaustive source mutation space","not hostile-runtime attestation",
                  "no private phase observation except named fault probes",
                  "no new mathematical proof of implementation"],
    })


@pytest.mark.parametrize("name",tuple(MUTATIONS))
def test_p8_reached_source_mutation(name,record_testsuite_property):
    case=CASES[name]
    good,good_trace,scope=spec.qualify(case)
    method,changes=MUTATIONS[name]
    variant,reached,provenance=compile_variant(method,changes,name)
    actual=getattr(walk.GraphTraversalEngine,method)
    assert not reached
    with patch.object(walk.GraphTraversalEngine,method,variant):
        bad,bad_trace=spec.observe(case)
    assert getattr(walk.GraphTraversalEngine,method) is actual
    # Setup failure, arbitrary exception, or no changed result cannot count.
    assert reached and all(e[0]==name for e in reached)
    assert bad!=good and isinstance(bad,walk.TraversalResult)
    a=classify_a(case,bad)
    assert a[0]==("reject" if name in A_REJECT else "accept"), a
    b=reject_b(case,bad,bad_trace)
    if name=="fifo_to_lifo":
        assert {h.node_id:h.depth for h in bad.hits}["d"]==3
        assert {h.node_id:h.depth for h in good.hits}["d"]==2
    elif name=="mark_on_pop":
        assert sum(h.node_id=="d" for h in bad.hits)==2
    elif name=="collapse_parallel":
        assert good.examined_edges==4 and bad.examined_edges==2
    elif name=="duplicate_both_loop":
        assert good.examined_edges==4 and bad.examined_edges==6
    elif name=="reverse_direction":
        assert "c" in good.visited_nodes and "c" not in bad.visited_nodes
    elif name=="step_off_by_one":
        assert good.examined_edges==1 and bad.examined_edges==2
    elif name=="visited_before_exam":
        assert good.examined_edges==1 and bad.examined_edges==0
        assert good.stop_reason==bad.stop_reason=="max_visited_nodes"
    else:
        assert good.examined_edges==bad.examined_edges==1
        assert not good.truncated and bad.truncated and bad.stop_reason=="max_traversal_steps"
    # Restore and re-run the original, checking against both independent predicates.
    restored,restored_trace,_=spec.qualify(case)
    assert restored==good and restored_trace==good_trace
    emit(record_testsuite_property,"mutation_"+name,{
        "case":case.identity(),"provenance":provenance,"reach":reached,
        "original_A":scope,"original_B":"accept","mutant_A":a,
        "mutant_B":["reject",b],"original":summary(good),"mutant":summary(bad),
        "original_events":good_trace.events,"mutant_events":bad_trace.events,
        "restored_equal":True,"classification":"reached_non_equivalent_killed"})


class BoundaryFault(RuntimeError):
    """Deliberate synchronous test-boundary fault."""


def fault_state():
    """Observe private local state only at the named synchronous fault hook.

    Frame walking is test instrumentation, not a production witness API.
    Locate the actual selected method frame, never invent a state from output.
    """
    frame=sys._getframe(1)
    try:
        while frame is not None:
            local=frame.f_locals
            if frame.f_code.co_name=="walk" and "examined_edges" in local and "steps" in local:
                return {"examined":local["examined_edges"],"steps":len(local["steps"]),
                        "hits":len(local["hits"]),"stop":local["stop_reason"],
                        "visited":sorted(local["visited"]),
                        "source":frame.f_code.co_filename}
            frame=frame.f_back
        raise AssertionError("actual computational frame not reached")
    finally:
        del frame


def no_native_success(counts):
    assert counts["queries_attempted"]==counts["queries_failed"]==1
    assert counts["queries_succeeded"]==0 and counts["parity_failures"]==0


@pytest.mark.parametrize("backend",obs.NATIVE)
def test_p8_native_retrieval_fault(backend,record_testsuite_property):
    case=spec.motif("M3")
    engine=obs.make_engine(backend,spec.build_graph(case))
    baseline=obs.call(engine,case)
    cap=obs.Capture(engine,backend,"native-fault")
    reached=[]
    def fail(node,direction):
        reached.append((node,obs.enum_value(direction)))
        raise BoundaryFault("native_retrieval_sentinel")
    before=obs.snapshot(engine)
    with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",fail),cap.installed():
        with pytest.raises(BoundaryFault,match="^native_retrieval_sentinel$"):
            obs.call(engine,case)
    row=cap.calls[0]
    assert reached==[("a","outgoing")] and row["end"]=="fault"
    assert row["error"]==("BoundaryFault","native_retrieval_sentinel")
    assert len(row["expansions"])==1 and row["events"]==[]
    assert row["expansions"][0]["candidates"] is None
    batch=row["expansions"][0]["native_batches"][0]
    assert batch["end"]=="fault" and batch["returned"] is None
    counts=obs.delta(before,obs.snapshot(engine))
    no_native_success(counts)
    assert counts["native_adjacency_lookups"]==1 and counts["native_edge_occurrences_read"]==0
    assert counts["parity_verified_queries"]==cap.parity_calls==0
    assert obs.call(engine,case)==baseline
    emit(record_testsuite_property,"fault_native_"+backend,{
        "reached":reached,"phase":"local retrieval before candidate return",
        "outer":"fault","delta":counts,"trace":obs.serial_row(row),"restored_equal":True})


@pytest.mark.parametrize("backend",obs.BACKENDS)
def test_p8_synchronous_effect_fault(backend,record_testsuite_property):
    case=spec.motif("M4",B=1)
    engine=obs.make_engine(backend,spec.build_graph(case))
    baseline=obs.call(engine,case)
    cap=obs.Capture(engine,backend,"effect-fault")
    reached=[]
    def fail(cls,edge):
        reached.append({"position":cap.positions[id(edge)],"state":fault_state()})
        raise BoundaryFault("evidence_projection_sentinel")
    before=obs.snapshot(engine)
    with patch.object(walk.EvidenceRecord,"from_edge",classmethod(fail)),cap.installed():
        with pytest.raises(BoundaryFault,match="^evidence_projection_sentinel$"):
            obs.call(engine,case)
    row=cap.calls[0]
    assert len(reached)==1 and reached[0]["position"]==(0,)
    state=reached[0]["state"]
    assert (state["examined"],state["steps"],state["hits"],state["stop"],state["visited"])==(1,0,0,None,["a"])
    assert row["end"]=="fault" and row["error"]==("BoundaryFault","evidence_projection_sentinel")
    assert len(row["events"])==1 and row["events"][0][0]=="candidates"
    counts=obs.delta(before,obs.snapshot(engine))
    if counts is not None:
        no_native_success(counts)
        assert counts["parity_verified_queries"]==cap.parity_calls==0
        assert counts["native_adjacency_lookups"]==1 and counts["native_edge_occurrences_read"]==3
    assert obs.call(engine,case)==baseline
    emit(record_testsuite_property,"fault_effect_"+backend,{
        "reached":reached,"phase":"exam increment before synchronous effect; no appended step or cap refusal",
        "outer":"fault","delta":counts,"trace":obs.serial_row(row),"restored_equal":True})


def test_p8_reference_final_fingerprint_fault(record_testsuite_property):
    case=spec.motif("M3")
    engine=obs.make_engine("reference",spec.build_graph(case))
    baseline=obs.call(engine,case)
    cap=obs.Capture(engine,"reference","fingerprint-fault")
    reached=[]
    def fail(graph):
        assert graph is engine.graph
        reached.append(fault_state())
        raise BoundaryFault("final_graph_fingerprint_sentinel")
    with patch.object(walk,"graph_fingerprint",fail),cap.installed():
        with pytest.raises(BoundaryFault,match="^final_graph_fingerprint_sentinel$"):
            obs.call(engine,case)
    row=cap.calls[0]
    assert len(reached)==1 and row["end"]=="fault"
    assert row["error"]==("BoundaryFault","final_graph_fingerprint_sentinel")
    assert reached[0]["examined"]==reached[0]["steps"]==baseline.examined_edges==4
    assert reached[0]["hits"]==len(baseline.hits)==2
    assert obs.positional_events(row)==spec.prefix_spec(case)[0]
    assert "result" not in row and obs.call(engine,case)==baseline
    emit(record_testsuite_property,"fault_final_reference",{
        "phase":"final fingerprint after computation before result construction",
        "reached":reached,"trace":obs.serial_row(row),"outer":"fault","restored_equal":True})


@pytest.mark.parametrize("backend",obs.NATIVE)
def test_p8_native_final_integrity_refusal(backend,record_testsuite_property):
    case=spec.motif("M3")
    graph=spec.build_graph(case)
    engine=obs.make_engine(backend,graph)
    baseline=obs.call(engine,case)
    cap=obs.Capture(engine,backend,"integrity-fault")
    actual=engine._assert_source_unchanged
    final=("canonical_graph_changed_after_networkx_query" if backend=="networkx"
           else "canonical_graph_changed_after_native_query")
    reached=[]
    def perturb(boundary):
        if boundary==final:
            reached.append(boundary)
            # Actual caller graph mutation, actual final integrity check.
            graph.edges[0].attributes["variant"]=99
        return actual(boundary)
    before=obs.snapshot(engine)
    try:
        with patch.object(engine,"_assert_source_unchanged",perturb),cap.installed():
            with pytest.raises(obs.projection_error(backend),match="^"+final+"$"):
                obs.call(engine,case)
        row=cap.calls[0]
        assert reached==[final] and row["end"]=="returned" and row["result"]==baseline
        assert cap.parity_calls==1
        counts=obs.delta(before,obs.snapshot(engine))
        no_native_success(counts)
        # Parity verified is legitimately incremented BEFORE post-integrity
        # rejection. Never reinterpret it as a successful outer query.
        assert counts["parity_verified_queries"]==1
    finally:
        graph.edges[0].attributes["variant"]=0
    assert obs.call(engine,case)==baseline
    emit(record_testsuite_property,"fault_final_"+backend,{
        "phase":"final integrity after base return and parity, before outer success",
        "reached":reached,"trace":obs.serial_row(row),"outer":"refused",
        "delta":counts,"restored_equal":True})


def test_p8_actual_service_publication_collision(record_testsuite_property):
    case=spec.Case("P8","publish",("a","b"),(("a","b","IMPORTS",0),),"a")
    graph=spec.build_graph(case)
    query=obs.queries.GraphQuery("f2k5c-publication",obs.queries.QueryType.STRUCTURAL,("a",),{})
    service=obs.service_module.SemanticGraphAnalysisService(graph)
    result=service.analyze(query)
    assert service.memory.get(result.analysis_id)==result
    conflict=replace(result,metadata={**result.metadata,"f2k5c_conflicting_record":True})
    target=obs.service_module.SemanticGraphAnalysisService(graph)
    target.memory.record(conflict)
    assert len(target.memory)==1
    engine=target.engine.traversal_engine
    cap=obs.Capture(engine,"reference","publish-fault")
    actual=target.memory.record
    reached=[]
    def record_attempt(candidate):
        reached.append(candidate)
        return actual(candidate)
    with patch.object(target.memory,"record",record_attempt),cap.installed():
        with pytest.raises(ValueError,match=r"^Analysis identity collision with different content:"):
            target.analyze(query)
    assert len(reached)==1 and reached[0].analysis_id==conflict.analysis_id
    assert reached[0].to_dict()==result.to_dict() and reached[0].to_dict()!=conflict.to_dict()
    assert len(cap.calls)==1 and cap.calls[0]["end"]=="returned"
    assert target.memory.get(conflict.analysis_id)==conflict and len(target.memory)==1
    emit(record_testsuite_property,"fault_publication",{
        "phase":"actual memory.record collision after completed analysis",
        "attempt_id":reached[0].analysis_id,"outer":"refused","exception":"ValueError",
        "existing_record_preserved":True,"trace":obs.serial_row(cap.calls[0])})


LATE_PROJECTION = (
    ("        evidence_by_id: dict[str, EvidenceRecord] = {}",
     "        evidence_by_id: dict[str, EvidenceRecord] = {}\n        deferred_edges = []"),
    ("                evidence = EvidenceRecord.from_edge(edge)\n                evidence_by_id[evidence.evidence_id] = evidence",
     "                deferred_edges.append(edge)\n                projected_id = _f2k5c_edge_id(edge)"),
    ("                    evidence_id=evidence.evidence_id,",
     "                    evidence_id=projected_id,"),
    ("        hits.sort(key=lambda hit: (hit.depth, hit.node_id))",
     """        _f2k5c_reach('late_projection', examined_edges, len(steps), len(hits), stop_reason)
        for edge in deferred_edges:
            evidence = EvidenceRecord.from_edge(edge)
            evidence_by_id[evidence.evidence_id] = evidence
        hits.sort(key=lambda hit: (hit.depth, hit.node_id))"""),
)


@pytest.mark.parametrize("B",(None,1),ids=("unbounded","full_visited"))
def test_alt_c_late_projection_exclusion(B,record_testsuite_property):
    # First examination raises; second eligible candidate exists.
    case=spec.Case("exclusion","late",("a","b","c"),
                   (("a","b","R",0),("a","c","R",0)),"a",B=B)
    good,_,_=spec.qualify(case)
    variant,reached,provenance=compile_variant("walk",LATE_PROJECTION,"late_projection")
    # Total effects on this finite fixture can preserve the public result.
    # This is NOT a general equivalence claim for effectful clients.
    with patch.object(walk.GraphTraversalEngine,"walk",variant):
        total=obs.call(obs.make_engine("reference",spec.build_graph(case)),case)
    assert total==good
    total_reach=tuple(reached)
    reached.clear()
    def probe(method,label):
        engine=obs.make_engine("reference",spec.build_graph(case))
        cap=obs.Capture(engine,"reference",label)
        effect=[]
        def fail(cls,edge):
            effect.append({"position":cap.positions[id(edge)],"state":fault_state()})
            raise BoundaryFault("late_effect_sentinel")
        with patch.object(walk.GraphTraversalEngine,"walk",method),patch.object(
                walk.EvidenceRecord,"from_edge",classmethod(fail)),cap.installed():
            with pytest.raises(BoundaryFault,match="^late_effect_sentinel$"):
                obs.call(engine,case)
        assert len(effect)==1 and effect[0]["position"]==(0,)
        assert cap.calls[0]["end"]=="fault" and "result" not in cap.calls[0]
        return effect[0]["state"],obs.serial_row(cap.calls[0])
    old,old_trace=probe(walk.GraphTraversalEngine.walk,"original")
    late,late_trace=probe(variant,"late")
    assert (old["examined"],old["steps"],old["hits"],old["stop"])==(1,0,0,None)
    expected=(2,2,2,None) if B is None else (1,1,0,"max_visited_nodes")
    assert (late["examined"],late["steps"],late["hits"],late["stop"])==expected
    assert reached==[("late_projection",*expected)]
    assert old_trace["events"]!=late_trace["events"] if B is None else old["steps"]!=late["steps"]
    emit(record_testsuite_property,"exclusion_C_"+str(B),{
        "case":case.identity(),"provenance":provenance,"total_effect_result_equal":True,
        "total_reach":total_reach,"fault_reach":reached,"original_state":old,
        "late_state":late,"original_trace":old_trace,"late_trace":late_trace,
        "disposition":"incompatible_with_synchronous_effect_phase"})


def test_alt_d_actual_networkx_tree_only_exclusion(record_testsuite_property):
    # Real MultiDiGraph has a loop, parallel edges, and a non-tree edge.
    case=spec.Case("exclusion","tree",("a","b","c"),
                   (("a","a","R",0),("a","b","R",0),("a","b","R",1),
                    ("a","c","R",0),("b","c","R",0)),"a")
    engine=obs.make_engine("networkx",spec.build_graph(case))
    cap=obs.Capture(engine,"networkx","tree-baseline")
    with cap.installed():
        baseline=obs.call(engine,case)
    obs.check_capture(case,baseline,cap.calls[0],"networkx",engine,"tree-baseline:0")
    native=engine.native_graph
    assert isinstance(native,networkx.MultiDiGraph) and native.number_of_edges()==5
    # Invoke actual library traversal on the existing native graph, not a
    # simulated tree. Derive only what its public tree edges establish.
    tree=tuple(networkx.bfs_edges(native,case.root))
    assert tree==(("a","b"),("a","c"))
    depths={case.root:0}
    for u,v in tree:
        assert u in depths and v not in depths
        depths[v]=depths[u]+1
    assert depths==spec.support_distances(case)
    assert baseline.examined_edges==5 and len(tree)==2
    # Tree-prefix is not examination-prefix. First examined occurrence is
    # a self-loop, so K=1 yields no discovery in the legacy walk.
    bounded=replace(case,K=1)
    bounded_result=obs.call(engine,bounded)
    spec.check_math(bounded,bounded_result)
    assert bounded_result.truncated and bounded_result.examined_edges==1
    assert bounded_result.hits==() and bounded_result.steps[0].traversed_to=="a"
    assert tree[0]==("a","b")
    emit(record_testsuite_property,"exclusion_D",{
        "native_library":"networkx","version":networkx.__version__,
        "native_operation":"bfs_edges(actual MultiDiGraph, root)",
        "case":case.identity(),"tree":tree,"support_distances":depths,
        "legacy":summary(baseline),"legacy_K1":summary(bounded_result),
        "tree_prefix_K1":tree[:1],"disposition":"tree_only_not_legacy_occurrence_prefix"})
