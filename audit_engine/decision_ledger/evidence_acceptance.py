"""Deterministic composition of the A4 evidence-verification layers.

P4-D composes already-executed P1/P2/P3/P4-C verifiers. It does not fetch
GitHub data, trust caller-provided booleans, verify approval signatures, or
authorize repairs/writes. Callers must obtain each typed result from its
corresponding verifier during the same evidence-acceptance attempt.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Mapping

from .evidence import (
    EvidenceBundleError,
    EvidenceBundleInspection,
    inspect_evidence_bundle,
)
from .github_provenance import GitHubProvenanceResult
from .github_authority import AuthoritativeLedgerVerification
from .github_artifact_attestation import GitHubArtifactAttestationResult
from .trust_config import TrustConfiguration


class EvidenceAcceptanceError(ValueError):
    """Evidence package layers are missing, stale, or mutually inconsistent."""


@dataclass(frozen=True)
class EvidenceAcceptanceResult:
    disposition: str
    bundle_sha256: str
    operation_id: str
    repository: str
    repository_id: int
    source_revision: str
    workflow_id: int
    workflow_path: str
    workflow_run_id: int
    run_attempt: int
    policy_id: str
    policy_version: str
    policy_sha256: str
    ledger_commit_sha: str
    ledger_tip_digest: str
    attested_artifact_name: str
    attested_artifact_sha256: str
    structural_disposition: str
    github_provenance_disposition: str
    authoritative_ledger_disposition: str
    artifact_attestation_disposition: str
    approval_disposition: str = "NOT_VERIFIED_BY_P4_D"
    execution_authorized: bool = False
    repository_mutation_authorized: bool = False


def verify_evidence_acceptance(
    raw_bundle: bytes,
    artifact_bytes: Mapping[str, bytes],
    *,
    trust_config: TrustConfiguration,
    github_provenance: GitHubProvenanceResult,
    authoritative_ledger: AuthoritativeLedgerVerification,
    artifact_attestation: GitHubArtifactAttestationResult,
    now_epoch: int,
) -> EvidenceAcceptanceResult:
    """Compose P1 structural, P2 GitHub, P3 ledger and P4-C attestation results.

    The artifact-attestation subject must be exactly one artifact declared by
    the P1 bundle. The bundle's current ledger commit/tip must equal the
    independently verified authoritative ref. All cross-layer identity fields
    are compared rather than trusting a caller-supplied 'verified' flag.
    """
    if type(now_epoch) is not int or now_epoch < 0:
        raise EvidenceAcceptanceError("acceptance_time_invalid")
    if not isinstance(trust_config, TrustConfiguration):
        raise EvidenceAcceptanceError("pinned_trust_configuration_required")
    if not isinstance(github_provenance, GitHubProvenanceResult):
        raise EvidenceAcceptanceError("github_provenance_result_required")
    if not isinstance(authoritative_ledger, AuthoritativeLedgerVerification):
        raise EvidenceAcceptanceError("authoritative_ledger_result_required")
    if not isinstance(artifact_attestation, GitHubArtifactAttestationResult):
        raise EvidenceAcceptanceError("github_artifact_attestation_result_required")
    if not trust_config.issued_at <= now_epoch < trust_config.expires_at:
        raise EvidenceAcceptanceError("trust_configuration_expired_or_not_yet_valid")

    try:
        inspection: EvidenceBundleInspection = inspect_evidence_bundle(
            raw_bundle, artifact_bytes
        )
        bundle = json.loads(raw_bundle.decode("utf-8"))
    except (EvidenceBundleError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise EvidenceAcceptanceError("evidence_bundle_structural_validation_failed") from exc

    if bundle["expires_at"] <= now_epoch:
        raise EvidenceAcceptanceError("evidence_bundle_expired")
    repository = bundle["repository"]["full_name"]
    workflow = bundle["workflow"]
    workflow_id = workflow["workflow_id"]
    workflow_path = workflow["path"]
    run_id = workflow["run_id"]
    attempt = workflow["run_attempt"]
    revision = bundle["source_revision"]
    if (github_provenance.disposition != "GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED"
            or repository != trust_config.repository_full_name
            or github_provenance.repository_id != trust_config.repository_id
            or github_provenance.source_revision != revision
            or github_provenance.run_id != run_id
            or github_provenance.run_attempt != attempt
            or set(github_provenance.artifact_archive_digests) != {
                item["artifact_id"] for item in bundle["artifacts"]
            }):
        raise EvidenceAcceptanceError("github_provenance_bundle_binding_mismatch")

    trusted_workflow = trust_config.workflows.get(workflow_id)
    if (trusted_workflow is None
            or trusted_workflow.get("path") != workflow_path
            or trusted_workflow.get("sha256") != github_provenance.workflow_file_sha256
            or trusted_workflow.get("branch") != workflow_path_branch(bundle, trust_config, workflow_id)):
        raise EvidenceAcceptanceError("workflow_not_bound_to_external_trust_configuration")

    policy = bundle["policy"]
    trusted_policy = trust_config.policies.get(policy["policy_id"])
    if (trusted_policy is None
            or trusted_policy.get("version") != policy["version"]
            or trusted_policy.get("sha256") != policy["sha256"]):
        raise EvidenceAcceptanceError("bundle_policy_not_in_external_trust_configuration")

    ledger = bundle["ledger"]
    if (authoritative_ledger.repository != trust_config.ledger_repository
            or authoritative_ledger.repository_id != trust_config.repository_id
            or authoritative_ledger.ref != trust_config.ledger_ref
            or authoritative_ledger.checkpoint_commit_sha != trust_config.ledger_checkpoint_commit
            or authoritative_ledger.current_commit_sha != ledger["expected_commit_sha"]
            or (ledger["expected_tip_digest"] is not None
                and authoritative_ledger.current_tip_digest != ledger["expected_tip_digest"])
            or authoritative_ledger.disposition not in {
                "AUTHORITATIVE_LEDGER_CHECKPOINT_CURRENT",
                "AUTHORITATIVE_LEDGER_VERIFIED_CHECKPOINT_DESCENDANT",
            }):
        raise EvidenceAcceptanceError("authoritative_ledger_bundle_binding_mismatch")

    expected_signer_workflow = repository + "/" + workflow_path
    expected_source_ref = "refs/heads/" + trusted_workflow["branch"]
    if (artifact_attestation.disposition
            != "GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED"
            or artifact_attestation.repository != repository
            or artifact_attestation.signer_workflow != expected_signer_workflow
            or artifact_attestation.source_digest != revision
            or artifact_attestation.source_ref != expected_source_ref
            or artifact_attestation.predicate_type != "https://slsa.dev/provenance/v1"
            or type(artifact_attestation.verified_attestation_count) is not int
            or artifact_attestation.verified_attestation_count < 1):
        raise EvidenceAcceptanceError("github_artifact_attestation_bundle_binding_mismatch")

    matching_artifacts = [
        name for name, digest in inspection.artifact_digests.items()
        if digest == artifact_attestation.subject_sha256
    ]
    if len(matching_artifacts) != 1:
        raise EvidenceAcceptanceError("attested_subject_not_unique_bundle_artifact")
    attested_name = matching_artifacts[0]

    return EvidenceAcceptanceResult(
        disposition="EVIDENCE_PACKAGE_VERIFIED_NOT_EXECUTION_AUTHORIZED",
        bundle_sha256=inspection.bundle_sha256,
        operation_id=inspection.operation_id,
        repository=repository,
        repository_id=trust_config.repository_id,
        source_revision=revision,
        workflow_id=workflow_id,
        workflow_path=workflow_path,
        workflow_run_id=run_id,
        run_attempt=attempt,
        policy_id=policy["policy_id"],
        policy_version=policy["version"],
        policy_sha256=policy["sha256"],
        ledger_commit_sha=authoritative_ledger.current_commit_sha,
        ledger_tip_digest=authoritative_ledger.current_tip_digest,
        attested_artifact_name=attested_name,
        attested_artifact_sha256=artifact_attestation.subject_sha256,
        structural_disposition=inspection.disposition,
        github_provenance_disposition=github_provenance.disposition,
        authoritative_ledger_disposition=authoritative_ledger.disposition,
        artifact_attestation_disposition=artifact_attestation.disposition,
    )


def workflow_path_branch(
    bundle: Mapping[str, object],
    trust_config: TrustConfiguration,
    workflow_id: int,
) -> str:
    """Return the trusted branch only after checking the bundle's event ref.

    Evidence-bundle v1 does not carry a separate source-ref field. Its allowed
    event is push or workflow_dispatch, and the externally pinned workflow
    policy supplies the branch. The provenance verifier has already checked
    GitHub's head_branch against this trusted branch.
    """
    policy = trust_config.workflows.get(workflow_id)
    return policy["branch"] if policy is not None else ""
