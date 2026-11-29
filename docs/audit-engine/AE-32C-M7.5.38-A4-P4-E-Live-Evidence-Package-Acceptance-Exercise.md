# AE-32C M7.5.38 A4 P4-E — Live Evidence-Package Acceptance Exercise

## Status

**Completed as a live P1/P2/P4-C integration smoke; full P4-D acceptance remains blocked on externally provisioned trust inputs and authoritative-ledger verification.**

This milestone replaces the previous synthetic-only evidence-subject fixture with a real GitHub Actions producer run. It does not grant execution, repository mutation, merge, deployment, or repair authority.

## Scope

- Produce a deterministic, non-sensitive evidence payload on GitHub-hosted `ubuntu-24.04`.
- Upload the exact payload as a GitHub Actions artifact.
- Generate a GitHub-native Sigstore artifact attestation over the payload itself.
- Verify the attestation against repository, signer workflow, source revision/ref, SLSA provenance predicate, GitHub OIDC issuer, and hosted-runner policy.
- Retrieve the completed run through the read-only P2 evidence client.
- Verify artifact metadata and downloaded archive digest/size, inspect the archive contents, construct a P1 evidence bundle, and run P2 GitHub provenance verification.
- Verify the exact payload subject using the P4-C GitHub artifact-attestation verifier.
- Ensure the builder selects the producer run for its own exact source revision rather than silently falling back to a prior successful run.

## Implementation

### Producer workflow

Updated `.github/workflows/m7_5_38_a4_p2_evidence_producer.yml`:

- Job-level permissions are limited to `contents: read`, `id-token: write`, and `attestations: write`.
- Checkout credentials are not persisted.
- The producer creates a deterministic `NON_SENSITIVE_TEST_FIXTURE` JSON payload.
- The uploaded artifact is `ae-p2-source-evidence`.
- `actions/attest` attests the exact `audit-report.json` subject, not a separate conformance receipt.
- `gh attestation verify` checks repository, signer workflow, source digest/ref, SLSA predicate, OIDC issuer, and denies self-hosted runners.

The producer workflow is still an intentionally untrusted fixture producer. Its successful attestation proves provenance of this fixture under the configured GitHub identity policy; it does not prove that the fixture contains correct audit findings or that the hosted runner has independently verified hardware integrity.

### Exact-revision builder coordination

Updated `scripts/audit_engine/build_a4_p2_integration_bundle.py` so a push-triggered builder waits for a completed successful producer run with the exact same `head_sha`, branch, workflow ID, and allowed event. It fails closed if no unique matching run appears within four minutes. It no longer silently uses an older successful run.

The builder remains read-only. It measures the fetched workflow bytes for smoke-test consistency only; this is not an externally provisioned trust root.

## Live execution evidence

### Producer

- Run: [46275092961](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46275092961)
- Source revision: `31b3612a4c2ceefeb89c41226317e14571d8c20e`
- Branch: `stage1/section-uuids`
- Result: success
- Artifact ID: `15315058907`
- Artifact name: `ae-p2-source-evidence`
- GitHub attestation ID: `73712347` (Sigstore transparency log index `4179937741`)
- Subject SHA-256: `3c2a2be7c1744a056687b13e60c4d996abab3ad63d99b94c27dc44ecdd411d1b`

### Envelope builder

- Run: [46275092973](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46275092973)
- Result: success
- Source run selected: `46275092961` — exact same source revision, not an earlier run.
- Output artifact ID: `15316085111`
- Output artifact name: `ae-p2-evidence-envelope`
- Output archive SHA-256: `dbac6d7d8d3f100620ac7cef2c193157da30a5923465cdcdd2515863cbc76f7e`
- Payload SHA-256: `3c2a2be7c1744a056687b13e60c4d996abab3ad63d99b94c27dc44ecdd411d1b`
- P1 structural disposition: `STRUCTURALLY_VALID_UNTRUSTED`
- P2 provenance disposition: `GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED`
- P4-C attestation disposition: `GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED`
- Verified attestation count: `1`
- Signer workflow: `snoopdock/Finite_element_analysis_project/.github/workflows/m7_5_38_a4_p2_evidence_producer.yml`
- Source ref: `refs/heads/stage1/section-uuids`

The builder verified the downloaded source artifact archive against the GitHub artifact metadata digest and size, checked the one-file archive contents, and verified that the attested subject digest equals the extracted payload digest.

## What this establishes

1. The producer can upload a real GitHub Actions artifact and attest its exact payload.
2. The read-only P2 client can retrieve the completed producer run and artifact through GitHub APIs.
3. The archive digest and size can be checked against GitHub's artifact metadata.
4. P1 structural inspection, P2 provenance verification, and P4-C attestation verification can be composed for the same live payload.
5. The producer/builder concurrency race is addressed by exact-revision run selection and bounded waiting.
6. The builder emits a machine-readable integration report and a P1 evidence-bundle document.

## What this does not establish

The live builder report explicitly retains these limitations:

- `workflow_digest_trust_basis`: self-measured from fetched bytes for smoke testing only; not externally provisioned.
- `ledger_authority`: `UNAVAILABLE_NOT_CHECKED`.
- `approval_authorization`: `UNAVAILABLE_TEST_PLACEHOLDERS`.
- `runner_identity`: `UNAVAILABLE_NOT_ATTESTED`.
- `write_ready`: `false`.

The generated P1 bundle includes test-only approval placeholders and a ledger checkpoint placeholder. It is therefore not eligible for P4-D acceptance. This exercise does **not** call `verify_evidence_acceptance` with authentic P2/P3/P4-C verifier results and externally trusted policy configuration. It does not prove the authoritative ledger checkpoint, approval signatures, external trust policy, or independent runner attestation.

The P4-C result verifies the exact artifact subject and its GitHub provenance. It does not authenticate the audit payload's semantic correctness.

## Required next work

1. Provide a genuinely external, digest-pinned trust configuration and trusted-workflow policy through an approved trust-distribution mechanism.
2. Run P3 against the authoritative Git ledger ref and a real externally supplied checkpoint.
3. Bind the live P1 manifest to the exact retrieved artifact ID, digest, source run, attempt, workflow identity, and verified attestation.
4. Obtain a real approval record with the correct AE-29 signer role and signature; do not use test placeholders.
5. Invoke P4-D with the concrete verifier outputs from the same acceptance attempt.
6. Add adversarial live-package tests for archive substitution, wrong artifact/run/attempt, wrong workflow/ref, missing or invalid attestation, stale/forked ledger, expired trust, and approval replay.

Until those steps pass, the only valid outcome remains a verified-but-untrusted evidence package. No writer or repair executor may be enabled.

## Branch boundary

- Active branch: `stage1/section-uuids`
- No new branch created.
- `main` was not modified by this milestone.
