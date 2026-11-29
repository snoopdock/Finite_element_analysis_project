# AE-32C M7.5.38-A4-P4-F — Approval-bound evidence-package verification

## Status

**Implementation contract and conformance tests added. Live acceptance remains blocked on external trust provisioning, a real authoritative ledger checkpoint, and a genuine approval-bearing producer package.** No execution, repository-write, merge, deployment, or repair authority is granted.

## Why P4-F is needed

P4-D composes P1 structural inspection, P2 GitHub provenance, P3 authoritative-ledger verification, and P4-C artifact attestation. It does not verify the AE-29 repair-approval signature. The P4-E live builder labels approval as UNAVAILABLE_TEST_PLACEHOLDERS and ledger authority as UNAVAILABLE_NOT_CHECKED. Calling that package accepted would overstate the evidence.

## Implementation

New module: audit_engine/decision_ledger/evidence_acceptance_approval.py.

Public API:
- verify_approved_evidence_package(...)
- ApprovedEvidenceAcceptanceResult
- ApprovedEvidenceAcceptanceError

The function first runs P4-D with concrete typed P2/P3/P4-C results. It then requires the exact canonical AE-29 approval record bytes in the P1 manifest as an approval_record artifact, and the exact canonical repair-proposal bytes as an other artifact. It calls the existing AE-29 Ed25519 verifier through verify_ed25519_repair_approval_with_trust_configuration. It checks the externally pinned approval policy digest, signer role, signer validity/revocation, proposal digest, base/after snapshot bindings, signature, nonce, expiry, and bundle approval metadata.

Successful disposition: EVIDENCE_PACKAGE_AND_APPROVAL_VERIFIED_NOT_EXECUTION_AUTHORIZED.

The result explicitly says approval_consumption_disposition = NOT_CONSUMED_BY_P4_F. Cryptographic approval verification is not one-time consumption. Replay-safe consumption remains a separate Git-ledger transaction.

## Tests

New suite: tests/semantic_graph/test_m7_5_38_a4_approval_bound_evidence_acceptance.py.

The suite generates an ephemeral Ed25519 keypair, signs an AE-29-shaped approval, pins its public key and role in a test trust configuration, and tests successful verification plus modified signature, missing approval artifact, bundle metadata substitution, proposal substitution, and unpinned policy rejection. These are conformance tests, not production credentials or a live approval.

## Live prerequisites still open

1. Deployment-controlled delivery of canonical trust-configuration bytes and a separately pinned SHA-256 digest. A repository file or workflow-measured digest is not an independent trust root.
2. Matching approval-policy bytes and digest pinned by that trust configuration.
3. A genuine AE-29 proposal and Ed25519 approval signed by a provisioned approver key.
4. An externally retained checkpoint commit and event-tip digest for the authoritative ledger ref, plus live P3 verification.
5. A producer that packages the exact proposal and approval artifacts and attests the exact declared subject under the externally pinned workflow digest.
6. A live builder invoking P4-F with P2, P3, and P4-C results from the same acceptance attempt.

GitHub Environment secrets and required reviewers may be considered as a protected delivery mechanism only if their administrative custody and change controls are explicitly accepted as the trust boundary. They are not automatically independent of repository administration. No such environment values or signer material were available in this implementation session.

## Non-claims

- P4-F does not determine whether an approval was previously consumed or revoked in the authoritative ledger. That requires a separately exposed verified-ledger state check before consumption.
- It does not append approval issue/consumption events.
- It does not establish independent runner hardware integrity.
- It does not authorize repair execution, repository writes, commits, merges, or deployment.
- Existing SQLite AE-29 consumption remains supported.

## Branch boundary

Active branch: stage1/section-uuids. No new branch created. main remains unchanged.
