# AE-32C M7.5.36 — Fail-Closed Approval Verification and After-State Validation

**Disposition:** Implemented and exact-source validated  
**Branch:** `stage1/section-uuids`  
**Predecessor:** M7.5.35 — composition-checked deterministic repair compilation  
**Validated source/test revision:** `c02910712e0093d2eef992ea4386f9ed1a82aeb5`  
**AE-32C source/graph workflow:** [46233215096](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46233215096) — success  
**Validation tests:** 13/13 passed; predecessor controller/compiler tests: 23/23 passed  
**Approval policy:** No production trust root is provisioned by this milestone  
**Authority:** No repair execution, checkout mutation, commit, merge or production approval

## 1. Objective

M7.5.35 emitted a deterministic repair proposal and a predicted in-memory snapshot, but did not verify a trusted approval or independently bind a post-repair audit. M7.5.36 adds two fail-closed boundaries:

1. Verify an approval record against a deployment-pinned policy and separately supplied signer keyring.
2. Reconstruct the proposed after-state from the exact base snapshot and concrete operations, then bind a structurally valid post-repair AE-29 audit report that explicitly marks every targeted finding as resolved or suppressed.

The two checks are distinct. A valid approval signature does not prove the repair is semantically correct. A post-repair audit report does not establish that the auditor runtime is trusted.

## 2. Approval contract

New module: `audit_engine/semantic_audit/ae29/remediation_validation.py`

Schemas:

- `ae29/remediation-approval-policy/v1`
- `ae29/deterministic-repair-approval/v1`

Public API:

- `verify_repair_approval(...)`
- `RemediationValidationError`

The verifier uses HMAC-SHA256. The approval signature covers the canonical approval payload, including:

- approval ID and nonce;
- exact deterministic repair digest;
- exact base snapshot digest;
- exact predicted after-snapshot digest;
- approval policy ID and version;
- signer key ID;
- issue and expiry timestamps.

The separately supplied policy binds signer IDs, validity windows, revocation state, policy version, maximum approval lifetime and algorithm. The verifier checks the supplied policy against `expected_policy_sha256`; the keyring is a separate argument and is not read from the approval record.

The verifier rejects stale proposal digests, policy-digest mismatch, untrusted or revoked signers, missing/weak keys, invalid signatures, mismatched repair/snapshot bindings, invalid time windows, expired approvals and approval IDs already present in the caller-supplied consumed-ID ledger.

### 2.1 Trust boundary and current status

No production signer key, policy digest or protected keyring has been provisioned in this repository. Consequently, a missing policy, keyring or pinned digest returns `NOT_CONFIGURED` and `approval_verified=false`.

The function cannot prove where its arguments originated. A production caller must obtain the keyring from a protected secret store and the expected policy digest from an independently controlled deployment setting. If an untrusted caller can choose the policy, keyring and expected digest together, the cryptographic check does not establish trust. This is an explicit integration responsibility, not something a self-contained proposal can solve.

HMAC is a shared-secret authentication mechanism. It does not provide public-key non-repudiation: every holder of the shared secret can produce a valid MAC. A future deployment that requires asymmetric reviewer signatures should use a separately reviewed public-key signature implementation and key lifecycle.

The consumed-ID check is only as durable as the caller-supplied ledger. Verification does not atomically consume an approval ID, so a future executor must provide durable replay protection and an atomic consume-before-mutation protocol.

Even a cryptographically verified approval returns both `repair_authorized=false` and `repository_mutation_authorized=false`. This milestone does not implement a repair executor.

## 3. Predicted after-state and post-repair audit

Public API:

- `validate_predicted_after_state(...)`

The validator:

1. Verifies the deterministic proposal digest and schema.
2. Requires the exact base snapshot digest.
3. Accepts only bounded `write_file` operations targeting existing, non-protected paths in the bounded snapshot.
4. Checks each before-file digest and canonical base64 content.
5. Reconstructs the resulting `RepositorySnapshot` in memory.
6. Verifies the reconstructed after-snapshot digest against the proposal.
7. Validates the supplied post-repair AE-29 audit report against that reconstructed snapshot.
8. Requires every targeted finding ID to be explicitly present with status `resolved` (suppression is not accepted as repair).

The result binds the repair digest, base and after snapshot digests, post-repair audit digest, auditor metadata and targeted finding dispositions.

### 3.1 What this does not prove

The report's structure and snapshot binding are verified, but the auditor execution identity is not cryptographically authenticated. The caller can supply an audit report with valid internal hashes; those hashes alone do not prove who ran the audit or whether the claimed rules actually executed.

Accordingly, the result records:

- `byte_realization_verified=true`;
- `post_repair_audit_report_structurally_valid=true`;
- `target_findings_explicitly_closed=true`;
- `auditor_execution_identity_trusted=false`;
- `semantic_postconditions_verified=false`.

This is not a complete independent semantic re-audit. A later milestone must bind an authenticated runner identity, rule-set and tool versions, execution record, coverage declaration and test evidence to the exact after-snapshot.

## 4. Tests and workflow

New test module: `tests/semantic_graph/test_ae29_remediation_validation.py`

The tests cover:

1. absent external trust configuration fails closed;
2. valid HMAC verifies without granting mutation authority;
3. unpinned policy is rejected;
4. signature tampering is rejected;
5. approval binding to repair and both snapshots;
6. revoked signer rejection;
7. expired approval rejection;
8. consumed approval ID rejection;
9. predicted after-state reconstruction and post-audit binding;
10. open target finding rejection;
11. proposal tampering rejection;
12. stale base snapshot rejection;\n13. suppressed findings are not treated as repaired.

The AE-32C source/graph workflow adds this test module alongside the M7.5.34/M7.5.35 controller and compiler tests. At exact source/test revision `c02910712e0093d2eef992ea4386f9ed1a82aeb5`, all 13 M7.5.36 tests passed, the existing 23 controller/compiler tests passed, and the complete source/graph workflow succeeded.

## 5. Explicit non-authorities

M7.5.36 does not:

- provision production secrets or trust policy;
- establish the provenance of policy/keyring arguments by itself;
- provide asymmetric signatures or non-repudiation;
- persist or atomically consume approval nonces;
- authenticate the post-repair auditor runtime;
- prove semantic correctness of the repaired program or configuration;
- execute repair operations or mutate a checkout;
- authorize commit, merge, release or production use.

## 6. Next gate

Before any mutation-capable milestone, deployment owners must provision and pin the trust policy and keyring outside the repository, decide whether shared-secret HMAC is acceptable, and provide durable atomic approval consumption. A separately trusted validation runner must then execute repository-specific tests and a complete post-repair audit against the exact predicted after-snapshot, publishing authenticated execution evidence. Mutation remains disabled until those gates are independently verified.
