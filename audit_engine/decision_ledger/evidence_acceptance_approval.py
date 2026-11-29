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
