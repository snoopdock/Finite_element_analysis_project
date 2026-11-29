# Audit-engine decision ledger

## Status

**Architecture selected; implementation not yet enabled.**

The decision ledger is located entirely inside `audit_engine/decision_ledger/`.
Both its implementation and its authoritative record files are intended to
remain in this directory on `stage1/section-uuids`. No separate ledger branch
or external database service is assumed by this design.

This package is the future persistence boundary for AE-29 approval consumption,
revocation state, and accepted runner-attestation references. It is not yet a
working database and must not be used to authorize an operation.

## Intended layout

```text
audit_engine/decision_ledger/
├── __init__.py
├── README.md
├── schemas/
│   └── ledger-event-v1.schema.json
└── records/
    └── README.md
```

The implementation modules and tests will be added only after the storage
contract and repository-ingestion exclusions have been verified.

## Record model

The ledger will be an append-only event stream. Planned event categories are:

- `approval_issued`
- `approval_consumed`
- `approval_revoked`
- `runner_attestation_accepted`
- `trust_policy_changed`

Records are not edited in place to change their meaning. A later event records
consumption, revocation, supersession, or correction while retaining the
original event.

Each event will carry a unique event ID, event type, UTC timestamp, actor
identity, payload, previous-record digest, and its own SHA-256 digest. Signed
approval and runner evidence will retain their original signature envelopes;
a ledger digest is not a substitute for an approval or runner signature.

## Git-backed persistence contract

The intended authoritative store is the Git history containing this directory.
A ledger write must:

1. Read and validate the current ledger state at a specific commit.
2. Construct a new event without rewriting earlier events.
3. Validate schema, identifiers, digest linkage, signatures, policy and state
   transitions.
4. Create a commit whose parent is the exact ledger tip that was read.
5. Advance the branch only with a non-force fast-forward update.
6. Treat a rejected non-fast-forward update as a concurrency conflict: reload,
   revalidate, and retry from the new tip. Never blindly retry the old commit.
7. Return success only after the authoritative branch update is confirmed.

Two competing writes based on the same parent must not both be reported as
committed. The losing writer must reload the ledger and re-evaluate the
operation; this is essential for one-time approval consumption.

The implementation must fail closed on malformed history, duplicate IDs,
duplicate nonces, broken digest links, unsupported schema versions, missing
signatures, revoked or expired keys, and ambiguous branch-update outcomes.

## Required repository boundaries

Because records are inside the source tree, the following are mandatory before
authoritative records are written:

- Source/graph discovery must exclude `audit_engine/decision_ledger/records/`
  from source-unit ingestion while still auditing the ledger implementation
  and its schemas.
- Source snapshot manifests must classify ledger records separately from
  executable source and must not silently omit them from repository accounting.
- Python packaging must exclude operational records from wheels and source
  distributions.
- Test fixtures and synthetic keys must live under tests, never in the
  authoritative records directory.
- No private signing keys, tokens, credentials, or secret material may be
  committed here.
- Ordinary source workflows must not gain ledger-write authority merely because
  they can modify source files. The eventual writer workflow must be narrowly
  scoped and validate its input independently.

A folder boundary does not create GitHub path-level access control. Repository
branch permissions and workflow permissions apply at broader scopes. The
design therefore does **not** claim that this layout provides independent
administrative control or production-grade immutability against repository
administrators.

## Relationship to the existing SQLite implementation

The existing AE-29 SQLite consumption implementation remains unchanged and
continues to serve as the local transactional reference implementation.

The Git-backed store must conform to the same externally observable safety
properties: unique approval-ID consumption, unique nonce consumption,
durability across independent workflow runs, and exactly one successful
consumer under concurrent attempts. The Git implementation must not be treated
as equivalent merely because it writes JSON files or commits.

No migration or replacement of the SQLite API is authorized by this scaffold.

## Non-authorities

This package does not itself grant repair execution, repository mutation,
commit, merge, publication, or production authorization. A valid ledger event
records a decision; it does not execute that decision.
