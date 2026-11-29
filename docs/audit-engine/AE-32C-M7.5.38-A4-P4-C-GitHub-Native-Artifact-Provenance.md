# AE-32C M7.5.38-A4-P4-C — GitHub-native artifact provenance

**Branch:** `stage1/section-uuids`  
**Status:** hardened implementation and live GitHub attestation validation passed in run 46271918727  
**Disposition:** `GITHUB_ARTIFACT_ATTESTATION_VERIFIED_NOT_EXECUTION_AUTHORIZED`  
**Infrastructure:** GitHub Actions, GitHub artifact-attestation service, Sigstore public-good instance for this public repository, GitHub CLI. No external cloud account, self-hosted runner, external attestor, or separate signing service is required.

## 1. Architectural decision

The project uses GitHub-provided services as its infrastructure boundary. P4-C therefore replaces the external-provider dependency in the active path with GitHub artifact attestations.

The attestation path is:

1. The read-only A4 conformance job runs the existing six test suites.
2. Only after all suites pass, it creates a small canonical conformance receipt bound to the repository, source commit, ref, workflow run, and attempt.
3. The receipt is uploaded as a GitHub Actions artifact.
4. A separate job downloads the receipt and uses the official `actions/attest` action to create a GitHub/Sigstore SLSA provenance attestation.
5. The attestation job immediately invokes `gh attestation verify`, requiring the repository, exact signer workflow, source commit, source ref, and SLSA provenance predicate.
6. The Python adapter `github_artifact_attestation.py` provides the same fail-closed policy for a later independent consumer. It verifies the local subject digest before invoking GitHub CLI and checks the verified output's certificate, transparency timestamp, predicate type, and subject digest.

The signing job has no checkout and executes no repository code. The test job has no OIDC or attestations-write permission. The only job with those permissions is the narrowly scoped attestation job.

## 2. What GitHub proves

GitHub artifact attestations use Sigstore-issued short-lived signing certificates. For public repositories, GitHub stores a copy of the bundle and writes the signature to the public transparency log. GitHub CLI verifies the signature, certificate identity, and timestamp material. The verification command additionally enforces the repository and signer workflow identity.

The verifier requires GitHub CLI 2.102.0 or newer because earlier releases had signer-workflow and source-ref policy-matching defects. It explicitly pins the GitHub Actions OIDC issuer and uses `--deny-self-hosted-runners` so a self-hosted-runner attestation is rejected.

The policy binds:
- repository: `snoopdock/Finite_element_analysis_project`;
- signer workflow: `.github/workflows/m7_5_38_a4_evidence_bundle_conformance.yml`;
- exact source commit SHA and source ref;
- local subject SHA-256;
- SLSA provenance predicate type.

The verification adapter uses GitHub CLI rather than reimplementing Sigstore, certificate-chain, or transparency-log verification. It never accepts a caller-supplied URL, never invokes a shell, and does not accept an offline bundle as a substitute for the live GitHub API lookup.

## 3. Explicit limitations

This is **GitHub artifact provenance**, not independent runner attestation.

It does not prove:
- TPM quotes, Secure Boot state, measured boot, confidential-computing claims, or physical hardware identity;
- that the hosted runner image was uncompromised;
- that test assertions or the conformance receipt are truthful if the workflow execution context was compromised;
- that a source commit or workflow is safe merely because GitHub signed its provenance;
- that a repair, write, approval, merge, deployment, or other mutation is authorized.

GitHub documents that the statement predicate can contain workflow-controlled data. The cryptographically protected certificate identity and verified timestamp are the trustworthy parts of the CLI result. Accordingly, the verifier enforces signer identity and source coordinates using CLI policy flags, and treats the receipt body as a workflow-produced claim rather than independent proof of test truth.

The attestation job is separated from the test job to keep OIDC and `attestations:write` away from dependency installation and test execution. It still operates within the same GitHub Actions trust boundary; it is not an independently controlled auditor.

## 4. Compatibility with P4-A and P4-B

P4-A's external Ed25519 attestor contract remains in the repository as an optional, dormant provider interface. It is not required or invoked by the GitHub-only path. Its TPM/measurement claims must not be populated from GitHub runner labels or job-supplied environment variables.

P4-B's challenge-nonce ledger semantics remain valid for any future attestor acceptance events, but GitHub artifact provenance does not consume those events and does not create a one-time runner challenge. Do not record a GitHub artifact attestation as `runner_attestation_accepted`: the evidence types and guarantees differ.

The P3-B role-aware ledger, P3-C authoritative-ledger verification, and existing SQLite support are unchanged.

## 5. Security and validation results

The workflow keeps `contents:read` as its baseline. The conformance job receives no OIDC or attestation-write permission. The separate attestation job receives only `contents:read`, `id-token:write`, and `attestations:write`; it performs no checkout and no repository mutation.

The new policy suite passed 14 tests covering policy construction, command argument safety, local digest binding, minimum CLI version enforcement, CLI failure handling, malformed output, missing certificate/timestamp, predicate substitution, subject substitution, duplicate JSON keys, symlink rejection, and timeout validation. The complete seven-suite A4 workflow passed **120 tests**:

| Suite | Passed |
|---|---:|
| Evidence bundle structure | 11 |
| GitHub run/workflow/artifact provenance | 25 |
| Externally pinned trust configuration | 16 |
| Role-aware cryptographic verification | 13 |
| Authoritative ledger checkpoint | 14 |
| Legacy external runner-attestor contract | 27 |
| GitHub-native artifact-attestation policy | 14 |
| **Total** | **120** |

Live run: [46271918727](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46271918727), on source commit `0af399b7f83d0e5179aa5c4dc1cd954ff56e9ff8`. Both jobs completed successfully. The attestation job generated GitHub/Sigstore build provenance, published it to the repository and Rekor, and successfully ran `gh attestation verify` with repository, exact signer workflow, source commit, source ref, SLSA predicate, GitHub OIDC issuer, hosted-runner-only policy, and subject verification. GitHub CLI version: `2.105.0`. GitHub attestation record: [73705979](https://github.com/snoopdock/Finite_element_analysis_project/attestations/73705979). Transparency-log index: `4179235657`.

GitHub retained the conformance receipt artifact (ID `15314332754`) and verification output artifact (ID `15314183493`), each with a 90-day retention period. This run validates the hardened implementation commit; the final report update is documentation-only.

## 6. Readiness boundary

A successful P4-C result means that GitHub's artifact-attestation verifier accepted the subject's provenance under the specified repository/workflow/source policy. It does not mean the runner is independently attested or that execution is authorized.

No privileged writer, repair executor, repository mutation permission, merge authority, or deployment authority is introduced. Those gates remain closed.
