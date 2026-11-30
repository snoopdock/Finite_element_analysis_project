# M7.5.50b — fail-closed admission evaluator validation record

**Branch:** stage1/section-uuids  
**Validated implementation commit:** 73b2a71651bc5f452219d90bf6bca11a2da0e70d  
**Workflow:** AE-32C M7.5 Epistemic Contracts, Provenance and Assurance Arguments  
**Workflow file:** .github/workflows/m7_5_epistemic_contracts.yml  
**Run:** 46405813371  
**Result:** SUCCESS

## 1. Exact-source validation

GitHub Actions checked out the exact triggering revision:

`73b2a71651bc5f452219d90bf6bca11a2da0e70d`

The complete workflow passed:

- **262 tests passed**
- **23 test invocations**
- 22 unittest invocations: 246 tests passed
- Root trust-configuration pytest regression: 16 tests passed
- Zero test failures or errors

Focused suites:

| Suite | Result |
|---|---:|
| Graph-rule candidate assessment and signed candidate consumer | 13 passed |
| Assessment trust policy and signed authorization | 14 passed |
| M7.5.50b fail-closed admission evaluator | 11 passed |
| Externally pinned root trust configuration regression | 16 passed |

The run also passed the full existing M7.5 epistemic test sequence and Python compilation steps.

## 2. Admission evaluator behavior validated

The new `audit_engine/semantic_audit/ae32c/admission_evaluator.py` accepts only a `VerifiedGraphRuleCandidateAssessment` receipt or `None`. Tests establish:

- no assessment maps to `UNASSESSED`;
- `DISPUTED`, `UNKNOWN`, `NEEDS_REVIEW` and `REJECTED` map to their explicit held/rejected outcomes;
- missing epistemic coverage blocks provenance;
- coverage receipts must bind the exact claim ID and coverage-manifest digest;
- incomplete or ledger-inconsistent coverage is blocked;
- an otherwise complete epistemic coverage receipt still cannot produce positive admission without a verified source-scope inventory receipt;
- mismatched authorization receipts fail closed;
- malformed nested receipts do not cause serialization errors;
- admission receipt identity is deterministic;
- the evaluator never emits `ADMITTED_WITHIN_DECLARED_SCOPE`.

The immutable `AdmissionEvaluation` records candidate, claim, assessment, candidate-set, policy, scope, source, graph, projection, coverage registry/manifest/plan and epistemic coverage identities. It explicitly records `source_scope_verified = false`.

## 3. Remaining blocker

The evaluator deliberately has no positive path. The next implementation must create and validate a trusted source-scope inventory receipt from the Git-object source reader, exact source snapshot manifest and graph coverage source-unit inventory. It must prove one-to-one inventory/coverage binding, zero unaccounted source units, correct canonical scope inclusion/exclusion, and fail-closed handling for symlinks, gitlinks/submodules, LFS pointers, unreadable blobs and path aliases.

A complete-source, persisted-evidence CONFIRMED assessment has not yet been exercised end-to-end. No decision frame, solver, repair proposal, approval, patch or repository write is enabled.

## 4. Disposition

**Disposition: M7.5.50b FAIL-CLOSED EVALUATOR VALIDATED; POSITIVE ADMISSION BLOCKED**

The outcome mapping and provenance receipt are validated. The next gate is the Git-object-backed source-scope inventory verifier; only its independently verified receipt may unlock a future positive admission outcome.

No changes were made to `main`.
