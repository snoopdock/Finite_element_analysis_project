# M7.5.46 — Two-phase orchestration and end-to-end investigator validation

**Branch:** `stage1/section-uuids`  
**Implementation/test revision:** `e04ad8b86c27733f6a417b5cbe707e19ae6b79e4`  
**Workflow run:** [46357303941](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46357303941)  
**Workflow conclusion:** SUCCESS  
**Orchestrator suite:** 7 tests passed

## 1. Exact-source validation

The exact-source M7.5 workflow completed successfully. The dedicated M7.5.46 orchestration module ran **7 tests**, all passing. The workflow also passed:

- 12 M7.5.42u projection-input/projector tests;
- 29 M7.5.42v independent projection-delta verifier tests;
- 15 M7.5.43 graph snapshot v2/finding-ledger tests;
- 5 M7.5.44 AE-32B integration tests;
- 6 AE-32C v2 provenance-consumer tests.

## 2. Two-phase orchestration

The preparation phase binds the explicit claim and rule IDs to the exact deferred AE-32B base graph and verified v1 snapshot. The installation phase requires an explicit coverage manifest, derives the extractor inventory and execution report from the immutable Git-object source reader, builds the typed-observation bundle/envelope, projects and verifies the graph delta, creates the v2 child snapshot, and invokes the AE-32B installation boundary for independent verification and atomic service initialization.

The returned installation dossier deterministically binds source snapshot, v1 parent, projection input, projection ID, verifier ID, v2 child, parent/child finding ledgers and final graph fingerprint.

## 3. End-to-end test

The suite includes a complete orchestrator-to-investigator test:

1. prepare the exact AE-32B base graph;
2. supply explicit unknown coverage assessments;
3. run the two-phase orchestrator;
4. query an `EvidenceObservation` through the installed graph service;
5. follow the source occurrence with a hash-checked source read;
6. complete the investigator report with v2 snapshot and verifier provenance.

The graph interaction coverage reports complete graph-to-source follow-through, and the investigator snapshot check remains verified.

## 4. Fail-closed cases

Tests reject non-deferred tools, invalid/missing coverage, base graph object replacement after preparation, and exclusions without explicit reasons. The failure paths leave the graph service uninitialized and do not publish a child graph.

## 5. Authority boundary

The caller retains control over the claim, rule IDs, coverage assessments and scope exclusions. The orchestrator does not infer acceptance or silently resolve unknown obligations. No v1 mutation, source denominator change, default activation, persistence, publication, repair, automatic remediation or scientific-content validation is enabled.
