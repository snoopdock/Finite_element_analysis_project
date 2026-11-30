# M7.5.50a — signed assessment trust-policy contract

**Branch:** stage1/section-uuids  
**Implementation base:** 0b8a25a9bd071817133f63ea8d954bd087fa8f99 and subsequent hardening commits  
**Status:** root-pinned signed-assessment verifier, exact candidate-set consumer, claim/scope/coverage binding and persisted-store gate implemented; the trust-policy and admission suites passed exact-source CI in run 46405813371 (262 tests across 23 invocations). A positive end-to-end CONFIRMED path with complete source coverage and persisted evidence remains unproven. No admission or remediation authority is enabled.

## 1. Purpose and boundary

This contract adds an externally pinned authorization layer for AE-32C graph-rule assessments. It addresses three previously unverified labels:

- who the assessor is;
- which authority and exact rule/version/decision the assessor may attest;
- which canonical repository scope that authority may use.

The verifier consumes the existing decision-ledger `TrustConfiguration` as its root of trust. The root configuration must itself have been loaded with an expected SHA-256 supplied by deployment-controlled configuration. The assessment policy is a separate canonical JSON document whose exact digest and version must appear in that root configuration's `policies` map.

This is an authorization and provenance receipt, not an admission decision. It does not create findings, approve repairs, mutate the source, or establish semantic truth. It binds the assessment to the claim scope, the rule-derived coverage manifest and policy-pinned source-path boundaries.

## 2. Trust chain

The intended chain is:

1. Deployment-controlled configuration supplies the expected digest of the root AE-32C trust configuration.
2. `load_trust_configuration` verifies that digest and validates repository identity, signer public keys, roles, validity windows, revocation, and policy pins.
3. `load_assessment_trust_policy` accepts policy bytes only when policy ID, version, repository ID/name, and SHA-256 match the root configuration.
4. The assessment policy binds each unique assessor ID to one signer key and one authority ID.
5. The root signer record must grant the `graph_rule_assessor` role and be current at verification time.
6. An authority grant binds an exact rule ID, exact rule-contract version, allowed decision vocabulary, and allowed canonical scope IDs.
7. The signed assessment envelope binds the complete assessment payload to the assessor's Ed25519 key using the domain separator `AE32C-GRAPH-RULE-ASSESSMENT-V1\0`.
8. The signed assessment binds policy ID/version/digest and scope ID/definition digest, as well as claim/proposition/subject identity. The verifier returns an immutable `VerifiedAssessmentAuthorization` receipt containing the assessment digest, root-pinned policy identity and digest, signer identity, authority, exact rule/version/registry/decision, canonical scope identity/version/digest, claim identity and repository ID.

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

This schema deliberately uses exact scope identity and does not infer parent/child inheritance. The candidate consumer requires the policy scope ID to equal the claim and coverage-manifest scope IDs, and checks every candidate source-reference path against the include/exclude prefixes. The scope-definition digest is included in the signed assessment. It does not resolve symlinks or prove that every source unit in the repository/snapshot has been accounted for.

## 4. Signed assessment envelope

The verifier accepts exactly three envelope fields:

- `assessment`: the complete assessment mapping returned by the existing candidate-assessment constructor;
- `signer_key_id`: the key ID bound to the assessor in the pinned policy;
- `signature_ed25519`: canonical Base64 Ed25519 signature.

The assessment's own `assessment_sha256` is recomputed from all other assessment fields. The signature covers the complete assessment mapping, including policy ID/version/digest, scope ID/definition digest, claim identity and the assessment digest, prefixed with the domain separator. Changing any field, changing the signer ID, using a different signer key, or supplying a malformed signature is rejected.

A signed assessment must carry policy ID/version/digest, assessor ID, authority ID, exact rule ID/version and built-in graph-rule registry digest, decision, canonical scope ID/definition digest, claim/proposition/subject identity, candidate/candidate-set identity, and source/graph snapshot identities.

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

## 6. Candidate and coverage integration

The `assess_graph_rule_candidate` function remains an unsigned payload constructor. It is not an authorization boundary. The required consumer is `verify_signed_graph_rule_candidate_assessment`; downstream admission must consume its verified result, never the constructor output by itself.

The consumer now:

1. reconstructs the assessment from the exact candidate set and rejects any difference;
2. re-derives the rule-coverage plan from the built-in versioned rule-contract registry;
3. verifies the attached claim, coverage manifest and plan against the graph-rule evaluation receipt, including manifest identity/digest, scope, source snapshot, registry identity and the complete expected-obligation universe;
4. verifies the graph-rule ID/version/registry digest against the built-in AE-32C graph-rule registry;
5. requires exact scope-ID equality across claim, manifest, candidate and assessment;
6. checks every candidate source-reference path against the policy-pinned canonical scope's include/exclude rules;
7. verifies the signed assessor authorization against the externally pinned root configuration and the exact policy/scope digests.

For `CONFIRMED_WITHIN_DECLARED_SCOPE`, the consumer additionally requires both persisted assurance and epistemic stores. It calls `evaluate_epistemic_coverage` and rejects unless coverage is complete within the declared manifest and the ledger is consistent. Missing stores fail closed. The successful store-backed confirmation path has not yet been exercised end-to-end because the current candidate fixture has incomplete declared source coverage.

Before M7.5.50b may enable positive decision-frame admission, the next integration must:

1. exercise a complete-source candidate with real persisted evidence assertions and fresh provenance dependencies;
2. establish exhaustive source-inventory accounting and completeness of the selected applicable rule set;
3. ensure source-reference path validation accounts for repository path semantics, including the unresolved symlink/alias boundary;
4. reject stale policy, signer, scope, source, graph, coverage, or candidate identities;
5. keep the verifier and gate outside the mutable proposal/LLM output surface;
6. preserve side-effect freedom and ensure no LLM output can set authorization or admission state.

No positive decision-frame admission is enabled by this consumer.
 
## 7. Validation

The M7.5 epistemic workflow includes candidate-bound consumer tests, the signed assessment trust-policy suite, and the externally pinned root trust-configuration regression suite.

Exact-source validation passed against commit `370dcf71a4c341a191aad802bf2b91328449d412` in [run 46404290475](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46404290475):

- 251 tests passed across 22 test invocations;
- 13 graph-rule candidate-assessment tests passed;
- 14 assessment trust-policy and authorization tests passed;
- 16 root trust-configuration pytest tests passed.

See [M7.5.50a Validation Record 46404290475](AE-32C-M7.5.50a-Validation-Record-46404290475.md) for the exact validation boundary and non-claims. The earlier coverage-identity-only validation is retained in [Validation Record 46381903433](AE-32C-M7.5.50a-Validation-Record-46381903433.md).
 
## 8. Explicit non-claims

This contract does not establish that an actual assessor key has been provisioned in deployment or that a key belongs to a particular natural person. It does not prove exhaustive source-inventory coverage, completeness of caller-selected rule IDs, symlink/alias resolution, semantic truth of evidence, or scientific correctness. The positive CONFIRMED path with complete persisted evidence remains to be validated end-to-end. No decision-frame admission, optimization, repair approval, patch generation, or repository write is authorized.
