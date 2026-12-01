# AE-46 S1 — Ownership and Dependency Map

**Status:** IN PROGRESS — module ownership map and bounded consumer census recorded; full documentation/configuration sweep and final S1 closure remain open  
**Target branch:** `stage1/section-uuids`  
**Governing roadmap:** [AE-46 Structural Organization Roadmap](AE-46-Structural-Organization-Roadmap.md)  
**Scope:** Audit Engine and shared Graph Engine only  
**Source inspection base:** `2876701898c220c89c50ce58ff11cebbcf1c1cf7` (2026-12-01). The source baseline remains `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`. The ten commits after `22d645998c0e43a88e99bec6869ceecf796aee66` and the subsequent AE-46 documentation updates changed only these two Markdown records; no runtime source, tests, workflows, package metadata, dependency declarations or directory paths changed.

## 1. S1 objective

Establish a source-backed ownership and dependency map before moving or rewriting implementation. The target is a separate top-level `graph_engine/` package that contains only domain-neutral graph infrastructure. Audit Engine remains an independent consumer and retains repository-audit policy, extraction, LLM/provider integration, and audit-specific solver/reasoning machinery.

The future Supervisor is not implemented in this phase. Its existence is used only as a boundary test: Graph Engine must not require Audit Engine concepts to operate.

## 2. Confirmed package-level baseline

The current branch tree confirms:

- Top-level `graph_engine/` exists but currently contains only `impact_schema.json` and `impact_profiles/`; it is not yet the runtime package.
- The graph runtime is currently under `audit_engine/semantic_audit/graph/`, with `analysis/`, `backend/`, and `queries/`.
- The canonical graph model is under `audit_engine/semantic_audit/core/semantic_graph.py` (with related models in `models.py`).
- The graph runtime includes a mixed set of generic computation infrastructure and domain integrations.
- Audit Engine has a large milestone-labelled implementation history under `audit_engine/semantic_audit/ae01` through `ae32c`, alongside responsibility-oriented packages.
- Existing ADRs 032 and 033 require the semantic graph to remain the source of truth, adapters to isolate replaceable computation libraries, and consumers to use semantic query contracts rather than direct backend APIs.

This is a package-level observation only. It does not prove that every module is active or that all consumers have been found.

## 3. Provisional ownership classification

| Current area | Provisional target owner | S1 disposition |
|---|---|---|
| `semantic_audit/core/semantic_graph.py` and graph model types | Graph Engine | Generic identity/model candidate; inspect imports, serialization and compatibility |
| `graph/queries/` | Graph Engine | Generic query contracts candidate |
| `graph/analysis/` | Graph Engine only after Audit-specific memory/policy dependencies are removed | Inspect every module and call site |
| `graph/backend/` | Graph Engine | Adapter contracts and native library implementations; verify actual native operations and import direction |
| `graph/service.py`, `builder.py`, `serializer.py` | Split decision | Determine whether each is generic graph infrastructure or Audit-specific orchestration/projection |
| `domain_integration.py` | Audit Engine / future domain adapters | Mixed scientific and SAT-audit projection; do not move wholesale |
| `native_impact_analysis.py`, `section_impact_integration.py` | Likely Audit Engine integration | Validate whether semantics are repository/audit-specific |
| RDF/OWL modules | Unresolved; potentially split | Generic RDF mechanics may be shared; scientific vocabulary, audit policy and acceptance remain consumer-owned |
| `persistent_domain_state.py`, reasoning/document review modules | Unresolved; likely consumer/domain integration | Trace callers and persisted schema before assigning |
| `AuditWorkingMemory` | Audit Engine unless proven generic | Remove as Graph Engine default dependency; define only the minimum neutral storage contract if needed |
| LLM/provider modules and investigator | Audit Engine | Explicitly excluded from Graph Engine |
| `formal/` and high-assurance solver integrations | Audit Engine for current scope | Explicitly excluded from Graph Engine; no Supervisor copy or solver unification in this work |

## 4. Dependency rules to verify

Required direction:

```text
Audit Engine  ───────► Graph Engine ───────► optional graph libraries
Future Supervisor ──► Graph Engine
```

Forbidden dependencies from Graph Engine:

- `audit_engine.*` or `audit_engine.semantic_audit.*`;
- `providers.*`, LLM clients, prompts, investigator/runtime policy;
- `formal.*` or audit-specific solver contracts;
- scientific/SAT acceptance rules or repository source extraction.

Graph Engine may expose typed graph model, query, analysis, adapter, execution-result and provenance contracts. Consumers may supply domain-neutral graph inputs or narrow domain projections. The graph core must not import those consumer projections.

## 5. Finite S1 work units

### S1.1 — Freeze exact branch baseline
- Record current branch HEAD and compare it with the S0 source snapshot.
- Record whether intervening commits changed source, tests, workflows, package metadata or only documentation.
- All subsequent inventories must name the exact commit inspected.

**Exit evidence:** exact HEAD SHA and changed-path classification.

### S1.2 — Inventory Graph Engine modules
- Enumerate every module under `semantic_audit/graph/` and the canonical graph model files.
- For each module, record definitions, imports, imported internal packages, direct third-party backend calls, file-level responsibilities, and whether it is generic, consumer-specific, mixed, or unresolved.
- Identify package entry points and dynamic imports.

**Exit evidence:** complete module ownership table; no inferred ownership based only on filenames.

### S1.3 — Trace Audit Engine consumers
- Trace imports and call sites from AE-32A/B/C, other Audit Engine packages, CLI/scripts, workflows, and tests.
- Distinguish public API consumers from internal imports and test-only references.
- Record compatibility obligations and import aliases.

**Exit evidence:** consumer-to-module matrix with exact paths and evidence.

### S1.4 — Resolve graph-analysis memory coupling
- Trace `AuditWorkingMemory` construction, read/write semantics, persistence, lifecycle and callers.
- Decide whether it is audit policy/state or a genuinely generic graph-analysis workspace.
- If audit-specific, move its ownership to Audit Engine and make graph services accept an explicit neutral input/context only where required.
- Do not invent a generic memory framework.

**Exit evidence:** dependency decision and tests proving Graph Engine can initialize and execute without Audit Engine imports.

### S1.5 — Classify mixed integration modules
- Trace `domain_integration.py`, RDF/RDFLib, OWL, persistent domain state, document review and impact modules.
- Separate generic serialization/interoperability mechanics from domain vocabulary, extraction, policy and acceptance.
- Identify current consumers and whether any module is truly shared.

**Exit evidence:** per-module classification with consumer evidence and split/retain decisions.

### S1.6 — Define the minimal target layout and compatibility plan
- Prefer the existing top-level `graph_engine/` and its current contents.
- Select only the minimum responsibility subpackages justified by existing module cohesion (likely model/core, queries, analysis, backend/adapters, and generic serialization; exact names remain subject to S1.2–S1.5).
- Map old import paths to canonical new paths and identify temporary compatibility shims, if required.
- Update package discovery, optional dependencies, tests, workflows, scripts, docs, and serialization references in the migration plan.

**Exit evidence:** reviewed target tree, import migration map, rollback plan, and finite S2/S3 candidate.

## 6. S1 acceptance criteria

S1 is complete only when:

1. Exact inspected HEAD is recorded.
2. Every graph-runtime module has an evidence-backed ownership classification.
3. All known runtime, test, workflow, script and documentation consumers are mapped.
4. The Audit Engine-to-Graph Engine dependency direction is explicit and no reverse dependency is accepted.
5. The `AuditWorkingMemory` coupling has a concrete resolution.
6. Mixed RDF/OWL/scientific/SAT/document modules have explicit ownership decisions.
7. A minimal target folder layout and import-compatibility plan are recorded.
8. No source files or folders are moved during S1; no broad import migration, package-discovery/dependency change, workflow rewrite or functional rework is performed. The narrowly scoped S1.4 neutral-memory implementation and its focused tests are the only authorized source/test changes in S1. Any additional code change requires an explicit, bounded S1 decision and must not be presented as a structural migration.

## 7. Current status and stop condition

**Completed in this initial pass:** current package tree inspection; identification of the 63-file nested graph runtime; identification of the canonical graph model location; review of ADR-032 and ADR-033; confirmation that the top-level `graph_engine/` is currently only a shell.

**Still open:** full repository-wide reverse-consumer census for all graph modules, especially documentation/configuration and less obvious test/workflow/script references; confirmation of active versus historical status for several legacy/mixed modules; and final compatibility mapping. The exact-HEAD refresh, first-pass module import map, primary Audit Engine consumer trace, memory ownership decision, and first-pass mixed-domain classification are now recorded below.

**Stop condition:** do not begin file moves or code changes until all S1 acceptance criteria are met. If a module's ownership or consumer set remains uncertain, retain it in place and mark it unresolved rather than moving it speculatively.

## 8. Non-goals

- No new graph algorithm or graph library.
- No backend performance contest or universal ranking.
- No Audit Engine feature work or scientific Supervisor implementation.
- No LLM/provider or solver relocation.
- No mass rename of milestone packages.
- No deletion based solely on age, naming, or lack of obvious imports.
- No empty placeholder directories.


## 9. Exact-HEAD S1.1 evidence

- Inspected branch HEAD: `ccb063a6db4a949c26b33ae4525ad328bc4a8fd5`.
- Recursive Git tree: 2,582 paths; GitHub reported `truncated=false`.
- The intervening commits `bad723c4380e5c50fa70555df4770f2a58da2e34`, `c6197675883b2b7d0c34c6c80e3e3cf5fe185fab`, and `ccb063a6db4a949c26b33ae4525ad328bc4a8fd5` each changed only an AE-46 Markdown record. No source, tests, workflows, package metadata, or runtime configuration changed after the S0 source snapshot.
- The current tree contains 63 Python files under `audit_engine/semantic_audit/graph/`, the canonical graph model at `audit_engine/semantic_audit/core/semantic_graph.py`, and two non-Python files under `graph_engine/` (`impact_schema.json` and `impact_profiles/GE-03.yaml`).

**S1.1: PASS.** This report's module and consumer observations are bound to the exact HEAD above. The source-code baseline remains `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`.

## 10. S1.2 module ownership map

The following is a first-pass source/import classification. “Shared candidate” means the module's current behavior appears domain-neutral; it does not authorize moving the file before all consumers and compatibility obligations are accounted for.

| Current module/group | Observed responsibility and dependencies | Provisional owner | Disposition |
|---|---|---|---|
| `core/semantic_graph.py` | Canonical directed attributed graph model; dataclass/typing dependencies only; backend-neutral identity and graph integrity | Graph Engine | Strong shared-core candidate; preserve as the one canonical model |
| `graph/queries/` | Query, result and validation contracts; validation consumes canonical graph model | Graph Engine | Shared candidate |
| `graph/analysis/traversal.py` | Deterministic reference traversal; consumes canonical graph and generic evidence/identity models; no third-party backend import | Graph Engine | Shared candidate and reference correctness implementation |
| `graph/analysis/models.py`, `identity.py`, `context.py`, `observations.py`, `evidence.py`, `results.py`, `helpers.py`, `serialization.py` | Typed analysis vocabularies, deterministic identities, semantic context, observations/evidence/results and serialization | Graph Engine | Shared candidates; verify serialization consumers and public imports |
| `graph/analysis/structural.py`, `dependency.py`, `path.py` | Bounded graph queries over caller-supplied relation types; dependency defaults to generic `IMPORTS`/`DEPENDS_ON` but permits explicit relation types | Graph Engine | Shared candidates |
| `graph/analysis/impact.py` | Reverse-impact analysis with hard-coded software-oriented defaults (`IMPORTS`, `DEPENDS_ON`, `CALLS`, `INVOKES`, `TESTS`) and ownership relations | Audit Engine or a later explicitly domain-neutral impact contract | Mixed; do not move unchanged into shared core |
| `graph/analysis/memory.py` | In-memory registry of analysis results; collision detection and graph-fingerprint staleness; no persistence or audit policy in implementation | Graph Engine | Generic behavior, Audit-specific name/docstring; see S1.4 |
| `graph/analysis/engine.py`, `graph/service.py` | Query dispatch, traversal backend construction, result publication and public facade; currently import the canonical model/query/backend modules through `audit_engine.*` and default to `AuditWorkingMemory` | Graph Engine after decoupling | Shared candidate with explicit boundary repairs |
| `graph/backend/adapter_interface.py`, `adapter_traversal.py`, native adapters, `optional_backend_support.py` | Backend-neutral projection contract, native adjacency, identity mapping, loss/capability reports, and NetworkX/igraph/graph-tool/SciPy/SNAP adapters | Graph Engine | Shared runtime candidate; preserve native-operation and edge-occurrence contracts |
| `graph/backend/backend_factory.py`, `backend_pipeline.py`, `backend_selector.py`, `capability_registry.py`, `execution_context.py`, `execution_result.py` | Backend construction, capability checks, execution result and provenance-aware pipeline | Graph Engine | Shared candidates; update dynamic import strings during migration |
| `graph/backend/provenance.py`, `provenance_serializer.py`, `provenance_artifact.py`, `artifact_metadata.py` | Backend transformation/provenance records and artifact serialization | Graph Engine if consumers confirm domain-neutral use | Candidate; direct consumer census remains open |
| `graph/backend/backend_benchmark.py`, `backend_benchmark_campaign.py` | Benchmark/campaign code; imports NetworkX/SciPy directly and the benchmark imports `PersistentDomainGraphStore` | Validation/tooling boundary, not Graph Engine runtime | Keep out of shared runtime; do not turn cleanup into a performance ranking exercise |
| `graph/builder.py` | Converts audit report imports/symbols into `SoftwareModule`, `SoftwareDependency`, `Symbol`, `IMPORTS` and `USES` graph records | Audit Engine | Audit-specific builder; not the canonical graph model |
| `graph/serializer.py` | Basic JSON serialization of `SemanticGraph.to_dict()` | Unresolved | Compare with model serialization and analysis artifact serializer; do not move/delete until consumers are known |
| `graph/domain_integration.py` | Projects scientific and SAT-audit evidence; imports `core.knowledge_graph`, graph analysis service and `decision_memory.assurance_integration` | Mixed consumer/domain adapter | Do not move wholesale; scientific and SAT-audit ownership needs a separate decision |
| `graph/persistent_domain_state.py` | GE-02 durable scientific/document graph state; imports domain integration and `audit_engine.semantic_audit.evolution.service`; defines domain-specific review relations | Future Supervisor/domain integration candidate, with shared storage mechanics unresolved | Not shared Graph Engine runtime in current form |
| `graph/native_impact_analysis.py`, `section_impact_integration.py` | Domain-specific impact projection; section integration imports `core.document_model` and scientific graph integration | Future Supervisor/document-domain candidate | Keep out of shared Graph Engine |
| `graph/owl_constraints.py`, `owl_ontology.py`, `rdf_export.py`, `rdf_interoperability.py`, `rdflib_query_layer.py`, `rdflib_scientific_index.py`, `rdflib_provenance_audit.py`, `rdflib_interoperability_campaign.py`, `rdflib_production_integration.py` | RDF/OWL and RDFLib implementation currently coupled to scientific graph projection, persistent domain state and scientific vocabulary | Future Supervisor/domain integration, with generic RDF mechanics unresolved | Do not move wholesale; separate only demonstrably generic serialization/interoperability |
| `graph/structural_reasoning.py`, `reasoning_change_review.py`, `reasoning_document_review.py` | G7 scientific structural rules, document/change review and bounded domain reasoning | Future Supervisor/domain integration | Not shared graph computation infrastructure |
| `graph_engine/impact_schema.json`, `impact_profiles/GE-03.yaml` | Current top-level graph folder content; GE-03 profile describes dependency propagation/impact analysis and points to a graph-impact test | Unresolved; likely consumer-level impact configuration | Do not assume these files define the generic Graph Engine package contract |

### 10.1 Import-boundary observations

- The canonical graph model itself has no Audit Engine imports.
- Query and analysis modules import the model and query contracts through `audit_engine.semantic_audit.*` absolute paths. The current namespace is therefore embedded throughout the runtime even where the behavior is generic.
- `GraphAnalysisEngine` lazily imports `NetworkXGraphTraversalEngine` and `NativeAdapterGraphTraversalEngine` through the Audit Engine package path.
- `BackendFactory` uses dynamic `importlib.import_module("audit_engine.semantic_audit.graph.backend." + module_name)`; a simple file move would leave runtime backend loading broken.
- Native adapter modules consume the shared model, traversal-direction vocabulary and adapter contract. The adapter boundary is conceptually reusable, but its package paths and direct type imports must move together.
- The existing `tests/semantic_graph/test_g3_architecture_boundaries.py` prevents analysis/query modules from importing third-party graph libraries and prevents selected audit-finding/report terms in analysis. It does **not** currently enforce the stronger new rule that Graph Engine must not import `audit_engine.*` or `supervisor.*`.

## 11. S1.3 consumer-to-module map

| Consumer | Observed graph dependency | Type of dependency |
|---|---|---|
| `audit_engine/semantic_audit/ae32b/evidence_tools.py` | Constructs `SemanticGraph`; imports `SemanticContext`, `GraphQuery`, `QueryType`, `SemanticGraphAnalysisService`, graph/edge fingerprint functions; selects and reports the requested traversal backend | Primary active Audit Engine runtime consumer |
| `audit_engine/semantic_audit/ae32c/investigator.py` | Imports AE-32B evidence tools and lazily imports `graph_fingerprint` for graph snapshot checks | Audit orchestration consumer; does not directly construct the graph service in the inspected source |
| `audit_engine/semantic_audit/ae32a/audit.py` | Contains a text-indicator scan for graph API tokens when producing repository architecture evidence; the inspected module does not import the graph runtime for this scan | Audit inventory/diagnostic consumer, not a graph runtime call site |
| `tools/validate_semantic_graph_analysis.py` | Builds a graph fixture and exercises service, query, identity and analysis behavior | Direct validation entry point |
| `tools/gb03_native_backend_conformance.py` | Imports canonical model, traversal, adapter traversal, NetworkX traversal and optional backend support | Direct native conformance entry point |
| `.github/workflows/05_semantic_graph_analysis_validation.yml` | Runs `tests/semantic_graph` and `tools/validate_semantic_graph_analysis.py` | Graph analysis validation workflow |
| `.github/workflows/e85-native-graph-backend-conformance.yml` | Filters backend/runtime paths and runs adapter/native conformance tools and tests | Backend conformance workflow |
| `.github/workflows/m7_1_manual_native_backend_smoke.yml` | Runs native-backend smoke/performance benchmark tooling | Benchmark validation workflow; not a reason to put benchmark code in Graph Engine runtime |
| `tests/semantic_graph/` | 123 test files in the exact inspected tree; includes core query/analysis/traversal tests, adapter/native conformance, GE scientific/domain integration, RDF/OWL, document/impact reasoning and later evidence/provenance workflows | Mixed test surface; must be split by module ownership during migration, not moved as one block |
| `tests/semantic_audit/test_ae32c_graph_utilization*.py`, `test_ae32c_graph_pilot.py`, related AE-32C tests | Verify Audit Engine's graph-tool availability, use, source follow-through and investigation-level reporting | Audit Engine integration tests, not Graph Engine unit tests |

The exact test names inspected for core behavior include `test_analysis_engine_service.py`, `test_g3_models.py`, `test_g3_architecture_boundaries.py`, `test_m1_adapter_protocol_networkx.py`, `test_e85_native_backend_conformance.py`, `test_ge01_domain_integration.py`, `test_ge02_persistent_domain_state.py`, `test_g4_rdf_export.py` and `test_ri04_production_integration.py`. The broader `tests/semantic_graph/` directory is not a homogeneous Graph Engine test package.

**Consumer census limitation:** this is a source-backed map of the primary direct consumers and validation entry points inspected so far. A complete reverse-reference sweep across every test, workflow, script, documentation page, example, configuration file and dynamically loaded path is still required. S1.3 therefore remains open; no module is declared unused.

## 12. S1.4 memory ownership decision

The current `AuditWorkingMemory` implementation in `graph/analysis/memory.py`:
- stores `GraphAnalysisResult` objects in an in-process dictionary keyed by analysis ID;
- rejects an analysis-ID collision when the serialized result differs;
- can suppress stale results when the caller supplies a current graph fingerprint;
- exposes stale analysis IDs;
- has no durable storage, audit policy, repository state, provider state, or solver state.

The implementation is therefore a **generic graph-analysis result workspace**, not intrinsically Audit Engine policy/state. Its current class name and docstring incorrectly imply an audit-only owner. Both `GraphAnalysisEngine` and `SemanticGraphAnalysisService` construct it by default.

**Decision:** the shared Graph Engine owns the neutral `GraphAnalysisMemory` contract and its in-memory implementation. The default graph service and analysis engine use that neutral implementation. The former `AuditWorkingMemory` name is retained only as a compatibility alias because it was already exported from the analysis package's public `__all__`; it is not the semantic owner or the default type. The alias remains provisional until the migration preflight and external-consumer obligations are reconciled. No persistence layer or generic memory framework is introduced.

The existing `tests/semantic_graph/test_analysis_engine_service.py` covers explicit memory injection, deterministic analysis identity, stale-result suppression and stale-ID reporting. The implementation preserves these semantics and adds assertions for neutral defaults and the compatibility alias.

**S1.4 implementation checkpoint:** neutral naming/default wiring and focused structural tests have been committed. Independent execution without `audit_engine.*` imports remains an open gate because the graph runtime, canonical model and query contracts are still physically nested under `audit_engine/semantic_audit/`; satisfying that gate requires the separately planned package-boundary migration. Do not claim S1.4 closed until that independent-import test can run against the top-level Graph Engine package.

## 13. S1.5 mixed integration ownership decisions

1. **Scientific and SAT-audit projection:** `domain_integration.py` is not generic graph infrastructure. It depends on scientific graph validation and decision-memory assurance APIs. It is mixed; split or re-home only after identifying which consumer owns each projection.
2. **Persistent state:** `persistent_domain_state.py` is not a neutral graph database. It binds GE-01 scientific/domain envelopes, domain-specific review relations, and the existing semantic graph evolution service. Treat it as consumer/domain integration, not shared graph core.
3. **RDF/OWL:** current RDF/OWL modules are coupled to scientific graph projection, persistent domain state and scientific indexing. Keep these out of Graph Engine as currently implemented. A small generic RDF serializer/interoperability component may be extracted only if its inputs/outputs and consumers prove it has no scientific vocabulary or acceptance semantics.
4. **Document and scientific reasoning:** `structural_reasoning.py`, `reasoning_change_review.py`, `reasoning_document_review.py`, `native_impact_analysis.py` and `section_impact_integration.py` are domain-level reasoning/integration modules. They are future Supervisor candidates, not shared graph algorithms.
5. **Audit graph construction:** `builder.py` explicitly translates audit report imports and symbols into software-specific node types and relation labels. It belongs to Audit Engine. It is not a second canonical graph model.
6. **Impact analysis:** the generic traversal primitive is shared; the current `ImpactAnalyzer` embeds software relationship defaults and ownership vocabulary. Keep its current implementation Audit-owned until an explicit, domain-neutral impact contract is justified by both consumers.
7. **Backend benchmark campaigns:** these are validation/tooling artifacts, not graph runtime. Their continued presence under `graph/backend/` is a placement question for S2, not justification for a new runtime layer.

**S1.5: first-pass ownership decisions recorded.** Full consumer evidence for all mixed modules remains open.

## 14. Packaging and minimal target layout

The current `pyproject.toml` package discovery includes `audit_engine*`, `core*`, `providers*`, `formal*` and other packages, but does **not** include `graph_engine*`. The top-level `graph_engine/` currently has no Python package entry point in the inspected tree. Therefore, a source move alone would not create a correctly packaged reusable subsystem.

The migration plan must include:
- an explicit `graph_engine` package entry point;
- `graph_engine*` in setuptools package discovery;
- optional backend dependencies and the SNAP/graph-tool environment constraints documented at the correct package boundary;
- import-path updates, including dynamic factory imports;
- tests that install/build the package rather than relying only on repository-root `pythonpath`.

**Candidate minimal layout (not yet approved for migration):**

```text
graph_engine/
    __init__.py
    semantic_graph.py
    queries/
    analysis/
    backend/
    impact_schema.json        # retain only if S2 proves this schema is domain-neutral
    impact_profiles/          # retain only profiles owned by the shared contract
```

This reuses the existing top-level folder and mirrors only the three stable responsibility groups already present in the implementation. Do not add `core/`, `services/`, `adapters/`, `serialization/` or other extra layers without a concrete reason. Audit-specific builder/impact behavior, scientific/SAT domain projections, RDF/OWL vocabularies, document reasoning, LLM/provider integration and solver policy do not move into this package.

The future Supervisor is not created in S1. Its scientific-content adapters and reasoning will depend on Graph Engine from the consumer side; Graph Engine will not depend on a future Supervisor package.

## 15. S1 status, unresolved evidence and next finite action

| S1 work unit | Status | Evidence / remaining work |
|---|---|---|
| S1.1 exact branch baseline | PASS | Exact HEAD, complete tree and docs-only intervening commits recorded |
| S1.2 graph module inventory | FIRST-PASS COMPLETE | All 63 graph-runtime Python paths enumerated; imports and primary responsibilities reviewed; some benchmark/provenance/legacy consumers remain unverified |
| S1.3 consumer census | IN PROGRESS | Primary AE-32A/B/C, tests, tools and three principal workflows mapped; complete reverse-reference sweep across all docs/examples/configs/workflows remains |
| S1.4 memory boundary | DECISION RECORDED | Generic result workspace; neutral Graph Engine ownership; compatibility obligations still to be checked |
| S1.5 mixed modules | FIRST-PASS COMPLETE | Main scientific/SAT/RDF/OWL/document modules classified; exact consumer mapping and split decisions remain |
| S1.6 minimal layout | CANDIDATE RECORDED | Top-level package with model, queries, analysis and backend; packaging and compatibility plan still to be finalized |

**S1 remains IN PROGRESS.** The current evidence is sufficient to reject moving the entire `audit_engine/semantic_audit/graph/` directory wholesale. It is not yet sufficient to authorize any source move or deletion.

**Next finite action:** finish S1.3 by tracing every direct and dynamic consumer of the graph-runtime modules across tests, scripts, workflows, examples, documentation and configuration. Then close the unresolved provenance/serializer/benchmark/profile consumers and produce the old-to-new import compatibility matrix. Do not begin S2 or change runtime source until that census is complete and the target layout is reviewed.

No runtime source, imports, tests, workflows, package metadata, dependencies or folders have been changed in S1.


## 16. S1.3 expanded consumer evidence

The following references were inspected at the exact source baseline `bda7ed221b30e55257891d2b87f7d20d76b4a7e4` (the current branch HEAD `948a2b0db49303d433a33da07e3ca433d85b5054` contains documentation-only AE-46 commits after that source snapshot).

### 16.1 Runtime consumers

| Consumer | Graph Engine-facing symbols/operations | Migration obligation |
|---|---|---|
| `audit_engine/semantic_audit/ae32b/evidence_tools.py` | Imports `SemanticGraph`, `SemanticContext`, `GraphQuery`, `QueryType`, `SemanticGraphAnalysisService`; constructs repository graphs; routes graph-neighbor/path/context operations through the service; imports graph/edge fingerprints for snapshot identity | Primary production consumer. Update its imports and graph construction/query contract together; preserve its public evidence-tool outputs and selected-backend telemetry |
| `audit_engine/semantic_audit/ae32c/investigator.py` | Lazily imports `graph_fingerprint` for graph snapshot checks; imports AE-32B evidence tools and provider contracts | Keep investigator/provider orchestration Audit-owned; update only the graph identity import |
| `audit_engine/semantic_audit/ae32a/audit.py` | `_graph_api_evidence` scans repository source text for graph API tokens; inspected function does not import or execute the graph runtime | Audit inventory remains Audit-owned; update token vocabulary only if the public API name actually changes |
| `tools/validate_semantic_graph_analysis.py` | Constructs canonical graph and service, exercises queries, analysis identity and validation artifact | Move/rename import targets; keep as a repository validation tool, not a production Graph Engine module |
| `tools/gb01_native_smoke.py` | Constructs graph and calls `BackendFactory` directly | Update imports; preserve adapter construction evidence |
| `tools/gb02_backend_traversal_smoke.py` | Runs bounded service queries for all configured backends and checks parity/backend identity | Update imports; keep under tools |
| `tools/gb03_native_backend_conformance.py` | Exercises canonical model, traversal, adapter traversal, NetworkX and optional backend support | Update imports; keep native-operation conformance outside the runtime package |
| `tools/gb04_repository_backend_conformance.py` | Uses AE-32B repository evidence tools and checks backend-native graph query telemetry | Keep Audit integration in tool; update graph-runtime imports only |
| `tools/gb05_native_backend_performance_benchmark.py`, `tools/gb06_task_suitability_campaign.py` | Use graph model, fingerprints, traversal and native adapters for measurement/campaign workloads | Keep as validation tools; do not make benchmarks a Graph Engine selection authority |
| `tools/ae32c_graph_snapshot.py`, `tools/ae32d_graph_assisted_audit.py` | AE-32C source snapshot / audit artifacts; graph snapshot uses AE-32B and AE-32C canonicalization, while graph-assisted audit composes AE-32B tools | Audit-owned snapshot/investigation workflows; not generic Graph Engine clients |
| `tools/run_ae32c_graph_pilot.py`, `tools/aggregate_ae32c_graph_utilization.py` | Audit pilot/evaluation orchestration | Audit-owned; no graph-core ownership transfer |

### 16.2 Test consumers by responsibility

The exact tree contains 123 Python files under `tests/semantic_graph/`; this directory is mixed. The inspected direct consumer tests establish these groups:

- **Graph model/query/analysis:** `test_g3_models.py`, `test_analysis_engine_service.py`, `test_analysis_identity.py`, `test_analysis_serialization.py`, `test_dependency_analysis.py`, `test_path_analysis.py`, `test_query_validation.py`, `test_traversal.py`, `test_g3_architecture_boundaries.py`.
- **Backend adapters and native execution:** `test_m1_adapter_protocol_networkx.py`, `test_e82_networkx_traversal_backend.py`, `test_e83_multi_backend_traversal.py`, `test_e85_native_backend_conformance.py`, `test_e88_networkx_repository_backend.py`, `test_e88_repository_backend_cleanup.py`, `test_gb01_optional_native_backends.py`, `test_gb011_snap_python39_compat.py`, `test_snap_worker_adapter.py`, `test_snap_worker_docker_lifecycle.py`, `test_m74_task_suitability_acceptance.py`, `test_m74_snapshot_mutation_integrity.py`, `test_m74_repository_side_effects.py`, `test_m74_full_repository_task_campaign.py`.
- **Audit-specific impact and change-set analysis:** `test_e84_graph_impact_analysis.py`, `test_e86_change_set_impact.py`, and the impact cases within `test_m74_task_suitability_acceptance.py`.
- **Backend measurement/campaign tooling:** `test_g6_backend_benchmark.py`, `test_g62_backend_benchmark_campaign.py`, `test_m7_native_backend_performance_benchmark.py`, `test_m72_task_suitability_campaign.py`, `test_m73_campaign_dossier.py`, `test_m74_detached_native_conformance_dossier.py`. These validate tooling and must not be conflated with Graph Engine runtime tests.
- **Scientific/domain integration:** `test_ge01_domain_integration.py`, `test_ge02_persistent_domain_state.py`, `test_ge03_native_impact_analysis.py`, `test_ge04_section_impact_integration.py`, `test_g4_rdf_export.py`, `test_g4_rdf_interoperability.py`, `test_g5_owl_constraints.py`, `test_g5_owl_ontology.py`, `test_ri01_rdflib_query_layer.py`, `test_ri02_rdflib_scientific_index.py`, `test_ri03_rdflib_provenance_audit.py`, `test_ri04_production_integration.py`, `test_g71_structural_reasoning.py`, `test_g72_reasoning_change_review.py`, `test_g73_reasoning_document_review.py`. These remain consumer/domain tests, not Graph Engine core tests.
- **Audit investigation integration:** `tests/semantic_audit/test_ae32c_graph_utilization.py`, `test_ae32c_graph_utilization_aggregate.py`, `test_ae32c_graph_pilot.py`, and `test_ae32c_patch2_graph_workflow_fidelity.py`. They validate AE-32C graph usage and investigation fidelity rather than own the graph runtime.

The broader directory also contains AE-29/AE-32C source snapshot, provenance, publication, epistemic and remediation tests. Their directory location alone does not make them Graph Engine tests. A full import scan of all 123 files remains a closure task; the above list is the directly inspected set, not a claim that every possible test consumer has been enumerated.

### 16.3 Workflow consumers

At the inspected tree, the directly relevant workflow paths include:

| Workflow | Observed responsibility | Migration obligation |
|---|---|---|
| `.github/workflows/05_semantic_graph_analysis_validation.yml` | Runs `tests/semantic_graph` and `tools/validate_semantic_graph_analysis.py` | Update test selection/import paths; avoid treating all tests in that directory as Graph Engine-owned |
| `.github/workflows/08_semantic_graph_evolution_validation.yml` | Runs semantic graph and semantic graph evolution suites | Preserve evolution subsystem boundary; inspect whether its graph tests require the moved public model |
| `.github/workflows/e85-native-graph-backend-conformance.yml` | Path-filters backend runtime and invokes GB03/GB04 and adapter tests | Update path filters and tool imports; preserve per-backend native conformance |
| `.github/workflows/m7_1_manual_native_backend_smoke.yml` | Runs the native-backend smoke benchmark | Update tool/test imports; preserve benchmark as non-authoritative validation |
| `.github/workflows/m7_4_backend_task_acceptance.yml` | Runs task-level analyzer acceptance for selected backends and graph mutation/snapshot checks | Update paths/imports; preserve operation-specific task evidence |
| `.github/workflows/m7_4_detached_e85_e88_dossier.yml` | Packages detached E85/E88 conformance evidence | Preserve artifact schema and dossier workflow; no runtime move is implied |
| `.github/workflows/m7_4_source_snapshot_integrity_cost.yml` | Exercises AE-32C source snapshots and selected M7.4 integrity tests | Distinguish AE-32C snapshot tests from graph runtime tests |
| `.github/workflows/ae32c_source_snapshot_manifest.yml` | Runs source-manifest, snapshot and packaging-boundary tests, including graph snapshot tests | Keep AE-32C source/provenance ownership; update only imports that truly target Graph Engine |

The workflows `ae32c_trusted_publisher.yml` and `ae32d-machine-verification.yml` were inspected and do not show direct imports or command invocations of the graph runtime in their workflow bodies. They remain Audit Engine workflows. Workflow path filters and reusable action references still require a final full-file sweep before a move.

### 16.4 Documentation and command-line compatibility

The following current documentation was inspected and contains graph-runtime or API-contract references:
- `docs/architecture/G3.0_semantic_graph_analysis_implementation_report.md` records the current nested query/analysis/service paths and the compile/test command.
- `docs/audit-engine/AE-32B-graph-grounded-evidence-tools.md` documents the AE-32B service-facing graph operations and CLI usage; it describes the stable evidence-tool boundary but does not define a separate Graph Engine package.
- `docs/audit-engine/AE-32C-Graph-Backend-Compatibility-and-Utilization-Roadmap.md` records BackendFactory, native adapters, routing and backend execution evidence.
- `docs/audit-engine/AE-32C-M1-Adapter-Protocol-and-Conformance-Contract.md` records the adapter protocol and conformance obligations.
- `docs/audit-engine/AE-32C-E8.5-Native-Graph-Backend-Conformance.md` distinguishes RDFLib from the five traversal adapters.
- `docs/audit-engine/AE-32C-M7.4-Task-Suitability-Assessment-Contract.md` requires the public GraphAnalysisEngine route, edge-occurrence/evidence fidelity and native adjacency telemetry.
- `docs/architecture/GE-01_graph_identity_and_domain_integration.md` documents scientific graph projection and the existing module CLI.

There are hundreds of Markdown files in the exact repository tree, many milestone and evidence records. The above is a targeted architecture/API/operational document set, not a complete document-reference census. Historical run reports should generally remain historical records; update only current architecture, active operator instructions and examples. Before source migration, a literal old-path reference scan must produce a bounded list and classify each hit as active instruction, test evidence, historical record or obsolete pointer.

### 16.5 Configuration, dynamic loading and module execution

- `pyproject.toml` currently discovers `audit_engine*`, `core*`, `providers*`, `formal*` and other packages but omits `graph_engine*`. A standalone Graph Engine move must add package discovery and prove an installed-wheel import; repository-root `pythonpath` tests are insufficient.
- `requirements.txt` currently places `rdflib`, NetworkX, SciPy and igraph in the base requirements. `pyproject.toml` has optional `graph-core` and `graph-igraph` extras. These dependency declarations are inconsistent in optionality and must be reconciled only as part of the bounded packaging migration, not changed during S1.
- `BackendFactory.create()` dynamically imports `audit_engine.semantic_audit.graph.backend.<adapter_module>`. This string-based loader will not be found by a normal static import graph and must be updated atomically with the adapter package move.
- `GraphAnalysisEngine._create_traversal_engine()` lazily imports the NetworkX and native adapter traversal implementations using absolute `audit_engine.semantic_audit.graph.backend.*` paths. Those paths must move with the corresponding runtime modules.
- The analysis package `__init__.py` publicly re-exports `AuditWorkingMemory`, `GraphAnalysisEngine`, `GraphAnalysisResult`, analyzers, traversal types, serializers and identity functions. The queries package `__init__.py` re-exports `GraphQuery`, `QueryType`, result and validation contracts. These exports form the current import surface used by tests and consumers.
- Domain command modules are invoked with `python -m audit_engine.semantic_audit.graph.domain_integration`, `...rdf_export`, `...rdf_interoperability`, `...owl_constraints`, `...owl_ontology`, and `...persistent_domain_state`. These modules remain outside the shared Graph Engine candidate and their module paths must not be broken by moving only the generic files.
- `graph_engine/impact_schema.json` is a four-field required-key shape (`source_snapshot`, `node_count`, `edge_count`, `impact_candidates`). `impact_profiles/GE-03.yaml` names “Dependency Propagation and Impact Analysis” and points to `test_ge03_impact_analysis.py`, whose current test only checks a two-node/one-edge report shape. Neither file is imported by the graph runtime in the inspected code. They are not evidence of an implemented impact engine or an established Graph Engine API. Retain them pending a separate schema/profile ownership decision.

## 17. Provisional old-to-new import map and migration constraints

This map is a migration plan only; it is not an instruction to move files during S1.

| Current import/module | Candidate canonical import/module | Treatment |
|---|---|---|
| `audit_engine.semantic_audit.core.semantic_graph` | `graph_engine.semantic_graph` | Move the one canonical model; decide whether the old path remains a minimal re-export shim |
| `audit_engine.semantic_audit.graph.service` / `audit_engine.semantic_audit.graph.SemanticGraphAnalysisService` | `graph_engine.service` / `graph_engine.SemanticGraphAnalysisService` | Move the generic facade; update AE-32B and tools; retain only a narrow old public facade if compatibility evidence requires it |
| `audit_engine.semantic_audit.graph.queries.*` | `graph_engine.queries.*` | Move query contracts/results/validation as one cohesive package; update tests/tools |
| `audit_engine.semantic_audit.graph.analysis.context/dependency/evidence/helpers/identity/models/observations/path/results/serialization/structural/traversal` | `graph_engine.analysis.*` | Move generic analysis types and algorithms together; preserve schema versions and deterministic identity |
| `audit_engine.semantic_audit.graph.analysis.memory.AuditWorkingMemory` | `graph_engine.analysis.memory.GraphAnalysisMemory` (provisional name) | Rename the generic result workspace; optional old alias only if a real compatibility consumer is found |
| `audit_engine.semantic_audit.graph.backend.adapter_interface/adapter_traversal/*_adapter/networkx_traversal/optional_backend_support/backend_factory/backend_selector/capability_registry/execution_context/execution_result/backend_pipeline/provenance*` | `graph_engine.backend.*` | Move adapter contracts, native implementations, factory and execution/provenance types together; change dynamic import root and lazy traversal imports atomically |
| `audit_engine.semantic_audit.graph.analysis.impact.ImpactAnalyzer` | No shared destination approved | Keep Audit-owned until its software-relation defaults and policy are separated from the generic traversal algorithm |
| `audit_engine.semantic_audit.graph.builder` | No shared destination | Keep Audit-owned: maps repository report/import/symbol evidence to software-specific nodes and relations |
| `audit_engine.semantic_audit.graph.domain_integration`, `persistent_domain_state`, RDF/OWL, scientific/document reasoning and impact integration modules | No shared destination | Keep consumer/domain-owned; do not move wholesale |
| `audit_engine.semantic_audit.graph.backend.backend_benchmark*` and campaign/dossier tools | `tools.*` or retained validation location; unresolved | Not runtime adapter code; keep out of Graph Engine core and do not introduce backend performance ranking |
| `audit_engine.semantic_audit.graph.serializer.serialize_graph` | Unresolved | No direct consumer found in the inspected primary call sites; compare with `SemanticGraph.to_dict()` and analysis serializer before any retirement |
| `audit_engine.semantic_audit.graph.backend.provenance_artifact.ProvenanceArtifactWriter` and serializer | `graph_engine.backend` only if a concrete consumer/schema contract is demonstrated | No production call site identified in the inspected direct consumers; do not declare dead without full reference scan |
| `graph_engine/impact_schema.json` and `impact_profiles/GE-03.yaml` | Unresolved | Not imported by runtime; assess whether they are Audit Engine profile/config artifacts or obsolete shells before retention/move |

### 17.1 Compatibility and packaging constraints

1. Avoid mirroring the full old directory tree under `graph_engine/`. The target package remains `graph_engine/__init__.py`, `semantic_graph.py`, `service.py`, and the existing cohesive `queries/`, `analysis/`, `backend/` packages.
2. Keep consumer/domain modules in their current package during the first migration. This avoids moving scientific and audit responsibilities merely because they currently share a directory.
3. Update all internal imports to `graph_engine.*`; do not allow Graph Engine to import the old Audit Engine path. A legacy shim, if required, must live on the consumer side and re-export the new implementation.
4. Update `BackendFactory`'s dynamic import root and all lazy imports in the same atomic trial as backend package movement.
5. Update `pyproject.toml` package discovery and optional dependency declarations only with the package migration; validate both source-tree imports and a built/installed package.
6. Keep the existing backend-specific conformance workflows and tests. Change their path filters and imports without changing backend semantics or treating libraries as competitors.
7. Keep RDF/OWL and domain-specific module execution paths unchanged until a separately bounded consumer/domain migration is authorized.
8. No compatibility shim should duplicate implementation, hold policy, or become a permanent second package. Each shim needs a named consumer and removal condition.

**S1.3 status:** SUBSTANTIAL PARTIAL. The primary runtime consumers, direct validation tools, principal test families, graph-related workflows, selected architecture/API documents, dynamic imports, module invocations and package metadata are now mapped. The remaining closure work is a complete import/reference scan of all 123 `tests/semantic_graph/` files, all scripts/tools and all Markdown/configuration references at this exact branch SHA, followed by classifying every old-path hit. No module is declared unused.

**S1.6 status:** CANDIDATE MAP RECORDED, NOT APPROVED FOR MOVEMENT. The candidate target layout and compatibility rules above are sufficient to plan a small migration after S1.3 closure; they are not yet a source-change authorization.


## 18. S1.3 bounded reference-sweep update (2026-11-30)

### 18.1 Exact branch and source identity

- Branch: `stage1/section-uuids`.
- Inspected HEAD: `3dcbf4414ab9b1de0b44625d570edb83a54e728c`.
- Recursive tree: 2,582 paths; GitHub reported `truncated=false`.
- Source baseline: `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`.
- Comparison from the earlier recorded S1 HEAD `ccb063a6db4a949c26b33ae4525ad328bc4a8fd5` to this HEAD reports four documentation commits and changes only these two files: this S1 map and the AE-46 roadmap. No runtime source, tests, workflows, package metadata, dependencies or folder paths changed in that interval.

### 18.2 Scanned source-reference surfaces

| Surface | Files scanned at exact HEAD | Scope and interpretation |
|---|---:|---|
| `tests/semantic_graph/` | 123 Python files | Graph model, query, analysis, backend adapter, conformance, domain integration and campaign test families; references must be migrated or retained as compatibility tests according to ownership |
| `tools/` | 87 Python files | Graph validation, backend conformance, repository campaign, dossier and snapshot tooling; these are validation/operational consumers, not Graph Engine runtime modules |
| `scripts/` | 163 Python files | Repository automation and graph/audit scripts; preserve supported entry points and distinguish active scripts from historical helpers |
| `.github/workflows/` | 54 YAML files | Workflow commands, path filters and validation entry points; workflow references must be updated atomically with any moved runtime package |
| Targeted Markdown/configuration set | 275 files | Graph/backend/semantic architecture and audit-engine records, README files, decision specs, and packaging/configuration manifests; not a full scan of all Markdown or all documentation |

The targeted documentation scan confirmed legacy module-path references in active architecture instructions, including:

- `docs/architecture/G4_RDF_interoperability_structural_round_trip.md`: `python -m audit_engine.semantic_audit.graph.rdf_export` and `...rdf_interoperability`;
- `docs/architecture/GE-01_graph_identity_and_domain_integration.md`: `python -m audit_engine.semantic_audit.graph.domain_integration`;
- `docs/architecture/GB-01_igraph_graph_tool_SNAP_adapters.md`: the canonical model path `audit_engine.semantic_audit.core.semantic_graph.SemanticGraph`;
- the AE-46 S0/S1 records: documented dynamic imports, lazy imports, and old-to-new compatibility mapping.

These are not all shared Graph Engine consumers. The RDF/domain command paths are explicitly retained as consumer/domain-owned modules in the current migration boundary. The canonical model reference and generic runtime paths require a coordinated import migration and a deliberate compatibility decision.

### 18.3 Remaining census limits

The scan above is deliberately reported as bounded, not exhaustive. The repository has 580 Markdown files and 543 files under `docs/`; only the 275-file targeted set described above was scanned in this pass. The complete documentation sweep, non-obvious string-built import paths outside the scanned patterns, and a final one-to-one reconciliation of every live consumer against the migration matrix remain open. No module is declared unused based on the bounded scan.

**S1.3 remains SUBSTANTIAL PARTIAL.** This evidence improves the consumer map but does not satisfy the all-consumer acceptance criterion. No source move is authorized.


## 19. S1 continuation — exact current HEAD and source revalidation (2026-12-01)

### 19.1 Branch freshness

- Branch: `stage1/section-uuids`.
- Exact inspected HEAD before this documentation update: `22d645998c0e43a88e99bec6869ceecf796aee66`.
- Compared with the prior recorded S1 inspection HEAD `3dcbf4414ab9b1de0b44625d570edb83a54e728c`, the two intervening commits changed only:
  - this S1 ownership/dependency map;
  - the AE-46 structural organization roadmap.
- No runtime source, tests, workflows, package metadata, dependency declarations or directory paths changed in that interval.
- The recursive tree at the current HEAD contains 2,582 paths and is not truncated.
- The source baseline remains `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`.

### 19.2 Revalidation of the ownership boundary

The current branch source was re-opened for the canonical model, graph service, graph analysis, backend contract, native adapter implementations, domain integration, and the complete 63-file graph-runtime path inventory.

This revalidation confirms:

- `graph_engine/` remains a configuration shell containing `impact_schema.json` and `impact_profiles/GE-03.yaml`; it is not yet a Python runtime package.
- The canonical `SemanticGraph` remains at `audit_engine/semantic_audit/core/semantic_graph.py`. Its implementation remains library-independent and permits domain-neutral node and relation vocabularies.
- The graph query, analysis and backend modules remain physically nested under `audit_engine/semantic_audit/graph/`.
- Generic analysis modules still import the canonical model through `audit_engine.semantic_audit.core.semantic_graph`; the backend adapter contract still imports traversal vocabulary through the Audit Engine namespace.
- The backend factory and analysis engine retain dynamic/lazy imports rooted at `audit_engine.semantic_audit.graph.backend`. These must be migrated atomically with the backend package, not treated as ordinary static-import replacements.
- The analysis service still defaults to `AuditWorkingMemory`; the S1.4 decision to replace that ownership/name with a neutral graph-analysis result workspace remains unimplemented.
- Scientific/RDF/OWL/document-domain integration remains in the same nested directory and must remain outside a wholesale shared-runtime move.

This is source revalidation, not a new consumer census. It does not close the outstanding documentation/configuration reference sweep or prove that any module is unused.

### 19.3 S1 disposition

- S1.1 remains PASS; its recorded source baseline is unchanged.
- S1.2 remains FIRST-PASS COMPLETE; current source revalidation found no structural change to the 63-file graph runtime.
- S1.3 remains SUBSTANTIAL PARTIAL. The full all-documentation reference sweep, dynamic/string-built reference reconciliation, and one-to-one consumer-to-module closure are still outstanding.
- S1.4 remains DECISION RECORDED, implementation and compatibility proof pending.
- S1.5 remains FIRST-PASS COMPLETE, with consumer evidence and any future generic RDF extraction still unresolved.
- S1.6 remains a candidate layout only; no source movement is authorized.

**Next finite action:** close the remaining old-path reference sweep over the unscanned documentation/configuration surfaces and reconcile every hit against the S1.3 consumer matrix. Keep historical evidence records unchanged unless they are active instructions. Do not start source movement, package creation, import rewrites, or S2 until the S1 acceptance criteria are met.

**Change boundary:** this continuation records documentation only. No runtime source, tests, workflows, package metadata, dependencies or folders are changed.


## 20. S1.3 continuation — workflow, packaging and documentation reference reconciliation (2026-12-01)

### 20.1 Exact inspected revision

- Branch: `stage1/section-uuids`.
- Inspected HEAD before this documentation update: `bb5b1df09e44ca9eae57655620fc121d5506a0ed`.
- Recursive Git tree: 2,582 paths; GitHub reported `truncated=false`.
- Source baseline remains `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`.
- The 54 YAML workflow files under `.github/workflows/` (including the archived orchestration workflow) were opened and searched for graph runtime paths, graph test paths, backend conformance tools and package names. The five directly relevant current workflow families are described below.
- A targeted 78-file unique documentation subset was opened from the graph/semantic architecture, Audit Engine graph records, ADRs and graph wiki records. This is not the full 580-file Markdown corpus: 20 additional files in the 98-path graph-focused filename set and the remaining unrelated Markdown/configuration surfaces are not yet closed. The earlier 275-file targeted sweep remains bounded evidence, not an exhaustive documentation census.

### 20.2 Workflow reference classes

The workflow scan establishes four distinct kinds of reference. They must not be handled as one global path rewrite.

| Workflow/reference family | Current references | Classification and migration treatment |
|---|---|---|
| `e85-native-graph-backend-conformance.yml` | Path filters on `audit_engine/semantic_audit/graph/backend/**`; tests under `tests/semantic_graph/`; `tools/gb03_native_backend_conformance.py` and `tools/gb04_repository_backend_conformance.py` | Direct backend-runtime validation consumer. Update runtime path filters and tool imports atomically with the backend package move; retain the tests/tools as validation surfaces. |
| `m7_4_backend_task_acceptance.yml` | Path filter on `audit_engine/semantic_audit/graph/**`; M7.4 tests under `tests/semantic_graph/` | Direct broad graph-runtime path filter plus Audit task-acceptance tests. Narrow the filter to actual moved paths during migration; do not move all M7.4 tests into Graph Engine. |
| `m7_1_manual_native_backend_smoke.yml` | Backend benchmark tool and its test under `tests/semantic_graph/` | Benchmark/measurement validation, not runtime ownership. Keep the tool/test outside Graph Engine and update only imports if they consume moved model/adapter contracts. |
| `m7_4_detached_e85_e88_dossier.yml`, `m7_4_source_snapshot_integrity_cost.yml`, `ae32c_source_snapshot_manifest.yml` | Test selections and commands under `tests/semantic_graph/`, including graph snapshot, source integrity, LFS/submodule and detached dossier tests | Mixed Audit Engine evidence and validation workflows. Preserve their current responsibilities; update only direct imports of moved graph contracts and any path filters that explicitly name moved runtime files. |
| `05`–`19` semantic validation workflows and archived orchestration workflow | Broad `tests/semantic_graph` suite selections | Test-directory coupling, not proof that each workflow consumes the graph runtime. Preserve suite behavior; do not classify every test selected by these workflows as Graph Engine-owned. |
| M7.5.10–M7.5.30 and M7.5.38 workflow families | Repeated test discovery under `tests/semantic_graph/`, generally scoped to AE-32C epistemic, source, provenance, ledger and evidence tests | Audit Engine test organization. The directory name is historical/convenient grouping, not a package-ownership signal. No broad test relocation is authorized. |
| Other inspected workflows | No direct graph-runtime import, command, or path-filter hit in the scan patterns | No graph package migration action identified; retain their existing purpose. |

### 20.3 Packaging and dependency constraints revalidated

- `pyproject.toml` package discovery includes `audit_engine*`, `core*`, `providers*`, `formal*` and other packages, but omits `graph_engine*`. The top-level `graph_engine/` currently has no Python package entry point. A package extraction therefore requires a coordinated package-discovery change and a built/installed-package import test; source-tree imports alone are insufficient.
- `pyproject.toml` declares `graph-core` with NetworkX, SciPy and igraph, and separately declares `graph-igraph`; `requirements.txt` also installs NetworkX, SciPy, igraph and RDFLib in the base environment. This is an optionality inconsistency to resolve in a bounded packaging decision. It does not justify ranking libraries or changing backend selection policy.
- `.github/environments/e85-graph-tool.yml` is an environment selector, not a runtime import surface. SNAP's separate Python 3.9 environment and worker requirements remain an adapter deployment concern; do not fold the SNAP worker into the Graph Engine core package merely because its adapter is shared.
- `graph_engine/impact_schema.json` and `graph_engine/impact_profiles/GE-03.yaml` are not imported by the graph runtime in the inspected source. The profile points to `tests/semantic_graph/test_ge03_impact_analysis.py`; that reference is a test/profile linkage, not evidence that the files implement or define the generic Graph Engine contract.

### 20.4 Documentation findings and active command compatibility

The opened graph-specific documentation subset confirms these reference classes:

1. **Active domain command paths:** RDF export/interoperability, OWL ontology build/verify, and scientific domain integration are documented with `python -m audit_engine.semantic_audit.graph.*` commands. These modules remain outside the shared Graph Engine candidate. Their command paths must remain valid during the first extraction.
2. **Canonical model path:** adapter documentation still names `audit_engine.semantic_audit.core.semantic_graph.SemanticGraph` as the source of truth. This is an active architecture/API reference and must be revised with the model migration, or explicitly documented as a temporary compatibility import.
3. **Active Audit consumer documentation:** AE-32B documents the graph service as an Audit Engine evidence-tool dependency. AE-32C backend records document the adapter factory and selected traversal path. These describe consumer behavior, not ownership of the shared implementation.
4. **Structural/runtime records:** G3.0 and AE-46 records name the nested graph package paths and should be updated as current architecture records after a migration; historical validation reports should remain immutable evidence.
5. **Architecture decisions:** ADR-032/033 and related graph ADRs define semantic graph source-of-truth, adapter and query boundaries. Their design constraints remain applicable; they do not themselves authorize a physical move.

The targeted documentation scan is not a full-text census of all 580 Markdown files. No claim is made that every old-path string has been found.

### 20.5 Unresolved module and artifact closure

The current source review reinforces these decisions:

- `graph/serializer.py` serializes `SemanticGraph.to_dict()` to a file. It is separate from `analysis/serialization.py`, which serializes versioned `GraphAnalysisResult` artifacts. No direct production consumer has yet been established for the former. Keep it unresolved; do not merge or delete based on apparent overlap.
- `backend/provenance.py`, `provenance_serializer.py`, `provenance_artifact.py` and `artifact_metadata.py` form a plausible generic backend-provenance group, but the inspected direct consumer map does not establish a production call chain. Keep them out of the approved move set until a complete symbol/reference scan proves their callers and artifact schema obligations.
- `backend_benchmark.py` and `backend_benchmark_campaign.py` are measurement tools, not runtime adapters. The benchmark imports `PersistentDomainGraphStore`, which is a domain-state dependency. Keep benchmark/campaign modules outside Graph Engine; do not treat their results as backend promotion or universal performance ranking.
- The analysis artifact serializer is distinct from graph-model serialization and is a shared candidate because its schema is tied to `GraphAnalysisResult`; preserve its schema/version compatibility.
- The GE-03 impact schema/profile remain unresolved consumer-level artifacts. They are not part of the generic Graph Engine core by default.

### 20.6 Reconciliation and remaining closure

The workflow and selected-document evidence now supports the following refinements to the migration matrix:

- Workflow path filters and CLI module invocations must be tracked separately from Python import consumers.
- `tests/semantic_graph/` is a mixed test collection spanning generic graph contracts, Audit Engine integration, scientific/RDF/OWL domain features, backend validation, and AE-32C epistemic/evidence workflows. It must not be moved wholesale with the runtime.
- The first migration should leave all consumer/domain modules and their command paths in place. It should move only the verified generic model/query/analysis/backend subset and update its direct consumers.
- Package discovery, optional dependency declarations, workflow path filters, and old import compatibility are separate acceptance checks within the later migration trial.
- The full documentation/configuration scan, remaining 20 graph-focused documentation files, non-obvious dynamically constructed references, and a one-to-one consumer-to-module reconciliation remain open. The serializer/provenance/artifact/profile decisions above remain unresolved rather than being marked unused.

**S1.3 status: SUBSTANTIAL PARTIAL — expanded.** All 54 workflow YAML files have now been inspected for graph-runtime and graph-test references, and the selected graph-focused documentation subset has been expanded. This materially improves the workflow and command compatibility map but does not close the all-documentation or all-consumer acceptance criterion.

**S1.6 status: CANDIDATE MAP RECORDED, NOT APPROVED.** Package discovery, optional dependency consistency, mixed test ownership and artifact consumers remain migration obligations.

**Next finite action:** finish the remaining graph-focused documentation files and perform a source-wide symbol/reference reconciliation for the serializer, provenance writer, artifact metadata, benchmark entry points and GE-03 profile. Then update the consumer-to-module matrix with explicit active, validation-only, documentation-only, historical and unresolved classifications. Do not start source movement or package creation before this closure.

**Change boundary:** this continuation records evidence and decisions only. No runtime source, tests, workflows, package metadata, dependencies or folders are changed.


## 21. S1.3 documentation subset closure correction (2026-12-01)

A reconciliation of the documentation scan ledger against the branch tree identified 98 unique Markdown paths selected by graph/semantic/AE-46 filename patterns. All 98 were opened and checked for old graph-runtime paths, graph module commands, key service/factory symbols and candidate `graph_engine.*` references. The final 12 files (AE-32C coverage/evidence records and ADR-037/038) contained no matching old runtime path or direct Graph Engine import/command references.

This closes the **98-file graph-focused filename-selected subset**, not the repository-wide documentation census. The exact branch tree contains 580 Markdown files; 482 files outside this selected subset have not been exhaustively scanned in this continuation. Some may contain incidental graph references even though their filenames do not identify them as graph-focused. The previous 275-file targeted documentation/configuration scan remains a separate bounded scan; its overlap with this 98-file set is not summed or treated as additional unique coverage.

**S1.3 remains SUBSTANTIAL PARTIAL.** The 54 workflow YAML files and 98-file graph-focused documentation subset are now checked, but source-wide symbol/reference reconciliation and the full documentation/configuration census remain open. No source move is authorized.


## 22. S1.3 focused source-consumer reconciliation — serializers, provenance and backend tests (2026-12-01)

A focused follow-up opened the relevant implementation modules and 28 unique test/tool candidates selected by serializer, provenance, artifact, benchmark, impact and backend-conformance responsibilities.

### 22.1 Confirmed test consumers

| Consumer | Exact dependency found | Ownership implication |
|---|---|---|
| `tests/semantic_graph/test_analysis_serialization.py` | Imports and exercises `AnalysisArtifactSerializer` from the graph analysis package | Direct test consumer of the versioned analysis-result serializer; retain as a Graph Engine contract test after import migration. |
| `tests/semantic_graph/test_analysis_engine_service.py` | Imports `SemanticGraphAnalysisService`, `GraphQuery`, `QueryType`, and `AuditWorkingMemory`; explicitly constructs the current memory type | Direct service/memory compatibility test. It must be rewritten to assert the neutral Graph Engine memory contract and prove the service no longer needs Audit Engine imports. |
| `tests/semantic_graph/test_g3_models.py`, `test_analysis_identity.py` | Import public analysis and query package exports | Public package re-export compatibility obligations. |
| `tests/semantic_graph/test_gb01_optional_native_backends.py` | Imports canonical model, `BackendFactory`, selector, capability registry, execution context, pipeline and optional-backend support | Direct backend contract and factory tests; move imports with the backend package, preserving optional-library behavior. |
| `tests/semantic_graph/test_m1_adapter_protocol_networkx.py` | Imports canonical model, traversal vocabulary, reference traversal, adapter interface, NetworkX adapter and NetworkX traversal engine | Direct adapter protocol and native traversal consumers. |
| `tests/semantic_graph/test_gb011_snap_python39_compat.py` | Imports canonical model, factory, execution context and projection support; asserts SNAP factory registry entry | SNAP adapter registration and Python-version compatibility obligation. |
| `tests/semantic_graph/test_snap_worker_adapter.py`, `test_snap_worker_docker_lifecycle.py` | Import the SNAP worker adapter and monkeypatch fully qualified old module paths such as `audit_engine.semantic_audit.graph.backend.snap_worker_adapter.subprocess.run` | Migration must update monkeypatch target strings as well as ordinary imports. A source-only import rewrite is insufficient. |
| `tests/semantic_graph/test_g6_backend_benchmark.py`, `test_g62_backend_benchmark_campaign.py` | Import benchmark and campaign modules from `graph.backend` | Benchmark tests validate tooling, not Graph Engine runtime ownership. Keep benchmark/campaign outside the shared runtime and decide their Audit-owned tooling destination separately. |
| `tests/semantic_graph/test_ge03_native_impact_analysis.py`, `test_ri03_rdflib_provenance_audit.py` | Exercise `PersistentDomainGraphStore` and scientific graph state | Domain-state consumers; do not move these tests or their implementation into Graph Engine. |

The focused scan also inspected `tools/gb05_native_backend_performance_benchmark.py`, `tools/gb06_source_snapshot_integrity_benchmark.py`, and selected AE-32D validation tools. Their responsibility remains validation/campaign tooling rather than Graph Engine runtime.

### 22.2 Serializer and provenance disposition

- `analysis/serialization.py` exposes `AnalysisArtifactSerializer` for `GraphAnalysisResult`; the direct test consumer above confirms this is an established analysis artifact contract and a shared Graph Engine candidate.
- `graph/serializer.py` exposes `serialize_graph()` and writes `SemanticGraph.to_dict()`. No direct caller was identified in the focused test/tool set. Keep unresolved; do not merge it with analysis serialization or delete it without a broader reference scan.
- `backend/provenance.py`, `provenance_serializer.py`, `provenance_artifact.py` and `artifact_metadata.py` are structurally plausible backend provenance utilities. No direct production call chain or focused test consumer was identified in the files inspected here. Keep unresolved and outside the approved move set pending a complete symbol scan.
- `backend_benchmark.py` imports `PersistentDomainGraphStore` as well as NetworkX/SciPy and the canonical model. This confirms it is not a clean, domain-neutral runtime adapter. Keep it outside Graph Engine runtime and separate benchmark evidence from backend capability/selection authority.

### 22.3 Remaining proof obligations

The scan is deliberately scoped to likely consumers; it does not prove that the serializer or provenance artifact writer is unused. Before any retirement or move decision, search every Python source, test, script and configuration surface for:
- `serialize_graph`;
- `ProvenanceArtifactWriter`, `ProvenanceSerializer`, `ArtifactMetadata`;
- `ProvenanceRecord`, `TransformationRecord`, `LossAssessment`;
- benchmark module imports and module invocations;
- `PersistentDomainGraphStore` imports outside its domain integration/test boundary.

Also preserve string-based monkeypatch paths and dynamic module loaders in the final compatibility inventory.

**S1.3 remains SUBSTANTIAL PARTIAL.** This focused source-consumer reconciliation identifies concrete test obligations and sharpens the unresolved artifact decisions; it does not close the full source-wide symbol/reference census or authorize source movement.


## 23. S1.3 focused runtime-symbol reconciliation — confirmed import and ownership edges (2026-12-01)

This section records a branch-pinned inspection of the named implementation, adapter, test and tool files at the current S1 baseline. It is a targeted consumer reconciliation, not a claim that every Python file in the repository has been exhaustively searched.

### 23.1 Confirmed direct runtime consumers

| Consumer | Confirmed graph dependency | Required migration treatment |
|---|---|---|
| `audit_engine/semantic_audit/ae32b/evidence_tools.py` | Imports `SemanticContext`, `GraphQuery`, `QueryType`, `SemanticGraphAnalysisService`; also lazily imports graph/edge fingerprints | Audit Engine consumer. Keep in Audit Engine; update imports and preserve lazy-import behavior when the shared contracts move. |
| `audit_engine/semantic_audit/ae32c/graph_rule_engine.py` | Imports `graph_fingerprint` | Audit rule-engine consumer; update the one direct import. |
| `audit_engine/semantic_audit/ae32c/investigator.py` | Imports `graph_fingerprint` in the investigation path | Audit investigation consumer; preserve the lazy/late import boundary. |
| `audit_engine/semantic_audit/evolution/impact.py` | Imports `AnalysisType` and `GraphAnalysisResult` | Audit Engine evolution consumer of shared analysis contracts; update import paths, but keep evolution policy and orchestration in Audit Engine. |
| `audit_engine/semantic_audit/evolution/service.py` | Imports `SemanticContext` and `GraphAnalysisResult` | Same boundary: retain Audit Engine service, migrate only shared contract imports. |
| `audit_engine/semantic_audit/evolution/memory.py` | Imports `deterministic_id` | Retain Audit Engine memory implementation; migrate the shared identity helper import. |
| `audit_engine/semantic_audit/graph/domain_integration.py` | Imports graph identity and `SemanticGraphAnalysisService` | This module is a domain bridge, not neutral graph infrastructure; retain in Audit Engine/domain integration and update only shared imports. |
| `audit_engine/semantic_audit/graph/analysis/impact.py` | Implements `ImpactAnalyzer` with repository/software-specific relation vocabulary (`IMPORTS`, `DEPENDS_ON`, `CALLS`, `INVOKES`, `TESTS`, ownership relations), bounded change-set semantics and repository evidence fields | Do not move unchanged into the generic Graph Engine. Extract generic traversal/impact mechanics only if a separate domain-neutral contract can be demonstrated; retain software-audit semantics in Audit Engine. |
| `audit_engine/semantic_audit/graph/service.py` and `analysis/engine.py` | Default to `AuditWorkingMemory` | Shared service cannot retain this Audit-specific default. S1.4 still requires a neutral memory contract/implementation, with an explicit compatibility adapter for existing Audit callers. |

### 23.2 Backend provenance: implementation exists, but its artifact lifecycle is incomplete

The focused inspection establishes a real internal producer chain:

`BackendPipeline.execute()` creates `BackendExecutionResult` with `ProvenanceRecord`, `TransformationRecord` and `LossAssessment`. The pipeline is directly exercised by `tests/semantic_graph/test_gb01_optional_native_backends.py` (including NetworkX and SciPy cases). These three record models and the execution-result contract are therefore not dead code; they belong with the shared backend execution contract unless later schema analysis finds domain coupling.

The downstream artifact path is less complete:

- `ProvenanceSerializer` converts a `BackendExecutionResult` into a dictionary/JSON document.
- `ProvenanceArtifactWriter` wraps that serialized result with `ArtifactMetadata` and writes a JSON file.
- The inspected adapter, pipeline, test and tool files show no caller of `ProvenanceArtifactWriter`; the selected test/tool corpus contains no direct test of the writer or `ArtifactMetadata`.
- No direct adapter use of `BackendExecutionContext.provenance_tracking` was found in the adapter files inspected. The pipeline currently emits provenance records unconditionally rather than gating them on that flag.

Disposition: retain `BackendExecutionResult` and the three record types as an active backend contract; classify serializer/writer/metadata as implemented but without an established production artifact lifecycle. Do not delete them or claim they are unused repository-wide. Before migration, decide whether to complete a versioned backend-execution artifact contract or explicitly mark the writer as optional tooling; preserve its import/API only if a consumer is established.

### 23.3 Graph-model serialization

`graph/serializer.py` exposes `serialize_graph(SemanticGraph, output_path)` and writes `SemanticGraph.to_dict()`. It is distinct from `analysis/serialization.py`, which serializes versioned `GraphAnalysisResult` objects. No direct caller or dedicated test for `serialize_graph` was identified in the inspected implementation, tests and tools. Keep it unresolved pending the full reference scan; do not merge it with analysis-result serialization.

### 23.4 Domain-owned persistent graph state and GE-03 artifacts

The GE-03 implementation is explicitly scientific-domain state, not generic backend infrastructure:

- `graph/persistent_domain_state.py` defines `PersistentDomainGraphStore` and imports the scientific `domain_integration` layer.
- `graph/native_impact_analysis.py` consumes that store, verifies scientific-knowledge domain state and produces review-candidate-only impact reports.
- `tests/semantic_graph/test_ge03_native_impact_analysis.py` exercises scientific concepts/propositions, persistent generations, verified transitions, read-only candidate analysis and negative authority assertions.
- `tests/semantic_graph/test_ri03_rdflib_provenance_audit.py` also imports the persistent store and scientific graph integration.
- `backend/backend_benchmark.py` imports the persistent scientific store to construct a persisted benchmark source. This is a domain coupling inside a benchmark tool, not a reason to move the store into the shared Graph Engine.
- The top-level `graph_engine/impact_schema.json` contains only four required report keys. `graph_engine/impact_profiles/GE-03.yaml` points to `tests/semantic_graph/test_ge03_impact_analysis.py`, whose current test only checks a small report-shaped dictionary. The actual GE-03 behavior is exercised by the separate native scientific integration test above. These two files are therefore profile/schema/test-fixture artifacts, not evidence that the top-level `graph_engine/` is already a runtime package or that its GE-03 profile defines the shared engine contract.

Disposition: keep persistent scientific state, scientific integration, RDF/OWL modules and GE-03 domain impact logic outside the shared Graph Engine. The benchmark's persisted-source dependency should be removed or isolated before that benchmark is considered a portable Graph Engine validation tool.

### 23.5 Dynamic import and test-string compatibility obligations

- `BackendFactory.create()` constructs the module path string `audit_engine.semantic_audit.graph.backend.` plus the selected adapter module. It also switches SNAP to `snap_worker_adapter` based on `AE32C_SNAP_WORKER_IMAGE`. This is a dynamic import edge and must migrate with the factory/backend package as one unit.
- `analysis/engine.py` imports query validation and traversal implementations through the old package namespace.
- `backend/adapter_interface.py` imports `TraversalDirection` from the analysis package; moving backend adapters independently of the traversal vocabulary would create a dependency inversion.
- SNAP worker tests monkeypatch fully qualified old module paths, so the migration compatibility layer must cover string-based patch targets.
- Tools `gb02_backend_traversal_smoke.py`, `gb03_native_backend_conformance.py`, `gb05_native_backend_performance_benchmark.py` and `validate_semantic_graph_analysis.py` import graph runtime contracts directly. Keep these tools outside the runtime package and update only their contract imports. `gb05` is a benchmark, not an adapter implementation or a backend-selection authority.
- `tests/semantic_graph/test_gb01_optional_native_backends.py` is a direct backend-pipeline/factory consumer. The G6/G6.2 benchmark tests are consumers of benchmark tooling. The GE-03/RDF tests are consumers of domain integration. These test responsibilities must remain distinct during test reorganization.

### 23.6 Updated responsibility disposition

| Responsibility/module group | S1 disposition |
|---|---|
| Canonical `SemanticGraph` model | Shared Graph Engine core candidate; preserve canonical identity and serialization contract. |
| Query models, validation and results | Shared Graph Engine query contract candidate. |
| Generic traversal, graph identity/fingerprints and analysis result models | Shared Graph Engine analysis candidate. |
| Backend adapter interface, native adapters, capability registry, selector, factory, execution context/result and pipeline | Shared Graph Engine backend candidate; migrate as a dependency-closed unit. |
| `ProvenanceRecord`, `TransformationRecord`, `LossAssessment` | Active backend execution contract; retain with backend pipeline. |
| `ProvenanceSerializer`, `ProvenanceArtifactWriter`, `ArtifactMetadata` | Implemented artifact path, but production lifecycle/test consumer not established; unresolved. |
| `AnalysisArtifactSerializer` | Active versioned analysis-result contract; shared candidate. |
| `serialize_graph` | No direct consumer found in inspected scope; unresolved, separate from analysis serializer. |
| `ImpactAnalyzer` | Audit/software-domain policy semantics; do not move unchanged. |
| Repository builder, domain integration, persistent scientific store, native GE-03, RDF/OWL, document reasoning | Audit/scientific-domain-owned; retain outside shared Graph Engine. |
| Benchmark and campaign modules | Validation/tooling; keep outside runtime. Remove or isolate scientific-store coupling before treating as portable. |
| AE-32C investigation/rule/evidence modules and evolution services | Audit Engine consumers; retain and update shared imports. |
| Tests, workflows and validation tools | Keep with their current responsibilities; update references, not ownership wholesale. |

**S1.3 status: SUBSTANTIAL PARTIAL — source-consumer map materially expanded.** The listed direct consumers, dynamic import edge, pipeline provenance producer and domain-specific GE-03 dependencies are now evidenced. A complete all-source reference scan remains outstanding; no absence claim beyond the inspected files is made.

**S1.4 status: DECISION RECORDED, IMPLEMENTATION PENDING.** Neutral Graph Engine memory remains a prerequisite for moving the shared analysis service. The current service and engine must not acquire an Audit Engine dependency in the extracted package.

**S1.6 status: CANDIDATE RESPONSIBILITY MAP UPDATED, NOT APPROVED.** No source move, package creation, import rewrite, dependency change or test/workflow modification is authorized by this inspection.


## 24. S1.3 legacy Audit Engine consumer reconciliation (2026-12-01)

### 24.1 Exact revision and evidence boundary

- Branch: `stage1/section-uuids`.
- Source inspection base: `2876701898c220c89c50ce58ff11cebbcf1c1cf7`.
- The branch comparison from `22d645998c0e43a88e99bec6869ceecf796aee66` to this tip reports ten commits and changes only the two existing AE-46 Markdown records.
- The source baseline remains `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`; no runtime, test, workflow, packaging, dependency or directory change occurred in that interval.
- The recursive tree contains 2,363 blob paths and 580 Markdown files; GitHub reports the tree as untruncated.

### 24.2 Additional direct consumers in earlier Audit Engine packages

The repository artifact `artifacts/audit_engine/ae32a/architecture_wiring_report.md` is a useful discovery lead: it reports 62 source files and 92 import occurrences for graph-analysis APIs, and lists twelve earlier Audit Engine modules. However, the artifact does not supply the inspected source revision. Its aggregate count is therefore **not** accepted as an exact-HEAD census or as proof of runtime reachability.

The following twelve source modules were independently opened at the exact branch tip above. Their graph imports are present in current source:

| Audit Engine consumer | Current graph dependency | Compatibility treatment |
|---|---|---|
| `ae01/pipeline.py` | Canonical graph model, public graph service, query contracts, graph/edge identity functions | Retain AE-01 pipeline ownership; update shared API imports during extraction. |
| `ae01/publication.py` | Lazy imports of the canonical model and graph/edge fingerprints inside report verification | Preserve the late-import boundary and update the shared identity/model paths. |
| `ae09/investigate.py` | Canonical model, graph fingerprint, `GraphAnalysisEngine`, query contracts | Retain log-correlation/investigation ownership; update shared imports. |
| `ae10/science.py` | Canonical model, graph fingerprint, public graph service and query contracts | Retain current scientific-audit consumer; do not move its scientific policy into Graph Engine. |
| `ae11/numerics.py` | Canonical model, graph fingerprint, public graph service and query contracts | Retain current FEM numerical-evidence consumer; future Supervisor ownership is a separate decision. |
| `ae12/analyze.py` | `GraphAnalysisEngine` and query contracts | Retain code-failure-mode analysis; update shared imports. |
| `ae13/admission.py` | Canonical model and graph fingerprint | Retain admission/validation policy in AE-13; update shared model/identity imports. |
| `ae13/bindings.py` | Analysis result/status contracts, identity helpers, graph service/query contracts, canonical edge model | Retain observation/evidence binding and verification policy; update only shared imports. |
| `ae15/flow.py` | Canonical graph model and graph fingerprint | Retain bounded source-flow analysis; update shared model/identity imports. |
| `ae15/publication.py` | Canonical graph model and graph fingerprint | Retain AE-15 publication and observation-seal behavior; update shared imports. |
| `ae16/operations.py` | Canonical graph model and graph fingerprint | Retain operational-evidence ledger behavior; update shared imports. |
| `ae24/contracts.py` | Canonical model, AE-13 graph admission, graph fingerprint | Retain semantic-contract admission; keep AE-13 validation as a consumer-owned dependency and update only the shared graph imports. |

These are real source-level import edges, not merely references in historical documentation. Their import presence does not by itself prove that every module is invoked in production; the corresponding test/CLI and workflow consumers must remain separately classified.

### 24.3 Test and validation compatibility obligations

The exact-HEAD tree and selected test files establish additional obligations beyond AE-32B/AE-32C:

- `tests/ae01/test_vertical_slice.py` imports the graph analysis model contract.
- `tests/semantic_audit/test_ae09_investigation.py`, `test_ae10_science.py`, `test_ae11_fem.py`, and `test_ae12_code_failures.py` exercise the corresponding consumer pipelines.
- `test_ae13_legacy_adapter.py` uses the canonical graph model; `test_ae13_many_to_many.py` directly constructs `SemanticGraphAnalysisService` with `GraphQuery`/`QueryType` and consumes analysis contracts.
- `test_ae15_flow.py` consumes graph fingerprints; `test_ae16_operations.py` exercises the operations ledger; `test_ae24_semantic_contracts.py` consumes graph identity.
- Existing `tools/check_ae09_patch.py` through `check_ae16_patch.py`, plus `run_ae15_flow.py` and `run_ae16_operations.py`, are Audit Engine validation/operator entry points. They do not become Graph Engine runtime modules because they test or invoke a graph-consuming audit feature.

These tests, tools, and their workflow selection remain in their current ownership locations unless a separate test/tool reorganization is justified. The test directory must not be moved wholesale with the shared runtime.

### 24.4 Boundary and migration implications

The compatibility matrix must account for at least these old import surfaces:

| Existing import surface | Candidate shared import | Consumer-side responsibility |
|---|---|---|
| `audit_engine.semantic_audit.core.semantic_graph` | `graph_engine.semantic_graph` | Audit Engine consumers retain their own domain logic and import the shared model. |
| `audit_engine.semantic_audit.graph.analysis.identity` | `graph_engine.analysis.identity` | Preserve deterministic graph/edge identity semantics and serialized fingerprints. |
| `audit_engine.semantic_audit.graph.analysis.engine` | `graph_engine.analysis.engine` | Preserve bounded query execution and traversal routing; keep consumer policy outside. |
| `audit_engine.semantic_audit.graph.analysis` | `graph_engine.analysis` | Preserve public analysis type exports and versioned result contracts. |
| `audit_engine.semantic_audit.graph` / `.service` | `graph_engine` / `graph_engine.service` | Preserve the service facade while removing the Audit-specific memory default before extraction. |
| `audit_engine.semantic_audit.graph.queries` | `graph_engine.queries` | Move query/result/validation contracts as one dependency-closed unit. |

The old consumer modules listed in §24.2 must remain in Audit Engine during the first Graph Engine extraction. Only their imports of neutral model/query/analysis/service contracts should change. AE-10/AE-11 scientific and FEM semantics are not Graph Engine responsibilities; whether those consumers later belong under the future Supervisor is outside this S1 migration decision.

The previously recorded dynamic factory path, lazy traversal imports, SNAP worker selection, and monkeypatched fully qualified module strings remain separate compatibility obligations (§§16–17 and §23). They are not replaced by this additional consumer list.

### 24.5 Remaining limits and S1 status

- The twelve source modules above are individually confirmed at the exact tip. This is not a full scan of all 1,294 Python files.
- The architecture-wiring artifact's 62-file/92-occurrence count remains a lead only because its source revision is unspecified.
- The full documentation/configuration census and all-source literal/dynamic reference scan remain open. The 580 Markdown files are not all closed by the 98-file graph-focused subset or the separate 275-file targeted scan.
- No consumer is declared unused; no source, test, workflow, package metadata, dependency or folder is changed by this record.

**S1.3 remains SUBSTANTIAL PARTIAL.** The compatibility matrix now includes twelve additional current-source consumer modules and their identified test obligations. Full source-wide reconciliation and the remaining documentation/configuration sweep are still required.

**S1.6 remains CANDIDATE ONLY.** The target layout is not approved for file movement.


## 25. S1.3 continuation — graph-runtime loader and integration boundary inspection (2026-12-01)

### 25.1 Revision and scope

- Branch tip at the time of this record: `54974198fe78ad84545c4df8fb11d82a4e3c6898`.
- Exact source inspection base for implementation files: `2876701898c220c89c50ce58ff11cebbcf1c1cf7`. The commits from that source base to the recorded branch tip changed only the two existing AE-46 Markdown records; the recursive tree SHA is `d4b9a2092dbd15506f8d948f7329ee4be463f6d8`.
- The recursive tree is complete (`truncated=false)): 2,363 blob paths, 1,294 Python files and 580 Markdown files.
- This pass opened 36 graph-runtime implementation modules across the canonical model, query/analysis, service, backend factory/pipeline, native adapters, traversal loaders, provenance, SNAP, and domain/RDF integration. It is a targeted inspection, not an exhaustive scan of all 1,294 Python files.

### 25.2 Confirmed dynamic and lazy loading edges

| Location | Observed behavior | Migration obligation |
|---|---|---|
| `graph/analysis/engine.py` | Lazily imports NetworkX and native-adapter traversal engines from the old Audit Engine package namespace | Preserve lazy loading and avoid importing optional libraries merely by importing Graph Engine's core/query package. |
| `graph/backend/backend_factory.py` | Builds `audit_engine.semantic_audit.graph.backend.` + selected module name and calls `importlib.import_module`; SNAP selects `snap_worker_adapter` when `AE32C_SNAP_WORKER_IMAGE` is configured | Move factory and adapter modules as one dependency-closed unit; replace the constructed path and preserve the environment-driven SNAP worker branch. |
| `graph/backend/optional_backend_support.py` | Uses `importlib.util.find_spec` for availability checks, then `importlib.import_module` for actual loading; SciPy additionally imports `scipy.sparse`; SNAP checks for `TNEANet` | Preserve the distinction between discoverability and successful import/contract validation. Do not equate an installed distribution with a usable backend. |
| `graph/backend/adapter_traversal.py` | Uses `importlib.metadata.version` for distribution metadata and `__import__` to validate native module imports; builds backend execution through the factory/pipeline | Include these dynamic native-library loads in structural tests and migration scans; preserve backend-specific import and version reporting. |
| `graph/backend/networkx_traversal.py` | Builds NetworkX traversal through the shared backend factory/pipeline and retains a canonical snapshot for identity/evidence checks | Preserve snapshot ownership, edge occurrence identity, and provenance behavior while moving the package paths. |
| `graph/backend/snap_worker_adapter.py` | Runs SNAP through a separate worker/container protocol; the project interpreter does not import the SNAP native module; protocol and image selection are environment/configuration dependent | Treat the worker protocol, Docker lifecycle, environment variables, and SNAP-specific tests as compatibility surfaces, not as ordinary in-process adapter imports. |

The loader path is layered: module discovery, actual native import, adapter construction, operation execution, and provenance reporting are distinct states. A migration or structural test must not collapse them into a single “backend available” assertion.

### 25.3 Graph service and memory coupling reconfirmed

- `graph/analysis/engine.py` imports `AuditWorkingMemory` and creates it when no memory argument is supplied.
- `graph/service.py` also imports and defaults to `AuditWorkingMemory`.
- The memory implementation is an in-process analysis-result registry with graph-fingerprint staleness/collision behavior; this pass did not establish persistence in that implementation.
- The default constructor path therefore still imports an Audit-named type from the shared analysis package. Its apparently generic behavior does not erase the package-boundary dependency.

Disposition: S1.4 remains a prerequisite. Define the smallest neutral memory/workspace contract and ownership before extraction; preserve a compatibility path for current Audit Engine callers. Do not introduce a broader memory framework.

### 25.4 Mixed domain integrations and model boundary

- `core/semantic_graph.py` remains a generic attributed graph model. Its RDF references are comments describing possible representation mappings; they do not themselves establish an RDFLib runtime dependency.
- `graph/domain_integration.py` is not generic core: it imports `core.knowledge_graph`, graph identity and `SemanticGraphAnalysisService`, and constructs scientific-knowledge and generated-text-audit views with domain validation and source-bound constraints.
- `graph/rdf_interoperability.py` imports RDFLib and implements a read-only, source-bound interoperability/round-trip audit. Its module path is part of the existing RDF integration surface.
- OWL/RDF, scientific projection, persistent domain state, and document reasoning remain consumer/domain integrations pending a separately evidenced split of any genuinely generic serialization mechanics.

Disposition: preserve these old module paths during the first shared-core extraction. Do not transfer `domain_integration.py`, RDF/OWL command surfaces, or scientific/domain policy into Graph Engine merely because they currently reside under `graph/`. Their callers, instruction references, tests, and CLI entry points must be reconciled before any later relocation.

### 25.5 Compatibility matrix additions

| Existing surface | Classification | Required treatment |
|---|---|---|
| `BackendFactory` constructed module path | Dynamic runtime import | Update exact string and preserve factory/adapter co-migration. |
| `find_spec` + `import_module` backend checks | Dynamic runtime/native dependency | Preserve two-stage availability semantics and contract checks. |
| `__import__` in adapter traversal | Dynamic runtime/native dependency | Include in source-wide dynamic-import scan and import-boundary tests. |
| SNAP image/environment worker switch and worker protocol | Runtime/configuration compatibility | Preserve environment names, protocol schema, isolated worker lifecycle and monkeypatch targets. |
| `AuditWorkingMemory` default in engine/service | Internal API/package coupling | Resolve before Graph Engine package extraction; retain an explicit compatibility route for Audit callers. |
| `domain_integration.py`, RDF/OWL and scientific modules | Domain integration and existing import/CLI surface | Keep in place during initial extraction; migrate only neutral imports, not ownership. |

### 25.6 Remaining work and status

This inspection does not close the all-source census. The following remain open:
- scan all 1,294 Python files for literal imports, string-built module paths, `__import__`, `importlib`, `runpy`, monkeypatch strings, package entry points and serialization identifiers;
- reconcile all 580 Markdown files and remaining non-Markdown configuration/documentation surfaces, not only the 98-file graph-focused subset and 275-file targeted set already recorded;
- classify each reference as runtime, validation, compatibility, active instruction, historical evidence or unresolved;
- finish the consumer-to-module matrix and verify each proposed old-to-new path against every consumer class.

**S1.3 remains SUBSTANTIAL PARTIAL. S1.4 remains DECISION PENDING IMPLEMENTATION. S1.6 remains CANDIDATE ONLY.** No source, tests, workflows, package metadata, dependencies or directories were changed; no migration is authorized.


### 25.7 Test and packaging compatibility evidence

The following exact-branch test/configuration files were opened after the implementation inspection:

| Surface | Evidence observed | Migration consequence |
|---|---|---|
| `tests/semantic_graph/test_gb01_optional_native_backends.py` | Imports the old model/factory/selector/registry/context/pipeline/support paths; installs fake native modules in `sys.modules`; checks optional registration does not eagerly import libraries; tests missing/wrong SNAP behavior and backend policy | Update imports and retain tests for lazy registration, import failure, wrong-package rejection, and native factory execution. |
| `tests/semantic_graph/test_snap_worker_adapter.py` | Uses string-based monkeypatch targets such as `audit_engine.semantic_audit.graph.backend.snap_worker_adapter.subprocess.Popen`; sets worker image and timeout environment variables; checks protocol and bounded lifecycle | Preserve temporary compatibility paths or update all monkeypatch strings atomically; keep worker protocol/lifecycle tests in the appropriate consumer validation suite. |
| `tests/semantic_graph/test_e82_networkx_traversal_backend.py` | Compares NetworkX results with reference traversal; asserts MultiDiGraph edge multiplicity, canonical graph immutability and fail-closed behavior after source mutation | Preserve parity, parallel-edge occurrence identity, snapshot ownership and mutation-detection contracts. |
| `tests/semantic_graph/test_e83_multi_backend_traversal.py` | Exercises SciPy and optional native adapters through live query paths, with fake igraph/graph-tool/SNAP modules | Keep these as backend behavior/conformance tests; do not reduce validation to importability or adapter construction. |
| `tests/semantic_graph/test_e85_native_backend_conformance.py` | Dedicated native backend conformance test surface | Keep workflow/test path compatibility during migration. |
| `tests/semantic_graph/test_g3_architecture_boundaries.py` | Existing import-boundary test covers third-party imports and selected audit terms in analysis; it does not yet assert the stronger package rule that shared Graph Engine imports no `audit_engine.*` | Extend structural assertions only in a later approved implementation trial; no test was changed in S1. |
| `pyproject.toml` | Setuptools package discovery includes `audit_engine*` but not `graph_engine*`; optional extras define `graph-core` (NetworkX, SciPy, igraph) and `graph-igraph` | Package discovery must be updated atomically with a future package move; optional dependency policy requires a separate explicit decision. |
| `requirements.txt` | Base requirements currently include RDFLib, NetworkX, SciPy and igraph | Treat base-install behavior as a migration constraint; do not alter dependency groups during S1. |

The fake-module tests are intentional structural/behavioral fixtures: they prove that optional backend registration remains lazy and that selected adapter paths are actually exercised under controlled test doubles. They are not proof that every native library is installed or operational in every deployment environment. Existing backend selection remains operation/capability-oriented; this record does not rank libraries by universal performance.


## 26. S1.3 continuation — additional AE-32C and adjacent consumers (2026-12-01)

### 26.1 Inspection anchor and limits

- Branch/source inspection anchor: `aeff03de29cdef61860416d8d97dee4d4839eacc`.
- Recursive tree SHA: same as the commit; complete (`truncated=false)); 2,363 blobs, 1,294 Python files and 580 Markdown files.
- This pass opened 21 additional Python implementation files across AE-32C, AE-25/26/27/28/29, and selected graph-focused tests/configuration in the preceding section. It is a targeted consumer pass; it is not a claim that every Python file has been scanned.
- The previous section's 36 graph-runtime modules and the current consumer pass are separate inspection sets. Do not add their file counts as a unique repository-wide count without deduplicating paths.

### 26.2 Additional direct consumers of shared graph APIs

| Consumer module | Direct graph dependency | Classification / treatment |
|---|---|---|
| `audit_engine/semantic_audit/ae32c/graph_rule_engine.py` | Imports `graph_fingerprint` from `audit_engine.semantic_audit.graph.analysis.identity` | Audit-specific deterministic graph-rule evaluator. Keep in Audit Engine; update/compatibly route the identity import when the shared identity module moves. |
| `audit_engine/semantic_audit/ae32c/investigator.py` | Lazy import of `graph_fingerprint` from the old analysis identity path | Audit investigation consumer. Lazy import behavior and import-time side effects are compatibility obligations. |
| `audit_engine/semantic_audit/ae32c/typed_observation_projection.py` | Imports canonical `SemanticGraph`, `SemanticNode`, and `SemanticEdge` | Audit evidence-to-graph projection. Keep the projection policy in Audit Engine; depend on the future neutral graph model through a stable API. |
| `audit_engine/semantic_audit/ae32c/typed_observation_projection_verifier.py` | Imports canonical graph model types | Audit-specific verifier; keep in Audit Engine and preserve canonical model semantics. |
| `audit_engine/semantic_audit/ae25/reasoner.py` | Imports `graph_fingerprint` from the old analysis identity path | Audit-specific reasoning consumer; keep reasoning policy in Audit Engine and preserve fingerprint compatibility. |

These findings add five directly verified consumer modules to the previously recorded twelve. They demonstrate that the dependency surface extends beyond the earlier AE-01 through AE-24 consumers into AE-25 and AE-32C. This is still not an exhaustive count of all consumers.

### 26.3 Related files that describe or consume graph evidence without importing the shared graph API

The following must not be misclassified as direct Graph Engine imports solely because their names or payloads mention a graph:

- `ae32c/runtime_architecture.py` checks optional module discoverability using `importlib.util.find_spec` and emits a `graph_engine` architecture descriptor containing names such as `SemanticGraph` and `SemanticGraphAnalysisService`. This is a runtime capability/architecture descriptor, not a direct import of those APIs.
- `ae32c/graph_utilization.py` reads a `graph_engine` section from runtime-architecture data and interprets graph evidence metadata. It is an Audit Engine evidence consumer, not Graph Engine implementation.
- `ae32c/machine_verification.py` validates graph fingerprint and source-manifest provenance fields in evidence records; the inspected module does not import the canonical graph API.
- `ae32c/graph_pilot.py` obtains repository evidence through its evidence-tool interface and processes graph provenance fields; the inspected module does not directly import the shared graph service/model.
- `ae32c/graph_snapshot_v2.py`, `graph_snapshot_v2_verifier.py`, and `graph_canonicalization.py` concern the AE-32C repository snapshot/projection representation. Their graph terminology alone does not establish that they belong in the neutral Graph Engine package.

Disposition: keep these in the Audit Engine domain unless a later responsibility-level review proves a genuinely reusable, domain-neutral primitive. In particular, do not conflate the Audit Engine's repository snapshot graph with the Graph Engine's generic attributed graph model.

### 26.4 Consumer matrix update

The current verified consumer list now includes the twelve modules recorded in §24 plus the five direct consumers in §26.2. The compatibility matrix therefore must cover at least:
- canonical model imports (`SemanticGraph`, `SemanticNode`, `SemanticEdge`);
- identity/fingerprint imports (`graph_fingerprint`);
- graph analysis/service/query imports already recorded in §24;
- lazy imports from Audit Engine consumers;
- audit-specific projections, verifiers and graph-rule evaluators that must remain in Audit Engine;
- graph runtime/architecture payload schemas that refer to Graph Engine by string rather than importing it.

This minimum set is evidence-backed, not complete. Static imports, lazy imports, dynamically assembled strings, monkeypatch targets, test discovery paths, command entry points and serialization identifiers still need repository-wide reconciliation.

### 26.5 Status

**S1.3 remains SUBSTANTIAL PARTIAL.** This pass strengthens the direct-consumer map but does not close the all-source census or full documentation/configuration sweep. S1.4 remains a prerequisite because `AuditWorkingMemory` is still an Audit-owned default in the graph engine/service path. S1.6 remains candidate only. No runtime source, tests, workflows, package metadata, dependencies or directories were changed; no migration is authorized.


### 26.6 Test-level confirmation of the Audit Engine boundary

Additional test files were opened to distinguish source imports from behavioral/contract consumers:

| Test surface | What the test asserts | Boundary implication |
|---|---|---|
| `tests/semantic_audit/test_ae32c_runtime_architecture.py` | Runtime architecture report distinguishes available libraries from the active backend and asserts the canonical model, active algorithm, active adapter, query-path wiring, execution counts and parity counts | The architecture descriptor is an Audit Engine reporting contract. Preserve its schema/field meanings and active-vs-available distinction when changing package ownership. |
| `tests/semantic_audit/test_ae32c_investigator.py` | Investigation report retains graph runtime architecture and checks the active NetworkX query path; provenance mismatch stops investigation | Preserve report compatibility and provenance consistency gates in Audit Engine. |
| `tests/semantic_graph/test_m7542_projection_input.py` | Builds the AE-32C projection input and invokes typed-observation projection from source/coverage/execution evidence | This is an Audit Engine projection workflow, not a reason to move its policy into Graph Engine. |
| `tests/semantic_graph/test_m7542_projection_verifier.py` | Independently verifies typed-observation projection, determinism, base-graph preservation and rejection of provenance tampering | Keep projection verification and evidence-admission rules in Audit Engine; Graph Engine should supply neutral graph primitives only. |
| `tests/semantic_graph/test_ae32c_graph_rule_engine.py` | Exercises AE-32C graph-rule evaluation over a prepared repository projection | Graph-rule registry, repository-specific rule semantics and evaluation remain Audit Engine responsibilities. |
| `tests/semantic_audit/test_ae25_semantic_reasoning.py` | Tests AE-25 reasoning/admission/report semantics; no direct Graph Engine import was found in the inspected portion | Do not infer direct graph dependency from the AE-25 test name or domain alone; the production reasoner’s fingerprint import is the verified dependency. |

These tests add validation obligations, but the inspected tests do not all import Graph Engine directly. Their value is to preserve the downstream Audit Engine behavior and serialized report contracts while the neutral model/identity API is extracted. No tests were modified or executed.


## 27. S1.3 completion — migration-critical consumer map (2026-12-01)

### 27.1 Exact branch anchor and source freshness

- Branch: `stage1/section-uuids`.
- Exact branch HEAD at this review: `8bdd6ef98730b2859586192cd46023103f879c52`.
- The recursive Git tree is complete (`truncated=false)): 2,363 blobs, 1,294 Python files and 580 Markdown files.
- Comparing the previously recorded documentation checkpoint `2876701898c220c89c50ce58ff11cebbcf1c1cf7` with this HEAD shows twelve commits, but the changed-file set contains only this ownership map and the structural organization roadmap. No runtime source, tests, scripts, workflows, package metadata, dependency declarations or directory paths changed in that interval.
- The current source conclusions therefore remain tied to the previously recorded source inspection anchors; this HEAD refresh does not imply that every source file was reopened.

### 27.2 S1.3 exit-evidence reconciliation

S1.3 asks for the Audit Engine consumer trace and a consumer-to-module matrix with exact paths. The evidence accumulated in §§20–26 now covers the migration-critical consumer classes as follows:

| Consumer class | Evidence recorded | Classification and migration obligation |
|---|---|---|
| Graph runtime and canonical model | Complete graph-runtime path inventory; canonical model path; module ownership/import map; generic versus domain-owned responsibilities | Shared candidates are explicitly identified; mixed and Audit-specific modules remain in place. |
| Direct Audit Engine callers | Exact direct consumers across AE-01–AE-32C, including service/query/model, fingerprint, lazy-import, projection and evolution dependencies | Keep callers in Audit Engine; update imports or temporary compatibility routes only as part of a coordinated migration. |
| Backend dynamic loading | Factory-built module path, lazy/native discovery and import behavior, traversal `__import__`, SNAP worker environment switch/protocol | Factory, adapters, traversal vocabulary and worker compatibility must migrate as a dependency-closed unit. |
| Tests | All 123 `tests/semantic_graph/` Python files were included in the recorded bounded test census, plus focused tests under `tests/semantic_audit/` and additional backend/projection/provenance cases | Preserve behavior and public import contracts; tests remain with their current consumer responsibilities. No test is declared redundant. |
| Tools and scripts | All 87 `tools/` Python files and all 163 `scripts/` Python files were included in the recorded bounded command/tool census | Keep validation, campaign and operator tools outside Graph Engine runtime; update their imports and path assumptions during migration. |
| Workflows | All 54 workflow YAML files under `.github/workflows/` inspected | E85/M7.4 direct runtime path filters and test-selection paths are migration obligations; mixed workflow/test directories must not be moved wholesale. |
| Documentation and architecture records | 275-file targeted documentation/configuration set and 98 unique graph-focused Markdown subset inspected and reconciled | Active architecture/API references are distinguished from historical evidence; old-path references require coordinated updates. |
| Packaging and dependency surfaces | `pyproject.toml`, optional graph extras and `requirements.txt` inspected | Package discovery and dependency grouping require a separate migration decision; no package/dependency change is part of S1. |

The exact module-level consumers, path strings, test obligations, workflow references and responsibility dispositions are recorded in §§20–26. In particular, the current evidence establishes that the Audit Engine consumes the shared model/analysis/backend capabilities, while repository projection, investigation, remediation policy, scientific/RDF/OWL state and document reasoning remain Audit/domain responsibilities.

### 27.3 Explicit limits — no false absence claims

This is a **migration-critical consumer map**, not a claim that every repository file has undergone a full lexical scan. The following limits remain explicit:

- The 482 Markdown files outside the 98-file graph-focused subset were not exhaustively opened in this continuation.
- The full 1,294-file Python corpus was not individually opened in this continuation. The 123-file `tests/semantic_graph/`, 87-file `tools/` and 163-file `scripts/` scans are bounded inventories; focused source/test inspections supplement them.
- Non-Markdown documentation/configuration outside the targeted set may contain incidental path strings.
- No module is classified as unused solely because a caller was not found in the inspected corpus.

These limits do not invalidate the responsibility map or the identified direct-consumer matrix, but they do impose a mandatory migration preflight: before the first source move, run a branch-pinned repository-wide search for old package paths, public symbols, dynamic module strings, `__import__`/importlib loaders, monkeypatch targets, command entry points, serialized identifiers and workflow path filters. Reconcile every hit against this map and update the compatibility ledger. If any hit is unresolved, do not move the affected module.

### 27.4 S1.3 disposition

**S1.3: CLOSED FOR MIGRATION PLANNING, WITH THE ABOVE EVIDENCE BOUNDS.** The required consumer-to-module matrix and compatibility obligations are recorded with exact paths. The residual whole-repository lexical search is retained as a mandatory migration-preflight control, not represented as completed work. This closure does not assert that every incidental documentation string has been discovered, and it does not authorize source movement.

S1.4 now has a neutral memory implementation and focused structural/behavioral tests, but remains open until the complete graph-analysis runtime can initialize and execute without Audit Engine imports after package-boundary extraction. S1.5 and S1.6 remain subject to their own exit evidence. This statement describes the current status; the preceding S1.3 closure remains a historical record of its documentation-only scope.


### 12.1 S1.4 implementation checkpoint — 2026-12-01

**Branch:** `stage1/section-uuids`

**Implementation commits:**
- `44e232ecc3d4c68eed8a722e729743da056a56b0` — introduce `GraphAnalysisMemory`; retain `AuditWorkingMemory` as a compatibility alias.
- `854be3cb3fa69a3c7189628ce04573fe86fb9a11` — use the neutral type as the direct `GraphAnalysisEngine` default and annotation.
- `a357652e5f989ba42acfe1ace1064878894e7ee9` — use the neutral type as the `SemanticGraphAnalysisService` default and annotation.
- `a66f0b089e89debe641ca702f79774efcd62b571` — export `GraphAnalysisMemory` from the analysis package.
- `6f8180c675379d6c7fdcec1ef86c4926f639c89b` — extend service tests for neutral defaults, direct engine defaults and alias identity.
- `c134147f0ee10255385c3c12905018ad9ccbcf18` — add structural checks for the neutral memory module and orchestration references.
- `d0d7b8478432e2d2146c6cb10061cf20ab5259d2` — cover idempotent recording, identity-collision rejection and explicit stale-result retrieval.

**Behavior preserved:** in-memory result storage keyed by `analysis_id`; idempotent recording of identical content; collision rejection for different content under the same ID; optional stale-result suppression by graph fingerprint; sorted stale-ID reporting; no persistence or audit policy.

**Compatibility:** `AuditWorkingMemory` remains an identity alias to `GraphAnalysisMemory`, not a subclass or second implementation. The existing public import path therefore resolves to the same implementation. The analysis engine and service no longer import or instantiate the Audit-named alias.

**Tests added/updated, not yet executed in this session:**
- Existing service behavior tests now instantiate `GraphAnalysisMemory`.
- Tests assert the service and direct engine defaults are exactly `GraphAnalysisMemory`, and exercise idempotent recording, conflicting-ID rejection and the explicit `allow_stale` override.
- Test asserts `AuditWorkingMemory is GraphAnalysisMemory`.
- Structural test asserts the memory implementation has no absolute `audit_engine` import and that engine/service orchestration no longer references `AuditWorkingMemory`.

**Remaining gate:** these tests establish neutral memory ownership and remove the Audit-specific memory dependency, but they do not prove that the complete graph-analysis runtime can initialize and execute in an environment where `audit_engine` is unavailable. The engine still imports the canonical graph model and query contracts through the current `audit_engine.*` package paths. That independent-execution proof is deferred to the dependency-closed package extraction and must be completed before S1.4 can be marked closed. No files or directories were moved, and no package metadata or dependencies were changed.


## 28. S1.5 — mixed integration ownership decisions (2026-12-01)

### 28.1 Inspection anchor and method

- Branch: `stage1/section-uuids`.
- Source inspection anchor: `5aa09466b3ccefe33159a846fbbf1ecca7f06595` (the S1.4 implementation checkpoint).
- The recursive tree at this anchor is complete (`truncated=false`), with 2,582 paths.
- Inspected implementation files include the GE-01–GE-04, G4/G5, RI-01–RI-04 and G7.1–G7.3 modules listed below, plus the canonical graph model, graph serializers and the Audit Engine's software-oriented `ImpactAnalyzer`.
- Inspected behavioral suites include `test_ge01_domain_integration.py`, `test_ge02_persistent_domain_state.py`, `test_ge03_native_impact_analysis.py`, `test_ge04_section_impact_integration.py`, `test_g4_rdf_export.py`, `test_g4_rdf_interoperability.py`, `test_g5_owl_ontology.py`, `test_g5_owl_constraints.py`, `test_ri01_rdflib_query_layer.py`, `test_ri02_rdflib_scientific_index.py`, `test_ri03_rdflib_provenance_audit.py`, `test_ri04_production_integration.py`, `test_g71_structural_reasoning.py`, `test_g72_reasoning_change_review.py`, `test_g73_reasoning_document_review.py`, and `test_e84_graph_impact_analysis.py`.
- Architecture records inspected include the GE-01/GE-04, G4, G5, G7 and RI-01/RI-02 specifications. The recursive tree also confirms the named GE/G4/G5/G7/RI tests and the domain-validation workflow paths. This is a focused module-family review, not a complete re-scan of every repository consumer.

### 28.2 Per-module ownership and disposition

| Module or family | Observed responsibility and concrete dependency | Consumer evidence inspected | S1.5 decision |
|---|---|---|---|
| `graph/domain_integration.py` (GE-01) | Converts the UUID-keyed `core.knowledge_graph` scientific model and a separately verified G3.5 assurance handoff into read-only `SemanticGraph` projections. It imports the scientific reference validator and the G3.5 assurance verifier; it reuses the graph model and analysis service rather than implementing graph computation. | `test_ge01_domain_integration.py`; GE-01 architecture record; downstream GE-02/GE-03/G4/G7 tests import its projection API. | **Domain integration adapter; retain outside shared Graph Engine.** It is a useful consumer-side example of projecting a domain into the neutral graph model, not part of that model. Do not move wholesale to Graph Engine. A future Supervisor may own a scientific projection adapter, but that package does not yet exist and no move is authorized now. |
| `graph/persistent_domain_state.py` (GE-02) | Implements a durable, versioned, content-addressed scientific graph store, verified commit/transition history, compare-and-swap head handling, filesystem safety and reuse of `SemanticGraphEvolutionService`. Its schemas and source validation are coupled to GE-01 scientific views. | `test_ge02_persistent_domain_state.py`; GE-02 is directly consumed by GE-03, GE-04, G4/G5, G7 and RI suites. | **Scientific/domain state integration; retain outside Graph Engine.** No evidence establishes a reusable, domain-neutral persistence API. Do not extract a generic store merely because it uses hashes, locks or graph snapshots. |
| `graph/native_impact_analysis.py` (GE-03) | Computes read-only scientific graph change-impact candidates from verified GE-02 history and GE-01 views. | `test_ge03_native_impact_analysis.py`; GE-03 architecture/contract references; consumed by GE-04 and later review layers. | **Scientific-domain impact integration; retain outside Graph Engine.** Its relation semantics and trust model are not a generic graph algorithm contract. |
| `graph/section_impact_integration.py` (GE-04) | Maps explicit graph-node bindings to stable section UUIDs in `core.document_model`, then creates source-bound, human-review-only document impact plans. | `test_ge04_section_impact_integration.py`; GE-04 architecture record; G7.3 and RI-04 consumers. | **Document-domain integration; retain outside Graph Engine.** Explicit editorial bindings, document schema and review semantics belong to a scientific/document Supervisor or other domain consumer, not graph infrastructure. |
| `graph/rdf_export.py` and `graph/rdf_interoperability.py` (G4/G4.6) | Publish the project's versioned RDF vocabulary, manifests and deterministic N-Triples/Turtle; independently parse and reconstruct RDF reification to preserve attributed parallel-edge occurrences against a verified GE source. | `test_g4_rdf_export.py`, `test_g4_rdf_interoperability.py`; G4/G4.6 architecture records; used by G5 and RI. | **Domain-bound RDF publication and verification; retain outside Graph Engine.** RDF is a representation/interoperability option, not the canonical graph model or a new graph backend. A small generic RDF occurrence-serialization primitive could be considered later only if a second independent consumer and a stable neutral contract are demonstrated. |
| `graph/owl_ontology.py` and `graph/owl_constraints.py` (G5.1/G5.2) | Define the project's fixed OWL/RDFS vocabulary and a closed structural conformance profile over the verified G4/GE source. The code explicitly distinguishes structural checks from OWL entailment, general OWL reasoning and scientific truth. | `test_g5_owl_ontology.py`, `test_g5_owl_constraints.py`; G5.1/G5.2 architecture records. | **Project/domain ontology integration; retain outside Graph Engine.** These are not a general OWL reasoner or a generic constraint engine. Do not move RDFLib imports or project vocabulary into the shared graph core. |
| `graph/rdflib_query_layer.py` (RI-01) | Builds detached named RDF datasets from verified G4 output and exposes a fixed, bounded SPARQL SELECT catalog over approved fields and graph occurrences. It rejects arbitrary query input and remote loading. | `test_ri01_rdflib_query_layer.py`; RI-01 architecture record; consumed by RI-02/03/04. | **Scientific RDF query integration; retain outside Graph Engine.** Its query catalog and approved scalar vocabulary are domain-specific. No generic SPARQL service is established. |
| `graph/rdflib_scientific_index.py` (RI-02) | Adds a selected scientific scalar vocabulary and occurrence-aware index joined back to verified G4 statement resources. | `test_ri02_rdflib_scientific_index.py`; RI-02 architecture record; consumed by RI-03/04. | **Scientific indexing integration; retain outside Graph Engine.** The field whitelist, predicates and joins are not generic graph indexing contracts. |
| `graph/rdflib_provenance_audit.py` (RI-03) | Checks cross-context provenance consistency and performs bounded timing observations over RI-01/RI-02 outputs. | `test_ri03_rdflib_provenance_audit.py`; RI-03 architecture record; consumed by RI-04 and the interoperability campaign. | **Domain-specific verification/measurement tooling; retain outside Graph Engine.** Timing results are environmental measurements, not reusable graph semantics. |
| `graph/rdflib_production_integration.py` (RI-04) | Assembles a bounded scientific evidence dossier by joining RI-01/02/03 with GE-04 and G7.3 reports. | `test_ri04_production_integration.py`; RI-04 architecture record. | **Cross-domain application integration; retain outside Graph Engine.** It orchestrates consumer-owned evidence and review contracts. |
| `graph/rdflib_interoperability_campaign.py` | Generates bounded synthetic scientific cases and measures independent RDF parser parity/performance (RDFLib producer, optional Oxigraph parser). | `test_ri04_production_integration.py`; RI-04 campaign specification. | **Validation/campaign tooling, not runtime.** Keep outside the shared runtime package; do not use its measurements to rank graph backends. |
| `graph/structural_reasoning.py` (G7.1) | Implements two explicit finite rules over `ScientificConcept` and `ScientificProposition`: transitive concept hierarchy and proposition-to-ancestor association, with source-edge witnesses and strict domain/type/resource checks. | `test_g71_structural_reasoning.py`; G7.1 architecture record; consumed by G7.2. | **Scientific-domain reasoning; retain outside Graph Engine.** The rule vocabulary, eligible node types and interpretation are domain-owned, not generic traversal. |
| `graph/reasoning_change_review.py` (G7.2) | Reconciles G7.1 structural inferences across verified GE-02 graph transitions, distinguishing additions, retractions and rewitnessing. | `test_g72_reasoning_change_review.py`; G7.2 architecture record; consumed by G7.3. | **Scientific reasoning lifecycle integration; retain outside Graph Engine.** It depends on scientific rule semantics and persisted-domain history. |
| `graph/reasoning_document_review.py` (G7.3) | Binds exact inferred-fact identities and before/after witnesses to editor-authored stable document-section UUIDs; creates review tasks, never automatic approval or document mutation. | `test_g73_reasoning_document_review.py`; G7.3 architecture record; consumed by RI-04. | **Scientific/document review integration; retain outside Graph Engine.** Explicit editorial mapping and acceptance policy belong to the domain consumer. |
| `graph/analysis/impact.py` (G3) | Implements reverse impact with software-oriented default relation vocabularies (`IMPORTS`, `DEPENDS_ON`, `CALLS`, `INVOKES`, `TESTS`) and ownership relations. | `test_e84_graph_impact_analysis.py`; existing Audit Engine AE-32 callers and report contracts. | **Audit Engine analysis policy; retain in Audit Engine.** Do not confuse this software-repository impact analyzer with GE-03 scientific graph impact. Generic traversal primitives may be shared; the unchanged impact policy is not. |
| `graph/builder.py` | Builds `SoftwareModule`, `SoftwareDependency`, symbol and repository relationship nodes from audit observations. | Existing Audit Engine builder/import consumer map in §§20–26; repository graph tests and AE-32 consumers. | **Audit Engine repository projection; retain in Audit Engine.** It is not a general-purpose graph builder. |
| `graph/serializer.py` | Writes `SemanticGraph.to_dict()` as unversioned JSON to a path. | The focused source/test inspection did not establish a direct production caller or a dedicated test; `SemanticGraph.to_dict()` and `AnalysisArtifactSerializer` are separate serialization surfaces. | **Unresolved duplicate/compatibility candidate.** Do not move, merge or delete in S1.5. Resolve its callers, persisted-file consumers and schema obligations during P1/P4 digestion. |
| `graph_engine/impact_schema.json` and `graph_engine/impact_profiles/GE-03.yaml` | GE-03 scientific impact profile/schema, not a graph runtime API or a neutral graph model contract. | GE-03 profile/test references in the existing inventory. | **Domain-level configuration; not Graph Engine core.** Keep its ownership with the GE scientific integration until a consumer-level target is established. |

### 28.3 Cross-cutting findings

1. **The integration families are dependency-closed domain stacks.** GE-01 supplies scientific and verified-assurance projections; GE-02 persists and verifies those views; GE-03 computes scientific change candidates; GE-04 binds those candidates to document sections. G4/G5/RI operate on the verified domain graph and its publication vocabulary. G7 applies explicit scientific rules and then reconciles/document-binds their inferences. These stacks should not be fragmented by moving individual files into Graph Engine merely because they import `SemanticGraph`.
2. **RDFLib is an optional representation/query technology in these domain workflows, not the canonical graph runtime.** RDF export, fixed SPARQL, OWL vocabulary, scientific indexing and provenance checks retain GE/G4 source authority and their own schemas. They do not establish that Graph Engine should depend on RDFLib, OWL, Oxigraph or a general SPARQL endpoint.
3. **No generic RDF/OWL/reasoning subsystem is proven by this inspection.** Some low-level mechanics may later be reusable, but no independently owned, domain-neutral API with multiple consumers has been identified. Record such extraction as a future P1/P4 question, not a current move.
4. **Impact is overloaded terminology across domains.** G3 `ImpactAnalyzer` is software-repository impact policy; GE-03 is scientific graph change-impact; GE-04 is graph-to-document section review. Preserve these distinctions in package names, public APIs and documentation.
5. **The future Supervisor is the likely owner of scientific/document-specific integration, not Graph Engine.** This is an architectural destination, not a present package move. Until that consumer is designed, these modules remain in their current paths with explicit domain ownership and no Graph Engine dependency.
6. **Current consumer evidence is strong but bounded.** The named test suites and architecture records provide direct behavioral/contract evidence. Workflow `07_semantic_domain_verification_validation.yml` runs the semantic graph suite as part of its broader domain regression; `05_semantic_graph_analysis_validation.yml` covers the G3 graph-analysis surface. The repository-wide migration preflight from §27.3 remains mandatory; no absent search hit is treated as proof of non-use.

### 28.4 S1.5 disposition

**S1.5: FIRST-PASS COMPLETE — MIXED MODULE OWNERSHIP DECISIONS RECORDED.** The reviewed GE, RDF/OWL, RDFLib, scientific reasoning, document-review and impact families have explicit keep-out-of-Graph-Engine dispositions and identified consumer evidence. No mixed module is moved or split during S1.

Open items carried forward:
- Revisit any truly generic RDF serialization primitive only after a second consumer and a stable neutral contract are demonstrated.
- Resolve `graph/serializer.py` versus `SemanticGraph.to_dict()` and analysis-artifact serialization through complete P1/P4 caller and persisted-schema digestion.
- Keep the scientific/document integrations available for a future Supervisor design, but do not pre-create or duplicate that Supervisor package during S1.
- Complete the whole-repository migration preflight before the first source move.

S1.5 closure does not claim that every repository file or every incidental reference has been exhaustively searched, and it does not authorize file movement.


## 29. S1.6 — candidate target architecture and compatibility plan (2026-12-01)

### 29.1 Exact source inventory anchor

- Branch: `stage1/section-uuids`.
- Inspected source anchor: `e070c4f8ba5b5e1bad87cb517ba72f9433bb0b51`.
- Recursive tree: 2,582 paths, `truncated=false`.
- The current nested runtime contains 63 Python files under `audit_engine/semantic_audit/graph/`, plus the canonical graph model `audit_engine/semantic_audit/core/semantic_graph.py`.
- The current top-level `graph_engine/` contains only `impact_schema.json` and `impact_profiles/GE-03.yaml`; neither file is accepted as a generic runtime contract.

### 29.2 Candidate responsibility-based Graph Engine tree

This is a target proposal, not a directory creation or move authorization. It deliberately avoids milestone names and keeps the graph-library adapters in a dedicated subpackage.

```text
graph_engine/
    __init__.py
    model/
        __init__.py
        semantic_graph.py
    contracts/
        __init__.py
        traversal.py
    queries/
        __init__.py
        models.py
        results.py
        validation.py
    analysis/
        __init__.py
        context.py
        dependency.py
        engine.py
        evidence.py
        helpers.py
        identity.py
        memory.py
        observations.py
        path.py
        results.py
        serialization.py
        structural.py
        traversal.py
    backend/
        __init__.py
        adapters/
            __init__.py
            interface.py
            graph_tool.py
            igraph.py
            networkx.py
            scipy.py
            snap.py
            snap_worker.py
        traversal/
            __init__.py
            native_adapter.py
            networkx.py
        discovery/
            __init__.py
            capabilities.py
            optional_support.py
        selection/
            __init__.py
            factory.py
            selector.py
        execution/
            __init__.py
            context.py
            pipeline.py
            result.py
        provenance/
            __init__.py
            models.py
            artifact.py
            metadata.py
            serializer.py
    service.py
```

The proposed `contracts/traversal.py` is a narrow home for `TraversalDirection` (and only other proven cross-layer traversal vocabulary). This resolves the current inversion in which `backend/adapter_interface.py` imports `TraversalDirection` from `analysis.models`. It must not become a general-purpose contracts dumping ground.

The tree intentionally does **not** contain:
- Audit-specific `ImpactAnalyzer`, repository graph builder or repository investigation.
- GE scientific projections, GE-02 persistence, GE-03/GE-04 review, RDF/OWL/RDFLib, or G7 scientific reasoning.
- LLM/provider integration, formal solvers, remediation policy or publication.
- Backend benchmark/campaign code as runtime.
- A speculative Supervisor package.
- The unresolved basic graph serializer until its callers and persisted-format obligations are known.

### 29.3 Source-module disposition matrix

| Current source path | Candidate destination/owner | Migration condition |
|---|---|---|
| `audit_engine/semantic_audit/core/semantic_graph.py` | `graph_engine/model/semantic_graph.py` | Move the canonical model once; old path becomes a compatibility re-export until all consumers are migrated. |
| `graph/queries/{__init__,models,results,validation}.py` | `graph_engine/queries/` | Preserve query/result schemas and validation behavior; migrate imports and serialized contracts together. |
| `graph/analysis/{context,dependency,evidence,helpers,identity,memory,models,observations,path,results,serialization,structural,traversal}.py` | `graph_engine/analysis/`, except shared traversal vocabulary may move to `contracts/traversal.py` | Verify each file's imports and public exports; keep `AuditWorkingMemory` as a compatibility alias during the agreed window. |
| `graph/analysis/engine.py`, `graph/service.py` | `graph_engine/analysis/engine.py`, `graph_engine/service.py` | Resolve the Audit-specific impact-dispatch coupling in §29.4 before extraction. |
| `graph/backend/adapter_interface.py` | `graph_engine/backend/adapters/interface.py` | Move the traversal-direction contract out of analysis or otherwise establish a neutral dependency direction. |
| `graph/backend/{graph_tool,igraph,networkx,scipy,snap}_adapter.py`, `snap_worker_adapter.py` | `graph_engine/backend/adapters/` | Preserve each adapter's actual native operations, identity/parallel-edge occurrence semantics, optionality and worker protocol. |
| `graph/backend/adapter_traversal.py`, `networkx_traversal.py` | `graph_engine/backend/traversal/` | Keep native-adjacency execution separate from library adapter representation; preserve reference parity and mutation/projection checks. |
| `graph/backend/{optional_backend_support,capability_registry}.py` | `graph_engine/backend/discovery/` | Separate library discoverability/capabilities from conformance and production-approval evidence. |
| `graph/backend/{backend_factory,backend_selector}.py` | `graph_engine/backend/selection/` | Replace embedded old package dynamic-import roots; preserve selection semantics and explicit user preference behavior. |
| `graph/backend/{execution_context,backend_pipeline,execution_result}.py` | `graph_engine/backend/execution/` | Preserve task context, execution output, loss assessment and error semantics. |
| `graph/backend/{provenance,provenance_serializer,provenance_artifact,artifact_metadata}.py` | `graph_engine/backend/provenance/` | Confirm direct consumers and artifact schema/lifecycle; no serializer or writer is deleted merely for lack of an observed caller. |
| `graph/analysis/impact.py` | Audit Engine repository-graph responsibility; candidate path `audit_engine/repository_graph/impact.py` | Resolve dispatch boundary and decide whether any low-level traversal mechanics can be reused without carrying software-specific relation policy. |
| `graph/builder.py` | Audit Engine repository-graph responsibility; candidate path `audit_engine/repository_graph/builder.py` | Preserve repository extraction/model semantics and callers. |
| `graph/domain_integration.py`, `persistent_domain_state.py`, `native_impact_analysis.py`, `section_impact_integration.py` | Domain integration, future scientific-content Supervisor ownership | No move until that consumer's package and contracts are deliberately designed; keep outside Graph Engine. |
| `graph/rdf_export.py`, `rdf_interoperability.py`, `owl_ontology.py`, `owl_constraints.py`, `rdflib_query_layer.py`, `rdflib_scientific_index.py`, `rdflib_provenance_audit.py`, `rdflib_production_integration.py`, `rdflib_interoperability_campaign.py` | Scientific RDF/OWL interoperability and validation integration | Do not move into Graph Engine; any low-level reusable RDF primitive requires a separately evidenced neutral contract and independent consumer. |
| `graph/structural_reasoning.py`, `reasoning_change_review.py`, `reasoning_document_review.py` | Scientific reasoning/document-review integration, future Supervisor ownership | Preserve G7 rule semantics, source witnesses, state bindings and editorial review contracts. |
| `graph/serializer.py` | Unresolved | No destination until callers, schema versioning and overlap with `SemanticGraph.to_dict()` and analysis artifact serialization are resolved. |
| `graph/backend/backend_benchmark.py`, `backend_benchmark_campaign.py` | Validation/tooling boundary, outside runtime | Current benchmark imports scientific persistent state; split or rehome only after P1 establishes tool/runtime dependencies and purpose. |
| `graph_engine/impact_schema.json`, `graph_engine/impact_profiles/GE-03.yaml` | Scientific/domain impact configuration, not Graph Engine core | Rehome only with the future domain consumer; do not make these the Graph Engine public API. |
| `audit_engine/semantic_audit/core/models.py` | Remains Audit Engine | Contains `ImportReference`, `SymbolUsage`, `SemanticFinding` and `AuditReport`; it is not the graph model and must not be moved with `semantic_graph.py`. |

### 29.4 Blocking boundary seams discovered during target-tree review

These are concrete blockers to a safe source extraction, not reasons to abandon the target architecture:

1. **Audit impact is still wired into the nominally shared analysis engine.** `GraphAnalysisEngine` imports and registers `ImpactAnalyzer` for `QueryType.IMPACT`, while `ImpactAnalyzer` hard-codes software-repository relation and ownership vocabularies and builds audit-oriented candidate metadata. S1.5 assigns that policy to Audit Engine, but the current dispatch path crosses the boundary. The preferred minimal seam is an optional per-call analyzer argument on the Graph Engine engine/service (one analyzer supplied for one query, no global registry or discovery framework). The Audit Engine facade constructs its own `ImpactAnalyzer` using the shared engine's graph/traversal context and supplies it only for `QueryType.IMPACT`. Graph Engine retains generic query validation, snapshot guards, result identity/context enrichment and memory publication; it has no import or default registration of the Audit analyzer. Confirm this contract and its behavior tests during P1/P4 before implementing it. Do not silently leave the import in Graph Engine or build a broad plugin framework.
2. **Traversal vocabulary currently points the wrong way.** `backend/adapter_interface.py` imports `TraversalDirection` from `analysis.models`. A neutral contract location is proposed in §29.2; its exact contents and import compatibility must be established before moving adapters.
3. **Audit-specific backend configuration leaks into shared execution.** `BackendFactory` builds module names under `audit_engine.semantic_audit.graph.backend` and switches SNAP worker behavior using `AE32C_SNAP_WORKER_IMAGE`. `NativeAdapterGraphTraversalEngine` currently labels execution as `ae32b_semantic_traversal`. The migration must replace package-root assumptions and decide how to preserve old environment-variable/configuration compatibility without making Graph Engine depend on AE-32 policy.
4. **Capability and acceptance state are currently mixed.** `BackendCapabilityRegistry` reports availability/capability values alongside `api_compatibility`, conformance, repository conformance and `production_approval`. Graph Engine may report observed capabilities; Audit Engine owns acceptance/approval policy. The neutral registry contract must distinguish those facts before the registry is moved.
5. **Compatibility is wider than import statements.** Dynamic `importlib` paths, SNAP worker selection, monkeypatch targets, test imports, CLI entry points, serialized artifact schemas, workflow path filters and documentation all require a branch-pinned preflight and coordinated migration. Existing old-path imports must not be broken by a directory move.
6. **Package discovery is incomplete.** Current `pyproject.toml` discovers `audit_engine*` but not `graph_engine*`. The top-level package cannot be treated as installable until package discovery and optional dependency groups are updated in the same controlled migration batch. No dependency change is authorized by this S1 plan.

### 29.5 Compatibility and migration rules

| Old API/path family | Canonical target | Compatibility plan |
|---|---|---|
| `audit_engine.semantic_audit.core.semantic_graph` | `graph_engine.model.semantic_graph` | Old module becomes a temporary re-export shim; do not maintain a second model implementation. |
| `audit_engine.semantic_audit.graph.queries.*` | `graph_engine.queries.*` | Keep old package-level and direct-module shims for known consumers until preflight proves each path is migrated. |
| `audit_engine.semantic_audit.graph.analysis.*` | `graph_engine.analysis.*` for neutral contracts; Audit impact is split/retained separately | Preserve `AuditWorkingMemory` alias and public exports during the compatibility period; no duplicate implementation. |
| `audit_engine.semantic_audit.graph.backend.*` | `graph_engine.backend.*` | Update the dynamic factory root and retain import shims for direct adapter imports and test monkeypatch paths until all consumers are accounted for. |
| `audit_engine.semantic_audit.graph.service.SemanticGraphAnalysisService` | `graph_engine.service` | Old facade re-exports the canonical Graph Engine service; domain integration modules remain outside Graph Engine. |

Compatibility shims are temporary migration devices, not permanent dual ownership. A shim may be retired only after the whole-repository preflight, public API registry, tests, scripts, workflows and serialized artifact consumers show no remaining obligation.

### 29.6 Test, workflow, documentation and packaging migration map

- **Graph Engine tests:** move the model, query, neutral analysis, traversal and adapter contract tests from the mixed `tests/semantic_graph/` directory into a responsibility-oriented `tests/graph_engine/` tree. Candidate families include model/query validation, structural/dependency/path analysis, identity/serialization, reference traversal, native adapter conformance, backend selection, SNAP worker protocol and Graph Engine boundary tests.
- **Audit Engine tests:** retain AE-32 repository projection, software-impact, investigation, remediation, evidence and publication tests under Audit Engine test ownership. `test_e84_graph_impact_analysis.py` follows Audit impact policy unless the generic-impact seam is proven.
- **Scientific/domain tests:** GE-01–GE-04, G4/G5, RI-01–RI-04 and G7.1–G7.3 tests remain domain integration tests. They may be relocated only when a future Supervisor/domain package is designed; do not move them into Graph Engine.
- **Mixed test directory:** do not move `tests/semantic_graph/` wholesale. Each test is classified by the behavior and owner it verifies. Preserve shared fixtures only after their dependency surface is understood.
- **Workflows:** workflow `05_semantic_graph_analysis_validation.yml`, workflow `07_semantic_domain_verification_validation.yml`, the manual validation dispatcher and E85/M7.4 path filters/test selectors are migration obligations. Update path filters and test paths in the same batch as the corresponding code/test move; preserve the ability to select `stage1/section-uuids`.
- **Tools/scripts:** validation and campaign tools remain outside runtime. Update old import strings and file paths only after their responsibilities and execution environments are recorded.
- **Documentation:** Graph Engine contracts and backend adapter documentation should ultimately live under `docs/graph-engine/`; Audit-specific architecture remains under `docs/audit-engine/`; scientific/document integration records remain domain-owned until a Supervisor structure exists. Historical milestone records are evidence and are not bulk-renamed.
- **Packaging:** add `graph_engine*` package discovery and define minimal/base versus optional backend dependencies during migration. Do not make NetworkX, SciPy, igraph, graph-tool, SNAP, RDFLib or Oxigraph universally mandatory merely because their adapters or integration tests exist.

### 29.7 S1.6 disposition and remaining exit work

**S1.6: TARGET TREE AND FIRST-PASS COMPATIBILITY PLAN RECORDED; NOT CLOSED.**

The candidate layout is responsibility-based and keeps Graph Engine separate from Audit Engine and future scientific/document integrations. The following finite items remain before S1.6 can close:

1. Confirm and test the preferred per-call analyzer seam in §29.4; keep Audit impact ownership in the Audit facade and avoid a global plugin registry.
2. Decide the exact neutral location and compatibility path for traversal-direction vocabulary.
3. Define the backend capability-versus-acceptance boundary and neutralize AE-32-specific worker/task configuration.
4. Complete the branch-pinned whole-repository old-path/dynamic-import/monkeypatch/serialized-schema/workflow preflight required by §27.3.
5. Resolve `serializer.py` and backend provenance-artifact lifecycle obligations through P1/P4 digestion.
6. Produce a dependency-closed batch order and rollback matrix for the first source extraction; verify package discovery and optional dependency design without applying them yet.

No source files or directories are moved by S1.6. The target tree remains a reviewed candidate until each blocker is resolved. S1.4 remains partially implemented pending independent Graph Engine execution after extraction; S1.5 is first-pass complete with the impact-dispatch caveat above.


### 29.8 Preferred minimal Audit-impact dispatch contract

The source and test review supports the following narrow contract as the best fit for the current design:

- `GraphAnalysisEngine` owns the shared lifecycle: graph snapshot guards, query validation, traversal context, result metadata/identity enrichment, and `GraphAnalysisMemory` publication.
- The shared engine's built-in analyzer map contains only domain-neutral structural, dependency and path analysis. It does not import or instantiate `ImpactAnalyzer`.
- The engine/service may accept an optional analyzer for a single execution. The analyzer implements the already-observed `analyze(GraphQuery) -> GraphAnalysisResult` behavior; no registry, auto-discovery, plugin package or backend-specific extension framework is introduced.
- The Audit Engine's existing public facade remains the compatibility entry point for repository-audit callers. It owns and constructs `ImpactAnalyzer`, passes it only when the query type is `IMPACT`, and delegates the shared execution lifecycle to Graph Engine.
- A direct Graph Engine `IMPACT` request without a supplied analyzer returns the existing unsupported-query failure rather than silently invoking Audit policy.
- Keep `QueryType.IMPACT` and `AnalysisType.IMPACT` only if P1/P4 confirms they are neutral request/result vocabulary. Their current maximum change-set constraints and validation must be checked for domain neutrality; otherwise separate Audit-specific query constraints without changing the serialized contract silently.

**Required behavior tests before accepting this seam:**
1. Graph Engine can be imported and initialized without importing `audit_engine.*`.
2. Graph Engine default structural/dependency/path behavior and result identity, snapshot guards and memory semantics remain unchanged.
3. Graph Engine does not load or instantiate the Audit `ImpactAnalyzer`; unsupported `IMPACT` without an analyzer fails deterministically.
4. The Audit facade supplies the existing analyzer for `IMPACT`, preserving all current E84 outcomes, multi-source budgets, ownership resolution, cycle evidence, selected-backend parity and report metadata.
5. The supplied analyzer uses the same canonical graph snapshot and traversal backend as the shared engine; mutation guards and memory publication still apply.
6. A second non-Audit analyzer can be supplied in a focused contract test without adding any Supervisor implementation or policy.

This is a preferred design recorded for review, not an implemented code change. The implementation belongs in a separately bounded contract/behavior step after the relevant engine, analyzer, query and consumer files have been fully digested.


### 30. S1.7 architectural dependency audit — 2026-12-01

The bounded first-pass dependency audit is recorded in [AE-46-S1.7-Graph-Engine-Architectural-Dependency-Audit.md](AE-46-S1.7-Graph-Engine-Architectural-Dependency-Audit.md).

It confirms the agreed dependency direction and adds two important policy findings beyond the accepted ImpactAnalyzer seam:

1. `queries.validation` embeds IMPACT-specific source-count and duplicate-source constraints; these belong with the Audit-owned analyzer/facade, not the generic Graph Engine validator.
2. `DependencyAnalyzer` defaults to `IMPORTS` and `DEPENDS_ON`, which is a software-repository vocabulary despite the analyzer's observation-only behavior. The shared API must settle a neutral relation-profile contract while Audit preserves its current default where required.

The review also confirms:
- the canonical graph model is suitable for the shared model layer, but its current `audit_engine.*` import path prevents independent package use;
- `TraversalDirection` belongs in a narrow neutral contract module rather than analysis models;
- backend execution can be shared, but AE-32 dynamic import roots, SNAP environment/protocol names and task labels must be neutralized with compatibility bridges;
- capability/discoverability facts must be separated from conformance and production approval;
- graph serialization, analysis-result serialization and backend provenance artifacts are distinct contracts pending caller/schema digestion;
- `pyproject.toml` does not yet discover `graph_engine*`.

**S1.7: BOUNDED FIRST PASS RECORDED; NOT COMPLETE P1 DIGESTION.** Tests were inspected but not executed. No source, tests, package metadata, dependencies, workflows or directories changed. Whole-repository caller/configuration/schema preflight remains open. No source extraction is authorized.


### 31. S1.8 canonical model and analysis contract digestion — 2026-12-01

Detailed bounded digestion: [AE-46-S1.8-Canonical-Model-and-Analysis-Contract-Digestion.md](AE-46-S1.8-Canonical-Model-and-Analysis-Contract-Digestion.md).

The canonical `SemanticGraph` model is confirmed as a shared Graph Engine responsibility. Its directed attributed multigraph invariants and existing `to_dict()` shape are compatibility obligations. Audit `ImportReference`, `SymbolUsage`, `SemanticFinding` and `AuditReport` remain outside the shared model.

The core query and analysis contracts are suitable shared candidates, but several seams are unresolved:
- Generic query validation currently embeds IMPACT-specific 25-source and duplicate-source constraints.
- Dependency analysis defaults to software relations `IMPORTS` and `DEPENDS_ON`; the shared contract must be neutral while Audit preserves its profile.
- `TraversalDirection` belongs in neutral contracts rather than analysis models.
- `VerificationStatus` contains a broader lifecycle vocabulary than graph-edge observation alone; separate factual observation from domain adjudication/approval.
- Identical parallel edges currently share the same edge fingerprint/evidence ID; decide whether that is intended before changing identity semantics.
- `graph_fingerprint` is imported by the AE32C graph-rule engine from the analysis package; move the low-level utility to a neutral support layer or provide a neutral canonical import.
- Query/analysis enum values and public package exports are compatibility obligations pending complete consumer search.
- Analysis result schema `semantic_graph_analysis/v1`, semantic-context fingerprint, analysis identity and memory stale/collision behavior form a linked contract.
- JSON-compatibility constraints for graph attributes/metadata need explicit definition.

Consumer review covered the G3 service/tests/validator and selected AE32C graph-rule/snapshot modules. It did not establish a complete repository-wide caller inventory. Tests were inspected, not executed.

**S1.8: BOUNDED CONTRACT DIGESTION COMPLETE; CONSUMER INVENTORY PARTIAL; NOT EXTRACTION AUTHORIZATION.** No source, tests, package metadata, dependencies, workflows or directories changed. Complete P1 caller/compatibility preflight remains open.


### 32. S1.9 analysis execution and adapter contract — 2026-12-01

Detailed review: [AE-46-S1.9-Analysis-Execution-and-Adapter-Contract.md](AE-46-S1.9-Analysis-Execution-and-Adapter-Contract.md).

The engine lifecycle is confirmed: caller graph fingerprint → owned canonical snapshot → analyzers bound to that snapshot/traversal → pre-analysis guard → generic query validation → analyzer execution → post-analysis guard → backend metadata/context/final identity enrichment → pre-publication guard → memory publication.

The accepted ImpactAnalyzer boundary is refined to a **per-call analyzer factory/context**:
- Graph Engine defines the neutral analyzer protocol and a narrow execution context.
- The engine supplies its exact owned graph and traversal engine to the factory for that call.
- Audit constructs ImpactAnalyzer from that context and passes it only for IMPACT.
- No default Audit analyzer, global registry, auto-discovery or general plugin framework.
- IMPACT without a supplied analyzer fails closed.
- The shared engine validates result type, query identity, graph fingerprint, analysis type and source identity before publication.

This is preferred over requiring Audit callers to reach into `service.engine` to construct a graph-bound analyzer. Existing `analyze(query)` remains valid; a keyword-only optional per-call provider is the compatibility-preserving extension.

Mutation guards are boundary fingerprint checks, not locks: they do not prove absence of transient mutation reverted between checks or serialize concurrent mutation. Preserve the existing checks and do not overstate their guarantees.

The direct adapter protocol currently imports `TraversalDirection` from analysis models. Move the enum to neutral Graph Engine contracts and retain an old-path re-export. Preserve exact native edge occurrence, self-loop, projection-integrity, no-fallback and parity behavior.

**S1.9: BOUNDED EXECUTION/ADAPTER CONTRACT REVIEW COMPLETE.** The protocol is recommended, not implemented. Full caller/monkeypatch/dynamic-import inventory remains open; tests were inspected, not run. No source or directory move is authorized.


### 33. S1.10 consumer and compatibility preflight — 2026-12-01

The bounded first pass is recorded in [AE-46-S1.10-Consumer-and-Compatibility-Preflight.md](AE-46-S1.10-Consumer-and-Compatibility-Preflight.md).

Branch-pinned inspection confirms that:
- AE32B constructs `SemanticGraphAnalysisService`, uses dependency/path queries, and issues IMPACT change-set queries. It must supply the Audit-owned per-call analyzer before the shared engine's direct `ImpactAnalyzer` registration can be removed.
- AE32C imports the analysis-layer `graph_fingerprint` helper to validate its graph snapshot. Preserve this import through a neutral canonical helper and compatibility re-export.
- `TraversalDirection` is imported by adapter-facing code from analysis models; neutralize this dependency and preserve the old path.
- `GraphAnalysisMemory` and the identity alias `AuditWorkingMemory` are exercised by focused tests; preserve alias identity during migration.
- BackendFactory dynamically loads adapters from the old `audit_engine.semantic_audit.graph.backend` root. SNAP image selection, worker timeout variables, worker protocol, and task label `ae32b_semantic_traversal` are compatibility obligations.
- Test suites patch dotted old module paths, inject optional backend modules through `sys.modules`, and exercise adapter methods by monkeypatch. Those are migration obligations in addition to production imports.
- Selected workflows contain path filters and test/tool invocations tied to the current source and test locations.
- `pyproject.toml` discovers `audit_engine*` but not `graph_engine*`; graph libraries remain optional extras, not mandatory dependencies.

This is not a complete caller inventory. The recursive tree is complete, but only a bounded set of branch-pinned files was opened. GitHub code search was not treated as authoritative because its index is not commit-pinned and produced paths absent from this tree. Full Python/test/tool/script/docs/config/workflow/dynamic-import/monkeypatch/serialized-artifact scanning remains open.

**S1.10: BOUNDED FIRST PASS RECORDED; WHOLE-REPOSITORY PREFLIGHT OPEN.** Tests were inspected, not executed. No source, tests, workflows, package metadata, dependencies or directories changed. No extraction or API implementation is authorized.
