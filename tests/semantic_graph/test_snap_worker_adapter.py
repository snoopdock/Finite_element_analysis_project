from __future__ import annotations

import hashlib
import json
import os
import threading
import time

import pytest

from audit_engine.semantic_audit.core.semantic_graph import SemanticEdge, SemanticGraph, SemanticNode
from audit_engine.semantic_audit.graph.backend.snap_worker_adapter import (
    SNAPWorkerAdapter,
    SNAPWorkerProtocolError,
    SNAPWorkerTimeoutError,
)


class _FakeStdin:
    def __init__(self, owner):
        self.owner = owner

    def write(self, value):
        self.owner.pending = value

    def flush(self):
        request = json.loads(self.owner.pending)
        operation = request["operation"]
        self.owner.last_operation = operation
        if self.owner.block_flush_operation == operation:
            self.owner.flush_entered.set()
            self.owner.release_io.wait(timeout=3)
        self.owner.requests.append((operation, len(self.owner.pending)))
        pages = []
        if operation == "init":
            self.owner.header = request
            result = {
                "accepted": True, "max_line_bytes": SNAPWorkerAdapter.MAX_LINE_BYTES,
                "max_snapshot_bytes": SNAPWorkerAdapter.MAX_SNAPSHOT_BYTES,
                "max_batch_records": SNAPWorkerAdapter.MAX_BATCH_RECORDS,
                "max_result_bytes": SNAPWorkerAdapter.MAX_RESULT_BYTES,
                "payload_representation": SNAPWorkerAdapter.PAYLOAD_REPRESENTATION,
                "native_attribute_access": SNAPWorkerAdapter.NATIVE_ATTRIBUTE_ACCESS,
            }
        elif operation == "append":
            kind = request["kind"]
            rows = self.owner.rows[kind]
            assert request["offset"] == len(rows)
            rows.extend(request["records"])
            self.owner.bytes_received += sum(len(SNAPWorkerAdapter._json_bytes(r))
                                             for r in request["records"])
            self.owner.batches += 1
            result = {"kind": kind, "next_offset": len(rows),
                      "payload_bytes": self.owner.bytes_received}
            if self.owner.bad_ack:
                result["next_offset"] += 1
        elif operation == "seal":
            header = self.owner.header
            digest = hashlib.sha256()
            for kind in ("nodes", "edges"):
                for r in self.owner.rows[kind]:
                    digest.update((b"N" if kind == "nodes" else b"E")
                                  + SNAPWorkerAdapter._json_bytes(r) + b"\n")
            result = {
                "graph_fingerprint": header["graph_fingerprint"],
                "node_count": len(self.owner.rows["nodes"]),
                "edge_occurrence_count": len(self.owner.rows["edges"]),
                "payload_bytes": self.owner.bytes_received,
                "payload_sha256": digest.hexdigest(),
                "initialization_batches": self.owner.batches,
                "native_attribute_columns": {"node_record": 5, "edge_occurrence": 9, "edge_record": 2},
                "payload_representation": SNAPWorkerAdapter.PAYLOAD_REPRESENTATION,
                "native_attribute_access": SNAPWorkerAdapter.NATIVE_ATTRIBUTE_ACCESS,
                "snap_version": "6.0.0-test-double",
                "python_version": "3.9.test-double",
                "platform": "isolated-test",
            }
            if self.owner.bad_seal:
                result["payload_sha256"] = "0" * 64
        elif operation == "audit":
            # Fake transport peer only; native acceptance comes from real CI.
            nodes = self.owner.rows["nodes"]
            edges = [dict(r, native_edge_id=17 + i)
                     for i, r in enumerate(self.owner.rows["edges"])]
            for kind, records in (("nodes", nodes), ("edges", edges)):
                for offset, record in enumerate(records):
                    pages.append({"kind": kind, "offset": offset, "records": [record]})
            result = {"counts": {"nodes": len(nodes), "edges": len(edges)}}
            if self.owner.bad_page and pages:
                pages[0]["offset"] += 1
        elif operation == "adjacency":
            records = [dict(r, native_edge_id=17 + i)
                       for i, r in enumerate(self.owner.rows["edges"])]
            pages = [{"kind": "records", "offset": i, "records": [r]}
                     for i, r in enumerate(records)]
            result = {"counts": {"records": len(records)}, "metrics": {
                "native_adjacency_lookups": 1,
                "outgoing_native_edge_id_lookups": 1,
                "incoming_native_edge_id_lookups": 0,
                "native_edge_occurrences_read": len(records),
            }}
        elif operation == "metrics":
            result = {"metrics": {
                "native_adjacency_lookups": 1,
                "outgoing_native_edge_id_lookups": 1,
                "incoming_native_edge_id_lookups": 0,
                "native_edge_occurrences_read": 1,
            }}
        elif operation == "close":
            result = {"closed": True}
        else:
            raise AssertionError(operation)

        def frame(status, payload):
            return SNAPWorkerAdapter._json_bytes({
                "schema_version": SNAPWorkerAdapter.PROTOCOL,
                "request_id": request["request_id"],
                "status": status, "result": payload,
            }) + b"\n"

        self.owner.output = [frame("page", p) for p in pages] + [frame("ok", result)]

    def close(self):
        self.owner.stdin_closed = True


class _FakeStdout:
    def __init__(self, owner):
        self.owner = owner

    def readline(self, size=-1):
        if self.owner.block_read_operation == self.owner.last_operation:
            self.owner.read_entered.set()
            self.owner.release_io.wait(timeout=3)
        if not self.owner.output:
            return b""
        result = self.owner.output.pop(0)
        return result if size < 0 else result[:size]

    def close(self):
        self.owner.stdout_closed = True


class _FakeProcess:
    def __init__(self, command, **kwargs):
        self.command = command
        self.kwargs = kwargs
        self.pending = b""
        self.output = []
        self.requests = []
        self.rows = {"nodes": [], "edges": []}
        self.bytes_received = 0
        self.batches = 0
        self.bad_ack = self.bad_seal = self.bad_page = False
        self.stdin = _FakeStdin(self)
        self.stdout = _FakeStdout(self)
        self.returncode = None
        self.last_operation = None
        self.block_flush_operation = None
        self.block_read_operation = None
        self.release_io = threading.Event()
        self.flush_entered = threading.Event()
        self.read_entered = threading.Event()
        self.terminated = False
        self.killed = False
        self.events = []
        self.stdin_closed = False
        self.stdout_closed = False

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        self.returncode = 0
        return 0

    def terminate(self):
        self.events.append("docker-client-terminate")
        self.terminated = True
        self.returncode = -15
        self.release_io.set()

    def kill(self):
        self.events.append("docker-client-kill")
        self.killed = True
        self.returncode = -9
        self.release_io.set()


def _graph():
    graph = SemanticGraph()
    graph.add_node(SemanticNode("a", "Module", {"path": "a.py"}, {}))
    graph.add_node(SemanticNode("b", "Module", {"path": "b.py"}, {}))
    graph.add_edge(SemanticEdge("a", "b", "CALLS", {"weight": 1}, {"line": 3}))
    return graph


def test_snap_worker_protocol_rejects_unexposed_mutation_operation():
    """The worker exposes read-only post-init operations, not graph mutation RPCs."""
    from pathlib import Path
    import subprocess
    import sys

    worker = Path(__file__).resolve().parents[2] / "tools" / "snap_worker.py"
    request = {
        "schema_version": SNAPWorkerAdapter.PROTOCOL,
        "request_id": "mutation-probe",
        "operation": "mutate",
        "graph_fingerprint": "graph:" + "0" * 32,
    }
    completed = subprocess.run(
        [sys.executable, str(worker)],
        input=json.dumps(request) + "\n",
        capture_output=True,
        text=True,
        timeout=5,
        check=False,
    )
    assert completed.returncode == 0
    frames = [json.loads(line) for line in completed.stdout.splitlines() if line.strip()]
    assert len(frames) == 1
    assert frames[0]["status"] == "error"
    assert frames[0]["error_code"] == "request_schema_invalid"


def test_snap_worker_adapter_uses_restricted_container_and_versioned_protocol(monkeypatch):
    captured = {}

    def fake_popen(command, **kwargs):
        process = _FakeProcess(command, **kwargs)
        captured["process"] = process
        if "--cidfile" in command:
            cidfile = command[command.index("--cidfile") + 1]
            with open(cidfile, "w", encoding="ascii") as handle:
                handle.write("fake-container-id")
        return process

    def fake_run(command, **kwargs):
        captured.setdefault("docker_calls", []).append((command, kwargs))
        process = captured.get("process")
        if process is not None:
            process.events.append("docker-rm-force")
            process.returncode = -9
            process.killed = True
            process.release_io.set()
        return type("Completed", (), {"returncode": 0})()

    monkeypatch.setattr(
        "audit_engine.semantic_audit.graph.backend.snap_worker_adapter.subprocess.run",
        fake_run,
    )
    monkeypatch.setenv("AE32C_SNAP_WORKER_IMAGE", "ae32c-snap-worker:test")
    monkeypatch.setattr("audit_engine.semantic_audit.graph.backend.snap_worker_adapter.shutil.which",
                        lambda name: "/usr/bin/docker")
    monkeypatch.setattr("audit_engine.semantic_audit.graph.backend.snap_worker_adapter.subprocess.Popen",
                        fake_popen)

    adapter = SNAPWorkerAdapter(_graph())
    assert adapter.worker_info["snap_version"] == "6.0.0-test-double"
    assert adapter.worker_info["payload_representation"] == SNAPWorkerAdapter.PAYLOAD_REPRESENTATION
    assert adapter.worker_info["native_attribute_access"] == SNAPWorkerAdapter.NATIVE_ATTRIBUTE_ACCESS
    assert adapter.capabilities()["native_attribute_access"] == SNAPWorkerAdapter.NATIVE_ATTRIBUTE_ACCESS
    assert adapter.capabilities()["attributes_stored_in_native_string_columns"] is False
    assert "native_integer_slots_to_sealed_canonical_json_bytes" in adapter.loss_report()["transformed"]
    assert adapter.is_isolated_worker is True
    nodes = list(adapter.iter_native_nodes())
    edges = list(adapter.iter_native_edges())
    assert len(nodes) == 2
    assert edges == [{
        "occurrence": 0, "source": "a", "target": "b", "relation": "CALLS",
        "attributes": {"weight": 1}, "metadata": {"line": 3},
    }]
    adjacent = adapter.iter_adjacent_edge_occurrences("a", "outgoing")
    assert len(adjacent) == 1
    assert adjacent[0].occurrence_id == 0
    assert adjacent[0].backend_edge_ref == ("snap-worker", 17, 0)
    assert adapter.native_adjacency_report()["native_adjacency_lookups"] == 1

    process = captured["process"]
    command = process.command
    assert "--memory=512m" in command
    assert "--memory-swap=512m" in command
    assert "--network=none" in command
    assert "--ipc=none" in command
    assert "--read-only" in command
    assert "--tmpfs" not in command
    assert "--cap-drop=ALL" in command
    assert "--security-opt=no-new-privileges" in command
    assert "--pull=never" in command
    assert "--init" in command
    assert "--cidfile" in command
    assert os.path.isfile(command[command.index("--cidfile") + 1])
    assert not any(arg.startswith("-v") or arg == "--volume" for arg in command)
    assert process.kwargs["cwd"] != os.getcwd()
    assert set(process.kwargs["env"]) == {"PATH", "HOME"}
    adapter.close()



def _patch_fake_worker(monkeypatch, captured):
    def fake_popen(command, **kwargs):
        process = _FakeProcess(command, **kwargs)
        captured["process"] = process
        if "--cidfile" in command:
            cidfile = command[command.index("--cidfile") + 1]
            with open(cidfile, "w", encoding="ascii") as handle:
                handle.write("fake-container-id")
        return process

    def fake_run(command, **kwargs):
        captured.setdefault("docker_calls", []).append((command, kwargs))
        process = captured.get("process")
        if process is not None:
            process.events.append("docker-rm-force")
            process.returncode = -9
            process.killed = True
            process.release_io.set()
        return type("Completed", (), {"returncode": 0})()

    monkeypatch.setattr(
        "audit_engine.semantic_audit.graph.backend.snap_worker_adapter.subprocess.run",
        fake_run,
    )
    monkeypatch.setenv("AE32C_SNAP_WORKER_IMAGE", "ae32c-snap-worker:test")
    monkeypatch.setattr(
        "audit_engine.semantic_audit.graph.backend.snap_worker_adapter.shutil.which",
        lambda name: "/usr/bin/docker",
    )
    monkeypatch.setattr(
        "audit_engine.semantic_audit.graph.backend.snap_worker_adapter.subprocess.Popen",
        fake_popen,
    )


@pytest.mark.parametrize("blocked_phase", ("flush", "read"))
def test_snap_worker_request_deadline_bounds_pipe_io_and_discards_worker(
    monkeypatch, blocked_phase,
):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    monkeypatch.setenv("AE32C_SNAP_WORKER_REQUEST_TIMEOUT_SECONDS", "0.05")
    adapter = SNAPWorkerAdapter(_graph())
    process = captured["process"]
    if blocked_phase == "flush":
        process.block_flush_operation = "audit"
        entered = process.flush_entered
    else:
        process.block_read_operation = "audit"
        entered = process.read_entered

    started = time.monotonic()
    with pytest.raises(SNAPWorkerTimeoutError, match="snap_worker_request_timeout:audit"):
        adapter._request("audit")
    elapsed = time.monotonic() - started

    assert entered.is_set()
    assert elapsed < 2.0
    assert process.killed
    assert captured["docker_calls"][0][0] == [
        "/usr/bin/docker", "rm", "--force", "fake-container-id",
    ]
    assert process.events[0] == "docker-rm-force"
    assert adapter._process is None
    with pytest.raises(SNAPWorkerProtocolError, match="snap_worker_process_not_running"):
        adapter._request("metrics")


def test_snap_worker_close_deadline_is_bounded(monkeypatch):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    monkeypatch.setenv("AE32C_SNAP_WORKER_REQUEST_TIMEOUT_SECONDS", "0.05")
    adapter = SNAPWorkerAdapter(_graph())
    process = captured["process"]
    process.block_read_operation = "close"

    started = time.monotonic()
    adapter.close()
    elapsed = time.monotonic() - started

    assert process.read_entered.is_set()
    assert elapsed < 2.0
    assert process.killed
    assert captured["docker_calls"][0][0] == [
        "/usr/bin/docker", "rm", "--force", "fake-container-id",
    ]
    assert adapter._process is None


def test_snap_worker_timeout_configuration_is_finite_and_bounded(monkeypatch):
    monkeypatch.setenv("AE32C_SNAP_WORKER_IMAGE", "ae32c-snap-worker:test")
    monkeypatch.setenv("AE32C_SNAP_WORKER_REQUEST_TIMEOUT_SECONDS", "nan")
    monkeypatch.setattr(
        "audit_engine.semantic_audit.graph.backend.snap_worker_adapter.shutil.which",
        lambda name: "/usr/bin/docker",
    )
    with pytest.raises(ValueError, match="snap_worker_request_timeout_out_of_range"):
        SNAPWorkerAdapter(_graph())

    monkeypatch.setenv("AE32C_SNAP_WORKER_REQUEST_TIMEOUT_SECONDS", "601")
    with pytest.raises(ValueError, match="snap_worker_request_timeout_out_of_range"):
        SNAPWorkerAdapter(_graph())


def test_snap_worker_streams_snapshot_larger_than_original_frame(monkeypatch):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    graph = SemanticGraph()
    # UTF-8 bytes, not character count, cross the real historical 16 MiB limit.
    for i in range(18):
        graph.add_node(SemanticNode(str(i), "T", {"text": "雪" * 350000}, {}))
    graph.add_edge(SemanticEdge("0", "0", "R", {}, {"line": 1}))
    graph.add_edge(SemanticEdge("0", "0", "R", {}, {"line": 1}))
    adapter = SNAPWorkerAdapter(graph)
    try:
        transport = adapter.worker_info["transport"]
        assert transport["legacy_init_frame_bytes"] > 16 * 1024 * 1024
        assert transport["payload_bytes"] > 16 * 1024 * 1024
        assert adapter.worker_info["initialization_batches"] > 1
        assert captured["process"].requests[0][0] == "init"
        assert captured["process"].requests[-1][0] == "seal"
        assert max(n for _, n in captured["process"].requests) <= SNAPWorkerAdapter.MAX_LINE_BYTES
        assert list(adapter.iter_native_nodes()) == sorted(
            graph.to_dict()["nodes"], key=lambda n: n["id"])
        edges = list(adapter.iter_native_edges())
        assert len(edges) == 2 and edges[0]["occurrence"] == 0 and edges[1]["occurrence"] == 1
        assert transport["metrics"]["max_response_stream_bytes"] > SNAPWorkerAdapter.MAX_LINE_BYTES
        assert transport["metrics"]["max_response_frame_bytes"] <= SNAPWorkerAdapter.MAX_LINE_BYTES
    finally:
        adapter.close()


def test_snap_worker_rejects_aggregate_over_budget_before_docker(monkeypatch):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    monkeypatch.setattr(SNAPWorkerAdapter, "MAX_SNAPSHOT_BYTES", 100)
    with pytest.raises(SNAPWorkerProtocolError, match="snapshot_exceeds_total_budget"):
        SNAPWorkerAdapter(_graph())
    assert "process" not in captured


def test_snap_worker_rejects_bad_page_and_discards_worker(monkeypatch):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    adapter = SNAPWorkerAdapter(_graph())
    captured["process"].bad_page = True
    with pytest.raises(SNAPWorkerProtocolError, match="response_page_invalid"):
        adapter.refresh_native_audit()
    assert adapter._process is None


@pytest.mark.parametrize("fault,reason", [
    ("bad_ack", "batch_acknowledgement_mismatch"),
    ("bad_seal", "snapshot_commitment_mismatch"),
])
def test_snap_worker_rejects_wrong_snapshot_commitment(monkeypatch, fault, reason):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    original = _FakeProcess.__init__

    def broken_init(self, *args, **kwargs):
        original(self, *args, **kwargs)
        setattr(self, fault, True)

    monkeypatch.setattr(_FakeProcess, "__init__", broken_init)
    with pytest.raises(SNAPWorkerProtocolError, match=reason):
        SNAPWorkerAdapter(_graph())
    assert captured["process"].poll() is not None


def test_snap_worker_preserves_guard_failure_evidence_and_discards_worker(monkeypatch):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    adapter = SNAPWorkerAdapter(_graph())
    process = captured["process"]
    original = process.stdin.flush

    def guarded_flush():
        original()
        request = json.loads(process.pending)
        if request["operation"] == "audit":
            process.output = [adapter._json_bytes({
                "schema_version": adapter.PROTOCOL, "request_id": request["request_id"],
                "status": "error", "error_code": "worker_memory_guard_exceeded",
                "memory": {"peak_rss_bytes": 384 * 1024 * 1024,
                           "cgroup_current_bytes": 256 * 1024 * 1024},
            }) + b"\n"]

    monkeypatch.setattr(process.stdin, "flush", guarded_flush)
    with pytest.raises(SNAPWorkerProtocolError, match="worker_memory_guard_exceeded") as exc:
        adapter.refresh_native_audit()
    evidence = adapter.worker_info["memory_guard_failure"]
    assert evidence["operation"] == "audit"
    assert evidence["memory"]["peak_rss_bytes"] == 384 * 1024 * 1024
    assert "peak_rss_bytes" in str(exc.value)
    assert adapter._process is None


@pytest.mark.parametrize("stage", ["init", "seal", "columns"])
def test_snap_worker_rejects_unqualified_native_access_contract(monkeypatch, stage):
    captured = {}
    _patch_fake_worker(monkeypatch, captured)
    original = _FakeStdin.flush

    def modified_flush(self):
        original(self)
        request = json.loads(self.owner.pending)
        if request["operation"] == ("seal" if stage == "columns" else stage):
            frame = json.loads(self.owner.output[0])
            if stage == "columns":
                frame["result"]["native_attribute_columns"]["edge_record"] = 9
            else:
                frame["result"]["native_attribute_access"] = "named"
            self.owner.output[0] = SNAPWorkerAdapter._json_bytes(frame) + b"\n"

    monkeypatch.setattr(_FakeStdin, "flush", modified_flush)
    with pytest.raises(SNAPWorkerProtocolError, match=(
        "transport_contract_mismatch|snapshot_commitment_mismatch|native_attribute_columns_invalid"
    )):
        SNAPWorkerAdapter(_graph())
    assert captured["process"].poll() is not None
