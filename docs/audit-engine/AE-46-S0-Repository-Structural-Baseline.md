# AE-46 S0 — Repository Structural Baseline

**Status:** BASELINE ESTABLISHED — no runtime changes  
**Target branch:** `stage1/section-uuids`  
**Source snapshot analyzed:** `bda7ed221b30e55257891d2b87f7d20d76b4a7e4`  
**Graphify version:** `0.9.112`  
**Graphify generated:** `2026-11-30T15:54:04.381177+00:00`  
**Governing roadmap:** [AE-46 Structural Organization Roadmap](AE-46-Structural-Organization-Roadmap.md)

The AE-46 roadmap commit and its follow-up clarification are documentation-only. The analyzed source snapshot remains the code baseline for this report.

## 1. S0 outcome

S0 established the repository-scale structural baseline, refreshed Graphify evidence, and confirmed the principal ownership defect: the Graph Engine runtime is physically nested under the Audit Engine while the top-level `graph_engine/` directory is only a small configuration shell.

No Python source, runtime behavior, dependency declaration, workflow, test, or folder was changed during S0.

The full per-module consumer census and the final classification of mixed domain/RDF modules are deliberately deferred to S1/S2. This report does not claim that every import or test consumer has already been traced.

## 2. Exact repository inventory

The recursive Git tree for the analyzed source commit was complete (`truncated=false`) and contained 2,579 paths.

| Scope | Paths | Files | Python files | Initial interpretation |
|---|---:|---:|---:|---|
| Entire repository | 2,579 | — | — | Complete recursive tree |
| `audit_engine/` | 465 | 406 | 359 | Main audit subsystem and nested graph runtime |
| `audit_engine/semantic_audit/` | 434 | 382 | 341 | Large semantic audit implementation |
| `audit_engine/semantic_audit/graph/` | 66 | 63 | 63 | Current graph runtime location |
| `graph_engine/` | 3 | 2 | 0 | Impact schema and one profile directory; no Python runtime |
| `providers/` | 10 | 10 | 10 | Provider integration at repository root |
| `formal/` | 44 | 31 | 18 | CPSAT, Lean, SAT, SMT and certificate infrastructure |
| `tests/semantic_graph/` | 123 | 123 | 123 | Graph-related tests and conformance evidence |
| `tools/` | 87 | 87 | 87 | Repository tools, including graph/audit utilities |

The `audit_engine/semantic_audit/` tree contains milestone-named packages from `ae01` through `ae32c`, alongside responsibility-named packages such as `core`, `epistemic`, `extractors`, `graph`, `high_assurance`, `orchestration`, `rules`, and `verification`. This is a mixed historical and responsibility-based organization. Package age or naming alone is not evidence that a package is obsolete.

## 3. Graphify snapshot

The Graphify workflow produced a branch-specific snapshot for the exact source commit above.

| Metric | Recorded value |
|---|---:|
| Source commit | `bda7ed221b30e55257891d2b87f7d20d76b4a7e4` |
| Graphify version | `0.9.112` |
| Nodes | 22,608 |
| Edges | 59,729 |
| Communities | 1,149 |
| Graph JSON SHA-256 | `4e77b3a287d82b01cd9292e63847e82e240276d577d6116c1d30d55c9d7977df` |
| Extraction summary | 94% extracted, 6% inferred |
| Import cycles reported | None detected |

The graph report identifies `SemanticGraph`, `SemanticEdge`, and `SemanticNode` as highly connected abstractions. It also exposes separate communities for native adapters, backend traversal, investigation, provider integrations, solver-related modules, and their tests. These are navigation clues, not proof of runtime execution or ownership.

### 3.1 Graphify limitations recorded in its execution log

- Code-only extraction found 1,715 code files and intentionally skipped 591 non-code documents; no LLM extraction was used.
- 48 files were not classified by the extractor.
- 16 code files yielded no symbols.
- One YAML decision specification, `specs/decisions/R8.9.0_runtime_integration_boundary_decision.yaml`, was reported as an incomplete extraction source.
- The graph was clustered into an aggregated community view because its node count exceeded Graphify's 5,000-node rendering threshold.

These limitations are retained as evidence boundaries. Graphify's report is useful for navigation and relationship discovery, but cannot establish dynamic dispatch, active runtime reachability, native computation, correctness, or domain suitability.

## 4. Confirmed ownership and dependency findings

### 4.1 Canonical graph model is in the wrong package boundary

The current canonical graph model is:

`audit_engine/semantic_audit/core/semantic_graph.py`

Its source describes a library-independent directed attributed multigraph and explicitly names software modules, scientific claims, documents, equations, evidence items, and source records as possible graph entities. It supports generic graph identity and integrity constraints.

**Assessment:** the model is conceptually shared infrastructure, but its physical namespace makes it appear owned by Audit Engine. It is the leading candidate for migration into the top-level `graph_engine/` package. This is a candidate, not an authorization to move it before consumer mapping and compatibility tests.

### 4.2 Graph runtime is nested under Audit Engine

The current 63-file runtime is:

`audit_engine/semantic_audit/graph/`

It is divided into:
- `analysis/` — analysis engine, query analyzers, traversal, context, identity and results;
- `backend/` — adapter contract, factories/selection, NetworkX, igraph, graph-tool, SciPy and SNAP implementations, and backend conformance/benchmark support;
- `queries/` — backend-neutral query models, results and validation;
- root-level modules — service, builder, serialization, domain integration, RDF/OWL, impact and reasoning integrations.

The top-level `graph_engine/` currently contains only:
- `impact_schema.json`;
- `impact_profiles/GE-03.yaml`.

This is the principal structural mismatch S1 must resolve.

### 4.3 Audit-specific memory has leaked into graph analysis

The public graph service imports the canonical graph model and graph analysis, but its constructor defaults to `AuditWorkingMemory`. The analysis engine also instantiates `AuditWorkingMemory` when no memory is supplied. The class itself describes an audit-memory model.

This creates a concrete consumer-specific dependency in a subsystem intended to serve both Audit Engine and the future Supervisor.

**S1 investigation required:** determine whether this memory is genuinely graph-generic intermediate-analysis storage or audit-specific policy/state. If generic, rename and define a neutral contract; if audit-specific, move its ownership to Audit Engine and make the shared graph service independent of it. Do not retain an Audit-named default in the shared package.

### 4.4 Adapter boundary exists, but is coupled to current package layout

The current adapter interface defines native node records, edge-occurrence records, capability reporting, identity mapping, loss reporting, and native local adjacency. Existing adapters include NetworkX, igraph, graph-tool, SciPy, SNAP and a SNAP worker adapter.

The factory dynamically imports adapters from `audit_engine.semantic_audit.graph.backend`. The analysis engine routes traversal to reference or native backends.

**Assessment:** the backend adapter concept is a strong shared Graph Engine candidate. Its imports and package paths must be migrated without changing the native-operation contracts, identity mapping, parallel-edge behavior, self-loop behavior, provenance, or parity checks.

### 4.5 Domain-specific graph integration is mixed with shared runtime

`domain_integration.py` explicitly describes projection of scientific and SAT-audit evidence into the semantic graph. Nearby modules implement RDF export/interoperability, RDFLib query/index/provenance work, OWL vocabulary/constraints, persistent domain state, and document/change reasoning.

These modules cannot all be classified as generic infrastructure from their folder location alone.

Initial classification:
- Generic candidates: canonical graph model, backend-neutral queries, graph traversal/analysis primitives, native adapter contracts, generic serialization.
- Consumer-specific or mixed: scientific/SAT-audit projection, section-impact integration, document/change review, scientific indexing and domain vocabulary.
- Requires further review: RDF/OWL interoperability, persistent graph state, graph-level provenance and reasoning modules.

The Supervisor should provide its own scientific domain adapter and acceptance rules. It should not copy Audit Engine logic. Generic RDF serialization may be shared if its contract is truly domain-neutral; scientific proposition semantics and SAT-audit policy must not leak into the graph core.

### 4.6 LLM/provider and solver material is outside Graph Engine

AE-32C's investigator imports AE-32B repository evidence tools and provider contracts. The investigation loop, prompt/response protocol, provider selection, and diagnosis policy are Audit Engine responsibilities.

The repository also has provider modules at top-level `providers/`, formal solver packages under `formal/`, and high-assurance solver integration under `audit_engine/semantic_audit/high_assurance/`.

**Boundary rule:** none of these are Graph Engine dependencies. Audit Engine and the future Supervisor may require different LLM/provider and solver arrangements. Do not move them into Graph Engine, and do not duplicate Audit Engine implementations into the Supervisor. Establish actual consumers before deciding whether any low-level provider or solver contract is reusable.

## 5. Initial ownership map

| Concern | Current location | Target owner | Status |
|---|---|---|---|
| Canonical semantic graph model | `audit_engine/semantic_audit/core/` | Shared `graph_engine/` | Generic intent confirmed; migration pending |
| Graph query contracts | `audit_engine/semantic_audit/graph/queries/` | Shared `graph_engine/` | Generic intent confirmed |
| Graph analysis/traversal | `audit_engine/semantic_audit/graph/analysis/` | Shared `graph_engine/` after removing Audit-specific memory | Mixed; detailed consumer review pending |
| Native backend adapters | `audit_engine/semantic_audit/graph/backend/` | Shared `graph_engine/` | Generic intent confirmed; conformance must be preserved |
| Audit repository extraction/projection | `audit_engine/semantic_audit/ae32a`, `ae32b` | Audit Engine | Audit-specific |
| LLM investigation and provider protocol | `audit_engine/semantic_audit/ae32c`, `providers/` | Audit Engine unless a concrete shared consumer is proven | Not Graph Engine |
| SAT/high-assurance solver integration | `audit_engine/semantic_audit/high_assurance/`, `formal/` | Consumer-level reasoning infrastructure | Not Graph Engine; exact ownership pending |
| Scientific/SAT domain graph mapping | `audit_engine/semantic_audit/graph/domain_integration.py` | Domain adapter boundary; Supervisor ownership to be designed | Mixed; do not move yet |
| RDF/OWL infrastructure | `audit_engine/semantic_audit/graph/` | Shared generic pieces or consumer-owned vocabulary | Unresolved; split only with evidence |
| Impact schema/profile | `graph_engine/` | Shared Graph Engine configuration or consumer-specific profile | Exact consumer inventory pending |

## 6. S0 acceptance and remaining work

### Established
- Exact source baseline and complete recursive tree recorded.
- Graphify snapshot refreshed and bound to exact source SHA.
- Major package and folder imbalance identified.
- Canonical graph model, query package, analysis package, adapter package, Audit-specific LLM path, and solver locations identified.
- Owner's architectural clarification recorded: separate shared Graph Engine; Audit Engine and future Supervisor are independent consumers.
- No runtime source or folder changes made.

### Carried into S1
- Trace every import and active consumer of the 63 graph modules, including test, tool, workflow, and documentation references.
- Identify all reverse dependencies from graph runtime into Audit Engine.
- Separate generic graph memory/context from Audit-specific state.
- Classify each RDF/OWL, scientific, SAT-audit, impact, and reasoning module by actual consumers.
- Confirm which top-level impact profiles belong to shared infrastructure versus an Audit Engine profile.
- Establish the minimal physical package layout under `graph_engine/` and a migration order preserving public imports.

**S0 result:** PASS for the structural baseline and Graphify refresh, with the documented single YAML extraction limitation. S1 must complete the per-module consumer and dependency map before any source movement.

## 7. Source evidence inspected

- `branch-graphify-results/latest/stage1-section-uuids/run-metadata.json`
- `branch-graphify-results/latest/stage1-section-uuids/GRAPH_REPORT.md`
- `branch-graphify-results/latest/stage1-section-uuids/analysis-report.md`
- `branch-graphify-results/latest/stage1-section-uuids/graphify-run.log`
- `audit_engine/semantic_audit/core/semantic_graph.py`
- `audit_engine/semantic_audit/graph/service.py`
- `audit_engine/semantic_audit/graph/analysis/engine.py`
- `audit_engine/semantic_audit/graph/analysis/memory.py`
- `audit_engine/semantic_audit/graph/queries/models.py`
- `audit_engine/semantic_audit/graph/backend/adapter_interface.py`
- `audit_engine/semantic_audit/graph/backend/backend_factory.py`
- `audit_engine/semantic_audit/graph/domain_integration.py`
- `audit_engine/semantic_audit/ae32a/audit.py`
- `audit_engine/semantic_audit/ae32b/evidence_tools.py`
- `audit_engine/semantic_audit/ae32c/investigator.py`
- `audit_engine/semantic_audit/ae32c/graph_utilization.py`
- `providers/`, `formal/`, `tests/semantic_graph/`, `tools/`, and `.github/workflows/` tree inventories
