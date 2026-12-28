"""Representative pinned-case C3 budget stress with deterministic fake responses.

For every C1-admitted candidate, reconstruct B/C1/C2, then run the actual C3
investigator through two evidence turns and one finalization turn. The fake
response is generated from the investigator's own manifest-bound evidence
ledger. This measures protocol and budget feasibility, not model quality.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from tests.semantic_audit.test_ae32c_investigator import FakeProvider, action_tool
from tests.semantic_audit.test_ae32d_c_request import build_auth
from audit_engine.semantic_audit.ae32c.investigator import _source_reference_candidate_id
from tools.ae32d_c3_executor import prepare_c3_execution
from tools.ae32d_c_preflight import build_c_preflight
from tools.ae32d_c_request import build_c_request_package
from tools.ae32d_c_snapshot import verify_c_graph_snapshot
from tools.ae32d_graph_assisted_audit import run_graph_assisted_audit
from tools.ae32d_trial_contracts import build_sanitized_task_projection, canonical_json_bytes


ROOT = Path(__file__).resolve().parents[2]
MODEL = "@cf/qwen/qwen3.8-27b"
CASES = (
    ("AE32D-CANDIDATE-PROVIDER-INTERFACE-001", "AE32D_CANDIDATE_SOURCE_ROOT"),
    ("AE32D-CANDIDATE-BRANCH-UNBOUND-001", "AE32D_CASE_SOURCE_ROOT"),
    ("AE32D-CANDIDATE-NO-DEFECT-001", "AE32D_CASE_SOURCE_ROOT"),
    ("AE32D-CANDIDATE-AMBIGUOUS-PROVIDER-001", "AE32D_CASE_SOURCE_ROOT"),
    ("AE32D-CANDIDATE-DATAFLOW-STALE-VALUE-001", "AE32D_EXTENDED_SOURCE_ROOT"),
    ("AE32D-CANDIDATE-EXCEPTION-SWALLOW-001", "AE32D_EXTENDED_SOURCE_ROOT"),
)


class AdaptiveBudgetCloudflareFake(FakeProvider):
    """Exact profile identity; all responses remain local and deterministic."""

    provider_name = "cloudflare"
    model = MODEL
    models = [MODEL]
    max_logical_calls = 5
    max_tokens_per_call = 768

    def get_stats(self):
        return {
            "provider": self.provider_name,
            "model": self.model,
            "logical_calls": 0,
            "total_calls": 0,
            "http_attempts": 0,
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0,
                "reported_cost_usd": 0.0,
            },
        }


def _git_head(root: Path) -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, check=True,
        capture_output=True, text=True,
    ).stdout.strip()


def _source_root(env_name: str) -> Path:
    raw = os.environ.get(env_name)
    if not raw:
        raise RuntimeError("missing_pinned_case_source_root:" + env_name)
    return Path(raw).resolve(strict=True)


def _case_record(case_id: str) -> dict:
    path = ROOT / "evaluation" / "ae32d" / "cases" / (case_id + ".json")
    return json.loads(path.read_text(encoding="utf-8"))


def _final_action_from_ledger(session, required_paths: list[str]) -> str:
    investigator = session._investigator
    candidates = investigator._available_source_reference_candidates(maximum=2_000)
    selected = {}
    for path in required_paths:
        candidate = next((item for item in candidates if item["path"] == path), None)
        if candidate is not None:
            selected[path] = candidate
    references = [
        {"candidate_id": _source_reference_candidate_id(item)}
        for path, item in sorted(selected.items())
    ]
    evidence_ids = sorted({item["evidence_id"] for item in selected.values()})
    if set(selected) != set(required_paths) or not evidence_ids:
        raise AssertionError({
            "missing_manifest_bound_source_references": sorted(set(required_paths) - set(selected)),
            "available_paths": sorted({item["path"] for item in candidates}),
        })
    return json.dumps({
        "action": "final",
        "diagnosis": {
            "summary": "The deterministic stress response verifies evidence-bound completion, not benchmark correctness.",
            "root_cause": {
                "statement": "This fake-provider response is a protocol fixture; semantic ground truth remains independently adjudicated.",
                "confidence": "medium",
                "evidence_refs": evidence_ids,
                "source_references": references,
            },
            "claims": [{
                "statement": "The investigation evidence references resolve to the pinned declared source scope.",
                "kind": "observation",
                "confidence": "high",
                "evidence_refs": evidence_ids,
                "source_references": references,
            }],
            "proposed_corrective_action": "No source modification is proposed by this budget-only test.",
            "limitations": ["A fake provider does not measure live model reasoning or diagnostic quality."],
            "next_steps": ["Evaluate semantic correctness separately after independent case adjudication."],
        },
    })


def test_four_round_runtime_profile_completes_pinned_c3_budget_stress():
    measurements = []
    for case_id, env_name in CASES:
        record = _case_record(case_id)
        source = _source_root(env_name)
        expected_sha = record["source"]["source_commit_sha"]
        actual_sha = _git_head(source)
        assert actual_sha == expected_sha, {
            "case_id": case_id,
            "expected_source_sha": expected_sha,
            "actual_source_sha": actual_sha,
        }

        b_projection = build_sanitized_task_projection(
            record, experiment_id="AE45-C3-BUDGET-STRESS", condition="B_graph"
        )
        c_projection = build_sanitized_task_projection(
            record, experiment_id="AE45-C3-BUDGET-STRESS", condition="C_graph_llm"
        )
        b_report = run_graph_assisted_audit(b_projection, source)
        assert b_report["graph_snapshot"]["status"] == "complete", {
            "case_id": case_id, "snapshot": b_report["graph_snapshot"]
        }

        preflight = build_c_preflight(b_report)
        authorization = build_auth(preflight)
        authorization.update(
            max_model_rounds=4,
            max_tool_calls=12,
            max_tokens_per_call=768,
            finalization_max_tokens_per_call=1_024,
            max_total_tokens=30_720,
            max_elapsed_seconds=900,
            max_cost_usd=0.50,
        )
        request_package = build_c_request_package(
            c_projection, b_report, authorization
        )
        if request_package["status"] == "blocked":
            # Never bypass C1 to force a case into the budget experiment.
            measurements.append({
                "case_id": case_id,
                "source_commit": expected_sha,
                "stage": "C1_blocked",
                "blocking_reasons": request_package["preflight"]["blocking_reasons"],
                "diagnosis_status": "not_started",
            })
            continue
        assert request_package["status"] == "prepared_manual_only", {
            "case_id": case_id, "preflight": request_package["preflight"]
        }

        c2_report = verify_c_graph_snapshot(c_projection, b_report, source)
        assert c2_report["status"] == "verified", {
            "case_id": case_id, "mismatches": c2_report["mismatches"]
        }

        with prepare_c3_execution(
            c_projection,
            b_report,
            request_package,
            c2_report,
            authorization,
            source,
            manual_dispatch_confirmed=True,
        ) as session:
            request = request_package["request"]
            graph_target = request["investigation_requirements"]["required_graph_target"]
            required_paths = request["investigation_requirements"]["required_source_paths"]
            context_paths = request["investigation_requirements"]["required_context_paths"]
            assert context_paths, {"case_id": case_id, "context_paths": context_paths}
            target_graph_query = next(
                (
                    item for item in b_report["graph_retrieval"]
                    if item["tool"] == "graph_neighbors"
                    and item["arguments"].get("node") == graph_target
                ),
                None,
            )
            surfaced_paths = (
                target_graph_query["payload"].get("source_paths", [])
                if target_graph_query is not None else []
            )
            graph_followthrough_target = next(
                (
                    path for path in surfaced_paths
                    if path in required_paths and path != graph_target
                ),
                graph_target,
            )
            provider_holder = {}

            def append_ledger_bound_final():
                provider = provider_holder["provider"]
                if provider.calls == 2:
                    provider.responses.append(_final_action_from_ledger(session, required_paths))

            provider = AdaptiveBudgetCloudflareFake([
                action_tool("read_source_file", {
                    "path": graph_followthrough_target, "start_line": 1, "end_line": 20,
                }),
            ], on_chat=append_ledger_bound_final)
            provider.max_logical_calls = 4
            provider_holder["provider"] = provider
            report = session.run(provider)

            assert provider.calls == 2, {
                "case_id": case_id,
                "provider_calls": provider.calls,
                "stop_reason": report.get("stop_reason"),
                "budget": report.get("budget"),
            }
            assert report["status"] == "completed", {
                "case_id": case_id,
                "stop_reason": report.get("stop_reason"),
                "budget": report.get("budget"),
            }
            assert report["diagnosis"] is not None
            assert report["snapshot_check_status"] == "verified"
            assert report["required_source_coverage"]["status"] == "complete"
            assert report["required_source_coverage"]["missing_complete_reads"] == []
            assert report["investigation_context_coverage"]["required_context_contract"]["status"] == "complete"
            assert report["graph_interaction_coverage"]["graph_follow_through_complete"] is True

            reservation = report["budget"]["last_provider_reservation_check"]
            assert reservation["decision"] == "accepted"
            assert reservation["projected_reserved_tokens"] <= 30_720 - 1_024
            assert report["budget"]["finalization_context_safety_margin_tokens"] == 1_024
            assert reservation["protected_finalization_reserve_tokens"] == 4_096
            assert report["budget"]["finalization_context_fit"] is True
            assert report["budget"]["finalization_rounds_used"] == 1
            assert report["budget"]["finalization_start_round"] == 2
            assert report["budget"]["max_rounds"] == 4
            assert report["budget"]["max_tokens_per_call"] == 768
            assert report["budget"]["finalization_max_tokens_per_call"] == 1_024

            prompt_char_counts = [len(json.dumps(
                messages, ensure_ascii=True, sort_keys=True, separators=(",", ":")
            )) for messages in provider.messages]
            finalization_messages = provider.messages[1]
            finalization_payload = json.loads(finalization_messages[1]["content"])
            candidate_paths = {
                item["path"] for item in finalization_payload["source_reference_candidates"]
            }
            assert set(required_paths).issubset(candidate_paths), {
                "case_id": case_id,
                "required_paths": required_paths,
                "candidate_paths": sorted(candidate_paths),
            }
            assert len(finalization_payload["source_reference_candidates"]) <= max(
                5, 3 * len(required_paths)
            )
            assert "required_source_coverage" not in finalization_payload
            finalization_notice = json.loads(finalization_messages[-1]["content"])
            assert finalization_notice["finalization_mode"]["required_source_coverage"]["status"] == "complete"
            finalization_component_chars = {
                key: len(json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
                for key, value in finalization_payload.items()
            }
            finalization_compaction_event = next(
                event for event in report["errors"]
                if event.get("event") == "finalization_context_compacted"
            )
            source_bytes = sum(
                (source / record["source"]["fixture_path"] / path).stat().st_size
                for path in required_paths
            )
            tool_catalog = session._investigator._tool_catalog_for_prompt()
            measurements.append({
                "case_id": case_id,
                "source_commit": expected_sha,
                "scope_file_count": len(required_paths),
                "scope_source_bytes": source_bytes,
                "graph_target": graph_target,
                "graph_followthrough_read_path": graph_followthrough_target,
                "evidence_turns_before_finalization": 1,
                "c1_request_context_bytes": len(canonical_json_bytes(request["context"])),
                "investigator_problem_chars": len(request["investigator_problem"]),
                "tool_catalog_chars": len(json.dumps(
                    tool_catalog, ensure_ascii=True, sort_keys=True, separators=(",", ":")
                )),
                "serialized_first_prompt_chars": prompt_char_counts[0],
                "serialized_finalization_prompt_chars": prompt_char_counts[1],
                "finalization_context_component_chars": finalization_component_chars,
                "finalization_system_chars": len(finalization_messages[0]["content"]),
                "finalization_notice_chars": len(finalization_messages[-1]["content"]),
                "finalization_compaction_detail_level": finalization_compaction_event["detail_level"],
                "finalization_source_candidates_retained": finalization_compaction_event["source_reference_candidates_retained"],
                "finalization_prompt_estimated_tokens": reservation["estimated_prompt_tokens"],
                "finalization_response_reservation": reservation["response_tokens_reserved"],
                "protected_remaining_finalization_reserve": reservation["protected_finalization_reserve_tokens"],
                "projected_reserved_tokens": reservation["projected_reserved_tokens"],
                "remaining_token_headroom": (
                    reservation["max_total_tokens"] - reservation["projected_reserved_tokens"]
                ),
                "required_safety_margin_tokens": report["budget"]["finalization_context_safety_margin_tokens"],
                "model_rounds_used": provider.calls,
                "finalization_start_round": report["budget"]["finalization_start_round"],
                "finalization_context_fit": report["budget"]["finalization_context_fit"],
                "required_source_coverage_status": report["required_source_coverage"]["status"],
                "required_context_contract_status": report["investigation_context_coverage"]["required_context_contract"]["status"],
                "graph_follow_through_complete": report["graph_interaction_coverage"]["graph_follow_through_complete"],
                "diagnosis_status": report["status"],
                "stop_reason": report["stop_reason"],
            })

    assert len(measurements) == len(CASES)
    assert all(item.get("diagnosis_status") == "completed" for item in measurements), measurements
    print("AE45_C3_PINNED_CASE_FULL_BUDGET_STRESS=" + json.dumps(
        measurements, ensure_ascii=True, sort_keys=True
    ))


def test_candidate_runtime_profile_fails_closed_when_recovery_context_cannot_fit():
    case_id = "AE32D-CANDIDATE-AMBIGUOUS-PROVIDER-001"
    record = _case_record(case_id)
    source = _source_root("AE32D_CASE_SOURCE_ROOT")
    expected_sha = record["source"]["source_commit_sha"]
    assert _git_head(source) == expected_sha

    b_projection = build_sanitized_task_projection(
        record, experiment_id="AE45-C3-RECOVERY-STRESS", condition="B_graph"
    )
    c_projection = build_sanitized_task_projection(
        record, experiment_id="AE45-C3-RECOVERY-STRESS", condition="C_graph_llm"
    )
    b_report = run_graph_assisted_audit(b_projection, source)
    preflight = build_c_preflight(b_report)
    authorization = build_auth(preflight)
    authorization.update(
        max_model_rounds=5,
        max_tool_calls=12,
        max_tokens_per_call=768,
        finalization_max_tokens_per_call=1_024,
        max_total_tokens=30_720,
        max_elapsed_seconds=900,
        max_cost_usd=0.50,
    )
    request_package = build_c_request_package(
        c_projection, b_report, authorization
    )
    assert request_package["status"] == "prepared_manual_only"
    c2_report = verify_c_graph_snapshot(c_projection, b_report, source)
    assert c2_report["status"] == "verified"

    with prepare_c3_execution(
        c_projection,
        b_report,
        request_package,
        c2_report,
        authorization,
        source,
        manual_dispatch_confirmed=True,
    ) as session:
        request = request_package["request"]
        graph_target = request["investigation_requirements"]["required_graph_target"]
        required_paths = request["investigation_requirements"]["required_source_paths"]
        context_paths = request["investigation_requirements"]["required_context_paths"]
        graph_query = next(
            (
                item for item in b_report["graph_retrieval"]
                if item["tool"] == "graph_neighbors"
                and item["arguments"].get("node") == graph_target
            ),
            None,
        )
        surfaced_paths = (
            graph_query["payload"].get("source_paths", [])
            if graph_query is not None else []
        )
        graph_followthrough_target = next(
            (
                path for path in surfaced_paths
                if path in required_paths and path != graph_target
            ),
            graph_target,
        )
        second_target = next(
            (path for path in context_paths if path != graph_followthrough_target),
            context_paths[0],
        )
        provider_holder = {}

        def append_recovery_final():
            provider = provider_holder["provider"]
            if provider.calls == 4:
                provider.responses.append(
                    _final_action_from_ledger(session, required_paths)
                )

        provider = AdaptiveBudgetCloudflareFake([
            action_tool("read_source_file", {
                "path": graph_followthrough_target, "start_line": 1, "end_line": 20,
            }),
            action_tool("read_source_file", {
                "path": second_target, "start_line": 1, "end_line": 40,
            }),
            "not-json",
        ], on_chat=append_recovery_final)
        provider_holder["provider"] = provider
        # Drive an actual oversized recovery prompt through every compaction
        # variant. Leave provider dispatch, cost accounting and admission intact.
        from unittest.mock import patch
        from audit_engine.semantic_audit.ae32c.investigator import RepositoryInvestigator
        original = RepositoryInvestigator._finalization_context_messages
        attempts = []

        def large_recovery(self, **kwargs):
            messages = original(self, **kwargs)
            if kwargs["round_number"] == 4:
                attempts.append(len(messages))
                messages = [*messages, {"role": "user", "content": "x" * (4 * self.limits.max_total_tokens)}]
            return messages

        with patch.object(RepositoryInvestigator, "_finalization_context_messages", large_recovery):
            report = session.run(provider)
        assert attempts, "the overflow control must exercise recovery compaction"

        assert report["status"] == "incomplete"
        assert report["stop_reason"] == "finalization_context_budget_unavailable"
        assert provider.calls == 3, "the recovery request must be rejected before provider dispatch"
        assert report["budget"]["finalization_rounds_used"] == 1
        assert report["budget"]["finalization_context_safety_margin_tokens"] == 1_024
        assert report["required_source_coverage"]["status"] == "complete"
        assert report["investigation_context_coverage"]["required_context_contract"]["status"] == "complete"
        assert report["graph_interaction_coverage"]["graph_follow_through_complete"] is True
        failure_event = next(
            event for event in report["errors"]
            if event.get("event") == "finalization_context_budget_unavailable"
        )
        assert failure_event["round"] == 4
        assert failure_event["smallest_attempted_prompt_tokens"] > failure_event["target_prompt_tokens"]
        assert failure_event["prompt_token_budget_shortfall"] > 0
        assert failure_event["safety_margin_tokens"] == 1_024

        print("AE45_C3_FINALIZATION_RECOVERY_STRESS=" + json.dumps({
            "case_id": case_id,
            "provider_calls": provider.calls,
            "finalization_rounds_used": report["budget"]["finalization_rounds_used"],
            "recovery_round": failure_event["round"],
            "remaining_tokens_before_recovery": failure_event["remaining_tokens"],
            "target_prompt_tokens": failure_event["target_prompt_tokens"],
            "smallest_attempted_prompt_tokens": failure_event["smallest_attempted_prompt_tokens"],
            "prompt_token_budget_shortfall": failure_event["prompt_token_budget_shortfall"],
            "future_finalization_reserve_tokens": failure_event["future_finalization_reserve_tokens"],
            "safety_margin_tokens": failure_event["safety_margin_tokens"],
            "status": report["status"],
            "stop_reason": report["stop_reason"],
        }, ensure_ascii=True, sort_keys=True))


def test_four_round_profile_can_recover_after_one_graph_followthrough_turn():
    """Trade one evidence turn for a real finalization recovery opportunity."""
    case_id = "AE32D-CANDIDATE-AMBIGUOUS-PROVIDER-001"
    record = _case_record(case_id)
    source = _source_root("AE32D_CASE_SOURCE_ROOT")
    expected_sha = record["source"]["source_commit_sha"]
    assert _git_head(source) == expected_sha

    b_projection = build_sanitized_task_projection(
        record, experiment_id="AE45-C3-FOUR-ROUND-RECOVERY", condition="B_graph"
    )
    c_projection = build_sanitized_task_projection(
        record, experiment_id="AE45-C3-FOUR-ROUND-RECOVERY", condition="C_graph_llm"
    )
    b_report = run_graph_assisted_audit(b_projection, source)
    preflight = build_c_preflight(b_report)
    authorization = build_auth(preflight)
    authorization.update(
        max_model_rounds=4,
        max_tool_calls=12,
        max_tokens_per_call=768,
        finalization_max_tokens_per_call=1_024,
        max_total_tokens=30_720,
        max_elapsed_seconds=900,
        max_cost_usd=0.50,
    )
    request_package = build_c_request_package(c_projection, b_report, authorization)
    assert request_package["status"] == "prepared_manual_only"
    c2_report = verify_c_graph_snapshot(c_projection, b_report, source)
    assert c2_report["status"] == "verified"

    with prepare_c3_execution(
        c_projection,
        b_report,
        request_package,
        c2_report,
        authorization,
        source,
        manual_dispatch_confirmed=True,
    ) as session:
        request = request_package["request"]
        graph_target = request["investigation_requirements"]["required_graph_target"]
        required_paths = request["investigation_requirements"]["required_source_paths"]
        graph_query = next(
            (
                item for item in b_report["graph_retrieval"]
                if item["tool"] == "graph_neighbors"
                and item["arguments"].get("node") == graph_target
            ),
            None,
        )
        surfaced_paths = (
            graph_query["payload"].get("source_paths", [])
            if graph_query is not None else []
        )
        graph_followthrough_target = next(
            (
                path for path in surfaced_paths
                if path in required_paths and path != graph_target
            ),
            graph_target,
        )
        provider_holder = {}

        def append_recovery_final():
            provider = provider_holder["provider"]
            if provider.calls == 3:
                provider.responses.append(
                    _final_action_from_ledger(session, required_paths)
                )

        provider = AdaptiveBudgetCloudflareFake([
            action_tool("read_source_file", {
                "path": graph_followthrough_target, "start_line": 1, "end_line": 20,
            }),
            "not-json",
        ], on_chat=append_recovery_final)
        provider.max_logical_calls = 4
        provider_holder["provider"] = provider
        report = session.run(provider)

        assert report["status"] == "completed", {
            "stop_reason": report.get("stop_reason"),
            "provider_calls": provider.calls,
            "budget": report.get("budget"),
            "errors": report.get("errors"),
        }
        assert provider.calls == 3
        assert report["budget"]["max_rounds"] == 4
        assert report["budget"]["finalization_start_round"] == 2
        assert report["budget"]["finalization_rounds_used"] == 2
        assert report["budget"]["finalization_rejections_used"] == 1
        assert report["budget"]["finalization_context_future_reserve_tokens"] == 2_048
        assert report["budget"]["finalization_context_safety_margin_tokens"] == 1_024
        assert report["budget"]["finalization_context_fit"] is True
        reservation = report["budget"]["last_provider_reservation_check"]
        assert reservation["decision"] == "accepted"
        assert reservation["projected_reserved_tokens"] <= 30_720 - 1_024
        assert report["required_source_coverage"]["status"] == "complete"
        assert report["investigation_context_coverage"]["required_context_contract"]["status"] == "complete"
        assert report["graph_interaction_coverage"]["graph_follow_through_complete"] is True

        print("AE45_C3_FOUR_ROUND_RECOVERY_STRESS=" + json.dumps({
            "case_id": case_id,
            "model_rounds_used": provider.calls,
            "finalization_start_round": report["budget"]["finalization_start_round"],
            "finalization_rounds_used": report["budget"]["finalization_rounds_used"],
            "finalization_rejections_used": report["budget"]["finalization_rejections_used"],
            "projected_reserved_tokens": reservation["projected_reserved_tokens"],
            "remaining_token_headroom": 30_720 - reservation["projected_reserved_tokens"],
            "status": report["status"],
            "stop_reason": report["stop_reason"],
        }, ensure_ascii=True, sort_keys=True))
