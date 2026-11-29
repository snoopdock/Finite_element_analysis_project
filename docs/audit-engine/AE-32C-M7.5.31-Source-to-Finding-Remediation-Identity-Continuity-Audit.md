# AE-32C M7.5.31 — Source-to-Finding and Remediation Identity Continuity Audit

**Disposition:** Corrected audit — AE-32C source-to-finding identity is implemented; cross-pipeline remediation and final-dossier continuity remain incomplete  
**Branch:** `stage1/section-uuids`  
**Audited revision:** `53b268b28f722fc020212112ee8a5d8b8ebff16b`  
**Exact-source workflow:** [46218857112](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46218857112), conclusion `success`  
**Authority:** architecture audit only; no finding truth, remediation authorization, release approval, or production approval

## 1. Decision

The repository already implements a source-bound AE-32C pipeline:

`verified Git source manifest → source-bound graph snapshot and coverage → rule-bound finding ledger → trusted artifact validation → run-identity record`.

A new generic `SourceGraphIdentity` model would duplicate existing contracts and is **not** the next implementation.

The unresolved continuity is between separate architectural paths:
- AE-32C's source-bound finding ledger;
- the newer G3 `AuditFinding` / verification-receipt model;
- M7.5 persistent epistemic coverage and cross-layer obligation packages;
- AE-06's legacy remediation assessment; and
- the final detached audit dossier / trusted publication lifecycle.

These are not interchangeable records. The next work should define a narrow, source-bound remediation decision contract that consumes the AE-32C finding ledger, or explicitly document why a particular consumer does not need one. It must not introduce a universal package consumer or persistence layer merely to join identifiers.

This is a separate scoped continuation. It does not reopen the M7.4 frozen-baseline workstream.

## 2. Existing AE-32C source-to-finding chain

### 2.1 Source snapshot

`tools/ae32c_source_snapshot_manifest.py` captures the exact commit OID, root tree OID, complete Git tree inventory, blob object identities and content digests. It derives `source_snapshot_id` and `manifest_sha256`, then performs postflight verification against the expected source revision.

### 2.2 Graph snapshot and source coverage

`tools/ae32c_graph_snapshot.py`:
- independently verifies source-manifest schema, digest, inventory digest, source snapshot identity and expected commit;
- reads the pinned Git objects through `GitObjectSourceProvider`;
- checks graph builder and projection contract versions;
- canonicalizes the graph while preserving parallel edge occurrences;
- accounts for every Git tree entry in a graph-coverage manifest;
- compares represented file-node hashes with exact source-inventory content hashes;
- rejects uncommitted graph paths, dangling edges and source-to-graph digest mismatches;
- incorporates graph content digest, coverage digest, source snapshot ID, commit/tree OIDs, builder identity and LFS attestation identity into `graph_snapshot_id`.

The coverage contract distinguishes represented, excluded and unaccounted source units. A successful graph build is not itself proof of completeness. Negative findings remain denied by default.

### 2.3 Rule-bound finding ledger

`audit_engine/semantic_audit/ae32c/rule_contracts.py` implements `build_finding_ledger(...)` and `verify_finding_ledger(...)`.

For each finding, the binder:
- resolves an exact versioned rule contract from the content-addressed registry;
- checks every evidence path against the exact source inventory;
- requires the path to be represented in graph coverage;
- checks source content SHA-256 equality;
- requires the corresponding `file:<path>` graph node;
- validates line references and required evidence kinds;
- evaluates rule-specific extractor/source coverage;
- leaves absence and mixed-polarity claims at `ABSTAIN` when no query-specific closed-world contract is established.

Each finding identity binds rule ID/version, source snapshot ID, graph snapshot ID, severity, title, statement, limitation, canonical evidence references and claim status/reason. The ledger binds source and graph snapshot IDs plus the rule-registry digest. The graph manifest embeds the ledger and verifies its digest and source/graph identity bindings.

This is an implemented source-to-finding identity path. Its status is **structurally evidence-bound**, not semantically entailed or true. The ledger is derived evidence, not canonical repository authority.

### 2.4 Task/run identity and trusted publication

`audit_engine/semantic_audit/ae32c/publication.py` defines an immutable run record binding:
- repository and exact source revision;
- source snapshot ID and graph snapshot ID;
- rule-registry digest and finding-ledger digest;
- publication-configuration digest;
- workflow run ID, run number and attempt; and
- terminal outcome.

`audit_engine/semantic_audit/ae32c/trusted_artifact.py` validates untrusted upstream artifact bytes, source and graph schemas, coverage cross-bindings, finding-ledger integrity and workflow-run metadata before constructing that record.

The trusted publisher workflow `.github/workflows/ae32c_trusted_publisher.yml` is intentionally inert unless `AE32C_TRUSTED_PUBLISHER_ENABLED == 'true'`. It also only accepts a successful push run from the repository's default branch (`main`). This is a deployment/publication gate, not a failure of the source-to-finding binding.

### 2.5 Exact-source validation on this revision

Workflow [46218857112](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46218857112) ran against `53b268b28f722fc020212112ee8a5d8b8ebff16b` and completed successfully.

All ten dedicated test suites passed (107 tests total):
- source snapshot manifest: 8;
- immutable Git-object source provider: 22;
- LFS payload provenance: 5;
- recursive submodule/LFS accounting: 5;
- graph snapshot identity and coverage: 17;
- rule coverage and finding provenance: 9;
- freshness-guarded publication state machine: 8;
- durable GitHub publication backend: 6;
- trusted publication artifact validation: 18;
- trusted publisher orchestration: 9.

The live capture step produced:
- source snapshot ID: `39a197586cb37c361b87a592fba7416522b22c1631135afea65f9efbc6829709`;
- source commit: `53b268b28f722fc020212112ee8a5d8b8ebff16b`;
- root tree: `f36b1d165a08ce87dbed5565682d07fb2dd3b211`;
- source inventory digest: `edb7831ecb5f966e053f843a068b37352306d78166561fba0df42ed1b5a42eb8`;
- graph snapshot ID: `14b50ec2c4ec9873392f7a301343a7a5167a73b0c7ba928c5913b4a1e0e8f8b2`;
- graph content digest: `bf03c860f7134aeca418a096fc1a8e88e692b2683171dc4e3ea3d1df08dfc23d`;
- graph coverage: `COMPLETE_WITH_DECLARED_EXCLUSIONS`;
- source units: 2,191; represented: 2,123; unaccounted: 0.

The source manifest was postflight-verified after graph projection. Recursive submodule accounting found zero gitlinks; it did not claim recursive submodule content verification. Artifact [15292918707](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46218857112/artifacts/15292918707) contains the source manifest, graph snapshot manifest and submodule/LFS accounting report.

This workflow run captured and uploaded source/graph evidence on `stage1/section-uuids`. It did not invoke the trusted publisher: that workflow is restricted to successful default-branch push runs and remains gated by the repository variable. Therefore no durable current-publication record is claimed for this stage1 run.

## 3. Distinct identity paths that must not be conflated

### 3.1 G3 `AuditFinding` and verification receipts

The G3 model in `audit_engine/semantic_audit/findings/` binds findings to verification receipts, obligations, evidence IDs, graph fingerprints and semantic-context fingerprints. It does not carry the AE-32C `source_snapshot_id`, `graph_snapshot_id` or finding-ledger digest as fields.

This is a separate finding model from the AE-32C finding ledger. It is not a defect in the AE-32C ledger. If the two paths are ever integrated, use a versioned adapter that proves exact rule, source, graph and evidence correspondence. Do not match findings by title, display text or rule name alone.

The G3 finding identity also does not explicitly separate a stable finding-family ID from a specific occurrence ID. Note 001 recommends retaining both, particularly for multiple matched subgraphs and incremental invalidation.

### 3.2 M7.5 persistent coverage and cross-layer package

M7.5.8–M7.5.11 provide their own rule-derived coverage plan, manifest, persisted gap inventory, append-only coverage dossier and independent replay. Their claim and coverage records carry a caller-supplied `source_snapshot_id`; the rule plan also carries a caller-supplied `graph_snapshot_id`.

M7.5.26–M7.5.30 bind a separate source-manifest/execution/qualification/observation/coverage-package chain and can replay Git source state. The M7.5.26 provenance verifier does not consume the AE-32C graph snapshot manifest or AE-32C finding ledger. Therefore its source-state replay must not be described as verification of the AE-32C graph or finding ledger.

M7.5.30 found no production consumer that justifies persisting or publishing the transient M7.5.29 package. That decision remains valid. A future bridge must be driven by a concrete consumer and explicit identity crosswalk.

### 3.3 AE-06 remediation assessment

`audit_engine/semantic_audit/ae06/service.py` implements a separate, replayable remediation/regression assessment over verified AE-01 generations, AE-04 campaign publications and AE-05 review publications. It checks source manifests, full operational policy/classification, source-rule execution, historical adjacency and finding/dependency signatures. It explicitly does not treat disappearance of a finding as proof of causal remediation.

AE-06 is not a consumer of the AE-32C finding ledger or the G3 `AuditFinding` model. Its own identity chain is substantial, but there is no demonstrated adapter that maps an AE-32C finding occurrence to an AE-06 remediation case. Any migration must preserve exact source, policy, rule, evidence and before/after generation identities.

## 4. Remaining continuity gaps

| Transition | Current state | Remaining work |
|---|---|---|
| Git source → AE-32C graph snapshot | Implemented; exact source, tree, inventory, graph digest, coverage and LFS attestation are bound | Preserve declared exclusions and limitations; do not infer atomic repository snapshot or full LFS/submodule verification |
| AE-32C graph → AE-32C finding ledger | Implemented; rule registry, source/graph IDs, source evidence hashes and graph nodes are checked | Add stable family/occurrence identity only if a real incremental or remediation consumer requires it |
| AE-32C finding ledger → task/run record | Record schema and trusted artifact validator bind finding-ledger digest to run/source/graph/config identities | Trusted publication is default-branch-only and currently repository-variable-gated; stage1 runs remain artifact-only |
| AE-32C finding ledger → G3 finding/receipt | Separate models; no direct identity crosswalk | Do not merge without a concrete consumer and exact adapter contract |
| AE-32C finding ledger → M7.5 coverage dossier | Separate coverage universes and source/graph identifiers | Define reconciliation only if M7.5 coverage is intended to assess AE-32C findings |
| AE-32C finding ledger → AE-06 remediation | No direct consumer or shared remediation-plan identity | Define source-bound candidate/decision/verification record |
| Task/run artifacts → final audit dossier | Source/graph/finding artifact and trusted run-record mechanism exist | No single dossier currently composes AE-32C findings, M7.5 coverage, remediation decisions and detached verification |
| Remediation → regenerated source/graph | AE-06 compares generations but does not apply graph rewrite programs | A future graph-native repair needs explicit preconditions, permitted edits, postconditions, rebuild and independent verification |

## 5. Recommended next milestone — M7.5.32

**Name:** Source-bound finding-to-remediation decision contract.

Do not change the AE-32C source/graph identity model. Reuse its verified `source_snapshot_id`, `graph_snapshot_id`, `finding_ledger_sha256` and rule-registry digest as the immutable input identity.

The new decision record should bind:
1. exact finding IDs and evidence references from one verified finding ledger;
2. source snapshot, graph snapshot and finding-ledger digests;
3. a complete declared candidate/repair-rule universe, including exclusions and inapplicable candidates;
4. repair-rule version, preconditions, negative application conditions, permitted edit surface and postconditions;
5. objective, cost, constraint and uncertainty model versions;
6. candidate-level expected effects and evidence, selected alternative and rationale;
7. review state, kept separate from authorization;
8. patch transaction or isolated-worktree identity;
9. regenerated after-source and after-graph identities; and
10. independent postcondition, regression and rollback verification.

The decision engine must be bounded and deterministic. It must not silently choose goals, generate unbounded repair sequences, or grant itself commit authority. An LLM may propose structured candidates only if each candidate is checked against the declared catalogue and evidence; it must not score itself or authorize a patch.

This follows Note 001's fixed-pipeline/graph-rewrite boundary and Note 004's requirement to quantify remediation decisions. The objective/cost model must expose its assumptions; a scalar score must not conceal a violated safety constraint.

## 6. Later integration work

Only after M7.5.32 has a real consumer:
- decide whether the consumer uses the AE-32C finding ledger, G3 findings, or both;
- implement an explicit crosswalk rather than a shared untyped finding record;
- reconcile M7.5 coverage with AE-32C graph coverage only where their obligation universes overlap by declared contract;
- extend the final dossier to include the source/graph/finding artifact, task/run record, remediation decision, after-state evidence and detached verification;
- enable the trusted publisher only after default-branch workflow, repository variables, App credentials, permissions and environment protections are independently reviewed.

Formal solver certificates (Note 005) must bind the exact encoding and be independently checked; they do not establish semantic truth or authorize a patch. Self-examination (Note 006) must preserve a frozen checker/gate, complete result-relevant state, enforceable budgets and distinct termination/improvement records. These are later, separate contracts.

## 7. Explicit limitations and authority

This audit does not establish:
- semantic entailment or truth of any AE-32C finding;
- permission for negative/absence claims;
- a complete semantic model of all repository behavior;
- atomic Git/filesystem/SQLite cross-store snapshots;
- verified remote Git LFS payloads or recursive submodule contents where not scanned;
- artifact-producer authentication or an external trust anchor;
- remediation causality, patch safety or deployment readiness;
- a single cross-pipeline identity chain across AE-32C, G3, M7.5 and AE-06;
- ALLOW/DENY, release or production approval.

**Current disposition:** AE-32C source-to-graph-to-finding identity is implemented and exact-source validated. The next material gap is the source-bound finding-to-remediation decision and the later composition of separate coverage/run/dossier records. Do not duplicate the existing source/graph envelope.

**Production approval:** `false`.
