# AE-32C M7.5.38 — Decision Ledger Architecture

**Disposition:** A1 source/packaging boundary validated; A2 Git-ledger core is the active next stage  
**Branch:** `stage1/section-uuids`  
**Validated A1 revision:** `455d064e9145569d08f2656cf954f0c23af5a071`  
**A1 workflow:** [Run 46252832110](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46252832110) — success  
**Selected layout:** All ledger implementation, schemas, and authoritative records under `audit_engine/decision_ledger/`  
**Storage direction:** Git-backed append-only event stream; no external database provider assumed  
**Existing reference implementation:** AE-29 SQLite approval-consumption ledger  
**Authority:** Repair execution remains disabled; no production authorization is implied

## 1. Decision

The project will use a single in-repository subsystem at:

`audit_engine/decision_ledger/`

The implementation, schemas, and authoritative records will all be organized below this directory. A separate ledger branch is not part of the selected design.

This decision prioritizes repository-local operation and direct integration with the audit engine. It deliberately accepts a weaker administrative separation than a separately protected branch or independently administered service. That limitation must remain visible in all status and authorization reporting.

## 2. Why this layout

The ledger is an audit-engine subsystem: it records approvals, consumption, revocations, policy changes, and accepted validation evidence. Co-location gives the engine a single package boundary for record schemas, storage behavior, validation, and recovery.

The records are operational data, not ordinary source code. Their physical co-location therefore creates obligations for source discovery, graph capture, snapshot manifests, packaging, testing, and workflow permissions.

## 3. Storage model

The authoritative store is intended to be a Git-backed append-only event stream. Each event is a separate versioned JSON record. Git commits provide durable history and content addressing; the ledger protocol must supply event validation, digest linkage, unique-ID checks, replay prevention, and conflict handling.

The existing SQLite implementation in `audit_engine/semantic_audit/ae29/remediation_trust.py` is retained as the local transactional reference. It is not removed or silently reinterpreted as persistent GitHub storage.

A repository folder is a durable versioned record store, but not a general-purpose transactional database. Its concurrency guarantee must come from a compare-and-swap-style Git ref update and a strict retry protocol. It is appropriate for low-to-moderate event volume and append-oriented audit evidence, not high-contention transaction workloads.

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

**Status: complete and CI-validated.**

Run 46252832110 on `stage1/section-uuids` completed successfully at revision `455d064e9145569d08f2656cf954f0c23af5a071`. The published graph manifest reports 2,217 source units, 2,147 represented units, one explicit evidence-inventory exclusion, 69 units outside declared source scope, and zero unaccounted units. The ledger records README is retained in source accounting and explicitly excluded from semantic graph ingestion. Wheel and source-distribution packaging tests passed. The closeout evidence is recorded in `AE-32C-M7.5.38-A1-Source-and-Packaging-Boundaries.md`.

### M7.5.38-A2 — Git ledger core

**Status: next implementation stage; not yet implemented.**

A2 must implement the following transaction protocol:

1. Read the target ref and pin the exact tip commit SHA.
2. Read the ledger event files from that commit's tree, not from a mutable worktree.
3. Parse every event strictly; reject duplicate JSON keys, unknown fields, unsupported schema versions, invalid timestamps, invalid identifiers, and noncanonical encodings.
4. Verify each event digest and the complete predecessor chain. Detect missing predecessors, duplicate event IDs, forks, cycles, reordered records, and orphaned events.
5. Reconstruct approval and nonce state from the verified event history. An approval may be consumed once; an approval ID or nonce may never be reused. Revoked, expired, or already-consumed approvals cannot be consumed.
6. Construct a new event whose predecessor digest is the verified ledger tip. Canonical serialization and digest computation must be deterministic.
7. Create the event blob, a tree based on the exact read tree, and a commit whose sole parent is the exact read tip.
8. Advance the ledger ref without force. A non-fast-forward rejection is a concurrency conflict and must not be reported as success.
9. On conflict, reload the new authoritative tip and re-run all policy/state checks. Do not blindly retry the old event or commit.
10. Return success only after confirming that the authoritative ref contains the committed event and that the resulting ledger replays successfully.

**Concurrency invariant:** Two consumers built against the same parent commit cannot both be accepted as the winning update. Git's non-fast-forward ref update rejects the losing sibling commit. The loser must reload and re-evaluate; if the approval was consumed by the winner, the retry must fail as already consumed.

**Idempotency invariant:** A retry with the same operation identity must return the already-committed outcome only after proving that the exact event is present in the authoritative history and matches the requested operation. A matching event ID with different content is a hard conflict.

**Storage interface:** Event validation and state-transition logic must be independent of GitHub API details. A narrow storage interface should expose an immutable ledger snapshot and an append operation conditioned on the exact expected parent commit. The GitHub implementation may use Git database objects and ref APIs; an in-memory fake is test-only and cannot be treated as persistent storage.

**Failure semantics:** Network timeout after a ref update is an ambiguous outcome, not an automatic failure or success. The writer must re-read the ref and search for the exact event before deciding whether to retry. Force updates, history rewriting, and deletion/replacement of prior records are prohibited.

### M7.5.38-A3 — Approval-consumption conformance

- Adapt the AE-29 approval-consumption interface to the Git-backed store without removing SQLite.
- Prove exactly-one-winner behavior under concurrent consumption.
- Prove replay rejection after independent workflow runs.
- Prove recovery does not resurrect consumed approvals.
- Preserve the existing AE-29 external behavior and authority flags.

### M7.5.38-A4 — Workflow integration

- Add a dedicated manual/controlled ledger-writer workflow.
- Keep ordinary source and test workflows read-only.
- Validate all submitted evidence independently before writing.
- Use least-privilege token permissions and conflict-aware writes.
- Do not provide any repair-execution capability.
- Do not expose signing private keys to repository-controlled test or audit code.

### M7.5.38-A5 — Independent evidence and deployment review

- Connect accepted runner attestations to the ledger.
- Verify trust roots and policy digests from outside untrusted repository input.
- Review branch protections, administrator bypass, backups, and recovery.
- Record residual risks explicitly.

## 6. Acceptance criteria

M7.5.38 is not complete until tests demonstrate:

- schema and canonical-digest correctness, including malformed and ambiguous inputs;
- append-only behavior and detection of edited, deleted, reordered, forked, and orphaned records;
- unique approval IDs and nonces across workflow runs;
- exactly one successful concurrent consumption;
- safe conflict reload and retry;
- idempotent recovery after ambiguous network outcomes;
- no replay after workflow restart or ledger recovery;
- source graph exclusion without loss of repository accounting;
- packaging exclusion;
- least-privilege workflow write permissions;
- no signing secret exposure to untrusted jobs;
- backup and restore integrity.

Tests must inspect both the resulting state and the transition behavior. A happy-path append test is insufficient.

## 7. Non-authorities and limitations

This architecture does not make repository administrators cryptographically unable to rewrite Git history. Git-backed storage is not equivalent to an independently administered transactional database or trust service. Branch protection, token scope, workflow review, and administrative controls remain relevant.

A valid ledger event records a decision; it does not execute that decision. Passing A1 or A2 tests does not authorize repair execution, repository mutation, commit/merge, or production deployment.

The existing AE-29 SQLite code remains unchanged until A3 conformance is proven. No private keys or secrets are committed. No authoritative ledger records are created during A1/A2. Repair execution remains disabled.
