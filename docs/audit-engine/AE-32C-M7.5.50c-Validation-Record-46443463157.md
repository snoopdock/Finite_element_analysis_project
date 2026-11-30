# AE-32C M7.5.50c — Validation record

**Branch:** `stage1/section-uuids`  
**Workflow:** [M7.5 epistemic contracts, source-reader and typed-evidence validation](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46443463157)  
**Run ID:** `46443463157`  
**Validated source SHA:** `d489f897b6f6c0672d5913b23bb10841ef6dd770`  
**Conclusion:** `success`  
**Python:** 3.11

## 1. Exact-source result

The workflow checked out the exact triggering revision `d489f897b6f6c0672d5913b23bb10841ef6dd770`. The job completed successfully. The focused suites relevant to M7.5.50 passed:

| Suite | Tests |
|---|---:|
| M7.5.49 graph-rule candidate assessment | 13 |
| M7.5.50a signed assessment trust and authorization | 14 |
| M7.5.50b fail-closed admission evaluator | 16 |
| M7.5.50c Git-object source-scope inventory | 10 |
| Externally pinned root-trust configuration regression | 16 |

The full workflow reported **277 tests across 24 test invocations**, all passing. Compilation and the existing epistemic, source-reader, graph projection, evidence and persistence regression suites also passed.

## 2. M7.5.50c structural checks exercised

The source-scope tests exercised:

- exact committed Git inventory and base/child graph file-node reconciliation;
- claim, candidate-set, source snapshot and canonical scope binding;
- rejection of empty source scopes and missing base-graph representation;
- Git object identity rebinding and source evidence replay failure;
- non-NFC and portable-path alias rejection;
- rejection of caller-constructed source-scope receipts;
- rejection of source-unit inventory tampering even after receipt rehashing;
- positive and negative admission receipt binding, including rule-coverage-plan mismatch.

The admission suite additionally verifies that authorization and candidate-assessment capabilities are issued by their respective verifier paths, that dataclass replacement does not preserve those capabilities, that the admission result is evaluator-issued, and that policy/root-trust expiry or a missing current time blocks admission.

## 3. Workflow correction

An earlier attempt, run `46414388900`, failed because two artifact path entries had accidentally been inserted as shell commands under the root-trust test step. The workflow was corrected: report paths now appear only in the upload-artifact path list. The successful run above confirms that the corrected workflow executes the root-trust regression step and completes artifact upload.

## 4. Validation boundary

This is targeted exact-source CI, not a production campaign. The positive admission integration test uses typed test fixtures and deliberately issues in-process test capabilities; it does not constitute an end-to-end live Ed25519-signed assessment flowing through real persisted assurance/epistemic stores and a production source snapshot. Dedicated committed-tree fixtures for actual symlinks, gitlinks/submodules, LFS pointers, missing/corrupt Git objects and paired case-fold collisions remain outstanding.

No decision frame, alternative set, solver selection, remediation approval, patch generation or source mutation is enabled by this validation. It does not establish semantic truth, scientific/FEM correctness, solver correctness, or repository-wide completeness.
