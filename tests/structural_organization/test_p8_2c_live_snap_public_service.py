"""Dedicated isolated SNAP public-service qualification; no simulated worker credit."""
from contextlib import contextmanager
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch

import pytest

from audit_engine.semantic_audit.graph.service import SemanticGraphAnalysisService
from audit_engine.semantic_audit.graph.analysis.traversal import GraphTraversalEngine
from graph_engine.algorithms import bounded_traversal as kernel
from audit_engine.semantic_audit.graph.queries import GraphQuery, QueryType
from audit_engine.semantic_audit.graph.backend import adapter_traversal as native
from audit_engine.semantic_audit.graph.backend.backend_factory import BackendFactory
from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import (
    SNAPWorkerAdapter, SNAPWorkerProtocolError,
)

ROOT = Path(__file__).resolve().parents[2]
pytestmark = pytest.mark.skipif(os.environ.get("AE46_P8_2C") != "live",
                                reason="dedicated P8.2c isolated SNAP campaign")
# Reuse the unchanged P8.2b fixture, literal oracle and reference comparison.
spec = importlib.util.spec_from_file_location("p82b_fixture",
    Path(__file__).with_name("test_p8_2b_live_optional_public_service.py"))
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)
CASES = baseline.CASES
IMAGE = os.environ.get("AE32C_SNAP_WORKER_IMAGE", "")
IMAGE_ID = os.environ.get("AE32C_SNAP_WORKER_IMAGE_ID", "")


def docker(*args, check=True):
    return subprocess.run(["docker", *args], check=check, capture_output=True,
                          text=True, timeout=60)


def inspect_worker(adapter):
    cid = Path(adapter._container_id_file).read_text().strip()
    assert len(cid) == 64
    info, = json.loads(docker("inspect", cid).stdout)
    host = info["HostConfig"]
    assert info["State"]["Running"] and info["Image"] == IMAGE_ID
    assert host["NetworkMode"] == "none" and host["IpcMode"] == "none"
    assert host["ReadonlyRootfs"] is True and host["CapDrop"] == ["ALL"]
    assert any(v.startswith("no-new-privileges") for v in host["SecurityOpt"])
    assert host["PidsLimit"] == 64 and host["Memory"] == host["MemorySwap"] == 512 * 1024**2
    assert host["NanoCpus"] == 10**9 and info["Config"]["User"] == "65534:65534"
    assert not info["Mounts"] and not host["Privileged"] and not host["Binds"]
    return cid, {"image_id": info["Image"], "network": host["NetworkMode"],
                 "ipc": host["IpcMode"], "read_only": host["ReadonlyRootfs"],
                 "cap_drop": host["CapDrop"], "security": host["SecurityOpt"],
                 "mounts": info["Mounts"], "user": info["Config"]["User"],
                 "memory": host["Memory"], "nano_cpus": host["NanoCpus"],
                 "pids": host["PidsLimit"], "privileged": host["Privileged"]}


def gone(cid):
    # Confirm the exact container is absent, not merely a stopped docker CLI.
    deadline = time.monotonic() + 5
    while True:
        present = cid in docker("ps", "-aq", "--no-trunc").stdout.splitlines()
        inspected = docker("inspect", cid, check=False).returncode
        if not present and inspected != 0:
            return
        assert time.monotonic() < deadline, "worker container not removed"
        time.sleep(0.1)


@contextmanager
def worker_service(graph, parity=True):
    service = SemanticGraphAnalysisService(graph, traversal_backend="snap",
                                           verify_backend_parity=parity)
    adapter = service.engine.traversal_engine.adapter
    cid = None
    try:
        traversal = service.engine.traversal_engine
        assert type(traversal) is native.NativeAdapterGraphTraversalEngine
        assert type(adapter) is SNAPWorkerAdapter and adapter.is_isolated_worker is True
        assert traversal._uses_native_local_adjacency is True
        assert traversal.native_graph["protocol"] == adapter.PROTOCOL
        assert traversal.native_graph["transport"] == "versioned_json_lines"
        assert adapter.worker_info["python_version"].startswith("3.9.")
        assert adapter.worker_info["snap_version"] == "6.0.0"
        assert adapter.worker_info["container_image_id"] == IMAGE_ID
        assert adapter._process.poll() is None
        cid, policy = inspect_worker(adapter)
        yield service, traversal, adapter, cid, policy
    finally:
        service.engine.close()
        assert adapter._process is None
        if cid is not None:
            gone(cid)


def emit(record, label, value):
    record("p8_2c_" + label, json.dumps({"source": os.environ["AE46_SOURCE_SHA"],
        "route": "snap-isolated-worker", "image_id": IMAGE_ID, **value}, sort_keys=True))


@pytest.fixture(scope="module", autouse=True)
def source_pin():
    assert sys.version_info[:2] == (3, 11)
    assert IMAGE and IMAGE_ID.startswith("sha256:")
    assert docker("image", "inspect", IMAGE, "--format", "{{.Id}}").stdout.strip() == IMAGE_ID
    assert "snap" not in sys.modules and importlib.util.find_spec("snap") is None
    return baseline.pin()


def delta(before, after):
    return baseline.delta(before, after)


def independent_probe():
    # Separate actual TNEANet receiver in the same pinned image, not the
    # service's worker object or its RPC response; compare literal topology.
    probe = r"""
import importlib.metadata, json, sys, snap
nodes, edges = json.loads(sys.argv[1])
g = snap.TNEANet.New()
g.AddIntAttrE("occurrence")
for i in range(len(nodes)):
    g.AddNode(i)
for i,(s,t,rel) in enumerate(edges):
    eid = int(g.AddEdge(nodes.index(s), nodes.index(t)))
    g.AddIntAttrDatE(eid,i,"occurrence")
column = int(g.GetAttrIndE("occurrence"))
rows=[]
for i,n in enumerate(nodes):
    vertex = g.GetNI(i)
    for direction in ("outgoing","incoming","both"):
        ids=set()
        if direction in ("outgoing","both"):
            ids.update(int(vertex.GetOutEId(j)) for j in range(int(vertex.GetOutDeg())))
        if direction in ("incoming","both"):
            ids.update(int(vertex.GetInEId(j)) for j in range(int(vertex.GetInDeg())))
        rows.append([n,direction,sorted(int(g.GetIntAttrIndDatE(e,column)) for e in ids)])
print(json.dumps({"python":sys.version.split()[0],"snap":importlib.metadata.version("snap-stanford"),
                  "native_type":str(type(g)), "module":snap.__file__,"rows":rows}))
"""
    result = docker("run", "--rm", "--pull=never", "--network=none", "--ipc=none",
        "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
        "--pids-limit=64", "--memory=512m", "--memory-swap=512m", "--cpus=1",
        "--user=65534:65534", "--entrypoint", "python", IMAGE, "-I", "-B", "-c",
        probe, json.dumps([baseline.NODES, baseline.EDGES]))
    data = json.loads(result.stdout.splitlines()[-1])
    assert data["snap"] == "6.0.0" and data["python"].startswith("3.9.")
    assert any(name in data["native_type"] for name in ("TNEANet", "PNEANet"))
    assert len(data["rows"]) == 12
    assert {(n,d) for n,d,_ in data["rows"]} == {
        (n,d) for n in baseline.NODES for d in ("outgoing","incoming","both")}
    for node,direction,occurrences in data["rows"]:
        assert occurrences == list(baseline.expected_ids(node,direction))
    return data


def test_source_and_real_container(source_pin, record_testsuite_property):
    direct = independent_probe()
    with worker_service(baseline.fixture()) as (_, _, adapter, cid, policy):
        worker = deepcopy(adapter.worker_info)
        assert worker["node_count"] == 4 and worker["edge_occurrence_count"] == 5
        assert worker["native_attribute_access"] == "resolved_integer_column_indices"
        assert worker["payload_representation"] == "native_integer_record_slots_and_sealed_json_bytes"
        assert worker["transport"]["protocol"] == "ae32c/snap-worker/v4"
    emit(record_testsuite_property, "environment", {"worker": worker, "container_id": cid,
        "actual_docker_policy": policy, "direct_tneanet_probe": direct, "host_snap_imported": False,
        "container_removed": True, "engine_pins": 393, "bridge_pins": 46})


def execute_case(case, parity):
    graph = baseline.fixture()
    pristine = deepcopy(graph.to_dict())
    q = baseline.query(case)
    reference = SemanticGraphAnalysisService(baseline.fixture(), traversal_backend="reference")
    try:
        expected = reference.analyze(q)
    finally:
        reference.engine.close()
    with worker_service(graph, parity) as (service, traversal, adapter, cid, _):
        adapter.refresh_native_audit()
        mapping = dict(adapter._edge_ids)
        assert set(mapping) == set(range(5)) and len(set(mapping.values())) == 5
        before = adapter.native_adjacency_report()
        before_walk = traversal.native_execution_counter_snapshot()
        real = adapter._request
        calls = []
        drives = {"selected":0,"parity":0}
        prior_profile = sys.getprofile()
        def profile(frame,event,arg):
            if event=="call" and frame.f_code is kernel.drive.__code__:
                receiver=frame.f_back.f_locals.get("self")
                if receiver is traversal:
                    drives["selected"]+=1
                else:
                    assert type(receiver) is GraphTraversalEngine and receiver.graph is traversal.graph
                    drives["parity"]+=1
        def observe(operation, **payload):
            result = real(operation, **payload)  # forward to live worker, never replace computation
            if operation == "adjacency":
                node, direction = payload["node_id"], payload["direction"]
                ids = baseline.expected_ids(node, direction)
                records = result["records"]
                assert sorted(r["occurrence"] for r in records) == list(ids)
                for r in records:
                    i = r["occurrence"]
                    src,dst,rel = baseline.EDGES[i]
                    assert (r["source"],r["target"],r["relation"],r["attributes"],r["metadata"]) == (
                        src,dst,rel,{"ordinal":i},{"line":i+1})
                    assert r["native_edge_id"] == mapping[i]
                calls.append({"node":node,"direction":direction,"occurrences":list(ids),
                              "native_edge_ids":[r["native_edge_id"] for r in records],
                              "worker_metrics":dict(result["metrics"])})
            return result
        with patch.object(adapter, "_request", observe):
            sys.setprofile(profile)
            try:
                result = service.analyze(q)
            finally:
                sys.setprofile(prior_profile)
        measured = delta(before, adapter.native_adjacency_report())
        walks = delta(before_walk, traversal.native_execution_counter_snapshot())
        baseline.literal_result(graph, result, q, case)
        assert baseline.comparable(result) == baseline.comparable(expected)
        assert len(service.memory) == 1 and service.memory.get(result.analysis_id) == result and service.memory.get(result.analysis_id) is not result
        assert graph.to_dict() == pristine == service.engine.graph.to_dict()
        counts = result.metadata["backend_analysis_execution"]
        assert result.metadata["computation_backend"] == "snap"
        assert result.metadata["backend_native_query_mode"] == "snap_isolated_worker_tneanet_edge_ids"
        assert counts["walks_attempted"] == counts["walks_succeeded"] == drives["selected"] > 0
        assert counts["walks_failed"] == counts["parity_failures"] == 0
        assert counts["parity_verified_walks"] == drives["parity"] == (counts["walks_succeeded"] if parity else 0)
        reads = sum(len(c["occurrences"]) for c in calls)
        assert counts["native_adjacency_lookups"] == measured["native_adjacency_lookups"] == walks["native_adjacency_lookups"] == len(calls) > 0
        assert counts["native_edge_occurrences_read"] == measured["native_edge_occurrences_read"] == walks["native_edge_occurrences_read"] == reads
        assert measured["outgoing_native_edge_id_lookups"] == sum(c["direction"] in ("outgoing","both") for c in calls)
        assert measured["incoming_native_edge_id_lookups"] == sum(c["direction"] in ("incoming","both") for c in calls)
        assert (reads == 0) == (case[0] == "isolated")
        if case[0] == "impact":
            assert counts["canonical_cycle_scan"]["computation_backend"] == "python_canonical"
        assert "snap" not in sys.modules
        receipt = {"result":result.to_dict(), "actual_rpc":calls, "kernel_drives":drives, "worker_delta":measured,
                   "traversal_delta":walks, "reference_parity":True, "literal_oracle":True,
                   "internal_parity":parity, "native_scc_claim":False, "container_id":cid}
    return {**receipt,"container_removed":True}


@pytest.mark.parametrize("case", CASES, ids=[c[0] for c in CASES])
def test_live_public_query(case, record_testsuite_property):
    emit(record_testsuite_property,"query_"+case[0],execute_case(case,True))


def test_without_internal_parity(record_testsuite_property):
    emit(record_testsuite_property,"without_internal_parity",execute_case(CASES[1],False))


def test_invalid_public_query(record_testsuite_property):
    with worker_service(baseline.fixture()) as (service,traversal,adapter,cid,_):
        first=service.analyze(baseline.query(CASES[1]))
        prior=first.to_dict()
        before=adapter.native_adjacency_report()
        for q in (GraphQuery("empty",QueryType.DEPENDENCY,[]),
                  GraphQuery("absent",QueryType.DEPENDENCY,["X"]),
                  GraphQuery("no-target",QueryType.PATH,["A"]),
                  GraphQuery("bad-target",QueryType.PATH,["A"],{"target_entity":"X"}),
                  GraphQuery("duplicate",QueryType.IMPACT,["A","A"])):
            with pytest.raises(ValueError):
                service.analyze(q)
            assert adapter.native_adjacency_report()==before
            assert len(service.memory)==1 and service.memory.get(first.analysis_id).to_dict()==prior
    emit(record_testsuite_property,"rejection",{"cases":5,"no_new_publication":True,"container_removed":True})


@pytest.mark.parametrize("location",["caller","owned","after_computation"])
def test_mutation_prior_preserved(location,record_testsuite_property):
    graph=baseline.fixture()
    with worker_service(graph) as (service,traversal,adapter,cid,_):
        first=service.analyze(baseline.query(CASES[1]))
        prior=first.to_dict()
        before=adapter.native_adjacency_report()
        q=GraphQuery("mutation",QueryType.DEPENDENCY,["A"])
        if location=="after_computation":
            analyzer=service.engine._analyzers[QueryType.DEPENDENCY]
            original=analyzer.analyze
            def change(request):
                value=original(request)
                graph.edges[0].metadata["line"]=777
                return value
            with patch.object(analyzer,"analyze",change):
                with pytest.raises(RuntimeError,match="canonical_graph_changed:after_analysis"):
                    service.analyze(q)
            assert delta(before,adapter.native_adjacency_report())["native_adjacency_lookups"]>0
        else:
            target=graph if location=="caller" else service.engine.graph
            target.edges[0].metadata["line"]=999
            msg="canonical_graph_changed" if location=="caller" else "canonical_snapshot_changed"
            with pytest.raises(RuntimeError,match=msg+":before_analysis"):
                service.analyze(q)
            assert adapter.native_adjacency_report()==before
        assert len(service.memory)==1 and service.memory.get(first.analysis_id).to_dict()==prior
    emit(record_testsuite_property,"mutation_"+location,{"prior_preserved":True,"no_new_publication":True,"container_removed":True})


def test_corrupt_rpc_response(record_testsuite_property):
    with worker_service(baseline.fixture()) as (service,_,adapter,cid,_):
        first=service.analyze(baseline.query(CASES[1]))
        prior=first.to_dict()
        original=adapter._request
        changed=[]
        def corrupt(operation,**payload):
            value=original(operation,**payload)
            if operation=="adjacency" and value["records"]:
                value["records"][0]["occurrence"]=999
                changed.append(True)
            return value
        with patch.object(adapter,"_request",corrupt):
            with pytest.raises(SNAPWorkerProtocolError,match="snap_worker_edge_occurrence_invalid_or_duplicate"):
                service.analyze(GraphQuery("corrupt",QueryType.DEPENDENCY,["A"]))
        assert changed and len(service.memory)==1 and service.memory.get(first.analysis_id).to_dict()==prior
    emit(record_testsuite_property,"corrupted_response",{"live_rpc_completed_before_test_corruption":True,
        "worker_native_state_mutated":False,"no_new_publication":True,"container_removed":True})


def test_worker_killed_no_fallback(record_testsuite_property):
    with worker_service(baseline.fixture()) as (service,_,adapter,cid,_):
        first=service.analyze(baseline.query(CASES[1]))
        prior=first.to_dict()
        docker("kill",cid)
        with pytest.raises(SNAPWorkerProtocolError):
            service.analyze(GraphQuery("worker-dead",QueryType.DEPENDENCY,["A"]))
        assert len(service.memory)==1 and service.memory.get(first.analysis_id).to_dict()==prior
    emit(record_testsuite_property,"worker_killed",{"actual_container_killed":True,"no_fallback":True,
        "prior_preserved":True,"container_removed":True})


def test_unconfigured_and_missing_image(record_testsuite_property):
    assert importlib.util.find_spec("snap") is None
    with patch.dict(os.environ,{"AE32C_SNAP_WORKER_IMAGE":""}):
        with pytest.raises(native.BackendUnavailableError):
            SemanticGraphAnalysisService(baseline.fixture(),traversal_backend="snap")
    missing="ae46-p82c-absent:"+os.environ["AE46_SOURCE_SHA"][:12]
    assert docker("image","inspect",missing,check=False).returncode!=0
    with patch.dict(os.environ,{"AE32C_SNAP_WORKER_IMAGE":missing}):
        with pytest.raises(SNAPWorkerProtocolError):
            SemanticGraphAnalysisService(baseline.fixture(),traversal_backend="snap")
    emit(record_testsuite_property,"unavailable",{"unconfigured_host_refused":True,"missing_image_refused":True,
        "in_process_snap_live":False,"canonical_fallback_native_credit":False})


def test_constructor_failure_releases_container(record_testsuite_property):
    real=BackendFactory.create
    captured=[]
    def create(factory,name,context):
        adapter=real(factory,name,context)
        assert type(adapter) is SNAPWorkerAdapter
        cid,_=inspect_worker(adapter)
        captured.append((adapter,cid))
        def fail_export():
            raise RuntimeError("controlled post-acquisition export failure")
        adapter.export=fail_export
        return adapter
    with patch.object(BackendFactory,"create",create):
        with pytest.raises(RuntimeError,match="controlled post-acquisition export failure"):
            SemanticGraphAnalysisService(baseline.fixture(),traversal_backend="snap")
    adapter,cid=captured[0]
    assert len(captured)==1 and adapter._process is None
    gone(cid)
    emit(record_testsuite_property,"constructor_cleanup",{"real_worker_acquired":True,"container_id":cid,"container_removed":True})
