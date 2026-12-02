"""Live Docker lifecycle test for SNAP worker request-timeout cleanup.

This test deliberately launches a disposable worker container that never
answers its first protocol request. It verifies that the adapter's deadline
causes Docker to remove the exact container ID captured by --cidfile.
"""
from __future__ import annotations

import shutil
import subprocess
import time
import uuid
from pathlib import Path

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph
from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import (
    SNAPWorkerAdapter,
    SNAPWorkerTimeoutError,
)


def test_snap_worker_timeout_force_removes_a_real_docker_container(
    monkeypatch, tmp_path: Path,
):
    docker = shutil.which("docker")
    if not docker:
        pytest.skip("Docker CLI is not available")

    original_run = subprocess.run
    daemon = original_run(
        [docker, "info"],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
        timeout=5,
    )
    if daemon.returncode != 0:
        pytest.skip("Docker daemon is not available")

    image = f"ae32c-snap-timeout:{uuid.uuid4().hex[:12]}"
    dockerfile = tmp_path / "Dockerfile"
    stalled_worker = tmp_path / "stall.sh"
    dockerfile.write_text(
        "FROM busybox:1.36.1\n"
        "COPY stall.sh /stall.sh\n"
        'ENTRYPOINT ["/bin/sh", "/stall.sh"]\n',
        encoding="utf-8",
    )
    stalled_worker.write_text(
        "#!/bin/sh\n"
        "while IFS= read -r request; do\n"
        "  sleep 300\n"
        "done\n",
        encoding="utf-8",
    )

    try:
        build = original_run(
            [docker, "build", "--pull", "--quiet", "--tag", image, str(tmp_path)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
            timeout=180,
        )
        assert build.returncode == 0, (
            "could_not_build_stalled_worker_image: "
            + (build.stderr or build.stdout or "")[-2000:]
        )

        removal_calls: list[tuple[list[str], int]] = []

        def tracked_run(command, *args, **kwargs):
            result = original_run(command, *args, **kwargs)
            command_list = list(command)
            if command_list[:3] == [docker, "rm", "--force"]:
                removal_calls.append((command_list, result.returncode))
            return result

        monkeypatch.setattr(
            "audit_engine.semantic_audit.graph.backend.snap_worker_adapter.subprocess.run",
            tracked_run,
        )
        monkeypatch.setenv("AE32C_SNAP_WORKER_IMAGE", image)
        monkeypatch.setenv(
            "AE32C_SNAP_WORKER_REQUEST_TIMEOUT_SECONDS", "3",
        )

        started = time.monotonic()
        with pytest.raises(
            SNAPWorkerTimeoutError,
            match=r"snap_worker_request_timeout:init",
        ):
            SNAPWorkerAdapter(SemanticGraph())
        elapsed = time.monotonic() - started

        assert elapsed < 15.0, f"worker_timeout_cleanup_exceeded_bound:{elapsed:.3f}s"
        assert len(removal_calls) == 1, removal_calls
        command, return_code = removal_calls[0]
        assert command[:3] == [docker, "rm", "--force"]
        assert return_code == 0, f"docker_force_remove_failed:{command!r}"

        container_id = command[3]
        inspected = original_run(
            [docker, "inspect", container_id],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=5,
        )
        assert inspected.returncode != 0, "timed_out_worker_container_still_exists"
    finally:
        original_run(
            [docker, "rmi", "--force", image],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
            timeout=15,
        )


def test_snap_native_attribute_read_allocation_experiment():
    """Controlled read-path experiment; report rather than assume a binding leak.

    Every fresh container constructs exactly the same topology and attributes.
    Only the repeated getter changes. This is diagnostic, not native conformance
    or a performance ranking. No repository graph or credentials enter it.
    """
    import json
    import os
    image = os.environ.get("AE32C_SNAP_WORKER_IMAGE")
    if not image:
        pytest.skip("native SNAP worker image is not configured")
    docker = shutil.which("docker")
    assert docker, "configured native worker requires Docker"
    probe = r"""
import gc, json, resource, sys
import snap
mode = sys.argv[1]
n, sweeps = 8192, 8
payloads = tuple(str(i).zfill(8) + "x" * 504 for i in range(n))
g = snap.TNEANet.New()
g.AddIntAttrE("record")
g.AddStrAttrE("payload")
g.AddNode(0)
g.AddNode(1)
ids = []
for i in range(n):
    e = int(g.AddEdge(0, 1))
    ids.append(e)
    g.AddIntAttrDatE(e, i, "record")
    g.AddStrAttrDatE(e, payloads[i], "payload")
int_column = int(g.GetAttrIndE("record"))
str_column = int(g.GetAttrIndE("payload"))
assert min(int_column, str_column) >= 0
assert int(g.GetIntAttrIndDatE(ids[-1], int_column)) == n - 1
assert g.GetStrAttrIndDatE(ids[-1], str_column) == payloads[-1]
def sample():
    gc.collect()
    rss = {}
    with open("/proc/self/status", encoding="ascii") as f:
        for line in f:
            p = line.split()
            if p and p[0] in ("VmRSS:", "RssAnon:", "VmHWM:"):
                rss[p[0][:-1]] = int(p[1]) * 1024
    rss["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    assert rss["peak_rss_bytes"] < 384 * 1024 * 1024
    return rss
samples = [sample()]
for j in range(sweeps):
    for i, e in enumerate(ids):
        if mode == "string":
            assert g.GetStrAttrDatE(e, "payload") == payloads[i]
        elif mode == "integer":
            assert int(g.GetIntAttrDatE(e, "record")) == i
        elif mode == "indexed_integer":
            assert int(g.GetIntAttrIndDatE(e, int_column)) == i
        elif mode == "indexed_string":
            assert g.GetStrAttrIndDatE(e, str_column) == payloads[i]
        elif mode == "topology":
            edge = g.GetEI(e)
            assert int(edge.GetId()) == e and int(edge.GetSrcNId()) == 0 and int(edge.GetDstNId()) == 1
        else:
            assert len(payloads[i]) == 512
    samples.append(sample())
print(json.dumps({"mode": mode, "edges": n, "sweeps": sweeps,
                  "payload_bytes_per_sweep": n * 512, "samples": samples,
                  "python": sys.version.split()[0]}, sort_keys=True))
"""
    results = {}
    for mode in ("python", "integer", "string", "indexed_integer", "indexed_string", "topology"):
        name = "ae32c-snap-memory-probe-" + uuid.uuid4().hex[:12]
        try:
            completed = subprocess.run(
                [docker, "run", "--rm", "--pull=never", "--name", name,
                 "--network=none", "--ipc=none", "--read-only",
                 "--cap-drop=ALL", "--security-opt=no-new-privileges",
                 "--pids-limit=64", "--memory=512m", "--memory-swap=512m",
                 "--cpus=1", "--user=65534:65534", "--entrypoint", "python",
                 image, "-I", "-B", "-c", probe, mode],
                capture_output=True, text=True, timeout=90, check=False)
            assert completed.returncode == 0, completed.stderr[-2000:]
            result = json.loads(completed.stdout.splitlines()[-1])
            assert result["mode"] == mode and len(result["samples"]) == 9
            assert result["edges"] == 8192 and result["sweeps"] == 8
            results[mode] = result
        finally:
            subprocess.run([docker, "rm", "--force", name], capture_output=True,
                           timeout=5, check=False)
    print("SNAP_NATIVE_READ_ALLOCATION_EXPERIMENT " + json.dumps(results, sort_keys=True), flush=True)
