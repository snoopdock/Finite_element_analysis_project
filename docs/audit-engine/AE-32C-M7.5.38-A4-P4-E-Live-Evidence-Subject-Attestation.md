# AE-32C M7.5.38-A4-P4-E — Live evidence-subject attestation exercise

**Branch:** `stage1/section-uuids`  
**Status:** P1/P2/P4-C live integration smoke passed; full P4-D package acceptance remains blocked on externally provisioned trust and authoritative-ledger inputs  
**Disposition:** `P1_P2_P4C_LIVE_INTEGRATION_SMOKE_NOT_AUTHENTICATION`  
**Authority:** no approval, execution, or repository-mutation authority

## 1. Objective

P4-E closes the subject mismatch identified after P4-D. The A4 conformance workflow attested its conformance receipt, whereas P4-D requires an attestation over the exact artifact bytes declared by the P1 evidence-bundle manifest. This exercise changes the P2 fixture producer to attest its actual evidence payload and extends the P2 envelope builder to independently verify that exact payload attestation.

## 2. Changes

### Producer workflow

`.github/workflows/m7_5_38_a4_p2_evidence_producer.yml` now:

- grants `id-token: write` and `attestations: write` only to its fixed producer job;
- retains `contents: read`, pinned checkout/upload/attest actions, and `persist-credentials: false`;
- creates the deterministic non-sensitive `audit-report.json` fixture;
- uploads the single `ae-p2-source-evidence` Actions artifact;
- creates GitHub-native SLSA provenance for the exact local `audit-report.json` subject;
- verifies the attestation with GitHub CLI against the repository, exact producer workflow, source commit, source ref, SLSA predicate, GitHub Actions OIDC issuer, and hosted-runner policy.

No untrusted pull-request event is permitted by this workflow's triggers.

### Envelope builder

`scripts/audit_engine/build_a4_p2_integration_bundle.py` now performs P4-C verification after P1 structural inspection and P2 GitHub run/workflow/artifact provenance checks. It verifies the extracted payload bytes against the GitHub-native attestation and records the signer workflow, source ref, subject digest, attestation count, and verifier disposition in the integration report.

The envelope-builder workflow adds only `attestations: read`; it does not gain OIDC issuance, attestation creation, or repository-write permissions.

## 3. Live execution evidence

### Producer

- Run: [46274401354](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46274401354)
- Source commit: `d7724e06c8f23ae0daaa09c2ec101f0b8b61dfac`
- Job: `141382275933` — success
- Artifact: `ae-p2-source-evidence`, ID `15315343191`
- ZIP archive size: 361 bytes
- ZIP archive SHA-256: `1f2bf01aaee196a09188fd2062d398a58e26b9996e948dc777ad5bfe603513da`
- Extracted subject SHA-256: `3f747a211b5f643b45625e4d63a33c41b0722721ea2c7230fa3e64e71312c1bb`
- GitHub attestation: [73710858](https://github.com/snoopdock/Finite_element_analysis_project/attestations/73710858)
- Sigstore transparency-log index: `4179772246`
- The producer's own GitHub CLI verification step succeeded.

### Independent envelope-builder verification

- Run: [46274498253](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46274498253)
- Builder source commit: `fc8f64d46ab8bc33cac311f3969f78a3fd384584`
- Job: `141382583380` — success
- Retained envelope/report artifact: `ae-p2-evidence-envelope`, ID `15315721666`
- P1 disposition: `STRUCTURALLY_VALID_UNTRUSTED`
- P2 disposition: `GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED`
- P4-C disposition: `GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED`
- Verified attestation count: 1
- Verified subject digest equals the P1 manifest payload digest exactly.
- Verified signer: `snoopdock/Finite_element_analysis_project/.github/workflows/m7_5_38_a4_p2_evidence_producer.yml`
- Verified source ref: `refs/heads/stage1/section-uuids`

The live report explicitly classifies this as an integration smoke, not authentication or write readiness.

## 4. What this establishes

This is the first live exercise in this milestone lineage where the P1-declared payload itself—not merely a conformance receipt—has a GitHub-native artifact attestation, and where a separate workflow retrieves the completed producer run, validates GitHub artifact archive provenance, re-inspects the extracted payload bytes, and verifies the payload's attestation against the exact source identity.

It closes the P4-D subject-identity gap for this test fixture. It does not promote the P1/P2/P4-C component dispositions into a fully trusted evidence-package decision.

## 5. Remaining blockers to full P4-D acceptance

The generated envelope deliberately contains test-only approval and policy placeholders and a synthetic ledger expectation. The integration report explicitly records:

- `approval_authorization = UNAVAILABLE_TEST_PLACEHOLDERS`;
- `ledger_authority = UNAVAILABLE_NOT_CHECKED`;
- `runner_identity = UNAVAILABLE_NOT_ATTESTED`;
- `write_ready = false`.

There is no externally provisioned, independently pinned production trust configuration supplied to this workflow, no configured authoritative ledger checkpoint/ref for this package, and no verified approval record consumed through the approval lifecycle. Therefore the run does **not** invoke P4-D with genuine P2/P3/P4-C results and does not establish `EVIDENCE_PACKAGE_VERIFIED_NOT_EXECUTION_AUTHORIZED` for a production evidence package.

The producer is a deterministic fixture producer, not an audit-result producer. The live runner remains GitHub-hosted; artifact provenance is not independent hardware attestation.

## 6. Safety boundary

No `contents: write`, privileged writer, repair executor, merge/deployment authority, or approval-consumption operation was introduced. The SQLite ledger remains supported. The main branch was not modified.

## 7. Next required work

1. Define how the externally pinned trust configuration and its digest pin are provisioned outside the evidence bundle and audited workflow input.
2. Bind a real authoritative ledger checkpoint and verified current tip to the package.
3. Supply a real approval record and verify its role-aware signature and lifecycle without consuming it as a side effect of evidence inspection.
4. Compose the independently obtained P1/P2/P3/P4-C results through P4-D in one acceptance attempt.
5. Add live negative cases for substituted artifact bytes, wrong producer workflow/ref, wrong source revision/run attempt, stale ledger checkpoint, missing/revoked approval signer, and expired trust/package data.

Until these prerequisites are implemented and exercised, P4-E is a successful live subject-attestation integration exercise—not full package trust, writer readiness, or execution authorization.
