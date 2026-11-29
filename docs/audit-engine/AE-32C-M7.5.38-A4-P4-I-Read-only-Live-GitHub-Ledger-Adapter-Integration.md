# AE-32C M7.5.38-A4-P4-I — Read-only Live GitHub Ledger Adapter Integration

## Status

The live integration probe and adapter integrity tests are implemented on `stage1/section-uuids`. The workflow is intentionally read-only and uses only the workflow's `GITHUB_TOKEN` with `contents: read`. It does not create Git objects, update refs, append ledger records, or request write permission.

## Repository state discovered

At implementation time, `audit_engine/decision_ledger/records/` contained only `README.md`. The README explicitly states that no authoritative records are provisioned. P4-I therefore does not manufacture sample approvals or populate the authoritative ledger. It verifies the real repository read path and records the result as:

`EMPTY_UNPROVISIONED_UNCHECKPOINTED`

There are no live approval signatures or lifecycle transitions to verify yet.

## Adapter hardening

Updated `audit_engine/decision_ledger/github_store.py`:

- Requires the blob API response SHA to equal the SHA referenced by the recursive Git tree.
- Removes only permitted ASCII whitespace from GitHub's base64 representation and decodes with strict validation.
- Recomputes the Git object SHA-1 over `b"blob " + decimal_length + NUL + raw_bytes` and compares it with the tree entry.
- Fails closed on identity substitution, malformed base64, content substitution, or truncated recursive trees.
- Existing compare-commits ancestry validation remains read-only.

New mocked adapter tests:
`tests/semantic_graph/test_m7_5_38_a4_github_store.py`

They cover valid blob retrieval, blob identity substitution, content digest mismatch, malformed base64, truncated tree rejection, positive ancestry, divergent history, comparison identity substitution, and same-commit ancestry without an HTTP request. The tests assert the read path uses GET requests only.

## Live integration probe

New script:
`scripts/audit_engine/verify_a4_github_ledger_readonly.py`

It:
1. Pins the expected repository and `stage1/section-uuids` branch.
2. Uses `GitHubGitStore` against the real GitHub API.
3. Reads the branch ref, commit, recursive tree and ledger-directory blob.
4. Verifies the empty ledger with the deterministic ledger verifier.
5. Requires the workflow source commit to equal or be an ancestor of the observed branch ref.
6. Rejects any event records until external trust roots, a checkpoint and a separate acceptance plan are provisioned.
7. Emits a machine-readable receipt with no credentials.

New workflow:
`.github/workflows/m7_5_38_a4_github_ledger_readonly.yml`

Triggers on push to `stage1/section-uuids` and supports `workflow_dispatch`. It has:
- `permissions: contents: read` only;
- no PR trigger;
- checkout with `persist-credentials: false`;
- a read-only API token passed only to the probe process;
- no write step, no attestation write permission, and no secret other than the ephemeral GitHub token;
- a retained JSON integration receipt.

The existing A4 conformance workflow now also runs the adapter's mocked integrity suite.

## What this proves

A successful live run proves that, at that run's observation time:
- the GitHub adapter can read the selected branch ref and commit;
- the recursive tree is complete;
- ledger-directory blobs are identity- and content-digest checked;
- the live ledger directory matches the documented empty/unprovisioned state;
- the observed ref is the same commit as, or a descendant of, the workflow source revision.

It does **not** prove:
- an externally pinned ledger checkpoint exists;
- any approval or other event signature has been accepted from a live ledger;
- the branch is protected against administrators or force-push by policy;
- production CAS append, lost-response recovery or concurrency against GitHub's write API;
- a writer credential is safely isolated;
- any repair, merge, deployment or repository mutation is authorized.

## Validation

The exact Actions run, test count, receipt artifact ID and branch commit are recorded here after the workflow completes. A mocked adapter suite and a successful live read-only smoke are separate evidence items; neither is described as live write validation.

## Security and non-authority

No event is appended. No live ledger mutation occurs. No write permission is granted. The probe explicitly returns `write_attempted: false`, `write_authority_requested: false`, `execution_authorized: false` and `repository_mutation_authorized: false`.
