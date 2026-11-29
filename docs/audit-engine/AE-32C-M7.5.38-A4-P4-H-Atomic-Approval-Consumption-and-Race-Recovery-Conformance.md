# AE-32C M7.5.38-A4-P4-H — Atomic Approval Consumption and Race/Recovery Conformance

## Status

Implementation and conformance coverage added on `stage1/section-uuids`. This milestone is a deterministic transaction-coordinator contract exercised against an in-memory Git-CAS fake. It does not perform a live ledger write, issue a GitHub write token, execute a repair, or authorize repository mutation.

## Why P4-H follows P4-G

P4-G establishes that a signed approval is present, unconsumed and unrevoked in a point-in-time authoritative ledger snapshot. That check alone is not atomic: two consumers can both observe the same unconsumed state. P4-H closes that race at the ledger transition boundary using an expected-commit compare-and-swap append and a stable operation ID.

## Implementation

New module: `audit_engine/decision_ledger/approval_consumption.py`

Public API:
- `consume_approval(...)`
- `ApprovalConsumptionReceipt`
- `ApprovalConsumptionError`
- `ApprovalOperationConflict`

The coordinator:
1. Requires the exact expected commit supplied by the preceding authoritative verification. If the initial ref is already stale, it rejects and requires a fresh P4-G verification.
2. Reconstructs and verifies the full signed ledger before acting.
3. Treats `operation_id` as an idempotency key. A matching prior consumption returns the original event identity/digest; reusing the ID with a different approval, nonce or approval-record digest is rejected.
4. Checks issuance binding, consumed/revoked state and expiry at the consumption boundary.
5. Builds a signed `approval_consumed` event linked to the current tip and delegates the append to the existing `append_event` / `GitLedgerStore` CAS contract.
6. On a CAS conflict, re-reads the authoritative snapshot, proves the new Git commit is a descendant of the previously verified commit, checks the old event chain is an exact prefix, verifies the full chain again, and re-evaluates all state before a bounded retry. It never blindly replays the old predecessor decision.
7. On an ambiguous response, re-reads authority and recovers only if the exact operation ID and payload are present in the verified chain. A replay carrying the original stale expected SHA is accepted only when Git ancestry proves the current ref descends from that SHA. If authority cannot classify the result, it fails closed.
8. If an ambiguous write response is followed by an authoritative read that proves the operation is absent and the ref is unchanged or a verified descendant, it may retry within the same bounded budget. It never treats a missing event in an unverified or non-descendant ref as proof of failure.
9. Returns an immutable event receipt with explicit `execution_authorized=false` and `repository_mutation_authorized=false`.

Existing SQLite AE-29 interfaces are not changed. The existing GitHub adapter remains an optional store implementation; this milestone does not activate it with credentials.

## Race and failure coverage

New suite: `tests/semantic_graph/test_m7_5_38_a4_approval_consumption.py`

Coverage includes:
- concurrent consumers sharing one initial expected commit: exactly one consumption event;
- stale initial expected commit;
- response loss after the append committed and authoritative recovery;
- retry after known success returning the same event receipt;
- operation-ID reuse with a changed request;
- expiry at the consumption boundary;
- revocation winning the CAS race;
- unrelated append conflict followed by full re-read/re-evaluation;
- branch rewind and independently rooted fork during the CAS window;
- bounded retry exhaustion and expiry changing between initial verification and append;
- ambiguous pre-commit transport outcome followed by authoritative-ref recheck and bounded retry;
- unavailable authority failing closed;
- receipt non-authorization invariants.

The GitHub store now exposes a read-only `is_descendant` check using the GitHub compare-commits API. A changed ref is not treated as an ordinary concurrent append unless the exact previously verified commit is its Git ancestor and the complete old ledger event sequence remains an exact prefix. This rejects branch rewinds and forks even when the replacement branch contains a self-consistent-looking ledger.

The tests use an in-memory fake implementing atomic expected-tip semantics and explicit parent ancestry. They do not prove GitHub's production API availability, branch protection configuration, or operational credential isolation.

## Transaction semantics and limits

Git is treated as an append-only versioned object store with a single-ref expected-tip CAS, not as a relational transaction database. A winning event is ordered by the branch's linear event chain. If revocation commits first, consumption rejects; if consumption commits first, the existing ledger rules reject later revocation of a consumed approval. Concurrent unrelated appends cause a conflict and a fresh evaluation.

The operation ID is durable because it is embedded in the signed consumption event. Recovery is based on the verified authoritative event, not on a client-side cache or an HTTP response. The receipt's commit field is the authoritative commit observed during acknowledgement/recovery; if later events have advanced the ref, it is not asserted to be the unique commit that first introduced the event.

P4-H does not provide cross-ref atomicity, distributed locking, or protection against an administrator rewriting the authoritative branch outside the configured trust/checkpoint model. The caller must continue to verify the configured repository/ref/checkpoint and ledger ancestry. The Python coordinator and its result objects are not process-isolation or unforgeable-capability boundaries.

## Security boundary

No writer credential is created or granted. No privileged workflow is introduced. No untrusted PR code runs in a credential-bearing job. No repair executor, merge authority, deployment authority or repository mutation permission is enabled. The GitHub conformance workflow remains `contents: read`.

## Validation

The workflow adds a dedicated P4-H test selection. The result must be taken from the GitHub Actions run attached to the commit that includes this report and workflow update. A passing fake-store suite is conformance evidence for the coordinator contract, not live production approval consumption.

## Exit criteria for later live acceptance

Before any production consumption integration:
- provision and externally pin genuine trust configuration and ledger checkpoint;
- invoke P3 and P4-G against the current authoritative ref immediately before consumption;
- ensure the write adapter uses expected-tip non-force fast-forward CAS and bounded retry;
- isolate any write credential from PR-controlled code and untrusted artifacts;
- verify the real GitHub API lost-response and concurrent-ref behavior under a separately controlled exercise;
- retain and independently verify immutable consumption receipts;
- keep repair execution and repository mutation authorization as separate future gates.


## Observed validation result

The final implementation/test revision was `53d59703c3b840e2eda11dad4ab7efaf84152557`. GitHub Actions run [46282039921](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46282039921) completed successfully on `stage1/section-uuids` (workflow ID `434590268`, attempt 1).

- Both jobs succeeded: `Verify untrusted evidence and trust-input contracts`; `Create and verify GitHub-native provenance`.
- All **159 tests passed** across the 11 conformance selections. The new P4-H suite contributed **13 passing tests**.
- Python compilation of `audit_engine/decision_ledger` and the existing integration-bundle builder succeeded.
- GitHub-native attestation `73726407` was created for the conformance receipt and successfully verified by the workflow.
- Conformance receipt artifact ID: `15318586795`, SHA-256 `46c4ec3b5b30c74efc496019f2c620843c73230824f03ade9a01b82aa283fc48`.
- Attestation-verification artifact ID: `15318890172`, SHA-256 `dd8064777a0eeaf6912f91dbbd03baca86564abe569c2a834f415f84accbc8dc`.

The run used GitHub-hosted runners and fake Git-store tests. **No live approval was consumed and no repository ledger mutation was performed.** The active branch tip at final review was `53d59703c3b840e2eda11dad4ab7efaf84152557`; `main` remained at `6db56ee2281577c034c0a15a2d27a9a9fa55c0e3`. No new branch was created.
