# AE-32C M7.5.38-A4 — Ledger Writer Readiness Preflight

**Branch:** `stage1/section-uuids`  
**Phase:** A4-P0 — design and readiness only  
**Disposition:** preflight specification; no privileged writer implemented or activated  
**A3 prerequisite:** passed — runs 46261010794 and 46261239180 completed successfully  
**Authority:** no production ledger writes, repair execution, repository mutation, commit/merge authorization, or deployment authority

## 1. Purpose and boundary

A4 is intended to integrate a controlled writer for the Git-backed decision ledger. This document defines the security and operational conditions that must be satisfied before any writer workflow is implemented with write capability.

This is deliberately a read-only preflight. It does not add a workflow, secret, signing key, token, environment, branch rule, or ledger record. It does not change the existing SQLite implementation or the A2/A3 adapters.

A3 remains a prerequisite for proceeding to a writer implementation. Its nine targeted tests and the A2 18-test regression suite must be observed passing in the actual A3 Actions run. A workflow file existing on the branch, or a successful local/mock test, is not equivalent to a completed GitHub Actions run.

## 2. Existing controls that A4 must preserve

The current A2/A3 implementation establishes the following boundaries:

- Ledger events are canonical UTF-8 JSON, digest-linked, and Ed25519-signed.
- Verification uses runtime-supplied trust keys and validity/revocation metadata; no production trust roots are provisioned by A2/A3.
- The ledger is reconstructed as one linear predecessor chain. Forks, missing predecessors, cycles, duplicate identifiers, and orphaned records are rejected.
- Approval issuance and consumption are distinct events. Consumption binds the approval ID, nonce, signed-record digest, and operation ID.
- Git appends are based on an expected commit, create a single-parent commit, and update the ref with `force: false`.
- A stale writer must surface a conflict. It must not silently rebuild a different decision or blindly retry.
- Ambiguous transport outcomes may be classified as success only after rereading the authoritative ref and finding the exact event bytes.
- The existing AE-29 SQLite API remains supported.
- A valid approval/ledger receipt is evidence of a decision, not permission to execute a repair.

A4 must not weaken any of these invariants.

## 3. Proposed writer separation

If and only if A3 is CI-validated, a future writer design should separate three stages:

1. **Evidence preparation (unprivileged):** accept a bounded evidence bundle and produce a canonical validation report. This stage has no write token or signing key and cannot update the ledger.
2. **Independent validation (unprivileged):** verify source revision, workflow identity, evidence digests, schema versions, policy digest, approval state, expiry, and all required signatures against trust material supplied outside the submitted bundle. Reject missing, stale, mismatched, or unknown fields. This stage has no write token.
3. **Append operation (privileged, separately gated):** accept only a validation result bound to the exact immutable evidence bundle and exact expected ledger commit. Re-read and revalidate the current ledger tip immediately before append; append one event; use a non-force fast-forward update; reread and verify exact event bytes. No repair or source-edit capability is present.

The privileged stage must not execute repository-controlled test code, build scripts, package hooks, pull-request code, or arbitrary artifacts while a write credential is available. It must not trust a boolean such as `validated=true` supplied by the caller. The validator's output must itself be authenticated or recomputed inside the trusted writer boundary.

## 4. Workflow trigger and checkout constraints

A future writer workflow must not run on `pull_request` or on arbitrary pushes to a branch whose workflow/code can be modified by the same untrusted change being evaluated.

The preferred initial trigger is an explicit manual dispatch against the protected `stage1/section-uuids` ref, after the evidence has been produced by a separately completed read-only workflow. The dispatch inputs should identify immutable run/revision/artifact identifiers, not contain executable scripts or arbitrary repository paths.

The privileged job must pin its trusted implementation revision. It must not check out a pull-request head or a caller-selected arbitrary ref while holding write authority. If a checkout is unavoidable, it must be limited to a previously reviewed, immutable trusted revision and only the minimal code required for ledger serialization and append.

The workflow must use explicit job-level permissions. Every job defaults to no write permissions; only the append job may receive the narrowest available write credential, and only after all non-privileged validation jobs succeed and any required human approval is granted.

## 5. Permission reality: GitHub tokens are not path-scoped

The ledger adapter hard-codes its record path to:

`audit_engine/decision_ledger/records/<event_id>.json`

That is an application-level path restriction. It is not a GitHub authorization boundary.

A GitHub Actions `contents: write` permission, or a GitHub App installation token with repository Contents write permission, is repository-scoped rather than restricted to that one directory. A compromised writer process could therefore attempt to modify other repository content unless additional repository controls prevent it.

Consequently, the future implementation must not claim that the token itself is path-limited. Before enabling it, the project must examine the actual branch/ruleset configuration, bypass actors, administrator bypass, token issuer, installation scope, and every ref the credential can update. If those controls cannot confine the credential to the intended ledger operation, the writer must remain disabled. A separate repository or externally administered writer would provide stronger separation but is not assumed in this repository-local design.

## 6. Evidence bundle contract

Before a writer can be built, the evidence bundle must have a versioned, closed schema. At minimum it must bind:

- repository identity and exact source commit SHA;
- workflow identity, workflow file digest, run ID, attempt number, event type, and conclusion;
- validator implementation revision and schema version;
- exact artifact names, digests, sizes, and provenance;
- audit/test result digests and the rules/policy digest used;
- approval-record bytes or immutable reference, approval ID, nonce, expiry, and signer identity;
- runner identity and runner-image digest, where the claim is available and independently verifiable;
- exact expected ledger commit SHA and expected ledger tip digest;
- creation time, expiry, and a unique operation ID.

Unknown fields must be rejected unless a schema-version migration explicitly allows them. Every digest must be recomputed from the bytes actually consumed. A run ID or artifact name alone is not evidence integrity. If GitHub-hosted runner identity or image provenance cannot be independently established, the field must be marked unavailable and the evidence must not be promoted to an independently trusted runner attestation.

The bundle must not be allowed to supply or override the trust roots, signer roles, validity windows, revocation state, or policy that validates itself.

## 7. Conflict, replay, and ambiguous-outcome rules

A future writer must preserve the A2/A3 protocol:

- Pin the exact ledger commit and tip digest used during validation.
- Reject if the authoritative ref or tip changes before append.
- Never use force updates.
- Never blindly retry a stale append against a newly read tip.
- Re-evaluate the approval and evidence against the new snapshot before a new append attempt.
- Use a stable operation ID for recovery; a repeated identical operation may recover its exact existing receipt, but a changed payload under the same ID must be rejected.
- After a timeout or lost response, reread the authoritative branch and classify success only if the exact event path and bytes are present and the full chain verifies.
- If the outcome cannot be proved, report an ambiguous outcome and stop. Do not infer success from a created blob, tree, or unreachable commit object.

A writer must also reject replay across workflow reruns, artifact replacement, changed source revisions, changed policy digests, expired approvals, revoked signers, and stale expected tips.

## 8. Required pre-activation review

No privileged writer may be activated until all of the following are independently reviewed:

1. A3 Actions run passes both the A3 adapter suite and A2 regression suite on the exact current A3 source revision.
2. Production trust roots and event-specific signer authority mappings are provisioned outside repository-controlled input, with validity, revocation, rotation, and expiry procedures.
3. The evidence schema and validator are implemented and tested against tampering, substitution, truncation, replay, stale artifacts, invalid signatures, and unknown fields.
4. The privileged job is demonstrably isolated from untrusted repository code and untrusted artifacts.
5. The exact GitHub token/App permissions and branch rules are inspected. The review explicitly documents that repository Contents write is not path-scoped.
6. Branch protection/rulesets, bypass actors, administrator bypass, and permitted ref updates are verified.
7. Real GitHub append tests cover a successful append, competing writers, stale parent, lost response after successful ref update, lost response before ref update, duplicate operation, and exact-byte recovery. These tests must run only in a disposable test repository or otherwise explicitly designated non-production ledger.
8. Backup, restore, external tip checkpoint, and recovery procedures are demonstrated.
9. The final workflow and all referenced actions are pinned and reviewed; write credentials are unavailable to validation jobs.
10. A human explicitly authorizes enabling the privileged writer after reviewing the evidence.

Passing this list is a readiness decision, not permission for the audit engine to execute repairs.

## 9. Acceptance tests for the future A4 implementation

The implementation phase must add structural and behavioral tests, including:

- workflow trigger and permission assertions;
- no write credential in preparation/validation jobs;
- no pull-request head checkout in the privileged job;
- immutable source/run/artifact binding;
- recomputation of every evidence digest;
- trust-root and signer-role separation from submitted evidence;
- event-specific authorization and expiry/revocation handling;
- path confinement in the adapter plus explicit tests demonstrating the broader token permission limitation;
- expected-tip and expected-commit conflict behavior;
- replay, idempotency, and changed-payload rejection;
- lost-response recovery on both sides of the ref update;
- exact event bytes and full-chain verification after append;
- failure isolation and no late write after cancellation;
- proof that no repair, source edit, merge, or deployment action is available to the writer.

Mocks are useful for deterministic failure injection, but they do not replace the disposable-repository integration tests.

## 10. Current disposition and next gate

**A4-P0/P1 is complete and read-only.** The evidence-bundle structural validator, schema, tests, and conformance workflow are committed. Run [46261239216](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46261239216) passed on commit c80cb8209205176c0d5eb677ca3dc049882d012a; the log reports 11 tests passed. The A3 regression workflow also passed on that revision in run [46261239180](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46261239180).

The validator verifies canonical bundle structure and exact attached artifact bytes, but its only positive disposition is `STRUCTURALLY_VALID_UNTRUSTED`. It does not authenticate run metadata, trust roots, signer roles, approval validity, runner identity, or the authoritative ledger tip. It cannot authorize a write.

**Next gate:** implement the independent read-only evidence authenticator that retrieves run/artifact metadata from GitHub and compares it to the bundle, while sourcing trust roots and signer-role policy outside the bundle. The privileged writer remains unimplemented until that validator, production trust provisioning, branch/ruleset review, independent runner evidence, disposable-repository write tests, and backup/recovery controls are proven.

Repair execution remains disabled.
