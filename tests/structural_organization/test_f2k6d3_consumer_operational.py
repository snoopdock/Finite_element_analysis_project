"""F2k.6D.3a: optional-native consumers, installed and operational boundaries.

Selected and parity execution, projection audit, native delivery and effects
remain distinct. Explicit environment paths do not imply locked closure.
"""
import ast
from contextlib import contextmanager, ExitStack
import inspect
from dataclasses import replace
import gc
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
import weakref
import zipfile

import pytest

import test_f1_packaging_baseline as packaging
import test_f2k6d1_optional_native as prior
import test_f2k6d2_native_integrity as operation

ROOT,w,k,obs,spec=prior.ROOT,prior.w,prior.k,prior.obs,prior.spec
BACKEND=prior.BACKEND
pytestmark=pytest.mark.skipif(BACKEND not in ("graph-tool","snap"),reason="separate optional-native campaign")
BASE="ae9f0fede8fa41c8da5ee4a66fb0d4c22d6007cd"
ARCHIVES={"central":"ca57ab56dd17360ca7a5f4d79941fc477b4ad7aa1c70e890c07a7614e3608da6",
          "graph-tool":"0ef3f6b07b7bf9f77f16e0bf7f0a7f32565d7286006cf00f65930b70982e722d",
          "snap":"148f083b4f52f5341077dd5f1554778ab439f63eb2303be2218010b9209895d2"}


def emit(record,label,value):
    record("f2k6d3_"+label,spec.wire({"backend":BACKEND,"source":os.environ["AE46_SOURCE_SHA"],
        "baseline":BASE,"baseline_archives":ARCHIVES,**value}))


# Verbatim 6C.3 observer and descriptor functions, without importing that
# module's eager historical test-selection machinery.
@contextmanager
def observe_drives():
    """Observe actual provider admission and synchronous projection per drive.

    Separate actual native and parity-reference executions by receiver.
    Retain the returned State, not a reconstructed substitute.
    """
    calls,active = [],[]
    original_drive,original_admit = k.drive,w._binding_admit
    def admit(receiver,node,rows):
        assert active and w._binding_policy(receiver)
        row = active[-1]
        if row["receiver"] is None:
            row["receiver"] = receiver
        assert row["receiver"] is receiver
        result = original_admit(receiver,node,rows)
        assert result is rows and type(result) is k.SealedRows
        tokens = tuple((k.token_at(rows,i),n) for i,(edge,n) in enumerate(rows))
        assert all(type(t) is int and receiver.graph.edges[t] is edge
                   for (t,_),(edge,_) in zip(tokens,rows))
        row["events"].append(("candidates",node,tokens))
        return result
    def drive(root,depth_limit,step_limit,visited_limit,provider,effect):
        row = {"root":root,"bounds":(depth_limit,step_limit,visited_limit),
               "receiver":None,"events":[],"state":None}
        calls.append(row)
        active.append(row)
        def project(pending,edge):
            receiver = row["receiver"]
            assert receiver is not None and w._binding_policy(receiver)
            assert type(pending.token) is int and receiver.graph.edges[pending.token] is edge
            value = effect(pending,edge)
            row["events"].append(("effect",pending.token,value.evidence_id))
            return value
        try:
            state = original_drive(root,depth_limit,step_limit,visited_limit,provider,project)
            row["state"] = state
            assert tuple((e.incidence.token,e.value.evidence_id) for e in state.steps) == tuple(
                (event[1],event[2]) for event in row["events"] if event[0]=="effect")
            return state
        finally:
            assert active.pop() is row
    with patch.object(w,"_binding_admit",admit),patch.object(k,"drive",drive):
        yield calls
    assert not active


def describe(row):
    state = row["state"]
    return {"receiver":None if row["receiver"] is None else type(row["receiver"]).__name__,
        "root":row["root"],"bounds":row["bounds"],"events":row["events"],
        "examined":None if state is None else state.examined,
        "stop":None if state is None else state.stop_reason,
        "hits":None if state is None else [(h.node,h.depth) for h in state.hits]}


def test_observer_source_equivalence(record_testsuite_property):
    path=ROOT/"tests/structural_organization/test_f2k6c3_consumer_conformance.py"
    raw=path.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()=="a37689e97cb07430417f401028d3e6f62f6c65e2"
    source=ast.parse(raw)
    for function in (observe_drives,describe):
        previous=[node for node in source.body if isinstance(node,ast.FunctionDef) and node.name==function.__name__]
        assert len(previous)==1
        assert ast.dump(ast.parse(inspect.getsource(function)).body[0])==ast.dump(previous[0])
    assert "test_f2k6c3_consumer_conformance" not in sys.modules
    emit(record_testsuite_property,"observer_equivalence",{"source_blob":"a37689e97cb07430417f401028d3e6f62f6c65e2",
        "exact_ast":True,"historical_module_not_imported":True})


@contextmanager
def service_for(case):
    service=obs.service_module.SemanticGraphAnalysisService(spec.build_graph(case),traversal_backend=BACKEND)
    engine=service.engine.traversal_engine
    assert type(engine) is obs.ad.NativeAdapterGraphTraversalEngine
    assert engine.backend_name==BACKEND and engine._uses_native_local_adjacency
    assert w._binding_policy(engine) and engine.verify_parity
    cid=Path(engine.adapter._container_id_file).read_text().strip() if BACKEND=="snap" else None
    try:
        yield service,engine
    finally:
        if cid is not None:
            engine.adapter.close()
            assert engine.adapter._process is None
            operation.removed(cid)


def query_for(kind,label):
    return obs.queries.GraphQuery(label,getattr(obs.queries.QueryType,kind),("a",),
        {"target_entity":"b"} if kind=="PATH" else {})


@pytest.mark.parametrize("kind",("STRUCTURAL","DEPENDENCY","PATH","IMPACT"))
def test_actual_optional_native_service(kind,record_testsuite_property):
    prior.pin()
    case=spec.Case("P6D3","consumer",("a","b","c","d"),
                   (("a","b","IMPORTS",0),("b","a","IMPORTS",0)),"a")
    query=query_for(kind,"f2k6d3-"+kind)
    with service_for(case) as (baseline,_):
        expected=baseline.analyze(query)
    with service_for(case) as (service,engine):
        assert service.engine._analyzers[query.query_type].traversal is engine
        before=obs.snapshot(engine)
        projection_before=engine._metrics["native_projection_reads"]
        original=engine.adapter.iter_adjacent_edge_occurrences
        delivered=[]
        def local(node,direction):
            rows=original(node,direction)
            delivered.append((node,obs.enum_value(direction),[r.occurrence_id for r in rows]))
            return rows
        with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",local),observe_drives() as calls:
            answer=service.analyze(query)
        selected=[r for r in calls if r["receiver"] is engine]
        parity=[r for r in calls if r["receiver"] is not engine]
        walks=2 if kind=="IMPACT" else 1
        assert len(selected)==len(parity)==walks
        for native,reference in zip(selected,parity):
            assert type(reference["receiver"]) is w.GraphTraversalEngine
            assert native["events"]==reference["events"] and native["bounds"]==reference["bounds"]
            assert native["state"].examined==reference["state"].examined
        counts=obs.delta(before,obs.snapshot(engine))
        assert counts["queries_attempted"]==counts["queries_succeeded"]==counts["parity_verified_queries"]==walks
        assert counts["queries_failed"]==counts["parity_failures"]==0
        assert len(delivered)==counts["native_adjacency_lookups"]
        assert sum(len(row[2]) for row in delivered)==counts["native_edge_occurrences_read"]
        projection=engine._metrics["native_projection_reads"]-projection_before
        assert projection==2*walks*(len(case.vertices)+len(case.edges))
        execution=answer.metadata["backend_analysis_execution"]
        assert execution["walks_attempted"]==execution["walks_succeeded"]==execution["parity_verified_walks"]==walks
        assert execution["native_adjacency_lookups"]==counts["native_adjacency_lookups"]
        assert execution["native_edge_occurrences_read"]==counts["native_edge_occurrences_read"]
        assert answer.metadata["computation_backend"]==BACKEND
        assert answer.to_dict()==expected.to_dict() and service.memory.get(answer.analysis_id)==answer
        assert answer.evidence and answer.analysis_type.value==kind.lower()
        if kind=="PATH":
            assert answer.discovered_entities==("b",) and answer.metadata["path_length"]==1
        value={"selected":[describe(r) for r in selected],"parity":[describe(r) for r in parity],
                "delivered":delivered,"delta":counts,"analysis_execution":execution,
                "projection_reads":projection,"report_sha256":hashlib.sha256(spec.wire(answer.to_dict()).encode()).hexdigest(),
                "published":True,"unobserved_serialized_equal":True}
    emit(record_testsuite_property,"service_"+kind,value)


@pytest.mark.parametrize("kind",("DEPENDENCY","PATH"))
def test_native_predecessor_reference_replay(kind,record_testsuite_property):
    replay=importlib.import_module("audit_engine.semantic_audit.evolution.replay")
    case=spec.Case("P6D3","replay",("a","b","c"),
        (("a","b","IMPORTS",0),("b","c","IMPORTS",0)),"a")
    query=query_for(kind,"f2k6d3-replay-"+kind)
    # Match the explicitly constrained 6C.3 successor experiment. Default
    # intent is separately characterized below; it is not equivalent.
    query=replace(query,constraints={**query.constraints,"relation_types":["IMPORTS"],"max_depth":2})
    with service_for(case) as (service,engine):
        with observe_drives() as before:
            predecessor=service.analyze(query)
        assert len([r for r in before if r["receiver"] is engine])==1
        assert predecessor.metadata["computation_backend"]==BACKEND
    after=spec.build_graph(replace(case,edges=case.edges+(("a","c","IMPORTS",1),)))
    expected=replay.replay_analysis(predecessor,graph=after,semantic_context=predecessor.semantic_context)
    with observe_drives() as calls:
        answer=replay.replay_analysis(predecessor,graph=after,semantic_context=predecessor.semantic_context)
    assert answer.status is replay.ReplayStatus.REPLAYED and answer.analysis is not None
    assert answer.to_dict()==expected.to_dict() and answer.analysis.to_dict()==expected.analysis.to_dict()
    assert len(calls)==1 and type(calls[0]["receiver"]) is w.GraphTraversalEngine
    row=calls[0]
    assert row["bounds"]==(2,None,None) and row["state"].examined==3
    assert [event[1] for event in row["events"] if event[0]=="effect"]==[0,2,1]
    assert [(hit.node,hit.depth) for hit in row["state"].hits]==[("b",1),("c",1)]
    assert answer.analysis.parameters["relation_types"]==["IMPORTS"]
    assert answer.analysis.metadata["computation_backend"]=="python_reference_traversal"
    assert answer.analysis.discovered_entities==(("b",) if kind=="PATH" else ("b","c"))
    emit(record_testsuite_property,"replay_"+kind,{"predecessor_backend":BACKEND,
        "successor_backend":"python_reference_traversal","backend_preserved":False,
        "actual_drive":describe(row),"successor":answer.to_dict(),"analysis":answer.analysis.to_dict(),
        "scope":"explicit selector and depth; not default-intent replay equivalence"})


@pytest.mark.parametrize("kind",("DEPENDENCY","PATH"))
def test_native_default_intent_replay_characterization(kind,record_testsuite_property):
    """Characterize defaults and a known semantic defect, not a waiver.

    PATH absent selector means unrestricted; serialized [] means no relations
    on replay. A passing characterization is evidence of this defect, not
    successful intent-preserving replay. Separate remediation is required.
    """
    replay=importlib.import_module("audit_engine.semantic_audit.evolution.replay")
    case=spec.Case("P6D3","replay-default",("a","b","c"),
        (("a","b","IMPORTS",0),("b","c","IMPORTS",0)),"a")
    query=query_for(kind,"f2k6d3-default-"+kind)
    with service_for(case) as (service,engine):
        with observe_drives() as prior_calls:
            predecessor=service.analyze(query)
        selected=[row for row in prior_calls if row["receiver"] is engine]
        assert len(selected)==1
        assert selected[0]["state"].examined==(1 if kind=="DEPENDENCY" else 2)
        assert predecessor.metadata["computation_backend"]==BACKEND
        assert predecessor.discovered_entities==("b",)
        assert predecessor.parameters["relation_types"]==(["IMPORTS","DEPENDS_ON"] if kind=="DEPENDENCY" else [])
    evolved=spec.build_graph(replace(case,edges=case.edges+(("a","c","IMPORTS",1),)))
    direct_service=obs.service_module.SemanticGraphAnalysisService(evolved,semantic_context=predecessor.semantic_context)
    with observe_drives() as direct_calls:
        direct=direct_service.analyze(query)
    with observe_drives() as replay_calls:
        result=replay.replay_analysis(predecessor,graph=evolved,semantic_context=predecessor.semantic_context)
    assert result.status is replay.ReplayStatus.REPLAYED and result.analysis is not None
    assert len(direct_calls)==len(replay_calls)==1
    assert all(type(row["receiver"]) is w.GraphTraversalEngine for row in (direct_calls[0],replay_calls[0]))
    successor=result.analysis
    assert successor.metadata["computation_backend"]=="python_reference_traversal"
    reconstructed=replay.graph_query_from_analysis(predecessor)
    assert dict(reconstructed.constraints)==predecessor.parameters
    if kind=="DEPENDENCY":
        assert direct_calls[0]["bounds"]==replay_calls[0]["bounds"]==(1,None,None)
        assert direct_calls[0]["state"].examined==replay_calls[0]["state"].examined==2
        assert direct_calls[0]["events"]==replay_calls[0]["events"]
        assert direct.discovered_entities==successor.discovered_entities==("b","c")
        assert direct.to_dict()==successor.to_dict()
        preserved=True
    else:
        assert "relation_types" not in query.constraints and reconstructed.constraints["relation_types"]==[]
        assert direct_calls[0]["bounds"]==replay_calls[0]["bounds"]==(10,None,None)
        assert direct_calls[0]["state"].examined==3 and replay_calls[0]["state"].examined==0
        assert direct.discovered_entities==("b",) and successor.discovered_entities==()
        assert direct.status.value=="completed" and successor.status.value=="no_match"
        assert direct.metadata["path_length"]==1 and successor.metadata["path_length"] is None
        assert direct.evidence and not successor.evidence
        assert direct.parameters==successor.parameters and direct.analysis_id==successor.analysis_id
        assert direct.to_dict()!=successor.to_dict()
        with pytest.raises(ValueError,match=r"^Analysis identity collision with different content:"):
            direct_service.analyze(reconstructed)
        assert direct_service.memory.get(direct.analysis_id)==direct and len(direct_service.memory)==1
        preserved=False
    emit(record_testsuite_property,"default_replay_"+kind,{"predecessor_backend":BACKEND,
        "successor_backend":"python_reference_traversal","intent_preserved":preserved,
        "known_selector_loss_defect":not preserved,"direct":direct.to_dict(),
        "replay":successor.to_dict(),"direct_drive":describe(direct_calls[0]),
        "replay_drive":describe(replay_calls[0]),"reconstructed_constraints":dict(reconstructed.constraints),
        "qualification":"descriptive defect characterization, not semantic acceptance" if not preserved else "default depth preserved"})


def test_service_native_refusal_before_publication(record_testsuite_property):
    case=spec.Case("P6D3","publish",("a","b"),(("a","b","IMPORTS",0),),"a")
    query=query_for("STRUCTURAL","f2k6d3-fault")
    with service_for(case) as (service,engine):
        actual=engine.adapter.iter_adjacent_edge_occurrences
        reached=[]
        def duplicate(node,direction):
            rows=actual(node,direction)
            assert node=="a" and len(rows)==1
            reached.append(rows[0].occurrence_id)
            return rows+rows[:1]
        before=obs.snapshot(engine)
        with patch.object(engine.adapter,"iter_adjacent_edge_occurrences",duplicate),patch.object(
                service.memory,"record",wraps=service.memory.record) as publish,patch.object(
                k.State,"begin",side_effect=AssertionError("examined rejected batch")) as begin:
            with pytest.raises(obs.projection_error(BACKEND),match="native_edge_occurrence_duplicate"):
                service.analyze(query)
        assert reached==[0] and publish.call_count==begin.call_count==0 and len(service.memory)==0
        counts=obs.delta(before,obs.snapshot(engine))
        assert counts["queries_attempted"]==counts["queries_failed"]==1
        assert counts["queries_succeeded"]==counts["parity_verified_queries"]==0
        answer=service.analyze(query)
        assert service.memory.get(answer.analysis_id)==answer and len(service.memory)==1
    emit(record_testsuite_property,"service_fault",{"reached":reached,"delta":counts,
        "failed_publication":False,"examinations_before_refusal":0,"recovery_published":True})


def wide_case(**options):
    nodes=tuple("v%04d"%i for i in range(64))
    return spec.Case("P6D3","wide",("a",)+nodes,
        tuple(("a",node,r,0) for node in nodes for r in ("R","X")),"a",**options)


@pytest.mark.parametrize("label,options,eligible,examined,hits",[
    ("depth_zero",{"depth":0},0,0,0),
    ("step_one",{"depth":1,"K":1},64,1,1),
    ("visited_one",{"depth":1,"B":1},64,1,0),
    ("exact_steps",{"depth":1,"K":64},64,64,64)])
def test_native_operational_budget(label,options,eligible,examined,hits,record_testsuite_property):
    case=wide_case(**options)
    with prior.engine_for(case,parity=True) as engine:
        adapter=engine.adapter
        original=adapter.iter_adjacent_edge_occurrences
        raw=[]
        original_admit=w._binding_admit
        eligible_batches=[]
        def local(node,direction):
            rows=original(node,direction)
            raw.append([r.occurrence_id for r in rows])
            return rows
        def admit(receiver,node,rows):
            result=original_admit(receiver,node,rows)
            if receiver is engine:
                assert result is rows and type(rows) is k.SealedRows and node=="a"
                eligible_batches.append([k.token_at(rows,i) for i in range(len(rows))])
            return result
        before=obs.snapshot(engine)
        projection_before=engine._metrics["native_projection_reads"]
        rpc=[]
        with ExitStack() as stack:
            stack.enter_context(patch.object(adapter,"iter_adjacent_edge_occurrences",local))
            stack.enter_context(patch.object(w,"_binding_admit",admit))
            if BACKEND=="snap":
                actual_request=adapter._request
                def request(operation,**payload):
                    response=actual_request(operation,**payload)
                    rpc.append({"operation":operation,"counts":response.get("counts"),
                        "memory":response.get("memory")})
                    return response
                stack.enter_context(patch.object(adapter,"_request",request))
            answer=obs.call(engine,case)
        expected=obs.call(w.GraphTraversalEngine(spec.build_graph(case)),case)
        counts=obs.delta(before,obs.snapshot(engine))
        projection=engine._metrics["native_projection_reads"]-projection_before
        assert answer==expected and answer.examined_edges==examined and len(answer.hits)==hits
        spec.check_math(case,answer)
        assert eligible_batches==([list(range(0,128,2))] if eligible else [])
        assert raw==([list(range(128))] if eligible else [])
        assert counts["native_adjacency_lookups"]==int(bool(eligible))
        assert counts["native_edge_occurrences_read"]==(128 if eligible else 0)
        assert counts["queries_attempted"]==counts["queries_succeeded"]==counts["parity_verified_queries"]==1
        assert projection==2*(len(case.vertices)+len(case.edges))==386
        if BACKEND=="snap":
            # Other diagnostic RPCs are retained in the receipt, not
            # mislabeled as audit/adjacency work.
            assert [r["operation"] for r in rpc if r["operation"] in ("audit","adjacency")]==(
                ["audit","adjacency","audit"] if eligible else ["audit","audit"])
            assert [r["counts"] for r in rpc if r["operation"]=="audit"]==[{"nodes":65,"edges":128}]*2
        value={"raw":raw,"eligible":eligible_batches,"examined":examined,"hits":hits,
            "stop":answer.stop_reason,"projection_reads":projection,"delta":counts,"rpc":rpc,
            "scope":"examination limit does not bound full native projection or eager read"}
    emit(record_testsuite_property,"budget_"+label,value)


@pytest.mark.parametrize("exception",(MemoryError,KeyboardInterrupt),ids=("memory_error","interrupt"))
def test_effect_failure_accounting(exception,record_testsuite_property):
    case=wide_case(depth=1,K=1)
    with prior.engine_for(case,parity=True) as engine:
        obs.call(engine,replace(case,depth=0,K=None))
        marker=exception("f2k6d3 synchronous evidence fault")
        reached=[]
        def fail(cls,edge):
            reached.append(edge)
            raise marker
        before=obs.snapshot(engine)
        with patch.object(w.EvidenceRecord,"from_edge",classmethod(fail)):
            with pytest.raises(exception) as caught:
                obs.call(engine,case)
        assert caught.value is marker and len(reached)==1 and reached[0] is engine.graph.edges[0]
        counts=obs.delta(before,obs.snapshot(engine))
        assert counts["queries_attempted"]==1 and counts["queries_failed"]==int(exception is MemoryError)
        assert counts["queries_succeeded"]==counts["parity_verified_queries"]==0
        assert counts["native_adjacency_lookups"]==1 and counts["native_edge_occurrences_read"]==128
        gauge=engine.result_metadata()["backend_native_query_metrics"]
        assert gauge=={"native_adjacency_lookups":0,"native_edge_occurrences_read":0}
        answer=obs.call(engine,case)
        assert answer==obs.call(w.GraphTraversalEngine(spec.build_graph(case)),case)
    emit(record_testsuite_property,"effect_"+exception.__name__,{"delta":counts,
        "exception_identity":True,"last_query_gauge":gauge,"fresh_recovery":True,
        "scope":"injected effect fault, not actual exhaustion or cancellation policy"})


def test_repeated_lifecycle(record_testsuite_property):
    refs=[]
    containers=[]
    case=spec.motif("M3")
    for _ in range(3):
        with prior.engine_for(case,parity=True) as engine:
            adapter=engine.adapter
            refs.extend((weakref.ref(engine),weakref.ref(adapter)))
            cid=None
            if BACKEND=="snap":
                cid=Path(adapter._container_id_file).read_text().strip()
                proc=adapter._process
                state_dir=Path(adapter._container_state_dir)
            first=obs.call(engine,case)
            assert obs.call(engine,case)==first
            assert obs.snapshot(engine)["queries_succeeded"]==2
        if cid:
            operation.removed(cid)
            assert proc.poll() is not None and proc.stdin.closed and proc.stdout.closed
            assert not state_dir.exists()
            containers.append(cid)
        del engine,adapter
        gc.collect()
    assert all(r() is None for r in refs)
    assert len(containers)==(3 if BACKEND=="snap" else 0) and len(set(containers))==len(containers)
    emit(record_testsuite_property,"lifecycle",{"instances":3,"queries":6,"weakrefs_released":len(refs),
        "containers_removed":containers,"scope":"bounded lifecycle, not process-wide leak proof"})


INSTALLED=r'''
import json,sys,sysconfig,importlib.util
from pathlib import Path
target=Path(sys.argv[1]).resolve()
checkout=Path(sys.argv[2]).resolve()
backend=sys.argv[3]
deps=sorted(set(sysconfig.get_path(name) for name in ("purelib","platlib")))
sys.path[:0]=[str(target)]+deps
assert not any(Path(p).resolve().is_relative_to(checkout) for p in sys.path if p)
from audit_engine.semantic_audit.graph.analysis import traversal as w
from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph,SemanticNode,SemanticEdge
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.queries import GraphQuery,QueryType
from graph_engine.algorithms import bounded_traversal as k
g=SemanticGraph(nodes=[SemanticNode(x,"N") for x in ("a","b","c")],
    edges=[SemanticEdge("a","b","IMPORTS",attributes={"variant":0}),
           SemanticEdge("a","b","IMPORTS",attributes={"variant":1}),
           SemanticEdge("b","c","IMPORTS")])
service=SemanticGraphAnalysisService(g,traversal_backend=backend)
engine=service.engine.traversal_engine
try:
    assert type(engine) is NativeAdapterGraphTraversalEngine and w._binding_policy(engine)
    reference=w.GraphTraversalEngine(g)
    default=engine.walk("a")
    assert default==reference.walk("a")
    assert default.examined_edges==2 and default.visited_nodes==("b",),(default.examined_edges,default.visited_nodes)
    answer=engine.walk("a",max_depth=2)
    assert answer==reference.walk("a",max_depth=2)
    assert answer.examined_edges==3 and answer.visited_nodes==("b","c"),(answer.examined_edges,answer.visited_nodes)
    assert [step.traversed_to for step in answer.steps]==["b","b","c"]
    report=service.analyze(GraphQuery("f2k6d3-installed",QueryType.DEPENDENCY,("a",),{}))
    assert report.metadata["computation_backend"]==backend and report.evidence
    assert service.memory.get(report.analysis_id)==report
    if backend=="graph-tool":
        import graph_tool
        assert isinstance(engine.adapter.graph,graph_tool.Graph)
        native=str(Path(graph_tool.__file__).resolve())
        assert Path(native).is_relative_to(Path(sys.prefix).resolve())
    else:
        assert engine.adapter.is_isolated_worker and importlib.util.find_spec("snap") is None
        native=engine.adapter.worker_info
    origins={}
    dependency_origins={}
    for name,module in tuple(sys.modules.items()):
        root=name.split(".")[0]
        filename=getattr(module,"__file__",None)
        if filename:
            path=Path(filename).resolve()
            assert not path.is_relative_to(checkout),(name,str(path))
            if root in ("graph_engine","audit_engine"):
                assert path.is_relative_to(target),(name,str(path))
                origins[name]=str(path)
            elif any(path.is_relative_to(Path(dep).resolve()) for dep in deps):
                dependency_origins[name]=str(path)
    assert origins and engine.native_execution_counter_snapshot()["queries_succeeded"]==3
    print(json.dumps({"backend":backend,"origins":origins,"explicit_dependency_paths":deps,
        "dependency_origins":dependency_origins,"native":native,"report":report.to_dict(),
        "default_walk":{"examined":default.examined_edges,"visited":default.visited_nodes},
        "depth_two_walk":{"examined":answer.examined_edges,"visited":answer.visited_nodes},
        "counters":engine.native_execution_counter_snapshot()},sort_keys=True))
finally:
    if backend=="snap":
        engine.adapter.close()
        assert engine.adapter._process is None
'''


def test_installed_optional_native(tmp_path,record_testsuite_property):
    prior.pin()
    source=tmp_path/"source"
    archive=tmp_path/"source.tar"
    archive.write_bytes(packaging.git("archive","--format=tar","HEAD"))
    packaging.unpack_tar(archive,source)
    wheel=packaging.build(source,tmp_path/"wheel","build_wheel")
    runtime={p:b for p,b in prior.PINS.items() if p.startswith(("audit_engine/","graph_engine/"))}
    with zipfile.ZipFile(wheel) as z:
        assert z.testzip() is None and not any(p.startswith("tests/") for p in z.namelist())
        assert all(z.read(p)==(ROOT/p).read_bytes() for p in runtime)
    target,outside=tmp_path/"target",tmp_path/"outside"
    outside.mkdir()
    packaging.command([sys.executable,"-I","-m","pip","--isolated","install",
        "--no-index","--no-deps","--target",target,wheel],outside,timeout=240)
    assert all((target/p).read_bytes()==(ROOT/p).read_bytes() for p in runtime)
    value=json.loads(packaging.command([sys.executable,"-I","-S","-c",INSTALLED,
        target,ROOT,BACKEND],outside,timeout=180))
    emit(record_testsuite_property,"installed",{"wheel_sha256":packaging.digest(wheel),
        "runtime_blobs":runtime,"probe":value,"scope":"no source checkout imports; explicit selected environment dependencies, not full locked closure"})
