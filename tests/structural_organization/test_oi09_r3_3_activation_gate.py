"""R3.3 activation gate: characterize remaining v1 consumers, not repair them.

Green characterization of a known defect means the negative evidence is
retained. It is not approval of the defective behavior or default activation.
"""
import json
from unittest.mock import patch

import pytest

import test_f2b6_cumulative_extraction_gate as ledger
import test_oi09_r3_2c1_executor_integration as measured
import test_oi09_r3_2c2_execution_archive as archived
from audit_engine.semantic_audit.evolution import AuditLongTermMemory, AuditMemoryQueryService, MemoryQuery
from audit_engine.semantic_audit.evolution import intent_archive as archive, intent_execution as execution, intent_replay as replay
from audit_engine.semantic_audit.evolution.replay import AnalysisReplayResult, ObligationReplayResult, ReplayStatus
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.integration import reverification_orchestration as bridge
from audit_engine.semantic_audit.integration import OrchestrationIntegrationMemoryRecorder
from audit_engine.semantic_audit.orchestration import AuditBudget, AdaptiveReplanningPolicy, builtin_profile_catalog

wire,digest=measured.wire,measured.digest

PINS={
    "audit_engine/semantic_audit/graph/service.py":"835eb3eaebe64135cc2bd3d9938598241e4e8b33",
    "audit_engine/semantic_audit/evolution/__init__.py":"55d1463bf087f8ff2383f0be7d3396f3f9dd6ab4",
    "audit_engine/semantic_audit/evolution/replay.py":"eb0728eb67e8ff1a7c1831d7076e65bc3a61602e",
    "audit_engine/semantic_audit/evolution/execution.py":"94cb494051f94557686f90a41e15d393211b29c7",
    "audit_engine/semantic_audit/evolution/memory.py":"08ed2eb5944fa2263e7432ddfe2ff55cd49eadcf",
    "audit_engine/semantic_audit/evolution/execution_memory.py":"5d002a9f333e359bd6535fcf22c0bfa3be92eec4",
    "audit_engine/semantic_audit/evolution/memory_queries.py":"560407d756562250ea61a77a137f5f6dfeeca870",
    "audit_engine/semantic_audit/integration/__init__.py":"f860fcbff348e403d9d07e4a6d5b7ac72302dfe7",
    "audit_engine/semantic_audit/integration/reverification_orchestration.py":"189520d76e36a98c7883ccdd519794718258f1c2",
    "audit_engine/semantic_audit/integration/orchestration_memory.py":"d0bc131994b0836e4b880fb526369012085b7d1d",
    "audit_engine/semantic_audit/orchestration/adaptive.py":"89acfa0defb24ba4cf877d6ba5626eb39f31d9c3",
    "audit_engine/semantic_audit/graph/analysis/intent_capture.py":"6422f87859b2c807f365fd944294b3a4f9bd2bd7",
    "audit_engine/semantic_audit/evolution/intent_replay.py":"df5a3e31b5a49b14e40ab6285505004fc1d57a6e",
    "audit_engine/semantic_audit/evolution/legacy_intent.py":"e023bee94b8b0b9c0a086e3cdd7b76f2d7f20bb5",
    "audit_engine/semantic_audit/evolution/intent_execution.py":"909e2b87c405f19825a6381e00d5c501142944c2",
    "audit_engine/semantic_audit/evolution/intent_archive.py":"d5cdc3ed853001ee43acb10a27c57f93a6a0da76",
}

def emit(record,name,value):
    record("oi09_r3_3_"+name,wire(value).decode("ascii"))


def run_bridge(args):
    service=args["verification_service"]
    with patch.object(service,"verify",wraps=service.verify) as verify:
        result=bridge.run_budget_aware_reverification(
            evolution=args["evolution"],assessment=args["assessment"],catalog=args["catalog"],
            after_graph=args["after_graph"],verification_service=service,registry=service.registry,
            profiles=builtin_profile_catalog(),budget=AuditBudget(4,2),
            adaptive_policy=AdaptiveReplanningPolicy(max_replanning_rounds=0))
        assert verify.call_count==0
    return result


def assert_omitted(result):
    records={r.artifact_type:r for r in result.preparation.task_records}
    assert records["verification_receipt"].status is bridge.BridgeTaskStatus.NOT_APPLICABLE
    assert not result.preparation.objectives and not result.preparation.obligations
    assert len(result.reconciliation.items)==1
    assert result.reconciliation.items[0].status is bridge.OrchestratedReceiptStatus.NOT_APPLICABLE
    assert result.reconciliation.unresolved_task_ids==()
    assert result.reconciliation.successor_receipts==()
    assert result.session.status.value=="satisfied" and result.session.total_consumed_verifier_runs==0
    return records


def test_actual_bridge_loss_and_explicit_v2_contrast(tmp_path,record_testsuite_property):
    args,domain=measured.setup("legacy-bound")
    old=next(iter(args["catalog"].analyses.values()))
    before=wire(old.to_dict())
    with patch.object(v2,"capture_analysis",side_effect=AssertionError("unexpected v2 capture")) as spy:
        result=run_bridge(args)
        assert spy.call_count==0
    records=assert_omitted(result)
    assert records["analysis"].status is bridge.BridgeTaskStatus.PREPARED
    assert len(result.preparation.analyses)==1 and result.preparation.analyses[0].status.value=="no_match"
    assert result.preparation.analyses[0].discovered_entities==()
    # Actual legacy memory path is explicit and still preserves this historical
    # projection. It is not an authoritative currentness claim.
    memory=AuditLongTermMemory()
    commit=OrchestrationIntegrationMemoryRecorder().record(
        memory=memory,result=result,snapshot_id=args["evolution"].after_snapshot.snapshot_id)
    path=tmp_path/"v1.json"; memory.write_json(path)
    restored=AuditLongTermMemory.read_json(path)
    assert restored.to_dict()==memory.to_dict() and commit.record_ids
    rec=restored.records_for_artifact("budget_aware_reverification",result.result_id)
    assert len(rec)==1 and rec[0].to_dict()["payload"]==result.to_dict()
    fresh,ev,projection=measured.run(args)
    assert fresh.succeeded and projection["receipts"][0]["decision"]=="refuted"
    assert projection["analyses"][0]["discovered_entities"]==["exp"]
    assert wire(old.to_dict())==before and domain.findings[0].lifecycle_status.value=="open"
    emit(record_testsuite_property,"actual_bridge_loss",
         {"characterization_not_acceptance":True,"legacy_analysis_status":"no_match",
          "legacy_receipt_status":"not_applicable","legacy_session":result.session.status.value,
          "legacy_unresolved":list(result.reconciliation.unresolved_task_ids),"legacy_verifier_runs":0,
          "legacy_memory_readback":True,"v2_hits":["exp"],"v2_receipt":"refuted",
          "v2_execution_sha256":fresh.evidence_sha256,"activation":"hold"})


@pytest.mark.parametrize("status",[
    replay.CaptureReplayStatus.AMBIGUOUS_INTENT,replay.CaptureReplayStatus.INVALID_PROVENANCE,
    replay.CaptureReplayStatus.UNSUPPORTED,replay.CaptureReplayStatus.INCOMPLETE,
    replay.CaptureReplayStatus.EXECUTION_FAILED],ids=lambda s:s.value)
def test_foreign_analysis_status_characterization(status,record_testsuite_property):
    args,_=measured.setup("legacy-bound")
    old=next(iter(args["catalog"].analyses.values()))
    # Deliberate incompatible enum injection at actual legacy bridge seam.
    fake=AnalysisReplayResult(status,old.analysis_id,reason="injected:"+status.value)
    with patch.object(bridge,"replay_analysis",return_value=fake) as injected:
        result=run_bridge(args)
        assert injected.call_count==1
    records=assert_omitted(result)
    assert records["analysis"].status is bridge.BridgeTaskStatus.NOT_APPLICABLE
    assert not result.preparation.analyses
    emit(record_testsuite_property,"foreign_"+status.value,
         {"injected_status":status.value,"analysis":"not_applicable","receipt":"not_applicable",
          "session":result.session.status.value,"unresolved":[],"verifier_runs":0,
          "characterization_not_acceptance":True,"activation":"hold"})


def test_foreign_obligation_status_characterization(record_testsuite_property):
    args,_=measured.setup("legacy-bound")
    old=next(iter(args["catalog"].analyses.values()))
    obligation=next(iter(args["catalog"].obligations.values()))
    out,_,_=measured.run(args)
    context=args["evolution"].after_snapshot.semantic_context
    fresh,_,_=execution._materialize(out.successor_capture,args["after_graph"],context)
    admitted=AnalysisReplayResult(ReplayStatus.REPLAYED,old.analysis_id,analysis=fresh,reason="actual_v2_fixture")
    invalid=ObligationReplayResult(replay.CaptureReplayStatus.AMBIGUOUS_INTENT,obligation.obligation_id,
                                   reason="injected:ambiguous_intent")
    with patch.object(bridge,"replay_analysis",return_value=admitted), \
         patch.object(bridge,"rebase_verification_obligation",return_value=invalid) as injected:
        result=run_bridge(args)
        assert injected.call_count==1
    records=assert_omitted(result)
    assert records["analysis"].status is bridge.BridgeTaskStatus.PREPARED
    assert result.preparation.analyses[0].discovered_entities==("exp",)
    emit(record_testsuite_property,"foreign_obligation",
         {"injected_status":"ambiguous_intent","actual_analysis_hits":["exp"],
          "receipt":"not_applicable","session":result.session.status.value,
          "unresolved":[],"verifier_runs":0,"characterization_not_acceptance":True,"activation":"hold"})


# Exact authorized R3c.4a delta, not a relaxation of the historical pin.
ORDERED_CAPTURE_PATH = "audit_engine/semantic_audit/graph/analysis/intent_capture.py"
ORDERED_CAPTURE_BLOB = "0cefbd2db01434192b028eea0705eb3286564406"


def test_activation_source_pins(record_testsuite_property):
    current = ledger.tree_rows()
    rows = {path: oid for path, mode, oid in current}
    expected = dict(PINS)
    assert PINS[ORDERED_CAPTURE_PATH] == "6422f87859b2c807f365fd944294b3a4f9bd2bd7"
    # Check the ordered-capture revision before applying the retention change.
    intermediate = ledger.p10_2h1_prior(ORDERED_CAPTURE_PATH)
    assert ledger.blob_id(intermediate) == ORDERED_CAPTURE_BLOB
    live = ledger.p10_2h1_manifest()["after"][ORDERED_CAPTURE_PATH]
    assert live != ORDERED_CAPTURE_BLOB
    expected[ORDERED_CAPTURE_PATH] = live
    assert {path: rows.get(path) for path in expected} == expected
    measured_integration = ledger.r3d5_measured_rows(current)
    planning = ledger.restore_rows(measured_integration, ledger.OI10_R3D5_ORIGINALS,
                                   ledger.OI10_R3D5_ADDITIONS)
    assert ledger.git_tree(planning) == ledger.OI10_R3D5_BASE_TREE
    archive = ledger.restore_rows(planning, ledger.OI10_R3D4_ORIGINALS,
                                  ledger.OI10_R3D4_ADDITIONS)
    assert ledger.git_tree(archive) == ledger.OI10_R3D4_BASE_TREE
    replay = ledger.restore_rows(archive, ledger.OI10_R3D3_ORIGINALS,
                                 ledger.OI10_R3D3_ADDITIONS)
    assert ledger.git_tree(replay) == ledger.OI10_R3D3_BASE_TREE
    catalog = ledger.restore_rows(replay, ledger.OI10_R3D2_ORIGINALS,
                                  ledger.OI10_R3D2_ADDITIONS)
    assert ledger.git_tree(catalog) == ledger.OI10_R3D2_BASE_TREE
    system = ledger.restore_rows(catalog, ledger.OI10_R3D1_ORIGINALS,
                                 ledger.OI10_R3D1_ADDITIONS)
    assert ledger.git_tree(system) == ledger.OI10_R3D1_BASE_TREE
    canonical = ledger.restore_rows(system, ledger.OI10_R3C5_ORIGINALS,
                                    ledger.OI10_R3C5_ADDITIONS)
    assert ledger.git_tree(canonical) == ledger.OI10_R3C5_BASE_TREE
    corrected = ledger.restore_rows(canonical, ledger.OI10_R3C4B_ORIGINALS,
                                    ledger.OI10_R3C4B_ADDITIONS)
    assert ledger.git_tree(corrected) == ledger.OI10_R3C4B_BASE_TREE
    failed = ledger.restore_rows(corrected, ledger.OI10_R3C4A_C1_ORIGINALS,
                                 ledger.OI10_R3C4A_C1_ADDITIONS)
    assert ledger.git_tree(failed) == ledger.OI10_R3C4A_C1_FAILED_TREE
    historical = ledger.restore_rows(failed, ledger.OI10_R3C4A_ORIGINALS,
                                     ledger.OI10_R3C4A_ADDITIONS)
    assert ledger.git_tree(historical) == ledger.OI10_R3C4A_BASE_TREE
    prior = {path: oid for path, mode, oid in historical}
    assert {path: prior.get(path) for path in PINS} == PINS
    assert {path for path in PINS if rows[path] != prior[path]} == {ORDERED_CAPTURE_PATH}
    emit(record_testsuite_property, "source_scope", {
        "pins": PINS, "current_pins": expected,
        "authorized_delta": {ORDERED_CAPTURE_PATH: {"before": PINS[ORDERED_CAPTURE_PATH],
                                                   "ordered": ORDERED_CAPTURE_BLOB, "after": live}},
        "accepted_integration_tree": ledger.OI10_R3D5_MEASURED_TREE,
        "accepted_planning_tree": ledger.OI10_R3D5_BASE_TREE,
        "accepted_archive_tree": ledger.OI10_R3D4_BASE_TREE,
        "accepted_replay_tree": ledger.OI10_R3D3_BASE_TREE,
        "accepted_catalog_tree": ledger.OI10_R3D2_BASE_TREE,
        "accepted_system_tree": ledger.OI10_R3D1_BASE_TREE,
        "accepted_canonical_tree": ledger.OI10_R3C5_BASE_TREE,
        "accepted_correction_tree": ledger.OI10_R3C4B_BASE_TREE,
        "failed_tree": ledger.OI10_R3C4A_C1_FAILED_TREE,
        "historical_tree": ledger.OI10_R3C4A_BASE_TREE,
        "default_activation": "hold", "external_caller_closure": False,
    })


def test_archive_does_not_index_legacy_artifacts(tmp_path,record_testsuite_property):
    memory=AuditLongTermMemory()
    raw,scope,args=archived.setup()
    old=next(iter(args["catalog"].analyses.values()))
    memory.append_artifact(artifact_type="analysis",artifact_id=old.analysis_id,
                           snapshot_id=args["evolution"].before_snapshot.snapshot_id,payload=old.to_dict())
    prior=memory.to_dict()
    path=tmp_path/"legacy.json";memory.write_json(path)
    initial=path.read_bytes()
    with patch.object(AuditLongTermMemory,"append_artifact",side_effect=AssertionError("unexpected index")) as append, \
         patch.object(AuditLongTermMemory,"append_record",side_effect=AssertionError("unexpected record")) as record:
        key=digest(raw)
        archive.store_archive(tmp_path,raw,expected_archive_sha256=key,**scope)
        result=archive.load_archive(tmp_path,expected_archive_sha256=key,**scope)
        assert append.call_count==record.call_count==0
    assert result.succeeded and path.read_bytes()==initial and memory.to_dict()==prior
    restored=AuditLongTermMemory.read_json(path)
    found=AuditMemoryQueryService(restored).execute(MemoryQuery(artifact_types=("analysis",))).records
    assert len(found)==1 and found[0].artifact_id==old.analysis_id and found[0].to_dict()["payload"]==old.to_dict()
    emit(record_testsuite_property,"memory_isolation",
         {"v1_records":1,"v1_bytes_unchanged":True,"archive_sha256":key,
          "implicit_legacy_index_writes":0,"publication_authorized":False})
