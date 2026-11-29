# AE-32C M7.5.38-A4-P2 — Independent Evidence Authentication

**Branch:** `stage1/section-uuids`  
**Phase:** A4-P2 — independent read-only provenance and trust validation  
**Current disposition:** implementation gate defined; no authenticated evidence or write authority established  
**Authority:** read-only; no ledger writes, repair execution, source mutation, commit/merge authorization, or deployment authority

## 1. Purpose

A4-P1 established a strict structural envelope and verifies the exact bytes supplied to it. Its positive result is only `STRUCTURALLY_VALID_UNTRUSTED`. P2 must independently establish where the run and artifacts came from, then separately evaluate signer authority, approval state, runner identity, and the authoritative ledger checkpoint.

The submitted bundle is an untrusted claim. It must never select its own trust roots, signer-role map, policy, GitHub repository, API origin, or authoritative ledger location.

## 2. Repository state observed before P2

The inspected branch head was:

- `stage1/section-uuids`: `394e3fc19e9629afe33310f26637254f1aad328a`
- `main` is not modified by this phase.

The A4-P1 workflow at `.github/workflows/m7_5_38_a4_evidence_bundle_conformance.yml` runs compilation and structural tests. It does not upload an evidence bundle or publish evidence artifacts.

The inspected successful A4-P1 run was [46261317486](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46261317486), on source revision `394e3fc19e9629afe33310f26637254f1aad328a`, workflow ID `434590268`, workflow path `.github/workflows/m7_5_38_a4_evidence_bundle_conformance.yml`, run attempt 1, event `push`, conclusion `success`.

The independently queried artifact endpoint returned `total_count=0`. Therefore this run is useful for confirming the P1 conformance workflow metadata, but it is not a usable artifact-provenance test vector. No artifact identity, artifact digest, or artifact download can be authenticated from this run.

## 3. Independent GitHub evidence source

The production verifier must use a fixed repository identity and fixed GitHub API origin supplied by trusted deployment configuration. The API calls are read-only:

1. Retrieve the workflow run by numeric run ID from the fixed repository.
2. Verify the returned repository full name and repository ID against trusted configuration.
3. Compare run ID, attempt, workflow ID, workflow path, event, status, conclusion, head SHA, and head branch with the bundle claims and trusted workflow allowlist.
4. Retrieve the workflow file from the exact run head SHA, not the current branch tip. Hash the raw file bytes and compare against an independently provisioned expected workflow digest.
5. List all artifacts for the run, following every API pagination link until exhaustion. Reject partial, repeated, malformed, or truncated pagination.
6. Compare the complete artifact ID/name set with the bundle manifest. Reject missing, extra, expired, duplicate, or cross-run artifacts.
7. Download each artifact by its independently returned artifact ID. Verify any GitHub-provided archive digest against the downloaded ZIP bytes when GitHub exposes one. Treat a missing archive digest as an explicit provenance limitation, not as a digest inferred from the bundle.
8. Separately inspect the archive contents and compare the exact payload bytes to the P1 manifest digests. Never confuse a ZIP archive digest/size with an extracted file digest/size.

The verifier must use bounded response sizes, timeouts, page counts, artifact counts, and download sizes. It must not follow caller-supplied URLs. API pagination links must remain on the fixed GitHub API origin and within the expected repository endpoint.

## 4. Artifact size and digest semantics

The current P1 manifest has `artifact_id`, `name`, `sha256`, and `size`. P1 compares `sha256` and `size` to the exact bytes passed as the artifact payload.

GitHub Actions artifact metadata `size_in_bytes` describes the uploaded artifact archive, which may be a ZIP containing one or more files. It is not generally equal to the extracted payload file size. The GitHub artifact `digest`, when present, is the digest of the archive, not of each extracted payload.

P2 must therefore keep two distinct layers:

- **Archive provenance:** GitHub artifact ID, name, archive size, archive digest, run association, expiry, and exact downloaded archive bytes.
- **Payload integrity:** P1 manifest file name, payload size, payload SHA-256, and exact extracted file bytes.

A future evidence-bundle schema revision should represent archive and payload metadata explicitly. P2 must not silently reinterpret the P1 `size` or `sha256` fields as archive metadata.

## 5. Workflow identity and trust separation

The bundle's workflow ID/path and source SHA are claims only. P2 compares them with GitHub's independently retrieved run record and with a trusted workflow allowlist. The workflow file digest is computed from bytes retrieved at the exact source revision and compared to a digest provisioned outside the bundle.

Trust configuration must be loaded from an independent source and include at least:

- repository numeric ID and canonical full name;
- allowed workflow ID, path, and immutable workflow-file digest;
- trusted policy ID/version/digest;
- signer key IDs, public keys, event-specific roles, validity windows, revocation state, and quorum;
- expected ledger repository/ref and externally retained commit/tip checkpoint;
- accepted runner identity and image-digest policy.

A bundle may identify the policy it claims to have used, but it cannot supply the policy that decides whether that claim is trusted.

## 6. Approval and ledger checks

After GitHub provenance is authenticated, a separate validator must retrieve the exact approval-record bytes and verify them using the existing AE-29 cryptographic verifier with externally supplied policy and public keys. It must enforce:

- signer key validity and revocation at the relevant time;
- signer role and event-specific authority;
- approval signature and exact approval-record digest;
- policy ID/version/digest against the independently provisioned policy;
- approval expiry and bundle expiry;
- approval ID, nonce, repair/snapshot bindings, and operation ID;
- one-time issuance/consumption/revocation state from the authoritative ledger;
- exact expected ledger commit and externally retained tip digest.

The existing A2 ledger verifier accepts runtime-supplied trust signers, but the repository currently has no production trust roots or event-specific role map. A2/A3 do not dynamically provision those roots. Until an independent trust configuration and role policy exist, approval authorization must remain `UNAVAILABLE`, not inferred from a structurally valid bundle.

The ledger snapshot must be read independently from the fixed authoritative repository/ref. The bundle's `expected_commit_sha` and `expected_tip_digest` are comparison values, never the source of truth.

## 7. Runner identity

GitHub-hosted runner labels or the string `runs-on: ubuntu-24.04` do not independently establish a unique runner identity or immutable machine image digest. P2 must not infer a trusted runner from those labels.

If an independently verifiable runner attestation and image digest are unavailable, report `runner_identity=UNAVAILABLE`. A successful GitHub-hosted workflow run alone does not satisfy the independent-runner requirement.

## 8. Disposition model

The validator must preserve four non-interchangeable states:

| Disposition | Meaning |
|---|---|
| `STRUCTURALLY_VALID` | P1 canonical schema and exact payload-byte checks passed. |
| `AUTHENTICATED` | Independent GitHub run, workflow, artifact archive, payload, and required signer provenance checks passed. |
| `AUTHORIZED` | External policy, signer roles, approval validity, revocation, nonce, operation, and ledger one-time state all passed. |
| `WRITE_READY` | Separate operational gates—trusted runner, branch/ruleset, credential isolation, backup/restore, external checkpoint, and disposable-repository integration tests—passed. |

A later state requires every earlier state. Missing evidence produces an explicit unavailable/blocked result, never a positive inference. None of these states authorizes repair execution.

## 9. Required adversarial tests

The P2 implementation must test at least:

- wrong repository ID/full name and caller-controlled API origin;
- tampered run ID, attempt, workflow ID/path, event, status, conclusion, and source SHA;
- workflow file changed at the same path or retrieved from the wrong ref;
- missing, extra, duplicate, expired, cross-run, or replaced artifact metadata;
- artifact archive digest/size mismatch and extracted payload digest/size mismatch;
- malformed API responses, duplicate JSON keys, pagination loops, page truncation, missing next pages, and API rate-limit/partial failures;
- expired/revoked approval, unknown signer, invalid signature, wrong signer role, insufficient quorum, changed policy digest;
- approval ID/nonce/operation replay and changed payload under a reused operation ID;
- stale ledger commit, stale external tip checkpoint, truncated ledger suffix, and revoked approval;
- missing runner attestation or image digest, which must remain unavailable;
- a proof that every failure is read-only and cannot create an approval, ledger event, source commit, or repair action.

Mocks are required for deterministic API failure injection. They do not replace a read-only integration test against a real completed workflow that publishes actual evidence artifacts.

## 10. Immediate blocker and next implementation slice

The inspected A4-P1 run has no artifacts, and the A4-P1 workflow is a conformance-test workflow rather than an evidence-producing workflow. Therefore P2 cannot honestly claim end-to-end artifact authentication from that run.

The next implementation slice is:

1. Add a read-only GitHub Actions metadata client with strict origin/repository pinning, bounded pagination, bounded downloads, and no write token.
2. Add a pure provenance comparator that consumes independently retrieved run/artifact metadata plus externally provisioned workflow trust configuration.
3. Add archive-versus-payload digest handling without changing P1 field semantics.
4. Add adversarial unit tests for all metadata mismatches and pagination failures.
5. Add a dedicated unprivileged evidence-producing workflow that publishes a deterministic, non-sensitive test evidence bundle and artifact, so P2 can be exercised against a real run.
6. Keep signer-role, approval, ledger-tip, and runner gates blocked until their independent trust inputs are provisioned and verified.

**Current result:** P1 remains `STRUCTURALLY_VALID_UNTRUSTED`. P2 is not yet authenticated, authorized, or write-ready. No privileged writer or repair execution is permitted.


## 11. Implemented P2 provenance slice

The first read-only implementation slice is now committed:

- `audit_engine/decision_ledger/github_provenance.py`
- `tests/semantic_graph/test_m7_5_38_a4_github_provenance.py`
- Updated `.github/workflows/m7_5_38_a4_evidence_bundle_conformance.yml`

The implementation provides:

- A GitHub read-only source client with fixed repository/API coordinates, timeouts, bounded page count, bounded artifact download size, and explicit numeric run/artifact identifiers.
- Run metadata retrieval and comparison of repository ID/full name, run ID/attempt, workflow ID/path, event, status/conclusion, source revision, and branch.
- Workflow file retrieval at the exact run source revision and comparison of its SHA-256 to an externally supplied `TrustedWorkflow` allowlist entry.
- Complete artifact ID/name set comparison, artifact-to-run association checks, expiry rejection, archive-size verification, and archive SHA-256 verification against GitHub's archive digest.
- Strict separation between GitHub ZIP archive digests/sizes and P1 extracted-payload digests/sizes.
- A deliberately limited disposition: `GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED`. It cannot be mistaken for signer authentication or authorization.

The workflow declares `requests>=2.31,<3`, retains `contents: read`, and uses checkout with `persist-credentials: false`. The read-only client strips any Authorization header or session authentication from an injected HTTP session; the public-repository retrieval path is anonymous. No secrets or write permissions were added.

### Conformance evidence

The A4 workflow completed successfully on commit `f60a411839b7bfa8fc5877f600bd13b6dddba114`:

- Run [46262120939](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46262120939)
- P1 structural tests: 11 passed
- P2 provenance tests: 22 passed in the latest run
- Job permissions observed in logs: `Contents: read`, `Metadata: read`
- The workflow's compile, dependency installation, P1 tests, and P2 tests all completed successfully.

These tests include run metadata substitution, wrong repository identity, workflow digest substitution, missing external workflow allowlist, missing/extra/replaced/expired/cross-run artifacts, archive size/digest mismatch, unavailable archive digest, duplicate IDs, archive byte-set mismatch, fixed-source URL rejection, pagination completion/truncation, and bounded archive downloads.

This is deterministic unit/conformance evidence. It is not yet a real evidence-producing workflow integration test.

## 12. Remaining P2 gates

The following are still not implemented or independently proven:

1. A dedicated evidence-producing workflow that publishes a deterministic bundle and one or more real GitHub Actions artifacts. The inspected A4 conformance run 46261317486 had zero artifacts; the A4 conformance workflow is not itself an evidence producer.
2. Real-run integration of the API client, including actual artifact ZIP retrieval and digest comparison.
3. An externally provisioned production trust-root and event-specific signer-role configuration.
4. Approval-record signature verification wired to those external roots, with validity, revocation, quorum, policy digest, and signer-role enforcement.
5. Independent authoritative ledger retrieval and external commit/tip checkpoint comparison.
6. Independently verifiable runner identity and immutable runner-image digest. GitHub-hosted runner labels/image release text are not an independent attestation.
7. A final report combining the four dispositions without collapsing structural validity, GitHub provenance, authorization, and write readiness.

The P2 module currently verifies GitHub run/workflow/artifact provenance only. Its result intentionally does not satisfy the document's broader `AUTHENTICATED` state because signer authority, approval, ledger, and runner evidence remain unverified.

**Current disposition:** P1 structural conformance passed; P2 GitHub provenance comparator and read-only source client are implemented and CI-validated; end-to-end evidence authentication remains incomplete. `AUTHORIZED` and `WRITE_READY` remain unavailable. Repair execution and privileged ledger writes remain disabled.


### Anonymous-source hardening

The client and its regression suite were hardened after the initial 21-test run: an injected HTTP session cannot retain an Authorization header or session authentication. The latest A4 workflow run [46262226164](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46262226164) passed on commit `1ec7dd360a73b78965eb0060f7665522a97f9d51`, with 11 P1 tests and 22 P2 tests passing. The job log confirms `Contents: read` and `Metadata: read` only.


## 13. Real GitHub artifact integration smoke — passed

A dedicated two-workflow path now exercises a completed producer run and a separate envelope-builder run. This avoids the impossible self-reference of trying to embed a workflow's final `completed/success` status in a bundle produced before that same workflow has completed.

### Producer

- Workflow: `.github/workflows/m7_5_38_a4_p2_evidence_producer.yml`
- Workflow ID: `434614366`
- Successful source run: [46264647123](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46264647123)
- Source revision: `bad57fa7d53f5902a9f47696b96578ff8a3c300e`
- Artifact ID: `15311343466`
- Artifact name: `ae-p2-source-evidence`
- GitHub archive size: 363 bytes
- GitHub archive SHA-256: `c9cf7842303c8bce05aa599beb9be5961b03c05655605c21b3b774d6a1889d77`

The producer emits a deterministic, non-sensitive JSON fixture. It has no secrets, no write permissions, and no repair or ledger behavior.

### Envelope builder

- Workflow: `.github/workflows/m7_5_38_a4_p2_envelope_builder.yml`
- Successful builder run: [46264688658](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46264688658)
- Builder revision: `8101bceda57e84fc6930085b2d6a9008785e0fd9`
- Published envelope artifact ID: `15311452841`
- Envelope artifact name: `ae-p2-evidence-envelope`
- Envelope archive size: 1,633 bytes
- Envelope archive SHA-256: `17e728ad2ddda84acd4cb4b7aeb989010c070041bfc488abc013dd85eb93a7d9`

The builder independently retrieved the completed source run, enumerated its artifact metadata, downloaded the source artifact archive, checked the GitHub archive digest and size, extracted the exact `audit-report.json` payload, checked its payload digest/size through P1, fetched the workflow bytes at the source revision, and passed the independently retrieved metadata and bytes to the P2 comparator.

The builder's emitted integration report recorded:

- Source run: `46264647123`
- Source workflow ID/path: `434614366` / `.github/workflows/m7_5_38_a4_p2_evidence_producer.yml`
- Payload size: 263 bytes
- Payload SHA-256: `09a72b587676e5c9e83c85d786401a946730b9526630d72c8e4dd385aa6e1e47`
- Structural disposition: `STRUCTURALLY_VALID_UNTRUSTED`
- GitHub provenance disposition: `GITHUB_PROVENANCE_VERIFIED_NOT_AUTHENTICATED`
- Approval authorization: `UNAVAILABLE_TEST_PLACEHOLDERS`
- Ledger authority: `UNAVAILABLE_NOT_CHECKED`
- Runner identity: `UNAVAILABLE_NOT_ATTESTED`
- `write_ready=false`

### Conformance and permission evidence

The A4 conformance workflow passed on the same implementation revision:

- Run [46264688667](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46264688667)
- P1 structural tests: 11 passed
- P2 provenance tests: 25 passed
- Integration builder Python compilation passed.

The builder job log explicitly reports only `Actions: read`, `Contents: read`, and `Metadata: read`. It uses the ephemeral GitHub Actions token because GitHub's artifact download endpoint returned HTTP 401 for anonymous retrieval. The token is passed only on requests to the fixed `api.github.com` repository endpoint; it is not stored as a repository secret, is not sent to the raw-content host, and is not granted write permissions. Artifact downloads redirect to GitHub's artifact storage; the HTTP client relies on Requests' cross-host redirect handling to strip Authorization on that redirect.

The builder runs automatically on pushes to `stage1/section-uuids` and selects the latest successful run of the fixed producer workflow ID. A workflow-dispatch input can optionally select a specific completed source run. This avoids depending on a manually exposed Run button for the integration smoke.

### Interpretation and remaining boundary

This is the first successful real GitHub Actions artifact retrieval and archive/payload verification. It validates the mechanics of run lookup, archive retrieval, digest/size checking, ZIP extraction, P1 structural inspection, and P2 metadata comparison.

It does **not** establish the full `AUTHENTICATED` state. The workflow digest trust entry is deliberately self-measured from the retrieved workflow bytes for this smoke test; it is not an independently provisioned immutable trust anchor. The policy and approval values are explicit test placeholders. No production signer roots, signer-role map, approval signature, revocation state, authoritative ledger checkpoint, runner attestation, or image digest was supplied or checked.

**Updated disposition:** real artifact integration smoke passed; `STRUCTURALLY_VALID_UNTRUSTED` and GitHub provenance consistency are demonstrated. `AUTHENTICATED` (in the full policy/signature/runner sense), `AUTHORIZED`, and `WRITE_READY` remain unavailable. No ledger write, repair execution, privileged writer, source mutation, merge, or deployment authority was introduced.
