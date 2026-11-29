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
]
