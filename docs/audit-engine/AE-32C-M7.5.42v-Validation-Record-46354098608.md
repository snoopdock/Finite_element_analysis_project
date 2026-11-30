# M7.5.42v — Extended independent projection-delta verifier validation

**Branch:** `stage1/section-uuids`  
**Implementation and adversarial-test revision:** `c148272a3f1b6fa90aeca8c951cb5f5342f98ab8`  
**Workflow run:** [46354098608](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46354098608)  
**Workflow conclusion:** SUCCESS  
**Scope:** software/execution structural observations only

## 1. Exact-source validation

The M7.5 workflow completed successfully on the exact revision above. The following steps succeeded:

- M7.5.42 projection input envelope tests;
- compile of the AE-32C projection package;
- M7.5.42v independent projection-delta verifier tests.

The combined test execution reported **31 tests**: 12 projection-input/projector tests and 19 independent-verifier tests. The verifier test command completed successfully.

## 2. Adversarial behavior exercised

The 19 verifier tests cover:

- valid projection acceptance and deterministic verification replay;
- forged projection counts and forged projection identity;
- unexplained node and edge additions;
- missing observation, extractor candidate, extraction outcome and rule-obligation nodes;
- base-node mutation;
- base-edge deletion and mutation;
- duplicate node identity and dangling graph structure;
- source-occurrence digest tampering;
- candidate provenance tampering;
- prohibited truth-relation injection;
- semantic-acceptance promotion;
- base-snapshot receipt rebinding;
- input immutability.

The verifier uses an independent record-derivation implementation. It does not import the projector or call the projector's desired-record builder. It validates the source-bound envelope, independently derives the expected additions, compares the full graph delta, and checks receipt fields only after graph comparison.

## 3. Acceptance boundary

This run validates the current M7.5.42v implementation and the 19-test verifier tranche. It does not establish scientific correctness, proposition truth, or rule satisfaction.

Graph snapshot v2 identity, finding-ledger rebinding, AE-32B constructor integration, persistence activation, publication authority and graph repair remain out of scope and gated.

Further pre-snapshot-v2 cases remain to be added for excluded-source fabrication, exact idempotent reuse, edge metadata/duplicate-edge identity, and explicit coverage-denominator preservation under adversarial input mutation.
