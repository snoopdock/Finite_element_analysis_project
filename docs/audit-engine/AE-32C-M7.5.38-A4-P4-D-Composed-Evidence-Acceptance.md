# AE-32C M7.5.38-A4-P4-D — Composed evidence acceptance

**Branch:** `stage1/section-uuids`  
**Status:** implementation, 13 composed-acceptance tests, full A4 workflow and live GitHub attestation passed in run 46273559199  
**Disposition:** `EVIDENCE_PACKAGE_VERIFIED_NOT_EXECUTION_AUTHORIZED`  
**Infrastructure:** GitHub-hosted Actions and the existing A4 P1/P2/P3/P4-C verifiers only

## 1. Purpose

P4-D adds one deterministic composition point for the four evidence-verification layers already implemented:

1. **P1 — Structural evidence:** canonical bundle parsing, closed schema, size limits, exact artifact set, byte lengths and SHA-256 digests.
2. **P2 — GitHub provenance:** independently retrieved run/workflow/artifact metadata, externally pinned workflow bytes, repository identity and archive digests.
3. **P3 — Authoritative ledger:** independently retrieved GitHub ledger ref, repository/ref identity, checkpoint ancestry, complete signed event chain, role/quorum/revocation policy and current tip.
4. **P4-C — GitHub artifact attestation:** GitHub CLI/Sigstore verification of the artifact subject, signer workflow, source commit/ref, OIDC issuer and SLSA predicate.

P4-D does not replace these verifiers. The caller obtains their result objects and passes them to the composition function along with the exact evidence bundle and artifact bytes.

## 2. Implemented API

Module: `audit_engine/decision_ledger/evidence_acceptance.py`

Public API:

- `verify_evidence_acceptance(raw_bundle, artifact_bytes, *, trust_config, github_provenance, authoritative_ledger, artifact_attestation, now_epoch)`
- `EvidenceAcceptanceResult`
- `EvidenceAcceptanceError`

The function re-runs P1 structural inspection and then checks cross-layer bindings:

- evidence repository name and numeric repository ID;
- workflow ID/path, exact workflow-file digest and externally pinned branch policy;
- source revision, workflow run ID and attempt;
- complete P2 artifact-ID set against the P1 manifest;
- policy ID, version and digest against the external trust configuration;
- ledger repository/ref/checkpoint and the bundle's expected current commit/tip;
- GitHub attestation repository, exact signer workflow, source commit, source ref and SLSA predicate;
- attested subject digest against exactly one artifact whose bytes passed P1.

Trust configuration and evidence-bundle expiry are checked at the supplied verification time. Missing, mistyped, expired, mismatched or substituted inputs fail closed.

## 3. Output semantics

A successful result is:

`EVIDENCE_PACKAGE_VERIFIED_NOT_EXECUTION_AUTHORIZED`

The result retains the component dispositions and the verified cross-layer identities/digests. It explicitly sets:

- `approval_disposition = NOT_VERIFIED_BY_P4_D`
- `execution_authorized = false`
- `repository_mutation_authorized = false`

P4-D does not verify the approval record signature or consume an approval. It does not decide that a proposed repair is correct, grant a writer token, execute a repair, or authorize a merge/deployment.

## 4. Important integration boundary

P4-D composes typed verifier outputs; it does not itself perform the P2/P3 network retrieval or invoke the P4-C GitHub CLI. The caller must call those concrete verifier functions in the same acceptance attempt and pass their returned results. The dataclasses are ordinary Python objects, not unforgeable capabilities. Therefore this composition API is a deterministic validation layer, not a process-isolation boundary against malicious Python code running in the same interpreter.

The current A4 workflow's live GitHub attestation is for its conformance receipt. P4-D tests use a declared evidence-bundle artifact and a matching P4-C result. A real end-to-end package-acceptance run still requires the evidence producer/consumer to supply a bundle whose declared artifact is the exact subject covered by a GitHub attestation. Do not claim the existing receipt attestation has already verified an arbitrary evidence bundle.

## 5. Tests

The dedicated suite, `tests/semantic_graph/test_m7_5_38_a4_evidence_acceptance.py`, exercises:

- successful composition and explicit non-authorization;
- source-revision, run-ID/attempt and workflow-digest substitution;
- current ledger commit/tip substitution;
- attestation source-ref and subject substitution;
- unpinned workflow and policy;
- expired trust configuration and evidence bundle;
- missing/incorrectly typed verifier results;
- invalid ledger and attestation dispositions.

The complete A4 workflow runs this suite after the seven prior component suites and includes it in the conformance receipt. The initial integration runs exposed and corrected two packaging/workflow-string defects and test-fixture mistakes.

Final successful run: [46273559199](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46273559199), source commit `9850f1d5a750df9640a12ec42c87005a9070dd2d`. Both workflow jobs succeeded: all eight suites passed, the conformance receipt was uploaded, GitHub generated the artifact attestation, and GitHub CLI verified it.

| Suite | Passed |
|---|---:|
| Evidence bundle structure | 11 |
| GitHub run/workflow/artifact provenance | 25 |
| Externally pinned trust configuration | 16 |
| Role-aware cryptographic verification | 13 |
| Authoritative ledger checkpoint | 14 |
| Legacy external runner-attestor contract | 27 |
| GitHub-native artifact-attestation policy | 14 |
| Composed evidence acceptance | 13 |
| **Total** | **133** |

Live GitHub attestation: [73709423](https://github.com/snoopdock/Finite_element_analysis_project/attestations/73709423). Sigstore transparency-log index: `4179594517`. The retained conformance receipt artifact is `15314627749`; the verification-result artifact is `15315526135`. Both have 90-day retention.

The live attestation covers the conformance receipt produced by this workflow. It does not by itself prove that an arbitrary P1 evidence bundle has been attested. The P4-D unit/integration suite proves the cross-layer binding behavior using controlled verifier-result fixtures; a real package-acceptance execution still requires a producer to attest the exact artifact named in the evidence bundle manifest.

## 6. Readiness boundary

P4-D is an evidence-package acceptance decision only. It is not an approval, execution, writer-readiness, repository-mutation, merge or deployment decision. The existing SQLite ledger remains supported. No privileged writer or repair executor is introduced.
