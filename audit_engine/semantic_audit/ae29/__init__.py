"""AE-29 bounded iterative repository audit and self-correction control."""

from .controller import (
    SESSION_SCHEMA,
    FINDING_SCHEMA,
    AUDIT_SCHEMA,
    HANDOFF_SCHEMA,
    REPAIR_SCHEMA,
    VERIFICATION_SCHEMA,
    DECISION_SCHEMA,
    AE29_REPOSITORY_MANIFEST_ID,
    MAX_ITERATIONS,
    IterativeAuditError,
    RepositorySnapshot,
    DecisionMemory,
    make_finding,
    validate_finding,
    make_audit_report,
    validate_audit_report,
    make_neural_handoff,
    bind_ae28_interpretation,
    validate_neural_handoff,
    make_repair_proposal,
    validate_repair,
    make_verification,
    validate_verification,
    make_decision_record,
    validate_decision_record,
    start_session,
    evaluate_iteration,
    advance_session,
    materialize_accepted_snapshot,
)

from .ae32c_bridge import (
    HANDOFF_SCHEMA as AE32C_HANDOFF_SCHEMA,
    AE32CBridgeError,
    build_ae32c_finding_handoff,
    verify_ae32c_finding_handoff,
)

from .remediation_decision import (
    DECISION_SCHEMA as REMEDIATION_DECISION_SCHEMA,
    CANDIDATE_SPACE_SCHEMA as REMEDIATION_CANDIDATE_SPACE_SCHEMA,
    RemediationDecisionError,
    seal_candidate_space,
    evaluate_remediation_candidates,
    verify_remediation_decision,
)

from .remediation_compiler import (
    COMPOSITION_SCHEMA as REMEDIATION_COMPOSITION_SCHEMA,
    REPAIR_SCHEMA as DETERMINISTIC_REPAIR_SCHEMA,
    BYTE_REPLACE_OPERATOR,
    CHECKER_ID as REMEDIATION_COMPOSITION_CHECKER_ID,
    CHECKER_VERSION as REMEDIATION_COMPOSITION_CHECKER_VERSION,
    RemediationCompilationError,
    execute_action_composition,
    verify_action_composition,
    compile_deterministic_repair,
    verify_deterministic_repair_proposal,
)

from .remediation_trust import (
    APPROVAL_ED25519_POLICY_SCHEMA as REMEDIATION_ED25519_APPROVAL_POLICY_SCHEMA,
    APPROVAL_ED25519_SCHEMA as REMEDIATION_ED25519_APPROVAL_SCHEMA,
    RUNNER_POLICY_SCHEMA as REMEDIATION_RUNNER_POLICY_SCHEMA,
    RUNNER_ATTESTATION_SCHEMA as REMEDIATION_RUNNER_ATTESTATION_SCHEMA,
    APPROVAL_CONSUMPTION_SCHEMA as REMEDIATION_APPROVAL_CONSUMPTION_SCHEMA,
    RemediationTrustError,
    verify_validation_runner_attestation,
    verify_ed25519_repair_approval,
    consume_repair_approval_once,
    consume_ed25519_repair_approval_once,
)

from .git_approval import (
    append_verified_approval_issue_git,
    consume_ed25519_repair_approval_once_git,
)

from .remediation_validation import (
    APPROVAL_POLICY_SCHEMA as REMEDIATION_APPROVAL_POLICY_SCHEMA,
    APPROVAL_SCHEMA as REMEDIATION_APPROVAL_SCHEMA,
    AFTER_STATE_VALIDATION_SCHEMA as REMEDIATION_AFTER_STATE_VALIDATION_SCHEMA,
    RemediationValidationError,
    verify_repair_approval,
    validate_predicted_after_state,
)

from .remediation_controller import (
    INTAKE_SCHEMA as REMEDIATION_INTAKE_SCHEMA,
    RemediationIntakeError,
    evaluate_deterministic_remediation_intake,
    verify_deterministic_remediation_intake,
)

__all__ = [
    "SESSION_SCHEMA", "FINDING_SCHEMA", "AUDIT_SCHEMA", "HANDOFF_SCHEMA",
    "REPAIR_SCHEMA", "VERIFICATION_SCHEMA", "DECISION_SCHEMA", "AE29_REPOSITORY_MANIFEST_ID",
    "MAX_ITERATIONS", "IterativeAuditError", "RepositorySnapshot",
    "DecisionMemory", "make_finding", "validate_finding", "make_audit_report",
    "validate_audit_report", "make_neural_handoff", "bind_ae28_interpretation", "validate_neural_handoff",
    "make_repair_proposal", "validate_repair", "make_verification",
    "validate_verification", "make_decision_record", "validate_decision_record",
    "start_session", "evaluate_iteration", "advance_session",
    "materialize_accepted_snapshot",
    "AE32C_HANDOFF_SCHEMA", "AE32CBridgeError",
    "build_ae32c_finding_handoff", "verify_ae32c_finding_handoff",
    "REMEDIATION_DECISION_SCHEMA", "REMEDIATION_CANDIDATE_SPACE_SCHEMA",
    "RemediationDecisionError", "seal_candidate_space",
    "evaluate_remediation_candidates", "verify_remediation_decision",
    "REMEDIATION_INTAKE_SCHEMA", "RemediationIntakeError",
    "evaluate_deterministic_remediation_intake",
    "verify_deterministic_remediation_intake",
    "REMEDIATION_COMPOSITION_SCHEMA", "DETERMINISTIC_REPAIR_SCHEMA",
    "BYTE_REPLACE_OPERATOR", "REMEDIATION_COMPOSITION_CHECKER_ID",
    "REMEDIATION_COMPOSITION_CHECKER_VERSION", "RemediationCompilationError",
    "execute_action_composition", "verify_action_composition",
    "compile_deterministic_repair", "verify_deterministic_repair_proposal",
    "REMEDIATION_APPROVAL_POLICY_SCHEMA", "REMEDIATION_APPROVAL_SCHEMA",
    "REMEDIATION_AFTER_STATE_VALIDATION_SCHEMA", "RemediationValidationError",
    "verify_repair_approval", "validate_predicted_after_state",
    "REMEDIATION_ED25519_APPROVAL_POLICY_SCHEMA", "REMEDIATION_ED25519_APPROVAL_SCHEMA",
    "REMEDIATION_RUNNER_POLICY_SCHEMA", "REMEDIATION_RUNNER_ATTESTATION_SCHEMA",
    "REMEDIATION_APPROVAL_CONSUMPTION_SCHEMA", "RemediationTrustError",
    "verify_validation_runner_attestation", "verify_ed25519_repair_approval",
    "consume_repair_approval_once", "consume_ed25519_repair_approval_once",
    "append_verified_approval_issue_git", "consume_ed25519_repair_approval_once_git",
]
