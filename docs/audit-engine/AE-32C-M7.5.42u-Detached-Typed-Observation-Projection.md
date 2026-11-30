# M7.5.42u — Detached typed-observation projection

**Branch:** `stage1/section-uuids`  
**Scope:** software and execution semantics only  
**Status:** implementation committed; CI acceptance pending  
**Parent contract:** M7.5.42 projection-input envelope v1  
**Implementation:** `audit_engine/semantic_audit/ae32c/typed_observation_projection.py`

## 1. Purpose

This increment closes the first executable gap between M7.5 typed epistemic extraction and the AE-32B operational semantic graph.

The source reader and typed-evidence pipeline produce source-bound structural observations. AE-32B builds a repository semantic graph. Until this increment, the projection-input envelope could verify that both sides referred to the same immutable source snapshot and base graph, but it did not place the observations into that graph.

M7.5.42u adds a detached projection operation. It returns a new instance of the existing library-independent `SemanticGraph` model. It does not introduce a second graph model, mutate the caller's graph, or integrate projection into the live AE-32B constructor.

## 2. Projection content

The projector currently accepts only the versioned policy's narrow structural observation kinds:

- `graph_import`
- `python_syntax_error`
- `scope_exclusion`

For represented observations, it creates typed nodes for:

- `EvidenceObservation`
- `SourceOccurrence`
- `ExtractorCandidate`
- `ExtractionOutcome`
- `RuleObligation`

Unresolved evidence kinds are represented by `UnresolvedEvidenceGap` nodes, anchored to a `ProjectionSourceSnapshot`. An exclusion whose path has no file node may remain represented only as an observation with its source path and digest; the projector does not invent a file node.

The allowed projection relations are the policy's explicit allowlist: `HAS_SOURCE_OCCURRENCE`, `LOCATED_AT`, `PRODUCED_FROM`, `EMITTED_BY`, `RELEVANT_TO`, `HAS_UNRESOLVED_EVIDENCE_GAP`, and `GAP_FOR`.

The projector does not create `SUPPORTS`, `PROVES`, `VERIFIED_BY`, `SATISFIES`, or `ACCEPTED_AS_EVIDENCE` relations.

## 3. Identity and provenance

The projection is bound to the verified input envelope, immutable Git-object source snapshot, typed-observation bundle, extractor inventory, execution report, rule-coverage plan, and base graph manifest.

Projected identifiers use full SHA-256 canonical identities; no truncated identifiers are permitted. Source occurrences include their parent observation identity. Candidate and outcome identities retain their source-snapshot and parent-record identities. Replaying the same verified inputs is expected to produce byte-identical graph content and a byte-identical projection receipt.

The receipt records both the original `base_graph_snapshot_id` and the resulting graph-content digest. It does **not** claim that the projected graph is a newly captured graph snapshot: the existing v1 graph snapshot identity includes builder, coverage, LFS and finding-ledger commitments. A separate versioned snapshot/rebinding contract is required before projected content can become a new authoritative graph snapshot.

## 4. Atomicity and preservation

The projector:

1. verifies the existing projection-input envelope;
2. canonicalizes the base graph;
3. derives all projection records in detached values;
4. constructs a new `SemanticGraph` from deep-copied base nodes and edges;
5. rejects generated-ID collisions, conflicting edge identities, missing source-file nodes for non-exclusion observations, and dangling relations;
6. returns the new graph and deterministic projection receipt only after successful construction.

The caller's base graph, source manifest, coverage manifest, rule plan, execution report, and typed bundle are not mutated. A failure returns no projected graph. Exact generated-node replay is idempotent; an existing identity with different content is rejected.

Preservation invariants:

- `RuleCoveragePlan.graph_snapshot_id` remains bound to the original base graph snapshot.
- Source coverage denominator is unchanged.
- No file nodes are fabricated for excluded or unrepresented sources.
- `STRUCTURALLY_OBSERVED` remains `NOT_ESTABLISHED` for semantic acceptance.
- `semantic_evidence_accepted_count` remains zero.
- No finding is created and no rule obligation is marked satisfied.
- Projection does not authorize publication, persistence, repair, or production approval.

## 5. Validation added

The existing `test_m7542_projection_input.py` suite now includes tests for:

- detached projection and deterministic replay;
- preservation of the base graph snapshot identity;
- source-occurrence and extractor provenance relations;
- absence of prohibited truth/acceptance relations;
- unchanged input graph on success;
- collision rejection without partial mutation;
- rejection of a missing file node for a non-exclusion observation without inventing one;
- explicit unresolved-gap projection to the source-snapshot and rule-obligation nodes without semantic acceptance.

The M7.5 workflow path filter now includes the projector module. The workflow already runs the complete `test_m7542_projection_input.py` file, so the new tests are included in that job.

**CI status:** the first exact-source workflow run, [46346151556](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46346151556), failed at `Run M7.5.42 projection input envelope tests`. All preceding M7.5 steps succeeded.

Static review identified a concrete compatibility defect in the failing path: the projector required a redundant `path` attribute on a base file node, while the canonical AE-32B representation binds the path in the node ID (`file:<path>`) and carries the source digest in `attributes.sha256`. Existing graph-snapshot fixtures use that canonical representation without a `path` attribute. The projector now checks the stable node ID and source digest instead. This correction was committed separately as `aea35dfde1e690da1db10c8b4f4844e1d353baac`.

This diagnosis is based on the source/test structure; the failed run's detailed step log was not available through the read interface. The correction is **not yet validated**. Acceptance still requires a successful workflow run on the corrected branch revision, with the complete projection test suite passing.

## 6. Explicit non-goals

This increment does not:

- unify all AE-32B and M7.5 consumers or query APIs;
- change the `SemanticGraph` schema;
- change AE-32B's existing graph-construction lifecycle;
- create a new graph snapshot v1 identity or rebind existing finding ledgers;
- mutate the epistemic stores or coverage dossiers;
- validate FEM equations, physical assumptions, numerical methods, convergence, or literature claims;
- assert that a graph-library import means the library is operationally used.

## 7. Next gates toward the unified graph engine

1. Obtain successful CI evidence for the exact implementation commit.
2. Add an independent projection-delta verifier that reconstructs the expected additions from the same verified source records and checks the receipt without trusting the projector's reported counts.
3. Define graph snapshot v2 identity and the finding-ledger rebinding contract for projected graph content.
4. Only after those contracts pass, integrate projection as an explicit, opt-in stage in AE-32B graph construction before graph fingerprinting and graph-service initialization.
5. Inventory and migrate graph consumers and query surfaces to the canonical graph without deleting the existing construction paths prematurely.

M7.5.42u is an implementation step toward one canonical graph substrate, not completion of graph-engine unification.
