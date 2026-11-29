# AE-32C M7.5.38-A4-P4-B — One-time runner challenge binding in the ledger

**Branch:** `stage1/section-uuids`  
**Status:** event schema, replay detection, and conformance tests validated (run 46270455070)  
**Disposition:** ledger verification rejects reuse of a runner-attestation challenge nonce. No challenge issuance or ledger-write authority is provided.

## 1. Purpose

P4-A verifies a signed runner-attestation statement against an externally pinned attestor trust document and an expected execution context. Its challenge nonce is supplied by the caller. A pure signature verifier cannot, by itself, determine whether that nonce was already consumed by a previous accepted attestation.

P4-B adds durable-ledger semantics for the acceptance record so that a future, separately authorized writer can record a one-time challenge consumption and subsequent ledger verification can reject replay.

This remains a deterministic system operation. The nonce is associated with one repository/workflow/run-attempt/job/artifact execution. It is not a human approval or an auditor vote.

## 2. Backward-compatible event contract

The existing `runner_attestation_accepted` event retains its original required fields:
- `attestation_id`
- `attestation_sha256`
- `source_revision`
- `workflow_run_id`
- `runner_id`
- `runner_image_digest`

A new optional binding group is admitted. If any member is present, all must be present:
- `challenge_nonce`
- `workflow_id`
- `workflow_path`
- `workflow_sha`
- `workflow_sha256`
- `run_attempt`
- `job_id`
- `subject_sha256`
- `measurement_evidence_sha256`
- `attestor_key_id`

Each field is type- and digest-validated. This all-or-none rule prevents partially bound events from being mistaken for full execution attestations. Historical records using the original event shape remain verifiable.

## 3. Replay detection

During full ledger reconstruction, the verifier tracks challenge nonces from enriched `runner_attestation_accepted` events. Reuse of a nonce by a second accepted event is rejected with:

`runner_attestation_challenge_reused`

Attestation IDs continue to have their existing independent uniqueness check. A unique attestation ID cannot be used to bypass challenge single-use semantics.

The check is performed over the entire verified append-only event chain, not only the latest record. Therefore, a later event cannot reuse a challenge consumed by an earlier event while retaining a valid chain.

## 4. Authority boundary

P4-B adds no writer function and performs no GitHub API write. It does not issue random challenges, maintain a pending-challenge registry, or atomically consume a challenge in production. The tests construct signed ledger snapshots to prove the event semantics.

A future writer must not be enabled until:
1. a separate challenge coordinator issues unpredictable per-execution nonces;
2. the coordinator binds each nonce to the exact expected repository/workflow/run-attempt/job/subject;
3. nonce issuance and consumption use durable atomic compare-and-swap semantics;
4. the writer independently verifies P3-C authoritative-ledger freshness immediately before append;
5. the writer appends the enriched acceptance event with the expected commit/tip as a lease;
6. ambiguous write outcomes can be recovered by re-reading the authoritative ledger; and
7. the writer runs only after the independent attestor and runner evidence have been proven end-to-end.

The Git-backed ledger's event verifier can reject a duplicate nonce once both events are present, but that alone is not a substitute for an atomic one-time append operation under concurrency. The future writer must use the ledger's existing expected-commit/fast-forward CAS path and idempotent recovery semantics.

## 5. Tests

The role-aware ledger suite passed in run `46270455070` and now tests:
- acceptance of one enriched runner-attestation event with a fresh nonce;
- rejection when a second event reuses that nonce, even with a different attestation ID; and
- the event-specific signature quorum behavior from P3-B.

The full A4 conformance workflow also runs the P4-A DSSE verifier suite. Run `46270455070` passed all six A4 suites (106 tests total), including the challenge replay test and 27 P4-A verifier tests. The workflow remains read-only, with `contents: read` and checkout credentials disabled. No attestor secret, challenge secret, signing key, writer token, or mutation step was introduced.

## 6. Non-claims and current GitHub-only boundary

P4-B does not prove a live attestor's hardware-evidence validation, issue or consume production challenges, establish an independent runner provider, or authorize any privileged write. P4-A's signed attestor claim still requires a real platform-specific evidence verifier and evidence-retention integration.

The project has no external attestation infrastructure. P4-C therefore adds GitHub-native artifact provenance without pretending that it consumes P4-B's runner challenge. A GitHub artifact attestation must not be recorded as a `runner_attestation_accepted` ledger event: the evidence types and guarantees differ.

P4-B remains a valid replay-detection rule for the legacy external-attestor event shape, should that optional adapter ever be deployed. It is dormant in the current GitHub-only execution path. No production challenge coordinator, writer, repair executor, or mutation authority is enabled.
