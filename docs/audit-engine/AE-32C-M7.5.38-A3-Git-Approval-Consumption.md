# AE-32C M7.5.38-A3 — Git-backed AE-29 Approval Consumption

**Branch:** `stage1/section-uuids`  
**Implementation status:** committed and CI-validated — A3 run 46261239180 passed on commit c80cb8209205176c0d5eb677ca3dc049882d012a  
**Scope:** approval issuance and one-time consumption only  
**Authority:** repair execution, repository mutation, commit, and merge authorization remain disabled

## 1. Purpose

A3 adds a Git-backed approval path alongside the existing AE-29 SQLite implementation. It does not remove, replace, or silently reinterpret SQLite. The existing `consume_ed25519_repair_approval_once` API remains available with its existing SQLite transaction semantics.

The new adapter is in `audit_engine/semantic_audit/ae29/git_approval.py` and is exported from the AE-29 package.

## 2. Issuance boundary

`append_verified_approval_issue_git` accepts the repair proposal, signed approval record, pinned approval policy, trusted public keys, and verification time. It calls the existing `verify_ed25519_repair_approval` implementation itself before creating an `approval_issued` ledger event.

The event binds:
- approval ID and nonce;
- digest of the complete signed approval record;
- repair, base-snapshot, and after-snapshot digests;
- pinned approval-policy digest; and
- approval expiry.

A caller-supplied dictionary claiming that an approval was verified is not accepted as the trust boundary. The cryptographic verifier is invoked inside the adapter.

## 3. Consumption boundary

`consume_ed25519_repair_approval_once_git` first re-verifies the signed AE-29 approval. It then verifies the current complete ledger snapshot and requires a matching prior issuance event. The issuance event must match the approval ID, nonce, signed-record digest, repair/snapshot bindings, and policy digest.

The consumption event binds approval ID, nonce, signed-record digest, and a unique operation ID. Its predecessor is the verified current ledger tip. The append protocol requires the exact expected Git commit and relies on a non-force fast-forward ref update. A stale writer receives a conflict; the adapter does not silently rebuild or retry a different decision.

The returned receipt preserves the AE-29 authority flags and additionally identifies the ledger event and commit. Receipt reconstruction after a retry uses the immutable issuance event and consumption event rather than trusting caller-supplied fields.

## 4. Replay, recovery, and concurrency behavior

The A3 conformance tests cover:
- issuance and consumption binding to the exact approval-record digest;
- persistence after opening a second store instance over the same durable state;
- recovery of the same operation without a second append;
- rejection of a new operation attempting to consume an already-consumed approval;
- exactly one winner when two consumers race against the same expected commit;
- approval-issuance timestamp equality with the verifier's evaluation time;
- preservation of the existing SQLite approval-consumption API.

Most A3 state-transition tests replace the verifier with a controlled test double so they can isolate ledger semantics. A separate end-to-end integration test now constructs an actual Ed25519 approval envelope, signs it with a generated approval key, verifies it through the production AE-29 verifier, appends its issuance event, and consumes it through the Git-backed adapter. This proves the cryptographic verifier-to-ledger wiring in the test environment; it does not provision or test production trust roots.

The concurrency test uses a compare-and-swap test store. It validates the adapter's conflict protocol and exactly-one-winner behavior in that model. It is not evidence of a real GitHub-hosted concurrent writer test. Similarly, reopening the test store demonstrates snapshot replay behavior but is not yet a pair of independent GitHub workflow executions.

## 5. Workflow and validation boundary

The workflow is `.github/workflows/m7_5_38_a3_git_approval_conformance.yml`. It is read-only (`contents: read`), checks out the exact event revision without persisted checkout credentials, compiles the relevant packages, runs A3 tests, and reruns A2 ledger-core tests. Its isolated dependency set includes `jsonschema`, which the A2 regression suite imports. It does not write ledger records and does not hold signing secrets.

**Do not interpret workflow success as production trust provisioning.** No production trust roots, event-specific signer authority map, privileged ledger-writer workflow, independent runner, or backup/restore protocol is provisioned by A3. The GitHub Git-object adapter has not been used here to write a real approval event to the repository ledger.

## 6. Non-authorities and remaining work

A3 does not:
- execute a repair or modify repository source;
- authorize commits, merges, deployment, or repository mutation;
- provision human approval keys or ledger-writer keys;
- create a privileged writer workflow or persistent production records;
- establish cross-workflow concurrency on a live GitHub branch;
- establish independent runner control or external tip checkpoints; or
- define backup and restore.

Repair execution remains disabled. A4 remains responsible for a controlled writer workflow, independent evidence validation, narrowly scoped permissions, and conflict-aware real Git writes. A5 remains responsible for external trust roots, runner trust, backups, recovery, and residual-risk review.


## 7. Additional A3 hardening

- The issuance event timestamp must exactly match the UTC second at which the AE-29 verifier evaluated the approval. This prevents callers from recording a verified issuance under an independently chosen historical/future timestamp.
- Consumption receipts now include the AE-29 `approval_verification` result, preserving the useful verification context exposed by the existing SQLite-backed API.
- The A3 workflow dependency command was corrected to use a single shell line-continuation character and now installs `jsonschema` before rerunning A2 tests.
- A3 has nine targeted adapter tests, including the real Ed25519 integration path, and reruns the 18-test A2 core suite. GitHub Actions run 46261010794 passed on commit 96c82815606ad0ea41b2a7a2c08621a44ee8b27c; the later run 46261239180 also passed on commit c80cb8209205176c0d5eb677ca3dc049882d012a. The A3 job completed compilation, all nine A3 tests, and the A2 regression command successfully. This validates the conformance workflow, not production trust provisioning or live GitHub ledger writes.
