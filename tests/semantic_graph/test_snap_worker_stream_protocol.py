"""Worker-side v2 state/framing tests without a native SNAP dependency.

A minimal TNEANet test double checks protocol sequencing; real native graph
semantics are qualified independently by E85/E88 and M7.4.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

WORKER = Path(__file__).resolve().parents[2] / "tools" / "snap_worker.py"
PROTOCOL = "ae32c/snap-worker/v2"
FP = "graph:" + "0" * 32

STUB = r"""
import runpy, sys, types
class Node:
    def __init__(self, ident): self.ident = ident
    def GetId(self): return self.ident
    def GetOutEId(self, index): return 0
    def GetInEId(self, index): return 0
class Graph:
    def __init__(self): self.nodes = {}; self.edges = {}
    def AddStrAttrN(self, name): pass
    def AddStrAttrE(self, name): pass
    def AddIntAttrE(self, name): pass
    def AddNode(self, ident): self.nodes[ident] = {}
    def AddEdge(self, source, target):
        ident = len(self.edges); self.edges[ident] = {}; return ident
    def AddStrAttrDatN(self, ident, value, name): self.nodes[ident][name] = value
    def AddStrAttrDatE(self, ident, value, name): self.edges[ident][name] = value
    def AddIntAttrDatE(self, ident, value, name): self.edges[ident][name] = value
    def GetNodes(self): return len(self.nodes)
    def GetEdges(self): return len(self.edges)
    def GetNI(self, ident): return Node(ident)
    def Nodes(self): return (Node(ident) for ident in self.nodes)
    def Edges(self): return iter(())
    def GetStrAttrDatN(self, ident, name): return self.nodes[ident][name]
sys.modules["snap"] = types.SimpleNamespace(TNEANet=types.SimpleNamespace(New=Graph))
module = runpy.run_path(sys.argv[1])
# Small batches force streaming on a tiny graph; actual 16 MiB regression
# is separately exercised by host-side tests and the real full-source run.
state = module["main"].__globals__
state["MAX_BATCH_RECORDS"] = 1
state["_guard_memory"] = lambda: {"test_double": True}
raise SystemExit(module["main"]())
"""


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def request(operation, ident, **payload):
    return {"schema_version": PROTOCOL, "request_id": str(ident),
            "graph_fingerprint": FP, "operation": operation, **payload}


def fixture():
    rows = [{"id": name, "type": "T", "attributes": {"unicode": "雪"},
             "metadata": {"nested": [1, True, None]}} for name in ("b", "a")]
    digest = hashlib.sha256()
    for row in rows:
        digest.update(b"N" + wire(row) + b"\n")
    header = request("init", 1, node_count=2, edge_occurrence_count=0,
                     payload_bytes=sum(len(wire(r)) for r in rows),
                     payload_sha256=digest.hexdigest())
    return rows, header


def run_frames(frames):
    data = b"".join(wire(frame) + b"\n" for frame in frames)
    completed = subprocess.run([sys.executable, "-I", "-c", STUB, str(WORKER)],
                               input=data, capture_output=True, timeout=30, check=False)
    assert completed.returncode == 0, completed.stderr.decode("utf-8", "replace")
    return [json.loads(line) for line in completed.stdout.splitlines()]


def test_worker_seals_exact_digest_and_streams_native_node_readback():
    rows, header = fixture()
    frames = run_frames([header, request("append", 2, kind="nodes", offset=0, records=rows[:1]),
                         request("append", 3, kind="nodes", offset=1, records=rows[1:]),
                         request("seal", 4), request("audit", 5), request("close", 6)])
    assert [r["status"] for r in frames] == ["ok", "ok", "ok", "ok", "page", "page", "ok", "ok"]
    assert frames[3]["result"]["payload_sha256"] == header["payload_sha256"]
    assert [r["result"]["offset"] for r in frames[4:6]] == [0, 1]
    assert [r["result"]["records"][0] for r in frames[4:6]] == rows
    assert frames[6]["result"]["counts"] == {"nodes": 2, "edges": 0}


@pytest.mark.parametrize("fault,reason", [
    ("offset", "snapshot_batch_offset_mismatch"),
    ("duplicate", "snapshot_node_identity_invalid"),
    ("incomplete", "snapshot_commitment_mismatch"),
    ("digest", "snapshot_commitment_mismatch"),
    ("early_audit", "worker_not_initialized"),
    ("edge_first", "snapshot_nodes_not_complete"),
    ("post_seal", "worker_not_building"),
])
def test_worker_rejects_partial_or_invalid_snapshot_and_terminates(fault, reason):
    rows, header = fixture()
    if fault == "digest":
        header["payload_sha256"] = "1" * 64
    frames = [header]
    if fault == "offset":
        frames.append(request("append", 2, kind="nodes", offset=1, records=rows[:1]))
    elif fault == "edge_first":
        header["edge_occurrence_count"] = 1
        frames.append(request("append", 2, kind="edges", offset=0, records=[{}]))
    elif fault == "early_audit":
        frames.append(request("audit", 2))
    else:
        frames.append(request("append", 2, kind="nodes", offset=0, records=rows[:1]))
        if fault != "incomplete":
            second = rows[:1] if fault == "duplicate" else rows[1:]
            frames.append(request("append", 3, kind="nodes", offset=1, records=second))
        frames.append(request("seal", 4))
        if fault == "post_seal":
            frames.append(request("append", 5, kind="nodes", offset=2, records=rows[:1]))
    # No later audit result after a terminal protocol error.
    frames.append(request("audit", 9))
    responses = run_frames(frames)
    assert responses[-1]["status"] == "error"
    assert responses[-1]["error_code"] == reason
    assert not any(r["request_id"] == "9" for r in responses)


def test_worker_oversized_unterminated_frame_cannot_desynchronize():
    data = b" " * (16 * 1024 * 1024 + 1) + b"\n" + wire(request("audit", 2)) + b"\n"
    completed = subprocess.run([sys.executable, str(WORKER)], input=data,
                               capture_output=True, timeout=30, check=False)
    assert completed.returncode == 0
    frames = [json.loads(line) for line in completed.stdout.splitlines()]
    assert len(frames) == 1
    assert frames[0]["error_code"] == "request_too_large_or_incomplete"


def test_worker_advertised_budget_rejects_oversized_snapshot_before_native_import():
    _, header = fixture()
    header["payload_bytes"] = 64 * 1024 * 1024 + 1
    completed = subprocess.run([sys.executable, str(WORKER)], input=wire(header) + b"\n",
                               capture_output=True, timeout=30, check=False)
    assert completed.returncode == 0
    response = json.loads(completed.stdout)
    assert response["error_code"] == "snapshot_exceeds_worker_limits"


def test_worker_guard_error_preserves_numeric_memory_evidence():
    # Invoke the exact guard and frame encoder in a subprocess, with a
    # deterministic counter injection; no native SNAP import is needed.
    code = r"""
import runpy, sys
m = runpy.run_path(sys.argv[1])
g = m["_guard_memory"].__globals__
g["_memory_report"] = lambda: {
    "peak_rss_bytes": 384 * 1024 * 1024,
    "cgroup_current_bytes": 123,
    "guard_bytes": 384 * 1024 * 1024,
    "container_memory_bytes": 512 * 1024 * 1024,
}
g["_diagnostic_memory"] = lambda report: dict(report, cgroup_events={"oom_kill": 0})
try:
    m["_guard_memory"]()
except ValueError as exc:
    m["_write"](m["_frame"]("test", "error", error=exc))
"""
    p = subprocess.run([sys.executable, "-I", "-c", code, str(WORKER)],
                       capture_output=True, timeout=10, check=True)
    frame = json.loads(p.stdout)
    assert frame["error_code"] == "worker_memory_guard_exceeded"
    assert frame["memory"]["peak_rss_bytes"] == 384 * 1024 * 1024
    assert frame["memory"]["cgroup_events"] == {"oom_kill": 0}
