# AE-46 S1 — Ownership and Dependency Map

**Status:** IN PROGRESS — initial package-level map established; module-level consumer census remains open  
**Target branch:** `stage1/section-uuids`  
**Governing roadmap:** [AE-46 Structural Organization Roadmap](AE-46-Structural-Organization-Roadmap.md)  
**Scope:** Audit Engine and shared Graph Engine only  
**Source baseline:** exact source snapshot recorded in the S0 report; refresh the branch HEAD before any source-changing trial.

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

**Still open:** exact-HEAD refresh, module-by-module import/call-site census, test/workflow/script consumer tracing, AuditWorkingMemory call-chain analysis, mixed RDF/OWL/domain module classification, and target import migration map.

**Stop condition:** do not begin file moves or code changes until all S1 acceptance criteria are met. If a module's ownership or consumer set remains uncertain, retain it in place and mark it unresolved rather than moving it speculatively.

## 8. Non-goals

- No new graph algorithm or graph library.
- No backend performance contest or universal ranking.
- No Audit Engine feature work or scientific Supervisor implementation.
- No LLM/provider or solver relocation.
- No mass rename of milestone packages.
- No deletion based solely on age, naming, or lack of obvious imports.
- No empty placeholder directories.
