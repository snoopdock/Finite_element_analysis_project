# M7.5.42v — Projection-delta verifier extended validation

**Branch:** `stage1/section-uuids`  
**Implementation and test revision:** `ab1635f4b96386b14cf0f56a01a9451766e3a354`  
**Workflow run:** [46354345047](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46354345047)  
**Workflow conclusion:** SUCCESS  
**Scope:** software/execution structural observations only

## 1. Exact-source validation

The M7.5 workflow completed successfully on the exact revision above. The projection-input test module ran 12 tests, the AE-32C projection package compiled, and the independent verifier module ran 25 tests. The combined projection-input and verifier test execution reported **37 tests**.

## 2. Adversarial behaviors exercised

The verifier test tranche now covers:

- valid projection acceptance and deterministic replay;
- forged projection counts, forged projection identity and base-snapshot receipt rebinding;
- unexplained node additions and edge additions;
- duplicate projected edge identity;
- missing observation, extractor candidate, extraction outcome and rule-obligation records;
- base-node mutation;
- base-edge deletion, attribute mutation and metadata mutation;
- duplicate node identity and dangling graph structure;
- source-occurrence digest tampering;
- candidate and extraction-outcome provenance tampering;
- prohibited truth-relation injection;
- semantic-acceptance promotion;
- excluded-source file-node fabrication;
- exact existing observation-node reuse (idempotent behavior);
- source-coverage denominator tampering;
- input immutability.

The verifier derives the expected delta independently and checks the receipt only after exact graph-delta comparison. It does not import the projector or call the projector's desired-record builder.

## 3. Acceptance boundary

This validates the M7.5.42v implementation and 25-test verifier tranche for the exact revision above. It does not establish proposition truth, rule satisfaction, scientific correctness, or FEM numerical validity.

Graph snapshot v2 identity, finding-ledger rebinding, AE-32B constructor integration, persistence activation, publication authority and graph repair remain gated. Any further adversarial gap discovered during review must be closed before those steps.
