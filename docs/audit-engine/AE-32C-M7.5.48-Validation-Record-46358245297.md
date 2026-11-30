# M7.5.48 — Graph-rule finding-candidate materialization validation

**Branch:** `stage1/section-uuids`  
**Implementation revision:** `c9db5741e9c3568cb738c24205a75d8beda336b3`  
**Workflow run:** [46358245297](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46358245297)  
**Workflow conclusion:** SUCCESS  
**Candidate materializer suite:** 5 tests passed

## 1. Implemented boundary

Added `audit_engine/semantic_audit/ae32c/graph_rule_finding_candidates.py`. It evaluates the declared positive graph rule through the v2-verified graph-rule evaluator and converts each match into a deterministic, non-authoritative candidate record.

Each candidate binds:

- rule ID/version and registry digest;
- evaluation and query digests;
- source snapshot and v2 graph snapshot IDs;
- projection-verification ID;
- match and matched-subgraph digests;
- bound node/edge IDs and source references;
- source coverage status and required evidence/coverage dimensions.

The candidate record explicitly states that no finding was created, no finding ledger was changed, no obligation was satisfied, no semantic acceptance occurred, and no repair was authorized.

## 2. Exact-source tests

All 5 tests passed:

- positive match becomes a non-authoritative candidate;
- candidate set and IDs are deterministic;
- no-match produces no candidate and no satisfaction;
- forged evaluation receipt is rejected;
- candidate materialization leaves the finding ledger identity and contents unchanged.

The same M7.5 workflow also passed the 6 positive graph-rule evaluator tests and all preceding M7.5.42u/v through M7.5.46 suites.

## 3. Acceptance boundary

A graph match now has a typed candidate representation, but it is not an assessed finding. Finding adjudication, triage scoring, alternative generation, solver selection, remediation approval and source mutation remain unimplemented and unauthorized.
