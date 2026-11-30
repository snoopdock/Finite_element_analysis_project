# AE-46 S1 — Ownership and Dependency Map

**Status:** IN PROGRESS — initial package-level map established; module-level consumer census remains open  
**Target branch:** `stage1/section-uuids`  
**Governing roadmap:** [AE-46 Structural Organization Roadmap](AE-46-Structural-Organization-Roadmap.md)  
**Scope:** Audit Engine and shared Graph Engine only  
**Inspected HEAD:** `ccb063a6db4a949c26b33ae4525ad328bc4a8fd5` (2026-11-30). The source tree is unchanged from S0 source snapshot `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`; the three intervening commits changed only AE-46 documentation.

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
8. No runtime source, imports, package metadata, tests, workflows or folders have been changed during S1.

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

**Decision:** the shared Graph Engine should own a neutral name and contract, provisionally `GraphAnalysisMemory` (or `AnalysisResultMemory` after naming review). The default graph service must use that neutral implementation. An old `AuditWorkingMemory` import may remain as a narrowly scoped compatibility alias only if the consumer census proves an external or public compatibility obligation; it must not remain the semantic owner or the default type. Do not introduce a persistence layer or generic memory framework.

The existing `tests/semantic_graph/test_analysis_engine_service.py` checks explicit memory injection, deterministic analysis identity, stale-result suppression and stale-ID reporting. These behaviors must be preserved under the neutral contract. No code change is authorized by this decision alone.

**S1.4: decision reached; migration and compatibility proof pending.**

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
