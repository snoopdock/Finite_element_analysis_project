from __future__ import annotations
import copy
import hashlib
import json
from pathlib import Path
import jsonschema
import pytest
from audit_engine.decision_ledger.evidence import (
    EVIDENCE_BUNDLE_SCHEMA_VERSION, EvidenceBundleError,
    canonical_evidence_json, inspect_evidence_bundle,
)


def _fixture():
    artifact = b"deterministic audit evidence\n"
    bundle = {
        "schema_version": EVIDENCE_BUNDLE_SCHEMA_VERSION,
        "repository": {"full_name":"snoopdock/Finite_element_analysis_project"},
        "source_revision":"a"*40,
        "workflow":{"workflow_id":12345,"path":".github/workflows/audit.yml",
                    "run_id":987654,"run_attempt":1,"event":"workflow_dispatch",
                    "status":"completed","conclusion":"success"},
        "validator":{"implementation_revision":"b"*40,"schema_version":"ae-ledger/evidence-bundle/v1"},
        "policy":{"policy_id":"policy-0001","version":"1","sha256":"c"*64},
        "approval":{"approval_id":"approval-0001","nonce":"nonce-00000001",
                    "record_sha256":"d"*64,"expires_at":1900000000,
                    "signer_key_ids":["approval-key-01"]},
        "ledger":{"expected_commit_sha":"e"*40,"expected_tip_digest":"f"*64},
        "artifacts":[{"artifact_id":123,"name":"audit-report.json",
                      "sha256":hashlib.sha256(artifact).hexdigest(),"size":len(artifact),
                      "kind":"audit_report","media_type":"application/json"}],
        "created_at":"2026-11-29T12:00:00Z","expires_at":1900000100,
        "operation_id":"operation-0001",
    }
    return bundle, {"audit-report.json":artifact}


def test_valid_bundle_inspects_exact_artifact_bytes_without_trusting_them():
    bundle, artifacts = _fixture()
    result = inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)
    assert result.disposition == "STRUCTURALLY_VALID_UNTRUSTED"
    assert result.operation_id == "operation-0001"
    assert result.source_revision == "a"*40
    assert result.artifact_digests["audit-report.json"] == hashlib.sha256(
        artifacts["audit-report.json"]).hexdigest()


def test_bundle_schema_is_closed_and_validates_fixture():
    bundle, _ = _fixture()
    path = Path(__file__).parents[2] / "audit_engine" / "decision_ledger" / "schemas" / "evidence-bundle-v1.schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker()).validate(bundle)


def test_rejects_noncanonical_bundle_bytes():
    bundle, artifacts = _fixture()
    with pytest.raises(EvidenceBundleError, match="bundle_json_not_canonical"):
        inspect_evidence_bundle(json.dumps(bundle, indent=2).encode(), artifacts)


def test_rejects_duplicate_json_keys():
    bundle, artifacts = _fixture()
    raw = canonical_evidence_json(bundle).replace(
        b'"operation_id":"operation-0001",',
        b'"operation_id":"operation-0001","operation_id":"operation-0001",')
    with pytest.raises(EvidenceBundleError, match="duplicate_json_key"):
        inspect_evidence_bundle(raw, artifacts)


def test_rejects_unknown_top_level_and_nested_fields():
    bundle, artifacts = _fixture()
    bundle["trusted"] = True
    with pytest.raises(EvidenceBundleError, match="bundle_fields_invalid"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)
    bundle, artifacts = _fixture()
    bundle["workflow"]["token"] = "forbidden"
    with pytest.raises(EvidenceBundleError, match="workflow_fields_invalid"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)


def test_rejects_missing_or_extra_artifacts():
    bundle, artifacts = _fixture()
    with pytest.raises(EvidenceBundleError, match="artifact_set_does_not_match_manifest"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), {})
    with pytest.raises(EvidenceBundleError, match="artifact_set_does_not_match_manifest"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), {**artifacts,"extra.bin":b"x"})


def test_rejects_artifact_digest_and_size_mismatch():
    bundle, artifacts = _fixture()
    with pytest.raises(EvidenceBundleError, match="artifact_size_mismatch"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), {"audit-report.json":b"different length"})
    altered = b"X"*len(artifacts["audit-report.json"])
    with pytest.raises(EvidenceBundleError, match="artifact_digest_mismatch"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), {"audit-report.json":altered})


def test_rejects_pull_request_event_and_failed_workflow():
    bundle, artifacts = _fixture()
    bundle["workflow"]["event"] = "pull_request"
    with pytest.raises(EvidenceBundleError, match="workflow_event_not_permitted"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)
    bundle, artifacts = _fixture()
    bundle["workflow"]["conclusion"] = "failure"
    with pytest.raises(EvidenceBundleError, match="workflow_not_successfully_completed"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)


def test_rejects_duplicate_artifact_name():
    bundle, artifacts = _fixture()
    duplicate = copy.deepcopy(bundle["artifacts"][0])
    duplicate["artifact_id"] = 124
    bundle["artifacts"].append(duplicate)
    with pytest.raises(EvidenceBundleError, match="artifact_name_invalid_or_duplicate"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)


def test_rejects_invalid_revision_expiry_and_oversized_bundle():
    bundle, artifacts = _fixture()
    bundle["source_revision"] = "not-a-sha"
    with pytest.raises(EvidenceBundleError, match="source_revision_invalid"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)
    bundle, artifacts = _fixture()
    bundle["expires_at"] = 1
    with pytest.raises(EvidenceBundleError, match="bundle_expiry_not_after_creation"):
        inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)
    with pytest.raises(EvidenceBundleError, match="bundle_bytes_invalid_or_too_large"):
        inspect_evidence_bundle(b"x"*1_000_001, artifacts)


def test_inspection_result_is_not_trust_or_write_authority():
    bundle, artifacts = _fixture()
    result = inspect_evidence_bundle(canonical_evidence_json(bundle), artifacts)
    assert result.disposition == "STRUCTURALLY_VALID_UNTRUSTED"
    assert not hasattr(result, "trusted")
    assert not hasattr(result, "authorized")
    assert not hasattr(result, "write_token")
