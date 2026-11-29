# AE-32C M7.5.35 — Composition-Checked Deterministic Repair Compilation

**Disposition:** Implemented and exact-source validated  
**Branch:** `stage1/section-uuids`  
**Validated source/test revision:** `3a741ff2df36dd8436b6f0f590ae036353959dcb`  
**AE-32C source/graph workflow:** [46225994406](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46225994406) — success  
**Five-backend E.8.5/E.8.8 conformance:** [46225994392](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46225994392) — success; NetworkX, SciPy, python-igraph, graph-tool, SNAP and aggregate summary passed  
**Controller/compiler suite:** 23/23 tests passed in the source/graph workflow  
**Schemas:**
- `ae29/action-composition-receipt/v1`
- `ae29/deterministic-repair-proposal/v1`

**Authority:** Proposal only. No approval, checkout mutation, commit, merge, release or production approval.

## 1. Purpose and source-derived requirements

M7.5.34 stopped after selecting a candidate within a declared candidate set. M7.5.35 begins the next transformation:

`abstract action manifest → independently replayed composition → concrete snapshot-bound repair proposal`

Note 004 requires composition-aware validation because individually safe actions can conflict when composed. It also requires exact source-snapshot binding, explicit approval and verification before commit. Note 005 requires solver/certificate identity to bind to the exact formal instance and separates formalization validity, solver-result validity, source-realization validity and postcondition validity.

This milestone implements the composition and source-realization proposal boundary. It does not claim that the action catalogue is complete or that the generated candidate set is globally complete.

## 2. New implementation

File: `audit_engine/semantic_audit/ae29/remediation_compiler.py`

Public API, exported through `audit_engine.semantic_audit.ae29`:

- `execute_action_composition(...)`
- `verify_action_composition(...)`
- `compile_deterministic_repair(...)`
- `verify_deterministic_repair_proposal(...)`
- `RemediationCompilationError`
- `BYTE_REPLACE_OPERATOR`
- `REMEDIATION_COMPOSITION_SCHEMA`
- `DETERMINISTIC_REPAIR_SCHEMA`

### 2.1 Explicit operator support

The first registered concrete operator is:

`replace-bytes-span/v1`

It accepts exactly one repository-relative target path and a bounded byte-span replacement declaration:

- byte offset;
- canonical base64 expected old bytes;
- canonical base64 replacement bytes;
- exact before-file SHA-256;
- exact expected after-file SHA-256;
- one file-digest precondition;
- one file-digest postcondition.

The executor rejects a mismatched pre-image digest, an unexpected byte span, a wrong post-image digest, a no-op, a malformed encoding, a missing target and protected paths.

Other operator IDs are rejected. In particular, the existing illustrative `replace-config-value` action is not silently interpreted as YAML or assigned undocumented semantics. A YAML-aware operator needs its own parser/version contract, duplicate-key policy, encoding policy, round-trip rules and semantic tests before it can be registered.

### 2.2 Composition checker

The checker applies the declared action sequence to a detached `RepositorySnapshot`, in order. Each action's precondition is evaluated against the intermediate state produced by preceding actions. Each postcondition is checked against the resulting state.

The receipt binds:

- checker ID and version;
- input snapshot digest;
- action-manifest digest;
- ordered per-action before/after digests;
- precondition and postcondition results;
- output snapshot digest;
- changed-file digest pairs;
- explicit non-mutation authority.

The receipt verifier uses a separate replay path and reconstructs the state transitions without calling the executor's action-application function. This is implementation-level replay diversity, not a separate process, separately maintained codebase or independent third-party implementation. Shared runtime, canonicalization and Python execution remain in the trusted computing base.

### 2.3 Deterministic repair proposal

The compiler first re-verifies the M7.5.34 intake against the original source manifest, graph manifest, snapshot, handoff, audit projection, candidate space and decision. It then replays the selected action sequence and emits a distinct schema:

`ae29/deterministic-repair-proposal/v1`

The proposal binds:

- M7.5.32 handoff digest and source/graph/finding-ledger identities;
- M7.5.33 candidate-space and decision digests;
- M7.5.34 intake digest;
- selected candidate and target finding IDs;
- exact base snapshot digest;
- concrete `write_file` operations with before digest, canonical content and after digest;
- composition receipt digest and checker identity;
- expected after-snapshot digest;
- explicit approval and authority state.

It does not set or overload `neural_handoff_sha256`. The existing AE-28 `ae29/repair-proposal/v1` contract remains unchanged.

The compiler returns a new immutable in-memory `RepositorySnapshot` as a predicted after-state. It does not write to the filesystem or authoritative checkout. The concrete operations are proposal content, not executed mutations.

## 3. Approval is intentionally not implemented as a caller assertion

A search of tracked repository source found no declared trusted signer key, approval policy ID, or deterministic-remediation approval trust store. This source search does not inspect GitHub Environment settings or private repository secrets. The existing live-evaluation documentation discusses GitHub Environment required reviewers as an optional workflow boundary; that is not, by itself, a signed approval record bound to a particular repair proposal.

A boolean, arbitrary public key supplied alongside the approval, or self-asserted reviewer name would not establish trusted approval. The proposal therefore records:

- `approval.status = NOT_CONFIGURED`;
- null approval policy, trusted signer key and approval-record digest;
- `status = COMPILED_AWAITING_TRUSTED_APPROVAL_POLICY`;
- repair, repository mutation, commit/merge and production authority all false.

A later approval milestone must first provision a trust root outside the proposal submitter's control, define signer identity and key rotation/revocation, bind approval to the exact repair digest and base snapshot, and define expiry/replay protection. Until that configuration exists, no approval verification or repair authorization is possible. M7.5.35 does not invent a trust anchor.

## 4. Tests

The 12 compiler tests are added to `tests/semantic_graph/test_ae29_remediation_controller.py` and run by the existing AE-32C source/graph workflow. Together with the 11 M7.5.34 intake tests, the workflow executed 23 tests. They cover:

1. successful byte-span composition and postcondition checking;
2. action-manifest digest mismatch;
3. unsupported operator rejection;
4. wrong before-file digest;
5. wrong after-file digest;
6. sequential actions evaluated against intermediate state;
7. composition receipt tampering;
8. compilation into the distinct deterministic repair schema;
9. proposal replay from primary source/handoff/decision inputs;
10. repair-proposal tampering;
11. explicit absence of approval and mutation authority;
12. protected-path rejection.

The existing M7.5.34 handoff and decision tests remain in the same test module. At exact revision `3a741ff2df36dd8436b6f0f590ae036353959dcb`, all 23 tests passed; the complete AE-32C source/graph workflow succeeded, and the five-backend conformance workflow plus aggregate summary succeeded.

## 5. Explicit limitations

M7.5.35 does not establish:

- a complete typed action catalogue or repository-specific generator;
- YAML, TOML, Python AST or other semantic rewrite operators;
- conflict resolution for arbitrary operators beyond ordered byte-span replay;
- independent implementation diversity or process isolation for the composition checker;
- a configured trusted human-approval policy or signature verification;
- actual filesystem or Git checkout mutation;
- independent semantic re-audit of the predicted after-state;
- Git-tree after-state identity, commit, merge or production approval.

The byte-span operator proves only the declared byte transformation and digest-bound pre/postconditions. It does not prove that the resulting program/configuration is semantically correct. The audit engine must run the appropriate independent validators and post-repair audit before any later acceptance decision.

## 6. Next milestone — M7.5.36

M7.5.36 should provision and verify the trusted approval contract, then add independent after-state validation and post-repair audit binding. It must not authorize mutation until the approval record is cryptographically bound to the exact proposal digest, base snapshot and policy version, and the after-state verification has an explicit trusted execution identity.

**Production approval:** `false`.
