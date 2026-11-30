# M7.5.50a — authority and canonical-scope infrastructure audit

**Branch:** stage1/section-uuids  
**Audit base:** f8f89ff16101b60289066d3c71c554a0e056860c  
**Disposition:** coverage identity binding is implemented; authority authentication and canonical scope resolution are **not implemented**. M7.5.50b admission must remain blocked until the missing trust inputs are supplied and verified.

## 1. Executive result

The branch contains several policy, assurance, coverage, and trust components, but none currently provides the exact authority-and-scope contract required by M7.5.50. Reusing a nearby component by name would create a false assurance claim.

In particular:

- assess_graph_rule_candidate() accepts assessor_id, authority_id, policy_version, and scope_id as non-empty strings. It includes them in the assessment digest, but does not resolve or authenticate them.
- AssuranceClaim.scope_id and EpistemicCoverageManifest.scope_id are validated as non-empty strings. Neither resolves the identifier to a canonical scope definition.
- The epistemic coverage evaluator explicitly documents that the registry and manifest are caller-supplied and that it does not authenticate their authors or prove the obligation universe exhaustive.
- The rule-derived coverage registry is a built-in, versioned rule-contract source. It authenticates neither the person making an assessment nor the scope represented by a claim.
- The high-assurance policy governs verifier-adapter execution (mechanisms, containment, network, side effects, timeout and activation). It has no assessor identity, rule-family authorization, or scope-widening semantics.
- The decision-ledger trust configuration is a materially stronger trust primitive: it requires an externally provisioned digest pin, supports signer keys, roles, validity windows and revocation. Its current role-aware use is for ledger events and repair approvals; it is not currently wired to graph-rule candidate assessment.
- The decision-ledger GitHub authority module verifies an authoritative ledger ref against a pinned checkpoint; it does not authorize an assessor or resolve an assessment scope.

Therefore a caller can currently submit plausible-looking authority and scope labels and receive a self-consistent assessment digest. That digest proves only the identity of the submitted assessment payload. It does not establish that the assessor is authorized or that the scope is canonical.

## 2. Inspected implementation

| Component | What it actually guarantees | Why it is insufficient for M7.5.50 |
|---|---|---|
| ae32c/graph_rule_candidate_assessment.py | Non-empty labels, allowed decision vocabulary, candidate/evidence binding, deterministic assessment digest | No authority lookup, policy verification, validity check, rule-family grant, or scope resolution |
| epistemic/assurance.py | Typed claim with non-empty scope_id | Identifier is opaque; no canonical scope resolver |
| epistemic/coverage.py | Claim-relative accounting against a declared obligation manifest; checks claim/manifest scope string equality | Explicitly does not authenticate manifest authors or prove universe exhaustiveness |
| epistemic/rule_coverage.py | Derives a finite obligation universe from built-in versioned rule contracts | Caller selects applicable rule IDs; registry does not confer assessor authority or canonicalize scope |
| semantic_audit/high_assurance/policy.py | Restricts execution of high-assurance adapters | Execution-safety policy, not human/policy adjudication authority |
| decision_ledger/trust_config.py and role_verification.py | Externally pinned trust configuration, signer identity, roles, validity and revocation | Existing schema/use is for trusted ledger events and repair approval; graph-assessment roles and scope grants are not defined or consumed |
| decision_ledger/github_authority.py | Read-only verification of an authoritative Git ledger ref against a pinned checkpoint | Verifies ledger lineage; does not authorize an assessor or resolve an assessment scope |

## 3. Consequence for milestone status

M7.5.50a is only partially complete:

1. **Completed:** coverage-manifest and registry identity fields are carried from the graph-rule evaluation receipt into the assessment digest; exact-source CI passed for that code.
2. **Not completed:** independent verification of the coverage manifest against its trusted obligation source.
3. **Not completed:** authentication of assessor/authority and authorization for the relevant rule family.
4. **Not completed:** canonical, versioned scope resolution and proof that the assessment does not widen the candidate's declared scope.

The successful M7.5.50a test run does not close items 2–4. The previous status wording that described “M7.5.50a coverage identity binding and exact-source validation passed” must not be read as full provenance closure.

## 4. Required trust contract before admission

The next implementation should consume a separately provisioned, immutable trust-policy artifact. It must not accept a registry, public key, policy digest, authorization boolean, or scope definition supplied solely by the assessment caller.

At minimum, the trusted artifact must define:

- schema, policy ID, immutable version, canonical digest and validity interval;
- an externally provisioned digest pin (or a signature chain rooted in deployment-controlled trust);
- assessor identities bound to trusted signer identities;
- explicit roles and allowed decision types;
- allowed graph-rule IDs or rule families, including version constraints;
- explicit scope grants and their permitted relation to canonical scope definitions;
- revocation and expiry semantics;
- a canonical scope registry with immutable scope IDs/versions, repository/source identity, boundary semantics, inclusion/exclusion rules, and parent/child relationships;
- policy-to-scope and policy-to-rule-family bindings.

Verification must establish that the exact assessor is trusted at the assessment time and at admission time, that the authority grants the requested decision for the candidate's rule family, and that the canonical scope is no broader than the scope bound by the verified claim, source snapshot, coverage manifest and candidate.

A matching digest is necessary but not sufficient: the expected digest must come from deployment-controlled configuration or a signature verified against an independently pinned key. The assessment payload must not be its own trust root.

## 5. Required adversarial tests

Before any positive admission path is enabled, test at least:

- unknown assessor, unknown authority, unknown policy, and unknown scope;
- trusted signer with no assessment role;
- assessor role valid for a different rule family only;
- expired, not-yet-valid, and revoked assessor key;
- stale policy version and policy bytes that do not match the external digest pin;
- duplicate or ambiguous assessor/scope identifiers;
- candidate scope wider than the claim or verified source scope;
- attempted child-to-parent or sibling scope substitution;
- scope definition changed while retaining the old ID/version;
- rule version outside the authority grant;
- policy or scope registry supplied by the caller instead of the trusted loader;
- policy/registry tampering with recomputed local self-digests;
- no implicit default authority, scope, or admission.

All failures must produce typed non-admission results. No test fixture identity may accidentally become a production trust grant.

## 6. Implementation decision

The implementation decision is to reuse the existing externally pinned decision-ledger trust configuration as the root of trust and add a separate immutable assessment-policy artifact. This is implemented in `assessment_trust.py` and integrated with the candidate-assessment consumer.

The assessment policy is not trusted because it is present in the repository or candidate bundle. Its exact canonical bytes must match the policy digest pinned by the deployment-controlled trust configuration. The signed assessment additionally binds the policy digest and the canonical scope-definition digest, preventing replay under a same-ID/same-version policy repin that changes scope semantics.

The repository does not contain a production assessor enrollment or deployment-provisioned assessment-policy artifact. Test fixtures prove the verification contract, not that any live human assessor is authorized.

M7.5.50b now has a fail-closed admission evaluator contract and implementation, validated in run 46405813371 (262 tests across 23 invocations). Its current behavior maps verified assessments to held/rejected/blocked outcomes and never emits ADMITTED_WITHIN_DECLARED_SCOPE. The remaining source-inventory scope verifier must establish exact Git-object inventory identity and complete graph-coverage cross-binding before any positive admission can be enabled. See [M7.5.50b Fail-Closed Admission Evaluator Contract](AE-32C-M7.5.50b-Fail-Closed-Admission-Evaluator-Contract.md) and [Validation Record 46405813371](AE-32C-M7.5.50b-Validation-Record-46405813371.md).

## 7. Non-claims

This audit does not establish that the existing trust configuration is suitable without modification, that any human assessor is currently provisioned, or that a canonical scope registry exists elsewhere in deployment. The inspected branch code does not expose such a graph-assessment registry or scope resolver.


## 8. Subsequent implementation update

After this audit, a separate signed-assessment trust-policy verifier was added in `audit_engine/semantic_audit/ae32c/assessment_trust.py`. It reuses the externally pinned decision-ledger trust configuration as the root trust source and requires a separately pinned assessment-policy document. The policy binds unique assessor IDs to Ed25519 signer keys and authority IDs, and defines exact rule/version/decision grants and canonical repository-relative scope definitions.

The verifier returns a `VerifiedAssessmentAuthorization` receipt only after validating the signed assessment payload, current signer role/validity/revocation, exact grant, and scope identity. Its contract is recorded in [M7.5.50a Signed Assessment Trust-Policy Contract](AE-32C-M7.5.50a-Signed-Assessment-Trust-Policy-Contract.md).

This is a material implementation advance. The new `verify_signed_graph_rule_candidate_assessment` consumer reconstructs the assessment from the exact candidate set, checks the rule/version/registry digest against the built-in AE-32C graph-rule registry, re-derives and verifies the rule-derived coverage plan/manifest against the attached claim, requires exact claim/manifest/assessment scope equality, checks candidate source-reference paths against the policy scope, and requires the signed envelope to bind the exact policy and scope-definition digests. The original constructor `assess_graph_rule_candidate` still only constructs an unsigned payload; the consumer is the required verification boundary. A CONFIRMED assessment additionally requires persisted assurance and epistemic stores and invokes the existing epistemic coverage evaluator. The current CI fixture does not exercise a successful complete-source, persisted-evidence CONFIRMED path, and exhaustive source-inventory coverage remains a separate gate. Exact-source CI for the integrated consumer, claim/scope binding and persisted-coverage fail-closed gate passed in run 46404290475 (251 tests across 22 invocations). The validation record is [M7.5.50a Validation Record 46404290475](AE-32C-M7.5.50a-Validation-Record-46404290475.md). Consequently, the disposition remains **no positive admission path**.
