from __future__ import annotations

import hashlib
from dataclasses import replace

import pytest

from audit_engine.decision_ledger.evidence import (
    EVIDENCE_BUNDLE_SCHEMA_VERSION, canonical_evidence_json,
)
from audit_engine.decision_ledger.github_provenance import GitHubProvenanceResult
from audit_engine.decision_ledger.github_authority import AuthoritativeLedgerVerification
from audit_engine.decision_ledger.github_artifact_attestation import GitHubArtifactAttestationResult
from audit_engine.decision_ledger.trust_config import TrustConfiguration
from audit_engine.decision_ledger.evidence_acceptance import (
    EvidenceAcceptanceError, verify_evidence_acceptance,
)

REPO = "snoopdock/Finite_element_analysis_project"
BRANCH = "stage1/section-uuids"
PATH = ".github/workflows/audit.yml"
REVISION = "a" * 40
WORKFLOW_DIGEST = "b" * 64
LEDGER_COMMIT = "c" * 40
LEDGER_TIP = "d" * 64
NOW = 1_800_000_000
PAYLOAD = b"receipt artifact bytes\n"
PAYLOAD_DIGEST = hashlib.sha256(PAYLOAD).hexdigest()


def fixture():
    bundle = {
        "schema_version": EVIDENCE_BUNDLE_SCHEMA_VERSION,
        "repository": {"full_name": REPO},
        "source_revision": REVISION,
        "workflow": {"workflow_id": 12345, "path": PATH, "run_id": 987654,
                     "run_attempt": 2, "event": "workflow_dispatch",
                     "status": "completed", "conclusion": "success"},
        "validator": {"implementation_revision": "e" * 40,
                      "schema_version": "ae-ledger/evidence-bundle/v1"},
        "policy": {"policy_id": "policy-0001", "version": "1", "sha256": "f" * 64},
        "approval": {"approval_id": "approval-0001", "nonce": "nonce-00000001",
                     "record_sha256": "1" * 64, "expires_at": NOW + 1000,
                     "signer_key_ids": ["approval-key-01"]},
        "ledger": {"expected_commit_sha": LEDGER_COMMIT,
                   "expected_tip_digest": LEDGER_TIP},
        "artifacts": [{"artifact_id": 123, "name": "receipt.json",
                       "sha256": PAYLOAD_DIGEST, "size": len(PAYLOAD),
                       "kind": "test_results", "media_type": "application/json"}],
        "created_at": "2026-11-29T12:00:00Z",
        "expires_at": NOW + 2000,
        "operation_id": "operation-0001",
    }
    config = TrustConfiguration(
        trust_config_id="trust-config-0001", version="1", digest="2" * 64,
        repository_id=1346375418, repository_full_name=REPO,
        workflows={12345: {"path": PATH, "sha256": WORKFLOW_DIGEST, "branch": BRANCH}},
        policies={"policy-0001": {"version": "1", "sha256": "f" * 64}},
        signers={}, event_roles={}, quorums={},
        ledger_repository=REPO, ledger_ref="refs/heads/stage1/section-uuids-ledger",
        ledger_checkpoint_commit=LEDGER_COMMIT, ledger_checkpoint_tip=LEDGER_TIP,
        issued_at=NOW - 1000, expires_at=NOW + 5000,
    )
    provenance = GitHubProvenanceResult(
        disposition="GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED",
        repository_id=1346375418, run_id=987654, run_attempt=2,
        source_revision=REVISION, workflow_file_sha256=WORKFLOW_DIGEST,
        artifact_archive_digests={123: "3" * 64},
    )
    ledger = AuthoritativeLedgerVerification(
        disposition="AUTHORITATIVE_LEDGER_VERIFIED_CHECKPOINT_DESCENDANT",
        repository=REPO, repository_id=1346375418,
        ref="refs/heads/stage1/section-uuids-ledger",
        checkpoint_commit_sha=LEDGER_COMMIT, current_commit_sha=LEDGER_COMMIT,
        checkpoint_tip_digest=LEDGER_TIP, current_tip_digest=LEDGER_TIP,
        checkpoint_event_count=1, current_event_count=1, descendant_commits=0,
    )
    attestation = GitHubArtifactAttestationResult(
        disposition="GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED",
        repository=REPO, signer_workflow=REPO + "/" + PATH,
        source_digest=REVISION, source_ref="refs/heads/" + BRANCH,
        subject_sha256=PAYLOAD_DIGEST,
        predicate_type="https://slsa.dev/provenance/v1",
        verified_attestation_count=1,
    )
    return bundle, {"receipt.json": PAYLOAD}, config, provenance, ledger, attestation


def verify(args):
    bundle, artifacts, config, provenance, ledger, attestation = args
    return verify_evidence_acceptance(
        canonical_evidence_json(bundle), artifacts, trust_config=config,
        github_provenance=provenance, authoritative_ledger=ledger,
        artifact_attestation=attestation, now_epoch=NOW,
    )


def test_composes_all_four_verification_layers_without_granting_authority():
    args = fixture()
    result = verify(args)
    assert result.disposition == "EVIDENCE_PACKAGE_VERIFIED_NOT_EXECUTION_AUTHORIZED"
    assert result.operation_id == "operation-0001"
    assert result.attested_artifact_name == "receipt.json"
    assert result.structural_disposition == "STRUCTURALLY_VALID_UNTRUSTED"
    assert result.github_provenance_disposition == "GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED"
    assert result.authoritative_ledger_disposition == "AUTHORITATIVE_LEDGER_VERIFIED_CHECKPOINT_DESCENDANT"
    assert result.execution_authorized is False
    assert result.repository_mutation_authorized is False
    assert result.approval_disposition == "NOT_VERIFIED_BY_P4_D"


@pytest.mark.parametrize("change", [
    lambda b, c, p, l, a: (b, c, replace(p, source_revision="9" * 40), l, a),
    lambda b, c, p, l, a: (b, c, replace(p, run_id=987655), l, a),
    lambda b, c, p, l, a: (b, c, replace(p, workflow_file_sha256="9" * 64), l, a),
    lambda b, c, p, l, a: (b, c, p, replace(l, current_commit_sha="9" * 40), a),
    lambda b, c, p, l, a: (b, c, p, replace(l, current_tip_digest="9" * 64), a),
    lambda b, c, p, l, a: (b, c, p, l, replace(a, source_ref="refs/heads/main")),
    lambda b, c, p, l, a: (b, c, p, l, replace(a, subject_sha256="9" * 64)),
])
def test_rejects_cross_layer_substitution(change):
    args = fixture()
    b, c, config, p, l, a = args
    with pytest.raises(EvidenceAcceptanceError):
        changed = change(b, c, p, l, a)
        verify((changed[0], changed[1], config, *changed[2:]))


def test_rejects_workflow_or_policy_not_pinned():
    args = fixture()
    b, c, config, p, l, a = args
    workflows = dict(config.workflows)
    workflows[12345] = {"path": PATH, "sha256": "9" * 64, "branch": BRANCH}
    with pytest.raises(EvidenceAcceptanceError, match="workflow_not_bound"):
        verify((b, c, replace(config, workflows=workflows), p, l, a))
    policies = dict(config.policies)
    policies["policy-0001"] = {"version": "2", "sha256": "f" * 64}
    with pytest.raises(EvidenceAcceptanceError, match="policy_not_in"):
        verify((b, c, replace(config, policies=policies), p, l, a))


def test_rejects_attestation_subject_not_in_bundle():
    args = fixture()
    b, c, config, p, l, a = args
    a = replace(a, subject_sha256="9" * 64)
    with pytest.raises(EvidenceAcceptanceError, match="attested_subject_not_unique"):
        verify((b, c, config, p, l, a))


def test_rejects_expired_bundle_or_trust_configuration():
    args = fixture()
    b, c, config, p, l, a = args
    with pytest.raises(EvidenceAcceptanceError, match="trust_configuration_expired"):
        verify((b, c, replace(config, expires_at=NOW), p, l, a))
    b["expires_at"] = NOW - 1
    with pytest.raises(EvidenceAcceptanceError, match="evidence_bundle_expired"):
        verify((b, c, config, p, l, a))


def test_requires_real_typed_verifier_results_not_boolean_flags():
    args = fixture()
    b, c, config, _p, l, a = args
    with pytest.raises(EvidenceAcceptanceError, match="github_provenance_result_required"):
        verify_evidence_acceptance(
            canonical_evidence_json(b), c, trust_config=config,
            github_provenance=True, authoritative_ledger=l,
            artifact_attestation=a, now_epoch=NOW,
        )


def test_rejects_invalid_policy_and_ledger_dispositions():
    args = fixture()
    b, c, config, p, l, a = args
    with pytest.raises(EvidenceAcceptanceError, match="ledger_bundle_binding"):
        verify((b, c, config, p, replace(l, disposition="UNVERIFIED"), a))
    with pytest.raises(EvidenceAcceptanceError, match="github_artifact_attestation_bundle"):
        verify((b, c, config, p, l, replace(a, disposition="UNVERIFIED")))
