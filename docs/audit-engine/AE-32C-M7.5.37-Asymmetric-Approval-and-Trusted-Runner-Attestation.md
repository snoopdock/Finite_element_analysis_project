# AE-32C M7.5.37 — Asymmetric Approval, Atomic Consumption and Trusted Runner Attestation

**Disposition:** Implemented and exact-source validated  
**Branch:** `stage1/section-uuids`  
**Validated source/test revision:** `a12971d32fb3213a16ce63f46ca215cb5d79e55c`  
**AE-32C source/graph workflow:** [46235242014](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46235242014) — success  
**M7.5.37 tests:** 16/16 passed; M7.5.36 tests: 13/13 passed; M7.5.34/M7.5.35 controller/compiler tests: 23/23 passed  
**Five-backend conformance:** [46235136716](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46235136716) — success on source revision `495faba0cb5c826e87064dacb39eda5a3c526878`
**Predecessor:** M7.5.36 — fail-closed approval verification and predicted after-state validation  
**Authority:** No repair execution, checkout mutation, commit, merge or production approval

## 1. Objective

M7.5.36 established proposal-bound approval verification and predicted after-state reconstruction, but left two operational gaps:

- approval replay protection depended on a caller-supplied list and was not atomic across concurrent consumers;
- a post-repair audit report could be structurally valid without authenticating the runner that executed tests and audit rules.

M7.5.37 adds:

1. Ed25519 verification for asymmetric repair approvals against an externally pinned policy and public-key set;
2. transactional one-time consumption of approval IDs and nonces in a SQLite ledger;
3. Ed25519 verification of a trusted runner attestation bound to the exact repair, after-state validation, post-repair audit, test evidence, rule registry, source revision and workflow run.

The existing M7.5.36 HMAC verifier remains available for compatibility. The new asymmetric path is the preferred trust model when reviewer identity and separation of signing/verification authority matter.

## 2. Asymmetric repair approval

New public APIs:

- `verify_ed25519_repair_approval(...)`
- `consume_ed25519_repair_approval_once(...)`

Schemas:

- `ae29/remediation-ed25519-approval-policy/v1`
- `ae29/deterministic-repair-ed25519-approval/v1`

The verifier checks:

- policy digest against an independently pinned `expected_policy_sha256`;
- exact policy schema, policy ID/version and Ed25519 algorithm;
- unique signer allowlist entry, signer validity interval and revocation state;
- SHA-256 fingerprint of the separately supplied Ed25519 public key against the fingerprint pinned in the trusted policy;
- canonical approval signature and exact proposal, base-snapshot and after-snapshot bindings;
- approval issue/expiry window and bounded nonce;
- Ed25519 signature using a separately supplied 32-byte public key.

The signature uses a purpose-specific domain prefix so a runner attestation signature cannot be replayed as a repair approval signature. The policy pins each signer's public-key fingerprint; substituting a different key under the same key ID is rejected.

No key or policy is generated or installed by this module. Production trust must be provisioned outside the repository. A public key supplied by the same untrusted caller as the approval is not a trust anchor.

## 3. Atomic one-time approval consumption

The SQLite ledger stores a versioned metadata row plus unique approval IDs and unique nonces, plus the approval-record, repair, base-snapshot, after-snapshot and policy digests and consumption time. An unknown ledger schema version is rejected.

The consume operation:

1. verifies the approval cryptographically;
2. opens an absolute-path regular database file with restrictive file permissions;
3. starts a SQLite `BEGIN IMMEDIATE` transaction;
4. inserts the approval ID and nonce under database uniqueness constraints;
5. commits before returning a consumption receipt.

Concurrent attempts against the same database can have only one successful insert. Duplicate approval IDs or nonce reuse fail closed. The ledger schema is versioned in each receipt.

### 3.1 Persistence requirement

SQLite provides transactional atomicity for consumers using the same database file on a supported filesystem. It does not make an ephemeral GitHub Actions runner directory persistent or shared across independent runners.

A production deployment must provide a durable storage location with the required locking and consistency semantics, backups, access controls and recovery policy. A runner-local temporary file is not a cross-run replay ledger. This milestone does not configure or claim such storage.

A successful consumption receipt still returns:

- `repair_authorized=false`;
- `repository_mutation_authorized=false`;
- `commit_or_merge_authorized=false`.

Consumption reserves the approval ID; it does not execute the approved repair.

## 4. Signed validation-run attestation

New public API:

- `verify_validation_runner_attestation(...)`

Schemas:

- `ae29/validation-runner-policy/v1`
- `ae29/validation-runner-attestation/v1`

The verifier requires a deployment-pinned policy, an allowlisted runner identity, a non-revoked Ed25519 signer, a separately supplied public key whose SHA-256 fingerprint matches the policy, and a valid signature/time window. It also requires independently supplied expected source revision, workflow run ID, runner image digest, test-evidence digest and rule-registry digest; these are compared to the signed attestation rather than trusted from the attestation itself.

The signed attestation binds:

- full source Git revision and GitHub workflow run ID;
- runner image digest;
- deterministic repair digest;
- base and predicted after-snapshot digests;
- post-repair audit digest and M7.5.36 validation receipt digest;
- test-evidence digest and rule-registry digest;
- test, audit, coverage and semantic-postcondition outcomes.

The verifier requires successful tests and audit, `COMPLETE_WITH_DECLARED_EXCLUSIONS` coverage, and a passed semantic-postcondition status. It cross-checks the repair and after-state digests against the M7.5.36 validation receipt before verifying the Ed25519 signature.

The verified receipt distinguishes authenticated runner identity and runner-attested outcomes from mathematical proof:

- `runner_execution_identity_trusted=true`;
- `runner_attested_semantic_postconditions_passed=true`;
- `semantic_correctness_proven=false`;
- `repository_mutation_authorized=false`.

The signature authenticates what the allowlisted runner asserts. It does not prove that the runner image, test suite, audit rules or policy are themselves free of defects. Those must be reviewed and controlled by deployment policy.

## 5. Cryptographic dependency

The project declares `cryptography>=44.0.0,<47.0.0` in both `pyproject.toml` and `requirements.txt` for Ed25519 verification. The AE-32C source workflow installs a pinned `cryptography==45.0.7` runtime for reproducible CI execution.

No private signing key is stored in the repository or CI workflow. Tests generate ephemeral Ed25519 keys and are not production trust configuration.

## 6. Tests and workflow

New test module: `tests/semantic_graph/test_ae29_remediation_trust.py`

Coverage includes:

1. valid signed runner attestation and exact digest binding;
2. runner signature tampering;
3. unpinned runner policy rejection;
4. runner identity mismatch;
5. after-state binding mismatch;
6. incomplete coverage rejection;
7. HMAC approval consumption persistence and replay rejection;
8. concurrent duplicate consumption permits exactly one winner;
9. absolute ledger path and restrictive permission checks;
10. valid Ed25519 approval verification;
11. Ed25519 approval tampering rejection;
12. Ed25519 approval consumption and replay rejection;
13. runner source-revision mismatch against independent run metadata;
14. incompatible approval-ledger schema rejection;
15. approval public-key fingerprint substitution rejection;
16. runner public-key fingerprint substitution rejection.

The AE-32C source/graph workflow runs this test module after the M7.5.36 validation tests. At exact source/test revision `a12971d32fb3213a16ce63f46ca215cb5d79e55c`, all 16 focused M7.5.37 tests passed, the 13 M7.5.36 tests passed, the existing 23 controller/compiler tests passed, and the complete source/graph workflow succeeded. The final graph capture reported 2,208 source units, 2,140 represented units, zero unaccounted units, and `COMPLETE_WITH_DECLARED_EXCLUSIONS` coverage.

### CI correction

The first CI attempt exposed a race in the initial SQLite file creation: simultaneous consumers could both observe a missing file, and one would receive `FileExistsError` before beginning the transaction. The ledger bootstrap now catches that creation race and revalidates the winning file. The final 16-test run includes the concurrent first-consumption test and passed.

## 7. Explicit non-authorities and deployment blockers

M7.5.37 does not:

- provision trusted reviewer or runner keys;
- pin production policy digests in protected deployment configuration;
- configure a durable shared SQLite volume or external transactional database;
- implement key rotation automation, revocation distribution or signer enrollment;
- execute repository tests or audits itself;
- establish that the runner image or test/rule definitions are semantically sound;
- materialize a repair, mutate the checkout, create a commit or merge;
- grant production approval.

Before mutation can be considered, deployment owners must configure trusted public keys and policy digests outside the repository, deploy the ledger on durable shared storage, independently control the runner image and rule/test definitions, and authorize a separate execution service. A future executor must consume the approval atomically before any write, bind the consumed approval to one exact repair and snapshot, and revalidate source freshness immediately before applying anything.

Until then, all APIs remain verification and evidence functions only.
