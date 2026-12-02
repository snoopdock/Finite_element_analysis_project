"""Python 3.11 proxy for the isolated CPython 3.9 SNAP worker.

The SNAP native module is never imported into the project interpreter. A
minimal Docker container receives only a JSON graph snapshot and bounded
adjacency requests. The container has no network, no repository mount, a
read-only root filesystem and no Linux capabilities.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import queue
import shutil
import subprocess
import tempfile
import threading
import time
from copy import deepcopy
from typing import Any

from audit_engine.semantic_audit.core.semantic_graph import SemanticGraph
from audit_engine.semantic_audit.graph.analysis.identity import graph_fingerprint
from audit_engine.semantic_audit.graph.analysis.models import TraversalDirection
from audit_engine.semantic_audit.graph.backend.adapter_interface import (
    NativeEdgeOccurrence,
    SemanticGraphAdapter,
)
from audit_engine.semantic_audit.graph.backend.optional_backend_support import (
    NativeAdapterMixin,
    make_projection,
)


class SNAPWorkerProtocolError(RuntimeError):
    """The isolated worker returned a malformed or unsuccessful protocol frame."""


class SNAPWorkerTimeoutError(SNAPWorkerProtocolError):
    """A worker request exceeded its configured wall-clock deadline."""


class SNAPWorkerAdapter(NativeAdapterMixin, SemanticGraphAdapter):
    """Native TNEANet adapter whose implementation runs only in the worker."""

    backend_name = "snap"
    is_isolated_worker = True
    PROTOCOL = "ae32c/snap-worker/v4"
    PAYLOAD_REPRESENTATION = "native_integer_record_slots_and_sealed_json_bytes"
    NATIVE_ATTRIBUTE_ACCESS = "resolved_integer_column_indices"
    MIB = 1024 * 1024
    MAX_LINE_BYTES = 16 * MIB
    TARGET_FRAME_BYTES = MIB
    FRAME_RESERVE_BYTES = 4096
    MAX_RECORD_BYTES = MAX_LINE_BYTES - FRAME_RESERVE_BYTES
    MAX_BATCH_RECORDS = 1024
    MAX_SNAPSHOT_BYTES = 64 * MIB
    MAX_RESULT_BYTES = 96 * MIB
    MAX_RESULT_FRAMES = 4096
    MAX_NODES = 200000
    MAX_EDGES = 1000000
    MAX_ADJACENCY_OCCURRENCES = 100000
    REQUEST_TIMEOUT_ENV = "AE32C_SNAP_WORKER_REQUEST_TIMEOUT_SECONDS"
    DEFAULT_REQUEST_TIMEOUT_SECONDS = 120.0
    MAX_REQUEST_TIMEOUT_SECONDS = 600.0
    CLOSE_REQUEST_TIMEOUT_SECONDS = 5.0
    PROCESS_TERMINATE_TIMEOUT_SECONDS = 1.0

    def __init__(self, graph: SemanticGraph):
        if not isinstance(graph, SemanticGraph):
            raise TypeError("SNAPWorkerAdapter requires a SemanticGraph")
        image = os.environ.get("AE32C_SNAP_WORKER_IMAGE", "").strip()
        raw_timeout = os.environ.get(
            self.REQUEST_TIMEOUT_ENV,
            str(self.DEFAULT_REQUEST_TIMEOUT_SECONDS),
        ).strip()
        try:
            request_timeout = float(raw_timeout)
        except (TypeError, ValueError) as exc:
            raise ValueError("snap_worker_request_timeout_invalid") from exc
        if (
            not math.isfinite(request_timeout)
            or request_timeout <= 0
            or request_timeout > self.MAX_REQUEST_TIMEOUT_SECONDS
        ):
            raise ValueError("snap_worker_request_timeout_out_of_range")

        docker = shutil.which("docker")
        if not image:
            raise RuntimeError("snap_worker_image_not_configured")
        if not docker:
            raise RuntimeError("docker_runtime_not_available_for_snap_worker")

        self.semantic_graph = graph
        self._projection = make_projection(graph)
        self._index = dict(self._projection.node_to_index)
        self._edge_ids = {}
        self._fingerprint = graph_fingerprint(graph)
        self._request_counter = 0
        self._request_timeout_seconds = request_timeout
        self._request_lock = threading.RLock()
        self._audit_cache = None
        self._metrics = {
            "native_adjacency_lookups": 0,
            "outgoing_native_edge_id_lookups": 0,
            "incoming_native_edge_id_lookups": 0,
            "native_edge_occurrences_read": 0,
        }
        self.worker_image = image
        self.worker_info: dict[str, Any] = {}
        self._transport_metrics = {
            "max_request_frame_bytes": 0, "max_response_frame_bytes": 0,
            "max_response_stream_bytes": 0, "response_pages": 0,
        }
        plan = self._snapshot_plan()  # measure and admit before launching Docker
        host_env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": "/nonexistent",
        }
        self._docker_executable = docker
        self._docker_env = host_env
        self._container_state_dir = tempfile.mkdtemp(prefix="ae32c-snap-worker-")
        self._container_id_file = os.path.join(
            self._container_state_dir, "container-id"
        )
        command = [
            docker, "run", "--rm", "--pull=never",
            "--cidfile", self._container_id_file,
            "--init", "-i",
            "--network=none", "--ipc=none", "--read-only",
            "--cap-drop=ALL", "--security-opt=no-new-privileges",
            "--pids-limit=64", "--memory=512m", "--memory-swap=512m", "--cpus=1",
            "--user=65534:65534",
            "--env", "HOME=/tmp",
            "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--env", "PYTHONNOUSERSITE=1",
            image,
        ]
        try:
            self._process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                bufsize=-1,  # binary buffered pipes: enforce actual UTF-8 bytes
                cwd=tempfile.gettempdir(),
                env=host_env,
                close_fds=True,
            )
        except Exception:
            shutil.rmtree(self._container_state_dir, ignore_errors=True)
            raise
        try:
            self.worker_info = self._initialize_snapshot(plan)
            self.worker_info["transport"] = {
                **plan,
                "protocol": self.PROTOCOL,
                "payload_representation": self.PAYLOAD_REPRESENTATION,
                "native_attribute_access": self.NATIVE_ATTRIBUTE_ACCESS,
                "max_frame_bytes": self.MAX_LINE_BYTES,
                "target_frame_bytes": self.TARGET_FRAME_BYTES,
                "max_snapshot_bytes": self.MAX_SNAPSHOT_BYTES,
                "max_result_bytes": self.MAX_RESULT_BYTES,
                "metrics": self._transport_metrics,
            }
            self.worker_info["request_timeout_seconds"] = self._request_timeout_seconds
            self.worker_info["request_timeout_enforced"] = True
            self.worker_info["container_image"] = image
            self.worker_info["container_image_id"] = os.environ.get(
                "AE32C_SNAP_WORKER_IMAGE_ID"
            )
            self.worker_info["container_policy"] = {
                "network": "none",
                "ipc": "none",
                "root_filesystem": "read_only",
                "writable_mounts": [],
                "capabilities": "all_dropped",
                "repository_mount": False,
                "provider_credentials_passed": False,
                "memory_limit": "512m",
                "memory_swap_limit": "512m",
                "cpu_limit": 1,
                "pid_limit": 64,
            }
        except Exception:
            self.close()
            raise

    @staticmethod
    def _json_bytes(value: Any) -> bytes:
        try:
            return json.dumps(value, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":"), allow_nan=False).encode("utf-8")
        except (TypeError, ValueError, UnicodeError) as exc:
            raise SNAPWorkerProtocolError("snap_worker_request_not_json_serializable") from exc

    def _records(self, kind: str):
        if kind == "nodes":
            for item in self._projection.nodes:
                yield {k: item[k] for k in ("id", "type", "attributes", "metadata")}
        else:
            for item in self._projection.edges:
                yield {k: item[k] for k in ("source", "target", "relation", "attributes",
                                           "metadata", "occurrence")}

    def _snapshot_plan(self) -> dict[str, Any]:
        counts = {"node_count": len(self._projection.nodes),
                  "edge_occurrence_count": len(self._projection.edges)}
        if counts["node_count"] > self.MAX_NODES or counts["edge_occurrence_count"] > self.MAX_EDGES:
            raise SNAPWorkerProtocolError("snap_worker_snapshot_count_limit")
        digest = hashlib.sha256()
        total = largest = 0
        for kind in ("nodes", "edges"):
            for record in self._records(kind):
                raw = self._json_bytes(record)
                largest = max(largest, len(raw))
                total += len(raw)
                if largest > self.MAX_RECORD_BYTES:
                    raise SNAPWorkerProtocolError("snap_worker_snapshot_record_exceeds_frame_limit")
                if total > self.MAX_SNAPSHOT_BYTES:
                    raise SNAPWorkerProtocolError("snap_worker_snapshot_exceeds_total_budget")
                digest.update((b"N" if kind == "nodes" else b"E") + raw + b"\n")
        # Exact byte length the old v1 single-frame initialization would have
        # required, without ever constructing that giant string.
        empty_v1 = {"schema_version": "ae32c/snap-worker/v1", "request_id": "1",
                    "operation": "init", "graph_fingerprint": self._fingerprint,
                    "nodes": [], "edges": []}
        old_bytes = (len(self._json_bytes(empty_v1)) + 1 + total
                     + max(0, counts["node_count"] - 1)
                     + max(0, counts["edge_occurrence_count"] - 1))
        return {**counts, "payload_bytes": total, "payload_sha256": digest.hexdigest(),
                "largest_record_bytes": largest, "legacy_init_frame_bytes": old_bytes}

    def _batches(self, kind: str):
        batch, size = [], 0
        for record in self._records(kind):
            n = len(self._json_bytes(record)) + 1
            if batch and (len(batch) >= self.MAX_BATCH_RECORDS
                          or size + n > self.TARGET_FRAME_BYTES - self.FRAME_RESERVE_BYTES):
                yield batch, size - len(batch)
                batch, size = [], 0
            batch.append(record)
            size += n
        if batch:
            yield batch, size - len(batch)

    def _initialize_snapshot(self, plan: dict[str, Any]) -> dict[str, Any]:
        # One shared deadline for the entire transfer, not one full timeout
        # multiplied by an unbounded number of frames.
        deadline = time.monotonic() + self._request_timeout_seconds

        def request(operation, **payload):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise SNAPWorkerTimeoutError("snap_worker_initialization_deadline_exceeded")
            return self._request(operation, timeout_seconds=remaining, **payload)

        header = {k: plan[k] for k in ("node_count", "edge_occurrence_count",
                                       "payload_bytes", "payload_sha256")}
        ack = request("init", **header)
        if (ack.get("accepted") is not True
                or ack.get("max_line_bytes") != self.MAX_LINE_BYTES
                or ack.get("max_snapshot_bytes") != self.MAX_SNAPSHOT_BYTES
                or ack.get("max_batch_records") != self.MAX_BATCH_RECORDS
                or ack.get("max_result_bytes") != self.MAX_RESULT_BYTES
                or ack.get("payload_representation") != self.PAYLOAD_REPRESENTATION
                or ack.get("native_attribute_access") != self.NATIVE_ATTRIBUTE_ACCESS):
            raise SNAPWorkerProtocolError("snap_worker_transport_contract_mismatch")
        total = batches = 0
        for kind in ("nodes", "edges"):
            offset = 0
            for records, size in self._batches(kind):
                response = request("append", kind=kind, offset=offset, records=records)
                offset += len(records)
                total += size
                batches += 1
                if (response.get("kind") != kind or response.get("next_offset") != offset
                        or response.get("payload_bytes") != total):
                    raise SNAPWorkerProtocolError("snap_worker_batch_acknowledgement_mismatch")
        response = request("seal")
        expected = {**header, "graph_fingerprint": self._fingerprint,
                    "initialization_batches": batches,
                    "payload_representation": self.PAYLOAD_REPRESENTATION,
                    "native_attribute_access": self.NATIVE_ATTRIBUTE_ACCESS}
        if total != plan["payload_bytes"] or any(response.get(k) != v for k, v in expected.items()):
            raise SNAPWorkerProtocolError("snap_worker_snapshot_commitment_mismatch")
        columns = response.get("native_attribute_columns")
        if (not isinstance(columns, dict)
                or set(columns) != {"node_record", "edge_occurrence", "edge_record"}
                or any(type(v) is not int or v < 0 for v in columns.values())
                or columns["edge_occurrence"] == columns["edge_record"]):
            raise SNAPWorkerProtocolError("snap_worker_native_attribute_columns_invalid")
        return response

    def _read_result(self, process, operation: str, request_id: str) -> dict[str, Any]:
        """Read a single RPC result with strict byte, sequence and count bounds."""
        expected = None
        if operation == "audit":
            expected = {"nodes": len(self._projection.nodes), "edges": len(self._projection.edges)}
        elif operation == "adjacency":
            expected = {"records": self.MAX_ADJACENCY_OCCURRENCES}
        collected = {k: [] for k in expected} if expected is not None else {}
        total = frames = 0
        edge_phase = False
        while True:
            raw = process.stdout.readline(self.MAX_LINE_BYTES + 1)
            if not raw:
                raise SNAPWorkerProtocolError(
                    f"snap_worker_terminated_without_response:{process.poll()}"
                )
            if len(raw) > self.MAX_LINE_BYTES or not raw.endswith(b"\n"):
                raise SNAPWorkerProtocolError("snap_worker_response_frame_exceeds_size_or_incomplete")
            total += len(raw)
            frames += 1
            if total > self.MAX_RESULT_BYTES or frames > self.MAX_RESULT_FRAMES:
                raise SNAPWorkerProtocolError("snap_worker_response_stream_exceeds_budget")
            self._transport_metrics["max_response_frame_bytes"] = max(
                self._transport_metrics["max_response_frame_bytes"], len(raw))
            try:
                response = json.loads(raw)
            except (UnicodeError, ValueError) as exc:
                raise SNAPWorkerProtocolError("snap_worker_response_not_valid_json") from exc
            if not isinstance(response, dict):
                raise SNAPWorkerProtocolError("snap_worker_response_not_object")
            if response.get("schema_version") != self.PROTOCOL:
                raise SNAPWorkerProtocolError("snap_worker_response_protocol_mismatch")
            if response.get("request_id") != request_id:
                raise SNAPWorkerProtocolError("snap_worker_response_id_mismatch")
            status = response.get("status")
            if status == "error":
                code = response.get("error_code", "unknown_worker_error")
                if code == "worker_memory_guard_exceeded":
                    # Preserve failure-path evidence before process disposal.
                    # Worker telemetry is diagnostic, not trusted graph data.
                    evidence = {
                        "operation": operation, "request_id": request_id,
                        "response_frames_before_error": frames - 1,
                        "response_bytes_including_error": total,
                        "records_received": {k: len(v) for k, v in collected.items()},
                        "memory": response.get("memory"),
                        "last_completed_memory": self.worker_info.get("last_memory"),
                        "snapshot": {k: self.worker_info.get(k) for k in (
                            "node_count", "edge_occurrence_count", "payload_bytes",
                            "initialization_batches")},
                    }
                    self.worker_info["memory_guard_failure"] = evidence
                    raise SNAPWorkerProtocolError(
                        f"snap_worker_error:{code}:" + json.dumps(evidence, sort_keys=True)
                    )
                raise SNAPWorkerProtocolError(f"snap_worker_error:{code}")
            result = response.get("result")
            if not isinstance(result, dict):
                raise SNAPWorkerProtocolError("snap_worker_result_not_object")
            if status == "page":
                kind, offset, records = result.get("kind"), result.get("offset"), result.get("records")
                if (expected is None or not isinstance(kind, str) or kind not in collected
                        or type(offset) is not int or offset != len(collected[kind])
                        or not isinstance(records, list) or not 1 <= len(records) <= self.MAX_BATCH_RECORDS
                        or len(collected[kind]) + len(records) > expected[kind]
                        or any(not isinstance(record, dict) for record in records)):
                    raise SNAPWorkerProtocolError("snap_worker_response_page_invalid")
                if operation == "audit":
                    if kind == "edges":
                        if len(collected["nodes"]) != expected["nodes"]:
                            raise SNAPWorkerProtocolError("snap_worker_response_page_order_invalid")
                        edge_phase = True
                    elif edge_phase:
                        raise SNAPWorkerProtocolError("snap_worker_response_page_order_invalid")
                collected[kind].extend(records)
                self._transport_metrics["response_pages"] += 1
                continue
            if status != "ok":
                raise SNAPWorkerProtocolError("snap_worker_response_status_invalid")
            if expected is not None:
                counts = {k: len(v) for k, v in collected.items()}
                reported = result.get("counts")
                if (not isinstance(reported, dict) or set(reported) != set(counts)
                        or any(type(reported[k]) is not int or reported[k] != v
                               for k, v in counts.items())
                        or (operation == "audit" and counts != expected)):
                    raise SNAPWorkerProtocolError("snap_worker_response_count_commitment_mismatch")
                if operation == "audit":
                    collected["nodes"].sort(key=lambda item: item["id"])
                    collected["edges"].sort(key=lambda item: item["occurrence"])
                result = {**result, **collected}
            self._transport_metrics["max_response_stream_bytes"] = max(
                self._transport_metrics["max_response_stream_bytes"], total)
            return result

    def _force_remove_container(self) -> bool:
        """Force-remove the exact worker container recorded by Docker."""
        cidfile = getattr(self, "_container_id_file", None)
        if not cidfile or not os.path.isfile(cidfile):
            return False
        try:
            with open(cidfile, "r", encoding="ascii") as handle:
                container_id = handle.read().strip()
        except OSError:
            return False
        if not container_id:
            return False

        try:
            result = subprocess.run(
                [self._docker_executable, "rm", "--force", container_id],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                cwd=tempfile.gettempdir(),
                env=self._docker_env,
                check=False,
                timeout=2.0,
            )
            return result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False

    def _stop_process(
        self,
        process: subprocess.Popen,
        exchange_thread: threading.Thread | None = None,
    ) -> None:
        """Stop the exact Docker worker, then release pipes with bounded waits."""
        if getattr(self, "_process", None) is process:
            self._process = None

        if process.poll() is None:
            # Do not rely solely on SIGTERM to the docker CLI: PID 1 inside a
            # container has special signal handling. Force-remove the known
            # container first, which makes Docker send SIGKILL to its main
            # process and remove it even if the worker is not responding.
            self._force_remove_container()
            if process.poll() is None:
                try:
                    process.terminate()
                except (OSError, ProcessLookupError):
                    pass
            try:
                process.wait(timeout=self.PROCESS_TERMINATE_TIMEOUT_SECONDS)
            except subprocess.TimeoutExpired:
                try:
                    process.kill()
                except (OSError, ProcessLookupError):
                    pass
                try:
                    process.wait(timeout=self.PROCESS_TERMINATE_TIMEOUT_SECONDS)
                except Exception:
                    pass
            except Exception:
                try:
                    process.kill()
                    process.wait(timeout=self.PROCESS_TERMINATE_TIMEOUT_SECONDS)
                except Exception:
                    pass

        # Process exit makes a blocked pipe read/write observable as EOF or
        # BrokenPipe. Close streams only after the child has been stopped.
        for stream in (process.stdin, process.stdout):
            if stream is not None:
                try:
                    stream.close()
                except Exception:
                    pass
        if exchange_thread is not None and exchange_thread.is_alive():
            exchange_thread.join(timeout=self.PROCESS_TERMINATE_TIMEOUT_SECONDS)

        state_dir = getattr(self, "_container_state_dir", None)
        if state_dir:
            shutil.rmtree(state_dir, ignore_errors=True)
            self._container_state_dir = None

    def _request(
        self,
        operation: str,
        *,
        timeout_seconds: float | None = None,
        **payload: Any,
    ) -> dict[str, Any]:
        """Perform one serialized JSON-lines RPC under a wall-clock deadline.

        Blocking pipe I/O runs in a daemon thread so the caller can terminate
        the worker when either stdin flush or stdout response stalls. A timed
        out worker is discarded; the adapter never reuses a desynchronized
        protocol stream.
        """
        with self._request_lock:
            process = getattr(self, "_process", None)
            if process is None or process.poll() is not None:
                raise SNAPWorkerProtocolError("snap_worker_process_not_running")

            effective_timeout = (
                self._request_timeout_seconds
                if timeout_seconds is None
                else float(timeout_seconds)
            )
            if (
                not math.isfinite(effective_timeout)
                or effective_timeout <= 0
                or effective_timeout > self.MAX_REQUEST_TIMEOUT_SECONDS
            ):
                raise ValueError("snap_worker_request_timeout_out_of_range")

            self._request_counter += 1
            request_id = str(self._request_counter)
            request = {
                "schema_version": self.PROTOCOL,
                "request_id": request_id,
                "operation": operation,
                "graph_fingerprint": self._fingerprint,
                **payload,
            }
            encoded = self._json_bytes(request) + b"\n"
            if len(encoded) > self.MAX_LINE_BYTES:
                raise SNAPWorkerProtocolError("snap_worker_request_exceeds_size_limit")
            self._transport_metrics["max_request_frame_bytes"] = max(
                self._transport_metrics["max_request_frame_bytes"], len(encoded))
            if process.stdin is None or process.stdout is None:
                raise SNAPWorkerProtocolError(
                    "snap_worker_protocol_stream_unavailable"
                )

            outcome: queue.Queue[tuple[str, Any]] = queue.Queue(maxsize=1)

            def exchange() -> None:
                try:
                    process.stdin.write(encoded)
                    process.stdin.flush()
                    result = self._read_result(process, operation, request_id)
                    outcome.put(("response", result))
                except BaseException as exc:
                    outcome.put(("error", exc))

            exchange_thread = threading.Thread(
                target=exchange,
                name=f"snap-worker-{operation}-{request_id}",
                daemon=True,
            )
            exchange_thread.start()
            try:
                kind, value = outcome.get(timeout=effective_timeout)
            except queue.Empty as exc:
                self._stop_process(process, exchange_thread)
                raise SNAPWorkerTimeoutError(
                    f"snap_worker_request_timeout:{operation}:"
                    f"{effective_timeout:g}s"
                ) from exc

            if kind == "error":
                self._stop_process(process, exchange_thread)
                if isinstance(value, SNAPWorkerProtocolError):
                    raise value
                raise SNAPWorkerProtocolError(
                    f"snap_worker_request_io_failed:{operation}"
                ) from value
            if isinstance(value.get("memory"), dict):
                self.worker_info["last_memory"] = value["memory"]
                # Count completed audits and preserve latest and maximum memory
                # observations, without retaining an unbounded history.
                if operation == "audit":
                    stats = self.worker_info.setdefault("audit_memory", {"completed": 0, "max": {}, "samples": []})
                    stats["completed"] += 1
                    for key in ("peak_rss_bytes", "cgroup_current_bytes", "cgroup_peak_bytes"):
                        observed = value["memory"].get(key)
                        if type(observed) is int:
                            stats["max"][key] = max(stats["max"].get(key, 0), observed)
                    sample = {"audit": stats["completed"],
                              "peak_rss_bytes": value["memory"].get("peak_rss_bytes"),
                              "cgroup_current_bytes": value["memory"].get("cgroup_current_bytes"),
                              "rss_anon_kib": value["memory"].get("process_kib", {}).get("RssAnon")}
                    # A bounded recent history is enough to observe slope.
                    stats["samples"].append(sample)
                    del stats["samples"][:-64]
                    if stats["completed"] == 3:
                        stats["warmup_anchor"] = dict(sample)
                    if stats["completed"] >= 3 and type(sample["rss_anon_kib"]) is int:
                        stats["post_warmup_max_rss_anon_kib"] = max(
                            stats.get("post_warmup_max_rss_anon_kib", 0), sample["rss_anon_kib"])
            return value

    def _ensure_audit(self, *, refresh: bool = False) -> dict[str, Any]:
        if refresh:
            self._audit_cache = None
        if self._audit_cache is None:
            report = self._request("audit")
            nodes, edges = report.get("nodes"), report.get("edges")
            if not isinstance(nodes, list) or not isinstance(edges, list):
                raise SNAPWorkerProtocolError("snap_worker_audit_payload_invalid")
            if len(nodes) != len(self._projection.nodes):
                raise SNAPWorkerProtocolError("snap_worker_audit_node_count_mismatch")
            if len(edges) != len(self._projection.edges):
                raise SNAPWorkerProtocolError("snap_worker_audit_edge_count_mismatch")
            node_map = {item.get("id"): item for item in nodes if isinstance(item, dict)}
            edge_map = {item.get("occurrence"): item for item in edges if isinstance(item, dict)}
            if len(node_map) != len(nodes) or len(edge_map) != len(edges):
                raise SNAPWorkerProtocolError("snap_worker_audit_identity_duplicate")
            audited_map = {
                item["occurrence"]: item["native_edge_id"] for item in edges
            }
            if (any(type(v) is not int for v in audited_map.values())
                    or len(set(audited_map.values())) != len(audited_map)):
                raise SNAPWorkerProtocolError("snap_worker_native_edge_id_invalid_or_duplicate")
            if set(audited_map) != set(range(len(self._projection.edges))):
                raise SNAPWorkerProtocolError("snap_worker_edge_identity_map_incomplete")
            self._edge_ids = audited_map
            # The response is owned by this adapter. Public read APIs still
            # return independent copies, avoiding one redundant full-graph copy.
            self._audit_cache = {"nodes": nodes, "edges": edges}
        return self._audit_cache

    def refresh_native_audit(self) -> None:
        """Re-read the complete worker projection instead of trusting its cache."""
        self._ensure_audit(refresh=True)

    def identity_mapping(self):
        self._ensure_audit()
        return super().identity_mapping()

    def iter_native_nodes(self):
        return iter(deepcopy(self._ensure_audit()["nodes"]))

    def iter_native_edges(self):
        return iter([
            {
                key: deepcopy(value)
                for key, value in item.items()
                if key != "native_edge_id"
            }
            for item in self._ensure_audit()["edges"]
        ])

    def iter_adjacent_edge_occurrences(
        self, node_id: str, direction: TraversalDirection
    ):
        if node_id not in self._index:
            raise KeyError(node_id)
        if isinstance(direction, str):
            direction = TraversalDirection(direction)
        if not isinstance(direction, TraversalDirection):
            raise ValueError("snap_adjacency_direction_invalid")
        result = self._request(
            "adjacency",
            node_id=node_id,
            direction=direction.value,
        )
        records = result.get("records")
        metrics = result.get("metrics")
        if not isinstance(records, list) or not isinstance(metrics, dict):
            raise SNAPWorkerProtocolError("snap_worker_adjacency_payload_invalid")
        self._metrics = dict(metrics)
        output = []
        seen = set()
        for item in records:
            if not isinstance(item, dict):
                raise SNAPWorkerProtocolError("snap_worker_edge_record_invalid")
            occurrence = item.get("occurrence")
            if (type(occurrence) is not int or occurrence in seen
                    or not 0 <= occurrence < len(self._projection.edges)):

                raise SNAPWorkerProtocolError("snap_worker_edge_occurrence_invalid_or_duplicate")
            seen.add(occurrence)
            output.append(NativeEdgeOccurrence(
                occurrence_id=occurrence,
                source_id=item.get("source"),
                target_id=item.get("target"),
                relation_type=item.get("relation"),
                attributes=deepcopy(item.get("attributes")),
                metadata=deepcopy(item.get("metadata")),
                backend_edge_ref=(
                    "snap-worker", item.get("native_edge_id"), occurrence,
                ),
            ))
        return tuple(output)

    def native_adjacency_report(self) -> dict:
        if self._process is None or self._process.poll() is not None:
            return dict(self._metrics)
        result = self._request("metrics")
        metrics = result.get("metrics")
        if isinstance(metrics, dict):
            self._metrics = dict(metrics)
        return dict(self._metrics)

    def capabilities(self):
        result = super().capabilities()
        result.update({
            "backend": "snap",
            "isolated_worker": True,
            "worker_python": self.worker_info.get("python_version"),
            "worker_snap_version": self.worker_info.get("snap_version"),
            "json_attributes_only": True,
            "attributes_stored_as_canonical_json": True,
            "attributes_stored_in_native_string_columns": False,
            "payload_representation": self.PAYLOAD_REPRESENTATION,
            "native_attribute_access": self.NATIVE_ATTRIBUTE_ACCESS,
            "native_adjacency": "TNEANetNodeI.GetOutEId/GetInEId",
            "request_timeout_seconds": self._request_timeout_seconds,
            "request_timeout_enforced": True,
        })
        return result

    def loss_report(self):
        result = super().loss_report()
        result["transformed"].append("native_integer_slots_to_sealed_canonical_json_bytes")
        result["scope"] = (
            "isolated SNAP 6.0 worker; native topology and integer record slots; "
            "sealed worker-owned canonical JSON payloads (not native string columns); "
            "worker-local native edge IDs mapped to snapshot occurrence IDs"
        )
        return result

    def export(self):
        return {
            "backend": "snap",
            "transport": "versioned_json_lines",
            "protocol": self.PROTOCOL,
            "payload_representation": self.PAYLOAD_REPRESENTATION,
            "native_attribute_access": self.NATIVE_ATTRIBUTE_ACCESS,
            "worker_image": self.worker_image,
            "graph_fingerprint": self._fingerprint,
            "request_timeout_seconds": self._request_timeout_seconds,
        }

    def backend_graph(self):
        return self.export()

    def close(self):
        lock = getattr(self, "_request_lock", None)
        if lock is None:
            process = getattr(self, "_process", None)
            if process is not None:
                self._stop_process(process)
            return

        with lock:
            process = getattr(self, "_process", None)
            if process is None:
                return
            try:
                if process.poll() is None:
                    try:
                        # The close RPC uses a short deadline independent of
                        # the larger initialization/adjacency request budget.
                        self._request(
                            "close",
                            timeout_seconds=min(
                                self.CLOSE_REQUEST_TIMEOUT_SECONDS,
                                self._request_timeout_seconds,
                            ),
                        )
                    except SNAPWorkerProtocolError:
                        # _request has already stopped the worker after an
                        # RPC timeout or protocol/pipe failure.
                        pass

                if getattr(self, "_process", None) is process and process.poll() is None:
                    if process.stdin is not None:
                        try:
                            process.stdin.close()
                        except Exception:
                            pass
                    try:
                        process.wait(timeout=self.CLOSE_REQUEST_TIMEOUT_SECONDS)
                    except subprocess.TimeoutExpired:
                        self._stop_process(process)
                    except Exception:
                        self._stop_process(process)

                self._stop_process(process)
            finally:
                if getattr(self, "_process", None) is process:
                    self._process = None

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass
