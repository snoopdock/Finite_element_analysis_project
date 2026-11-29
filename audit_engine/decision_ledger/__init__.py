"""AE-32C append-only decision ledger core (not an execution authority)."""
from .ledger import (
    LedgerAmbiguousOutcome, LedgerConflict, LedgerError, LedgerIntegrityError,
    LedgerPolicy, LedgerPolicyError, LedgerSnapshot, TrustedSigner, VerifiedLedger,
    append_event, build_event, canonical_json, event_bytes, sha256_hex, verify_snapshot,
)
from .github_store import GitHubGitStore
from .github_authority import (
    AuthoritativeLedgerError, AuthoritativeLedgerVerification,
    GitHubLedgerReadSource, verify_authoritative_ledger,
)
from .evidence import (
    EVIDENCE_BUNDLE_SCHEMA_VERSION, EvidenceBundleError, EvidenceBundleInspection,
    canonical_evidence_json, inspect_evidence_bundle,
)
from .evidence_acceptance import (
    EvidenceAcceptanceError, EvidenceAcceptanceResult, verify_evidence_acceptance,
)
from .evidence_acceptance_approval import (
    ApprovedEvidenceAcceptanceError, ApprovedEvidenceAcceptanceResult,
    verify_approved_evidence_package, ApprovalLedgerStateResult,
    verify_approved_evidence_package_state,
)
from .github_artifact_attestation import (
    ExpectedGitHubAttestation, GitHubArtifactAttestationError,
    GitHubArtifactAttestationResult, verify_github_artifact_attestation,
)
from .runner_attestation import (
    ExpectedRunnerExecution, RunnerAttestationError, RunnerAttestationResult,
    RunnerAttestorTrust, RunnerAttestorKey, load_runner_attestor_trust,
    verify_runner_attestation,
)
from .role_verification import (
    RoleAwareVerificationError,
    append_trust_configured_approval_issue_git,
    consume_trust_configured_approval_once_git,
    build_role_aware_ledger_policy,
    verify_role_aware_ledger_snapshot,
    verify_ed25519_repair_approval_with_trust_configuration,
)
from .trust_config import (
    SCHEMA_VERSION as TRUST_CONFIGURATION_SCHEMA_VERSION,
    TrustConfiguration, TrustedKey, TrustConfigurationError,
    canonical_trust_json, load_trust_configuration,
)

__all__ = [
    "LedgerAmbiguousOutcome", "LedgerConflict", "LedgerError", "LedgerIntegrityError",
    "LedgerPolicy", "LedgerPolicyError", "LedgerSnapshot", "TrustedSigner",
    "VerifiedLedger", "append_event", "build_event", "canonical_json", "event_bytes",
    "sha256_hex", "verify_snapshot", "GitHubGitStore",
    "AuthoritativeLedgerError", "AuthoritativeLedgerVerification",
    "GitHubLedgerReadSource", "verify_authoritative_ledger",
    "EVIDENCE_BUNDLE_SCHEMA_VERSION", "EvidenceBundleError",
    "EvidenceBundleInspection", "canonical_evidence_json", "inspect_evidence_bundle",
    "TRUST_CONFIGURATION_SCHEMA_VERSION", "TrustConfiguration", "TrustedKey",
    "RoleAwareVerificationError", "append_trust_configured_approval_issue_git",
    "consume_trust_configured_approval_once_git", "build_role_aware_ledger_policy",
    "verify_role_aware_ledger_snapshot",
    "verify_ed25519_repair_approval_with_trust_configuration",
    "TrustConfigurationError", "canonical_trust_json", "load_trust_configuration",
    "ExpectedRunnerExecution", "RunnerAttestationError", "RunnerAttestationResult",
    "RunnerAttestorTrust", "RunnerAttestorKey", "load_runner_attestor_trust",
    "verify_runner_attestation",
    "EvidenceAcceptanceError", "EvidenceAcceptanceResult", "verify_evidence_acceptance",
    "ApprovedEvidenceAcceptanceError", "ApprovedEvidenceAcceptanceResult",
    "verify_approved_evidence_package", "ApprovalLedgerStateResult",
    "verify_approved_evidence_package_state",
    "ExpectedGitHubAttestation", "GitHubArtifactAttestationError",
    "GitHubArtifactAttestationResult", "verify_github_artifact_attestation",
]
