# AE-32C M7.5.38 — Decision Ledger Architecture

**Disposition:** Architecture selected; structural scaffold committed; runtime implementation and validation pending  
**Branch:** `stage1/section-uuids`  
**Starting revision:** `84ef4d1cbb8e5242f00dc5c5c38a937349153d66`  
**Selected layout:** All ledger implementation, schemas, and authoritative records under `audit_engine/decision_ledger/`  
**Storage direction:** Git-backed append-only event stream; no external database provider assumed  
**Existing reference implementation:** AE-29 SQLite approval-consumption ledger  
**Authority:** No repair execution, repository mutation by the audit engine, commit/merge authorization, or production authorization

## 1. Decision

The project will use a single in-repository subsystem at:

`audit_engine/decision_ledger/`

The implementation, schemas, and authoritative records will all be organized below this directory. A separate ledger branch is not part of the selected design.

This decision prioritizes repository-local operation and direct integration with the audit engine. It deliberately accepts a weaker administrative separation than a separately protected branch or independently administered service. That limitation must remain visible in all status and authorization reporting.

## 2. Why this layout

The ledger is an audit-engine subsystem: it records approvals, consumption, revocations, policy changes, and accepted validation evidence. Co-location gives the engine a single package boundary for record schemas, storage behavior, validation, and recovery.

The records are operational data, not ordinary source code. Their physical co-location therefore creates obligations for source discovery, graph capture, packaging, testing, and workflow permissions.

## 3. Storage model

The proposed authoritative store is a Git-backed append-only event stream. Each event is a separate versioned JSON record. Git commits provide durable history and content addressing; the ledger protocol must supply event validation, digest linkage, unique-ID checks, replay prevention, and conflict handling.

A writer must build a commit on the exact ledger tip it read and advance the target ref without force. A non-fast-forward rejection is a concurrency conflict, not a transient success: the writer must reload and revalidate before retrying. The implementation must prove that concurrent attempts to consume one approval produce exactly one accepted consumption event.

The existing SQLite implementation in `audit_engine/semantic_audit/ae29/remediation_trust.py` is retained as the local transactional reference. It is not removed or silently reinterpreted as persistent GitHub storage.

## 4. Required isolation controls

Before records become authoritative:

1. Exclude `audit_engine/decision_ledger/records/` from source-unit ingestion, while continuing to audit the ledger implementation and schemas.
2. Keep operational records out of Python wheels and source distributions.
3. Keep test fixtures and generated keys outside the records directory.
4. Validate all event schemas, IDs, digest links, event transitions, signatures, signer validity, and revocation state before accepting a write.
5. Give ledger-write permission only to the designated writer workflow; ordinary audit/test workflows must be read-only.
6. Never expose private signing keys to jobs that execute repository-controlled or otherwise untrusted code.
7. Define backup, recovery, corruption detection, and restore verification.
8. Treat repository-administrator ability to rewrite history as a residual trust risk. This layout does not provide an independent administrative trust domain.

## 5. Implementation sequence

### M7.5.38-A1 — Structural and ingestion boundary
- Establish package and record directories.
- Audit source discovery, graph capture, snapshot manifests, and package build configuration.
- Add tests proving records are excluded from source-unit ingestion but remain included in repository accounting.
- Add packaging tests proving records are not shipped in Python distributions.

### M7.5.38-A2 — Git ledger core
- Define canonical serialization and digest computation.
- Implement strict event parsing and schema validation.
- Implement append-only event creation and chain verification.
- Implement Git object/commit/ref operations behind a narrow storage interface.
- Fail closed on malformed history, duplicate IDs/nonces, unsupported schemas, and branch-update conflicts.

### M7.5.38-A3 — Approval-consumption conformance
- Adapt the AE-29 approval-consumption interface to the Git-backed store without removing SQLite.
- Prove exactly-one-winner behavior under concurrent consumption.
- Prove replay rejection after independent workflow runs.
- Prove recovery does not resurrect consumed approvals.

### M7.5.38-A4 — Workflow integration
- Add a dedicated manual/controlled ledger-writer workflow.
- Keep ordinary source and test workflows read-only.
- Validate all submitted evidence independently before writing.
- Use least-privilege token permissions and serialize or conflict-check writes.
- Do not provide any repair-execution capability.

### M7.5.38-A5 — Independent evidence and deployment review
- Connect accepted runner attestations to the ledger.
- Verify trust roots and policy digests from outside untrusted repository input.
- Review branch protections, administrator bypass, backups, and recovery.
- Record residual risks explicitly.

## 6. Acceptance criteria

M7.5.38 is not complete until tests demonstrate:

- schema and canonical-digest correctness, including malformed and ambiguous inputs;
- append-only behavior and detection of edited, deleted, reordered, or forked records;
- unique approval IDs and nonces across workflow runs;
- exactly one successful concurrent consumption;
- safe conflict reload and retry;
- no replay after workflow restart or ledger recovery;
- source graph exclusion without loss of repository accounting;
- packaging exclusion;
- least-privilege workflow write permissions;
- no signing secret exposure to untrusted jobs;
- backup and restore integrity.

Passing unit tests alone does not establish production authorization. Actual trusted keys, policy roots, workflow permissions, runner identity, and recovery controls must be provisioned and independently checked.

## 7. Current status and non-authorities

This commit establishes only the selected directory layout, a provisional event-envelope schema, and the architecture contract. It does not implement Git-backed reads or writes, configure a workflow, provision trust anchors, or create authoritative records.

The existing AE-29 SQLite code remains unchanged. No private keys or secrets are added. Repair execution remains disabled.
