# AE-32C M7.5.38-A4-P3 — Externally Pinned Trust Configuration

**Branch:** `stage1/section-uuids`  
**Status:** implementation slice added; conformance pending  
**Security disposition:** trust inputs can be structurally loaded only when their exact canonical bytes match an independently supplied digest pin. This is not approval authentication, authorization, or write readiness.

## 1. Purpose and boundary

A4-P2 established read-only GitHub run/workflow/artifact provenance consistency. It deliberately did not establish production signer roots, event-specific signer roles, approval validity, ledger authority, or runner identity.

P3 introduces a versioned trust-configuration contract and a strict loader. The trust configuration is a deployment input, not an evidence-bundle field. The caller must supply `expected_sha256` from a separate protected configuration channel. A bundle-provided digest, policy, key, or signer-role declaration is never accepted as the trust anchor.

The new loader does not create keys, read repository secrets, fetch trust configuration from the repository, sign data, verify an approval signature, inspect ledger events, or authorize a write. It returns typed trust inputs only after canonical-byte, external-pin, schema-shape, temporal, and cross-field checks pass.

## 2. Versioned contract

Schema: `audit_engine/decision_ledger/schemas/trust-configuration-v1.schema.json`  
Runtime: `audit_engine/decision_ledger/trust_config.py`  
Tests: `tests/semantic_graph/test_m7_5_38_a4_trust_configuration.py`

The `ae-ledger/trust-configuration/v1` document binds:

- trust-configuration ID, version, issue time, and expiry;
- GitHub repository numeric ID and canonical full name;
- allowed workflow IDs, exact paths, raw-file SHA-256 digests, and branch names;
- policy IDs, versions, and SHA-256 digests;
- Ed25519 public keys, stable key IDs, roles, validity intervals, and revocation timestamps;
- event-specific role sets and signature quorums;
- authoritative ledger repository/ref and an externally retained commit plus event-tip digest checkpoint.

The parser requires canonical UTF-8 JSON (sorted keys, compact separators, final LF), rejects duplicate JSON keys, BOMs, non-finite values, unknown or missing fields, malformed base64, invalid Ed25519 public-key lengths, duplicate IDs, invalid time windows, unknown event names, role mappings with no matching signer, and unattainable quorums.

A signer is eligible for a role at time `t` only when `not_before <= t < not_after` and either it has no revocation timestamp or `t < revoked_at`. This permits historical verification against the signer state applicable at the signed time while making a later revocation effective from its declared time. Key rotation is represented by distinct key IDs and validity windows; the configuration publisher must provision any overlap deliberately.

## 3. External provisioning procedure

This is a procedure contract, not an implemented production key-management service:

1. Generate Ed25519 key pairs in an independently controlled environment. Keep private keys outside the repository, workflow artifacts, test fixtures, and this repository's Git history.
2. Assign each public key a stable unique key ID and narrowly scoped roles. Separate human repair approvers from ledger-event signers unless an independently reviewed policy explicitly permits overlap.
3. Set validity windows, revocation state, event-specific role mapping, and a quorum that can be met by distinct authorized keys.
4. Bind workflow and policy digests to exact reviewed bytes. A mutable branch name or workflow path alone is insufficient.
5. Bind the authoritative ledger repository/ref to an externally retained commit SHA and event-tip digest. The checkpoint must be delivered through a channel independent of the ledger and evidence bundle.
6. Canonicalize the complete configuration, calculate SHA-256, and distribute both the bytes and expected digest through deployment-controlled configuration. The digest pin must not be stored beside an untrusted bundle or be derived from the bundle being checked.
7. Record issuance, expiry, rotation, revocation, and supersession through the organization's independent change-control process. Do not silently replace a trust document while retaining the same version.

No production trust configuration or private key is committed by this change. The repository contains only the schema, loader, tests, and this procedure.

## 4. Important limitations

- A digest pin establishes byte identity relative to the independently supplied pin; it does not by itself establish who provisioned that pin. The deployment channel and its access controls remain part of the trusted computing base.
- The loader validates public-key material and role/quorum consistency but does not verify Ed25519 signatures.
- The loader does not yet adapt the trust document into the existing AE-29 approval verifier or A2 `LedgerPolicy`. That integration must preserve distinct roles for repair approval signatures and ledger-event signatures.
- The current A2 ledger event verifier has one global signature quorum. P3 records event-specific role/quorum policy, but it must not be represented as enforced for ledger events until the verifier is extended and adversarially tested.
- The configured ledger checkpoint is parsed but not independently fetched or compared in this slice.
- Runner attestation and immutable runner-image verification remain unavailable. GitHub-hosted runner labels are not attestation.
- No production trust roots, signing secrets, write permissions, privileged writer, repair execution, or repository mutation authority are introduced.

## 5. Required next integration gates

Before the disposition can advance beyond trust-input validation:

1. Add a role-aware signature verifier that uses only keys valid for the relevant event and signed timestamp, enforces distinct-key quorum, and rejects role substitution.
2. Adapt externally pinned repair-approval keys and policy digest to the existing AE-29 `verify_ed25519_repair_approval` path. Preserve approval ID, nonce, operation ID, repair/base/after snapshot, policy digest, expiry, and one-time ledger-consumption bindings.
3. Independently fetch the configured authoritative ledger ref, verify its complete chain, and compare both commit SHA and event-tip digest to the out-of-band checkpoint. Detect stale, truncated, forked, or substituted ledger state.
4. Test key rotation, overlap, revocation before/after signature time, duplicate public keys under different IDs, wrong signer role, insufficient quorum, and changed policy digest.
5. Keep all validation workflows read-only. Missing trust input, missing checkpoint, missing approval, or missing runner attestation must fail closed.

## 6. Acceptance status

This slice is accepted only as a trust-configuration parsing foundation. It does not satisfy `AUTHENTICATED`, `AUTHORIZED`, or `WRITE_READY`. P1 structural validation and P2 GitHub provenance checks retain their separate dispositions. SQLite AE-29 support remains unchanged.
