# M7.5.44 — AE-32B verified-projection and end-to-end investigator validation

**Branch:** `stage1/section-uuids`  
**Implementation and test revision:** `ab7675caeb112217c995cdb7570c95976c3eb99a`  
**Workflow run:** [46356820816](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46356820816)  
**Workflow conclusion:** SUCCESS  
**Scope:** opt-in in-memory graph installation and interactive investigation

## 1. Exact-source validation

The exact-source M7.5 workflow completed successfully. The AE-32B verified-projection integration module ran **5 tests**, and the AE-32C v2 provenance-consumer module ran **6 tests**. The same workflow also passed the 12 projection-input, 29 independent projection-verifier and 15 graph-snapshot-v2 tests.

## 2. End-to-end behavior

The new end-to-end test performs the following sequence:

1. constructs AE-32B with deferred graph-service initialization;
2. builds the source-bound v1 base snapshot and typed-observation projection;
3. builds the v2 child snapshot and independently verifies its ledger rebinding;
4. installs the verified child graph before fingerprinting and query-service construction;
5. queries an `EvidenceObservation` node through `graph_neighbors`;
6. follows the surfaced source path with `read_source_file`;
7. completes an investigator response whose report retains the v2 graph ID and projection-verification ID.

The graph interaction coverage confirms a complete query and hash-checked source-read follow-through. The investigator's source snapshot check remains `verified`.

## 3. Typed-node metadata adaptation

New projected nodes retain their typed graph attributes. The AE-32B `node_metadata` view additionally exposes `source_path` as `path` and `source_content_sha256` as `source_sha256`. These aliases allow existing graph-to-source follow-through to operate without changing the graph-node schema or source coverage denominator.

## 4. Acceptance boundary

This validates an explicit, opt-in, in-memory integration path. The default AE-32B constructor remains service-ready without projection. Deferred construction fails closed until verification and installation succeed. Invalid v2 manifests do not partially replace the base graph.

No v1 snapshot or ledger is modified; no default activation, persistence, publication, repair, automatic remediation, semantic acceptance or scientific-content validation is enabled.
