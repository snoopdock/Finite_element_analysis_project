# Authoritative decision-ledger records

This directory is reserved for authoritative ledger event files.

**No records are currently provisioned.** Do not add sample approvals,
synthetic test fixtures, private keys, signing credentials, or unverified
workflow artifacts here.

Before the first authoritative record is accepted, the repository must have
verified source-discovery exclusion, packaging exclusion, append-only write
semantics, concurrency handling, signature verification, backup/recovery, and
a narrowly scoped workflow writer.

Records must be immutable by convention and by the ledger writer protocol:
new facts are appended as new events; existing event files are never edited or
deleted by normal ledger operations.
