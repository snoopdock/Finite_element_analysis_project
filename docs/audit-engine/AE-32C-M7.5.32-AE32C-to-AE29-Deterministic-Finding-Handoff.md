# AE-32C M7.5.32 — Deterministic AE-32C-to-AE-29 Finding Handoff

**Disposition:** Implemented and exact-source validated  
**Branch:** `stage1/section-uuids`  
**Validated source revision:** `8afee0fa726215ff57f6a68dc61cc5734308d19b`  
**Source/graph workflow:** [46219447948](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447948) — success  
**Five-backend conformance:** [46219447976](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976) — success  
**Authority:** deterministic evidence projection only; no repair selection, patch authorization, repository mutation, commit or release authority

## 1. Purpose and scope

M7.5.31 established that AE-32C already binds verified source snapshots, graph snapshots, coverage and rule-specific finding ledgers. AE-29 already provides a bounded snapshot-based repair controller. The missing link was a deterministic adapter between those two systems.

M7.5.32 implements that adapter. It does not create a new repair engine and does not alter the AE-32C source/graph identity format or AE-29 v1 neural-handoff semantics.

The new contract is deliberately limited to:
- verifying the upstream AE-32C source manifest and graph manifest;
- selecting only findings with `claim_status == EVIDENCE_BOUND`;
- verifying that the bounded AE-29 snapshot is a subset of the exact Git source tree;
- proving that every selected finding's cited evidence path and byte digest are present in that AE-29 snapshot;
- projecting those findings through AE-29's existing `make_finding` and `make_audit_report` validators; and
- sealing a deterministic handoff envelope that binds the two snapshot identities, the finding ledger, the AE-29 subset snapshot, the AE-29 audit projection and a complete finding/evidence crosswalk.

It does **not** construct an AE-28 neural handoff. A deterministic finding ledger is not a neural interpretation; the new handoff has its own schema and explicit kind.

## 2. Implementation

### 2.1 New adapter

File: `audit_engine/semantic_audit/ae29/ae32c_bridge.py`

Public API, exported from `audit_engine.semantic_audit.ae29`:
- `AE32C_HANDOFF_SCHEMA`
- `AE32CBridgeError`
- `build_ae32c_finding_handoff(...)`
- `verify_ae32c_finding_handoff(...)`

Schema: `ae29/ae32c-finding-handoff/v1`.

The builder:
1. verifies the sealed AE-32C source manifest and requires its source verification state to be `VERIFIED` with a clean postflight worktree;
2. verifies the graph snapshot manifest and its embedded finding ledger;
3. cross-checks source snapshot ID, commit OID, root tree OID and source inventory digest between source and graph manifests;
4. validates every file in the bounded AE-29 snapshot as a regular Git blob in the source inventory, with exact SHA-256 equality;
5. rejects unknown, duplicate, absent or non-`EVIDENCE_BOUND` target findings;
6. requires every selected finding evidence reference to map to a file path in the AE-29 subset with the same source digest and expected graph file-node ID;
7. creates AE-29 finding records and an AE-29 audit report through the existing controller validators; and
8. seals a handoff with upstream identities, AE-29 identities, target finding crosswalk, evidence paths/hashes and explicit authority limitations.

The verifier rebuilds the projection from the original source manifest, graph manifest, bounded snapshot and target IDs. It rejects a changed handoff digest, a changed audit report, or any replay mismatch.

### 2.2 Bounded-subset semantics

The AE-29 snapshot is not relabelled as a complete repository snapshot. The handoff declares:

`snapshot_scope = BOUNDED_SUBSET_OF_VERIFIED_SOURCE_TREE`

and

`repository_snapshot_completeness_established = false`.

Every included path must be a regular Git blob in the verified source inventory. A symlink, gitlink, uncommitted path, path outside the tree, or changed byte sequence is rejected. A target finding is rejected if its evidence paths are not all present in the AE-29 subset.

This is an evidence-path inclusion contract, not proof that the subset contains every file needed for a future repair. A later candidate generator must declare additional dependencies and the complete edit surface.

### 2.3 Finding-state semantics

Only `EVIDENCE_BOUND` AE-32C findings can be projected. `ABSTAIN` and `INSUFFICIENT_EVIDENCE` findings are rejected.

The projected AE-29 state `open` is a controller workflow state; it does not promote an AE-32C evidence-bound finding into semantic truth. The handoff preserves the original claim status, status reason, limitation, rule ID/version and source evidence crosswalk.

### 2.4 Authority boundary

The handoff explicitly records:
- deterministic projection only;
- candidate-only status;
- semantic truth not established;
- remediation not authorized;
- automatic repository mutation not permitted;
- authoritative checkout mutation not permitted; and
- complete repository snapshot not established.

No repair proposal is generated. No AE-29 session is advanced. No file is written or deleted.

## 3. Adversarial test coverage

Test file: `tests/semantic_graph/test_ae32c_ae29_bridge.py`

The ten tests cover:
1. source, graph, finding-ledger and AE-29 projection identity binding;
2. deterministic replay and handoff tampering rejection;
3. source manifest / graph snapshot identity mismatch;
4. AE-29 snapshot byte mismatch against source inventory;
5. a valid bounded subset that omits target evidence;
6. rejection of an `ABSTAIN` absence finding;
7. unknown and duplicate target finding IDs;
8. graph-manifest digest tampering;
9. paths outside the verified Git tree; and
10. public package exports.

The tests are executed in the AE-32C source/graph workflow by the new step `Run deterministic AE-32C-to-AE-29 finding bridge tests`. This is a behavioral adapter test, not merely a schema-presence check.

## 4. Exact-source validation

### 4.1 AE-32C source/graph workflow

Workflow [46219447948](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447948) completed successfully at the validated source SHA.

All eleven suites passed (117 tests total):
- source snapshot manifest: 8;
- immutable Git-object source provider: 22;
- LFS payload provenance: 5;
- recursive submodule/LFS accounting: 5;
- graph snapshot identity and coverage: 17;
- rule coverage and finding provenance: 9;
- freshness-guarded publication state machine: 8;
- durable GitHub publication backend: 6;
- trusted publication artifact validation: 18;
- trusted publisher orchestration: 9;
- AE-32C-to-AE-29 bridge: 10.

The exact source capture reported:
- source snapshot ID: `82b1b994ba44a709463a9e45c038f82fe54ba8cc655085d462485d45401fe7a4`;
- source commit: `8afee0fa726215ff57f6a68dc61cc5734308d19b`;
- root tree: `00ffb94268ec93c1ea6babcd6d829d4f920bc754`;
- source inventory digest: `41f5cb7609d95feb24f6c71d1e5b41b8e9db5d535b0386fc90f23c15c87770f2`;
- graph snapshot ID: `98baea678c5c0498d24e2edc10949779711684b126dfe7e4973c540dbfa8c35f`;
- graph content digest: `46ba9cec5e1eb69798cde4788d3d4d9de137297caef39d0dca3af8739c5f30ae`;
- graph coverage: `COMPLETE_WITH_DECLARED_EXCLUSIONS`;
- source units: 2,193; represented: 2,125; unaccounted: 0.

Source identity was verified before graph projection and again after graph projection. Artifact [15293400910](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447948/artifacts/15293400910) contains the source manifest, graph snapshot manifest and submodule/LFS accounting report.

The trusted publisher did not run on this stage1 push. Its default-branch and repository-variable gates remain in force; this workflow produced a CI artifact, not a durable trusted publication record.

### 4.2 Five-backend E.8.5 / E.8.8 conformance

Workflow [46219447976](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976) completed successfully at the same source SHA. All five backend jobs and the aggregate conformance summary passed.

| Backend | Task-level acceptance | G4 snapshot/mutation | Repository side-effect qualification |
|---|---:|---:|---:|
| NetworkX | 23 passed | 14 passed | 7 passed |
| SciPy | 23 passed | 14 passed | 7 passed |
| python-igraph | 23 passed | 14 passed | 7 passed |
| graph-tool | 23 passed | 14 passed | 7 passed |
| SNAP isolated worker | 23 passed | 15 passed | 8 passed |

The remaining skips are backend partition exclusions and platform/backend-specific tests, not failures. Artifacts:
- NetworkX [15293625130](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976/artifacts/15293625130)
- SciPy [15292849860](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976/artifacts/15292849860)
- python-igraph [15293321646](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976/artifacts/15293321646)
- graph-tool [15292473980](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976/artifacts/15292473980)
- SNAP [15293208145](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976/artifacts/15293208145)

These runs revalidate the native backend task/G4 contracts at this source revision. They do not close the separate SNAP full-repository task campaign limitation recorded in the M7.4 dossier.

## 5. Explicitly deferred work

M7.5.32 completes the deterministic finding handoff only. It does not yet:
- feed the new handoff into `evaluate_iteration` or any AE-29 repair proposal API;
- quantify a finite candidate set;
- define objective, constraint, cost or uncertainty models;
- rank or select repair candidates;
- produce an AE-29 repair proposal, verification record or post-repair audit;
- materialize a staged repair candidate;
- create a committed after-source or after-graph snapshot; or
- publish a final detached audit dossier.

### Next milestone — M7.5.33: quantified repair candidate-space decision

Following Note 004, the next stage must define a finite typed candidate universe, candidate-generation coverage, exclusions, preconditions/postconditions, hard constraints, criteria, units, scales, weights, cost/uncertainty model and a declared primary decision rule. Hard constraints must be checked before preference scoring; missing values remain unknown; sensitivity analysis must expose fragile rankings. A score is not a probability. If the candidate set is incomplete, the result must say so rather than claiming global optimality. The system must permit `NO_ADMISSIBLE_CANDIDATE`, `CANDIDATE_SET_INCOMPLETE`, `INCOMPARABLE` and `NEEDS_REVIEW`.

### M7.5.34: AE-29 controller consumption

Only after M7.5.33 should AE-29 accept the deterministic AE-32C handoff through a new versioned handoff discriminator/schema. Preserve the existing AE-28 neural handoff v1; do not reuse or mislabel `neural_handoff_sha256`. Bind the repair proposal, verification, post-audit and decision to the M7.5.32 handoff and M7.5.33 decision.

A staged AE-29 candidate is not a committed Git source snapshot. The after-state receives a new AE-32C source/graph identity only after a deliberate Git-tree capture. No automatic commit or merge authority is introduced.

## 6. Limitations

This milestone does not establish:
- semantic truth of the selected AE-32C findings;
- completeness of the bounded AE-29 subset for a future repair;
- a complete candidate universe or optimal repair;
- patch safety or remediation causality;
- atomic Git/filesystem/SQLite snapshots;
- verified remote Git LFS payloads or recursive submodule contents where not scanned;
- trusted publication on stage1;
- ALLOW/DENY, release or production approval.

**Production approval:** `false`.
