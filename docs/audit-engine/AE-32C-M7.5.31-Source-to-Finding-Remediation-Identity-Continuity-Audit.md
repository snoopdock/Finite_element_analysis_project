# AE-32C M7.5.31 — Source-to-Finding and Remediation Identity Continuity Audit

**Disposition:** AE-32C source-to-finding identity is implemented; AE-32C-to-AE-29 remediation continuity is not  
**Branch:** `stage1/section-uuids`  
**Audited revision:** `53b268b28f722fc020212112ee8a5d8b8ebff16b`  
**Exact-source workflow:** [46218857112](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46218857112), conclusion `success`  
**Authority:** architecture audit only; no finding truth, remediation authorization, release approval, or production approval

## 1. Decision

The repository already implements two substantial but separate mechanisms:

1. **AE-32C** binds verified Git source, derived graph snapshot, source coverage, rule-specific finding ledger, and a trusted artifact/run-publication path.
2. **AE-29** provides a bounded, snapshot-based correction controller with exact repair preconditions, independent verification, mandatory post-repair audit, and non-authoritative decision memory.

The gap is not the absence of a remediation engine. The gap is the absence of a verified bridge from an AE-32C finding ledger into AE-29's bounded correction protocol. The two systems use different snapshot identities, finding schemas and handoff assumptions.

Do not create another generic repair engine or duplicate the AE-32C source/graph identity model. The next scoped implementation should be an **AE-32C-to-AE-29 finding handoff and decision envelope**, with explicit identity cross-bindings and quantified candidate-space coverage. It must preserve AE-29's staging-only, no-authoritative-checkout-mutation boundary.

This is a separate scoped continuation. It does not reopen the M7.4 frozen-baseline workstream.

## 2. Existing AE-32C source-to-finding chain

### 2.1 Source snapshot

`tools/ae32c_source_snapshot_manifest.py` captures the exact commit OID, root tree OID, complete Git tree inventory, blob object identities and content digests. It derives `source_snapshot_id` and `manifest_sha256`, then performs postflight verification against the expected source revision.

### 2.2 Graph snapshot and source coverage

`tools/ae32c_graph_snapshot.py`:
- verifies source-manifest schema, digest, inventory digest, source snapshot identity and expected commit;
- reads pinned Git objects through `GitObjectSourceProvider`;
- checks graph builder and projection contract versions;
- canonicalizes the graph while preserving parallel edge occurrences;
- accounts for every Git tree entry in a graph-coverage manifest;
- compares represented file-node hashes with exact source-inventory content hashes;
- rejects uncommitted graph paths, dangling edges and source-to-graph digest mismatches;
- incorporates graph content digest, coverage digest, source snapshot ID, commit/tree OIDs, builder identity and LFS attestation identity into `graph_snapshot_id`.

Coverage distinguishes represented, excluded and unaccounted source units. Negative findings remain denied by default.

### 2.3 Rule-bound finding ledger

`audit_engine/semantic_audit/ae32c/rule_contracts.py` implements `build_finding_ledger(...)` and `verify_finding_ledger(...)`.

For each finding, the binder resolves a versioned rule contract, checks evidence paths against the exact source inventory, requires source representation in graph coverage, checks content digests and graph file nodes, validates evidence kinds and rule-specific extractor coverage, and assigns a bounded claim status.

Each finding identity binds rule ID/version, source snapshot ID, graph snapshot ID, severity, title, statement, limitation, canonical evidence references and claim status/reason. The ledger binds source and graph snapshot IDs plus the rule-registry digest. The graph manifest embeds the ledger and verifies its digest and source/graph identity bindings.

This is an implemented source-to-finding identity path. `EVIDENCE_BOUND` is structural binding, not semantic entailment or truth. Absence/mixed findings remain `ABSTAIN` without a proved query-specific closed-world contract. The ledger is derived evidence, not canonical repository authority.

### 2.4 Task/run identity and trusted publication

`audit_engine/semantic_audit/ae32c/publication.py` defines an immutable run record binding repository, source revision, source snapshot ID, graph snapshot ID, rule-registry digest, finding-ledger digest, configuration digest, workflow run ID, run number/attempt and terminal outcome.

`audit_engine/semantic_audit/ae32c/trusted_artifact.py` validates upstream artifact bytes, source/graph schemas, coverage cross-bindings, finding-ledger integrity and workflow metadata before constructing that record.

The trusted publisher workflow `.github/workflows/ae32c_trusted_publisher.yml` is intentionally inert unless `AE32C_TRUSTED_PUBLISHER_ENABLED == 'true'`. It also only accepts a successful push run from the repository's default branch (`main`). This is a deployment/publication gate, not a defect in source-to-finding identity.

### 2.5 Exact-source validation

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

The live capture produced:
- source snapshot ID: `39a197586cb37c361b87a592fba7416522b22c1631135afea65f9efbc6829709`;
- source commit: `53b268b28f722fc020212112ee8a5d8b8ebff16b`;
- root tree: `f36b1d165a08ce87dbed5565682d07fb2dd3b211`;
- source inventory digest: `edb7831ecb5f966e053f843a068b37352306d78166561fba0df42ed1b5a42eb8`;
- graph snapshot ID: `14b50ec2c4ec9873392f7a301343a7a5167a73b0c7ba928c5913b4a1e0e8f8b2`;
- graph content digest: `bf03c860f7134aeca418a096fc1a8e88e692b2683171dc4e3ea3d1df08dfc23d`;
- graph coverage: `COMPLETE_WITH_DECLARED_EXCLUSIONS`;
- source units: 2,191; represented: 2,123; unaccounted: 0.

The source manifest was postflight-verified after graph projection. Recursive submodule accounting found zero gitlinks; it did not claim recursive submodule content verification. Artifact [15292918707](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46218857112/artifacts/15292918707) contains the source manifest, graph snapshot manifest and submodule/LFS accounting report.

The run captured and uploaded evidence on `stage1/section-uuids`. It did not invoke the trusted publisher: that workflow is default-branch-only and repository-variable-gated. No durable current-publication record is claimed for this stage1 run.

## 3. Existing AE-29 bounded remediation mechanism

### 3.1 Snapshot and finding identity

`audit_engine/semantic_audit/ae29/controller.py` defines a detached `RepositorySnapshot` over a bounded path-to-bytes mapping. Its manifest records each path, SHA-256 and size; `snapshot_sha256` is deterministic and insertion-order independent.

The snapshot is bounded by:
- 4,000 files;
- 2,000,000 bytes per file;
- 20,000,000 bytes total.

An AE-29 finding binds finding ID, rule ID, category, severity, title/message, evidence file digests and the AE-29 snapshot digest. The audit report binds auditor identity/version, run digest and snapshot digest.

### 3.2 Repair proposal and verification

AE-29 v1 treats a repair as a data object, not an executable command. It supports only `write_file` and `delete_file`. Each operation is bound to the exact expected pre-repair file digest. The proposal binds:
- AE-29 base snapshot digest;
- target finding IDs and finding fingerprints;
- AE-28 neural-handoff digest;
- repair kind and reason codes;
- canonical operations and content digests.

It protects `.github/`, `validation/`, `validation-engine/` and `decision_memory/` from ordinary repair proposals. The schema is `ae29/repair-proposal/v1`.

The independent verification record binds repair digest, before/after AE-29 snapshot digests, verifier identity/version, verifier run digest and checks. A `passed` record requires every check to pass. It explicitly sets repository-truth verification and authoritative-checkout mutation permission to false.

### 3.3 Post-repair audit and controller transition

A passed verification is insufficient by itself. AE-29 requires a post-repair audit against the candidate snapshot. If a targeted finding remains open, the candidate is rejected and the previous controller state remains current. If targeted findings resolve, the candidate can become the controller's new in-memory state; unrelated findings may remain open.

The controller is bounded to at most eight iterations in v1. Accepted snapshots may be materialized only into a new staging directory. AE-29 does not write to the authoritative checkout, execute arbitrary commands, invoke a live LLM, or automatically commit/push.

These are useful controls to reuse. They do not yet provide the AE-32C cross-system binding or Note 004's quantified candidate-space decision record.

## 4. Identity discontinuities

### 4.1 AE-32C finding ledger → AE-29 finding/audit

AE-32C findings bind `source_snapshot_id`, `graph_snapshot_id`, rule-contract version and source evidence references. AE-29 findings bind an AE-29 bounded snapshot digest and evidence file hashes. There is no current adapter proving that an AE-29 snapshot contains the exact bytes for the AE-32C target finding's evidence paths and any additional files needed by the repair.

The AE-29 repair proposal requires a field named `neural_handoff_sha256` and the controller requires a validated AE-28 neural handoff before repair. A deterministic AE-32C finding ledger is not an AE-28 neural interpretation. Reusing that field for a deterministic handoff would misstate provenance.

### 4.2 AE-29 repair/verification/decision → AE-32C source/graph

AE-29 records its own bounded before/after snapshot digests. It does not carry AE-32C source snapshot ID, graph snapshot ID or finding-ledger digest in the repair, verification or decision schemas. A staged AE-29 candidate is not yet a new committed Git tree and cannot be assigned a verified AE-32C source snapshot ID merely by hashing its bounded file mapping.

A future bridge must distinguish:
- the verified committed input source/graph snapshot;
- the bounded AE-29 candidate workspace;
- the verified repair and post-audit records; and
- a later committed after-state source/graph snapshot, which exists only after an explicit Git-tree capture.

### 4.3 Candidate-space coverage and decision quantification

AE-29 v1 binds one proposal's operations and reason codes. It does not declare the complete candidate/repair-rule universe, excluded alternatives, objective function, constraint set, cost model, uncertainty model or candidate-space coverage.

Note 004 requires remediation decisions to be quantified against explicit criteria and a declared candidate set. A scalar score cannot compensate for a violated hard constraint. Until the candidate universe and objective/constraint versions are explicit, the system must not claim that the selected repair is globally optimal or that all alternatives were considered.

### 4.4 Separate G3, M7.5 and AE-06 paths

- G3 `AuditFinding` / verification receipts are a separate model bound to graph and semantic-context fingerprints; they are not the AE-32C finding ledger.
- M7.5 persistent coverage dossiers and M7.5.26–M7.5.30 cross-layer packages use a separate epistemic source/coverage identity chain. They do not automatically verify the AE-32C graph or finding ledger. M7.5.30 found no justified production consumer for its transient package; do not create one speculatively.
- AE-06 independently replays AE-01 generations, AE-04 campaigns and AE-05 review publications. It does not consume AE-32C finding-ledger IDs or AE-29 repairs. Its bounded-absence outcome is not proof of remediation causality.

Do not unify these systems by matching titles, display text or rule names. Any bridge must bind exact source, graph, finding, policy, evidence and before/after identities.

## 5. Recommended next milestone — M7.5.32

**Name:** AE-32C-to-AE-29 deterministic finding handoff and quantified repair decision.

Reuse AE-32C's existing source/graph/finding identity and AE-29's bounded snapshot/repair/verification/post-audit controller. Do not introduce a third remediation engine.

The implementation should add a versioned deterministic handoff contract distinct from AE-28 neural interpretation. It should bind:
1. exact AE-32C source snapshot ID, graph snapshot ID, finding-ledger SHA-256 and rule-registry digest;
2. selected AE-32C finding IDs and exact finding identities;
3. the bounded AE-29 snapshot digest and a path/hash crosswalk proving that every target evidence path is present with the same source content digest;
4. the declared candidate/repair-rule universe, its digest, candidate count and explicit excluded/inapplicable candidates with reasons;
5. repair-rule version, preconditions, negative application conditions, permitted edit surface and postconditions;
6. objective, hard constraints, cost model, weights and uncertainty model versions;
7. candidate-level predicted effects and cost/constraint outcomes;
8. selected proposal, rationale and any abstention/defer reason;
9. AE-29 repair, verification, post-audit and decision digests; and
10. the distinction between an in-memory/staged candidate and a later committed after-source/after-graph snapshot.

The deterministic handoff must not be represented as an AE-28 neural handoff. Use a new schema/API or an explicit AE-29 v2 handoff discriminator. Preserve v1 replay compatibility; do not silently reinterpret existing `neural_handoff_sha256` records.

The decision remains recommendation/candidate state only. It cannot authorize an authoritative checkout write, commit, merge, release or deployment. A later Git commit must be captured again through the verified AE-32C source/graph workflow.

## 6. Adversarial acceptance for M7.5.32

At minimum, test:
- source-manifest mismatch while the bounded AE-29 file subset appears unchanged;
- target evidence path missing from the AE-29 snapshot;
- same path but different content digest;
- graph snapshot or finding-ledger digest substitution;
- finding ID reused with a different finding identity;
- AE-29 snapshot containing an uncommitted or out-of-scope path;
- omitted candidate or falsely complete candidate-space declaration;
- candidate excluded without a reason;
- changed objective, constraint or cost-model version after selection;
- hard-constraint violation hidden by a better aggregate score;
- stale repair operation expected digest;
- verification bound to the wrong repair or before/after snapshot;
- targeted finding persisting after post-audit;
- staged candidate mislabeled as a committed source snapshot;
- attempt to modify protected validation/workflow/memory paths;
- attempted authoritative checkout mutation or automatic commit.

Structural tests must check schema and control-flow boundaries. Behavioral tests must prove the adapter is used by the public AE-29 path and that source/evidence identity is revalidated at every transition. Field-presence tests alone do not satisfy acceptance.

## 7. Later integration and authority boundaries

Only after M7.5.32 passes:
- determine whether G3 findings need a separate explicit adapter;
- reconcile M7.5 coverage with AE-32C graph coverage only where their obligation universes overlap by a declared contract;
- compose the AE-32C run record, remediation decision, verification, staged candidate and later committed after-state into a detached dossier;
- enable the trusted publisher only after default-branch workflow, repository variables, App credentials, permissions and environment protections are independently reviewed.

Formal solvers (Note 005) may independently verify a declared encoding/certificate contract; they do not establish semantic truth or authorize a patch. Self-examination (Note 006) remains separate and requires a frozen checker/gate, complete result-relevant state, enforceable budgets, and distinct termination and improvement records.

## 8. Explicit limitations and authority

This audit does not establish:
- semantic entailment or truth of AE-32C findings;
- permission for negative/absence claims;
- full semantic modeling of all repository behavior;
- atomic Git/filesystem/SQLite cross-store snapshots;
- verified remote Git LFS payloads or recursive submodule contents where not scanned;
- artifact-producer authentication or an external trust anchor;
- remediation causality, patch safety or deployment readiness;
- a single cross-pipeline identity chain across AE-32C, AE-29, G3, M7.5 and AE-06;
- ALLOW/DENY, release or production approval.

**Current disposition:** AE-32C source-to-graph-to-finding identity is implemented and exact-source validated. AE-29 already supplies a bounded repair controller, but its snapshot, handoff, repair and decision records are not yet cross-bound to AE-32C source/graph/finding identities and do not quantify the full candidate space. The next step is the deterministic AE-32C-to-AE-29 bridge, not a new repair engine or duplicate source/graph identity model.

**Production approval:** `false`.


## Addendum — M7.5.32 deterministic handoff completed

The first implementation step recommended above is now implemented and exact-source validated in [M7.5.32 — Deterministic AE-32C-to-AE-29 Finding Handoff](AE-32C-M7.5.32-AE32C-to-AE29-Deterministic-Finding-Handoff.md).

At source SHA `8afee0fa726215ff57f6a68dc61cc5734308d19b`:
- the AE-32C-to-AE-29 bridge maps only `EVIDENCE_BOUND` findings;
- source manifest, graph manifest, finding ledger and bounded AE-29 snapshot identities are cross-checked;
- every selected finding's evidence paths and source hashes must be present in the AE-29 subset;
- replay verification rejects handoff and audit-report tampering;
- the bridge does not create an AE-28 neural handoff, repair proposal, controller transition or mutation;
- 10 bridge tests passed inside the 117-test AE-32C source/graph workflow [46219447948](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447948);
- all five E.8.5/E.8.8 backend conformance jobs and the aggregate gate passed at the same SHA in [46219447976](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46219447976).

The implementation closes the deterministic finding-projection gap only. Candidate-space completeness, quantified decision criteria, AE-29 controller consumption, repair verification and final dossier composition remain open. The next stage is M7.5.33 candidate-space quantification under Note 004; M7.5.34 will then add the explicitly typed deterministic handoff path to AE-29 without changing the AE-28 neural v1 contract.


## Addendum — M7.5.33 candidate decision model implemented

M7.5.33 now adds a deterministic candidate-space and decision record in `audit_engine/semantic_audit/ae29/remediation_decision.py`. The implementation and its acceptance boundary are documented in [AE-32C-M7.5.33 — Quantified Remediation Candidate Decision](AE-32C-M7.5.33-Quantified-Remediation-Candidate-Decision.md).

The new contract binds the M7.5.32 handoff, source/graph snapshot IDs, finding-ledger digest, bounded candidate-generation declaration, typed action manifests, hard-constraint results, criterion measurements and a replayable decision output.

The primary decision rule must be explicit: Pareto or weighted sum. Hard constraints are evaluated before preference scoring. Unknown constraints/measurements remain unresolved; multi-action plans carry an explicit composition check. A candidate generator that is heuristic or truncated produces `CANDIDATE_SET_INCOMPLETE`; a unique best candidate in that explored set is not promoted to a selected repair. The evaluator never authorizes a repair or repository mutation.

At the time this addendum was written, the exact-source validation runs for revision `03d4fef1c2651dedc23bce791a9344ac21d78a23` were pending. Later documentation-only commits do not change the implementation source under test. Validation status must be updated from the actual run conclusions before M7.5.33 is called complete.


## Addendum — M7.5.33 exact-source validation

M7.5.33's deterministic candidate decision contract passed its dedicated tests at source revision `ffefcb4cae7910c68ed2198004e039725fc02819`.

[AE-32C source/graph workflow 46221673114](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673114) completed successfully. It passed:
- 10 AE-32C-to-AE-29 handoff tests; and
- 28 AE-29 remediation-decision tests.

The new decision record binds the AE-29 subset snapshot from M7.5.32, the target findings from that handoff, a versioned hard-constraint policy, generator domain/bounds, typed action manifests, composition-check receipt, criterion definitions and the selected primary decision rule. Hard constraints are applied before preferences. Unknown measurements and unresolved constraints suppress winner claims. A non-exhaustive generator produces `CANDIDATE_SET_INCOMPLETE`; an incomplete search is never promoted to global optimality.

The five-backend E.8.5/E.8.8 conformance run [46221673079](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079) had NetworkX, SciPy, python-igraph and graph-tool complete successfully. The SNAP isolated worker was still in progress at the time of this addendum; no five-backend aggregate pass is claimed here.

**M7.5.33 disposition:** decision contract and evaluator implemented and exact-source validated. A repository-specific candidate generator, expected-utility/minimax-regret models, solver-backed optimization, AE-29 controller consumption, patch application and post-repair verification remain deferred to later stages. Production approval remains `false`.


### Follow-up — five-backend conformance completed

The previously pending SNAP worker completed successfully. Workflow [46221673079](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079) now has successful NetworkX, SciPy, python-igraph, graph-tool and isolated SNAP jobs, plus a successful aggregate E.8.5/E.8.8 conformance summary.

The five evidence artifacts are:
- [NetworkX 15293883826](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15293883826)
- [SciPy 15294545847](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15294545847)
- [SNAP 15293804061](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15293804061)
- [python-igraph 15293908735](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15293908735)
- [graph-tool 15294126994](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46221673079/artifacts/15294126994)

This validates the existing native graph conformance suite at the M7.5.33 source revision. It does not imply a performance ranking among backends or change their problem-relevance selection policy.
