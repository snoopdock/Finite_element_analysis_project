"""Representative pinned-case C3 first-turn budget stress test.

This test reconstructs B, C1 and C2 for the existing AE-32D candidate cases,
then enters C3 with a deterministic no-response fake. It measures the actual
serialized first request and the investigator's reservation decision. It does
not claim full evidence-turn completion or diagnostic quality.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from tests.semantic_audit.test_ae32c_investigator import FakeProvider, action_tool
from tests.semantic_audit.test_ae32d_c_request import build_auth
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


class NoResponseCloudflareFake(FakeProvider):
    """Exact profile identity, but an empty deterministic response queue."""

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


def test_candidate_runtime_profile_first_turn_admission_on_pinned_cases():
    measurements = []
    for index, (case_id, env_name) in enumerate(CASES):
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
        if request_package["status"] == "blocked":
            # A blocked C1 package is a scope/authorization result, not a
            # token-budget result. Preserve it and do not bypass the gate.
            measurements.append({
                "case_id": case_id,
                "source_commit": expected_sha,
                "stage": "C1_blocked",
                "blocking_reasons": request_package["preflight"]["blocking_reasons"],
                "first_request_admitted": False,
                "later_evidence_turns": "not applicable: C1 did not authorize request construction",
                "diagnosis_status": "not_started",
                "stop_reason": "C1_preflight_blocked",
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
            graph_target = request_package["request"]["investigation_requirements"]["required_graph_target"]
            provider = NoResponseCloudflareFake([action_tool("read_source_file", {
                "path": graph_target, "start_line": 1, "end_line": 20,
            })])
            report = session.run(provider)
            assert 1 <= provider.calls <= 2, {
                "case_id": case_id,
                "provider_calls": provider.calls,
                "stop_reason": report.get("stop_reason"),
            }
            assert provider.messages, "provider did not receive the first prompt"
            reservation = report["budget"]["last_provider_reservation_check"]
            assert reservation["decision"] in {"accepted", "rejected"}
            if provider.calls == 2:
                assert reservation["decision"] == "accepted", {
                    "case_id": case_id, "reservation": reservation
                }
            else:
                assert reservation["decision"] == "rejected", {
                    "case_id": case_id, "reservation": reservation
                }
            assert reservation["projected_reserved_tokens"] <= 30_720 or reservation["decision"] == "rejected"
            assert reservation["protected_finalization_reserve_tokens"] == 6_144
            assert report["budget"]["max_rounds"] == 5
            assert report["budget"]["max_tokens_per_call"] == 768
            assert report["budget"]["finalization_max_tokens_per_call"] == 1_024

            prompt_char_counts = [len(json.dumps(
                messages, ensure_ascii=True, sort_keys=True, separators=(",", ":")
            )) for messages in provider.messages]
            serialized_prompt_chars = prompt_char_counts[0]
            request = request_package["request"]
            source_paths = request["investigation_requirements"]["required_source_paths"]
            source_bytes = sum(
                (source / record["source"]["fixture_path"] / path).stat().st_size
                for path in source_paths
            )
            tool_catalog = session._investigator._tool_catalog_for_prompt()
            measurements.append({
                "case_id": case_id,
                "source_commit": expected_sha,
                "scope_file_count": len(source_paths),
                "scope_source_bytes": source_bytes,
                "c1_request_context_bytes": len(canonical_json_bytes(request["context"])),
                "investigator_problem_chars": len(request["investigator_problem"]),
                "tool_catalog_chars": len(json.dumps(
                    tool_catalog, ensure_ascii=True, sort_keys=True, separators=(",", ":")
                )),
                "serialized_first_prompt_chars": serialized_prompt_chars,
                "first_prompt_estimated_tokens": reservation["estimated_prompt_tokens"],
                "normal_response_reservation": reservation["response_tokens_reserved"],
                "protected_finalization_reserve": reservation["protected_finalization_reserve_tokens"],
                "projected_reserved_tokens": reservation["projected_reserved_tokens"],
                "remaining_token_headroom": (
                    reservation["max_total_tokens"] - reservation["projected_reserved_tokens"]
                ),
                "first_request_admitted": True,
                "second_evidence_turn_admitted": provider.calls == 2,
                "second_turn_prompt_chars": prompt_char_counts[1] if len(prompt_char_counts) > 1 else None,
                "second_turn_reservation_decision": reservation["decision"],
                "graph_follow_through_complete": report["graph_interaction_coverage"]["graph_follow_through_complete"],
                "required_source_coverage_status": report["required_source_coverage"]["status"],
                "required_source_missing_paths": report["required_source_coverage"]["missing_complete_reads"],
                "required_context_coverage_status": report["investigation_context_coverage"]["status"],
                "required_context_contract_status": report["investigation_context_coverage"]["required_context_contract"]["status"],
                "later_evidence_turns": "not measured beyond the second evidence turn; provider queue intentionally exhausted",
                "diagnosis_status": report["status"],
                "stop_reason": report["stop_reason"],
            })

    assert len(measurements) == len(CASES)
    print("AE45_C3_PINNED_CASE_FIRST_TURN_BUDGET_STRESS=" + json.dumps(
        measurements, ensure_ascii=True, sort_keys=True
    ))
