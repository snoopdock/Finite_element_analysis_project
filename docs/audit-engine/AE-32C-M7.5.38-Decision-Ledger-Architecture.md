# AE-32C M7.5.38 — Decision Ledger Architecture

**Disposition:** A1/A2/A3 validated; A4-P1 structural evidence-bundle validator implemented and CI-validated; privileged writer remains disabled  
**Branch:** stage1/section-uuids  
**Latest implementation commits:** 6eab7c467dc3e0f014aa5883cad228946f6709c2; c77ce161319749d279bf1ad909f1085c5a6aab01; 213f9814cbd09215c301189fc6aadf9bc02eff55; bcf7de9f43a157c8854ce544aa7e4718b0514c64; 96c82815606ad0ea41b2a7a2c08621a44ee8b27c; c80cb8209205176c0d5eb677ca3dc049882d012a  
**A2 conformance:** https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46255577441 — success, 18/18 tests
**A2 validation workflow:** .github/workflows/m7_5_38_a2_git_ledger_conformance.yml  
**Storage direction:** Git-backed append-only event stream; no external database provider assumed  
**Existing reference implementation:** AE-29 SQLite approval-consumption ledger  
**Authority:** Repair execution remains disabled; no production authorization is implied

## 1. Decision

The project uses a single in-repository subsystem at:

audit_engine/decision_ledger/

The implementation, schemas, and authoritative records remain under this directory. A separate ledger branch and an external database provider are not assumed.

This design prioritizes repository-local operation. It accepts weaker administrative separation than an independently administered service. Repository administrators can rewrite repository history; this layout does not claim to prevent that.

## 2. Storage model

The intended authoritative store is a Git-backed append-only event stream. Each event is a separate versioned JSON record. Git commits provide durable history and content addressing; the ledger protocol supplies event validation, digest linkage, unique-ID checks, replay prevention, and conflict handling.

The existing SQLite implementation in audit_engine/semantic_audit/ae29/remediation_trust.py remains unchanged as the local transactional reference. It is not removed or silently reinterpreted as persistent GitHub storage.

A repository folder is a durable versioned record store, not a general-purpose transactional database. It is suitable for low-to-moderate event volume and append-oriented audit evidence, not high-contention transaction workloads.

## 3. M7.5.38-A1 — Source and packaging boundary

**Status: complete and CI-validated.**

Run 46252832110 on stage1/section-uuids completed successfully at revision 455d064e9145569d08f2656cf954f0c23af5a071. The graph manifest reported 2,217 source units, 2,147 represented units, one explicit evidence-inventory exclusion, 69 units outside declared source scope, and zero unaccounted units. The ledger records README remained in source accounting and was explicitly excluded from semantic graph ingestion. Wheel and source-distribution packaging tests passed.

Closeout: docs/audit-engine/AE-32C-M7.5.38-A1-Source-and-Packaging-Boundaries.md.

## 4. M7.5.38-A2 — Git ledger core

**Status: implementation committed and CI-validated.**

### 4.1 Event format and cryptographic integrity

The implementation adds ledger.py and a strict event schema. Each event uses canonical UTF-8 JSON: sorted keys, compact separators, finite JSON numbers only, and one trailing LF.

record_sha256 is SHA-256 over the canonical event body excluding record_sha256 and signatures. Ed25519 signatures cover the domain prefix AE-LEDGER-EVENT-V1 followed by the 32 raw digest bytes. The core verifies signatures against runtime-supplied public keys, signer validity windows, revocation state, and a configured signature quorum. No trust key is embedded or provisioned by this implementation.

The parser rejects duplicate JSON keys, BOMs, invalid UTF-8, noncanonical encodings, unknown envelope or payload fields, unsupported schema versions, invalid identifiers and timestamps, invalid digests, untrusted or revoked signers, expired signer validity, and invalid signatures.

### 4.2 Chain and state reconstruction

Each event is stored as records/{event_id}.json. The predecessor digest forms one linear chain. Verification rejects multiple roots, missing predecessors, forks, cycles, duplicate IDs or digests, and disconnected/orphaned records. Chain order is reconstructed from predecessor digests rather than directory order.

Replay reconstructs approval issuance, consumption, revocation, nonce use, operation IDs, accepted runner-attestation IDs, and trust-policy digest state. Approval IDs and nonces cannot be reused. Consumption requires a previously issued, unrevoked, unexpired approval with matching nonce and approval-record digest. An approval can be consumed once. Operation IDs and accepted attestation IDs cannot be reused.

A snapshot can be checked against an independently retained expected_tip_digest. This checkpoint is necessary to detect deletion of the final event suffix: a self-consistent older snapshot cannot prove that it is the latest one. The Git repository alone does not protect against an administrator who can rewrite the branch.

### 4.3 GitHub Git-object adapter

github_store.py implements the GitLedgerStore boundary. It reads the branch ref, commit tree, and record blobs from Git objects. An append operation:

1. Re-reads the branch and requires the exact expected parent commit.
2. Creates a new blob and a tree based on the exact parent tree.
3. Creates a commit with exactly one parent: the expected commit.
4. Updates the branch with force=false only.
5. Re-reads the authoritative ref and confirms the exact event bytes are present.

A stale parent or rejected non-fast-forward update is a conflict. The caller must reload and rebuild/revalidate; the adapter does not blindly retry. If the network fails during ref update, the adapter re-reads the branch and classifies success only if the exact event bytes are visible. Otherwise it raises an ambiguous-outcome error.

Git blobs, trees, or commits created before a rejected ref update may remain unreachable objects; they are not authoritative ledger events. The in-memory store in tests is a test double, not a production backend.

### 4.4 Structural and behavioral tests

The new conformance test covers canonical digest/signature roundtrip, duplicate JSON keys, noncanonical JSON, digest tampering, unknown signers, invalid signatures, chain forks, one-time approval consumption, duplicate nonce rejection, append idempotency, competing consumers, tail-truncation checkpoint detection, chain ordering, snapshot immutability, JSON Schema validation, GitHub single-parent commit construction, non-force ref update, stale-parent rejection, and timeout-after-ref-update recovery.

The suite passed in GitHub Actions run 46255577441: 18/18. The workflow is read-only, runs compile checks plus the conformance suite on stage1/section-uuids, and has contents: read permission only.

### 4.5 A2 limitations and explicit non-authorities

A2 does not provision trust roots, establish event-specific signer roles, create authoritative records, add a ledger-writer workflow, integrate AE-29 approval consumption, or define backup and restore. The GitHub adapter receives a token at runtime but does not provision or store one. No private key or token is committed.

A valid ledger event records a decision; it does not execute that decision. A2 does not authorize repairs, repository mutation, commits or merges, or production deployment. Repair execution remains disabled.

## 5. Remaining implementation sequence

### M7.5.38-A3 — Approval-consumption conformance

**Implementation committed and CI-validated.** Runs [46261010794](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46261010794) and [46261239180](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46261239180) passed. See [A3 implementation record](AE-32C-M7.5.38-A3-Git-Approval-Consumption.md).

- Added a Git-backed AE-29 approval path while retaining the SQLite implementation and public API.
- The adapter verifies the signed approval internally before recording issuance; it does not trust a caller-supplied verification claim.
- Consumption requires a matching issuance event and binds approval ID, nonce, signed-record digest, and operation ID.
- Added tests for persistence across reopened store instances, same-operation recovery, replay rejection, and exactly-one-winner CAS concurrency.
- The concurrency and persistence tests use a test store; live GitHub workflow concurrency and actual ledger writes remain unproven.
- Repair execution and repository mutation remain disabled.

### M7.5.38-A4 — Evidence validation and controlled writer

**A4-P1 structural validator implemented and CI-validated** in run [46261239216](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46261239216): 11 tests passed. It enforces a closed canonical bundle envelope, strict workflow-event/status fields, exact artifact name/size/digest matching, and bounded input sizes. Its result is explicitly `STRUCTURALLY_VALID_UNTRUSTED`; it does not authenticate GitHub run metadata, signer authority, policy roots, runner identity, or ledger state.

Remaining A4 work:
- independently retrieve and authenticate run metadata and immutable artifacts;
- validate trust roots, signer roles, approval state, expiry and revocation from external trust inputs;
- implement a privileged writer only after the pre-activation review in [A4 preflight](AE-32C-M7.5.38-A4-Writer-Readiness-Preflight.md);
- keep ordinary source and test workflows read-only;
- use non-force expected-tip writes and explicit ambiguous-outcome recovery;
- keep private signing keys out of jobs executing repository-controlled code;
- provide no repair-execution capability.

### M7.5.38-A5 — Independent evidence and deployment review

- Connect accepted runner attestations to the ledger.
- Verify trust roots and policy digests from outside untrusted repository input.
- Review branch protections, administrator bypass, backups, and recovery.
- Record residual risks explicitly.

## 6. Acceptance criteria

M7.5.38 is not complete until tests demonstrate schema and canonical-digest correctness; append-only behavior; detection of edited, deleted, reordered, forked, and orphaned records; unique approval IDs and nonces; exactly one successful concurrent consumption; safe conflict reload and retry; idempotent recovery after ambiguous network outcomes; source-graph and packaging boundaries; least-privilege workflow permissions; no signing-secret exposure to untrusted jobs; and backup/restore integrity.

Passing unit tests alone does not establish production authorization. Actual trusted keys, policy roots, workflow permissions, runner identity, and recovery controls must be provisioned and independently checked.
