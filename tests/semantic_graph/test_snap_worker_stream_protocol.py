"""Worker-side v4 state/framing tests without a native SNAP dependency.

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
PROTOCOL = "ae32c/snap-worker/v4"
FP = "graph:" + "0" * 32

STUB = r"""
import runpy, sys, types
class Node:
    def __init__(self, graph, ident): self.graph = graph; self.ident = ident
    def GetId(self): return self.ident
    def out(self): return [i for i, e in self.graph.edges.items() if e[0] == self.ident]
    def incoming(self): return [i for i, e in self.graph.edges.items() if e[1] == self.ident]
    def GetOutDeg(self): return len(self.out())
    def GetInDeg(self): return len(self.incoming())
    def GetOutEId(self, index): return self.out()[index]
    def GetInEId(self, index): return self.incoming()[index]
class Edge:
    def __init__(self, graph, ident): self.graph = graph; self.ident = ident
    def GetId(self): return self.ident
    def GetSrcNId(self): return self.graph.edges[self.ident][0]
    def GetDstNId(self): return self.graph.edges[self.ident][1]
class Graph:
    def __init__(self): self.nodes = {}; self.edges = {}; self.lookups = []
    def AddIntAttrN(self, name): pass
    def AddIntAttrE(self, name): pass
    def AddNode(self, ident): self.nodes[ident] = {}
    def AddEdge(self, source, target):
        ident = len(self.edges) + 17
        self.edges[ident] = [source, target, {}]
        return ident
    def AddIntAttrDatN(self, ident, value, name): self.nodes[ident][name] = value
    def AddIntAttrDatE(self, ident, value, name): self.edges[ident][2][name] = value
    # Nontrivial column indices: they must be obtained from the native
    # schema, never guessed. Named getters are deliberately absent.
    def GetAttrIndN(self, name):
        self.lookups.append(("node", name))
        assert len(self.lookups) <= 3
        return {"semantic_record": 5}[name]
    def GetAttrIndE(self, name):
        self.lookups.append(("edge", name))
        assert len(self.lookups) <= 3
        if sys.argv[2] == "duplicate_column": return 9
        return {"semantic_occurrence": 9, "semantic_record": 2}[name]
    def GetIntAttrIndDatN(self, ident, index):
        assert type(index) is int
        return self.nodes[ident][{5: "semantic_record"}[index]]
    def GetIntAttrIndDatE(self, ident, index):
        assert type(index) is int
        return self.edges[ident][2][{9: "semantic_occurrence", 2: "semantic_record"}[index]]
    def GetNodes(self): return len(self.nodes)
    def GetEdges(self): return len(self.edges)
    def GetNI(self, ident): return Node(self, ident)
    def GetEI(self, ident): return Edge(self, ident)
    def Nodes(self): return (Node(self, ident) for ident in self.nodes)
    def Edges(self): return (Edge(self, ident) for ident in self.edges)
    # No native string methods at all: a string-column regression fails.
sys.modules["snap"] = types.SimpleNamespace(TNEANet=types.SimpleNamespace(New=Graph))
module = runpy.run_path(sys.argv[1])
# Small batches force streaming on a tiny graph; actual 16 MiB regression
# is separately exercised by host-side tests and the real full-source run.
state = module["main"].__globals__
state["MAX_BATCH_RECORDS"] = 1
state["_guard_memory"] = lambda: {"test_double": True}
original = state["_handle"]
def handle(message):
    # An unsealed audit must reach the real protocol state guard, not
    # the test double's post-seal instrumentation. Keep the lookup and
    # corruption checks for every audit of an actually sealed graph.
    if message["operation"] == "audit" and state["_GRAPH"] is not None:
        fault = sys.argv[2]
        graph = state["_GRAPH"]
        assert len(graph.lookups) == 3
        if fault == "node_slot":
            graph.nodes[0]["semantic_record"] = 1
        elif fault == "edge_slot":
            graph.edges[17][2]["semantic_record"] = 1
        elif fault == "edge_occurrence":
            graph.edges[17][2]["semantic_occurrence"] = 1
        elif fault == "edge_endpoint":
            graph.edges[17][1] = 1
        elif fault == "payload_bytes":
            raw, digest = state["_NODES"][0]
            state["_NODES"] = ((raw + b" ", digest),) + state["_NODES"][1:]
    return original(message)
state["_handle"] = handle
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


def run_frames(frames, fault="none"):
    data = b"".join(wire(frame) + b"\n" for frame in frames)
    completed = subprocess.run([sys.executable, "-I", "-c", STUB, str(WORKER), fault],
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


def composite_fixture():
    rows, header = fixture()
    edges = [
        {"source": "b", "target": "b", "relation": "R", "attributes": {"雪": [True, None]},
         "metadata": {"line": 7}, "occurrence": i} for i in range(2)
    ]
    edges.append({"source": "b", "target": "a", "relation": "S",
                  "attributes": {}, "metadata": {}, "occurrence": 2})
    digest = hashlib.sha256()
    for prefix, records in ((b"N", rows), (b"E", edges)):
        for record in records:
            digest.update(prefix + wire(record) + b"\n")
    header.update(edge_occurrence_count=len(edges),
                  payload_bytes=sum(len(wire(r)) for r in rows + edges),
                  payload_sha256=digest.hexdigest())
    frames = [header]
    for kind, records in (("nodes", rows), ("edges", edges)):
        for offset, record in enumerate(records):
            frames.append(request("append", len(frames) + 1, kind=kind,
                                  offset=offset, records=[record]))
    frames.append(request("seal", len(frames) + 1))
    return rows, edges, frames


def test_composite_projection_exact_native_slots_and_adjacency():
    rows, edges, frames = composite_fixture()
    frames += [request("audit", 20),
               request("adjacency", 21, node_id="b", direction="both"),
               request("adjacency", 22, node_id="b", direction="incoming"),
               request("close", 23)]
    response = run_frames(frames)
    assert response[len(rows) + len(edges) + 1]["result"]["payload_representation"] == (
        "native_integer_record_slots_and_sealed_json_bytes")
    seal = response[len(rows) + len(edges) + 1]["result"]
    assert seal["native_attribute_access"] == "resolved_integer_column_indices"
    assert seal["native_attribute_columns"] == {"node_record": 5, "edge_occurrence": 9, "edge_record": 2}
    audit = [r["result"] for r in response if r["request_id"] == "20" and r["status"] == "page"]
    assert [p["records"][0] for p in audit if p["kind"] == "nodes"] == rows
    recovered = [dict(r, native_edge_id=17 + i) for i, r in enumerate(edges)]
    assert [p["records"][0] for p in audit if p["kind"] == "edges"] == recovered
    for ident, expected in (("21", recovered), ("22", recovered[:2])):
        records = [r["result"]["records"][0] for r in response
                   if r["request_id"] == ident and r["status"] == "page"]
        assert records == expected  # parallel loops retained, BOTH not duplicated
    assert response[-1]["status"] == "ok"


@pytest.mark.parametrize("fault,reason", [
    ("node_slot", "native_node_record_slot_mismatch"),
    ("edge_slot", "native_edge_record_slot_mismatch"),
    ("edge_occurrence", "native_edge_occurrence_attribute_mismatch"),
    ("edge_endpoint", "native_edge_payload_mismatch"),
    ("payload_bytes", "native_node_payload_commitment_mismatch"),
])
def test_composite_projection_rejects_native_or_sealed_payload_corruption(fault, reason):
    _, _, frames = composite_fixture()
    frames.extend([request("audit", 20), request("metrics", 21)])
    response = run_frames(frames, fault)
    assert response[-1]["status"] == "error"
    assert response[-1]["error_code"] == reason
    assert not any(r["request_id"] == "21" for r in response)


def test_worker_rejects_ambiguous_native_column_mapping_before_seal():
    _, _, frames = composite_fixture()
    frames.append(request("audit", 20))
    response = run_frames(frames, "duplicate_column")
    assert response[-1]["error_code"] == "native_integer_column_indices_invalid"
    assert not any(r["request_id"] == "20" for r in response)
