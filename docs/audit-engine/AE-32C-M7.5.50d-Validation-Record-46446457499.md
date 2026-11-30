# AE-32C M7.5.50d — Validation record

**Branch:** `stage1/section-uuids`  
**Workflow:** [M7.5 epistemic contracts, source-reader and typed-evidence validation](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46446457499)  
**Run ID:** `46446457499`  
**Validated source SHA:** `48cea0455950ce8303cbed4349fec7a327fb566a`  
**Conclusion:** `success`  
**Python:** 3.11

## 1. Exact-source result

The workflow checked out the exact triggering revision `48cea0455950ce8303cbed4349fec7a327fb566a`. The job completed successfully. The full workflow reported **277 tests across 24 test invocations**, all passing. Compilation and the existing epistemic, source-reader, graph projection, evidence and persistence regression suites also passed.

Focused results relevant to M7.5.50:

| Suite | Tests |
|---|---:|
| M7.5.49 graph-rule candidate assessment | 13 |
| M7.5.50a signed assessment trust and authorization | 14 |
| M7.5.50b fail-closed admission evaluator | 16 |
| M7.5.50c Git-object source-scope inventory | 10 |
| M7.5.50d immutable decision-frame builder | 1 |
| Externally pinned root-trust configuration regression | 16 |

## 2. M7.5.50d behavior exercised

The focused test builds a decision frame from evaluator-issued admission, a signed-consumer-capability assessment fixture, a verified candidate set and a Git-object source-scope receipt. It verifies:

- deterministic frame identity under replay of identical inputs;
- exact candidate identity and matched node/edge IDs;
- exact canonical scope paths;
- source commit, graph manifest and extractor execution-report provenance;
- source-scope inventory binding;
- explicit `UNSPECIFIED` decision objective and non-claim boundary;
- no mutation of candidate-set or source-scope inputs;
- rejection of dataclass-copied admission receipts;
- rejection of expired assessor policy/root-trust authorization;
- rejection of a rebound candidate-set digest.

## 3. Workflow evidence and limitations

The workflow contains a dedicated `Run M7.5.50d immutable decision-frame tests` step and uploads its log as `m75-50d-decision-frame.log`.

The positive frame test uses a test fixture that directly issues in-process verifier capabilities to isolate the builder's structural and identity contracts. It does **not** constitute a production end-to-end live Ed25519-signed assessment flowing through real persisted assurance/epistemic stores and source-scope verification. That production-shaped integration fixture remains M7.5.50e work.

The frame is not a finding-ledger entry and does not infer semantic truth, scientific/FEM correctness, solver correctness, or remediation authority. No alternatives, optimization, solver selection, approval, patch generation or source mutation are enabled.
