# AE-32C M7.5.31 — Source-to-Finding and Remediation Identity Continuity Audit

**Disposition:** Audit complete; identity continuity is partial and requires a versioned contract before integration  
**Branch:** `stage1/section-uuids`  
**Audited branch head:** `161a4310f5ba011b8b11eaa7317187dced1c28f4`  
**Relevant implementation baseline:** `71307ebbd890da7397eafe43f7d52ce6eef66486` for the latest G4 source/graph snapshot changes  
**Authority:** architecture audit only; no finding acceptance, remediation authorization, solver approval, release approval, or production approval

## 1. Decision

The repository has strong local identity mechanisms, but it does not yet expose one explicit, verifiable identity chain across:

`Git source snapshot → evidence index → canonical graph → analysis/evidence → verification receipt → finding → coverage dossier → remediation assessment → task report → detached audit dossier`.

Some links are content-bound indirectly, some use caller-declared identifiers, and some belong to separate legacy workflows. They must not be described as one end-to-end source-bound transaction.

The next implementation should introduce a versioned **source/graph identity envelope** and then bind it incrementally at the consumer boundaries that actually need it. It should not add a universal M7.5.29 package consumer, a generic persistence store, or a global gate. M7.5.30's conclusion that no downstream consumer of the transient cross-layer package is currently justified remains valid.

This record is a separate scoped continuation of the deferred identity-continuity work. It does not reopen or alter the M7.4 frozen-baseline disposition.

## 2. Audited implementation facts

### 2.1 Source manifest and repository evidence index

`audit_engine/semantic_audit/ae32b/evidence_tools.py` constructs a source manifest through `audit_repository(..., source_provider=...)`, records `manifest_sha256`, loads included source bytes, verifies each byte sequence against the manifest digest, and performs a second validation pass before graph construction. The source-provider path uses `source_provider.read_entry(path)`; the committed-tree Git-object provider is available through `audit_engine/semantic_audit/ae32c/git_object_source.py`.

The repository graph's file nodes carry path, per-file SHA-256, byte size and line count. Symbol occurrence IDs also include path and source SHA-256. Source-derived implementation edges carry path and source SHA-256. The graph fingerprint covers the serialized nodes and edge occurrences.

Tool response provenance separately exposes:
- source revision and whether it is caller-asserted or verified;
- source-manifest SHA-256;
- graph fingerprint and projection version;
- source-snapshot status and evidence-index status; and
- skipped-file and structured-record issue counts.

**Boundary:** the manifest digest and evidence-index completeness state are not part of the graph's node/edge serialization. Consequently, the graph fingerprint does not itself commit to the complete source manifest, exclusions, non-UTF-8 omissions, or evidence-index status. Two source inventories can differ while the represented graph content remains equal. This is especially relevant to absence-based findings.

### 2.2 Canonical graph, semantic context and analysis result

`SemanticGraph` is the canonical directed attributed multigraph. `graph_fingerprint(...)` hashes its canonical node and edge payloads.

`SemanticContext` currently binds graph schema, relationship-vocabulary version, projection-contract version and analysis-contract version. It has no source snapshot ID, source-manifest digest, source inventory digest or evidence-index completeness field.

`GraphAnalysisResult` carries graph fingerprint and semantic-context fingerprint. `SemanticObservation` identity is derived from subject, predicate, object, selected evidence IDs and depth. `EvidenceRecord` identity is derived from the full edge payload; its provenance copies edge attributes and metadata. The G4 provenance-isolation change prevents nested provenance from aliasing the original graph or a returned serialization.

**Boundary:** these are meaningful graph/analysis identities, but the source-manifest identity remains outside the analysis result's first-class contract. Per-file hashes embedded in some graph nodes and edges provide indirect content linkage, not an explicit source-snapshot identity or a completeness witness for the whole source scope.

### 2.3 Verification obligations, receipts and findings

`VerificationObligation` binds source analysis ID, selected observation/evidence IDs, graph fingerprint and semantic-context fingerprint. `VerificationReceipt` repeats those bindings and seals verifier identity/version, decision, evidence state and details. `FindingFactory.create_verified(...)` independently replays obligation, receipt and rule evaluation before creating an `AuditFinding`.

`AuditFinding` carries:
- rule ID and rule version;
- receipt ID and obligation ID;
- evidence IDs;
- graph fingerprint and semantic-context fingerprint; and
- lifecycle status.

Its deterministic finding ID is derived from rule ID/version, receipt ID, obligation ID, graph fingerprint and semantic-context fingerprint. `mark_stale_if_context_changed(...)` compares graph and semantic-context fingerprints.

**Boundary:** neither the obligation, receipt nor finding has a first-class source snapshot ID or source-manifest digest. The stale transition does not compare those values. The finding ID also has no separate finding-family ID and occurrence ID. Its evidence is graph-bound, but the source snapshot relationship is indirect through graph content.

This is not proof that a finding is invalid. It means a consumer cannot independently check the complete source inventory and source-state identity from the finding record alone.

### 2.4 Coverage and cross-layer provenance

M7.5.8–M7.5.11 provide typed coverage manifests, rule-derived obligation plans, persistent coverage dossiers, all-gap reconciliation and independent semantic replay. `AssuranceClaim`, `EpistemicCoverageManifest` and `RuleCoveragePlan` carry `source_snapshot_id`; the plan also carries `graph_snapshot_id`. The plan binds a versioned rule registry and a finite obligation universe.

However, `derive_rule_coverage_plan(...)` receives source and graph snapshot IDs as caller arguments and validates that they are non-empty. It does not independently derive either identifier from a canonical graph or replayed source manifest. The coverage manifest is checked against the plan, but this does not independently prove that the caller's graph snapshot ID names the graph used to produce a particular finding.

M7.5.26 verifies sealed source-manifest, execution-reconciliation, qualification-reconciliation, qualification, observation-bundle and orchestration artifacts. It distinguishes `DECLARED_ONLY` from `SOURCE_STATE_REPLAY_VERIFIED` and can replay the Git source state against a checkout. Its identity payload includes source snapshot ID, source-manifest and inventory digests, execution/qualification artifact digests, claim, plan and coverage-manifest identities.

**Boundary:** the M7.5.26 verifier does not accept a canonical `SemanticGraph`, `GraphAnalysisResult`, `VerificationReceipt` or `AuditFinding` as inputs. Its source-state replay therefore does not prove that a separately supplied graph or finding was actually derived from that replayed source snapshot. M7.5.29 packages this execution/qualification/provenance chain, but does not add findings or remediation records to it.

M7.5.27 and M7.5.30 correctly prevent speculative consumers from silently acquiring these guarantees. Keep that enforcement boundary.

### 2.5 Remediation assessment

The newer finding model and AE-06 remediation assessment are separate paths.

`audit_engine/semantic_audit/ae06/service.py` independently verifies AE-01 generations, AE-04 campaign publications and AE-05 review publications. It compares included source manifests, full operational policy/classification, source-rule execution and finding/dependency signatures across origin, flagged and current generations. The assessment records generation snapshots, campaign digests, review digest/journal head, historical chain receipts and bounded outcomes. It explicitly refuses to equate a finding's disappearance with a proven repair.

This is a substantive, replayable legacy remediation assessment contract. It is not a consumer of the newer `AuditFinding` / `VerificationReceipt` identity chain, and it does not provide a shared remediation-plan identity for graph-native findings.

**Boundary:** do not merge the two finding models by matching display text or a rule name. Any bridge must bind exact source identity, rule/policy version, finding occurrence, evidence witness and before/after snapshots.

### 2.6 Task reports and detached dossiers

The M7.4 native conformance and task workflows pin an exact triggering source revision and emit backend-specific test and report artifacts. The G4 source/graph reports include source revision, source-manifest digest, graph fingerprint, graph counts and evidence-index status. The M7.3 detached dossier tooling verifies declared run/attempt, source revision, backend identity, report/log consistency, artifact digests and expected conformance counts for its declared historical artifact contract.

The latest exact-source G4/M7.4 validation is recorded in [the G4 snapshot and mutation integrity dossier](AE-32C-M7.4-G4-Snapshot-and-Mutation-Integrity.md). Its successful CI gates are not, by themselves, a detached verification of every report artifact or a single dossier binding all findings, coverage, remediation and task results.

M7.5.29 returns a sealed in-memory cross-layer package. M7.5.30 found no production consumer and no justified durable package lifecycle. That remains the correct decision unless a concrete consumer contract is introduced.

## 3. Identity continuity matrix

| Transition | Existing identity evidence | Current continuity assessment |
|---|---|---|
| Git tree → source manifest | Commit OID, root tree OID, inventory and manifest digests; Git-object replay helper | Strong within declared committed-tree scope; external LFS payloads and recursive submodule contents remain separate |
| Manifest → evidence index | Per-file hashes, manifest digest, evidence-index status and second-pass validation | Bound inside the tool instance; manifest digest/status are not carried into the graph semantic context |
| Evidence index → canonical graph | Per-file hashes on file nodes; source hashes on selected source-derived edges; graph fingerprint | Content-linked for represented facts; whole-manifest/completeness identity is not part of graph fingerprint |
| Graph → analysis/evidence | Graph fingerprint, semantic-context fingerprint, edge fingerprint and copied edge provenance | Strong graph identity; source-snapshot identity is indirect |
| Analysis → obligation/receipt | Analysis ID, graph/context fingerprints, observation/evidence membership, verifier identity/version | Strong local binding; no first-class source-manifest identity |
| Receipt → finding | Receipt/obligation IDs, rule ID/version, evidence IDs, graph/context fingerprints | Strong local binding; no source snapshot ID, manifest digest, family/occurrence split |
| Finding → coverage | Coverage plans/manifests have caller-supplied source and graph snapshot IDs; evidence IDs and obligations are retained | No demonstrated verifier that binds a particular finding/receipt to those exact IDs |
| Finding → remediation | AE-06 independently replays legacy generation/campaign/review chain | Separate identity system; no direct graph-native finding/remediation-plan bridge |
| Source/graph → task report | Exact source revision and report metadata; native backend parity and runtime telemetry | Workflow/run-bound; task report does not automatically bind all downstream finding/coverage/remediation records |
| Task report → final dossier | Detached verifier can verify declared report/log/artifact/run/source identities | No single current dossier composes all identities in the chain above |

## 4. Required design constraints for the next implementation

### 4.1 Keep identity dimensions distinct

The next contract must not collapse these identities into one opaque hash:

1. **Source snapshot identity:** repository, commit OID, root tree OID, source inventory digest, manifest digest and declared inclusion/exclusion scope.
2. **Graph snapshot identity:** canonical graph fingerprint, graph schema, relation-vocabulary version and projection contract version.
3. **Evidence-index identity:** index completeness/status, skipped or rejected source counts, extractor/parser inventory and source-to-graph coverage.
4. **Analysis identity:** query, analysis contract, selected observations and evidence.
5. **Finding identity:** stable finding family, occurrence identity, rule/policy version, matched subgraph or absence witness, and source/graph identities.
6. **Coverage identity:** selected rule registry/version/digest, expected obligation universe, source snapshot and graph snapshot identities.
7. **Remediation identity:** candidate-space declaration, constraint and repair-rule versions, objective/cost model, selected alternative, expected effects, verification conditions, and before/after source snapshots.
8. **Execution identity:** workflow run ID/attempt, job, exact source revision, runner/environment, backend/library version and artifact digests.
9. **Dossier identity:** exact references and digests for all included artifacts plus an explicit statement of omitted or unverified layers.

A graph fingerprint is not a substitute for source-manifest identity. A source snapshot ID supplied by a caller is not a replayed source-state proof. A content seal is not producer authentication. Backend execution metadata is not part of semantic identity, but it must be retained as execution provenance.

### 4.2 Finding and absence-witness contract

A versioned finding contract should carry source snapshot ID and manifest digest explicitly, alongside graph/context fingerprints. It should distinguish:
- stable finding family (rule/pattern family);
- occurrence identity (specific matched subgraph or unmatched obligation);
- evidence IDs and source locators;
- rule and policy version/digest;
- closed scope and completeness witness for absence-based findings; and
- lifecycle invalidation dependencies.

A finding should become stale when any result-relevant identity changes, including source snapshot, graph projection, rule/policy version or relevant evidence scope. A source change that is excluded from the graph must not be assumed irrelevant without a declared dependency/completeness contract.

### 4.3 Remediation decision contract

A future graph-native remediation plan must remain separate from finding detection. It should bind:
- one or more exact finding occurrences and their evidence;
- the source and graph snapshot from which the candidate was derived;
- the complete declared candidate/repair-rule set and the reason for exclusions;
- preconditions, negative application conditions, permitted edit surface and postconditions;
- objective, constraint, cost and uncertainty versions;
- predicted effects and evidence for each candidate;
- selected alternative and decision rationale;
- patch transaction or isolated worktree identity;
- regenerated source/graph identities after the edit; and
- independent verification results and rollback outcome.

Do not represent a scalar score or an LLM recommendation as authorization. The Note 004 decision-quantification model is a design input, not an implemented repository capability.

### 4.4 Solver and self-examination boundaries

The formal solver portfolio must remain a verifier of a declared encoding/certificate contract, not a source of semantic authority. A solver certificate must bind the exact problem encoding, solver protocol/version/options and independently checked certificate. Resource exhaustion or unsupported proof obligations remain epistemically neutral.

The self-examination protocol must include every result-relevant state dimension—source snapshot, rules, policy, model/prompt configuration, candidate set, benchmark/evaluator, permissions, solver configuration and pending actions. Termination, fixed point, cycle detection, budget exhaustion and measured improvement are separate outcomes. A safety/admissibility certificate and empirical improvement record are independent artifacts.

These boundaries follow the supplied Notes 005 and 006; they are not additional claims that the current implementation already satisfies them.

## 5. Recommended implementation sequence

1. **M7.5.32 — Source/graph identity envelope.** Define a typed, versioned immutable record that binds verified source-manifest identity to the canonical graph fingerprint, graph schema, relation vocabulary, projection version and evidence-index completeness. The constructor must derive or verify the graph fingerprint from the actual graph; it must not accept an unverified caller string as proof.
2. **M7.5.33 — Analysis/receipt/finding source binding.** Carry the envelope identity through analysis, obligation, receipt and finding. Add finding-family and occurrence IDs. Preserve compatibility through explicit schema versions and migration tests; do not silently reinterpret v1 IDs.
3. **M7.5.34 — Coverage-to-finding reconciliation.** Verify that the coverage plan's source and graph identities equal the identities attached to the findings/receipts it assesses. Recompute or replay the source identity when a consumer requires source-state assurance.
4. **M7.5.35 — Remediation-plan identity and verification.** Define candidate-space coverage, repair-rule preconditions/postconditions, quantification and independent before/after verification. Keep AE-06 as a separate legacy path until a deliberate migration is designed.
5. **M7.5.36 — Execution report and detached dossier composition.** Bind exact workflow run/attempt, source revision, source/graph identity envelope, backend execution report, findings, coverage, remediation and detached artifact verification into one dossier. Explicitly record missing, skipped and unsupported components.
6. **Adversarial acceptance across stages.** Mutate source manifest while preserving graph content; change excluded/non-UTF-8 files; substitute graph IDs; tamper with edge evidence; alter rule/policy versions; omit a closed-scope witness; replay against a different commit; change task artifacts or run attempts; and verify that every dependent artifact is rejected or marked stale.

Each stage must have structural and behavioral tests. A field-presence test alone is insufficient: tests must prove that the identity is derived from the actual input, propagated through the public production path, and rechecked by consumers.

## 6. Explicit non-goals and current status

This audit does not:
- modify the M7.4 frozen-baseline record;
- promote any of the 20 M7.4 task/backend suitability outcomes;
- establish atomic Git/filesystem/SQLite cross-store snapshots;
- verify external LFS payload bytes or recursive submodule contents;
- authenticate artifact producers or establish an external trust anchor;
- grant proposition truth, evidence acceptance, audit-decision authority, ALLOW/DENY, release or production approval;
- introduce automatic backend selection, a universal package consumer or a generic package store;
- authorize graph-only edits as repository remediation; or
- treat a solver result or LLM output as an authority-bearing decision.

**Current disposition:** source-to-graph and local artifact identity mechanisms are substantial; explicit continuity from source manifest through graph-native findings and remediation is incomplete. Coverage and cross-layer replay have their own strong contracts but are not yet bound to the same actual graph/finding identity. The next work should begin with M7.5.32, not with a broad integration or a new persistence subsystem.

**Production approval:** `false`.
