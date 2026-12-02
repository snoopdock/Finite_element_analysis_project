#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Restricted, bounded streaming JSON-lines worker for SNAP 6.0 / CPython 3.9.

A single immutable snapshot is built incrementally, then sealed. Readback and
adjacency results are streamed in bounded frames; no repository/provider APIs.
"""
from __future__ import print_function

import hashlib
import json
import platform
import sys

PROTOCOL = "ae32c/snap-worker/v4"
PAYLOAD_REPRESENTATION = "native_integer_record_slots_and_sealed_json_bytes"
NATIVE_ATTRIBUTE_ACCESS = "resolved_integer_column_indices"
MIB = 1024 * 1024
MAX_LINE_BYTES = 16 * MIB  # includes the LF
TARGET_FRAME_BYTES = MIB
FRAME_RESERVE_BYTES = 4096
MAX_RECORD_BYTES = MAX_LINE_BYTES - FRAME_RESERVE_BYTES
MAX_BATCH_RECORDS = 1024
MAX_SNAPSHOT_BYTES = 64 * MIB  # sum of canonical record UTF-8 sizes
MAX_RESULT_BYTES = 96 * MIB  # all response frames including envelope/LF
MAX_RESULT_FRAMES = 4096
MAX_NODES = 200000
MAX_EDGES = 1000000
MAX_ADJACENCY_OCCURRENCES = 100000
CONTAINER_MEMORY_BYTES = 512 * MIB
MEMORY_GUARD_BYTES = 384 * MIB

_PROTOCOL_OUT = sys.stdout.buffer
sys.stdout = sys.stderr

_GRAPH = None
_BUILD_GRAPH = None
_NODE_ID_TO_NATIVE = {}
_NATIVE_TO_NODE_ID = {}
_EDGE_ID_TO_OCCURRENCE = {}
_OCCURRENCE_TO_EDGE_ID = {}
# Lossless composite projection: native topology and integer record slots,
# plus worker-owned canonical bytes and independent record commitments.
# Build as lists, seal as tuples of (immutable bytes, immutable SHA-256).
_NODES = []
_EDGES = []
_GRAPH_FINGERPRINT = None
_NODE_RECORD_COLUMN = None
_EDGE_OCCURRENCE_COLUMN = None
_EDGE_RECORD_COLUMN = None
_DECLARED = None
_PAYLOAD_HASH = None
_PAYLOAD_BYTES = 0
_INIT_BATCHES = 0
_METRICS = {
    "native_adjacency_lookups": 0,
    "outgoing_native_edge_id_lookups": 0,
    "incoming_native_edge_id_lookups": 0,
    "native_edge_occurrences_read": 0,
}


def _fail(code):
    raise ValueError(code)


def _json_value(value, label):
    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True,
                          separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError):
        _fail(label + "_not_json_serializable")


def _record_bytes(value):
    return _json_value(value, "record").encode("utf-8")


def _memory_report():
    # Linux ru_maxrss is KiB. Only use a cgroup reading if its limit matches
    # the worker's declared Docker envelope (avoid treating host usage as ours).
    rss = None
    if sys.platform.startswith("linux"):
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    current = None
    for limit_path, current_path in (
        ("/sys/fs/cgroup/memory.max", "/sys/fs/cgroup/memory.current"),
        ("/sys/fs/cgroup/memory/memory.limit_in_bytes",
         "/sys/fs/cgroup/memory/memory.usage_in_bytes"),
    ):
        try:
            with open(limit_path, encoding="ascii") as handle:
                limit = int(handle.read().strip())
            if limit != CONTAINER_MEMORY_BYTES:
                continue
            with open(current_path, encoding="ascii") as handle:
                current = int(handle.read().strip())
            break
        except (OSError, ValueError):
            continue
    return {"peak_rss_bytes": rss, "cgroup_current_bytes": current,
            "guard_bytes": MEMORY_GUARD_BYTES,
            "container_memory_bytes": CONTAINER_MEMORY_BYTES}


def _diagnostic_memory(report):
    """Bounded numeric evidence only; never expose graph or environment contents."""
    result = dict(report)
    for path, key, selected in (
        ("/proc/self/status", "process_kib", {"VmRSS:", "VmHWM:", "RssAnon:", "RssFile:"}),
        ("/sys/fs/cgroup/memory.stat", "cgroup_stat_bytes", {"anon", "file", "kernel", "slab"}),
        ("/sys/fs/cgroup/memory.events", "cgroup_events", {"low", "high", "max", "oom", "oom_kill"}),
    ):
        values = {}
        try:
            with open(path, encoding="ascii") as handle:
                for line in handle:
                    parts = line.split()
                    if len(parts) >= 2 and parts[0] in selected:
                        values[parts[0].rstrip(":")] = int(parts[1])
        except (OSError, ValueError):
            pass
        result[key] = values
    try:
        with open("/sys/fs/cgroup/memory.peak", encoding="ascii") as handle:
            result["cgroup_peak_bytes"] = int(handle.read().strip())
    except (OSError, ValueError):
        result["cgroup_peak_bytes"] = None
    return result


class MemoryGuardError(ValueError):
    def __init__(self, report):
        super().__init__("worker_memory_guard_exceeded")
        self.memory = _diagnostic_memory(report)


def _guard_memory():
    report = _memory_report()
    if any(value is not None and value >= MEMORY_GUARD_BYTES
           for value in (report["peak_rss_bytes"], report["cgroup_current_bytes"])):
        raise MemoryGuardError(report)
    return report


def _valid_hex(value, length):
    return (isinstance(value, str) and len(value) == length
            and all(c in "0123456789abcdef" for c in value))


def _init(message):
    global _BUILD_GRAPH, _DECLARED, _GRAPH_FINGERPRINT, _PAYLOAD_HASH
    if _DECLARED is not None or _GRAPH is not None:
        _fail("worker_already_initialized")
    counts = (message["node_count"], message["edge_occurrence_count"], message["payload_bytes"])
    if any(type(n) is not int or n < 0 for n in counts):
        _fail("snapshot_counts_invalid")
    if any(n > limit for n, limit in zip(counts, (MAX_NODES, MAX_EDGES, MAX_SNAPSHOT_BYTES))):
        _fail("snapshot_exceeds_worker_limits")
    fingerprint = message["graph_fingerprint"]
    if (not isinstance(fingerprint, str) or not fingerprint.startswith("graph:")
            or not _valid_hex(fingerprint[6:], 32)):
        _fail("graph_fingerprint_invalid")
    if not _valid_hex(message["payload_sha256"], 64):
        _fail("snapshot_digest_invalid")

    _guard_memory()
    import snap
    graph = snap.TNEANet.New()
    graph.AddIntAttrN("semantic_record")
    graph.AddIntAttrE("semantic_occurrence")
    graph.AddIntAttrE("semantic_record")
    for accessor in ("GetAttrIndN", "GetAttrIndE", "GetIntAttrIndDatN", "GetIntAttrIndDatE"):
        if not callable(getattr(graph, accessor, None)):
            _fail("snap_python_indexed_attribute_accessor_unavailable:" + accessor)
    _BUILD_GRAPH = graph
    _DECLARED = counts + (message["payload_sha256"],)
    _GRAPH_FINGERPRINT = fingerprint
    _PAYLOAD_HASH = hashlib.sha256()
    return {"accepted": True, "max_line_bytes": MAX_LINE_BYTES,
            "max_snapshot_bytes": MAX_SNAPSHOT_BYTES,
            "max_batch_records": MAX_BATCH_RECORDS,
            "max_result_bytes": MAX_RESULT_BYTES,
            "payload_representation": PAYLOAD_REPRESENTATION,
            "native_attribute_access": NATIVE_ATTRIBUTE_ACCESS,
            "memory": _guard_memory()}


def _append(message):
    global _PAYLOAD_BYTES, _INIT_BATCHES
    if _BUILD_GRAPH is None or _GRAPH is not None:
        _fail("worker_not_building")
    kind, offset, records = message["kind"], message["offset"], message["records"]
    if kind not in ("nodes", "edges"):
        _fail("snapshot_batch_kind_invalid")
    target = _NODES if kind == "nodes" else _EDGES
    limit = _DECLARED[0 if kind == "nodes" else 1]
    if type(offset) is not int or offset != len(target):
        _fail("snapshot_batch_offset_mismatch")
    if not isinstance(records, list) or not 1 <= len(records) <= MAX_BATCH_RECORDS:
        _fail("snapshot_batch_records_invalid")
    if len(target) + len(records) > limit:
        _fail("snapshot_batch_count_exceeded")
    if kind == "edges" and len(_NODES) != _DECLARED[0]:
        _fail("snapshot_nodes_not_complete")
    if kind == "nodes" and _EDGES:
        _fail("snapshot_nodes_after_edges")
    graph = _BUILD_GRAPH
    _guard_memory()
    for record in records:
        raw = _record_bytes(record)
        if len(raw) > MAX_RECORD_BYTES:
            _fail("snapshot_record_exceeds_frame_limit")
        if _PAYLOAD_BYTES + len(raw) > _DECLARED[2]:
            _fail("snapshot_payload_bytes_exceeded")
        if not isinstance(record, dict):
            _fail("snapshot_record_invalid")
        if kind == "nodes":
            if set(record) != {"id", "type", "attributes", "metadata"}:
                _fail("snapshot_node_schema_invalid")
            ident = record["id"]
            if not isinstance(ident, str) or not ident or ident in _NODE_ID_TO_NATIVE:
                _fail("snapshot_node_identity_invalid")
            if not isinstance(record["type"], str) or not record["type"]:
                _fail("snapshot_node_type_invalid")
            index = len(_NODES)
            graph.AddNode(index)
            _NODE_ID_TO_NATIVE[ident] = index
            _NATIVE_TO_NODE_ID[index] = ident
            graph.AddIntAttrDatN(index, index, "semantic_record")
        else:
            if set(record) != {"source", "target", "relation", "attributes", "metadata", "occurrence"}:
                _fail("snapshot_edge_schema_invalid")
            if (record["source"] not in _NODE_ID_TO_NATIVE
                    or record["target"] not in _NODE_ID_TO_NATIVE):
                _fail("snapshot_edge_endpoint_invalid")
            occurrence = record["occurrence"]
            if type(occurrence) is not int or occurrence != len(_EDGES):
                _fail("snapshot_edge_occurrence_invalid")
            if not isinstance(record["relation"], str) or not record["relation"]:
                _fail("snapshot_edge_relation_invalid")
            native_id = int(graph.AddEdge(_NODE_ID_TO_NATIVE[record["source"]],
                                          _NODE_ID_TO_NATIVE[record["target"]]))
            if native_id in _EDGE_ID_TO_OCCURRENCE:
                _fail("native_edge_identity_duplicate")
            _EDGE_ID_TO_OCCURRENCE[native_id] = occurrence
            _OCCURRENCE_TO_EDGE_ID[occurrence] = native_id
            graph.AddIntAttrDatE(native_id, occurrence, "semantic_occurrence")
            graph.AddIntAttrDatE(native_id, occurrence, "semantic_record")
        target.append((raw, hashlib.sha256(raw).digest()))
        _PAYLOAD_HASH.update((b"N" if kind == "nodes" else b"E") + raw + b"\n")
        _PAYLOAD_BYTES += len(raw)
    _INIT_BATCHES += 1
    return {"kind": kind, "next_offset": len(target), "payload_bytes": _PAYLOAD_BYTES,
            "memory": _guard_memory()}


def _seal():
    global _GRAPH, _BUILD_GRAPH, _NODES, _EDGES
    global _NODE_RECORD_COLUMN, _EDGE_OCCURRENCE_COLUMN, _EDGE_RECORD_COLUMN
    if _BUILD_GRAPH is None or _GRAPH is not None:
        _fail("worker_not_building")
    if (len(_NODES), len(_EDGES), _PAYLOAD_BYTES, _PAYLOAD_HASH.hexdigest()) != _DECLARED:
        _fail("snapshot_commitment_mismatch")
    graph = _BUILD_GRAPH
    if int(graph.GetNodes()) != len(_NODES) or int(graph.GetEdges()) != len(_EDGES):
        _fail("native_projection_count_mismatch")
    if _NODES:
        node = graph.GetNI(0)
        if not callable(getattr(node, "GetOutEId", None)) or not callable(getattr(node, "GetInEId", None)):
            _fail("snap_python_tneanet_native_edge_id_accessors_unavailable")
    # Resolve names once after construction. The schema is immutable after
    # sealing; no name-to-TStr conversion is needed in the read hot path.
    columns = (int(graph.GetAttrIndN("semantic_record")),
               int(graph.GetAttrIndE("semantic_occurrence")),
               int(graph.GetAttrIndE("semantic_record")))
    if min(columns) < 0 or columns[1] == columns[2]:
        _fail("native_integer_column_indices_invalid")
    _NODE_RECORD_COLUMN, _EDGE_OCCURRENCE_COLUMN, _EDGE_RECORD_COLUMN = columns
    # A nonzero slot is essential to catch default-zero/incorrect-index
    # behavior. Full independent readback remains mandatory after sealing.
    if _NODES:
        slot = len(_NODES) - 1
        if int(graph.GetIntAttrIndDatN(slot, _NODE_RECORD_COLUMN)) != slot:
            _fail("native_indexed_node_accessor_probe_mismatch")
    if _EDGES:
        slot = len(_EDGES) - 1
        edge_id = _OCCURRENCE_TO_EDGE_ID[slot]
        if (int(graph.GetIntAttrIndDatE(edge_id, _EDGE_OCCURRENCE_COLUMN)) != slot
                or int(graph.GetIntAttrIndDatE(edge_id, _EDGE_RECORD_COLUMN)) != slot):
            _fail("native_indexed_edge_accessor_probe_mismatch")
    _NODES, _EDGES = tuple(_NODES), tuple(_EDGES)
    memory = _diagnostic_memory(_guard_memory())
    _GRAPH, _BUILD_GRAPH = graph, None
    try:
        import importlib.metadata as metadata
        snap_version = metadata.version("snap-stanford")
    except Exception:
        snap_version = "unknown"
    return {"graph_fingerprint": _GRAPH_FINGERPRINT,
            "node_count": len(_NODES), "edge_occurrence_count": len(_EDGES),
            "payload_bytes": _PAYLOAD_BYTES, "payload_sha256": _PAYLOAD_HASH.hexdigest(),
            "initialization_batches": _INIT_BATCHES, "memory": memory,
            "payload_representation": PAYLOAD_REPRESENTATION,
            "native_attribute_access": NATIVE_ATTRIBUTE_ACCESS,
            "native_attribute_columns": {"node_record": _NODE_RECORD_COLUMN,
                                         "edge_occurrence": _EDGE_OCCURRENCE_COLUMN,
                                         "edge_record": _EDGE_RECORD_COLUMN},
            "snap_version": snap_version, "python_version": sys.version.split()[0],
            "platform": platform.platform()}


def _sealed_record(table, slot, kind):
    if not isinstance(table, tuple) or not 0 <= slot < len(table):
        _fail("native_" + kind + "_record_slot_invalid")
    raw, commitment = table[slot]
    if hashlib.sha256(raw).digest() != commitment:
        _fail("native_" + kind + "_payload_commitment_mismatch")
    return json.loads(raw)


def _edge_record(native_edge_id):
    native_edge_id = int(native_edge_id)
    if native_edge_id not in _EDGE_ID_TO_OCCURRENCE:
        _fail("native_adjacency_returned_unknown_edge_id")
    occurrence = _EDGE_ID_TO_OCCURRENCE[native_edge_id]
    if int(_GRAPH.GetIntAttrIndDatE(native_edge_id, _EDGE_OCCURRENCE_COLUMN)) != occurrence:
        _fail("native_edge_occurrence_attribute_mismatch")
    slot = int(_GRAPH.GetIntAttrIndDatE(native_edge_id, _EDGE_RECORD_COLUMN))
    if slot != occurrence or _OCCURRENCE_TO_EDGE_ID.get(slot) != native_edge_id:
        _fail("native_edge_record_slot_mismatch")
    edge = _GRAPH.GetEI(native_edge_id)
    source_native = int(edge.GetSrcNId())
    target_native = int(edge.GetDstNId())
    if source_native not in _NATIVE_TO_NODE_ID or target_native not in _NATIVE_TO_NODE_ID:
        _fail("native_edge_endpoint_unknown")
    # Read actual native endpoints and occurrence first, then resolve the
    # actual native slot to sealed payload bytes; do not substitute a host
    # edge or infer a native edge from the sidecar.
    record = _sealed_record(_EDGES, slot, "edge")
    if (record["occurrence"] != occurrence
            or record["source"] != _NATIVE_TO_NODE_ID[source_native]
            or record["target"] != _NATIVE_TO_NODE_ID[target_native]):
        _fail("native_edge_payload_mismatch")
    return dict(record, native_edge_id=native_edge_id)


def _audit_nodes():
    for node in _GRAPH.Nodes():
        native_id = int(node.GetId())
        if native_id not in _NATIVE_TO_NODE_ID:
            _fail("audit_unknown_native_node")
        slot = int(_GRAPH.GetIntAttrIndDatN(native_id, _NODE_RECORD_COLUMN))
        if slot != native_id:
            _fail("native_node_record_slot_mismatch")
        record = _sealed_record(_NODES, slot, "node")
        if (record["id"] != _NATIVE_TO_NODE_ID[native_id]
                or _NODE_ID_TO_NATIVE.get(record["id"]) != native_id):
            _fail("native_node_payload_mismatch")
        yield record


def _audit_edges():
    for edge in _GRAPH.Edges():
        yield _edge_record(int(edge.GetId()))


def _adjacency_ids(message):
    node_id, direction = message["node_id"], message["direction"]
    if node_id not in _NODE_ID_TO_NATIVE:
        _fail("unknown_semantic_node_id")
    if direction not in ("outgoing", "incoming", "both"):
        _fail("adjacency_direction_invalid")
    node = _GRAPH.GetNI(_NODE_ID_TO_NATIVE[node_id])
    edge_ids = set()
    _METRICS["native_adjacency_lookups"] += 1
    if direction in ("outgoing", "both"):
        _METRICS["outgoing_native_edge_id_lookups"] += 1
        for index in range(int(node.GetOutDeg())):
            edge_ids.add(int(node.GetOutEId(index)))
            if len(edge_ids) > MAX_ADJACENCY_OCCURRENCES:
                _fail("adjacency_result_exceeds_worker_limit")
    if direction in ("incoming", "both"):
        _METRICS["incoming_native_edge_id_lookups"] += 1
        for index in range(int(node.GetInDeg())):
            edge_ids.add(int(node.GetInEId(index)))
            if len(edge_ids) > MAX_ADJACENCY_OCCURRENCES:
                _fail("adjacency_result_exceeds_worker_limit")
    return sorted(edge_ids)


def _frame(request_id, status, result=None, error=None):
    value = {"schema_version": PROTOCOL, "request_id": request_id, "status": status}
    if error is not None:
        value["error_code"] = str(error)[:300]
        value["error_type"] = type(error).__name__
        if isinstance(error, MemoryGuardError):
            value["memory"] = error.memory
    else:
        value["result"] = result
    raw = _record_bytes(value) + b"\n"
    if len(raw) > MAX_LINE_BYTES:
        _fail("response_frame_exceeds_size_limit")
    return raw


def _write(raw):
    _PROTOCOL_OUT.write(raw)
    _PROTOCOL_OUT.flush()


def _stream(request_id, streams, metrics=None):
    """Emit native records in bounded pages, then an exact count commitment."""
    total_bytes = frames = 0
    counts = {}
    for kind, records in streams:
        offset = size = 0
        batch = []

        def send(rows):
            nonlocal total_bytes, frames, offset
            raw = _frame(request_id, "page", {"kind": kind, "offset": offset, "records": rows})
            total_bytes += len(raw)
            frames += 1
            if total_bytes > MAX_RESULT_BYTES - FRAME_RESERVE_BYTES or frames >= MAX_RESULT_FRAMES:
                _fail("response_stream_exceeds_budget")
            _guard_memory()
            _write(raw)
            offset += len(rows)

        for record in records:
            n = len(_record_bytes(record)) + 1
            if n > MAX_LINE_BYTES - FRAME_RESERVE_BYTES:
                _fail("response_record_exceeds_size_limit")
            if batch and (len(batch) >= MAX_BATCH_RECORDS
                          or size + n > TARGET_FRAME_BYTES - FRAME_RESERVE_BYTES):
                send(batch)
                batch, size = [], 0
            batch.append(record)
            size += n
        if batch:
            send(batch)
        counts[kind] = offset
    result = {"counts": counts, "memory": _diagnostic_memory(_guard_memory())}
    if metrics is not None:
        _METRICS["native_edge_occurrences_read"] += counts["records"]
        result["metrics"] = dict(_METRICS)
    raw = _frame(request_id, "ok", result)
    if total_bytes + len(raw) > MAX_RESULT_BYTES:
        _fail("response_stream_exceeds_budget")
    _write(raw)


def _handle(message):
    if not isinstance(message, dict):
        _fail("request_not_object")
    if message.get("schema_version") != PROTOCOL:
        _fail("protocol_version_mismatch")
    request_id = message.get("request_id")
    if not isinstance(request_id, str) or not 1 <= len(request_id) <= 64:
        _fail("request_id_invalid")
    operation = message.get("operation")
    common = {"schema_version", "request_id", "operation", "graph_fingerprint"}
    allowed = {
        "init": common | {"node_count", "edge_occurrence_count", "payload_bytes", "payload_sha256"},
        "append": common | {"kind", "offset", "records"},
        "seal": common,
        "audit": common,
        "adjacency": common | {"node_id", "direction"},
        "metrics": common,
        "close": common,
    }
    if operation not in allowed or set(message) != allowed[operation]:
        _fail("request_schema_invalid")
    if operation == "init":
        return _init(message)
    if message.get("graph_fingerprint") != _GRAPH_FINGERPRINT:
        _fail("graph_fingerprint_mismatch")
    if operation == "close":
        return {"closed": True}
    if operation == "append":
        return _append(message)
    if operation == "seal":
        return _seal()
    if _GRAPH is None:
        _fail("worker_not_initialized")
    if operation == "audit":
        _stream(request_id, (("nodes", _audit_nodes()), ("edges", _audit_edges())))
        return None
    if operation == "adjacency":
        ids = _adjacency_ids(message)
        _stream(request_id, (("records", (_edge_record(i) for i in ids)),), metrics=True)
        return None
    if operation == "metrics":
        return {"metrics": dict(_METRICS), "memory": _guard_memory()}
    _fail("operation_not_allowed")


def main():
    while True:
        raw = sys.stdin.buffer.readline(MAX_LINE_BYTES + 1)
        if not raw:
            break
        if len(raw) > MAX_LINE_BYTES or not raw.endswith(b"\n"):
            _write(_frame(None, "error", error=ValueError("request_too_large_or_incomplete")))
            break  # never interpret the remainder of an oversized line as a new request
        request = None
        try:
            request = json.loads(raw)
            result = _handle(request)
            if result is not None:
                _write(_frame(request["request_id"], "ok", result))
            if request["operation"] == "close":
                break
        except Exception as exc:
            ident = request.get("request_id") if isinstance(request, dict) else None
            if not isinstance(ident, str) or len(ident) > 64:
                ident = None
            _write(_frame(ident, "error", error=exc))
            # A partially initialized graph or incomplete streamed result is
            # never reusable, even if a peer tries another operation.
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
