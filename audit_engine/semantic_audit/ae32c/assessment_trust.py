"""Externally pinned authorization for signed AE-32C graph-rule assessments.

This module verifies assessor identity, exact rule/decision grants and canonical
repository scopes. It does not decide admission, prove candidate-scope equality,
or authorize repository mutation.
"""
from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import re
from types import MappingProxyType
from typing import Any, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from audit_engine.decision_ledger.trust_config import TrustConfiguration, canonical_trust_json
from audit_engine.semantic_audit.ae32c.projection_input import canonical_digest
from audit_engine.semantic_audit.ae32c.graph_rule_engine import (
    GraphRuleEvaluationError, get_graph_rule_definition, graph_rule_registry_digest,
)

ASSESSMENT_TRUST_SCHEMA = "ae32c/assessment-trust-policy/v1"
ASSESSMENT_SIGNATURE_DOMAIN = b"AE32C-GRAPH-RULE-ASSESSMENT-V1\0"
ASSESSMENT_ROLE = "graph_rule_assessor"
_ALLOWED_DECISIONS = frozenset({
    "CONFIRMED_WITHIN_DECLARED_SCOPE", "DISPUTED", "UNKNOWN",
    "REJECTED", "NEEDS_REVIEW",
})
_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")
_HEX = re.compile(r"^[0-9a-f]{64}$")
_MAX_POLICY_BYTES = 128_000


class AssessmentTrustError(ValueError):
    """Assessment trust material or signed authorization is invalid."""


def _text(value: Any, code: str, limit: int = 256) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= limit or value.strip() != value:
        raise AssessmentTrustError(code)
    return value


def _timestamp(value: Any, code: str) -> int:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise AssessmentTrustError(code)
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise AssessmentTrustError(code) from exc
    if parsed.tzinfo != timezone.utc or parsed.microsecond or parsed.strftime("%Y-%m-%dT%H:%M:%SZ") != value:
        raise AssessmentTrustError(code)
    return int(parsed.timestamp())


def _exact_object(value: Any, fields: set[str], code: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != fields:
        raise AssessmentTrustError(code)
    return value


def _path(value: Any, code: str) -> str:
    path = _text(value, code, 512)
    if (path.startswith("/") or "\\" in path or
            any(part in {"", ".", ".."} for part in path.split("/"))):
        raise AssessmentTrustError(code)
    return path


def _within(path: str, root: str) -> bool:
    return path == root or path.startswith(root + "/")


@dataclass(frozen=True)
class CanonicalAssessmentScope:
    scope_id: str
    scope_version: str
    repository_id: int
    include_paths: tuple[str, ...]
    exclude_paths: tuple[str, ...]
    definition_sha256: str

    def contains_path(self, value: Any) -> bool:
        try:
            path = _path(value, "assessment_scope_candidate_path_invalid")
        except AssessmentTrustError:
            return False
        return (
            any(_within(path, root) for root in self.include_paths)
            and not any(_within(path, root) for root in self.exclude_paths)
        )


@dataclass(frozen=True)
class AssessmentGrant:
    authority_id: str
    rule_id: str
    rule_version: str
    rule_registry_sha256: str
    decisions: tuple[str, ...]
    scope_ids: tuple[str, ...]


@dataclass(frozen=True)
class AssessmentTrustPolicy:
    policy_id: str
    policy_version: str
    digest: str
    repository_id: int
    repository_full_name: str
    issued_at: int
    expires_at: int
    assessors: Mapping[str, Mapping[str, str]]
    grants: Mapping[tuple[str, str, str, str], AssessmentGrant]
    scopes: Mapping[str, CanonicalAssessmentScope]
    raw: bytes

    def __post_init__(self) -> None:
        object.__setattr__(self, "assessors", MappingProxyType(dict(self.assessors)))
        object.__setattr__(self, "grants", MappingProxyType(dict(self.grants)))
        object.__setattr__(self, "scopes", MappingProxyType(dict(self.scopes)))


_VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY = object()


@dataclass(frozen=True)
class VerifiedAssessmentAuthorization:
    assessment_sha256: str
    claim_id: str
    policy_id: str
    policy_version: str
    policy_sha256: str
    assessor_id: str
    signer_key_id: str
    authority_id: str
    rule_id: str
    rule_version: str
    rule_registry_sha256: str
    decision: str
    scope_id: str
    scope_version: str
    scope_definition_sha256: str
    scope_include_paths: tuple[str, ...]
    scope_exclude_paths: tuple[str, ...]
    repository_id: int
    verified_at: int
    policy_expires_at: int
    trust_configuration_expires_at: int
    _verification_capability: object = field(repr=False, compare=False, init=False, default=None)


def verify_assessment_authorization_capability(
    authorization: VerifiedAssessmentAuthorization,
    *,
    now_epoch: int | None,
) -> bool:
    """Check verifier issuance and current policy/root-trust validity."""
    if (
        not isinstance(authorization, VerifiedAssessmentAuthorization)
        or authorization._verification_capability
        is not _VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY
        or type(now_epoch) is not int
        or type(authorization.verified_at) is not int
        or type(authorization.policy_expires_at) is not int
        or type(authorization.trust_configuration_expires_at) is not int
    ):
        return False
    return (
        authorization.verified_at <= now_epoch
        < min(
            authorization.policy_expires_at,
            authorization.trust_configuration_expires_at,
        )
    )


def load_assessment_trust_policy(
    raw: bytes, *, trust_config: TrustConfiguration, now_epoch: int,
) -> AssessmentTrustPolicy:
    """Load policy bytes only when their identity is pinned by TrustConfiguration."""
    if not isinstance(trust_config, TrustConfiguration):
        raise AssessmentTrustError("externally_pinned_trust_configuration_required")
    if type(now_epoch) is not int or not trust_config.issued_at <= now_epoch < trust_config.expires_at:
        raise AssessmentTrustError("root_trust_configuration_not_current")
    if not isinstance(raw, bytes) or not raw or len(raw) > _MAX_POLICY_BYTES:
        raise AssessmentTrustError("assessment_policy_bytes_invalid_or_too_large")
    try:
        import json
        value = json.loads(
            raw.decode("utf-8", errors="strict"),
            object_pairs_hook=lambda pairs: _unique_pairs(pairs),
            parse_constant=lambda _x: (_ for _ in ()).throw(
                AssessmentTrustError("assessment_policy_nonfinite_number")),
        )
    except AssessmentTrustError:
        raise
    except (UnicodeDecodeError, ValueError) as exc:
        raise AssessmentTrustError("assessment_policy_json_invalid") from exc
    if not isinstance(value, dict) or canonical_trust_json(value) != raw:
        raise AssessmentTrustError("assessment_policy_json_not_canonical")
    _exact_object(value, {
        "schema_version", "policy_id", "policy_version", "issued_at", "expires_at",
        "repository", "assessors", "grants", "scopes",
    }, "assessment_policy_fields_invalid")
    if value["schema_version"] != ASSESSMENT_TRUST_SCHEMA:
        raise AssessmentTrustError("assessment_policy_schema_unsupported")

    policy_id = _text(value["policy_id"], "assessment_policy_id_invalid", 128)
    policy_version = _text(value["policy_version"], "assessment_policy_version_invalid", 64)
    pin = trust_config.policies.get(policy_id)
    digest = hashlib.sha256(raw).hexdigest()
    if pin is None or pin["version"] != policy_version or pin["sha256"] != digest:
        raise AssessmentTrustError("assessment_policy_not_in_external_trust_configuration")
    issued = _timestamp(value["issued_at"], "assessment_policy_issued_at_invalid")
    expires = _timestamp(value["expires_at"], "assessment_policy_expires_at_invalid")
    if expires <= issued or not issued <= now_epoch < expires:
        raise AssessmentTrustError("assessment_policy_not_current")

    repository = _exact_object(value["repository"], {"id", "full_name"},
                               "assessment_policy_repository_invalid")
    if (type(repository["id"]) is not int or repository["id"] != trust_config.repository_id
            or repository["full_name"] != trust_config.repository_full_name):
        raise AssessmentTrustError("assessment_policy_repository_mismatch")

    assessors: dict[str, Mapping[str, str]] = {}
    assessor_key_ids: set[str] = set()
    if not isinstance(value["assessors"], list) or not value["assessors"]:
        raise AssessmentTrustError("assessment_policy_assessors_required")
    for item in value["assessors"]:
        item = _exact_object(item, {"assessor_id", "key_id", "authority_id"},
                             "assessment_policy_assessor_fields_invalid")
        assessor_id = _text(item["assessor_id"], "assessment_policy_assessor_id_invalid", 128)
        key_id = _text(item["key_id"], "assessment_policy_key_id_invalid", 128)
        authority_id = _text(item["authority_id"], "assessment_policy_authority_id_invalid", 128)
        if _ID.fullmatch(assessor_id) is None or assessor_id in assessors:
            raise AssessmentTrustError("assessment_policy_assessor_duplicate_or_invalid")
        if key_id in assessor_key_ids:
            raise AssessmentTrustError("assessment_policy_signer_bound_to_multiple_assessors")
        assessor_key_ids.add(key_id)
        if _ID.fullmatch(authority_id) is None or key_id not in trust_config.signers:
            raise AssessmentTrustError("assessment_policy_assessor_key_or_authority_unknown")
        if ASSESSMENT_ROLE not in trust_config.signers[key_id].roles:
            raise AssessmentTrustError("assessment_policy_signer_lacks_assessment_role")
        assessors[assessor_id] = MappingProxyType({
            "key_id": key_id, "authority_id": authority_id,
        })

    scopes: dict[str, CanonicalAssessmentScope] = {}
    if not isinstance(value["scopes"], list) or not value["scopes"]:
        raise AssessmentTrustError("assessment_policy_scopes_required")
    for item in value["scopes"]:
        item = _exact_object(item, {
            "scope_id", "scope_version", "repository_id", "include_paths", "exclude_paths",
        }, "assessment_policy_scope_fields_invalid")
        scope_id = _text(item["scope_id"], "assessment_scope_id_invalid", 128)
        version = _text(item["scope_version"], "assessment_scope_version_invalid", 64)
        if _ID.fullmatch(scope_id) is None or scope_id in scopes:
            raise AssessmentTrustError("assessment_scope_duplicate_or_invalid")
        if type(item["repository_id"]) is not int or item["repository_id"] != trust_config.repository_id:
            raise AssessmentTrustError("assessment_scope_repository_mismatch")
        includes, excludes = item["include_paths"], item["exclude_paths"]
        if not isinstance(includes, list) or not includes or not isinstance(excludes, list):
            raise AssessmentTrustError("assessment_scope_paths_invalid")
        include_paths = tuple(sorted({_path(x, "assessment_scope_include_path_invalid") for x in includes}))
        exclude_paths = tuple(sorted({_path(x, "assessment_scope_exclude_path_invalid") for x in excludes}))
        if len(include_paths) != len(includes) or len(exclude_paths) != len(excludes):
            raise AssessmentTrustError("assessment_scope_path_duplicate")
        for i, root in enumerate(include_paths):
            if any(_within(other, root) or _within(root, other)
                   for other in include_paths[i + 1:]):
                raise AssessmentTrustError("assessment_scope_include_paths_overlap")
        if any(not any(_within(path, root) for root in include_paths) for path in exclude_paths):
            raise AssessmentTrustError("assessment_scope_exclusion_outside_inclusion")
        scope_payload = {
            "scope_id": scope_id, "scope_version": version,
            "repository_id": trust_config.repository_id,
            "include_paths": list(include_paths), "exclude_paths": list(exclude_paths),
        }
        scopes[scope_id] = CanonicalAssessmentScope(
            scope_id, version, trust_config.repository_id, include_paths, exclude_paths,
            hashlib.sha256(canonical_trust_json(scope_payload)).hexdigest(),
        )

    grants: dict[tuple[str, str, str, str], AssessmentGrant] = {}
    if not isinstance(value["grants"], list) or not value["grants"]:
        raise AssessmentTrustError("assessment_policy_grants_required")
    for item in value["grants"]:
        item = _exact_object(item, {
            "authority_id", "rule_id", "rule_version", "rule_registry_sha256", "decisions", "scope_ids",
        }, "assessment_policy_grant_fields_invalid")
        authority = _text(item["authority_id"], "assessment_grant_authority_invalid", 128)
        if _ID.fullmatch(authority) is None:
            raise AssessmentTrustError("assessment_grant_authority_invalid")
        rule_id = _text(item["rule_id"], "assessment_grant_rule_id_invalid", 128)
        rule_version = _text(item["rule_version"], "assessment_grant_rule_version_invalid", 64)
        try:
            rule = get_graph_rule_definition(rule_id)
        except GraphRuleEvaluationError as exc:
            raise AssessmentTrustError("assessment_grant_rule_unknown") from exc
        if rule.rule_version != rule_version:
            raise AssessmentTrustError("assessment_grant_rule_version_mismatch")
        rule_registry_sha256 = item["rule_registry_sha256"]
        if (not isinstance(rule_registry_sha256, str) or _HEX.fullmatch(rule_registry_sha256) is None
                or rule_registry_sha256 != graph_rule_registry_digest()):
            raise AssessmentTrustError("assessment_grant_rule_registry_digest_mismatch")
        decisions, scope_ids = item["decisions"], item["scope_ids"]
        if (not isinstance(decisions, list) or not decisions
                or any(not isinstance(x, str) or x not in _ALLOWED_DECISIONS for x in decisions)
                or len(set(decisions)) != len(decisions)):
            raise AssessmentTrustError("assessment_grant_decisions_invalid")
        if (not isinstance(scope_ids, list) or not scope_ids
                or any(not isinstance(x, str) or x not in scopes for x in scope_ids)
                or len(set(scope_ids)) != len(scope_ids)):
            raise AssessmentTrustError("assessment_grant_scopes_invalid")
        key = (authority, rule_id, rule_version, rule_registry_sha256)
        if key in grants:
            raise AssessmentTrustError("assessment_grant_duplicate")
        grants[key] = AssessmentGrant(
            authority, rule_id, rule_version, rule_registry_sha256, tuple(sorted(decisions)), tuple(sorted(scope_ids)),
        )

    if any(item["authority_id"] not in {g.authority_id for g in grants.values()}
           for item in assessors.values()):
        raise AssessmentTrustError("assessment_policy_assessor_has_no_grant")
    assessor_authorities = {item["authority_id"] for item in assessors.values()}
    if any(grant.authority_id not in assessor_authorities for grant in grants.values()):
        raise AssessmentTrustError("assessment_policy_grant_has_no_assessor")
    return AssessmentTrustPolicy(
        policy_id, policy_version, digest, trust_config.repository_id,
        trust_config.repository_full_name, issued, expires, assessors, grants, scopes, raw,
    )


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise AssessmentTrustError("assessment_policy_duplicate_json_key")
        result[key] = value
    return result


def verify_signed_assessment_authorization(
    envelope: Mapping[str, Any], *, policy: AssessmentTrustPolicy,
    trust_config: TrustConfiguration, now_epoch: int,
) -> VerifiedAssessmentAuthorization:
    """Verify signature, current signer authority, exact rule grant and canonical scope.

    This receipt is authorization evidence only. A later admission evaluator must
    still prove that the selected scope equals or is narrower than the candidate's
    independently verified claim scope and that coverage is complete.
    """
    if not isinstance(policy, AssessmentTrustPolicy) or not isinstance(trust_config, TrustConfiguration):
        raise AssessmentTrustError("verified_policy_and_root_trust_required")
    # Re-parse retained bytes against the root pin; ignore caller-constructed fields.
    policy = load_assessment_trust_policy(policy.raw, trust_config=trust_config, now_epoch=now_epoch)
    if (type(now_epoch) is not int or not trust_config.issued_at <= now_epoch < trust_config.expires_at
            or not policy.issued_at <= now_epoch < policy.expires_at):
        raise AssessmentTrustError("assessment_authorization_policy_not_current")
    if not isinstance(envelope, Mapping) or set(envelope) != {
        "assessment", "signer_key_id", "signature_ed25519",
    }:
        raise AssessmentTrustError("assessment_signature_envelope_invalid")
    assessment = envelope["assessment"]
    if not isinstance(assessment, Mapping):
        raise AssessmentTrustError("assessment_payload_invalid")
    required = {
        "schema", "decision", "candidate_id", "candidate_set_sha256", "claim_id",
        "proposition_id", "subject_id", "rule_id", "rule_version",
        "rule_registry_sha256", "assessor_id", "authority_id", "policy_id",
        "policy_version", "policy_sha256", "scope_id", "scope_definition_sha256",
        "source_snapshot_id", "graph_snapshot_v2_id",
        "assessment_sha256",
    }
    if not required.issubset(assessment):
        raise AssessmentTrustError("assessment_payload_fields_missing")
    payload = {key: value for key, value in assessment.items() if key != "assessment_sha256"}
    calculated = canonical_digest(payload)
    if assessment.get("schema") != "ae32c/graph-rule-candidate-assessment/v1" or assessment.get("assessment_sha256") != calculated:
        raise AssessmentTrustError("assessment_payload_digest_mismatch")
    for field in ("candidate_id", "candidate_set_sha256", "claim_id", "proposition_id",
                  "subject_id", "rule_id", "rule_version", "rule_registry_sha256",
                  "assessor_id", "authority_id", "policy_id", "policy_version",
                  "policy_sha256", "scope_id", "scope_definition_sha256",
                  "source_snapshot_id", "graph_snapshot_v2_id"):
        if not isinstance(assessment.get(field), str) or not assessment[field].strip():
            raise AssessmentTrustError("assessment_payload_identity_invalid")
    if assessment["policy_id"] != policy.policy_id:
        raise AssessmentTrustError("assessment_policy_id_mismatch")
    if assessment["policy_version"] != policy.policy_version:
        raise AssessmentTrustError("assessment_policy_version_mismatch")
    if assessment["policy_sha256"] != policy.digest:
        raise AssessmentTrustError("assessment_policy_digest_mismatch")
    assessor = policy.assessors.get(assessment["assessor_id"])
    if assessor is None or assessor["authority_id"] != assessment["authority_id"]:
        raise AssessmentTrustError("assessment_assessor_or_authority_not_authorized")
    key_id = _text(envelope["signer_key_id"], "assessment_signer_key_id_invalid", 128)
    if key_id != assessor["key_id"]:
        raise AssessmentTrustError("assessment_signer_does_not_match_assessor")
    key = trust_config.signers.get(key_id)
    if key is None or not key.is_valid_for(ASSESSMENT_ROLE, now_epoch):
        raise AssessmentTrustError("assessment_signer_not_currently_authorized")
    grant = policy.grants.get((
        assessment["authority_id"], assessment["rule_id"], assessment["rule_version"], assessment["rule_registry_sha256"],
    ))
    if grant is None:
        raise AssessmentTrustError("assessment_rule_authority_grant_missing")
    if assessment["decision"] not in grant.decisions:
        raise AssessmentTrustError("assessment_decision_not_authorized")
    scope = policy.scopes.get(assessment["scope_id"])
    if scope is None or scope.scope_id not in grant.scope_ids:
        raise AssessmentTrustError("assessment_scope_not_authorized")
    if assessment["scope_definition_sha256"] != scope.definition_sha256:
        raise AssessmentTrustError("assessment_scope_definition_digest_mismatch")
    signature_text = _text(envelope["signature_ed25519"], "assessment_signature_invalid", 128)
    try:
        signature = base64.b64decode(signature_text, validate=True)
        if base64.b64encode(signature).decode("ascii") != signature_text or len(signature) != 64:
            raise ValueError("noncanonical signature")
        public_key = Ed25519PublicKey.from_public_bytes(key.public_key)
        public_key.verify(
            signature,
            ASSESSMENT_SIGNATURE_DOMAIN + canonical_trust_json(dict(assessment)),
        )
    except (ValueError, InvalidSignature) as exc:
        raise AssessmentTrustError("assessment_signature_verification_failed") from exc
    authorization = VerifiedAssessmentAuthorization(
        assessment["assessment_sha256"], assessment["claim_id"],
        policy.policy_id, policy.policy_version,
        policy.digest, assessment["assessor_id"], key_id, assessment["authority_id"],
        assessment["rule_id"], assessment["rule_version"], assessment["rule_registry_sha256"],
        assessment["decision"],
        scope.scope_id, scope.scope_version, scope.definition_sha256,
        scope.include_paths, scope.exclude_paths, policy.repository_id,
        now_epoch, policy.expires_at, trust_config.expires_at,
    )
    object.__setattr__(
        authorization, "_verification_capability",
        _VERIFIED_ASSESSMENT_AUTHORIZATION_CAPABILITY,
    )
    return authorization
