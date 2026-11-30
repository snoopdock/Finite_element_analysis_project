# M7.5.44 — AE-32B opt-in verified-projection integration validation

**Branch:** `stage1/section-uuids`  
**Implementation and test revision:** `d5f6fc6f20c7a5def32f4b49ef3a28e6aacf8d5a`  
**Workflow run:** [46355435418](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46355435418)  
**Workflow conclusion:** SUCCESS  
**Scope:** opt-in in-memory graph installation only

## 1. Implementation validated

`RepositoryEvidenceTools` now supports an explicit `defer_graph_service=True` mode. It builds the normal AE-32B base evidence graph but does not compute the final graph fingerprint or initialize `SemanticGraphAnalysisService`.

`install_verified_graph_snapshot_v2` then:

1. reruns the independent v2 snapshot verifier against the instance's exact base graph and AE-32B report;
2. requires a detached `SemanticGraph`;
3. canonicalizes and deep-copies the projected graph;
4. extends `node_metadata` for newly projected typed nodes;
5. computes the final graph fingerprint;
6. constructs the query service over the final graph;
7. publishes the new in-memory state only after all prior steps succeed.

The normal constructor path remains the default. It initializes the service as before and does not add v2 provenance fields when no v2 graph is installed.

## 2. Exact workflow evidence

The exact-source M7.5 workflow completed successfully on the revision above. The AE-32B integration test module ran **4 tests**, all passing:

- default constructor path remains service-ready and does not expose v2 provenance;
- deferred construction blocks tool use until verified installation;
- verified projection is installed before fingerprinting and query-service use, and typed observation nodes are queryable;
- invalid v2 manifest fails without partially replacing the base graph or initializing the service.

The workflow also passed the M7.5.42u projector suite, M7.5.42v independent verifier suite, and M7.5.43 v2 builder/verifier suite.

## 3. Safety boundary

This is an opt-in, in-memory integration path. It does not activate projection by default and does not:

- modify v1 graph snapshots or v1 finding ledgers;
- change source coverage denominator or LFS commitments;
- mutate `RuleCoveragePlan.graph_snapshot_id`;
- enable persistence, publication, repair or automatic remediation;
- assert semantic acceptance or scientific correctness.

The existing AE-32B `_build_graph()` path remains intact and is still used to produce the base graph. No graph backend was selected as a performance competitor; backend selection remains relevance-driven.
