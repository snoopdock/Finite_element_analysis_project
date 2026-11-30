# M7.5.44 — AE-32B opt-in verified-projection integration contract

**Branch:** `stage1/section-uuids`  
**Status:** opt-in deferred initialization and verified installation implemented; 4 integration tests passed CI; default activation remains disabled  
**Prerequisites:** M7.5.42u/v and initial M7.5.43 v2 builder/verifier CI validation  
**Scope:** software/execution structural semantics only

## 1. Purpose

M7.5.42u/v now provides a detached typed-observation projection and an independent delta verifier. M7.5.43 adds an opt-in v2 child snapshot and finding-ledger rebind. The next integration point is AE-32B, whose graph is the operational graph queried by `SemanticGraphAnalysisService`.

This document identifies the existing lifecycle boundary and defines a safe opt-in integration. It does not change AE-32B or activate the projection.

## 2. Observed AE-32B lifecycle

In `audit_engine/semantic_audit/ae32b/evidence_tools.py`, `RepositoryEvidenceTools.__init__` currently:

1. validates the repository root, requested revisions and trusted graph-backend selection;
2. runs `audit_repository` and captures the source report and manifest digest;
3. loads the indexed source content and revalidates the loaded source snapshot;
4. creates the library-independent `SemanticGraph` and initializes file/module/symbol indexes;
5. calls `self._build_graph()`, which creates file, module, symbol, import, workflow, decision-memory and static-finding graph records, then adds conservative static call edges;
6. marks the evidence index incomplete if source/structured/module issues were observed;
7. computes `self.graph_fingerprint = self._graph_fingerprint()`;
8. initializes telemetry and constructs `SemanticGraphAnalysisService` over `self.graph` with the selected traversal backend;
9. registers the evidence-tool handlers.

The critical insertion boundary is **after the base `_build_graph()` and evidence-index status update, but before graph fingerprinting and `SemanticGraphAnalysisService` construction**. At that point the canonical base graph exists, and no query service has yet captured it.

## 3. Missing inputs that must not be inferred

AE-32B's current constructor does not, by itself, establish all M7.5.42/43 inputs. The integration orchestrator must supply and verify:

- immutable source manifest and Git-object source reader;
- base v1 graph snapshot manifest and its coverage/LFS commitments;
- assurance claim, rule-coverage plan and epistemic coverage manifest;
- extractor inventory and execution report;
- typed-observation bundle and projection-input envelope;
- projection manifest and independent projection-verification result;
- v2 child snapshot manifest and finding-ledger rebinding record.

AE-32B must not invent an assurance claim, select rule IDs, infer scope exclusions, or synthesize typed observations from its own graph. The selected rule and evidence scope remain explicit upstream inputs.

## 4. Recommended integration shape

Use a separate AE-32C orchestration boundary, not a second graph model and not an unconditional constructor side effect.

Proposed sequence:

1. Construct the AE-32B base evidence index/graph using the existing source-bound path.
2. Build and verify the v1 base graph snapshot against that exact graph and source manifest.
3. Produce the typed-observation inventory, execution report, bundle and projection-input envelope from the immutable Git-object source reader.
4. Run M7.5.42u projection and M7.5.42v independent delta verification.
5. Build the v2 child snapshot and rebound finding ledger; run the independent v2 manifest verifier.
6. Pass the verified child graph plus v2 manifest as an explicit opt-in integration object.
7. Install the projected graph before computing `graph_fingerprint` and before constructing `SemanticGraphAnalysisService`.
8. Preserve all original AE-32B file/module/symbol indexes; projected typed nodes are additive. Any future code that indexes the new node types must be separately specified and tested.
9. Expose v2 snapshot ID, parent snapshot ID and verifier ID in provenance, while retaining the original source manifest digest.
10. Initialize the selected graph backend and query service against the final canonical `SemanticGraph`.

A separate orchestrator/factory is preferred over embedding M7.5 domain construction inside `RepositoryEvidenceTools`. If a constructor hook is eventually required, it must be optional, explicit and fail closed.

## 5. AE-32B invariants

- Default construction with no verified-projection input remains byte-for-byte behaviorally compatible with the existing path.
- The existing `_build_graph()` remains the base operational graph builder; it is not duplicated or replaced.
- The final graph remains the existing `SemanticGraph` model.
- Projection is additive and detached; it must not delete or mutate base nodes/edges.
- Graph fingerprinting occurs only after the selected final graph has been established.
- `SemanticGraphAnalysisService` is constructed only after final graph selection; it must never retain the pre-projection graph accidentally. The service's engine retains the exact supplied graph as its caller-graph mutation witness; the reference traversal backend may then make its own canonical deep copy under the existing G3 immutability contract.
- Backend selection remains trusted configuration. Libraries remain alternative computation backends selected by relevance to the query/analysis, not performance competitors.
- The backend-neutral graph query contract and parity verification remain unchanged.
- Query handlers must not treat `EvidenceObservation`, `SourceOccurrence`, `ExtractorCandidate`, `ExtractionOutcome`, `RuleObligation` or `UnresolvedEvidenceGap` as accepted truth.
- `STRUCTURALLY_OBSERVED` remains distinct from semantic acceptance; no findings or satisfied obligations are created by installation.
- The v1 snapshot, v1 finding ledger and original `RuleCoveragePlan.graph_snapshot_id` remain immutable.
- The `node_metadata` index must receive metadata entries for every newly projected node: `_resolve_node` recognizes graph IDs through this index, and `_describe_node` uses it to describe query results. New typed nodes must not be inserted into `file_nodes`, `module_nodes` or symbol indexes unless a separate typed-index contract explicitly requires it. For typed source records, the metadata view also exposes `source_path` as the canonical `path` locator and `source_content_sha256` as `source_sha256`; the underlying graph-node attributes retain their original typed names. This allows graph-derived source-path discovery and hash-checked follow-through without changing the graph schema.

## 6. Required integration tests

Before enabling the opt-in path, add tests proving:

1. no-input/default AE-32B construction retains the existing graph fingerprint, graph counts, provenance and query behavior;
2. verified projection is installed before fingerprinting;
3. graph service references the exact final graph object, not the pre-projection graph;
4. graph fingerprint changes deterministically with the verified projection and is stable on replay;
5. source, base graph, v1 manifest, v1 ledger, coverage and LFS inputs remain unchanged;
6. invalid projection receipt, invalid v2 manifest, parent mismatch or ledger mismatch fails before service construction;
7. failed installation leaves no partially installed graph or query service;
8. the original file/module/symbol indexes remain consistent with the preserved base graph;
9. projected node types are queryable through the backend-neutral graph service;
10. all registered graph backends preserve parity for representative projected-node queries;
11. runtime reports identify the final canonical graph and selected backend without claiming semantic acceptance;
12. no source code is executed and no network calls or source writes are introduced.

## 7. Rollout boundary

- First implementation must be opt-in and test-only.
- No default activation, persistence, publication, repair or automatic remediation.
- Do not delete the original constructor path.
- Do not change graph schema v1 or existing graph query contracts.
- Do not alter source coverage denominator or LFS commitments.
- Do not promote structural observations into truth/acceptance relations.
- Do not use this integration to validate FEM equations, physical assumptions, numerical methods, convergence, solver correctness or literature claims.

## 8. Current state

The v2 builder/verifier initial tranche passed exact-source CI in [run 46354901214](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46354901214), on commit `ad91657bbd42d04748a56da09680289828d1ff01`. The opt-in integration passed extended exact-source validation in [run 46356820816](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46356820816), on commit `ab7675caeb112217c995cdb7570c95976c3eb99a`; see `AE-32C-M7.5.44-Validation-Record-46356820816.md`. The five integration tests establish default-path compatibility, deferred fail-closed behavior, exact final-graph capture by the service, projected-node queryability, failure atomicity, and end-to-end investigator graph-query/source-read follow-through. Projection remains disabled by default; callers must explicitly defer service initialization and install a v2-verified graph before query tools become available. M7.5.46 now provides a two-phase orchestrator that prepares the exact v1 base snapshot/plan and then installs only after the caller supplies an explicit coverage manifest; see `AE-32C-M7.5.46-Validation-Record-46357182307.md`. The downstream AE-32C investigator consumes and checks the installed v2 lineage under M7.5.45; the same workflow run passed its six provenance-consumer tests.
