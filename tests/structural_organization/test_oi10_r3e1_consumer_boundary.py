"""R3e.1: characterize the legacy execution consumers against R3d evidence.

Passing these tests preserves negative evidence; it does not authorize either
route, a change of legacy semantics, or a new executable admission contract.
"""
from dataclasses import replace
import ast
import json
from pathlib import Path
import re
from unittest.mock import patch

import pytest

import oi10_r3d5_installed_probe as probe
import test_f2b6_cumulative_extraction_gate as ledger
from tools.scan_f1_compatibility import scan
from audit_engine.semantic_audit.evolution import (
    AuditLongTermMemory, IncrementalReverificationExecutor,
    ReverificationReplayCatalog,
)
from audit_engine.semantic_audit.evolution import execution as direct
from audit_engine.semantic_audit.evolution import envelope_planning as planning
from audit_engine.semantic_audit.evolution import envelope_replay, envelope_archive
from audit_engine.semantic_audit.evolution.replay import ReplaySelectionMode
from audit_engine.semantic_audit.evolution.service import SemanticGraphEvolutionService
from audit_engine.semantic_audit.evolution.conservative_path import assess_conservative_path
from audit_engine.semantic_audit.integration import reverification_orchestration as bridge
from audit_engine.semantic_audit.graph.analysis import canonical_capture as canonical
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2
from audit_engine.semantic_audit.graph.analysis.context import SemanticContext
from audit_engine.semantic_audit.verification import (
    ObservationContractVerifier, VerificationObligation, VerificationService,
    VerifierRegistry, VerificationDecision,
)
from audit_engine.semantic_audit.rules import RuleEvaluator, SemanticAuditRule, RuleDisposition
from audit_engine.semantic_audit.findings import FindingFactory
from audit_engine.semantic_audit.orchestration import (
    AuditBudget, AdaptiveReplanningPolicy, builtin_profile_catalog,
)

ROOT = Path(__file__).resolve().parents[2]
REV = "9e37873e20a03a444047a67f9630c1f83b7cc481"
PINS = {
    "evolution/__init__.py": "55d1463bf087f8ff2383f0be7d3396f3f9dd6ab4",
    "evolution/envelope_archive.py": "566051fb89edf4b3fd5c665abec3e172b187cc3a",
    "evolution/envelope_catalog.py": "8e40ebdff71fc224bdb7068941b20d7edbf1029e",
    "evolution/envelope_link.py": "99495c5c647a8b0873988162dc282d10232826c6",
    "evolution/envelope_planning.py": "1041ad486d8f26aa4d3d0d96d01f8ac21a37b5ec",
    "evolution/envelope_replay.py": "fc78d063bee7b618bf725d07ebbd09c9b382eed9",
    "evolution/execution.py": "94cb494051f94557686f90a41e15d393211b29c7",
    "evolution/execution_memory.py": "5d002a9f333e359bd6535fcf22c0bfa3be92eec4",
    "evolution/intent_execution.py": "909e2b87c405f19825a6381e00d5c501142944c2",
    "evolution/replay.py": "eb0728eb67e8ff1a7c1831d7076e65bc3a61602e",
    "evolution/reverification.py": "076989c1c23fed2363d745bac603d4df4be2bb23",
    "evolution/incremental.py": "e724c9c6102293a804fbd26f3130f52cc2ad4724",
    "evolution/conservative_path.py": "dee72d84e3609751e42eee869f56db6bcfa22ef5",
    "integration/__init__.py": "f860fcbff348e403d9d07e4a6d5b7ac72302dfe7",
    "integration/orchestration_memory.py": "d0bc131994b0836e4b880fb526369012085b7d1d",
    "integration/reverification_orchestration.py": "189520d76e36a98c7883ccdd519794718258f1c2",
}
PREFIX = "audit_engine/semantic_audit/"
SYMBOLS = (
    "replay_analysis", "rebase_verification_obligation",
    "IncrementalReverificationExecutor", "ReverificationReplayCatalog",
    "prepare_reverification_orchestration", "run_budget_aware_reverification",
    "reconcile_reverification_orchestration",
    "ReverificationExecutionMemoryRecorder", "OrchestrationIntegrationMemoryRecorder",
    "execute_chain", "EnvelopePlanningRequirements", "assess_envelope_requirements",
    "EnvelopeEvidenceCatalog", "replay_envelope", "read_archive", "load_archive",
    "store_archive",
)
ANCHORS = {"audit_engine.semantic_audit." + p[:-3].replace("/", ".").removesuffix(".__init__")
           for p in PINS}


def emit(record, key, value):
    record("oi10_r3e1_" + key, json.dumps({
        "characterization_not_activation": True, "execution_authorized": False,
        "currentness_established": False, "default_activation": "hold", **value,
    }, sort_keys=True))


def graph_context(scope, side):
    ctx = scope[side + "_context"]
    return canonical.canonical_context(ctx) if scope["mode"] == "canonical" else ctx


def evolution_for(scope, artifacts, successor_context=None):
    return SemanticGraphEvolutionService().compare(
        before_graph=scope["predecessor_graph"], after_graph=scope["successor_graph"],
        before_context=graph_context(scope, "predecessor"),
        after_context=graph_context(scope, "successor") if successor_context is None else successor_context,
        artifacts=artifacts,
    )


def setup(tmp_path, mode, backend, case):
    scope = probe.fixture(mode, backend, case, REV)
    anchor = probe.produce_one(tmp_path, mode, backend, case, REV)
    anchors = {k: anchor[k] for k in ("expected_link_sha256", "expected_predecessor_sha256")}
    anchors["expected_archive_sha256"] = anchor["archive_sha256"]
    stored = envelope_archive.load_archive(tmp_path, **anchors, **scope)
    old, graph = probe.result_for(stored.transition.predecessor_raw, mode,
                                  probe.args_for(scope, "predecessor"))
    new = None
    if stored.transition.successor_raw is not None:
        new, _ = probe.result_for(stored.transition.successor_raw, mode,
                                  probe.args_for(scope, "successor"))
    probe.check_walk(old, backend, probe.PREDECESSOR_WALK[case])
    probe.check_walk(new, backend, probe.SUCCESSOR_WALK[case])
    observation = old.observations[0]
    obligation = VerificationObligation.from_analysis_result(
        old, obligation_type="observation_contract",
        observation_ids=[observation.observation_id], evidence_ids=list(observation.evidence_ids),
        requested_verifier_ids=["observation-contract"],
        parameters={"subject_id": "a", "predicate": "IMPORTS", "object_id": "c"},
    )
    registry = VerifierRegistry()
    registry.register(ObservationContractVerifier())
    service = VerificationService(registry)
    receipt = service.verify(obligation, old, verifier_id="observation-contract")
    assert receipt.decision is VerificationDecision.CONFIRMED
    rule = SemanticAuditRule(rule_id="installed.r3d5.fixture", version="1",
        obligation_type="observation_contract", title="Verified fixture observation",
        finding_message="The explicit fixture observation matched.")
    evaluation = RuleEvaluator().evaluate(rule, obligation, receipt)
    assert evaluation.disposition is RuleDisposition.TRIGGERED
    finding = FindingFactory.create_verified(rule, evaluation, receipt, obligation, old, semantic_graph=graph)
    population = [old, receipt, finding]
    cat = ReverificationReplayCatalog()
    cat.add_analysis(old)
    cat.add_obligation(obligation, selection_mode=ReplaySelectionMode.EXACT_IDS)
    cat.add_receipt(receipt)
    cat.add_rule(rule)
    cat.add_finding(finding)
    with patch.object(direct, "replay_analysis", side_effect=AssertionError("planner replay")) as dr, \
         patch.object(bridge, "replay_analysis", side_effect=AssertionError("planner replay")) as br, \
         patch.object(service, "verify", side_effect=AssertionError("planner verification")) as verify:
        requirements = planning.assess_envelope_requirements(
            archive_raw=stored.raw, artifacts=population, target_analysis_id=old.analysis_id,
            **anchors, **scope)
        assert dr.call_count == br.call_count == verify.call_count == 0
    value = probe.check_requirements(requirements, population, scope, "historical_correspondence",
                                     stored.transition.status)
    ev = evolution_for(scope, population)
    assessment = assess_conservative_path(evolution=ev, artifacts=population)
    assert value["baseline"]["conservative"]["plan_sha256"] == probe.sha(v2._wire(assessment.reverification_plan.to_dict()))
    assert not requirements.execution_authorized and not requirements.currentness_established
    args = dict(evolution=ev, assessment=assessment, catalog=cat,
                after_graph=scope["successor_graph"])
    return scope, stored, old, new, population, service, requirements, args


def run_bridge(args, service):
    return bridge.run_budget_aware_reverification(
        **args, verification_service=service, registry=service.registry,
        profiles=builtin_profile_catalog(), budget=AuditBudget(4, 2),
        adaptive_policy=AdaptiveReplanningPolicy(max_replanning_rounds=0))


@pytest.mark.parametrize("mode", probe.MODES)
@pytest.mark.parametrize("backend", probe.BACKENDS)
@pytest.mark.parametrize("case", probe.CASES)
def test_real_envelope_vs_legacy_consumers(mode, backend, case, tmp_path, record_testsuite_property):
    scope, stored, old, new, population, service, requirements, args = setup(tmp_path, mode, backend, case)
    before = [v2._wire(x.to_dict()) for x in population]
    graph_bytes = [v2._wire(scope[k].to_dict()) for k in ("predecessor_graph", "successor_graph")]
    floor = "recheck_required" if case == "order" else "stale"
    assert all(r["validity_floor"] == floor for r in requirements.to_dict()["requirements"])
    absent = case in ("source_absent", "target_absent")
    noop = case == "order"
    count = 0 if noop else 1
    rebase_count = 0 if noop or absent else 1
    with patch.object(direct, "replay_analysis", wraps=direct.replay_analysis) as dr, \
         patch.object(direct, "rebase_verification_obligation", wraps=direct.rebase_verification_obligation) as db, \
         patch.object(bridge, "replay_analysis", wraps=bridge.replay_analysis) as br, \
         patch.object(bridge, "rebase_verification_obligation", wraps=bridge.rebase_verification_obligation) as bb, \
         patch.object(envelope_replay, "replay_envelope", side_effect=AssertionError("unexpected envelope dispatch")) as er, \
         patch.object(planning, "assess_envelope_requirements", side_effect=AssertionError("unexpected envelope admission")) as ep, \
         patch.object(service, "verify", wraps=service.verify) as verify, \
         patch.object(AuditLongTermMemory, "append_artifact", side_effect=AssertionError("implicit publication")) as publish:
        result = IncrementalReverificationExecutor(service).execute(**args)
        budgeted = run_bridge(args, service)
        assert dr.call_count == br.call_count == count
        assert db.call_count == bb.call_count == rebase_count
        assert er.call_count == ep.call_count == verify.call_count == publish.call_count == 0
    assert result.succeeded and budgeted.session.status.value == "satisfied"
    assert not result.receipts and not result.findings and not result.evaluations
    assert not budgeted.preparation.objectives and not budgeted.preparation.obligations
    assert not budgeted.reconciliation.unresolved_task_ids and not budgeted.reconciliation.successor_receipts
    assert budgeted.session.total_consumed_verifier_runs == 0
    records = {r.artifact_type: r for r in budgeted.preparation.task_records}
    if noop:
        assert not args["assessment"].reverification_plan.tasks
        assert not result.task_executions and not records and not budgeted.reconciliation.items
        assert new is not None
        assert old.analysis_id == new.analysis_id
        assert new.evidence[0].provenance["edge_attributes"] == {"variant": 1 if mode == "canonical" else 2}
    else:
        assert len(args["assessment"].reverification_plan.tasks) == 3
        assert [x.artifact_type for x in result.task_executions] == ["analysis", "verification_receipt", "finding"]
        assert [x.status.value for x in result.task_executions] == [
            "not_applicable" if absent else "completed", "not_applicable", "not_applicable"]
        assert records["analysis"].status.value == ("not_applicable" if absent else "prepared")
        assert records["verification_receipt"].status.value == "not_applicable"
        assert records["finding"].status.value == "non_verification_task"
        assert len(budgeted.reconciliation.items) == 1
        assert budgeted.reconciliation.items[0].status.value == "not_applicable"
        if absent:
            assert not result.analyses and not budgeted.preparation.analyses and new is None
            expected_reason = ("source_entities_absent:a" if case == "source_absent" else "path_target_absent:c")
            assert result.task_executions[0].message == records["analysis"].reason == expected_reason
        else:
            assert len(result.analyses) == len(budgeted.preparation.analyses) == 1
            legacy = result.analyses[0]
            assert legacy.to_dict() == budgeted.preparation.analyses[0].to_dict()
            assert legacy.status.value == (case if case in ("no_match", "incomplete") else "completed")
            assert legacy.metadata["computation_backend"] == "python_reference_traversal"
            if case == "context":
                assert legacy.evidence[0].provenance["edge_attributes"] == {"variant": 2}
                assert new.evidence[0].provenance["edge_attributes"] == {"variant": 1 if mode == "canonical" else 2}
            assert result.task_executions[1].message.startswith("exact_replay_target_absent:")
    assert before == [v2._wire(x.to_dict()) for x in population]
    assert graph_bytes == [v2._wire(scope[k].to_dict()) for k in ("predecessor_graph", "successor_graph")]
    assert probe.sha(stored.raw) == stored.archive_sha256
    emit(record_testsuite_property, "_".join((mode, backend, case)), {
        "mode": mode, "backend": backend, "case": case,
        "archive_sha256": stored.archive_sha256,
        "requirement_sha256": requirements.requirement_sha256,
        "transition": stored.transition.status,
        "successor_status": None if new is None else new.status.value,
        "requirement_floors": [r["validity_floor"] for r in requirements.to_dict()["requirements"]],
        "direct": result.to_dict(), "bridge": budgeted.to_dict(),
        "legacy_replay_calls": count * 2, "legacy_rebase_calls": rebase_count * 2,
        "verification_calls": 0, "implicit_publication_calls": 0,
        "old_artifacts_and_graphs_unchanged": True,
    })


@pytest.mark.parametrize("backend", probe.BACKENDS)
def test_receipt_only_supplied_plan_reuses_old_witness(backend, tmp_path, record_testsuite_property):
    # This is deliberately a caller-modified plan, not a plan produced for the
    # represented-noop transition. Obtain a real receipt task from a different
    # context transition, then transplant it into the empty plan. Preserve the
    # old plan identity to characterize the current validation seam.
    scope, stored, old, new, population, service, requirements, args = setup(
        tmp_path, "ordered", backend, "order")
    assert old.analysis_id == new.analysis_id and old.graph_fingerprint == new.graph_fingerprint
    assert old.evidence[0].provenance["edge_attributes"] == {"variant": 1}
    assert new.evidence[0].provenance["edge_attributes"] == {"variant": 2}
    assert not args["assessment"].reverification_plan.tasks
    changed = evolution_for(scope, population, SemanticContext(relationship_vocabulary_version="r3e1/contrast"))
    contrast = assess_conservative_path(evolution=changed, artifacts=population)
    task = next(t for t in contrast.reverification_plan.tasks if t.artifact_type == "verification_receipt")
    plan = args["assessment"].reverification_plan
    submitted = replace(args["assessment"], reverification_plan=replace(plan, tasks=(task,)))
    actual = dict(args, assessment=submitted)
    with patch.object(direct, "replay_analysis", side_effect=AssertionError("unexpected fresh replay")) as dr, \
         patch.object(bridge, "replay_analysis", side_effect=AssertionError("unexpected fresh replay")) as br, \
         patch.object(direct, "rebase_verification_obligation", wraps=direct.rebase_verification_obligation) as db, \
         patch.object(bridge, "rebase_verification_obligation", wraps=bridge.rebase_verification_obligation) as bb, \
         patch.object(service, "verify", wraps=service.verify) as verify:
        result = IncrementalReverificationExecutor(service).execute(**actual)
        prepared = bridge.prepare_reverification_orchestration(**actual)
        assert dr.call_count == br.call_count == 0
        assert db.call_count == bb.call_count == 1
        assert db.call_args.kwargs["successor_analysis"] is old
        assert bb.call_args.kwargs["successor_analysis"] is old
        assert verify.call_count == 1
        assert verify.call_args.args[1] is old
    assert result.succeeded and not result.analyses and len(result.receipts) == 1
    assert result.receipts[0].decision is VerificationDecision.CONFIRMED
    assert not prepared.analyses and len(prepared.bindings) == len(prepared.objectives) == 1
    assert prepared.bindings[0].source_analysis_id == old.analysis_id
    assert prepared.bindings[0].requested_verifier_ids == ("observation-contract",)
    assert len(requirements.to_dict()["requirements"]) == 3
    assert not requirements.execution_authorized
    emit(record_testsuite_property, "receipt_only_" + backend, {
        "deliberately_modified_plan": True, "original_plan": plan.to_dict(),
        "submitted_plan": submitted.reverification_plan.to_dict(),
        "old_result_sha256": probe.sha(v2._wire(old.to_dict())),
        "fresh_result_sha256": probe.sha(v2._wire(new.to_dict())),
        "same_alias_and_graph_fingerprint": True, "old_witness": 1, "fresh_witness": 2,
        "direct": result.to_dict(), "bridge_preparation": prepared.to_dict(),
        "fresh_replay_calls": 0, "old_witness_verification_calls": 1,
        "requirement_sha256": requirements.requirement_sha256,
    })


@pytest.mark.parametrize("consumer", ("direct", "bridge"))
def test_non_executable_requirement_not_a_legacy_assessment(consumer, tmp_path, record_testsuite_property):
    _, _, _, _, _, service, requirements, args = setup(tmp_path, "ordered", "reference", "order")
    assert type(requirements) is planning.EnvelopePlanningRequirements
    assert not hasattr(requirements, "reverification_plan")
    actual = dict(args, assessment=requirements)
    call = IncrementalReverificationExecutor(service).execute if consumer == "direct" else bridge.prepare_reverification_orchestration
    with patch.object(direct, "replay_analysis", side_effect=AssertionError("unexpected replay")) as dr, \
         patch.object(bridge, "replay_analysis", side_effect=AssertionError("unexpected replay")) as br, \
         patch.object(service, "verify", side_effect=AssertionError("unexpected verify")) as verify:
        with pytest.raises(AttributeError, match="reverification_plan"):
            call(**actual)
        assert dr.call_count == br.call_count == verify.call_count == 0
    emit(record_testsuite_property, "non_executable_" + consumer, {
        "consumer": consumer, "requirement_sha256": requirements.requirement_sha256,
        "observed_rejection": "AttributeError:reverification_plan",
        "replay_calls": 0, "verify_calls": 0,
        "typed_admission_contract_exists": False,
    })


def test_pinned_consumer_census(record_testsuite_property):
    rows = {path: oid for path, mode, oid in ledger.tree_rows()}
    for path, oid in PINS.items():
        assert rows[PREFIX + path] == oid == ledger.blob_id((ROOT / (PREFIX + path)).read_bytes())
    # Screen every tracked regular blob using the existing bounded scanner.
    # This records syntax/name candidates, not a resolved runtime call graph.
    token = re.compile(r"\b(?:" + "|".join(map(re.escape, SYMBOLS)) + r")\b", re.ASCII)
    dotted = re.compile(r"audit_engine[./]semantic_audit[./](?:evolution|integration)(?:[./]|\b)", re.ASCII)
    report = scan(ROOT, symbols=SYMBOLS, anchors=ANCHORS, token=token, dotted=dotted,
                  all_regular=True, schema="ae46/oi10-r3e1-consumer-census/v1")
    assert report["entry_count"] == len(rows) == ledger.EXPECTED_ENTRY_COUNT
    assert not any(r.get("ast_status") == "parse_error" or r.get("unresolved_relative") for r in report["rows"])
    assert all(r["status"] in {"scanned", "excluded_opaque_format"} for r in report["rows"])
    candidates = []
    calls = []
    for row in report["rows"]:
        raw = row.get("raw_ascii_signals", {})
        if not (row.get("symbol_lines") or row.get("dotted_lines") or row.get("target_imports")
                or raw.get("symbol_lines") or raw.get("dotted_lines")):
            continue
        candidates.append({k: row[k] for k in ("path", "blob", "status", "symbol_lines",
                            "dotted_lines", "target_imports", "symbol_definitions", "dynamic_calls",
                            "raw_ascii_signals") if k in row})
        if row["path"].endswith((".py", ".pyi")) and row["status"] == "scanned":
            syntax = ast.parse((ROOT / row["path"]).read_bytes())
            assert ledger.blob_id((ROOT / row["path"]).read_bytes()) == row["blob"]
            for n in ast.walk(syntax):
                if isinstance(n, ast.Call):
                    name = n.func.id if isinstance(n.func, ast.Name) else (
                        n.func.attr if isinstance(n.func, ast.Attribute) else None)
                    if name in SYMBOLS:
                        calls.append({"path": row["path"], "line": n.lineno, "spelling": name})
    for path, names in (
        ("evolution/execution.py", {"replay_analysis", "rebase_verification_obligation"}),
        ("integration/reverification_orchestration.py", {"replay_analysis", "rebase_verification_obligation",
            "prepare_reverification_orchestration", "reconcile_reverification_orchestration"}),
        ("evolution/intent_execution.py", {"rebase_verification_obligation"}),
        ("evolution/envelope_planning.py", {"read_archive"}),
    ):
        assert names <= {c["spelling"] for c in calls if c["path"] == PREFIX + path}
    # All unclassified candidate call sites survive the report for manual
    # disposition before R3e.2. Do not equate name matching with resolved calls.
    known = {PREFIX + p for p in PINS}
    outside = [c for c in calls if not c["path"].startswith("tests/") and c["path"] not in known]
    emit(record_testsuite_property, "consumer_census", {
        "commit": report["commit"], "tree": report["tree"], "source_pins": PINS,
        "entries": report["entry_count"], "statuses": report["statuses"],
        "ast_statuses": report["ast_statuses"],
        "opaque_paths": [r["path"] for r in report["rows"] if r["status"] != "scanned"],
        "candidates": candidates, "literal_call_candidates": sorted(calls, key=lambda x: (x["path"], x["line"], x["spelling"])),
        "outside_reviewed_boundary_candidates": outside,
        "possible_python_dependents": report["possible_python_dependents"],
        "manual_candidate_disposition_required": True, "external_caller_closure": False,
    })
