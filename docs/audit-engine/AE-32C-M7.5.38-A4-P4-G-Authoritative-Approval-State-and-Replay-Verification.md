# AE-32C M7.5.38-A4-P4-G — Authoritative approval-state and replay verification

## Status

Implementation and conformance coverage added. Live acceptance remains dependent on externally provisioned trust roots, a real authoritative ledger checkpoint, and a genuine approval-bearing producer package. No repair, repository-write, merge, deployment, or execution authority is granted.

## Gap closed

P4-F verifies the AE-29 Ed25519 signature, signer role, approval policy, proposal binding, expiry, and exact manifest bytes. It intentionally does not establish whether the approval was issued, consumed, or revoked in the authoritative ledger.

The P3 GitHub authoritative-ledger verifier already reconstructed a VerifiedLedger containing issued_approvals, consumed_approvals, revoked_approvals, used_nonces, and used_operation_ids, but previously returned only summary metadata. P4-G exposes that verified state as part of the P3 result, tied to the exact current commit, event-tip digest, and verification epoch.

## Implementation

### P3 result extension

AuthoritativeLedgerVerification now optionally carries:
- verified_ledger: the VerifiedLedger reconstructed from the current authoritative snapshot;
- verified_at_epoch: the verification time.

The live verify_authoritative_ledger implementation populates both fields only after it verifies repository identity, externally pinned checkpoint, signed event chain, checkpoint-prefix preservation, and Git commit ancestry. Existing summary-only construction remains possible for historical tests and callers, but P4-G rejects it.

### P4-G API

New API in audit_engine/decision_ledger/evidence_acceptance_approval.py:
- ApprovalLedgerStateResult
- verify_approved_evidence_package_state(...)

The function:
1. Requires the P3 AuthoritativeLedgerVerification result to contain a real VerifiedLedger object.
2. Requires the verification epoch to equal the acceptance epoch.
3. Binds the reconstructed ledger snapshot commit and event-tip digest to P3's current commit and tip, and checks repository/ref/checkpoint identity against external trust configuration.
4. Runs P4-F signature, role, policy, proposal, and manifest verification.
5. Requires a matching approval_issued event payload: approval ID, nonce, exact approval-record digest, repair digest, base/after snapshots, approval-policy digest, and expiry.
6. Rejects an approval missing from the ledger, already consumed, revoked, or inconsistent with the ledger's globally unique nonce state.

Success disposition:
EVIDENCE_PACKAGE_APPROVAL_AND_LEDGER_STATE_VERIFIED_NOT_EXECUTION_AUTHORIZED

The result records ISSUED_UNCONSUMED_UNREVOKED and explicitly keeps execution_authorized and repository_mutation_authorized false.

## Tests

The P4-F approval-bound acceptance suite was extended with P4-G tests for:
- an issued, unconsumed and unrevoked approval;
- missing issuance;
- prior consumption;
- revocation;
- issuance payload/digest substitution;
- stale verification epoch; and
- summary-only P3 results without reconstructed state.

These tests use synthetic VerifiedLedger state and ephemeral signing keys. They test the P4-G interface and state decision logic; they are not a live authoritative ledger exercise.

## Security and non-claims

- The VerifiedLedger is a reconstructed snapshot result, not an unforgeable capability. Python callers in the same process can construct ordinary dataclasses. P4-G requires typed state and exact bindings, but it does not create process isolation.
- The P3 verifier must be invoked in the same acceptance attempt; do not deserialize or accept caller-supplied state summaries as authoritative.
- P4-G is a point-in-time state check, not an atomic consume operation. A concurrent consumer could race after this check. Any later consumption must still use the existing Git expected-commit/fast-forward compare-and-swap transaction and re-verify the current ledger immediately before appending.
- This function does not consume approval, create ledger events, decide repair correctness, or authorize a writer.
- Live end-to-end acceptance remains blocked on genuine external trust configuration, a provisioned approver key, an externally retained ledger checkpoint, and a producer package containing the exact signed proposal and approval artifacts.
- GitHub-hosted runner hardware integrity is not established by this milestone.

## Branch boundary

Active branch: stage1/section-uuids. No new branch created. main remains unchanged.
