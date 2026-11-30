# M7.5.50a — signed assessment trust-policy contract

**Branch:** stage1/section-uuids  
**Implementation base:** 0b8a25a9bd071817133f63ea8d954bd087fa8f99 and subsequent hardening commits  
**Status:** verifier contract and exact candidate-set consumer implemented; exact-source CI passed in run 46402024405 (246 tests across 22 invocations). Candidate-scope equality and independent coverage-manifest verification remain open. No admission or remediation authority is enabled.

## 1. Purpose and boundary

This contract adds an externally pinned authorization layer for AE-32C graph-rule assessments. It addresses three previously unverified labels:

- who the assessor is;
- which authority and exact rule/version/decision the assessor may attest;
- which canonical repository scope that authority may use.

The verifier consumes the existing decision-ledger `TrustConfiguration` as its root of trust. The root configuration must itself have been loaded with an expected SHA-256 supplied by deployment-controlled configuration. The assessment policy is a separate canonical JSON document whose exact digest and version must appear in that root configuration's `policies` map.

This is an authorization receipt, not an admission decision. It does not create findings, satisfy obligations, approve repairs, mutate the source, or prove that a candidate's own declared scope equals or is narrower than the canonical scope.

## 2. Trust chain

The intended chain is:

1. Deployment-controlled configuration supplies the expected digest of the root AE-32C trust configuration.
2. `load_trust_configuration` verifies that digest and validates repository identity, signer public keys, roles, validity windows, revocation, and policy pins.
3. `load_assessment_trust_policy` accepts policy bytes only when policy ID, version, repository ID/name, and SHA-256 match the root configuration.
4. The assessment policy binds each unique assessor ID to one signer key and one authority ID.
5. The root signer record must grant the `graph_rule_assessor` role and be current at verification time.
6. An authority grant binds an exact rule ID, exact rule-contract version, allowed decision vocabulary, and allowed canonical scope IDs.
7. The signed assessment envelope binds the complete assessment payload to the assessor's Ed25519 key using the domain separator `AE32C-GRAPH-RULE-ASSESSMENT-V1\0`.
8. The verifier returns an immutable `VerifiedAssessmentAuthorization` receipt containing the assessment digest, root-pinned policy identity, signer identity, authority, exact rule/version/decision, canonical scope identity/version/digest, and repository ID.

The assessment payload cannot supply its own trusted key, expected digest, grant, scope definition, or authorization boolean.

## 3. Assessment-policy schema

Schema identifier: `ae32c/assessment-trust-policy/v1`.

The canonical JSON document has exact top-level fields:

- `schema_version`
- `policy_id`, `policy_version`
- `issued_at`, `expires_at` (UTC timestamps with whole seconds)
- `repository` (`id`, `full_name`)
- `assessors`
- `grants`
- `scopes`

Unknown or missing fields, duplicate JSON keys, non-canonical serialization, invalid timestamps, wrong repository identity, stale policy bytes, or digest/version mismatch are rejected.

### 3.1 Assessors

Each assessor record has exactly:

- `assessor_id`
- `key_id`
- `authority_id`

Assessor IDs and signer key IDs are unique. A signer key cannot be aliased to multiple assessor IDs within one policy. The referenced key must exist in the root trust configuration and carry the `graph_rule_assessor` role. Key validity and revocation are checked at authorization verification time.

### 3.2 Grants

Each grant has exactly:

- `authority_id`
- `rule_id`
- `rule_version`
- `rule_registry_sha256`
- `decisions`
- `scope_ids`

Rule IDs must resolve uniquely in the built-in `GRAPH_RULE_REGISTRY`; the supplied version must match the resolved `GraphRuleDefinition`, and `rule_registry_sha256` must match the digest of that exact built-in registry. This intentionally rejects caller-selected/custom rule registries until a separately pinned registry contract exists. Decisions are selected from the fixed assessment vocabulary. Scope IDs must resolve to canonical scopes in the same policy. Duplicate grants are rejected.

Grants are exact matches; this version has no wildcard rule grants, implicit role inheritance, parent-scope inheritance, or default authority.

### 3.3 Canonical scopes

Each scope has exactly:

- `scope_id`
- `scope_version`
- `repository_id`
- `include_paths`
- `exclude_paths`

A scope is repository-bound. Paths are normalized repository-relative POSIX path prefixes: absolute paths, backslashes, empty path components, dot segments, parent traversal, duplicate prefixes, and overlapping inclusion prefixes are rejected. Every exclusion must lie within an included prefix. The canonical scope definition is hashed and the resulting digest is returned in the authorization receipt.

This first schema deliberately uses exact scope identity and does not infer parent/child inheritance. It does not yet resolve symlinks, prove source-manifest inventory completeness, bind a scope to a particular source snapshot, or compare the selected scope with a candidate's declared claim scope. Those checks belong to the subsequent admission/provenance integration and must fail closed.

## 4. Signed assessment envelope

The verifier accepts exactly three envelope fields:

- `assessment`: the complete assessment mapping returned by the existing candidate-assessment constructor;
- `signer_key_id`: the key ID bound to the assessor in the pinned policy;
- `signature_ed25519`: canonical Base64 Ed25519 signature.

The assessment's own `assessment_sha256` is recomputed from all other assessment fields. The signature covers the complete assessment mapping, including that digest, prefixed with the domain separator. Changing any field, changing the signer ID, using a different signer key, or supplying a malformed signature is rejected.

A signed assessment must carry the policy version, assessor ID, authority ID, exact rule ID/version and built-in graph-rule registry digest, decision, canonical scope ID, candidate/candidate-set identity, and source/graph snapshot identities.

## 5. Required failure behavior

The verifier raises typed `AssessmentTrustError` failures for:

- missing or unpinned policy;
- stale root trust or assessment policy;
- wrong repository identity;
- unknown or duplicate assessor, key, authority, scope, or grant;
- signer lacking the assessment role;
- revoked, expired, or otherwise ineligible signer;
- rule ID/version outside the exact grant;
- decision outside the exact grant;
- scope outside the exact grant;
- malformed or tampered assessment digest;
- signer substitution or invalid Ed25519 signature;
- malformed, non-canonical, duplicate-key, or traversal-bearing policy input.

No failure defaults to `UNKNOWN` as an authorization result, and no failure yields an admission. The consumer must classify it as non-authorized/held and retain the error provenance.

## 6. Integration obligations not yet satisfied

The `assess_graph_rule_candidate` function remains an unsigned payload constructor and accepts string labels. The new `verify_signed_graph_rule_candidate_assessment` consumer reconstructs the assessment from the exact candidate set, rejects any difference, and then verifies the signed authorization envelope against the root-pinned policy. Downstream admission must consume this verified receipt rather than the unsigned constructor result. This consumer still does not bind the policy scope to the candidate's independently verified claim scope.

An exact-candidate consumer now reconstructs the assessment from the supplied candidate set, rejects any payload that differs from that reconstruction, then verifies the pinned policy and signature. This consumer is `verify_signed_graph_rule_candidate_assessment`. Before M7.5.50b may enable any positive admission path, a consumer must:

1. obtain root trust configuration and policy bytes only from deployment-controlled, externally pinned sources;
2. require the signed envelope, not bare assessor/authority/scope strings;
3. verify the assessment against the current root and policy;
4. independently verify candidate, graph, source, projection and coverage provenance;
5. bind the exact canonical scope to the verified claim/manifest and prove no widening;
6. reject stale policy, signer, scope, source, graph, coverage, or candidate identities;
7. ensure the verifier and gate are outside the mutable proposal/LLM output surface;
8. preserve side-effect freedom and ensure no LLM output can set authorization or admission state.

The existing assessment constructor remains a payload constructor only until this integration exists.

## 7. Validation plan

The focused suites cover positive signature verification; external policy pin mismatch; exact decision/rule/registry/scope grants; signer substitution; signature and payload tampering; revoked/expired signers; wrong signer role; malformed scope paths; exact candidate-set reconstruction; assessment rebinding rejection; and reloading the raw policy bytes against the root pin rather than trusting a caller-mutated dataclass.

The M7.5 epistemic workflow includes the candidate-bound consumer tests, this focused suite and the existing root trust-configuration regression suite. Exact-source validation passed against commit ece16a09a450a6bded3a932152cd565b6efe8ac0. See [M7.5.50a Validation Record 46402024405](AE-32C-M7.5.50a-Validation-Record-46402024405.md).

## 8. Explicit non-claims

This contract does not establish that an actual assessor key has been provisioned in deployment, that any live human is authorized, that a source snapshot is complete, that a candidate is semantically correct, that the selected scope is no broader than the claim scope, or that a decision frame is admissible. It does not authorize optimization, repair, approval, patch generation, or repository writes.
