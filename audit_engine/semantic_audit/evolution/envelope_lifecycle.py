"""R3e.4 bounded explicit lifecycle attempt, separate from default execution.

Independent digest approval and a trusted in-process registered verifier are
premises. No replay, legacy scheduler, publication, lifecycle mutation or
global currentness claim. A fresh call may return the same deterministic ID.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
import json
from uuid import uuid4

from audit_engine.semantic_audit.findings.factory import FindingFactory
from audit_engine.semantic_audit.findings.models import AuditFinding
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2, ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis.results import GraphAnalysisResult
from audit_engine.semantic_audit.graph.analysis.models import VerificationStatus
from audit_engine.semantic_audit.rules.evaluator import RuleEvaluator
from audit_engine.semantic_audit.rules.models import RuleDisposition, RuleEvaluationResult
from audit_engine.semantic_audit.verification.integrity import validate_receipt_identity
from audit_engine.semantic_audit.verification.models import VerificationContext, VerificationDecision
from audit_engine.semantic_audit.verification.receipts import VerificationReceipt
from audit_engine.semantic_audit.verification.registry import VerifierRegistry
from audit_engine.semantic_audit.verification.service import VerificationService
from . import envelope_preparation as prep
from .envelope_link import digest_text
from .reconciliation import reconcile_analysis, reconcile_receipt, reconcile_finding

REQUEST_SCHEMA = "semantic_envelope_lifecycle_request/v1"
RECORD_SCHEMA = "semantic_envelope_lifecycle_attempt/v1"
POLICY = "bounded_envelope_lifecycle_attempt/v1"
AUTHORITY_FLAGS = prep.AUTHORITY_FLAGS


class EnvelopeLifecycleError(ordered.OrderedBindingError):
    """Refused request before operational invocation."""


def _require(ok, reason):
    if not ok:
        raise EnvelopeLifecycleError(reason)


@dataclass(frozen=True)
class EnvelopeLifecycleRecord:
    request_bytes: bytes
    evidence_bytes: bytes
    publication_authorized: bool = field(default=False, init=False)
    reuse_authorized: bool = field(default=False, init=False)
    producer_authenticated: bool = field(default=False, init=False)
    planning_authorized: bool = field(default=False, init=False)
    incremental_coverage_established: bool = field(default=False, init=False)
    execution_authorized: bool = field(default=False, init=False)
    currentness_established: bool = field(default=False, init=False)

    @property
    def request_sha256(self):
        return v2.sha256(self.request_bytes)

    @property
    def evidence_sha256(self):
        return v2.sha256(self.evidence_bytes)

    def to_dict(self):
        return json.loads(self.evidence_bytes)


def build_lifecycle_request(*, expected_preparation_request_sha256, expected_preparation_sha256,
                            **preparation_inputs):
    """Approve at most one explicit verifier invocation per API call.

    No durable nonce ledger or exactly-once claim. Repeated approved calls
    are distinct attempts; external approval retention remains a premise.
    """
    try:
        _require(digest_text(expected_preparation_request_sha256)
                 and digest_text(expected_preparation_sha256), "lifecycle_preparation_anchor")
        proposal = prep.build_preparation_request(**preparation_inputs)
        _require(v2.sha256(proposal) == expected_preparation_request_sha256,
                 "lifecycle_preparation_request")
        return v2._wire({
            "schema": REQUEST_SCHEMA, "policy": POLICY,
            "preparation_request_sha256": expected_preparation_request_sha256,
            "preparation_sha256": expected_preparation_sha256,
            "preparation_request": json.loads(proposal),
            "max_verifier_invocations": 1,
            "historical_lifecycle_mutation_permitted": False,
            **{flag: False for flag in AUTHORITY_FLAGS},
        })
    except EnvelopeLifecycleError:
        raise
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError, UnicodeError) as exc:
        raise EnvelopeLifecycleError("lifecycle_request_invalid") from exc


def execute_envelope_lifecycle(*, expected_lifecycle_request_sha256,
                               expected_preparation_request_sha256, expected_preparation_sha256,
                               verification_service, **preparation_inputs):
    """Run a bounded fresh receipt/finding attempt only on an exact candidate.

    This call does not mutate historical lifecycle or publish any result.
    Terminal evidence resolves only the local execution responsibility; all
    original review floors and historical unresolved IDs remain unchanged.
    A caught interruption is diagnostic, not crash-safe retention.
    """
    inputs = dict(expected_preparation_request_sha256=expected_preparation_request_sha256,
                  expected_preparation_sha256=expected_preparation_sha256, **preparation_inputs)
    _require(digest_text(expected_lifecycle_request_sha256), "lifecycle_request_anchor")
    request = build_lifecycle_request(**inputs)
    _require(v2.sha256(request) == expected_lifecycle_request_sha256, "lifecycle_request_digest")
    _require(type(verification_service) is VerificationService
             and type(verification_service.registry) is VerifierRegistry, "lifecycle_service_type")
    try:
        prepared = prep.prepare_envelope_dispatch(
            expected_preparation_request_sha256=expected_preparation_request_sha256,
            **preparation_inputs)
        _require(prepared.preparation_sha256 == expected_preparation_sha256
                 and prepared.request_sha256 == expected_preparation_request_sha256,
                 "lifecycle_preparation_digest")
        value = prepared.to_dict()
        _require(all(getattr(prepared, f) is False and value[f] is False for f in AUTHORITY_FLAGS),
                 "lifecycle_preparation_authority")
        admission_inputs = {k: v for k, v in preparation_inputs.items() if k not in (
            "expected_admission_request_sha256", "expected_admission_sha256",
            "expected_successor_envelope_sha256", "expected_successor_result_sha256", "descriptor")}
        result, graph = prep._successor(admission_inputs, value)
        _require((None if result is None else result.to_dict()) == value["successor_result"],
                 "lifecycle_successor_binding")
        # Work on a private graph copy, not the caller's graph. The exact
        # ordered computation bytes (not only a graph fingerprint) are guarded.
        graph = deepcopy(graph) if graph is not None else None
        graph_raw = None if graph is None else ordered.ordered_graph_bytes(graph)
        result_raw = None if result is None else v2._wire(result.to_dict())
        old = next(x for x in admission_inputs["artifacts"] if type(x) is GraphAnalysisResult)
        old_receipt = next((x for x in admission_inputs["artifacts"] if type(x) is VerificationReceipt), None)
        old_finding = next((x for x in admission_inputs["artifacts"] if type(x) is AuditFinding), None)
        rule = deepcopy(admission_inputs.get("rule"))
        rule_raw = None if rule is None else v2._wire(rule.to_dict())
        candidate = None
        if value["candidate_obligation"] is not None:
            _require(result is not None and result.status.value == "completed", "lifecycle_candidate_status")
            # Reselect from the checked typed successor, never deserialize an
            # arbitrary obligation or substitute the historical analysis.
            candidate, reason = prep._select(old, result, deepcopy(admission_inputs["obligation"]),
                                              admission_inputs["selection_mode"], graph)
            _require(reason is None and candidate is not None and
                     candidate.to_dict() == value["candidate_obligation"] and
                     v2.sha256(v2._wire(candidate.to_dict())) == value["candidate_obligation_sha256"],
                     "lifecycle_candidate_binding")
            VerificationContext(result, graph).validate_obligation_binding(candidate)
        candidate_raw = None if candidate is None else v2._wire(candidate.to_dict())
        _require(build_lifecycle_request(**inputs) == request, "lifecycle_input_changed")
    except EnvelopeLifecycleError:
        raise
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, RecursionError, UnicodeError) as exc:
        raise EnvelopeLifecycleError("lifecycle_correspondence_invalid") from exc

    descriptor = preparation_inputs.get("descriptor")
    registry = verification_service.registry
    verifier = None
    calls = 0
    receipt = evaluation = finding = None
    analysis_reconciliation = receipt_reconciliation = finding_reconciliation = None
    terminal = False
    reason = value["block_reason"]
    stage = "preparation"
    status = "blocked" if reason is not None else "analysis_only"
    runtime_verified = False

    def guard():
        _require(build_lifecycle_request(**inputs) == request, "lifecycle_input_changed")
        _require((None if graph is None else ordered.ordered_graph_bytes(graph)) == graph_raw
                 and (None if result is None else v2._wire(result.to_dict())) == result_raw
                 and (None if candidate is None else v2._wire(candidate.to_dict())) == candidate_raw
                 and (None if rule is None else v2._wire(rule.to_dict())) == rule_raw,
                 "lifecycle_working_scope_changed")
        if verifier is not None:
            _require(verification_service.registry is registry
                     and registry.get(descriptor.verifier_id) is verifier
                     and type(verifier.descriptor) is type(descriptor)
                     and verifier.descriptor == descriptor, "lifecycle_runtime_descriptor_changed")

    if result is not None and result.status.value == "completed":
        analysis_reconciliation = reconcile_analysis(old, result).to_dict()
    if candidate is not None:
        stage = "registry"
        verifier = registry.get(descriptor.verifier_id)
        if verifier is None:
            reason, status = "runtime_verifier_missing", "blocked"
        elif type(verifier.descriptor) is not type(descriptor) or verifier.descriptor != descriptor:
            reason, status = "runtime_descriptor_mismatch", "blocked"
        else:
            runtime_verified = True
            try:
                guard()
                stage = "verification"
                calls += 1
                observed = verification_service.verify(candidate, result,
                    verifier_id=descriptor.verifier_id, semantic_graph=graph)
                guard()
                _require(type(observed) is VerificationReceipt, "lifecycle_receipt_type")
                validate_receipt_identity(observed, candidate)
                _require(observed.schema_version == "semantic_verification_receipt/v1"
                         and observed.verifier_id == descriptor.verifier_id
                         and observed.verifier_version == descriptor.version
                         and type(observed.decision) is VerificationDecision
                         and type(observed.evidence_state) is VerificationStatus
                         and len(observed.evidence_ids) == len(set(observed.evidence_ids)),
                         "lifecycle_receipt_binding")
                receipt = observed
                terminal = (receipt.decision in (VerificationDecision.CONFIRMED, VerificationDecision.REFUTED)
                            and receipt.evidence_state is VerificationStatus.VALIDATED
                            and receipt.error is None
                            and set(receipt.evidence_ids) == set(candidate.evidence_ids))
                receipt_reconciliation = reconcile_receipt(old_receipt, receipt).to_dict()
                if not terminal:
                    reason, status = "receipt_nonterminal", "partial"
                elif rule is None:
                    reason, status = None, "locally_reconciled"
                else:
                    stage = "rule"
                    observed_evaluation = RuleEvaluator().evaluate(rule, candidate, receipt)
                    guard()
                    _require(type(observed_evaluation) is RuleEvaluationResult and
                             type(observed_evaluation.disposition) is RuleDisposition and
                             observed_evaluation.receipt_id == receipt.receipt_id and
                             observed_evaluation.obligation_id == candidate.obligation_id and
                             (observed_evaluation.rule_id, observed_evaluation.rule_version) ==
                             (rule.rule_id, rule.version), "lifecycle_rule_binding")
                    evaluation = observed_evaluation
                    if evaluation.disposition is RuleDisposition.TRIGGERED:
                        stage = "finding"
                        created = FindingFactory.create_verified(rule, evaluation, receipt, candidate,
                                                                 result, semantic_graph=graph)
                        guard()
                        _require(type(created) is AuditFinding and created.receipt_id == receipt.receipt_id
                                 and created.obligation_id == candidate.obligation_id
                                 and (created.rule_id, created.rule_version) == (rule.rule_id, rule.version)
                                 and created.evidence_ids == receipt.evidence_ids
                                 and created.lifecycle_status.value == "open",
                                 "lifecycle_finding_binding")
                        finding = created
                    finding_reconciliation = reconcile_finding(
                        old_finding, disposition=evaluation.disposition, successor=finding).to_dict()
                    if evaluation.disposition is RuleDisposition.INELIGIBLE:
                        reason, status = "rule_ineligible", "partial"
                    else:
                        reason, status = None, "locally_reconciled"
            except (Exception, KeyboardInterrupt) as exc:
                # The verifier is trusted in-process code, not sandboxed.
                # Preserve only evidence from a successfully guarded stage.
                reason = "interrupted" if isinstance(exc, KeyboardInterrupt) else "stage_failed"
                status = "interrupted" if reason == "interrupted" else "failed"
                try:
                    guard()
                except Exception:
                    reason, status = "scope_changed", "failed"
                    receipt = evaluation = finding = None
                    receipt_reconciliation = finding_reconciliation = None
                    terminal = False
                    runtime_verified = False
    # Guard the no-execution and successful paths too. On mutation no new
    # evidence may survive, although operational side effects cannot be undone.
    if reason != "scope_changed" and (verifier is None or runtime_verified):
        try:
            guard()
        except Exception:
            reason, status = "scope_changed", "failed"
            receipt = evaluation = finding = None
            receipt_reconciliation = finding_reconciliation = None
            terminal = runtime_verified = False

    rows = []
    for row in value["responsibilities"]:
        kind = row["artifact_type"]
        if kind == "analysis":
            resolved = analysis_reconciliation is not None and reason != "scope_changed"
            local = "archived_successor_reconciled" if resolved else "blocked"
            reconciliation = analysis_reconciliation if resolved else None
        elif kind == "verification_receipt":
            resolved = terminal
            local = "terminal_receipt_reconciled" if resolved else "blocked"
            reconciliation = receipt_reconciliation
        else:
            resolved = (finding_reconciliation is not None and evaluation is not None
                        and evaluation.disposition in (RuleDisposition.TRIGGERED, RuleDisposition.NOT_TRIGGERED))
            local = "finding_reconciled" if resolved else "blocked"
            reconciliation = finding_reconciliation
        rows.append({**row, "local_execution_resolved": resolved,
                     "local_execution_status": local,
                     "local_execution_reason": None if resolved else (reason or "prerequisite_unresolved"),
                     "reconciliation": reconciliation})
    evidence = v2._wire({
        "schema": RECORD_SCHEMA, "policy": POLICY, "invocation_id": uuid4().hex,
        "request_sha256": expected_lifecycle_request_sha256,
        "preparation_sha256": expected_preparation_sha256,
        "preparation_request_sha256": expected_preparation_request_sha256,
        "preparation": value,
        "status": status, "reason": reason, "last_stage": stage,
        "verification_service_invocations": calls,
        "runtime_descriptor_verified": runtime_verified,
        "working_graph_sha256": None if graph_raw is None else v2.sha256(graph_raw),
        "successor_result_sha256": None if result_raw is None else v2.sha256(result_raw),
        "candidate_obligation_sha256": None if candidate_raw is None else v2.sha256(candidate_raw),
        "receipt": None if receipt is None else receipt.to_dict(),
        "receipt_sha256": None if receipt is None else v2.sha256(v2._wire(receipt.to_dict())),
        "rule_evaluation": None if evaluation is None else evaluation.to_dict(),
        "finding": None if finding is None else finding.to_dict(),
        "finding_sha256": None if finding is None else v2.sha256(v2._wire(finding.to_dict())),
        "responsibilities": rows,
        "unresolved_local_execution_ids": [row["artifact_id"] for row in rows if not row["local_execution_resolved"]],
        "unresolved_artifact_ids": value["unresolved_artifact_ids"],
        "historical_lifecycle_mutated": False,
        "downstream_provenance": "bounded_call_evidence_not_authenticated",
        **{flag: False for flag in AUTHORITY_FLAGS},
    })
    return EnvelopeLifecycleRecord(request, evidence)
