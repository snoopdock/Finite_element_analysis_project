"""OI-10 R4b: non-executing route and policy assessment.

A feasibility record is not an approval, reservation, scheduler or capability.
The configured budget view is a caller premise, not a durable account.
"""
from dataclasses import dataclass, field
import json

from audit_engine.semantic_audit.evolution import envelope_preparation as prep
from audit_engine.semantic_audit.evolution.envelope_link import digest_text
from audit_engine.semantic_audit.graph.analysis import intent_capture as v2, ordered_capture as ordered
from audit_engine.semantic_audit.graph.analysis.models import VerificationStatus
from audit_engine.semantic_audit.orchestration.models import (
    AuditBudget, ExecutionMode, VerificationObjective, VerifierOrchestrationProfile,
    VerificationMethod, OperationalPriority,
)
from audit_engine.semantic_audit.orchestration.policy import OrchestrationPolicy, SelectionStrategy, evidence_rank
from audit_engine.semantic_audit.orchestration.profiles import VerifierProfileCatalog
from audit_engine.semantic_audit.verification.registry import VerifierRegistry

FLAGS = prep.AUTHORITY_FLAGS
SCHEMA = "semantic_envelope_route_assessment/v1"
REQUEST = "semantic_envelope_route_request/v1"
POLICY = "bounded_envelope_route_shadow/v1"


class EnvelopeRouteError(ordered.OrderedBindingError):
    """Refused assessment; not an empty or successful work population."""


def require(ok, reason):
    if not ok:
        raise EnvelopeRouteError(reason)


@dataclass(frozen=True)
class EnvelopeRouteAssessment:
    request_bytes: bytes
    assessment_bytes: bytes
    execution_authorized: bool = field(default=False, init=False)
    publication_authorized: bool = field(default=False, init=False)
    planning_authorized: bool = field(default=False, init=False)
    reuse_authorized: bool = field(default=False, init=False)
    producer_authenticated: bool = field(default=False, init=False)
    incremental_coverage_established: bool = field(default=False, init=False)
    currentness_established: bool = field(default=False, init=False)

    @property
    def request_sha256(self):
        return v2.sha256(self.request_bytes)

    @property
    def assessment_sha256(self):
        return v2.sha256(self.assessment_bytes)

    def to_dict(self):
        return json.loads(self.assessment_bytes)


def _text(x):
    return type(x) is str and bool(x) and x == x.strip()


def _policy_value(policy):
    require(type(policy) is OrchestrationPolicy and _text(policy.version)
            and type(policy.selection_strategy) is SelectionStrategy
            and type(policy.allowed_methods) is tuple and bool(policy.allowed_methods)
            and all(type(x) is VerificationMethod for x in policy.allowed_methods)
            and len(set(policy.allowed_methods)) == len(policy.allowed_methods)
            and type(policy.max_route_length) is int and policy.max_route_length >= 1
            and all(type(x) is bool for x in (policy.require_side_effect_free,
                 policy.fallback_on_inconclusive, policy.fallback_on_error)), "route_policy_shape")
    return dict(version=policy.version, selection_strategy=policy.selection_strategy.value,
                require_side_effect_free=policy.require_side_effect_free,
                allowed_methods=[x.value for x in policy.allowed_methods],
                fallback_on_inconclusive=policy.fallback_on_inconclusive,
                fallback_on_error=policy.fallback_on_error, max_route_length=policy.max_route_length)


def _inspect(*, route, enabled, account_id, revision, budget, remaining_cost, remaining_runs,
             policy, objective, registry, profiles, expected_preparation_request_sha256,
             expected_preparation_sha256, **inputs):
    require(type(route) is str and route in ("LEGACY_ONLY", "ENVELOPE_REVIEW", "ENVELOPE_GUARDED"), "route_mode")
    require(type(enabled) is bool, "route_configuration")
    if route == "LEGACY_ONLY":
        require(not inputs and all(x is None for x in (account_id, revision, budget, remaining_cost,
                remaining_runs, policy, objective, registry, profiles,
                expected_preparation_request_sha256, expected_preparation_sha256)), "route_legacy_mixed")
        return {"schema":REQUEST,"policy":POLICY,"route":route,"enabled":enabled,
                **{f:False for f in FLAGS}}, None, None
    require(type(budget) is AuditBudget and _text(account_id) and type(revision) is int and revision >= 0
            and type(budget.total_cost_units) is int and budget.total_cost_units > 0
            and type(budget.max_verifier_runs) is int and budget.max_verifier_runs > 0
            and type(remaining_cost) is int and 0 <= remaining_cost <= budget.total_cost_units
            and type(remaining_runs) is int and 0 <= remaining_runs <= budget.max_verifier_runs
            and type(budget.allowed_execution_modes) is tuple and bool(budget.allowed_execution_modes)
            and all(type(x) is ExecutionMode for x in budget.allowed_execution_modes)
            and len(set(budget.allowed_execution_modes)) == len(budget.allowed_execution_modes), "route_budget_shape")
    policy_value = _policy_value(policy)
    require(type(registry) is VerifierRegistry and type(profiles) is VerifierProfileCatalog, "route_registry_shape")
    require(digest_text(expected_preparation_request_sha256) and digest_text(expected_preparation_sha256), "route_preparation_anchor")
    require(type(inputs.get("backend")) is str and inputs["backend"] in ("reference", "networkx")
            and json.loads(v2.seal_intent(inputs["query"]))["effective"]["operation"] == "path", "route_unsupported_scope")
    request = prep.build_preparation_request(**inputs)
    require(v2.sha256(request) == expected_preparation_request_sha256, "route_preparation_request")
    old = inputs.get("obligation")
    descriptor = inputs.get("descriptor")
    verifier = profile = None
    if old is None:
        require(objective is None, "route_unexpected_objective")
    else:
        require(type(objective) is VerificationObjective and objective.obligation_id == old.obligation_id
                and type(objective.minimum_evidence_state) is VerificationStatus
                and type(objective.priority) is OperationalPriority
                and type(objective.allowed_verifier_ids) is tuple and type(objective.excluded_verifier_ids) is tuple
                and all(_text(x) for x in (*objective.allowed_verifier_ids, *objective.excluded_verifier_ids)),
                "route_objective_binding")
        expected = VerificationObjective.create(obligation_id=old.obligation_id,
            minimum_evidence_state=objective.minimum_evidence_state, priority=objective.priority,
            allowed_verifier_ids=objective.allowed_verifier_ids, excluded_verifier_ids=objective.excluded_verifier_ids)
        require(objective == expected, "route_objective_identity")
        verifier = registry.get(descriptor.verifier_id)
        profile = profiles.get(descriptor.verifier_id)
        if profile is not None:
            require(type(profile) is VerifierOrchestrationProfile and type(profile.cost_units) is int
                    and profile.cost_units > 0 and type(profile.method) is VerificationMethod
                    and type(profile.execution_mode) is ExecutionMode
                    and type(profile.maximum_evidence_state) is VerificationStatus
                    and type(profile.deterministic) is bool and type(profile.side_effect_free) is bool,
                    "route_profile_shape")
    actual = None if verifier is None else prep._descriptor(verifier.descriptor, old)
    value = {"schema":REQUEST,"policy":POLICY,"route":route,"enabled":enabled,
             "preparation_request_sha256":expected_preparation_request_sha256,
             "preparation_sha256":expected_preparation_sha256,
             "preparation_request":json.loads(request),
             "budget_view":{"account_id":account_id,"revision":revision,"budget":budget.to_dict(),
                            "remaining_cost":remaining_cost,"remaining_runs":remaining_runs},
             "orchestration_policy":policy_value,
             "historical_objective":None if objective is None else objective.to_dict(),
             "runtime_descriptor":actual,"profile":None if profile is None else profile.to_dict(),
             **{f:False for f in FLAGS}}
    return value, verifier, profile


def build_route_request(**kwargs):
    """Bind the inspected route/policy snapshot; not independent approval."""
    try:
        return v2._wire(_inspect(**kwargs)[0])
    except EnvelopeRouteError:
        raise
    except (ValueError, TypeError, AttributeError, KeyError, RecursionError, UnicodeError) as exc:
        raise EnvelopeRouteError("route_request_invalid") from exc


def _reason(value, prepared, descriptor, verifier, profile, objective, budget, policy,
            remaining_cost, remaining_runs):
    if prepared["block_reason"] is not None:
        return prepared["block_reason"]
    if not value["enabled"]:
        return "route_disabled"
    if prepared["candidate_obligation"] is None:
        return None
    # Deliberately narrower than generic orchestration policy.
    if descriptor.verifier_id != "observation-contract" or descriptor.version != "1.0.0":
        return "route_verifier_unsupported"
    if verifier is None:
        return "runtime_verifier_missing"
    if verifier.descriptor != descriptor:
        return "runtime_descriptor_mismatch"
    if profile is None:
        return "runtime_profile_missing"
    if (profile.verifier_id, profile.verifier_version) != (descriptor.verifier_id, descriptor.version):
        return "runtime_profile_version"
    if (objective.allowed_verifier_ids and descriptor.verifier_id not in objective.allowed_verifier_ids
            or descriptor.verifier_id in objective.excluded_verifier_ids):
        return "objective_verifier_excluded"
    if policy.fallback_on_error or policy.fallback_on_inconclusive or policy.max_route_length != 1:
        return "route_fallback_policy"
    if profile.method not in policy.allowed_methods:
        return "route_method"
    if profile.execution_mode not in budget.allowed_execution_modes or profile.execution_mode is not ExecutionMode.IN_PROCESS_READ_ONLY:
        return "route_execution_mode"
    if not policy.require_side_effect_free or not profile.side_effect_free:
        return "route_side_effect_policy"
    if not profile.deterministic:
        return "route_determinism_policy"
    if evidence_rank(profile.maximum_evidence_state) < evidence_rank(objective.minimum_evidence_state):
        return "route_evidence_ceiling"
    if remaining_runs < 1:
        return "route_run_budget"
    if remaining_cost < profile.cost_units:
        return "route_cost_budget"
    return None


def assess_envelope_route(*, expected_route_request_sha256, route, enabled,
        account_id=None, revision=None, budget=None, remaining_cost=None, remaining_runs=None,
        policy=None, objective=None, registry=None, profiles=None,
        expected_preparation_request_sha256=None, expected_preparation_sha256=None, **inputs):
    """Read-only shadow assessment. No reservation, approval or invocation."""
    args = dict(route=route,enabled=enabled,account_id=account_id,revision=revision,budget=budget,
                remaining_cost=remaining_cost,remaining_runs=remaining_runs,policy=policy,objective=objective,
                registry=registry,profiles=profiles,expected_preparation_request_sha256=expected_preparation_request_sha256,
                expected_preparation_sha256=expected_preparation_sha256,**inputs)
    require(digest_text(expected_route_request_sha256), "route_request_anchor")
    request = build_route_request(**args)
    require(v2.sha256(request) == expected_route_request_sha256, "route_request_digest")
    try:
        value, verifier, profile = _inspect(**args)
        require(v2._wire(value) == request, "route_input_changed")
        if route == "LEGACY_ONLY":
            prepared = None
            reason, disposition, cost, runs = None, "legacy_only_not_dispatched", 0, 0
        else:
            record = prep.prepare_envelope_dispatch(expected_preparation_request_sha256=expected_preparation_request_sha256,
                                                    **inputs)
            require(record.preparation_sha256 == expected_preparation_sha256
                    and record.request_sha256 == expected_preparation_request_sha256, "route_preparation_digest")
            prepared = record.to_dict()
            require(all(getattr(record,f) is False and prepared[f] is False for f in FLAGS), "route_authority")
            reason = _reason(value,prepared,inputs.get("descriptor"),verifier,profile,objective,budget,policy,
                             remaining_cost,remaining_runs)
            eligible = reason is None and prepared["candidate_obligation"] is not None
            cost,runs = (profile.cost_units,1) if eligible else (0,0)
            disposition = ("blocked" if reason is not None else "analysis_only" if not eligible
                           else "policy_feasible_review" if route=="ENVELOPE_REVIEW" else "policy_feasible_guarded")
        final, last_verifier, last_profile = _inspect(**args)
        require(v2._wire(final) == request and last_verifier is verifier and last_profile is profile,
                "route_input_changed")
        payload = {"schema":SCHEMA,"policy":POLICY,"request_sha256":expected_route_request_sha256,
                   "route":route,"disposition":disposition,"reason":reason,
                   "preparation":prepared,"budget_view":value.get("budget_view"),
                   "hypothetical_cost":cost,"hypothetical_runs":runs,
                   "reserved_cost":0,"reserved_runs":0,"approval_retained":False,
                   "budget_account_verified":False,"legacy_fallback_permitted":False,
                   "unresolved_artifact_ids":None if prepared is None else prepared["unresolved_artifact_ids"],
                   **{f:False for f in FLAGS}}
        return EnvelopeRouteAssessment(request,v2._wire(payload))
    except EnvelopeRouteError:
        raise
    except (ValueError,TypeError,AttributeError,KeyError,IndexError,RecursionError,UnicodeError) as exc:
        raise EnvelopeRouteError("route_correspondence_invalid") from exc
