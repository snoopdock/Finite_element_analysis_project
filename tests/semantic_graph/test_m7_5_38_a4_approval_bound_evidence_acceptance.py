from __future__ import annotations
import base64
import hashlib
from dataclasses import replace
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from audit_engine.semantic_audit.ae24.contracts import canonical, sha
from audit_engine.semantic_audit.ae29.remediation_trust import APPROVAL_ED25519_POLICY_SCHEMA, APPROVAL_ED25519_SCHEMA
from audit_engine.decision_ledger.evidence import EVIDENCE_BUNDLE_SCHEMA_VERSION, canonical_evidence_json
from audit_engine.decision_ledger.evidence_acceptance_approval import (ApprovedEvidenceAcceptanceError, verify_approved_evidence_package, verify_approved_evidence_package_state)
from audit_engine.decision_ledger.github_provenance import GitHubProvenanceResult
from audit_engine.decision_ledger.github_authority import AuthoritativeLedgerVerification
from audit_engine.decision_ledger.ledger import LedgerSnapshot, VerifiedLedger
from audit_engine.decision_ledger.github_artifact_attestation import GitHubArtifactAttestationResult
from audit_engine.decision_ledger.trust_config import TrustConfiguration, TrustedKey

NOW = 1_800_000_000
REPO = "snoopdock/Finite_element_analysis_project"
BRANCH = "stage1/section-uuids"
PATH = ".github/workflows/audit.yml"
REVISION = "a" * 40
WORKFLOW_DIGEST = "b" * 64
LEDGER_COMMIT = "c" * 40
LEDGER_TIP = "d" * 64

def fixture():
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw)
    policy_body = {
        "schema_version": APPROVAL_ED25519_POLICY_SCHEMA, "policy_id": "repair-policy-0001",
        "policy_version": "1", "algorithm": "Ed25519", "max_approval_lifetime_seconds": 3600,
        "signers": [{"key_id": "approval-key-0001", "public_key_sha256": hashlib.sha256(public).hexdigest(),
                     "not_before": NOW - 1000, "not_after": NOW + 5000, "revoked": False}],
    }
    policy_digest = sha(canonical(policy_body))
    proposal = {
        "schema_version": "ae29/deterministic-repair-proposal/v1",
        "status": "COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY",
        "base_snapshot_sha256": "1" * 64, "after_snapshot_sha256": "2" * 64,
        "approval": {"status": "NOT_CONFIGURED"},
        "authority": {"repair_authorized": False, "repository_mutation_authorized": False,
                      "commit_or_merge_authorized": False, "production_approval": False},
    }
    proposal["repair_sha256"] = sha(canonical(proposal))
    approval_body = {
        "schema_version": APPROVAL_ED25519_SCHEMA, "approval_id": "approval-real-0001",
        "repair_sha256": proposal["repair_sha256"], "base_snapshot_sha256": proposal["base_snapshot_sha256"],
        "after_snapshot_sha256": proposal["after_snapshot_sha256"], "policy_id": policy_body["policy_id"],
        "policy_version": policy_body["policy_version"], "signer_key_id": "approval-key-0001",
        "issued_at": NOW - 60, "expires_at": NOW + 1800, "nonce": "nonce-real-approval-000001",
    }
    signature = private.sign(b"AE29-REPAIR-APPROVAL-V1\\0" + canonical(approval_body))
    approval = {**approval_body, "signature_ed25519": base64.b64encode(signature).decode("ascii")}
    approval_bytes, proposal_bytes = canonical(approval), canonical(proposal)
    payload = b"audited evidence subject\n"
    artifacts = {
        "audit-report.json": payload,
        "approval-record.json": approval_bytes,
        "repair-proposal.json": proposal_bytes,
    }
    config = TrustConfiguration(
        trust_config_id="trust-config-0001", version="1", digest="e" * 64,
        repository_id=1346375418, repository_full_name=REPO,
        workflows={12345: {"path": PATH, "sha256": WORKFLOW_DIGEST, "branch": BRANCH}},
        policies={"policy-0001": {"version": "1", "sha256": "f" * 64},
                  "repair-policy-0001": {"version": "1", "sha256": policy_digest}},
        signers={"approval-key-0001": TrustedKey("approval-key-0001", public, frozenset({"repair_approver"}), NOW - 1000, NOW + 5000, None)},
        event_roles={"approval_issued": ("ledger_approver",), "approval_consumed": ("ledger_approver",),
                     "approval_revoked": ("ledger_approver",), "runner_attestation_accepted": ("runner_attestor",),
                     "trust_policy_changed": ("ledger_approver",), "repair_approval": ("repair_approver",)},
        quorums={"approval_issued": 1, "approval_consumed": 1, "approval_revoked": 1,
                 "runner_attestation_accepted": 1, "trust_policy_changed": 1, "repair_approval": 1},
        ledger_repository=REPO, ledger_ref="refs/heads/stage1/section-uuids-ledger",
        ledger_checkpoint_commit=LEDGER_COMMIT, ledger_checkpoint_tip=LEDGER_TIP,
        issued_at=NOW - 1000, expires_at=NOW + 5000,
    )
    bundle = {
        "schema_version": EVIDENCE_BUNDLE_SCHEMA_VERSION, "repository": {"full_name": REPO},
        "source_revision": REVISION,
        "workflow": {"workflow_id": 12345, "path": PATH, "run_id": 987654, "run_attempt": 2,
                     "event": "workflow_dispatch", "status": "completed", "conclusion": "success"},
        "validator": {"implementation_revision": "e" * 40, "schema_version": "ae-ledger/evidence-bundle/v1"},
        "policy": {"policy_id": "policy-0001", "version": "1", "sha256": "f" * 64},
        "approval": {"approval_id": approval["approval_id"], "nonce": approval["nonce"],
                     "record_sha256": hashlib.sha256(canonical(approval)).hexdigest(),
                     "expires_at": approval["expires_at"], "signer_key_ids": ["approval-key-0001"]},
        "ledger": {"expected_commit_sha": LEDGER_COMMIT, "expected_tip_digest": LEDGER_TIP},
        "artifacts": [
            {"artifact_id": 101, "name": "audit-report.json", "sha256": hashlib.sha256(payload).hexdigest(),
             "size": len(payload), "kind": "audit_report", "media_type": "application/json"},
            {"artifact_id": 102, "name": "approval-record.json", "sha256": hashlib.sha256(approval_bytes).hexdigest(),
             "size": len(approval_bytes), "kind": "approval_record", "media_type": "application/json"},
            {"artifact_id": 103, "name": "repair-proposal.json", "sha256": hashlib.sha256(proposal_bytes).hexdigest(),
             "size": len(proposal_bytes), "kind": "other", "media_type": "application/json"},
        ],
        "created_at": "2026-11-29T12:00:00Z", "expires_at": NOW + 2000, "operation_id": "operation-0001",
    }
    provenance = GitHubProvenanceResult(
        disposition="GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED", repository_id=1346375418,
        run_id=987654, run_attempt=2, source_revision=REVISION, workflow_file_sha256=WORKFLOW_DIGEST,
        artifact_archive_digests={101: "3" * 64, 102: "4" * 64, 103: "5" * 64},
    )
    ledger = AuthoritativeLedgerVerification(
        disposition="AUTHORITATIVE_LEDGER_CHECKPOINT_CURRENT", repository=REPO, repository_id=1346375418,
        ref="refs/heads/stage1/section-uuids-ledger", checkpoint_commit_sha=LEDGER_COMMIT,
        current_commit_sha=LEDGER_COMMIT, checkpoint_tip_digest=LEDGER_TIP, current_tip_digest=LEDGER_TIP,
        checkpoint_event_count=1, current_event_count=1, descendant_commits=0,
    )
    attestation = GitHubArtifactAttestationResult(
        disposition="GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED",
        repository=REPO, signer_workflow=REPO + "/" + PATH, source_digest=REVISION,
        source_ref="refs/heads/" + BRANCH, subject_sha256=hashlib.sha256(payload).hexdigest(),
        predicate_type="https://slsa.dev/provenance/v1", verified_attestation_count=1,
    )
    return [bundle, artifacts, config, provenance, ledger, attestation, proposal, approval, policy_body, policy_digest]

def verify(f):
    b, a, c, p, l, att, proposal, approval, policy, digest = f
    return verify_approved_evidence_package(
        canonical_evidence_json(b), a, trust_config=c, github_provenance=p,
        authoritative_ledger=l, artifact_attestation=att, repair_proposal=proposal,
        approval_record=approval, trusted_approval_policy={**policy, "policy_sha256": digest},
        approval_policy_sha256=digest, now_epoch=NOW,
    )

def test_accepts_signed_role_bound_approval_without_authority():
    result = verify(fixture())
    assert result.disposition == "EVIDENCE_PACKAGE_AND_APPROVAL_VERIFIED_NOT_EXECUTION_AUTHORIZED"
    assert result.approval_signature_and_role_disposition == "SIGNATURE_AND_ROLE_VERIFIED"
    assert result.approval_consumption_disposition == "NOT_CONSUMED_BY_P4_F"
    assert result.execution_authorized is False and result.repository_mutation_authorized is False

def test_rejects_modified_signature():
    f = fixture()
    f[7]["signature_ed25519"] = base64.b64encode(b"x" * 64).decode("ascii")
    with pytest.raises(ApprovedEvidenceAcceptanceError):
        verify(f)

def test_rejects_missing_approval_artifact():
    f = fixture()
    f[0]["artifacts"] = [x for x in f[0]["artifacts"] if x["kind"] != "approval_record"]
    with pytest.raises(ApprovedEvidenceAcceptanceError):
        verify(f)

def test_rejects_bundle_approval_metadata_substitution():
    f = fixture()
    f[0]["approval"]["approval_id"] = "approval-substituted"
    with pytest.raises(ApprovedEvidenceAcceptanceError):
        verify(f)

def test_rejects_proposal_digest_substitution():
    f = fixture()
    f[6]["after_snapshot_sha256"] = "9" * 64
    with pytest.raises(ApprovedEvidenceAcceptanceError):
        verify(f)

def test_rejects_policy_digest_not_pinned():
    f = fixture()
    f[9] = "9" * 64
    with pytest.raises(ApprovedEvidenceAcceptanceError):
        verify(f)


def verify_state(f, *, consumed=frozenset(), revoked=frozenset(), issued=True,
                 issued_override=None, verified_at=NOW, include_state=True):
    b, a, c, p, ledger, att, proposal, approval, policy, digest = f
    approval_digest = hashlib.sha256(canonical(approval)).hexdigest()
    issuance = {
        "approval_id": approval["approval_id"],
        "nonce": approval["nonce"],
        "approval_record_sha256": approval_digest,
        "repair_sha256": proposal["repair_sha256"],
        "base_snapshot_sha256": proposal["base_snapshot_sha256"],
        "after_snapshot_sha256": proposal["after_snapshot_sha256"],
        "approval_policy_sha256": digest,
        "expires_at": approval["expires_at"],
    } if issued else {}
    if issued_override is not None:
        issuance = issued_override
    state = VerifiedLedger(
        snapshot=LedgerSnapshot(LEDGER_COMMIT, "2" * 40, {}),
        ordered_events=(), tip_digest=LEDGER_TIP,
        issued_approvals={approval["approval_id"]: issuance} if issued else {},
        consumed_approvals=frozenset(consumed),
        revoked_approvals=frozenset(revoked),
        used_nonces=frozenset({approval["nonce"]}) if issued else frozenset(),
        used_operation_ids=frozenset(), accepted_attestations=frozenset(),
        changed_policies={},
    )
    if include_state:
        f[4] = replace(ledger, verified_ledger=state, verified_at_epoch=verified_at)
    return verify_approved_evidence_package_state(
        canonical_evidence_json(b), a, trust_config=c, github_provenance=p,
        authoritative_ledger=f[4], artifact_attestation=att,
        repair_proposal=proposal, approval_record=approval,
        trusted_approval_policy={**policy, "policy_sha256": digest},
        approval_policy_sha256=digest, now_epoch=NOW,
    )


def test_p4g_accepts_only_issued_unconsumed_unrevoked_approval():
    result = verify_state(fixture())
    assert result.disposition == "EVIDENCE_PACKAGE_APPROVAL_AND_LEDGER_STATE_VERIFIED_NOT_EXECUTION_AUTHORIZED"
    assert result.approval_state_disposition == "ISSUED_UNCONSUMED_UNREVOKED"
    assert result.approval_issued is True
    assert result.approval_consumed is False
    assert result.approval_revoked is False
    assert result.execution_authorized is False
    assert result.repository_mutation_authorized is False


def test_p4g_rejects_approval_missing_from_authoritative_ledger():
    with pytest.raises(ApprovedEvidenceAcceptanceError, match="approval_not_issued_in_authoritative_ledger"):
        verify_state(fixture(), issued=False)


def test_p4g_rejects_already_consumed_approval():
    f = fixture()
    with pytest.raises(ApprovedEvidenceAcceptanceError, match="approval_already_consumed"):
        verify_state(f, consumed={"approval-real-0001"})


def test_p4g_rejects_revoked_approval():
    with pytest.raises(ApprovedEvidenceAcceptanceError, match="approval_revoked"):
        verify_state(fixture(), revoked={"approval-real-0001"})


def test_p4g_rejects_issuance_event_with_mismatched_digest():
    f = fixture()
    b, a, c, p, ledger, att, proposal, approval, policy, digest = f
    wrong = {
        "approval_id": approval["approval_id"], "nonce": approval["nonce"],
        "approval_record_sha256": "9" * 64, "repair_sha256": proposal["repair_sha256"],
        "base_snapshot_sha256": proposal["base_snapshot_sha256"],
        "after_snapshot_sha256": proposal["after_snapshot_sha256"],
        "approval_policy_sha256": digest, "expires_at": approval["expires_at"],
    }
    with pytest.raises(ApprovedEvidenceAcceptanceError, match="approval_issuance_event_binding_mismatch"):
        verify_state(f, issued_override=wrong)


def test_p4g_rejects_stale_authoritative_state_result():
    with pytest.raises(ApprovedEvidenceAcceptanceError, match="freshness_invalid"):
        verify_state(fixture(), verified_at=NOW - 1)


def test_p4g_rejects_summary_only_authoritative_result():
    f = fixture()
    with pytest.raises(ApprovedEvidenceAcceptanceError, match="reconstructed_state_required"):
        verify_state(f, include_state=False)
