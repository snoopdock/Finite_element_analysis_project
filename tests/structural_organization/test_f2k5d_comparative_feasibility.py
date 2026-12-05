"""F2k.5d: source-bound B/E feasibility through the actual Audit call paths.

The neutral module is test-only. Exact source variants replace selected
methods on the real classes for a bounded synchronous context. The same
production admission, adapter reads, consumer evidence, publication and
parity wrappers execute. No new runtime or public API is installed.
"""
import ast
from contextlib import ExitStack, contextmanager
from dataclasses import replace
from functools import wraps
import difflib
import importlib
import json
from pathlib import Path
import subprocess
import sys
from types import FunctionType
from unittest.mock import patch

import pytest

import _f2k5d_neutral_prototype as neutral
import test_f2k5a_reference_qualification as spec
import test_f2k5b_occurrence_observation as obs
import test_f2k5c_mutation_and_exclusion as mut
import test_f2k1_traversal_boundary as legacy
import test_f2i3a_selector_extraction as selectors
import test_f2i1_shared_walk_admission as admission

ROOT=spec.ROOT
walk=spec.walk
ARCHITECTURES=("B","E")
REFERENCE="audit_engine/semantic_audit/graph/analysis/traversal.py"
NETWORKX="audit_engine/semantic_audit/graph/backend/networkx_traversal.py"
ADAPTER="audit_engine/semantic_audit/graph/backend/adapter_traversal.py"
NEUTRAL="tests/structural_organization/_f2k5d_neutral_prototype.py"
PINS={
    **mut.PINS,
    "tests/structural_organization/test_f2k5c_mutation_and_exclusion.py":"863b41b08397dadd145119a8f45e5e07f4f091d1",
    "tests/structural_organization/test_f2k1_traversal_boundary.py":"cd94d74100ddd937689e1f83e53a563a7ab6b670",
    "tests/structural_organization/test_f2i3a_selector_extraction.py":"d6a42f4eec9ef76f3ac88bbe2d17b90566c168be",
    "audit_engine/semantic_audit/graph/analysis/serialization.py":"7c260855ce25be31faa6d24498a47e9a24181ccd",
    "audit_engine/semantic_audit/evolution/replay.py":"eb0728eb67e8ff1a7c1831d7076e65bc3a61602e",
}
CLASSES={
    REFERENCE:(walk,walk.GraphTraversalEngine,("_build_adjacency","_candidate_edges","walk")),
    NETWORKX:(obs.nx,obs.nx.NetworkXGraphTraversalEngine,("_candidate_edges",)),
    ADAPTER:(obs.ad,obs.ad.NativeAdapterGraphTraversalEngine,("_build_adjacency","_candidate_edges")),
}
ORIGINALS={p:(ROOT/p).read_bytes().decode("utf-8") for p in CLASSES}


def exact(source,old,new):
    assert source.count(old)==1, old
    return source.replace(old,new,1)


REF_CANDIDATES = """        candidates: list[tuple[SemanticEdge, str]] = []
        if direction in (TraversalDirection.OUTGOING, TraversalDirection.BOTH):
            candidates.extend((edge, edge.target_id) for edge in outgoing.get(node_id, [])
                              if relation_types is None or edge.relation_type in relation_types)
        if direction in (TraversalDirection.INCOMING, TraversalDirection.BOTH):
            candidates.extend(
                (edge, edge.source_id)
                for edge in incoming.get(node_id, [])
                if not (
                    direction is TraversalDirection.BOTH
                    and edge.source_id == node_id
                    and edge.target_id == node_id
                )
                and (relation_types is None or edge.relation_type in relation_types)
            )"""
TOKEN_CANDIDATES = """        candidates = _f2k5d_neutral.IndexedRows()
        if direction in (TraversalDirection.OUTGOING, TraversalDirection.BOTH):
            rows = outgoing.get(node_id, [])
            for index, edge in enumerate(rows):
                if relation_types is None or edge.relation_type in relation_types:
                    candidates.append_indexed((edge, edge.target_id), _f2k5d_neutral.token_at(rows, index))
        if direction in (TraversalDirection.INCOMING, TraversalDirection.BOTH):
            rows = incoming.get(node_id, [])
            for index, edge in enumerate(rows):
                if direction is TraversalDirection.BOTH and edge.source_id == node_id and edge.target_id == node_id:
                    continue
                if relation_types is None or edge.relation_type in relation_types:
                    candidates.append_indexed((edge, edge.source_id), _f2k5d_neutral.token_at(rows, index))"""
DRIVER_B = """        state = _f2k5d_neutral.drive(start_node,max_depth,max_steps,max_visited_nodes,provider,project)
"""
DRIVER_E = """        state = _f2k5d_neutral.State(start_node,max_depth,max_steps,max_visited_nodes)
        while (expansion := state.next_expansion()) is not None:
            current,_ = expansion
            rows = provider(current)
            for index,(edge,neighbor) in enumerate(rows):
                pending = state.begin(_f2k5d_neutral.token_at(rows,index),neighbor)
                if pending is None:
                    break
                state.commit(project(pending,edge))
                if state.stopped:
                    break
        state.finish()
"""
WALK_PREFIX = """        evidence_by_id: dict[str, EvidenceRecord] = {}

        def provider(current):
            return self._candidate_edges(
                current,
                direction=direction,
                relation_types=normalized_relations,
                outgoing=outgoing,
                incoming=incoming,
            )

        def project(pending,edge):
            evidence = EvidenceRecord.from_edge(edge)
            evidence_by_id[evidence.evidence_id] = evidence
            return TraversalStep(
                source_id=edge.source_id,
                target_id=edge.target_id,
                relation_type=edge.relation_type,
                traversed_from=pending.current,
                traversed_to=pending.neighbor,
                evidence_id=evidence.evidence_id,
                depth=pending.depth,
            )

"""
WALK_SUFFIX = """        hits = tuple(TraversalHit(node_id=hit.node,depth=hit.depth,
                      path=tuple(exam.value for exam in hit.path)) for hit in state.hits)
        steps = tuple(exam.value for exam in state.steps)
        evidence = tuple(
            evidence_by_id[key]
            for key in sorted(evidence_by_id)
        )

        return TraversalResult(
            start_node=start_node,
            direction=direction,
            graph_fingerprint=graph_fingerprint(self.graph),
            hits=hits,
            steps=steps,
            evidence=evidence,
            truncated=state.stopped,
            stop_reason=state.stop_reason,
            examined_edges=state.examined,
        )
"""


def variants(architecture):
    assert architecture in ARCHITECTURES
    ref=ORIGINALS[REFERENCE]
    ref=exact(ref,"        for edge in self.graph.edges:\n"
                  "            outgoing.setdefault(edge.source_id, []).append(edge)\n"
                  "            incoming.setdefault(edge.target_id, []).append(edge)",
                  "        for occurrence, edge in enumerate(self.graph.edges):\n"
                  "            outgoing.setdefault(edge.source_id, _f2k5d_neutral.IndexedRows()).append_indexed(edge, occurrence)\n"
                  "            incoming.setdefault(edge.target_id, _f2k5d_neutral.IndexedRows()).append_indexed(edge, occurrence)")
    ref=exact(ref,REF_CANDIDATES,TOKEN_CANDIDATES)
    cut="        queue = deque([(start_node, 0, tuple())])"
    assert ref.count(cut)==1 and ref.rstrip().endswith("examined_edges=examined_edges,\n        )")
    admission,old_loop=ref.split(cut)
    assert admission.endswith("        normalized_relations = prepare_relation_types(relation_types)\n\n")
    ref=admission+WALK_PREFIX+(DRIVER_B if architecture=="B" else DRIVER_E)+WALK_SUFFIX

    nx=exact(ORIGINALS[NETWORKX],"        candidates: list[tuple[SemanticEdge, str]] = []",
                               "        candidates = _f2k5d_neutral.IndexedRows()")
    nx=exact(nx,"            candidates.append((edge, neighbor))",
                "            candidates.append_indexed((edge, neighbor), occurrence)")
    ad=exact(ORIGINALS[ADAPTER],"        candidates = []",
                                "        candidates = _f2k5d_neutral.IndexedRows()")
    ad=exact(ad,"            candidates.append((edge, neighbor))",
                "            candidates.append_indexed((edge, neighbor), occurrence)")
    ad=exact(ad,"        outgoing = defaultdict(list) if not self._uses_native_local_adjacency else None\n"
                "        incoming = defaultdict(list) if not self._uses_native_local_adjacency else None",
                "        outgoing = defaultdict(_f2k5d_neutral.IndexedRows) if not self._uses_native_local_adjacency else None\n"
                "        incoming = defaultdict(_f2k5d_neutral.IndexedRows) if not self._uses_native_local_adjacency else None")
    ad=exact(ad,"                outgoing[edge.source_id].append(edge)\n"
                "                incoming[edge.target_id].append(edge)",
                "                outgoing[edge.source_id].append_indexed(edge, occurrence)\n"
                "                incoming[edge.target_id].append_indexed(edge, occurrence)")
    return {REFERENCE:ref,NETWORKX:nx,ADAPTER:ad}


def class_node(source,name):
    tree=ast.parse(source)
    return tree,next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==name)


def method_node(node,name):
    return next(n for n in node.body if isinstance(n,ast.FunctionDef) and n.name==name)


def verify_edit_scope(path,source):
    module,cls,methods=CLASSES[path]
    before,old=class_node(ORIGINALS[path],cls.__name__)
    after,new=class_node(source,cls.__name__)
    for name in methods:
        a,b=method_node(old,name),method_node(new,name)
        assert ast.dump(a,include_attributes=False)!=ast.dump(b,include_attributes=False)
        assert ast.dump(a.args,include_attributes=False)==ast.dump(b.args,include_attributes=False)
        if path==REFERENCE and name=="walk":
            def admitted(n):
                index=next(i for i,stmt in enumerate(n.body) if isinstance(stmt,ast.Assign)
                    and any(isinstance(t,ast.Name) and t.id=="normalized_relations" for t in stmt.targets))
                return ast.dump(ast.Module(body=n.body[:index+1],type_ignores=[]),include_attributes=False)
            assert admitted(a)==admitted(b), "G0: unchanged admission prefix"
        old.body.remove(a)
        new.body.remove(b)
    assert ast.dump(before,include_attributes=False)==ast.dump(after,include_attributes=False),path


def compile_method(source,cls,method,module,label,extra=None):
    """Compile method under the real class's __class__ cell for zero-arg super.

    No replacement class or alternate service. The real class/instance and
    its inherited outer native walk methods remain the call paths.
    """
    parsed,node=class_node(source,cls.__name__)
    selected=method_node(node,method)
    factory=ast.parse("def _factory(__class__):\n    pass\n").body[0]
    factory.body=[selected,ast.Return(value=ast.Name(id=method,ctx=ast.Load()))]
    future=[n for n in parsed.body if isinstance(n,ast.ImportFrom) and n.module=="__future__"]
    compiled=ast.fix_missing_locations(ast.Module(body=[*future,factory],type_ignores=[]))
    namespace=dict(vars(module))
    namespace["_f2k5d_neutral"]=neutral
    if extra:
        namespace.update(extra)
    filename=f"<f2k5d:{label}:{cls.__name__}:{method}>"
    exec(compile(compiled,filename,"exec"),namespace)
    actual=namespace["_factory"](cls)
    assert actual.__code__.co_filename==filename
    if any(isinstance(n,ast.Name) and n.id=="super" for n in ast.walk(selected)):
        assert "__class__" in actual.__code__.co_freevars, "cooperative super binding"
    if "__class__" in actual.__code__.co_freevars:
        assert actual.__closure__[actual.__code__.co_freevars.index("__class__")].cell_contents is cls
    if extra is None:
        # Keep real defining globals so later admission/fault observers patch
        # the same lookup sites as the original production method.
        rebound=FunctionType(actual.__code__,vars(module),actual.__name__,actual.__defaults__,actual.__closure__)
        rebound.__kwdefaults__=actual.__kwdefaults__
        rebound.__annotations__=actual.__annotations__
        rebound.__qualname__=cls.__qualname__+"."+method
        actual=rebound
    return actual


def provenance(architecture,sources):
    rows={}
    for path,source in sources.items():
        verify_edit_scope(path,source)
        original=ORIGINALS[path]
        assert mut.blob(original.encode())==PINS[path]
        rows[path]={"original_blob":PINS[path],"variant_blob":mut.blob(source.encode()),
            "variant_sha256":mut.sha(source.encode()),
            "methods":CLASSES[path][2],
            "diff":"".join(difflib.unified_diff(original.splitlines(True),source.splitlines(True),
                              fromfile=path,tofile="test-only/"+architecture+"/"+path))}
    return rows


def variant_id(sources):
    return spec.digest({p:mut.sha(s.encode()) for p,s in sources.items()})


@contextmanager
def installed(architecture):
    sources=variants(architecture)
    saved={}
    reach={"state":0,"driver_B":0,"begins":0,"commits":0,"methods":{}}
    def counted(method, key):
        @wraps(method)
        def observed(*args,**kwargs):
            reach["methods"][key]=reach["methods"].get(key,0)+1
            return method(*args,**kwargs)
        return observed
    init,drive,begin,commit=neutral.State.__init__,neutral.drive,neutral.State.begin,neutral.State.commit
    def reached_init(self,*args,**kwargs):
        reach["state"]+=1
        return init(self,*args,**kwargs)
    def reached_drive(*args,**kwargs):
        reach["driver_B"]+=1
        return drive(*args,**kwargs)
    def reached_begin(self,*args,**kwargs):
        reach["begins"]+=1
        return begin(self,*args,**kwargs)
    def reached_commit(self,*args,**kwargs):
        reach["commits"]+=1
        return commit(self,*args,**kwargs)
    with ExitStack() as stack:
        for path,source in sources.items():
            verify_edit_scope(path,source)
            module,cls,methods=CLASSES[path]
            stack.enter_context(patch.object(module,"_f2k5d_neutral",neutral,create=True))
            for method in methods:
                saved[cls,method]=getattr(cls,method)
                compiled=compile_method(source,cls,method,module,architecture)
                stack.enter_context(patch.object(cls,method,
                    counted(compiled,cls.__name__+"."+method)))
        stack.enter_context(patch.object(neutral.State,"__init__",reached_init))
        stack.enter_context(patch.object(neutral,"drive",reached_drive))
        stack.enter_context(patch.object(neutral.State,"begin",reached_begin))
        stack.enter_context(patch.object(neutral.State,"commit",reached_commit))
        yield sources,reach
    assert all(getattr(cls,method) is original for (cls,method),original in saved.items())


def assert_reach(architecture,reach):
    assert reach["state"]>0
    assert reach["driver_B"]==reach["state"] if architecture=="B" else reach["driver_B"]==0


def receipt(record,architecture,label,sources,reach,data):
    emit={"architecture":architecture,"variant_id":variant_id(sources),"reach":reach,**data}
    record("f2k5d_"+architecture+"_"+label,spec.wire(emit))


def locate_state():
    frame=sys._getframe(1)
    try:
        while frame is not None:
            state=frame.f_locals.get("state")
            if isinstance(state,neutral.State):
                return state,frame.f_code.co_filename
            frame=frame.f_back
        return None,None
    finally:
        del frame


def actual_fault_state():
    state,source=locate_state()
    if state is not None:
        return {"examined":state.examined,"steps":len(state.steps),
                "hits":len(state.hits),"stop":state.stop_reason,
                "visited":sorted(state.visited),"source":source}
    return ORIGINAL_FAULT_STATE()


ORIGINAL_FAULT_STATE=mut.fault_state


class TokenCapture:
    """Augment .5b's forwarding observer, never assign tokens from expected data.

    Capture positions actually carried in returned candidate rows; capture the
    pending incidence in the real neutral driver's frame at the actual
    consumer effect attempt. .5b still independently observes raw native
    operations, actual candidate/effect object groups and public return.
    """
    def __init__(self,engine,backend,label):
        self.engine=engine
        self.cap=obs.Capture(engine,backend,label)
        self.rows=[]
        self.effects=[]

    @contextmanager
    def installed(self):
        actual=self.engine._candidate_edges
        original_effect=walk.EvidenceRecord.from_edge
        cap=self.cap
        def candidates(node,**kwargs):
            rows=actual(node,**kwargs)
            if cap.current is not None:
                tokens=tuple(neutral.token_at(rows,i) for i in range(len(rows)))
                for token,(edge,neighbor) in zip(tokens,rows):
                    if token is not None:
                        assert self.engine.graph.edges[token] is edge
                self.rows.append((node,tokens))
            return rows
        def effect(cls,edge):
            if cap.current is not None:
                state,source=locate_state()
                assert state is not None and state.pending is not None
                pending=state.pending
                if pending.token is not None:
                    assert self.engine.graph.edges[pending.token] is edge
                self.effects.append((pending.token,pending.current,pending.neighbor,pending.depth))
            return original_effect(edge)
        with patch.object(self.engine,"_candidate_edges",candidates),patch.object(
                walk.EvidenceRecord,"from_edge",classmethod(effect)),cap.installed():
            yield self

    def exact_row(self):
        assert len(self.cap.calls)==1
        row=self.cap.calls[0]
        if row["end"]!="returned":
            raise obs.ObservationUnavailable("C: no selected successful return")
        normalized={**row,"expansions":[],"events":[]}
        assert len(self.rows)==len(row["expansions"])
        for (node,tokens),expansion in zip(self.rows,row["expansions"]):
            assert node==expansion["node"] and len(tokens)==len(expansion["candidates"])
            pairs=[]
            for token,(group,neighbor) in zip(tokens,expansion["candidates"]):
                if token is None:
                    raise obs.ObservationUnavailable("C: missing explicit candidate token")
                assert token in group, "C: actual candidate token/object group"
                pairs.append(((token,),neighbor))
            normalized["expansions"].append({**expansion,"candidates":tuple(pairs)})
        candidate_i=effect_i=0
        for event in row["events"]:
            if event[0]=="candidates":
                expansion=normalized["expansions"][candidate_i]
                assert event[1]==expansion["node"]
                normalized["events"].append(("candidates",event[1],expansion["candidates"]))
                candidate_i+=1
            else:
                token,current,neighbor,depth=self.effects[effect_i]
                if token is None:
                    raise obs.ObservationUnavailable("C: missing explicit effect token")
                assert token in event[1], "C: actual effect token/object group"
                step=row["result"].steps[effect_i]
                assert (current,neighbor,depth)==(step.traversed_from,step.traversed_to,step.depth)
                normalized["events"].append(("effect",(token,),event[2]))
                effect_i+=1
        assert candidate_i==len(self.rows) and effect_i==len(self.effects)
        return normalized


@pytest.mark.parametrize("architecture",ARCHITECTURES)
def test_source_plan_and_neutral_import_surface(architecture,record_testsuite_property):
    for path,digest in PINS.items():
        assert mut.blob((ROOT/path).read_bytes())==digest,path
    raw=(ROOT/NEUTRAL).read_bytes()
    parsed=ast.parse(raw)
    imports={n.module.split(".")[0] for n in ast.walk(parsed)
             if isinstance(n,ast.ImportFrom) and n.module}
    imports.update(alias.name.split(".")[0] for n in ast.walk(parsed)
                   if isinstance(n,ast.Import) for alias in n.names)
    assert imports=={"collections","dataclasses"}
    sources=variants(architecture)
    rows=provenance(architecture,sources)
    case=spec.motif("M3")
    baseline=spec.qualify(case)[0]
    with installed(architecture) as (active,reach):
        actual=spec.qualify(case)[0]
    assert active==sources and actual==baseline
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"source_plan",sources,reach,{
        "source_pins":PINS,"neutral_blob":mut.blob(raw),"neutral_sha256":mut.sha(raw),
        "neutral_import_roots":sorted(imports),"edits":rows,
        "ownership":{"driver":"GE" if architecture=="B" else "Audit",
            "state_rules":"GE","admission/provider/evidence/publication":"Audit"},
        "public_runtime_edits":0,"baseline_equal":True})


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("backend",obs.BACKENDS)
@pytest.mark.parametrize("label,case",obs.CASES,ids=[label for label,_ in obs.CASES])
def test_p6_actual_token_correspondence_and_noninterference(architecture,backend,label,case,record_testsuite_property):
    original=obs.make_engine(backend,spec.build_graph(case))
    before=obs.snapshot(original)
    expected=obs.call(original,case)
    original_delta=obs.delta(before,obs.snapshot(original))
    with installed(architecture) as (sources,reach):
        engine=obs.make_engine(backend,spec.build_graph(case))
        before=obs.snapshot(engine)
        plain=obs.call(engine,case)
        plain_delta=obs.delta(before,obs.snapshot(engine))
        before=obs.snapshot(engine)
        capture=TokenCapture(engine,backend,label)
        with capture.installed():
            result=obs.call(engine,case)
        measured_delta=obs.delta(before,obs.snapshot(engine))
        assert result==plain==expected and measured_delta==plain_delta==original_delta
        row=capture.exact_row()
        checked=obs.check_capture(case,result,row,backend,engine,label+":0")
        assert capture.cap.parity_calls==int(backend!="reference")
        if measured_delta is not None:
            assert measured_delta["native_adjacency_lookups"]==checked["native_calls"]
            assert measured_delta["native_edge_occurrences_read"]==checked["returned_occurrences"]
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"p6_"+backend+"_"+label,sources,reach,{
        "case":case.identity(),"original_and_pair_equal":True,"delta":measured_delta,
        "checked":checked,"candidate_tokens":capture.rows,"effect_tokens":capture.effects,
        "trace":obs.serial_row(row),"scope":"actual local hooks and explicit carried token"})


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("backend",(*obs.BACKENDS,"reference_owned"))
def test_alias_exact_carried_positions(architecture,backend,record_testsuite_property):
    case,graph=obs.alias_graph()
    kind="reference" if backend=="reference_owned" else backend
    def engine():
        return (obs.service_module.SemanticGraphAnalysisService(graph).engine.traversal_engine
                if backend=="reference_owned" else obs.make_engine(backend,graph))
    baseline=obs.call(engine(),case)
    with installed(architecture) as (sources,reach):
        target=engine()
        assert (target.graph.edges[0] is target.graph.edges[1])==(kind=="reference")
        capture=TokenCapture(target,kind,"aliased")
        with capture.installed():
            result=obs.call(target,case)
        assert result==baseline and result.examined_edges==2 and len(result.evidence)==1
        row=capture.exact_row()
        check=obs.check_capture(case,result,row,kind,target,"aliased:0")
        assert capture.rows[0]==("a",(0,1))
        assert [x[0] for x in capture.effects]==[0,1]
        if kind=="reference":
            assert capture.cap.calls[0]["expansions"][0]["candidates"]==(((0,1),"b"),((0,1),"b"))
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"alias_"+backend,sources,reach,{
        "alias_preserved":kind=="reference","same_public_result":True,"checked":check,
        "old_observer":obs.serial_row(capture.cap.calls[0]),"explicit_trace":obs.serial_row(row),
        "candidate_tokens":capture.rows,"effect_tokens":capture.effects})


@pytest.mark.parametrize("architecture",ARCHITECTURES)
def test_legacy_plain_provider_not_silently_refused(architecture,record_testsuite_property):
    case,graph=obs.alias_graph()
    baseline=obs.call(obs.make_engine("reference",graph),case)
    with installed(architecture) as (sources,reach):
        engine=obs.make_engine("reference",graph)
        actual=engine._candidate_edges
        # A legacy override can legally return an ordinary list of pairs. No
        # new public admission restriction, but exact C cannot be certified.
        with patch.object(engine,"_candidate_edges",lambda *a,**kw:list(actual(*a,**kw))):
            capture=TokenCapture(engine,"reference","legacy-plain")
            with capture.installed():
                result=obs.call(engine,case)
        assert result==baseline
        spec.check_math(case,result)
        with pytest.raises(obs.ObservationUnavailable,match="missing explicit"):
            capture.exact_row()
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"legacy_plain_provider",sources,reach,{
        "result_equal":True,"C":"inconclusive","candidate_tokens":capture.rows,
        "effect_tokens":capture.effects,"scope":"legacy untagged override; no token guessed"})


# Reuse the fixed, already-qualified prior procedures with actual source
# variants installed. Their own independent predicates remain untouched.
def control_rows():
    for backend in obs.BACKENDS:
        yield "p5_alias_old_"+backend,obs.test_p5_same_object_positions,(backend,)
        for label in ("equal_payload","reverse_ties","both_endpoints"):
            yield "p5_"+backend+"_"+label,obs.test_p5_distinct_occurrence_controls,(backend,label)
    yield "p5_owned_alias_old",obs.test_p5_reference_service_owned_alias,()
    for backend in obs.NATIVE:
        for fault in ("duplicate","missing"):
            yield "p5_"+backend+"_"+fault,obs.test_p5_native_occurrence_fault,(backend,fault)
        yield "p5_one_shot_"+backend,obs.test_p5_one_shot_selector_parity_preserved,(backend,)
        for mode in ("reiterable","one-shot-parity","one-shot-no-parity","invalid"):
            yield "admission_"+backend+"_"+mode,selectors.test_native_attempt_parity_and_effects,(backend,mode)
    for backend in obs.BACKENDS:
        for kind in ("STRUCTURAL","DEPENDENCY","PATH","IMPACT"):
            yield "consumer_"+backend+"_"+kind,obs.test_p6_actual_service_consumers,(backend,kind)
    for fault in (False,True):
        yield "context_"+str(fault),obs.test_p6_networkx_context_seam,(fault,)
    for backend in obs.NATIVE:
        for mode in ("bypass","ignored_perturbed"):
            yield "p7_"+backend+"_"+mode,obs.test_p7_actual_operation_counterexample,(backend,mode)
    for mode in ("cross_walk","missing_end","missing_batch","wrong_mapping"):
        yield "p7_"+mode,obs.test_p7_capture_disposition,(mode,)
    for backend in obs.NATIVE:
        yield "p8_retrieval_"+backend,mut.test_p8_native_retrieval_fault,(backend,)
    for backend in obs.BACKENDS:
        yield "p8_effect_"+backend,mut.test_p8_synchronous_effect_fault,(backend,)
    yield "p8_final_reference",mut.test_p8_reference_final_fingerprint_fault,()
    for backend in obs.NATIVE:
        yield "p8_final_"+backend,mut.test_p8_native_final_integrity_refusal,(backend,)
    yield "p8_publication",mut.test_p8_actual_service_publication_collision,()
    for bound in (None,1):
        yield "exclusion_C_"+str(bound),mut.test_alt_c_late_projection_exclusion,(bound,)
    yield "exclusion_D",mut.test_alt_d_actual_networkx_tree_only_exclusion,()
    yield "legacy_pickle",legacy.test_legacy_traversal_result_pickle_and_step_projection,()


CONTROLS=tuple(control_rows())


def service_wire(backend,kind):
    case=spec.Case("P6","service",("a","b","c","d"),
                   (("a","b","IMPORTS",0),("b","a","IMPORTS",0)),"a")
    service=obs.service_module.SemanticGraphAnalysisService(spec.build_graph(case),traversal_backend=backend)
    qtype=getattr(obs.queries.QueryType,kind)
    report=service.analyze(obs.queries.GraphQuery("f2k5d-"+kind,qtype,("a",),
                   {"target_entity":"b"} if kind=="PATH" else {}))
    serializer=importlib.import_module("audit_engine.semantic_audit.graph."+"analysis").AnalysisArtifactSerializer
    assert service.memory.get(report.analysis_id)==report
    return serializer.bundle_to_dict([report])


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("label,procedure,args",CONTROLS,ids=[x[0] for x in CONTROLS])
def test_qualified_prior_control_on_actual_variant(architecture,label,procedure,args,record_testsuite_property):
    # For service consumers additionally compare complete serialized reports
    # on fresh original and candidate services with the same query.
    reference_wire=service_wire(*args) if label.startswith("consumer_") else None
    prior=[]
    def collect(key,value):
        prior.append((key,json.loads(value)))
    with installed(architecture) as (sources,reach),patch.object(mut,"fault_state",actual_fault_state):
        procedure(*args,record_testsuite_property=collect)
        if reference_wire is not None:
            assert service_wire(*args)==reference_wire
    # Invalid admission intentionally never creates State on some calls,
    # but the multi-mode historical test itself includes the valid prior
    # call only under an inverse patch. In that case reach is correctly zero.
    if label.endswith("_invalid") and label.startswith("admission_"):
        assert reach["state"]==reach["driver_B"]==0
    elif label.startswith("context_"):
        assert reach["state"]==reach["driver_B"]==0
        assert reach["methods"].get("NetworkXGraphTraversalEngine._candidate_edges",0)>0
        assert reach["methods"].get("GraphTraversalEngine._candidate_edges",0)>0
    else:
        assert_reach(architecture,reach)
    assert prior
    receipt(record_testsuite_property,architecture,"control_"+label,sources,reach,{
        "procedure":procedure.__name__,"receipts":prior,
        "service_full_serialized_equal":True if reference_wire is not None else None})


# Candidate-specific reached source mutations, not replacing the entire
# candidate with the old .5c mutant. The same eight fault propositions are
# tested at their new owning method(s), with fixed independent A/B oracles.
NEUTRAL_SOURCE=(ROOT/NEUTRAL).read_text(encoding="utf-8")
CAP_BLOCK="""        if self.visited_limit is not None and len(self.visited) >= self.visited_limit:
            self.stop_reason = "max_visited_nodes"
            return
"""


def mutation_sources(name,sources):
    if name=="fifo_to_lifo":
        path,methods=NEUTRAL,("next_expansion",)
        source=exact(NEUTRAL_SOURCE,"            current, depth, path = self.queue.popleft()",
            "            if len(self.queue)>1:\n                _reach('fifo_to_lifo',tuple(x[0] for x in self.queue))\n"
            "            current, depth, path = self.queue.pop()")
    elif name=="mark_on_pop":
        path,methods=NEUTRAL,("next_expansion","commit")
        source=exact(NEUTRAL_SOURCE,"            current, depth, path = self.queue.popleft()",
            "            current, depth, path = self.queue.popleft()\n            self.visited.add(current)")
        source=exact(source,"        self.visited.add(neighbor)",
            "        _reach('mark_on_pop',pending.current,neighbor)")
    elif name=="collapse_parallel":
        path,methods=REFERENCE,("_candidate_edges",)
        source=exact(sources[path],"        return candidates\n\n    def walk(",
            """        unique = _f2k5d_neutral.IndexedRows()
        seen = set()
        for i,(edge,neighbor) in enumerate(candidates):
            key = (neighbor,edge.relation_type,edge.source_id,edge.target_id)
            if key in seen:
                _reach('collapse_parallel',node_id,neighbor)
                continue
            seen.add(key)
            unique.append_indexed((edge,neighbor),_f2k5d_neutral.token_at(candidates,i))
        return unique

    def walk(""")
    elif name=="duplicate_both_loop":
        path,methods=REFERENCE,("_candidate_edges",)
        source=exact(sources[path],
            "                if direction is TraversalDirection.BOTH and edge.source_id == node_id and edge.target_id == node_id:\n                    continue",
            "                if direction is TraversalDirection.BOTH and edge.source_id == node_id and edge.target_id == node_id:\n                    _reach('duplicate_both_loop',node_id)")
    elif name=="reverse_direction":
        path,methods=REFERENCE,("walk",)
        source=exact(sources[path],"                direction=direction,\n                relation_types=normalized_relations,",
            "                direction=_reverse(direction),\n                relation_types=normalized_relations,")
    elif name=="step_off_by_one":
        path,methods=NEUTRAL,("begin",)
        source=exact(NEUTRAL_SOURCE,"        if self.step_limit is not None and self.examined >= self.step_limit:",
            "        if self.step_limit is not None and self.examined == self.step_limit:\n"
            "            _reach('step_off_by_one',current,neighbor,self.examined)\n"
            "        if self.step_limit is not None and self.examined > self.step_limit:")
    elif name=="visited_before_exam":
        path,methods=NEUTRAL,("begin","commit")
        source=exact(NEUTRAL_SOURCE,CAP_BLOCK,"")
        source=exact(source,"        self.examined += 1",
            """        if neighbor not in self.visited and self.visited_limit is not None and len(self.visited)>=self.visited_limit:
            _reach('visited_before_exam',current,neighbor)
            self.stop_reason = "max_visited_nodes"
            return None
        self.examined += 1""")
    else:
        assert name=="false_exact_cap"
        path,methods=NEUTRAL,("finish",)
        source=exact(NEUTRAL_SOURCE,"        self.hits.sort(key=lambda hit:(hit.depth,hit.node))",
            """        if not self.stopped and self.step_limit is not None and self.examined==self.step_limit:
            _reach('false_exact_cap',self.examined)
            self.stop_reason = "max_traversal_steps"
        self.hits.sort(key=lambda hit:(hit.depth,hit.node))""")
    return path,methods,source


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("name",tuple(mut.MUTATIONS))
def test_p8_candidate_reached_mutations(architecture,name,record_testsuite_property):
    case=mut.CASES[name]
    original,original_trace,_=spec.qualify(case)
    with installed(architecture) as (sources,reach):
        good,good_trace,_=spec.qualify(case)
        assert good==original and good_trace==original_trace
        path,methods,changed=mutation_sources(name,sources)
        module,cls=(neutral,neutral.State) if path==NEUTRAL else CLASSES[path][:2]
        base=NEUTRAL_SOURCE if path==NEUTRAL else sources[path]
        old_ast,old_class=class_node(base,cls.__name__)
        new_ast,new_class=class_node(changed,cls.__name__)
        for method in methods:
            a,b=method_node(old_class,method),method_node(new_class,method)
            assert ast.dump(a,include_attributes=False)!=ast.dump(b,include_attributes=False)
            old_class.body.remove(a)
            new_class.body.remove(b)
        assert ast.dump(old_ast,include_attributes=False)==ast.dump(new_ast,include_attributes=False)
        reached=[]
        def marker(label,*values):
            reached.append((label,*values))
            return True
        def reverse(direction):
            marker("reverse_direction",direction.value)
            return {"outgoing":walk.TraversalDirection.INCOMING,"incoming":walk.TraversalDirection.OUTGOING,
                    "both":walk.TraversalDirection.BOTH}[direction.value]
        with ExitStack() as stack:
            for method in methods:
                altered=compile_method(changed,cls,method,module,architecture+"-"+name,
                                       {"_reach":marker,"_reverse":reverse})
                stack.enter_context(patch.object(cls,method,altered))
            result,trace=spec.observe(case)
        assert reached and all(x[0]==name for x in reached) and result!=good
        a=mut.classify_a(case,result)
        assert a[0]==("reject" if name in mut.A_REJECT else "accept")
        b=mut.reject_b(case,result,trace)
        if name=="fifo_to_lifo":
            assert {h.node_id:h.depth for h in result.hits}["d"]==3
        elif name=="mark_on_pop":
            assert sum(h.node_id=="d" for h in result.hits)==2
        elif name=="collapse_parallel":
            assert result.examined_edges==2
        elif name=="duplicate_both_loop":
            assert result.examined_edges==6
        elif name=="reverse_direction":
            assert "c" not in result.visited_nodes
        elif name=="step_off_by_one":
            assert result.examined_edges==2
        elif name=="visited_before_exam":
            assert result.examined_edges==0 and result.stop_reason=="max_visited_nodes"
        else:
            assert result.examined_edges==1 and result.truncated and result.stop_reason=="max_traversal_steps"
        restored,restored_trace,_=spec.qualify(case)
        assert restored==good and restored_trace==good_trace
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"mutation_"+name,sources,reach,{
        "case":case.identity(),"mutated_path":path,"methods":methods,
        "candidate_source_sha256":mut.sha(base.encode()),"mutant_sha256":mut.sha(changed.encode()),
        "diff":"".join(difflib.unified_diff(base.splitlines(True),changed.splitlines(True),
                        fromfile=path,tofile="mutant/"+path)),
        "reached":reached,"A":a,"B":["reject",b],"original":mut.summary(good),
        "mutant":mut.summary(result),"actual_events":trace.events,"restored_equal":True})


STANDALONE = r"""
import importlib.abc
import importlib.util
import json
import sys
class BlockAudit(importlib.abc.MetaPathFinder):
    def find_spec(self,fullname,path=None,target=None):
        if fullname=="audit_engine" or fullname.startswith("audit_engine."):
            raise ImportError("Audit unavailable in neutral consumer")
sys.meta_path.insert(0,BlockAudit())
sys.path.insert(0,sys.argv[1])
import graph_engine
import graph_engine.algorithms
spec=importlib.util.spec_from_file_location("neutral_probe",sys.argv[2])
mod=importlib.util.module_from_spec(spec)
sys.modules[spec.name]=mod
spec.loader.exec_module(mod)
# Scientific-neutral attributed graph: variables and equations with two
# occurrences of the same participation relation, plus equation output.
edges={"x":[(0,"x","eq","coefficient",2),(1,"x","eq","coefficient",3)],
       "eq":[(2,"eq","y","defines",1)],"y":[]}
calls=[]
def provider(node):
    rows=mod.IndexedRows()
    for edge in edges[node]:
        rows.append_indexed((edge,edge[2]),edge[0])
    return rows
def effect(pending,edge):
    assert pending.token==edge[0] and pending.current==edge[1]
    calls.append((pending.token,edge[3],edge[4]))
    return edge[4]
def run(bound):
    calls.clear()
    if sys.argv[3]=="B":
        state=mod.drive("x",None,bound,None,provider,effect)
    else:
        state=mod.State("x",None,bound,None)
        while (expansion:=state.next_expansion()) is not None:
            rows=provider(expansion[0])
            for i,(edge,neighbor) in enumerate(rows):
                pending=state.begin(mod.token_at(rows,i),neighbor)
                if pending is None:
                    break
                state.commit(effect(pending,edge))
                if state.stopped:
                    break
        state.finish()
    return {"examined":state.examined,"stop":state.stop_reason,"calls":list(calls),
        "hits":[(h.node,h.depth,[x.incidence.token for x in h.path]) for h in state.hits]}
full=run(None)
bounded=run(1)
assert full=={"examined":3,"stop":None,"calls":[(0,"coefficient",2),(1,"coefficient",3),(2,"defines",1)],
             "hits":[("eq",1,[0]),("y",2,[0,2])]}
assert bounded=={"examined":1,"stop":"max_traversal_steps","calls":[(0,"coefficient",2)],
                 "hits":[("eq",1,[0])]}
assert not any(k=="audit_engine" or k.startswith("audit_engine.") for k in sys.modules)
print(json.dumps({"full":full,"bounded":bounded,"audit_loaded":False,
                  "graph_engine_import":graph_engine.__file__}))
"""


@pytest.mark.parametrize("architecture",ARCHITECTURES)
def test_standalone_scientific_consumer_without_audit(architecture,record_testsuite_property):
    result=subprocess.run([sys.executable,"-I","-c",STANDALONE,str(ROOT),str(ROOT/NEUTRAL),architecture],
                          text=True,capture_output=True,timeout=30,check=True)
    data=json.loads(result.stdout)
    assert data["audit_loaded"] is False
    assert Path(data["graph_engine_import"]).resolve()==ROOT/"graph_engine"/"__init__.py"
    # Separate actual neutral invocation, not an Audit integration claim.
    record_testsuite_property("f2k5d_"+architecture+"_standalone",spec.wire({
        "architecture":architecture,"neutral_sha256":mut.sha((ROOT/NEUTRAL).read_bytes()),
        "scientific_consumer":data,"scope":"isolated source subprocess, not installed candidate"}))


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("name,depth,expected,hits,effects,failure",selectors.CASES,
                         ids=[row[0]+"-"+str(row[1]) for row in selectors.CASES])
def test_reference_admission_effect_matrix(architecture,name,depth,expected,hits,effects,failure,
                                           record_testsuite_property):
    rows=[]
    def collect(key,value):
        rows.append((key,json.loads(value)))
    with installed(architecture) as (sources,reach):
        selectors.test_actual_reference_matches_inverse(name,depth,expected,hits,effects,failure,collect)
    if failure is None:
        assert_reach(architecture,reach)
    else:
        assert reach["state"]==reach["driver_B"]==0
    receipt(record_testsuite_property,architecture,"admission_reference_"+name+"_"+str(depth),
            sources,reach,{"receipts":rows,"expected_failure":failure})


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("mode",("adjacency","visited","selector_exception_identity"))
def test_competing_admission_faults(architecture,mode,record_testsuite_property):
    with installed(architecture) as (sources,reach):
        if mode=="selector_exception_identity":
            selectors.test_fresh_mutable_set_and_original_exception_identity()
        else:
            selectors.test_failed_prior_phase_never_prepares(mode)
    assert reach["state"]==reach["driver_B"]==0
    receipt(record_testsuite_property,architecture,"admission_fault_"+mode,sources,reach,{
        "disposition":"legacy precedence/exception identity preserved",
        "neutral_state_not_entered":True})


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("kind",("DEPENDENCY","PATH"))
def test_actual_replay_preserves_serialized_result(architecture,kind,record_testsuite_property):
    replay=importlib.import_module("audit_engine.semantic_audit.evolution."+"replay")
    case=spec.Case("P6","replay",("a","b","c"),(("a","b","IMPORTS",0),("b","c","IMPORTS",0)),"a")
    graph=spec.build_graph(case)
    service=obs.service_module.SemanticGraphAnalysisService(graph)
    query=obs.queries.GraphQuery("f2k5d-replay-"+kind,getattr(obs.queries.QueryType,kind),("a",),
                  {"target_entity":"b","relation_types":["IMPORTS"]} if kind=="PATH" else
                  {"relation_types":["IMPORTS"],"max_depth":2})
    prior=service.analyze(query)
    after=spec.build_graph(replace(case,edges=case.edges+(("a","c","IMPORTS",1),)))
    expected=replay.replay_analysis(prior,graph=after,semantic_context=prior.semantic_context)
    assert expected.analysis is not None
    with installed(architecture) as (sources,reach):
        actual=replay.replay_analysis(prior,graph=after,semantic_context=prior.semantic_context)
    assert actual.to_dict()==expected.to_dict() and actual.analysis==expected.analysis
    assert actual.analysis.to_dict()==expected.analysis.to_dict()
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"replay_"+kind,sources,reach,{
        "predecessor":prior.analysis_id,"successor":actual.to_dict(),"serialized_equal":True,
        "scope":"existing replay semantics, no new effective-intent guarantee"})


@pytest.mark.parametrize("architecture",ARCHITECTURES)
def test_aliased_positional_swap_discriminated(architecture,record_testsuite_property):
    case,graph=obs.alias_graph()
    baseline=obs.call(obs.make_engine("reference",graph),case)
    with installed(architecture) as (sources,reach):
        engine=obs.make_engine("reference",graph)
        actual=engine._candidate_edges
        reached=[]
        def changed(node,**kwargs):
            rows=actual(node,**kwargs)
            if node=="a":
                assert rows.tokens==[0,1] and rows[0][0] is rows[1][0]
                rows.tokens[:]=[1,0]
                reached.append((node,tuple(rows.tokens)))
            return rows
        with patch.object(engine,"_candidate_edges",changed):
            capture=TokenCapture(engine,"reference","alias-swap")
            with capture.installed():
                result=obs.call(engine,case)
        assert reached==[("a",(1,0))] and result==baseline
        spec.check_math(case,result)
        assert [x[0] for x in capture.effects]==[1,0]
        with pytest.raises(obs.ObservationUnavailable,match="ambiguous"):
            obs.positional_events(capture.cap.calls[0])
        row=capture.exact_row()
        with pytest.raises(AssertionError,match=r"^B: ordered candidate/effect events"):
            obs.check_capture(case,result,row,"reference",engine,"alias-swap:0")
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"alias_swap",sources,reach,{
        "reached":reached,"public_result_equal":True,"A":"accept",
        "old_object_group":"inconclusive","explicit_B_C":"reject",
        "actual_effect_tokens":capture.effects,"trace":obs.serial_row(row)})


# Repeat the exact legacy boundary tests against each source variant; the
# census-only intervention in their module does not alter these functions.
DEPTHS=(
    ("bool-true",True,("b","d"),2),
    ("bool-false",False,(),0),
    ("fractional",1.5,("b","d","c"),3),
    ("nan",float("nan"),("b","d","c"),3),
)
PRECEDENCE=(
    ("direction","missing",{"direction":"bad","max_depth":-1,"max_visited_nodes":0},
     False,"direction must be outgoing, incoming, or both.",[]),
    ("membership","missing",{"max_depth":-1,"max_visited_nodes":0},
     False,"Traversal start node is absent from graph: 'missing'",["membership"]),
    ("depth","a",{"max_depth":-1,"max_visited_nodes":0,"max_steps":False},
     False,"max_depth must be non-negative or None.",["membership"]),
    ("visited","a",{"max_visited_nodes":True,"max_steps":False},
     False,"max_visited_nodes must be a positive integer or None.",["membership"]),
    ("steps","a",{"max_steps":False},False,
     "max_steps must be a positive integer or None.",["membership"]),
    ("adjacency","a",{},True,"adjacency sentinel",["membership","adjacency"]),
    ("iterable","a",{},False,"selector sentinel",["membership","adjacency","selector"]),
)


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("row",DEPTHS,ids=[r[0] for r in DEPTHS])
def test_unadvertised_legacy_depth_preserved(architecture,row,record_testsuite_property):
    receipts=[]
    with installed(architecture) as (sources,reach):
        admission.test_direct_legacy_depth_domain(*row,record_testsuite_property=
            lambda key,value:receipts.append((key,json.loads(value))))
    assert_reach(architecture,reach)
    receipt(record_testsuite_property,architecture,"legacy_depth_"+row[0],sources,reach,{
        "receipts":receipts,"scope":"observed legacy domain, outside integer-depth theorem"})


@pytest.mark.parametrize("architecture",ARCHITECTURES)
@pytest.mark.parametrize("row",PRECEDENCE,ids=[r[0] for r in PRECEDENCE])
def test_exact_admission_precedence(architecture,row,record_testsuite_property):
    receipts=[]
    with installed(architecture) as (sources,reach):
        admission.test_reference_competing_fault_precedence(*row,record_testsuite_property=
            lambda key,value:receipts.append((key,json.loads(value))))
    assert reach["state"]==reach["driver_B"]==0
    receipt(record_testsuite_property,architecture,"legacy_precedence_"+row[0],sources,reach,{
        "receipts":receipts,"neutral_state_not_entered":True})
