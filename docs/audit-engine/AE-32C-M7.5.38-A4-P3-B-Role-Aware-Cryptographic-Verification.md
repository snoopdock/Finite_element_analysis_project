# AE-32C M7.5.38-A4-P3-B — Role-aware cryptographic verification

**Branch:** `stage1/section-uuids`  
**Status:** implementation and conformance validated (run 46270153952)  
**Disposition:** signature and role verification only. This slice does not establish ledger freshness, runner attestation, authorization, or write readiness.

## 1. Purpose

P3-A introduced an externally pinned trust-configuration loader. P3-B connects those already-loaded trust inputs to two existing cryptographic paths:

1. the AE-29 Ed25519 repair-approval verifier; and
2. the A2 append-only ledger event verifier.

The trust configuration remains an input supplied by a deployment-controlled channel. This code does not load trust roots from the evidence bundle, repository, or workflow artifact.

## 2. Role-aware ledger verification

`audit_engine/decision_ledger/ledger.py` extends the existing `TrustedSigner` and `LedgerPolicy` contracts without changing their default behavior:

- Existing callers that omit event-role policy retain the existing global signature-quorum behavior.
- A role-aware policy binds each ledger event type to an allowed role set and a required distinct-signer quorum. `_verify_event()` enforces the event-specific `event_quorums[event_type]` value; it does not fall back to the global minimum when role-aware policy is active.
- A signature from a known key is rejected when that key lacks a role allowed for the event.
- Signer validity is evaluated at the event's `recorded_at` timestamp.
- A `revoked_at` timestamp rejects signatures at or after revocation while preserving the ability to validate historical events signed before the effective revocation time.
- Existing duplicate signer-ID rejection remains, and the trust loader prevents one public key from being registered under multiple key IDs.

`audit_engine/decision_ledger/role_verification.py` adapts the external configuration to the ledger policy and exposes `verify_role_aware_ledger_snapshot`.

The adapter requires role and quorum coverage for every currently supported ledger event type. Missing role policy fails closed. The caller must explicitly supply an expected tip digest if one is available; the adapter does not silently interpret the trust document's historical checkpoint as the current ledger tip.

## 3. AE-29 approval integration

`verify_ed25519_repair_approval_with_trust_configuration` wraps the existing production AE-29 `verify_ed25519_repair_approval` function.

Before invoking it, the adapter:

- requires the approval's signer ID to exist in the externally pinned configuration;
- requires the signer to hold a role listed for `repair_approval`;
- checks the signer's validity at both approval issuance and current verification time;
- rejects a key revoked or expired before use;
- checks the trusted policy ID, version, and digest against the external trust configuration;
- requires the policy's public-key fingerprint and validity interval to match the external key record; and
- passes the public key from the external configuration, not from caller-supplied key material.

The underlying AE-29 verifier still checks the approval envelope, proposal/snapshot bindings, policy digest, expiry, nonce, and Ed25519 signature. The returned result explicitly keeps `repair_authorized` and `repository_mutation_authorized` false. The new `append_trust_configured_approval_issue_git` and `consume_trust_configured_approval_once_git` entry points carry this external-root verification into the existing Git-backed issue/consumption path. They derive the approval public key from the pinned configuration and construct the event verifier from the role-aware policy; callers do not supply a replacement approval key map.

### Single-signature envelope limitation

The current AE-29 approval envelope contains one `signer_key_id` and one `signature_ed25519`. It cannot satisfy a multi-signer approval quorum. This adapter therefore requires `repair_approval` quorum to equal one and fails closed for larger values. Supporting multi-signature repair approvals requires a separately versioned approval schema and corresponding AE-29 verifier changes; a one-signature envelope must not be described as satisfying a multi-key quorum.

Ledger events use the existing signatures array and can enforce multi-signer event quorums.

## 4. Tests

New suite: `tests/semantic_graph/test_m7_5_38_a4_role_verification.py` (12 tests).

It covers:

- correct event role and signature acceptance;
- signer role substitution rejection;
- historical signature validation before a later revocation;
- rejection of signatures at or after revocation;
- distinct-key quorum enforcement for ledger events;
- AE-29 approval verification using externally pinned public-key material;
- approval signer role substitution rejection;
- rejection when a signer is revoked after issuance but before use; and
- rejection of a policy digest not present in the external trust configuration;\n- rejection after the external trust configuration expires; and\n- end-to-end trust-configured Git approval issuance and one-time consumption.

A CI review exposed that the first implementation stored event-specific quorums but still checked only the legacy global minimum. The regression test correctly failed with one signature against a configured quorum of two. `_verify_event()` was corrected to enforce the event-specific quorum and a positive test now proves that two distinct eligible signatures satisfy it. The full A4 conformance workflow subsequently passed in run `46270153952` (12 tests in this suite). The workflow remains read-only with `contents: read` and checkout credentials disabled.

## 5. Explicit non-claims and remaining gates

This slice does **not**:

- establish the authenticity of the channel that supplied the external digest pin;
- retrieve or compare the authoritative Git ledger ref to its external commit/tip checkpoint;
- prove checkpoint commit ancestry or detect a moved-back Git ref without independent checkpoint retrieval;
- authenticate GitHub run metadata beyond the separate P2 comparison;
- establish runner identity or immutable runner-image attestation;
- issue, consume, or revoke production approvals in a production ledger;
- grant repair, repository mutation, commit, merge, or deployment authority.

P3-C implements independent authoritative-ledger retrieval and checkpoint verification. Runner attestation remains a separate gate.

SQLite AE-29 behavior remains unchanged.
