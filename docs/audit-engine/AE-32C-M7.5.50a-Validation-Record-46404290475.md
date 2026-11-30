# M7.5.50a — claim, scope and persisted-coverage validation record

**Branch:** stage1/section-uuids  
**Validated implementation commit:** 370dcf71a4c341a191aad802bf2b91328449d412  
**Workflow:** AE-32C M7.5 Epistemic Contracts, Provenance and Assurance Arguments  
**Workflow file:** .github/workflows/m7_5_epistemic_contracts.yml  
**Run:** 46404290475  
**Result:** SUCCESS

## 1. Exact-source validation

GitHub Actions checked out the exact triggering revision:

`370dcf71a4c341a191aad802bf2b91328449d412`

The run completed successfully. Compilation and all configured test steps passed:

- **251 tests passed**
- **22 test invocations**
- 21 unittest invocations: 235 tests passed
- Root trust-configuration pytest regression: 16 tests passed
- Zero test failures or errors

Focused suites:

| Suite | Result |
|---|---:|
| Graph-rule candidate assessment and signed candidate consumer | 13 passed |
| Assessment trust policy, signer authorization and policy/scope pinning | 14 passed |
| Existing externally pinned root trust configuration regression | 16 passed |

## 2. What the validated implementation now binds

The candidate-assessment verification path now requires and checks:

1. Exact claim identity: claim, proposition, subject and scope identifiers are copied into the graph-rule evaluation receipt and candidate.
2. Exact coverage context: the candidate set carries the claim, rule-derived coverage plan and coverage manifest. The verifier re-derives the plan from the built-in rule-contract registry and checks the manifest identity, digest, scope, source snapshot, registry identity and obligation universe against the evaluation receipt.
3. Exact rule identity: the graph rule ID/version and built-in AE-32C graph-rule registry digest must match the trusted registry.
4. Exact scope identity: assessment scope must equal the claim/manifest scope. Every candidate source-reference path must be inside the policy-pinned canonical scope's include paths and outside its exclusions.
5. Exact policy identity: the signed assessment binds policy ID, version and policy SHA-256.
6. Exact scope definition: the signed assessment binds the canonical scope-definition SHA-256, preventing replay under a repinned policy that reuses the same policy ID/version but changes scope semantics.
7. Exact assessor authority: the signed Ed25519 envelope is checked against the externally pinned root trust configuration, including role, key validity, revocation, exact rule/version/registry, decision and scope grants.
8. Confirmation fail-closed behavior: a confirmation cannot proceed with missing epistemic obligations, unresolved/non-evidence-bound obligations, or without both persisted assurance and epistemic stores. When those stores are supplied, the consumer calls the existing epistemic coverage evaluator and requires complete, ledger-consistent coverage before returning the verified result.

## 3. Test coverage and limitations

The focused tests include claim-scope mismatch, manifest scope rebinding, candidate-set identity rebinding, source paths outside canonical scope, policy digest replay under a same-version repin, exact rule-registry digest pinning, malformed scope paths, unauthorized signers, and missing persisted-coverage-store rejection.

The candidate fixture has incomplete declared source coverage. Therefore the suite does **not** establish a successful end-to-end CONFIRMED assessment using persisted evidence stores; that positive path remains to be exercised with a complete source snapshot and real persisted evidence records. The existing epistemic coverage tests exercise the underlying coverage evaluator separately.

This validation does not establish:

- exhaustive source-inventory accounting across the entire repository;
- completeness of caller-selected rule IDs across every applicable rule family;
- symlink resolution or filesystem alias equivalence for scope paths;
- real-world identity enrollment for a signer key;
- scientific or semantic truth of evidence assertions;
- decision-frame admission, solver selection, remediation approval, patching or source mutation.

No positive decision-frame admission is enabled.

## 4. Disposition

**Disposition: TRUST, CLAIM/SCOPE AND STRUCTURAL COVERAGE BINDING VALIDATED; POSITIVE ADMISSION BLOCKED**

The next gate is a store-backed complete-source integration campaign, followed by the M7.5.50b fail-closed admission evaluator. It must consume only this verified receipt and must not promote the assessment itself into an approval or repair authority.

No changes were made to `main`.
