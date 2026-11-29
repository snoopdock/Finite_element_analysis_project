# Audit-engine decision ledger

## Status

**M7.5.38-A2 core implemented and CI-validated; A3 Git-backed AE-29 approval adapter committed with conformance pending.** The read-only conformance run passed 18/18 tests: https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46255577441 The package provides a strict event-integrity core and a GitHub Git-object adapter. The A3 adapter adds Git-backed issuance/consumption alongside SQLite; its conformance workflow result is pending. No privileged ledger-writer workflow or production trust roots are provisioned.

The subsystem remains under `audit_engine/decision_ledger/` on `stage1/section-uuids`. No separate ledger branch or external database provider is assumed. The existing AE-29 SQLite implementation remains unchanged and is not silently replaced.

## Layout

```
audit_engine/decision_ledger/
├── __init__.py
├── README.md
├── ledger.py
├── github_store.py
├── schemas/
│   └── ledger-event-v1.schema.json
└── records/
    └── README.md
```

## Event integrity contract

Each event is a canonical UTF-8 JSON document with sorted keys, compact separators, finite JSON numbers only, and one trailing LF. The event digest is SHA-256 over the canonical event body excluding `record_sha256` and `signatures`. Ed25519 signatures cover the domain prefix `AE-LEDGER-EVENT-V1\\0` followed by the 32 raw digest bytes. Signatures are verified against externally supplied public keys with validity windows and revocation state. The core requires a configured signature quorum; no default or embedded trust key exists.

The parser rejects duplicate JSON keys, BOMs, invalid UTF-8, noncanonical encodings, unknown envelope or payload fields, unsupported schema versions, invalid identifiers and timestamps, invalid digests, untrusted/revoked/expired signers, and invalid signatures.

## Chain and state model

Each event is stored as `records/{event_id}.json`. The predecessor digest forms one linear chain. Verification rejects multiple roots, missing predecessors, forks, cycles, duplicate IDs/digests, and disconnected/orphaned records. The chain order is reconstructed from predecessor digests, not directory or filename ordering.

Replay reconstructs approval issuance, consumption, revocation, nonce use, operation IDs, accepted runner-attestation IDs, and trust-policy digest state. Approval IDs and nonces cannot be reused; consumption requires a previously issued, unrevoked, unexpired approval with matching nonce and approval-record digest. Consumption is one-time. Reusing an operation ID or accepted attestation ID is rejected.

A snapshot may optionally be checked against an independently retained `expected_tip_digest`. This is important: a self-consistent snapshot cannot detect deletion of its final suffix unless a previously trusted tip checkpoint exists outside that snapshot. Git repository administrators can rewrite history; the repository-local design does not defeat that administrative capability.

## GitHub storage adapter

`GitHubGitStore` reads the branch ref, commit tree, and ledger blobs from Git objects. For append it:

1. Re-reads the branch and requires the exact expected parent commit.
2. Creates a new blob and a tree based on the exact parent tree.
3. Creates a commit with exactly one parent: the expected commit.
4. Updates the branch with `force: false` only.
5. Re-reads the authoritative ref and confirms the exact event bytes are present.

A stale parent or non-fast-forward update is a conflict. The caller must reload and rebuild/revalidate the event; the adapter does not blindly retry. If the network fails during ref update, the adapter re-reads the branch and classifies success only if the exact event bytes are visible. Otherwise it raises an ambiguous-outcome error. Git blobs/trees/commits created before a rejected ref update may remain unreachable objects; they are not authoritative ledger events.

The in-memory store used in tests is only a test double. It is not a production backend.

## Authority boundary

The core records and validates decisions. It does not execute repairs, modify repository source, authorize commits/merges, or establish production authorization. The GitHub adapter's token must be supplied by a future narrowly scoped workflow; no token or private key is stored in this package. The adapter does not provision trust roots or enforce event-specific signer roles. Those are deployment/trust-policy responsibilities and remain unprovisioned.

A3 adds an opt-in Git-backed AE-29 approval path while retaining SQLite; see docs/audit-engine/AE-32C-M7.5.38-A3-Git-Approval-Consumption.md. It also does not create authoritative records, add a writer workflow, or define backup/restore. Repair execution remains disabled.
