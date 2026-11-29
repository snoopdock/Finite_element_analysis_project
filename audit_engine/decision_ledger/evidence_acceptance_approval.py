"""P4-F composition: verify a P4-D evidence package and its AE-29 approval.

Verification only: no consumption, repair execution, or repository mutation.
"""
from __future__ import annotations
from dataclasses import dataclass
import hashlib
import json
from typing import Any, Mapping
from audit_engine.semantic_audit.ae24.contracts import canonical
from .evidence_acceptance import EvidenceAcceptanceError, EvidenceAcceptanceResult, verify_evidence_acceptance
from .github_provenance import GitHubProvenanceResult
from .github_authority import AuthoritativeLedgerVerification
from .github_artifact_attestation import GitHubArtifactAttestationResult
from .role_verification import verify_ed25519_repair_approval_with_trust_configuration
from .trust_config import TrustConfiguration

class ApprovedEvidenceAcceptanceError(ValueError):
    """Evidence package or its AE-29 approval failed P4-F verification."""

@dataclass(frozen=True)
class ApprovedEvidenceAcceptanceResult:
    disposition: str
    evidence_acceptance: EvidenceAcceptanceResult
    approval_id: str
    approval_record_sha256: str
    repair_sha256: str
    approval_policy_id: str
    approval_policy_version: str
    approval_policy_sha256: str
    signer_key_id: str
    approval_expires_at: int
    approval_signature_and_role_disposition: str
    approval_consumption_disposition: str = "NOT_CONSUMED_BY_P4_F"
    execution_authorized: bool = False
    repository_mutation_authorized: bool = False

def verify_approved_evidence_package(
    raw_bundle: bytes, artifact_bytes: Mapping[str, bytes], *,
    trust_config: TrustConfiguration,
    github_provenance: GitHubProvenanceResult,
    authoritative_ledger: AuthoritativeLedgerVerification,
    artifact_attestation: GitHubArtifactAttestationResult,
    repair_proposal: Mapping[str, Any], approval_record: Mapping[str, Any],
    trusted_approval_policy: Mapping[str, Any], approval_policy_sha256: str,
    now_epoch: int,
) -> ApprovedEvidenceAcceptanceResult:
    """Compose P4-D with proposal-bound AE-29 Ed25519 approval verification.

    The manifest must contain canonical approval-record bytes as kind
    approval_record and canonical repair-proposal bytes as kind other.
    Approval consumption remains a separate Git-ledger transaction.
    """
    try:
        accepted = verify_evidence_acceptance(
            raw_bundle, artifact_bytes, trust_config=trust_config,
            github_provenance=github_provenance,
            authoritative_ledger=authoritative_ledger,
            artifact_attestation=artifact_attestation, now_epoch=now_epoch,
        )
        bundle = json.loads(raw_bundle.decode("utf-8"))
        if not isinstance(repair_proposal, Mapping) or not isinstance(approval_record, Mapping):
            raise ApprovedEvidenceAcceptanceError("approval_or_proposal_object_invalid")
        approval_bytes = canonical(dict(approval_record))
        proposal_bytes = canonical(dict(repair_proposal))
        if not isinstance(approval_bytes, bytes) or not isinstance(proposal_bytes, bytes):
            raise ApprovedEvidenceAcceptanceError("approval_or_proposal_canonicalization_invalid")
        approval_digest = hashlib.sha256(approval_bytes).hexdigest()
        proposal_digest = hashlib.sha256(proposal_bytes).hexdigest()
        manifest = bundle["artifacts"]
        approval_items = [item for item in manifest
                          if item["kind"] == "approval_record" and item["sha256"] == approval_digest]
        proposal_items = [item for item in manifest
                          if item["kind"] == "other" and item["sha256"] == proposal_digest]
        if len(approval_items) != 1 or len(proposal_items) != 1:
            raise ApprovedEvidenceAcceptanceError("approval_or_proposal_artifact_binding_invalid")
        if (artifact_bytes.get(approval_items[0]["name"]) != approval_bytes
                or artifact_bytes.get(proposal_items[0]["name"]) != proposal_bytes):
            raise ApprovedEvidenceAcceptanceError("approval_or_proposal_artifact_bytes_mismatch")
        verified = verify_ed25519_repair_approval_with_trust_configuration(
            repair_proposal=repair_proposal, approval_record=approval_record,
            trusted_policy=trusted_approval_policy,
            expected_policy_sha256=approval_policy_sha256,
            config=trust_config, now_epoch=now_epoch,
        )
        meta = bundle["approval"]
        if (
            meta["approval_id"] != verified["approval_id"]
            or meta["nonce"] != verified["nonce"]
            or meta["record_sha256"] != verified["approval_record_sha256"]
            or meta["expires_at"] != verified["expires_at"]
            or meta["signer_key_ids"] != [verified["signer_key_id"]]
            or repair_proposal.get("repair_sha256") != verified["repair_sha256"]
        ):
            raise ApprovedEvidenceAcceptanceError("approval_bundle_binding_mismatch")
        return ApprovedEvidenceAcceptanceResult(
            disposition="EVIDENCE_PACKAGE_AND_APPROVAL_VERIFIED_NOT_EXECUTION_AUTHORIZED",
            evidence_acceptance=accepted,
            approval_id=verified["approval_id"],
            approval_record_sha256=verified["approval_record_sha256"],
            repair_sha256=verified["repair_sha256"],
            approval_policy_id=verified["approval_policy_id"],
            approval_policy_version=verified["approval_policy_version"],
            approval_policy_sha256=verified["approval_policy_sha256"],
            signer_key_id=verified["signer_key_id"],
            approval_expires_at=verified["expires_at"],
            approval_signature_and_role_disposition=verified["signature_and_role_disposition"],
        )
    except ApprovedEvidenceAcceptanceError:
        raise
    except (EvidenceAcceptanceError, KeyError, TypeError, ValueError) as exc:
        raise ApprovedEvidenceAcceptanceError("approved_evidence_acceptance_failed:" + type(exc).__name__ + ":" + str(exc)) from exc


@dataclass(frozen=True)
class ApprovalLedgerStateResult:
    disposition: str
    approved_evidence: ApprovedEvidenceAcceptanceResult
    authoritative_ledger_commit_sha: str
    authoritative_ledger_tip_digest: str
    verified_at_epoch: int
    approval_issued: bool
    approval_consumed: bool
    approval_revoked: bool
    approval_state_disposition: str
    execution_authorized: bool = False
    repository_mutation_authorized: bool = False


def verify_approved_evidence_package_state(
    raw_bundle: bytes, artifact_bytes: Mapping[str, bytes], *,
    trust_config: TrustConfiguration,
    github_provenance: GitHubProvenanceResult,
    authoritative_ledger: AuthoritativeLedgerVerification,
    artifact_attestation: GitHubArtifactAttestationResult,
    repair_proposal: Mapping[str, Any], approval_record: Mapping[str, Any],
    trusted_approval_policy: Mapping[str, Any], approval_policy_sha256: str,
    now_epoch: int,
) -> ApprovalLedgerStateResult:
    """Verify approval signature and current issued/consumed/revoked ledger state.

    Requires P3's actual reconstructed VerifiedLedger from the same current
    snapshot. A summary-only P3 object, stale verification time, substituted
    snapshot, missing issuance event, consumed approval, or revoked approval
    fails closed. This is still verification, not one-time consumption.
    """
    from .ledger import VerifiedLedger
    if not isinstance(authoritative_ledger, AuthoritativeLedgerVerification):
        raise ApprovedEvidenceAcceptanceError("authoritative_ledger_result_required")
    state = authoritative_ledger.verified_ledger
    if not isinstance(state, VerifiedLedger):
        raise ApprovedEvidenceAcceptanceError("authoritative_ledger_reconstructed_state_required")
    if (
        type(now_epoch) is not int
        or authoritative_ledger.verified_at_epoch != now_epoch
        or state.snapshot.commit_sha != authoritative_ledger.current_commit_sha
        or state.tip_digest != authoritative_ledger.current_tip_digest
        or authoritative_ledger.repository != trust_config.ledger_repository
        or authoritative_ledger.ref != trust_config.ledger_ref
        or authoritative_ledger.checkpoint_commit_sha != trust_config.ledger_checkpoint_commit
        or authoritative_ledger.checkpoint_tip_digest != trust_config.ledger_checkpoint_tip
        or authoritative_ledger.disposition not in {
            "AUTHORITATIVE_LEDGER_CHECKPOINT_CURRENT",
            "AUTHORITATIVE_LEDGER_VERIFIED_CHECKPOINT_DESCENDANT",
        }
    ):
        raise ApprovedEvidenceAcceptanceError("authoritative_ledger_state_binding_or_freshness_invalid")

    accepted = verify_approved_evidence_package(
        raw_bundle, artifact_bytes, trust_config=trust_config,
        github_provenance=github_provenance,
        authoritative_ledger=authoritative_ledger,
        artifact_attestation=artifact_attestation,
        repair_proposal=repair_proposal, approval_record=approval_record,
        trusted_approval_policy=trusted_approval_policy,
        approval_policy_sha256=approval_policy_sha256, now_epoch=now_epoch,
    )
    issued = state.issued_approvals.get(accepted.approval_id)
    if not isinstance(issued, Mapping):
        raise ApprovedEvidenceAcceptanceError("approval_not_issued_in_authoritative_ledger")
    expected_issued = {
        "approval_id": accepted.approval_id,
        "nonce": accepted.approved_evidence.approval_id and approval_record.get("nonce"),
        "approval_record_sha256": accepted.approval_record_sha256,
        "repair_sha256": accepted.repair_sha256,
        "base_snapshot_sha256": approval_record.get("base_snapshot_sha256"),
        "after_snapshot_sha256": approval_record.get("after_snapshot_sha256"),
        "approval_policy_sha256": accepted.approval_policy_sha256,
        "expires_at": accepted.approval_expires_at,
    }
    if any(issued.get(key) != value for key, value in expected_issued.items()):
        raise ApprovedEvidenceAcceptanceError("approval_issuance_event_binding_mismatch")
    if approval_record.get("nonce") not in state.used_nonces:
        raise ApprovedEvidenceAcceptanceError("approval_nonce_absent_from_authoritative_state")
    if accepted.approval_id in state.revoked_approvals:
        raise ApprovedEvidenceAcceptanceError("approval_revoked_in_authoritative_ledger")
    if accepted.approval_id in state.consumed_approvals:
        raise ApprovedEvidenceAcceptanceError("approval_already_consumed_in_authoritative_ledger")
    return ApprovalLedgerStateResult(
        disposition="EVIDENCE_PACKAGE_APPROVAL_AND_LEDGER_STATE_VERIFIED_NOT_EXECUTION_AUTHORIZED",
        approved_evidence=accepted,
        authoritative_ledger_commit_sha=authoritative_ledger.current_commit_sha,
        authoritative_ledger_tip_digest=authoritative_ledger.current_tip_digest,
        verified_at_epoch=now_epoch,
        approval_issued=True,
        approval_consumed=False,
        approval_revoked=False,
        approval_state_disposition="ISSUED_UNCONSUMED_UNREVOKED",
    )
