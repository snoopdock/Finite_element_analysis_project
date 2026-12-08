"""R4.1/R4.2b detached wheel probe. Only fixture/test code; no copied product functions.

Run the exact checked-in probe outside the checkout with an isolated Python
interpreter, noneditable installed wheel and independently recorded source
tree. Local test-generated approvals are explicit fixture premises.
"""
import gc
import hashlib
import subprocess
import weakref
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import sysconfig
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph, SemanticNode, SemanticEdge
from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService as Service
from audit_engine.semantic_audit.graph.queries import GraphQuery as Q
from audit_engine.semantic_audit.graph.analysis import SemanticContext, AnalysisArtifactSerializer
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.evolution import (
    AuditLongTermMemory, AuditMemoryQueryService, MemoryQuery, ReverificationReplayCatalog,
    SemanticGraphEvolutionService, IncrementalReverificationService, replay_analysis,
)
from audit_engine.semantic_audit.evolution import intent_replay as replay, legacy_intent as legacy
from audit_engine.semantic_audit.evolution import intent_execution as execution, intent_archive as archive
from audit_engine.semantic_audit.rules import DomainRuleExecutor, DomainRuleLoader
from audit_engine.semantic_audit.verification import GraphAttributeConstraintVerifier, VerifierRegistry, VerificationService

BACKEND=os.environ["AE46_R4_BACKEND"]
REPORT=Path(os.environ["AE46_R4_REPORT"]).resolve()
SOURCE=json.loads((REPORT/"source.json").read_text())
CHECKOUT=Path(os.environ["AE46_R4_CHECKOUT"]).resolve()
CTX=SemanticContext()
assert BACKEND in ("reference","networkx","graph-tool","snap")
OPTIONAL_NATIVE = BACKEND in ("graph-tool","snap")
PREFIX = "oi09_r4_2b_" if OPTIONAL_NATIVE else "oi09_r4_1_"


def wire(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def emit(record,name,value):
    record(PREFIX+name,wire({"source":SOURCE["commit"],"backend":BACKEND,**value}).decode("ascii"))


def graph(nodes,rows):
    return SemanticGraph(nodes=[SemanticNode(n,"Module") for n in nodes],
                         edges=[SemanticEdge(a,b,r) for a,b,r in rows])


def decode(cap):
    result,receipt=json.loads(cap.result_bytes),json.loads(cap.receipt_bytes)
    _,plan=v2.read_intent(cap.intent_bytes,receipt["intent_envelope_sha256"])
    assert digest(cap.result_bytes)==receipt["result_sha256"]
    assert digest(cap.receipt_bytes)==cap.receipt_sha256
    assert receipt["intent_sha256"]==plan.intent_sha256
    assert receipt["publication_authorized"] is receipt["producer_authenticated"] is False
    return result,receipt,plan


def counters(result,receipt,nonempty):
    assert receipt["backend"]==BACKEND
    m=result["metadata"]
    if BACKEND=="reference":
        assert receipt["computation_backend"]==m["computation_backend"]=="python_reference_traversal"
        assert receipt["backend_parity_status"]=="reference_implementation"
        assert "backend_analysis_execution" not in m
        return None
    assert receipt["computation_backend"]==m["computation_backend"]==BACKEND
    assert receipt["backend_parity_status"]==m["backend_parity_status"]=="verified_against_reference_per_query"
    c=m["backend_analysis_execution"]
    assert c["walks_attempted"]==c["walks_succeeded"]==c["parity_verified_walks"]==1
    assert c["walks_failed"]==c["parity_failures"]==0
    if nonempty:
        assert c["native_adjacency_lookups"]>0 and c["native_edge_occurrences_read"]>0
    if OPTIONAL_NATIVE:
        assert m["backend_native_query_mode"] == {
            "graph-tool":"graph_tool_vertex_edge_iterators",
            "snap":"snap_isolated_worker_tneanet_edge_ids"}[BACKEND]
        assert m["backend_library"]==BACKEND and m["backend_library_version"] not in (None,"","unknown")
        assert m["backend_semantic_query_preservation"]=="native_projection_verified_against_canonical_semantic_graph"
        assert m["backend_native_query_metrics"]=={key:c[key] for key in
            ("native_adjacency_lookups","native_edge_occurrences_read")}
    return c


def admit(cap,g):
    key=cap.receipt_sha256
    cat=replay.CaptureCatalog([key])
    assert cat.admit(replay.encode_bundle(cap),expected_receipt_sha256=key,
                     predecessor_graph=g,predecessor_context=CTX)==key
    return cat


CASES=[
    ("struct_all","structural",{},["b"],["b","c"],"ALL",1),
    ("struct_none","structural",{"relation_types":[]},[],[],"NONE",1),
    ("dep_default","dependency",{},["b"],["b","c"],"ONLY",1),
    ("dep_unbounded","dependency",{"max_depth":"unbounded"},["b","c"],["b","c"],"ONLY",None),
    ("path_none","path",{"target_entity":"c","relation_types":[]},[],[],"NONE",10),
    ("path_unbounded","path",{"target_entity":"c","max_depth":"unbounded"},["c"],["c"],"ALL",None),
]


@pytest.mark.parametrize("name,kind,c,before_hits,after_hits,selector,depth",CASES,ids=[c[0] for c in CASES])
def test_installed_capture_replay(name,kind,c,before_hits,after_hits,selector,depth,record_testsuite_property):
    before=graph("abc",[("a","b","IMPORTS"),("b","c","DEPENDS_ON")])
    after=graph("abc",[("a","b","IMPORTS"),("b","c","DEPENDS_ON"),("a","c","IMPORTS")])
    q=Q(name,kind,["a"],c)
    old=v2.capture_analysis(before,q,backend=BACKEND)
    a,ar,plan=decode(old)
    assert a["discovered_entities"]==before_hits and plan.selector==selector and plan.depth==depth
    ca=counters(a,ar,selector!="NONE")
    cat=admit(old,before)
    link=replay.replay_capture(cat,old.receipt_sha256,predecessor_graph=before,predecessor_context=CTX,
                               successor_graph=after,successor_context=CTX,backend=BACKEND)
    assert link.status is replay.CaptureReplayStatus.REPLAYED and link.succeeded
    b,br,newplan=decode(link.capture)
    cb=counters(b,br,selector!="NONE")
    assert b["discovered_entities"]==after_hits and newplan==plan
    assert a["status"]==("completed" if before_hits else "no_match")
    assert b["status"]==("completed" if after_hits else "no_match")
    assert ar["instance_sha256"]!=br["instance_sha256"] and ar["intent_sha256"]==br["intent_sha256"]
    # Independent literal answer above; fresh reference computation below
    # verifies witness/observation parity, not merely the backend's own flag.
    direct,dr,_=decode(v2.capture_analysis(after,q,backend="reference"))
    assert dr["instance_sha256"]==br["instance_sha256"]
    for field in ("observations","evidence","parameters","discovered_entities","status"):
        assert direct[field]==b[field]
    assert cat.get(link.capture.receipt_sha256) is None and len(cat)==1
    emit(record_testsuite_property,name,{"before_hits":before_hits,"after_hits":after_hits,
         "predecessor":ar,"successor":br,"before_counters":ca,"after_counters":cb,
         "reference_instance":dr["instance_sha256"],"no_auto_admission":True})


def chain(route):
    def make(life):
        g=SemanticGraph()
        for name,value in (("prod","production"),("exp",life),("other","stable")):
            g.add_node(SemanticNode(name,"Module",attributes={"lifecycle":value}))
        g.add_edge(SemanticEdge("prod","exp","DEPENDS_ON",metadata={"source_id":"code:1"}))
        return g
    before,after=make("experimental"),make("stable")
    q=Q("r4-installed-chain","structural",["prod"])
    old=Service(before).analyze(q)
    assert old.discovered_entities==("exp",)
    rule=DomainRuleLoader.from_mapping({
        "rule_id":"architecture.no_production_to_experimental_dependency","version":"1",
        "domain":"architecture","obligation_type":"graph_attribute_constraint",
        "verifier_id":"graph-attribute-constraint","title":"Production dependency reaches experimental module",
        "finding_message":"Production code depends on an experimental module.","severity":"critical",
        "selector":{"scope":"observation","predicates":["DEPENDS_ON"],
                    "source_entity_types":["Module"],"target_entity_types":["Module"]},
        "parameters":{"relation_types":["DEPENDS_ON"],"source_attributes":{"lifecycle":"production"},
                      "target_attributes":{"lifecycle":"experimental"}},
    })
    registry=VerifierRegistry();registry.register(GraphAttributeConstraintVerifier())
    service=VerificationService(registry)
    domain=DomainRuleExecutor(service).execute(rule,old,before)
    assert len(domain.obligations)==len(domain.receipts)==len(domain.findings)==1
    catalog=ReverificationReplayCatalog()
    catalog.add_domain_execution(analysis=old,rule=rule,execution=domain)
    artifacts=[old,*domain.receipts,*domain.findings]
    evolution=SemanticGraphEvolutionService().compare(before_graph=before,after_graph=after,
                                                     before_context=CTX,artifacts=artifacts)
    assessment=IncrementalReverificationService().assess(evolution=evolution,artifacts=artifacts)
    assert len(assessment.reverification_plan.tasks)==3
    if route in ("capture","unknown"):
        cap=v2.capture_analysis(before,q)
        assert cap.result_bytes==wire(old.to_dict())
        key=cap.receipt_sha256
        cat=admit(cap,before) if route=="capture" else replay.CaptureCatalog([key])
        source=execution.CaptureSource(cat,key)
    else:
        request=wire(q.to_dict()) if route=="legacy-bound" else None
        raw=wire(old.to_dict())
        # Synthetic binding of current fixture with pinned legacy producer
        # semantics: not an assertion of original historical authenticity.
        b=wire({"schema":legacy.BINDING_SCHEMA,"producer":legacy.PRODUCER,
                "producer_blobs":dict(legacy.PRODUCER_BLOBS),"result_sha256":digest(raw),
                "snapshot_sha256":digest(wire(before.to_dict())),"context_sha256":digest(wire(CTX.to_dict())),
                "request_sha256":digest(request) if request is not None else None})
        key=digest(b)
        source=execution.LegacySource(legacy.LegacyAdmissionPolicy([key]),legacy.LegacyBinding(raw,b,request),key)
    return dict(source=source,catalog=catalog,evolution=evolution,assessment=assessment,before_graph=before,
                after_graph=after,verification_service=service,backend=BACKEND),old,domain


@pytest.mark.parametrize("route",["capture","legacy-bound","legacy-ambiguous","unknown"])
def test_installed_chain_archive(route,tmp_path,record_testsuite_property):
    args,old,domain=chain(route)
    original=wire(old.to_dict())
    anchor=digest(execution.execution_request_bytes(**{k:v for k,v in args.items() if k!="verification_service"}))
    positive=route in ("capture","legacy-bound")
    service=args["verification_service"]
    with patch.object(service,"verify",wraps=service.verify) as verify, \
         patch.object(v2,"capture_analysis",wraps=v2.capture_analysis) as compute:
        raw=archive.execute_archive(**args,expected_request_sha256=anchor)
        assert verify.call_count==compute.call_count==int(positive)
    scope=dict(expected_request_sha256=anchor,before_graph=args["before_graph"],after_graph=args["after_graph"],
               before_context=CTX,after_context=CTX)
    key=digest(raw);value=json.loads(raw);e=value["evidence"];p=e["legacy_scheduler_projection"]
    assert e["succeeded"] is positive
    assert all(e[k] is False for k in ("publication_authorized","producer_authenticated","incremental_coverage_established"))
    assert [t["status"] for t in p["task_executions"]]==(["completed"]*3 if positive else ["failed","blocked","blocked"])
    if positive:
        assert p["analyses"][0]["discovered_entities"]==["exp"] and p["receipts"][0]["decision"]=="refuted"
        assert p["task_executions"][2]["reconciliation"]["disposition"]=="finding_not_triggered"
        assert e["replay_link"]["status"]=="replayed"
    else:
        assert not p["analyses"] and not p["receipts"] and not p["findings"]
        assert e["replay_link"]["status"]==("ambiguous_intent" if route=="legacy-ambiguous" else "invalid_provenance")
    folder=REPORT/"archives"/route;folder.mkdir(parents=True,exist_ok=False)
    with patch.object(execution,"execute_chain",side_effect=AssertionError("unexpected execution")) as ex, \
         patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected capture")) as cp, \
         patch.object(service,"verify",side_effect=AssertionError("unexpected verification")) as vf:
        file=archive.store_archive(folder,raw,expected_archive_sha256=key,**scope)
        assert archive.store_archive(folder,raw,expected_archive_sha256=key,**scope)==file
        restored=archive.load_archive(folder,expected_archive_sha256=key,**scope)
        assert ex.call_count==cp.call_count==vf.call_count==0
        assert restored.evidence_bytes==wire(e) and restored.request_bytes==wire(value["request"])
        assert restored.succeeded is positive and (restored.successor_capture is not None)==positive
        value["evidence"]["publication_authorized"]=True
        tampered=wire(value)
        with pytest.raises(replay.CaptureAdmissionError,match="^authority_claim$"):
            archive.store_archive(folder,tampered,expected_archive_sha256=digest(tampered),**scope)
        assert list(folder.iterdir())==[file]
    if positive:
        result,receipt,plan=decode(restored.successor_capture)
        actual=counters(result,receipt,True)
    else:
        actual=None
    (folder/"scope.json").write_bytes(wire({"archive_sha256":key,"request_sha256":anchor,
        "before_graph":scope["before_graph"].to_dict(),"after_graph":scope["after_graph"].to_dict(),
        "before_context":CTX.to_dict(),"after_context":CTX.to_dict()}))
    # Preserve the existing legacy serializer and ledger readback. The
    # old unrestricted selector defect is deliberately characterized.
    old_v1=AnalysisArtifactSerializer.write_bundle([old],tmp_path/"v1.json")
    assert json.loads(old_v1.read_bytes())["results"]==[old.to_dict()]
    lossy=replay_analysis(old,graph=args["after_graph"],semantic_context=CTX)
    assert lossy.analysis.discovered_entities==() and lossy.analysis.status.value=="no_match"
    mem=AuditLongTermMemory()
    mem.append_artifact(artifact_type="analysis",artifact_id=old.analysis_id,
                        snapshot_id=args["evolution"].before_snapshot.snapshot_id,payload=old.to_dict())
    path=tmp_path/"memory.json";mem.write_json(path)
    restored_mem=AuditLongTermMemory.read_json(path)
    records=AuditMemoryQueryService(restored_mem).execute(MemoryQuery(artifact_types=("analysis",))).records
    assert len(records)==1 and records[0].to_dict()["payload"]==old.to_dict()
    assert wire(old.to_dict())==original and domain.findings[0].lifecycle_status.value=="open"
    emit(record_testsuite_property,route,{"archive_sha256":key,"request_sha256":anchor,"success":positive,
         "statuses":[t["status"] for t in p["task_executions"]],"replay_status":e["replay_link"]["status"],
         "compute_calls":compute.call_count,"verify_calls":verify.call_count,"readback_calls":0,
         "native_counters":actual,"legacy_history_unchanged":True,"legacy_loss_characterized":True,
         "rehashed_authority_refused":True})


def test_installed_alias_distinct_attempts(record_testsuite_property):
    g=graph("ab",[])
    q=Q("same","path",["a"],{"target_entity":"b"})
    caps=[v2.capture_analysis(g,q),v2.capture_analysis(g,Q("same","path",["a"],{"target_entity":"b","relation_types":[]}))]
    assert caps[0].result_bytes==caps[1].result_bytes
    r=[decode(c)[1] for c in caps]
    assert r[0]["instance_sha256"]!=r[1]["instance_sha256"]
    keys=[c.receipt_sha256 for c in caps];cat=replay.CaptureCatalog(keys)
    for c in caps:
        cat.admit(replay.encode_bundle(c),expected_receipt_sha256=c.receipt_sha256,predecessor_graph=g,predecessor_context=CTX)
    assert len(cat)==2 and set(cat.receipts_for_legacy_alias(r[0]["legacy_analysis_id"]))==set(keys)
    emit(record_testsuite_property,"alias",{"legacy_equal":True,"receipts":keys,"instances":[x["instance_sha256"] for x in r],
                                            "fixture_backend":"reference"})


def test_installed_unapproved_and_corrupted_capture(record_testsuite_property):
    g=graph("ab",[("a","b","IMPORTS")]);cap=v2.capture_analysis(g,Q("q","structural",["a"]),backend=BACKEND)
    key=cap.receipt_sha256
    denied=replay.CaptureCatalog([])
    with pytest.raises(replay.CaptureAdmissionError,match="^unapproved_receipt$"):
        denied.admit(replay.encode_bundle(cap),expected_receipt_sha256=key,predecessor_graph=g,predecessor_context=CTX)
    cat=replay.CaptureCatalog([key])
    with pytest.raises(replay.CaptureAdmissionError,match="^wire_noncanonical$"):
        cat.admit(replay.encode_bundle(cap)+b" ",expected_receipt_sha256=key,predecessor_graph=g,predecessor_context=CTX)
    assert len(cat)==len(denied)==0
    emit(record_testsuite_property,"corrupted_capture",{"unapproved":"unapproved_receipt","altered":"wire_noncanonical","admissions":0})


def test_installed_optional_native_remains_refused(record_testsuite_property):
    g=graph("ab",[("a","b","IMPORTS")]);q=Q("q","structural",["a"])
    with patch.dict("os.environ",{"AE32C_SNAP_WORKER_IMAGE":""}), \
         patch("audit_engine.semantic_audit.graph.backend.optional_backend_support.backend_available",return_value=False), \
         patch.object(v2,"GraphAnalysisEngine",side_effect=AssertionError("unexpected engine")) as spy:
        for backend in ("graph-tool","snap","scipy","igraph"):
            with pytest.raises(v2.IntentCaptureError,match="^backend_scope$"):
                v2.capture_analysis(g,q,backend=backend)
        assert spy.call_count==0
    emit(record_testsuite_property,"optional_native_hold",{"unavailable":["graph-tool","snap"],
         "outside_capture_scope":["scipy","igraph"],"engine_calls":0})


def test_installed_import_origins_and_bytes(record_testsuite_property):
    assert sys.flags.isolated==1 and sys.prefix!=sys.base_prefix
    assert not Path.cwd().resolve().is_relative_to(CHECKOUT)
    assert not Path(__file__).resolve().is_relative_to(CHECKOUT)
    assert all(not Path(p or ".").resolve().is_relative_to(CHECKOUT) for p in sys.path)
    dist=importlib.metadata.distribution("fea_pipeline")
    root=Path(dist.locate_file("")).resolve()
    assert root==Path(sysconfig.get_path("purelib")).resolve()
    assert not root.is_relative_to(CHECKOUT)
    declared={str(f).replace(os.sep,"/") for f in dist.files}
    found={}
    for name,module in sorted(sys.modules.copy().items()):
        path=getattr(module,"__file__",None)
        if path:
            assert not Path(path).resolve().is_relative_to(CHECKOUT),name
        if not path or name.split(".")[0] not in ("audit_engine","graph_engine"):
            continue
        p=Path(path).resolve()
        assert p.is_relative_to(root),name
        rel=p.relative_to(root).as_posix()
        raw=p.read_bytes()
        oid=hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
        assert rel in declared and SOURCE["blobs"].get(rel)==oid,(name,rel)
        found[name]={"path":rel,"git_blob":oid,"sha256":digest(raw)}
    required=[v2.__name__,replay.__name__,legacy.__name__,execution.__name__,archive.__name__,
              "graph_engine.algorithms.bounded_traversal","graph_engine.model.semantic_graph",
              "audit_engine.semantic_audit.graph.service"]
    if BACKEND=="networkx":
        required.append("audit_engine.semantic_audit.graph.backend.networkx_traversal")
    if OPTIONAL_NATIVE:
        required += ["audit_engine.semantic_audit.graph.backend.adapter_traversal",
                     "audit_engine.semantic_audit.graph.backend."+(
                         "graph_tool_adapter" if BACKEND=="graph-tool" else "snap_worker_adapter")]
    assert set(required)<=set(found)
    assert SOURCE["commit"]==os.environ["AE46_SOURCE_SHA"]
    emit(record_testsuite_property,"installed_origin",{"distribution":dist.metadata["Name"],"version":dist.version,
          "site_packages":str(root),"isolated":True,"noneditable":True,"modules":found,"wheel_sha256":SOURCE["wheel_sha256"]})

if OPTIONAL_NATIVE:
    @pytest.mark.parametrize("stage",["success","projection_failure","adjacency_failure","postcondition_failure"])
    def test_installed_native_lifecycle(stage,monkeypatch,record_testsuite_property):
        # Observe acquired real adapters, not substitutes; never close them
        # from the test. The installed production owner must do so.
        from audit_engine.semantic_audit.graph.backend.backend_factory import BackendFactory
        from audit_engine.semantic_audit.graph.backend.adapter_traversal import NativeAdapterGraphTraversalEngine
        from audit_engine.semantic_audit.graph.analysis.engine import GraphAnalysisEngine
        if BACKEND=="snap":
            from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import SNAPWorkerAdapter as Adapter
        else:
            from audit_engine.semantic_audit.graph.backend.graph_tool_adapter import GraphToolAdapter as Adapter

        original=BackendFactory.create
        real_execute=GraphAnalysisEngine.execute
        records=[]
        g=graph("ab",[("a","b","IMPORTS")]);q=Q("native-lifecycle","structural",["a"])
        old=v2.capture_analysis(g,q)
        cat=admit(old,g)

        def create(factory,name,context):
            adapter=original(factory,name,context)
            if name==BACKEND:
                assert type(adapter) is Adapter
                row={"ref":weakref.ref(adapter)}
                if BACKEND=="snap":
                    cid=Path(adapter._container_id_file).read_text().strip()
                    image=subprocess.check_output(["docker","container","inspect","--format","{{.Image}}",cid],
                                                   text=True,timeout=10).strip()
                    assert image==os.environ["AE32C_SNAP_WORKER_IMAGE_ID"]
                    assert adapter.worker_info["container_image_id"]==image
                    row.update(cid=cid,proc=adapter._process,state_dir=Path(adapter._container_state_dir),
                               image=image,worker_python=adapter.worker_info["python_version"])
                records.append(row)
            return adapter

        def fail(*args,**kwargs):
            raise RuntimeError("r4_2b_injected_"+stage)

        def corrupt(engine,query):
            result=real_execute(engine,query)
            if engine.traversal_backend==BACKEND:
                result.metadata["backend_native_query_mode"]="canonical_python_adjacency_fallback"
            return result

        def closed(row):
            # External resource checks occur BEFORE collecting Python objects.
            if BACKEND=="snap":
                proc=row["proc"]
                assert proc.poll() is not None and proc.stdin.closed and proc.stdout.closed
                assert not row["state_dir"].exists()
                remaining=subprocess.check_output(["docker","container","ls","-aq","--no-trunc",
                                                    "--filter","id="+row["cid"]],text=True,timeout=10)
                assert not remaining.strip()
            gc.collect()
            assert row["ref"]() is None

        monkeypatch.setattr(BackendFactory,"create",create)
        if stage=="success":
            cap=v2.capture_analysis(g,q,backend=BACKEND)
            result,receipt,_=decode(cap)
            assert result["discovered_entities"]==["b"]
            counters(result,receipt,True)
            assert len(records)==1
            closed(records[0])
        else:
            with monkeypatch.context() as fault:
                if stage=="projection_failure":
                    fault.setattr(NativeAdapterGraphTraversalEngine,"_build_adjacency",fail)
                elif stage=="adjacency_failure":
                    fault.setattr(Adapter,"iter_adjacent_edge_occurrences",fail)
                else:
                    fault.setattr(GraphAnalysisEngine,"execute",corrupt)
                link=replay.replay_capture(cat,old.receipt_sha256,predecessor_graph=g,predecessor_context=CTX,
                                           successor_graph=g,successor_context=CTX,backend=BACKEND)
                assert link.status is replay.CaptureReplayStatus.EXECUTION_FAILED
                assert link.capture is None and not link.succeeded and len(cat)==1
                expected="native_evidence" if stage=="postcondition_failure" else "r4_2b_injected_"+stage
                assert expected in link.reason
            assert len(records)==1
            closed(records[0])
            fresh=v2.capture_analysis(g,q,backend=BACKEND)
            result,receipt,_=decode(fresh)
            assert result["discovered_entities"]==["b"]
            counters(result,receipt,True)
            assert len(records)==2
            closed(records[1])
        ids=[r["cid"] for r in records if "cid" in r]
        assert len(ids)==len(set(ids))==(len(records) if BACKEND=="snap" else 0)
        emit(record_testsuite_property,"lifecycle_"+stage,{"acquired":len(records),
             "adapter_weakrefs_released":len(records),"containers_removed":ids,
             "worker_images":[r["image"] for r in records if "image" in r],
             "worker_python":[r["worker_python"] for r in records if "worker_python" in r],
             "pipes_closed_and_state_removed":BACKEND=="snap","fresh_recovery":stage!="success",
             "scope":"observed bounded resources, not universal leak freedom"})
