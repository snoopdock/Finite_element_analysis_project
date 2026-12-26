"""Fail-closed independent check of the dedicated isolated-worker pytest receipt."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

REPORTS=Path("reports/p8_2c")
TEST="tests/structural_organization/test_p8_2c_live_snap_public_service.py"
LABELS=("structural","dependency","path","impact","incoming","both","isolated","relation","depth","step_bound","unreachable")
LOCATIONS=("caller","owned","after_computation")
EXPECTED_CASES={"test_source_and_real_container","test_without_internal_parity","test_invalid_public_query",
    "test_corrupt_rpc_response","test_worker_killed_no_fallback","test_unconfigured_and_missing_image",
    "test_constructor_failure_releases_container",
    *("test_live_public_query["+label+"]" for label in LABELS),
    *("test_mutation_prior_preserved["+loc+"]" for loc in LOCATIONS)}
EXPECTED={"p8_2c_"+label for label in ("environment","without_internal_parity","rejection",
    "corrupted_response","worker_killed","unavailable","constructor_cleanup",
    *("query_"+label for label in LABELS),*("mutation_"+loc for loc in LOCATIONS))}


def write_status(status):
    REPORTS.mkdir(parents=True,exist_ok=True)
    tmp=REPORTS/"status.json.tmp"
    tmp.write_text(json.dumps(status,indent=2,sort_keys=True)+"\n")
    tmp.replace(REPORTS/"status.json")


def verify_xml(path, source, image):
    root=ET.parse(path).getroot()
    cases=root.findall(".//testcase")
    names=[c.attrib["name"] for c in cases]
    assert len(names)==len(EXPECTED_CASES)==21 and set(names)==EXPECTED_CASES
    assert all(not any(c.find(k) is not None for k in ("failure","error","skipped")) for c in cases)
    props=[p for p in root.findall(".//property") if p.attrib["name"].startswith("p8_2c_")]
    assert len(props)==len(EXPECTED)==21 and {p.attrib["name"] for p in props}==EXPECTED
    values={p.attrib["name"]:json.loads(p.attrib["value"]) for p in props}
    assert all(v["source"]==source and v["image_id"]==image and v["route"]=="snap-isolated-worker" for v in values.values())
    env=values["p8_2c_environment"]
    assert env["direct_tneanet_probe"]["snap"]=="6.0.0" and len(env["direct_tneanet_probe"]["rows"])==12
    assert env["worker"]["python_version"].startswith("3.9.") and env["host_snap_imported"] is False
    assert env["actual_docker_policy"]["image_id"]==image and env["actual_docker_policy"]["network"]=="none"
    assert env["actual_docker_policy"]["mounts"]==[] and env["container_removed"]
    assert env["engine_pins"]==393 and env["bridge_pins"]==46
    for label in (*LABELS,"without_internal_parity"):
        data=values["p8_2c_"+("query_"+label if label in LABELS else label)]
        assert data["reference_parity"] and data["literal_oracle"] and data["container_removed"]
        assert data["native_scc_claim"] is False
        assert data["internal_parity"]==(label in LABELS)
        metrics=data["result"]["metadata"]["backend_analysis_execution"]
        assert data["result"]["metadata"]["computation_backend"]=="snap"
        assert metrics["native_adjacency_lookups"]==len(data["actual_rpc"])>0
        reads=sum(len(c["occurrences"]) for c in data["actual_rpc"])
        assert metrics["native_edge_occurrences_read"]==reads==data["worker_delta"]["native_edge_occurrences_read"]
        assert (reads==0)==(label=="isolated")
        assert metrics["walks_succeeded"]==data["kernel_drives"]["selected"]>0
        assert metrics["parity_verified_walks"]==data["kernel_drives"]["parity"]==(metrics["walks_succeeded"] if label in LABELS else 0)
    for label in ("rejection",*("mutation_"+loc for loc in LOCATIONS),"corrupted_response"):
        assert values["p8_2c_"+label]["no_new_publication"] is True and values["p8_2c_"+label]["container_removed"] is True
    assert values["p8_2c_corrupted_response"]["worker_native_state_mutated"] is False
    assert values["p8_2c_worker_killed"]["actual_container_killed"] and values["p8_2c_worker_killed"]["no_fallback"]
    assert values["p8_2c_constructor_cleanup"]["real_worker_acquired"] and values["p8_2c_constructor_cleanup"]["container_removed"]
    assert values["p8_2c_unavailable"]["unconfigured_host_refused"] and values["p8_2c_unavailable"]["missing_image_refused"]
    assert values["p8_2c_unavailable"]["in_process_snap_live"] is False
    assert values["p8_2c_unavailable"]["canonical_fallback_native_credit"] is False
    return {"tests":len(cases),"properties":len(values),"junit_sha256":hashlib.sha256(path.read_bytes()).hexdigest()}


def execute():
    source=os.environ["AE46_SOURCE_SHA"]
    image=os.environ["AE32C_SNAP_WORKER_IMAGE_ID"]
    status={"source":source,"image_id":image,"route":"snap-isolated-worker",
            "state":"live_tests_started","native_credit":False}
    write_status(status)
    argv=[sys.executable,"-m","pytest","-q","-ra","--junitxml="+str(REPORTS/"targeted.xml"),TEST]
    with (REPORTS/"targeted.log").open("w") as log:
        with subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,errors="replace") as proc:
            for line in proc.stdout:
                print(line,end="",flush=True);log.write(line);log.flush()
            code=proc.wait()
    status["pytest_exit"]=code
    if code:
        status["state"]="native_process_crash" if code<0 else "tests_failed"
        write_status(status)
        return 1
    try:
        measured=verify_xml(REPORTS/"targeted.xml",source,image)
    except Exception as exc:
        status.update(state="receipt_rejected",reason=type(exc).__name__+": "+str(exc))
        write_status(status)
        raise
    status.update(state="native_executed",native_credit=True,**measured)
    write_status(status)
    return 0


if __name__=="__main__":
    raise SystemExit(execute())
