from __future__ import annotations

import base64
import copy
import hashlib

import pytest

from audit_engine.decision_ledger.trust_config import (
    SCHEMA_VERSION, TrustConfigurationError, canonical_trust_json,
    load_trust_configuration,
)

NOW = 1_800_000_000
PUB = base64.b64encode(b"p" * 32).decode("ascii")


def fixture():
    return {
        "schema_version": SCHEMA_VERSION,
        "trust_config_id": "root-config-0001",
        "version": "1.0.0",
        "issued_at": "2026-01-01T00:00:00Z",
        "expires_at": "2028-01-01T00:00:00Z",
        "repository": {"id": 1346375418, "full_name": "snoopdock/Finite_element_analysis_project"},
        "workflows": [{"workflow_id": 434614366, "path": ".github/workflows/m7_5_38_a4_p2_evidence_producer.yml", "sha256": "a" * 64, "branch": "stage1/section-uuids"}],
        "policies": [{"policy_id": "repair-policy-0001", "version": "1", "sha256": "b" * 64}],
        "signers": [{"key_id": "approver-key-0001", "public_key_ed25519": PUB, "roles": ["repair_approver", "ledger_approver"], "not_before": 1700000000, "not_after": 1900000000, "revoked_at": None}],
        "event_roles": {"repair_approval": ["repair_approver"], "approval_issued": ["ledger_approver"], "approval_consumed": ["ledger_approver"]},
        "quorums": {"repair_approval": 1, "approval_issued": 1, "approval_consumed": 1},
        "ledger": {"repository": "snoopdock/Finite_element_analysis_project", "ref": "refs/heads/stage1/section-uuids-ledger", "checkpoint_commit_sha": "c" * 40, "checkpoint_tip_digest": "d" * 64},
    }


def load(value=None, *, now=NOW, pin=None):
    raw = canonical_trust_json(value if value is not None else fixture())
    return load_trust_configuration(raw, expected_sha256=pin or hashlib.sha256(raw).hexdigest(), now_epoch=now)


def test_loads_only_externally_pinned_current_configuration():
    cfg = load()
    assert cfg.repository_id == 1346375418
    assert cfg.repository_full_name == "snoopdock/Finite_element_analysis_project"
    assert cfg.digest
    assert cfg.eligible_signers("repair_approver", NOW)[0].key_id == "approver-key-0001"
    assert cfg.eligible_signers("repair_approver", 1_900_000_000) == ()


def test_rejects_wrong_external_digest_pin():
    raw = canonical_trust_json(fixture())
    with pytest.raises(TrustConfigurationError, match="external_trust_digest_pin_mismatch"):
        load_trust_configuration(raw, expected_sha256="e" * 64, now_epoch=NOW)


@pytest.mark.parametrize("mutate,code", [
    (lambda x: x.update(schema_version="other/v9"), "trust_schema_version_unsupported"),
    (lambda x: x.update(expires_at="2025-01-01T00:00:00Z"), "trust_configuration_not_current"),
    (lambda x: x["repository"].update(id=True), "trust_repository_id_invalid"),
    (lambda x: x["workflows"].append(copy.deepcopy(x["workflows"][0])), "trust_workflow_identity_invalid_or_duplicate"),
    (lambda x: x["signers"][0].update(public_key_ed25519="bad"), "trust_signer_public_key_invalid"),
    (lambda x: x["signers"][0].update(not_after=1600000000), "trust_signer_validity_invalid"),
    (lambda x: x["event_roles"].update(approval_issued=["missing-role"]), "trust_event_role_has_no_signer"),
    (lambda x: x["quorums"].update(repair_approval=2), "trust_quorum_unattainable"),
    (lambda x: x["ledger"].update(checkpoint_commit_sha="not-a-commit"), "trust_ledger_checkpoint_commit_invalid"),
])
def test_rejects_invalid_trust_configuration(mutate, code):
    value = fixture()
    mutate(value)
    raw = canonical_trust_json(value)
    with pytest.raises(TrustConfigurationError, match=code):
        load_trust_configuration(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)


def test_revocation_is_evaluated_at_approval_time():
    value = fixture()
    value["signers"][0]["revoked_at"] = NOW + 100
    cfg = load(value)
    key = cfg.signers["approver-key-0001"]
    assert key.is_valid_for("repair_approver", NOW)
    assert not key.is_valid_for("repair_approver", NOW + 100)


def test_rejects_noncanonical_duplicate_key_and_bom():
    raw = b'{"schema_version":"x","schema_version":"y"}\n'
    with pytest.raises(TrustConfigurationError, match="trust_duplicate_json_key"):
        load_trust_configuration(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)
    raw = bytes((239, 187, 191)) + canonical_trust_json(fixture())
    with pytest.raises(TrustConfigurationError, match="trust_bytes_invalid_or_too_large"):
        load_trust_configuration(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)


def test_rejects_unattainable_quorum_and_unknown_event():
    value = fixture()
    value["quorums"]["repair_approval"] = 2
    raw = canonical_trust_json(value)
    with pytest.raises(TrustConfigurationError, match="trust_quorum_unattainable"):
        load_trust_configuration(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)
    value = fixture()
    value["event_roles"]["arbitrary_event"] = ["repair_approver"]
    value["quorums"]["arbitrary_event"] = 1
    raw = canonical_trust_json(value)
    with pytest.raises(TrustConfigurationError, match="trust_event_role_name_invalid"):
        load_trust_configuration(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)


def test_rejects_same_public_key_registered_under_multiple_signer_ids():
    value = fixture()
    duplicate = copy.deepcopy(value["signers"][0])
    duplicate["key_id"] = "second-approver-0001"
    value["signers"].append(duplicate)
    raw = canonical_trust_json(value)
    with pytest.raises(TrustConfigurationError, match="trust_signer_public_key_duplicate"):
        load_trust_configuration(raw, expected_sha256=hashlib.sha256(raw).hexdigest(), now_epoch=NOW)


def test_json_schema_accepts_the_runtime_fixture():
    import json
    from pathlib import Path
    import jsonschema

    schema_path = Path(__file__).parents[2] / "audit_engine" / "decision_ledger" / "schemas" / "trust-configuration-v1.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.validate(fixture(), schema)
