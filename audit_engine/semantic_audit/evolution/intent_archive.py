"""Explicit detached execution archive, never a current-artifact store.

The reader checks externally anchored bytes and scoped correspondence, not
producer authentication, historical truth, verifier correctness or coverage.
Trusted local directory, single-threaded execution inputs, and external
approval of exact archive/request digests are premises.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import tempfile

from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from . import intent_execution as execution, intent_replay as replay, legacy_intent as legacy

SCHEMA = "semantic_intent_execution_archive/v2"
LIMIT = 32 * 1024 * 1024
COMPONENT_LIMIT = 8 * 1024 * 1024
_require = replay._require
_wire = v2._wire
_sha = v2.sha256
_REQUEST_KEYS = {"schema","route","source_sha256","before_snapshot_sha256","after_snapshot_sha256",
                 "before_context","after_context","plan","backend","historical_analysis",
                 "historical_obligation","historical_receipt","historical_finding","historical_rule","selection_mode"}
_EVIDENCE_KEYS = {"schema","attempt_id","request_sha256","succeeded","replay_link","successor_capture_sha256",
                  "legacy_scheduler_projection","publication_authorized","producer_authenticated","incremental_coverage_established"}
_PROJECTION_KEYS = {"schema_version","execution_id","plan_id","before_snapshot_id","after_snapshot_id","succeeded",
                    "task_executions","replacements","analyses","obligations","receipts","evaluations","findings"}


def _hex(raw, limit):
    _require(type(raw) is str and len(raw) <= 2*limit and
             len(raw)%2 == 0 and re.fullmatch(r"[0-9a-f]*",raw) is not None, "source_wire")
    return bytes.fromhex(raw)


def _source_frame(source):
    route, anchor = execution._source_scope(source)
    if route == "capture":
        cap = source.catalog.get(anchor)
        return {"route":route,"anchor":anchor,"capture":json.loads(replay.encode_bundle(cap)) if cap else None}
    b = source.binding
    # Retain exact rejected bytes too, not a normalized substitute.
    _require(type(b.result_bytes) is bytes and len(b.result_bytes)<=replay.RESULT_LIMIT and
             type(b.binding_bytes) is bytes and len(b.binding_bytes)<=v2.LIMIT and
             (b.original_request_bytes is None or type(b.original_request_bytes) is bytes and
              len(b.original_request_bytes)<=v2.LIMIT), "source_wire")
    return {"route":route,"anchor":anchor,"approved":anchor in source.policy.approved_binding_digests,
            "result_hex":b.result_bytes.hex(),"binding_hex":b.binding_bytes.hex(),
            "request_hex":b.original_request_bytes.hex() if b.original_request_bytes is not None else None}


def _source_check(frame, request, before_graph, before_context, link):
    route, anchor = request["route"], request["source_sha256"]
    _require(type(frame) is dict and frame.get("route")==route and frame.get("anchor")==anchor and
             replay._digest_text(anchor), "source_scope")
    old = _wire(request["historical_analysis"])
    # Successful or incomplete execution needs admitted predecessor semantics.
    status = link["status"] if link else None
    admitted = status in ("replayed","source_absent","target_absent","incomplete")
    if route=="capture":
        _require(set(frame)=={"route","anchor","capture"}, "source_schema")
        cap=frame["capture"]
        if cap is None:
            _require(not admitted, "source_missing")
            return None
        raw=_wire(cap)
        capture=replay._decode_bundle(raw)
        if admitted:
            q,plan,receipt=replay._checked(capture,anchor,before_graph,before_context)
            _require(capture.result_bytes==old, "historical_result_binding")
            return plan.intent_sha256
        # Unadmitted evidence is not promoted by persistence.
        return None
    _require(route=="legacy" and set(frame)=={"route","anchor","approved","result_hex","binding_hex","request_hex"}
             and type(frame["approved"]) is bool, "source_schema")
    binding=legacy.LegacyBinding(_hex(frame["result_hex"],replay.RESULT_LIMIT),
                                 _hex(frame["binding_hex"],v2.LIMIT),
                                 None if frame["request_hex"] is None else _hex(frame["request_hex"],v2.LIMIT))
    if admitted:
        _require(frame["approved"], "source_unapproved")
        # This is consistency checking under an externally trusted archive,
        # not independent authentication of the historical approval claim.
        try:
            q,plan,r,mode=legacy._recover(legacy.LegacyAdmissionPolicy([anchor]),binding,anchor,
                                         before_graph,before_context)
        except ValueError as exc:
            raise replay.CaptureAdmissionError("source_recovery") from exc
        _require(binding.result_bytes==old and link["recovery_mode"]==mode and
                 link["legacy_analysis_id"]==r["analysis_id"] and
                 link["historical_result_sha256"]==_sha(old) and
                 link["effective_intent_sha256"]==plan.intent_sha256, "historical_result_binding")
        return plan.intent_sha256
    return None


def _check(value, expected_request_sha256, before_graph, before_context, after_graph, after_context):
    _require(set(value)=={"schema","request","evidence","source","successor"} and value["schema"]==SCHEMA,
             "archive_schema")
    request,evidence=value["request"],value["evidence"]
    _require(type(request) is dict and set(request)==_REQUEST_KEYS and request["schema"]==execution.REQUEST_SCHEMA,
             "request_schema")
    _require(type(evidence) is dict and set(evidence)==_EVIDENCE_KEYS and evidence["schema"]==execution.EXECUTION_SCHEMA,
             "evidence_schema")
    rq,ev=_wire(request),_wire(evidence)
    _require(len(rq)<=COMPONENT_LIMIT and len(ev)<=COMPONENT_LIMIT, "component_size")
    _require(replay._digest_text(expected_request_sha256) and _sha(rq)==expected_request_sha256==
             evidence["request_sha256"], "request_binding")
    _require(all(evidence[k] is False for k in ("publication_authorized","producer_authenticated",
                                                "incremental_coverage_established")), "authority_claim")
    attempt=evidence["attempt_id"]
    _require(type(attempt) is str and re.fullmatch(r"[0-9a-f]{12}4[0-9a-f]{3}[89ab][0-9a-f]{15}",attempt)
             is not None, "attempt_identity")
    _require(request["before_snapshot_sha256"]==v2._snapshot_sha(before_graph) and
             request["after_snapshot_sha256"]==v2._snapshot_sha(after_graph), "snapshot_binding")
    _require(request["before_context"]==before_context.to_dict() and
             request["after_context"]==after_context.to_dict(), "context_binding")
    old=request["historical_analysis"]
    _require(old["graph_fingerprint"]==replay.graph_fingerprint(before_graph) and
             old["semantic_context"]==before_context.to_dict() and
             old["semantic_context_fingerprint"]==before_context.fingerprint, "historical_scope")
    proj=evidence["legacy_scheduler_projection"]; plan=request["plan"]
    _require(type(proj) is dict and set(proj)==_PROJECTION_KEYS and
             proj["schema_version"]=="semantic_reverification_execution/v1" and
             all(proj[k]==plan[k] for k in ("plan_id","before_snapshot_id","after_snapshot_id")), "projection_scope")
    planned=plan["tasks"]; tasks=proj["task_executions"]
    _require(type(planned) is list and type(tasks) is list and 1<=len(tasks)==len(planned)<=3,
             "task_scope")
    by_id={t["task_id"]:t for t in planned}
    _require(len(by_id)==len(tasks) and {t["task_id"] for t in tasks}==set(by_id), "task_scope")
    kinds=["analysis","verification_receipt","finding"][:len(tasks)]
    _require([t["artifact_type"] for t in tasks]==kinds, "task_order")
    historical=[old,request["historical_receipt"],request["historical_finding"]][:len(tasks)]
    ids=[a[k] for a,k in zip(historical,("analysis_id","receipt_id","finding_id"))]
    for i,t in enumerate(tasks):
        p=by_id[t["task_id"]]; rec=t["reconciliation"]
        _require(t["predecessor_artifact_id"]==p["artifact_id"]==ids[i] and
                 t["artifact_type"]==p["artifact_type"] and t["action"]==p["action"] and
                 p["prerequisite_artifact_ids"]==([] if i==0 else [ids[i-1]]) and
                 rec["artifact_type"]==t["artifact_type"] and
                 rec["predecessor_artifact_id"]==ids[i] and
                 rec["successor_artifact_id"]==t["successor_artifact_id"], "task_binding")
        _require(t["status"] in ("completed","not_applicable","failed","blocked"), "task_status")
        if t["status"]!="completed":
            _require(t["successor_artifact_id"] is None, "unexpected_artifact")
        if i and tasks[i-1]["status"]!="completed":
            expected="not_applicable" if tasks[i-1]["status"]=="not_applicable" else "blocked"
            _require(t["status"]==expected, "prerequisite_status")
    succeeded=all(t["status"] in ("completed","not_applicable") for t in tasks)
    _require(evidence["succeeded"] is proj["succeeded"] is succeeded, "success_disposition")
    link=evidence["replay_link"]
    if link is None:
        _require(tasks[0]["status"]=="failed", "link_status")
    else:
        _require(type(link) is dict and link["publication_authorized"] is False and
                 link["incremental_coverage_established"] is False, "authority_claim")
        if request["route"]=="legacy":
            _require(link["producer_authenticated"] is False, "authority_claim")
        key="binding_sha256" if request["route"]=="legacy" else "predecessor_receipt_sha256"
        schema=legacy.LINK_SCHEMA if request["route"]=="legacy" else replay.REPLAY_SCHEMA
        _require(link["schema"]==schema and link[key]==request["source_sha256"], "link_binding")
        status=link["status"]
        _require(status in {s.value for s in replay.CaptureReplayStatus}, "link_status")
        wanted="completed" if status=="replayed" else "not_applicable" if status in ("source_absent","target_absent") else "failed"
        _require(tasks[0]["status"]==wanted and link["succeeded"] is (wanted!="failed") and
                 link["successor_receipt_sha256"]==evidence["successor_capture_sha256"], "link_status")
        if status=="source_absent":
            _require(not after_graph.has_node(old["source_entities"][0]), "absence_binding")
        elif status=="target_absent":
            _require(old["analysis_type"]=="path" and after_graph.has_node(old["source_entities"][0]) and
                     not after_graph.has_node(old["parameters"]["target_entity"]), "absence_binding")
    intent=_source_check(value["source"],request,before_graph,before_context,link)
    cap=None
    if value["successor"] is not None:
        cap=replay.read_bundle(_wire(value["successor"]),expected_receipt_sha256=evidence["successor_capture_sha256"],
                               predecessor_graph=after_graph,predecessor_context=after_context)
        r=json.loads(cap.receipt_bytes)
        a=json.loads(cap.result_bytes)
        _require(link is not None and link["status"] in ("replayed","incomplete") and
                 r["intent_sha256"]==intent and r["backend"]==request["backend"] and
                 a["query_id"]==old["query_id"] and a["analysis_type"]==old["analysis_type"] and
                 a["source_entities"]==old["source_entities"], "successor_binding")
        _require((r["analysis_status"]=="incomplete")==(link["status"]=="incomplete"), "successor_status")
    else:
        _require(evidence["successor_capture_sha256"] is None and tasks[0]["status"]!="completed", "successor_missing")
    for k in ("analyses","obligations","receipts","evaluations","findings","replacements"):
        _require(type(proj[k]) is list, "projection_shape")
    analysis_done=tasks[0]["status"]=="completed"
    receipt_done=len(tasks)>1 and tasks[1]["status"]=="completed"
    finding_done=len(tasks)>2 and tasks[2]["status"]=="completed"
    _require(len(proj["analyses"])==int(analysis_done) and
             len(proj["obligations"])==len(proj["receipts"])==int(receipt_done) and
             len(proj["evaluations"])==int(finding_done) and
             len(proj["findings"])==int(finding_done and tasks[2]["successor_artifact_id"] is not None),
             "artifact_count")
    if analysis_done:
        _require(cap is not None and _wire(proj["analyses"][0])==cap.result_bytes and
                 proj["analyses"][0]["analysis_id"]==tasks[0]["successor_artifact_id"], "analysis_binding")
    if receipt_done:
        o,r=proj["obligations"][0],proj["receipts"][0]
        _require(r["receipt_id"]==tasks[1]["successor_artifact_id"] and r["obligation_id"]==o["obligation_id"] and
                 r["source_analysis_id"]==o["source_analysis_id"]==tasks[0]["successor_artifact_id"] and
                 r["graph_fingerprint"]==o["graph_fingerprint"]==replay.graph_fingerprint(after_graph) and
                 r["semantic_context_fingerprint"]==o["semantic_context_fingerprint"]==after_context.fingerprint and
                 set(r["evidence_ids"])<=set(o["evidence_ids"]) and
                 r["verifier_id"]==request["historical_receipt"]["verifier_id"] and
                 r["verifier_version"]==request["historical_receipt"]["verifier_version"], "receipt_binding")
    if finding_done:
        e=proj["evaluations"][0]
        _require(e["receipt_id"]==proj["receipts"][0]["receipt_id"] and
                 e["obligation_id"]==proj["obligations"][0]["obligation_id"] and
                 e["rule_id"]==request["historical_rule"]["rule_id"] and
                 e["rule_version"]==request["historical_rule"]["version"], "evaluation_binding")
        if proj["findings"]:
            f=proj["findings"][0]
            _require(f["finding_id"]==tasks[2]["successor_artifact_id"] and f["receipt_id"]==e["receipt_id"] and
                     f["obligation_id"]==e["obligation_id"] and e["disposition"]=="triggered", "finding_binding")
        else:
            _require(e["disposition"] in ("not_triggered","ineligible"), "finding_binding")
    replacements=[{"artifact_type":t["artifact_type"],"predecessor_artifact_id":t["predecessor_artifact_id"],
                   "successor_artifact_id":t["successor_artifact_id"]} for t in tasks if t["successor_artifact_id"] is not None]
    _require(proj["replacements"]==replacements, "replacement_binding")
    return execution.IntentExecutionEvidence(rq,ev,cap)


def read_archive(raw, *, expected_archive_sha256, expected_request_sha256,
                 before_graph, before_context, after_graph, after_context):
    """Independent read without scheduler, verifier, rule or replay execution."""
    _require(type(raw) is bytes and len(raw)<=LIMIT, "wire_size")
    _require(replay._digest_text(expected_archive_sha256) and _sha(raw)==expected_archive_sha256, "archive_digest")
    value=replay._read(raw,LIMIT)
    try:
        return _check(value,expected_request_sha256,before_graph,before_context,after_graph,after_context)
    except replay.CaptureAdmissionError:
        raise
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,RecursionError) as exc:
        raise replay.CaptureAdmissionError("archive_shape") from exc


def execute_archive(**args):
    """Opt-in execution plus framing; no disk writes or authority by itself."""
    before=_source_frame(args["source"])
    out=execution.execute_chain(**args)
    _require(_source_frame(args["source"])==before, "source_changed")
    raw=_wire({"schema":SCHEMA,"request":json.loads(out.request_bytes),"evidence":json.loads(out.evidence_bytes),
               "source":before,"successor":json.loads(replay.encode_bundle(out.successor_capture)) if out.successor_capture else None})
    evolution=args["evolution"]
    verified=read_archive(raw,expected_archive_sha256=_sha(raw),expected_request_sha256=args["expected_request_sha256"],
                          before_graph=args["before_graph"],before_context=evolution.before_snapshot.semantic_context,
                          after_graph=args["after_graph"],after_context=evolution.after_snapshot.semantic_context)
    _require(verified==out, "archive_roundtrip")
    return raw


def _object_path(root, digest):
    _require(replay._digest_text(digest), "archive_digest")
    return Path(root)/(digest+".json")


def load_archive(root, *, expected_archive_sha256, **scope):
    path=_object_path(root,expected_archive_sha256)
    with path.open("rb") as stream:
        raw=stream.read(LIMIT+1)
    return read_archive(raw,expected_archive_sha256=expected_archive_sha256,**scope)


def store_archive(root, raw, *, expected_archive_sha256, **scope):
    """Verified immutable object; atomic no-overwrite publication via hard link.

    Trusted existing directory, same-filesystem temp, fsync file and POSIX
    directory. No portable guarantee of power-loss durability on every FS.
    No fallback to replacing an existing object, no automatic approval.
    """
    read_archive(raw,expected_archive_sha256=expected_archive_sha256,**scope)
    target=_object_path(root,expected_archive_sha256)
    fd,tmp=tempfile.mkstemp(prefix=".intent-",dir=target.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        try:
            os.link(tmp,target)
        except FileExistsError:
            with target.open("rb") as stream:
                _require(stream.read(LIMIT+1)==raw, "object_conflict")
        if os.name=="posix":
            dfd=os.open(target.parent,os.O_RDONLY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
    finally:
        os.unlink(tmp)
    return target
