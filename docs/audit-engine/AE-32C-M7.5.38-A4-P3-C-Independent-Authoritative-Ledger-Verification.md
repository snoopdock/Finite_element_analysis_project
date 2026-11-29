# AE-32C M7.5.38-A4-P3-C — Independent authoritative-ledger verification

**Branch:** `stage1/section-uuids`  
**Status:** implementation and conformance tests added; execution result pending  
**Disposition:** authoritative Git ref and checkpoint-chain verification only. No repair, repository-write, merge, deployment, or production-approval authority.

## 1. Purpose and trust boundary

P3-C retrieves the ledger from the repository/ref named by the externally pinned trust configuration. It does not accept a ledger snapshot, repository name, branch name, or checkpoint supplied by an evidence bundle as authority.

The verifier performs these checks in order:

1. The trust configuration is current at the supplied verification time.
2. The configured ledger repository is the repository whose numeric ID and canonical full name are pinned in the trust configuration.
3. The configured ref is a fully qualified branch ref (`refs/heads/...`) and GitHub reports that exact ref targeting a commit.
4. The checkpoint commit and current ref commit are fetched by their exact object IDs.
5. Both commit trees are retrieved recursively. A missing, malformed, or `truncated` tree response fails closed. Only direct blobs in `audit_engine/decision_ledger/records/` are admitted as ledger records.
6. Every record blob is fetched and checked against its tree-declared size, with per-record, total-byte, tree-entry, and API-call bounds.
7. Both snapshots are verified with the P3-B role-aware signature, event schema, event-time key validity, revocation, quorum, and hash-chain verifier.
8. The checkpoint snapshot must terminate at the externally pinned checkpoint event-tip digest.
9. The current event chain must contain the checkpoint's entire ordered event-digest sequence as an exact prefix. This detects truncation, substitution, and event-chain forks.
10. Git commit parent objects are traversed from the current commit. The checkpoint commit must be an actual reachable ancestor. The traversal supports merge commits and is bounded to 10,000 distinct commits. It does not infer ancestry from branch names or commit timestamps.

The result distinguishes an unchanged checkpoint from a verified descendant:
- `AUTHORITATIVE_LEDGER_CHECKPOINT_CURRENT`
- `AUTHORITATIVE_LEDGER_VERIFIED_CHECKPOINT_DESCENDANT`

A ledger can have a cryptographically valid event chain and still fail P3-C because its Git ref is stale, moved back, pointed at another history, or no longer contains the externally pinned checkpoint prefix.

## 2. Implementation

New module: `audit_engine/decision_ledger/github_authority.py`

Public API:
- `GitHubLedgerReadSource` — fixed-origin, read-only GitHub API retrieval.
- `verify_authoritative_ledger(config, now_epoch, ...)` — repository/ref, commit ancestry, checkpoint, and event-prefix verification.
- `AuthoritativeLedgerVerification` — structured verification disposition and exact commit/tip/count values.
- `AuthoritativeLedgerError` — fail-closed error type.

The source is pinned to `https://api.github.com`, rejects redirects, strips ambient session credentials, and only sends an explicitly supplied token to the fixed API origin. It performs GET requests only. The recursive Git-tree endpoint is not paginated; its `truncated` flag is mandatory and any truncated or unconfirmed result is rejected. Blob retrieval and ancestry traversal are bounded by explicit record-size, total-size, entry-count, ancestry-depth, and API-call limits. There is no unbounded page-following loop.

GitHub's API is the retrieval and Git-object inspection mechanism, not the external trust root. The external trust-configuration digest and checkpoint commit/tip remain separately provisioned. The verifier does not treat GitHub's branch name, a successful API response, or a valid signature chain alone as sufficient authority.

## 3. Current trust-configuration v1 limitation

The current v1 trust configuration has a numeric repository ID for its primary `repository` field, but only a full-name string for `ledger.repository`. P3-C therefore currently requires `ledger.repository == repository.full_name` and verifies that repository's numeric ID. It fails closed for a separate ledger repository rather than silently treating a mutable owner/name string as a numeric identity pin.

If the ledger is later moved to a separate repository, introduce a separately versioned trust-configuration schema with an explicit `ledger.repository_id`; do not weaken this check or infer the ID from a response.

The existing schema's event signer/quorum fields remain cryptographic role controls. They do not imply multiple human auditors. The intended operating model is one deterministic audit program with bounded LLM/solver analysis components. Distinct signing roles should correspond to actual trust boundaries (for example, an approval authority or a trusted runner), not an invented auditor committee. A configured quorum of one is sufficient where the envelope and trust policy define one authorized signer. LLMs and solvers may propose candidate explanations or actions, but do not change deterministic policy outcomes or grant authority.

## 4. Tests and conformance

New suite: `tests/semantic_graph/test_m7_5_38_a4_authoritative_ledger.py`.

Coverage includes:
- exact checkpoint and valid descendant;
- ref still at the checkpoint;
- wrong repository numeric identity;
- substituted ref identity;
- moved-back and unreachable commit histories;
- checkpoint reachable through a non-first merge parent;
- checkpoint event-tip digest mismatch;
- missing/truncated event-chain prefix;
- event-chain fork;
- tampered event bytes;
- truncated recursive Git tree;
- missing checkpoint commit / API error;
- separate ledger repository rejected when its numeric ID is not pinned; and
- API-call bound plus ambient-session credential stripping.

The existing A4 conformance workflow now compiles the package and runs this new suite. It retains `permissions: contents: read`, checkout with `persist-credentials: false`, and no writer token or mutation step.

## 5. Non-claims and next gates

P3-C does not:
- prove the trust-configuration delivery channel or external digest pin's deployment custody;
- establish runner identity or immutable runner-image attestation;
- make GitHub-hosted runners independent or trusted;
- authorize approval issuance/consumption in a production ledger;
- execute repairs or permit repository contents writes, commits, merges, or deployment; or
- replace the existing SQLite AE-29 implementation.

The next gate remains independent runner attestation and its evidence-binding contract. It must not treat a GitHub-hosted runner label, workflow text, or release string as an attestation. The trust roots and verifier for runner identity and immutable image digest must be established before any privileged writer is considered.

**Validation caveat:** tests are authored and wired into the read-only workflow. Their execution result must be checked from the resulting Actions run before this slice is marked validated.
