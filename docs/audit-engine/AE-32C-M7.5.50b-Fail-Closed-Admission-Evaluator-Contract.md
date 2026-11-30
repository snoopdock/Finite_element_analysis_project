# AE-32C M7.5.50b — fail-closed admission evaluator contract

**Branch:** stage1/section-uuids  
**Status:** implementation validated in run 46405813371 (262 tests across 23 invocations). Positive admission is deliberately unavailable.

## 1. Purpose

M7.5.50b introduces the first deterministic admission-evaluation boundary after a candidate assessment has passed signed authorization verification.

The evaluator accepts only a `VerifiedGraphRuleCandidateAssessment` receipt or `None`. It does not accept caller-supplied authority labels, approval booleans, scope strings, coverage booleans, or raw assessment mappings. It does not invoke solvers, construct alternatives, approve repairs, create findings, or mutate repository state.

## 2. Outcome mapping

| Verified assessment state | Admission outcome | Reason |
|---|---|---|
| No assessment | `UNASSESSED` | `assessment_missing` |
| `DISPUTED` | `HELD_DISPUTED` | Conflicting evidence requires resolution |
| `UNKNOWN` | `HELD_UNKNOWN` | Evidence/coverage is insufficient |
| `NEEDS_REVIEW` | `HELD_FOR_REVIEW` | Human review remains required |
| `REJECTED` | `REJECTED_BY_ASSESSMENT` | Explicit negative assessment |
| `CONFIRMED_WITHIN_DECLARED_SCOPE` with missing/mismatched authorization | `BLOCKED_PROVENANCE` | Authorization receipt does not bind to assessment |
| Confirmed without epistemic coverage receipt | `BLOCKED_PROVENANCE` | No verified coverage result |
| Confirmed with coverage for another claim/manifest | `BLOCKED_PROVENANCE` | Coverage receipt identity mismatch |
| Confirmed with incomplete or ledger-inconsistent coverage | `BLOCKED_SCOPE_OR_COVERAGE` | Coverage is not complete and consistent |
| Confirmed with complete, ledger-consistent epistemic coverage | `BLOCKED_SCOPE_OR_COVERAGE` | Verified source-scope inventory receipt is still missing |
| Any unrecognized decision | `BLOCKED_POLICY` | Decision is outside the fixed vocabulary |

The `ADMITTED_WITHIN_DECLARED_SCOPE` outcome is reserved in the vocabulary but is **not emitted** by this implementation.

## 3. Receipt contract

The immutable `AdmissionEvaluation` records:

- outcome and typed reason codes;
- candidate, claim, assessment and candidate-set identities;
- policy ID and exact policy digest;
- scope ID and exact scope-definition digest;
- source snapshot and graph snapshot identities;
- projection verification identity;
- coverage manifest ID/digest, coverage registry ID/digest, and rule-coverage plan digest;
- epistemic coverage status;
- explicit `source_scope_verified = false`;
- deterministic `admission_sha256`.

The evaluator verifies that the signed authorization receipt matches the assessment's claim, policy, rule, version, registry, decision and scope. A supplied epistemic coverage result must match both the assessment claim ID and coverage-manifest digest.

## 4. Why positive admission remains blocked

The current repository does not yet expose a verified source-scope inventory receipt that proves all source units in the exact source snapshot are accounted for against the canonical policy scope.

The next implementation must use the Git-object source reader and source snapshot manifest to establish, at minimum:

1. exact source snapshot, commit, tree and inventory identity;
2. exact inventory entry count and digest;
3. one-to-one cross-binding between source inventory entries and graph coverage source units;
4. zero unaccounted source units;
5. every in-scope source unit represented, with exclusions explicit and outside the canonical scope;
6. fail-closed handling for symlinks, gitlinks/submodules, LFS pointers, unreadable blobs and path aliases;
7. exact binding to the policy's scope-definition digest and the assessment's source snapshot.

Only a typed receipt produced by that verifier may unlock a future positive admission outcome. Caller-supplied booleans or manually constructed dictionaries must never satisfy this gate.

## 5. Side-effect boundary

This evaluator is a pure state-mapping operation. It does not:

- create or mutate the finding ledger;
- select or invoke a solver;
- generate alternatives or preference scores;
- create a repair proposal or patch;
- consume an approval;
- write to Git or modify source files.

The next stage must preserve these boundaries. Admission is not remediation authorization.

Exact-source evidence is recorded in [M7.5.50b Validation Record 46405813371](AE-32C-M7.5.50b-Validation-Record-46405813371.md).

## 6. Non-claims

This evaluator does not prove source inventory completeness, evidence truth, FEM equation correctness, physical model adequacy, numerical convergence, solver correctness, or repository-wide audit completeness. It deliberately cannot admit a candidate until source-scope verification is implemented and validated.
