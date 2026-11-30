# M7.5.43 — Graph snapshot v2 identity and finding-ledger rebinding contract

**Branch:** `stage1/section-uuids`  
**Status:** isolated v2 builder/verifier and 15-test tranche passed CI; consumer integration review remains open; no migration or integration authorized  
**Predecessors:** M7.5.42u detached typed-observation projection; M7.5.42v independent projection-delta verifier  
**Scope:** software/execution structural semantics only

## 1. Purpose

M7.5.42u produces a detached projected `SemanticGraph`. M7.5.42v independently verifies that the projected graph contains exactly the permitted additions and preserves the base graph. Neither component creates a new authoritative graph snapshot.

The current graph-snapshot v1 identity binds source snapshot, commit/tree, builder descriptor, graph content digest, coverage digest and LFS attestation digest. The finding ledger is then built against the resulting v1 graph snapshot ID. Projected graph content cannot be substituted into that identity without a versioned identity and a corresponding finding-ledger rebind.

This contract defines the next identity boundary. It does not implement it.

## 2. Non-destructive v1 lineage

- The v1 base graph and its manifest remain immutable.
- The v1 finding ledger remains immutable and is retained as the parent ledger.
- The projected graph is a detached child graph, not an in-place mutation of v1.
- The original `RuleCoveragePlan.graph_snapshot_id` remains bound to the v1 parent. It must not be rewritten.
- Any future rule-coverage plan for the v2 graph is a separately derived artifact, not a mutation of the v1 plan.
- Existing graph-construction and consumer paths remain available until v2 construction and downstream consumers are independently validated.

## 3. Proposed v2 identity payload

Introduce a distinct identity schema, tentatively `ae32c/graph-snapshot-identity/v2`, and a distinct manifest schema `ae32c/graph-snapshot-manifest/v2`. Keep the graph data model version `semantic_graph/v1` unless the actual node/edge serialization schema changes; a new snapshot identity does not by itself require a new in-memory graph model.

The v2 identity must bind at least:

- source snapshot ID, commit OID, root tree OID and source-inventory digest;
- v2 builder descriptor and graph schema version;
- projected graph content digest;
- the unchanged parent coverage digest;
- the unchanged LFS attestation digest;
- parent v1 graph snapshot ID;
- parent v1 finding-ledger digest;
- projection-input ID;
- projection ID;
- independent verifier verification ID;
- projection contract version and policy digest.

The v2 graph snapshot ID is the canonical digest of this complete identity payload. No truncated IDs or caller-selected identity fields are permitted.

The v2 identity must not include the new finding-ledger digest: the new finding ledger itself binds to the v2 graph snapshot ID, so including its digest in the graph identity would create a circular dependency. The manifest digest binds both after construction.

## 4. Coverage and LFS preservation

The v2 builder must copy the parent coverage manifest and LFS attestation as immutable values and verify exact canonical equality and digest equality with the v1 parent.

Required invariants:

- `coverage_sha256_v2 == coverage_sha256_v1`;
- `source_unit_count_v2 == source_unit_count_v1`;
- every source-unit row and its status/reason remain unchanged;
- represented, excluded, outside-scope and unaccounted counts remain unchanged;
- LFS attestation bytes and digest remain unchanged;
- source snapshot ID, commit, root tree and source inventory digest remain unchanged.

Projected observation nodes and edges are graph content additions only. They must not alter source coverage accounting or create file nodes for excluded/unrepresented sources.

## 5. Finding-ledger rebinding

The v2 builder must verify the parent v1 finding ledger before rebinding. It must then independently rebuild the ledger from the original validated AE-32A finding records, the same source manifest, the v2 graph snapshot ID, the unchanged coverage manifest, the projected graph and the versioned rule registry.

The new ledger must:

- retain the same source snapshot ID;
- bind every finding to the v2 graph snapshot ID;
- use the same verified rule-registry digest;
- preserve the parent finding set and stable finding content;
- recompute finding IDs because graph snapshot binding changes;
- be independently checked by `verify_finding_ledger`;
- create no new findings merely because structural observations were projected.

The rebinding record must explicitly link:

- parent graph snapshot ID and parent finding-ledger digest;
- child graph snapshot ID and child finding-ledger digest;
- source snapshot ID;
- the projection ID and verifier verification ID;
- the rebinding contract version.

The parent ledger is not overwritten. The new ledger digest is recorded in the v2 manifest and in the rebinding record, outside the graph identity payload.

## 6. Required v2 verification

A separate v2 manifest verifier must not trust the supplied identity, coverage counts, LFS summary, finding-ledger digest, or projection receipt as derivation inputs.

It must independently:

1. verify the source manifest and parent v1 graph manifest;
2. re-run the M7.5.42v independent projection verifier against the base graph and projected graph;
3. reconstruct the v2 graph-content digest and identity payload;
4. compare the parent and child coverage/LFS values exactly;
5. independently rebuild the child finding ledger from the original finding records;
6. verify parent/child ledger lineage and the unchanged source binding;
7. reject altered/deleted base records, unexpected graph deltas, changed coverage denominators, changed LFS commitments, altered findings, forged receipt fields, and malformed rebinding records;
8. return a deterministic verification result only after all checks pass.

The v2 builder and verifier must be separate trust roles. The verifier must not call a builder helper that returns the builder's expected identity or ledger.

## 7. Construction and integration sequence

1. Complete the M7.5.42v adversarial test matrix and record exact-source CI evidence.
2. Implement v2 identity construction as a separate, opt-in API. Do not replace v1.
3. Implement independent v2 manifest and finding-ledger rebinding verification.
4. Add adversarial tests for identity forgery, parent mismatch, coverage/LFS mutation, finding-set drift, ledger rebinding errors, and failure atomicity.
5. Run all existing v1 snapshot and finding-ledger tests unchanged, plus the v2-specific suite.
6. Record exact implementation commit and workflow evidence.
7. M7.5.44 has implemented and validated the explicit opt-in AE-32B installation point before graph fingerprinting and graph-service initialization. It remains disabled by default.
8. Migrate graph consumers incrementally; preserve old construction paths until each consumer is verified against the canonical graph. This consumer migration remains pending.

## 8. Prohibited scope expansion

This milestone does not authorize:

- modifying or deleting v1 snapshots or v1 finding ledgers;
- changing `RuleCoveragePlan.graph_snapshot_id` in place;
- changing the source coverage denominator;
- changing the LFS attestation or source snapshot;
- automatically promoting `STRUCTURALLY_OBSERVED` to semantic acceptance;
- creating findings, satisfying obligations, or adding truth/acceptance relations;
- persistence activation, publication, repair, production approval or automatic remediation;
- validating FEM equations, physical assumptions, numerical methods, convergence, solver correctness or literature truth.

## 9. Current gate

M7.5.42v implementation and its expanded 29-test verifier suite passed exact-source CI in [run 46354416743](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46354416743), on commit `9f2395dbababd1ce26560387a4b90c57d0f42783`. See `AE-32C-M7.5.42v-Validation-Record-46354416743.md`. The isolated v2 builder and independent v2 verifier modules, dedicated test module and workflow step passed extended exact-source CI in [run 46354901214](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46354901214), on commit `ad91657bbd42d04748a56da09680289828d1ff01`. The v2 suite ran 15 tests. See `AE-32C-M7.5.43-Validation-Record-46354901214.md`. The opt-in AE-32B installation path and end-to-end AE-32C investigator follow-through passed five integration tests in [run 46356820816](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46356820816), on commit `ab7675caeb112217c995cdb7570c95976c3eb99a`; see `AE-32C-M7.5.44-Validation-Record-46356820816.md`. The AE-32C investigator also passed six v2 provenance-consumer tests in the same run. This validates the current opt-in path and one downstream consumer only. Remaining graph consumers, default activation, v1 mutation, schema migration, persistence, publication and repair remain prohibited or pending.
