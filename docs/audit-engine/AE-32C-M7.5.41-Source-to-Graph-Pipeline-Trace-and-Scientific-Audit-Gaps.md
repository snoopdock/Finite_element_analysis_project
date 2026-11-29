# AE-32C M7.5.41 — Source-to-Graph Pipeline Trace and Scientific-Audit Gap Assessment

## 1. Scope and method

This report traces the current source-to-graph path on `stage1/section-uuids` using repository source and test inspection. It does not claim that tests were executed in this review. The evidence below distinguishes source-level wiring, test-defined behavior, and properties that remain unestablished.

The trace follows:

`repository source → inventory/parsing → graph construction → graph query → source evidence → investigation/finding`

It also compares this operational path with the legacy `semantic_audit.runner` path and the M7.5.12–M7.5.17 epistemic extractor/evidence path.

## 2. Executive finding

There are three related but distinct paths:

1. **AE-32A → AE-32B → AE-32C:** the principal repository-investigation path. AE-32A inventories and statically analyzes source; AE-32B constructs a source-grounded `SemanticGraph` and exposes graph/source tools; AE-32C invokes those tools during bounded investigations.
2. **Legacy `semantic_audit.runner` → `SemanticGraphBuilder`:** a separate, much simpler path that scans the current working tree, builds a small graph from `ASTExtractor` observations, and writes `semantic_graph.json`. It is not the graph construction path used by AE-32B's `RepositoryEvidenceTools`.
3. **M7.5.12–M7.5.17 epistemic extractor/evidence path:** inventories extractor candidates, executes two registered extractors, records typed observations, qualifies observations and reconciles them against obligations. The inspected AE-32B graph constructor does not consume this execution report or its typed observations.

The main architectural issue is therefore not that no graph exists. AE-32B already constructs and queries a useful source-grounded graph. The issue is that the repository has overlapping representations and evidence pipelines, and the relationship between the epistemic extractor pipeline and the operational graph is not yet established.

The graph currently supports repository-structure investigation. It does not yet establish behavioral execution facts or the scientific/numerical correctness of the FEM implementation.

## 3. Operational path: AE-32A → AE-32B → AE-32C

### 3.1 AE-32A: source inventory and static observations

Entry point:
- `audit_engine/semantic_audit/ae32a/audit.py`
- Public operation: `audit_repository(...)`

Observed stages:
- Source inventory from either a supplied source provider or a filesystem walk.
- Exclusion and accounting rules for generated/runtime directories, output paths, symlinks, oversized files and decision-ledger records.
- Python source-root and module identity analysis.
- Python AST parsing.
- Internal/external import resolution against the indexed module/package inventory.
- Workflow inventory and static workflow-command observations.
- Component/system inventory and deterministic static findings.
- Report and architecture-wiring artifacts.

Python parsing records import statements, call sites, function definitions and related structural information. Import resolution is source-root-aware and retains execution context such as module-level, function-local, class-body, conditional and type-checking-only imports.

Important epistemic boundary: AE-32A's import and workflow relationships are static observations. A statically observed import or workflow command is not proof that the imported code or workflow step actually executes in a particular runtime configuration. The report explicitly marks runtime execution as not performed.

The AE-32A report includes source manifest rows, parse/scope/workflow issues, Python import edges, workflow edges, component summaries and findings. Its `llm_graph_integration` summary distinguishes static wiring from proven runtime graph-tool use.

### 3.2 AE-32B: construction of the operational source graph

Main implementation:
- `audit_engine/semantic_audit/ae32b/evidence_tools.py`
- Class: `RepositoryEvidenceTools`

Construction sequence observed:

1. Instantiate `RepositoryEvidenceTools` with a repository root and selected graph backend.
2. Call AE-32A `audit_repository` to obtain the source report and source manifest.
3. Load included source content and verify each file against the manifest digest.
4. Revalidate the loaded snapshot before graph construction.
5. Create the canonical library-independent `SemanticGraph`.
6. Construct file, module and symbol nodes and typed edges.
7. Add package-entrypoint, import, workflow invocation, decision-memory and static-finding relationships.
8. Add conservative AST-resolved `CALLS` edges.
9. Fingerprint the graph and construct `SemanticGraphAnalysisService` with the selected traversal backend and parity verification enabled.
10. Expose bounded source and graph query tools through a single dispatcher.

The graph's principal node and relation families include:

| Graph element | Meaning and evidence source |
|---|---|
| File nodes | Included, hashed source files |
| Python module nodes | Module identities derived from source paths and configured source roots |
| Python symbol nodes | AST-discovered classes, functions and async functions |
| Finding nodes | AE-32A static findings |
| `IMPLEMENTS` / `IMPLEMENTED_BY` | File-to-module implementation relation |
| `DEFINES` / `MEMBER_OF` | File-to-symbol and symbol-to-module relation |
| `IMPORTS` | AST-derived internal module imports |
| `CALLS` | Conservative AST-resolved invocation observations |
| `INVOKES` | Static workflow command candidates |
| `PACKAGE_ENTRYPOINT` | Conventional package `__main__` relation |
| `SUPPORTED_BY` | Static finding-to-source-file evidence relation |
| `TESTS` | Test-file-to-imported-module relation |

For graph edges that refer to source evidence, metadata carries source path, line where available, source digest, and an `observed_by` or resolution descriptor. Duplicate edge payloads are suppressed by canonical edge identity.

The `CALLS` resolver is deliberately conservative. It resolves a subset of unambiguous local, class and imported-symbol calls. Dynamic dispatch, reflection, arbitrary instance attributes and alias assignments are not guessed into confirmed edges. Unresolved and ambiguous call sites are counted in `call_graph_stats`; the graph's `CALLS` edges are not a complete runtime call graph.

The graph service is initialized with:
- graph schema version `semantic_graph/v1`;
- relationship vocabulary version `ae32b/source-relations/v1`;
- projection contract version `ae32b/source-evidence-projection/v3`;
- analysis contract version `semantic_graph_analysis_contract/v2`.

This is a meaningful operational graph construction path, not merely a registry of installed libraries.

### 3.3 Graph query and source-evidence follow-through

AE-32B exposes, among others:
- `repository_summary`;
- `search_repository`;
- `read_source_file`;
- `search_symbols`;
- `graph_neighbors`;
- `graph_path`;
- `find_related_tests`;
- `trace_execution_context`;
- `find_workflow_context`;
- `search_decision_history`.

Graph query responses preserve edge provenance and source paths. The source-read tool returns bounded line ranges with source hashes and completeness/truncation indicators. AE-32C's graph-utilization assessment measures whether graph-derived discoveries are followed by reads of the corresponding source files; it does not treat tool invocation alone as proof of diagnostic correctness.

Relevant test evidence already present in the repository:

- `tests/semantic_graph/test_e88_networkx_repository_backend.py` checks that the repository graph query surfaces source paths, that the corresponding source files can be read with matching hashes, and that native NetworkX adjacency is used rather than rescanning the full edge list.
- The same suite checks repository conformance reporting, native adjacency telemetry, parity verification, and context-tool routing through backend-neutral graph queries.
- `tests/semantic_graph/test_ae32c_graph_snapshot.py` checks source-to-graph digest agreement, graph identity, dangling-edge rejection, source inventory accounting, and incomplete coverage on extractor issues.
- `tests/semantic_graph/test_e83_multi_backend_traversal.py` and `test_e85_native_backend_conformance.py` exercise multi-backend traversal behavior and conformance contracts.

These are structural and graph-operation tests. They do not prove that every source relationship is extracted, that every inferred relationship is true at runtime, or that a scientific implementation is mathematically correct.

### 3.4 AE-32C: investigation over the graph

Main implementation:
- `audit_engine/semantic_audit/ae32c/investigator.py`
- `audit_engine/semantic_audit/ae32c/graph_pilot.py`
- `audit_engine/semantic_audit/ae32c/graph_utilization.py`

`RepositoryInvestigator` constructs or receives one `RepositoryEvidenceTools` instance and exposes its registered tools to the selected provider/model. The investigator records tool calls and results, preserves source/graph provenance across the investigation, applies bounded investigation limits, and can require particular graph interactions and source reads for a controlled task.

The graph pilot:
- builds a bounded Python source scope from a profile;
- creates `RepositoryEvidenceTools` for that scope;
- checks that the repository summary is complete;
- preflights a required graph query;
- runs control and graph-enabled investigation conditions with separate provider instances;
- checks that the graph-enabled condition actually used graph tools and that the control condition did not;
- compares source-read follow-through and graph interaction evidence.

The graph-utilization assessment is explicit that it measures observed tool use, source follow-through, claim linkage and cost. It does not score diagnostic correctness or infer causal benefit merely from graph availability.

This is consistent with the pluggable-LLM principle in Note 003: deterministic graph infrastructure supplies bounded evidence and the model is an advisory investigator, not the source of graph facts or the control plane.

## 4. Separate path A: legacy runner and SemanticGraphBuilder

Files:
- `audit_engine/semantic_audit/runner.py`
- `audit_engine/semantic_audit/extractors/ast_extractor.py`
- `audit_engine/semantic_audit/graph/builder.py`
- `audit_engine/semantic_audit/core/models.py`

The legacy runner recursively scans `Path(".").rglob("*.py")`, skipping paths containing `.git`. It calls `ASTExtractor`, appends `ImportReference` and `SymbolUsage` records to an `AuditReport`, runs `SymbolClassifier` on imported symbols, passes the report to `SemanticGraphBuilder`, and writes `semantic_graph.json`.

The legacy `ASTExtractor`:
- extracts imports;
- extracts call expressions whose function is a bare name or attribute;
- records only the final attribute/name token as the symbol;
- sets `SymbolUsage.module` to the empty string;
- does not resolve a call target to a declared definition or imported binding.

The legacy `SemanticGraphBuilder`:
- makes file nodes and module/dependency nodes;
- creates `IMPORTS` edges from a file to an imported module;
- creates `USES` edges from a file to a symbol ID formed from the empty module plus the symbol name.

This representation is much less precise than AE-32B's graph. In particular, a `USES` edge from an unresolved name/attribute token is not a resolved `CALLS` edge. The legacy runner also does not use AE-32B's source manifest, source-hash-bound graph construction, or `RepositoryEvidenceTools` query service.

**Assessment:** treat this runner/builder as a legacy or demonstration path unless a current workflow or public CLI is shown to depend on it. Do not silently merge its graph output with the AE-32B graph. If it is retained, document its narrower contract; if it is retired, first check workflow, documentation and downstream consumers.

## 5. Separate path B: M7.5.12–M7.5.17 epistemic extractor/evidence pipeline

Relevant modules:
- `epistemic/source_inventory.py`
- `epistemic/extractor_execution.py`
- `epistemic/typed_evidence.py`
- `epistemic/semantic_qualification.py`
- `epistemic/qualification_reconciliation.py`
- `epistemic/execution_obligation_reconciliation.py`

The candidate registry currently contains two extractor families:
- `python_ast`;
- `workflow_static_scan`.

M7.5.12 derives candidate inventory from a verified source manifest. It explicitly distinguishes a candidate from an executed extractor and accounts for unsupported files, exclusions and gitlinks.

M7.5.13 executes registered extractors against source files whose bytes are checked against the source inventory. It records one outcome per candidate and distinguishes executed, skipped, unsupported, failed and resource-limited states. Its authority flags explicitly state that source code was not executed, YAML semantics were not validated, graph completeness was not established, proposition truth was not established, and audit decision authority was not granted.

The later typed-evidence and qualification modules bind observations to source snapshots, source content/line digests, extractor identity/version and rule-obligation IDs. They distinguish structural observation from semantic acceptance and retain unknown, insufficient and contested states rather than converting missing evidence into a negative finding.

**Integration gap:** the inspected `RepositoryEvidenceTools` constructor calls AE-32A `audit_repository` and then builds its own graph from AE-32A's report and its own AST visitors. It does not call `build_extractor_execution_report`, consume its typed observation bundle, or derive graph nodes/edges from M7.5.13 extractor outcomes. The epistemic pipeline and operational graph therefore provide related but separate evidence products.

This separation is not automatically wrong. The typed-evidence pipeline may be intended for claim/obligation qualification rather than basic graph construction. But the repository needs an explicit contract explaining which path is authoritative for which evidence, how they share a source snapshot, and whether qualified observations should become graph entities or graph-edge evidence.

## 6. Scientific-correctness gap

The operational graph currently models software structure and selected execution wiring:
- source files, Python modules and symbols;
- imports and a conservative subset of calls;
- tests and workflow command candidates;
- static findings and source evidence;
- selected decision/history records.

The inspected extractors and graph-construction path do not currently demonstrate a domain model for the FEM scientific content itself. In particular, this trace did not find an operational extraction/qualification path that represents and validates:
- governing field equations and their assumptions;
- material constitutive laws and parameter domains;
- units and dimensional consistency;
- coordinate systems, orientations and sign conventions;
- geometry, mesh and element formulation;
- boundary and initial conditions;
- weak forms, discretization and numerical integration;
- solver configuration, convergence criteria and conditioning;
- conservation/physical invariants;
- analytical, manufactured or literature reference cases;
- numerical convergence and mesh-refinement evidence.

This is a scoped finding about the inspected pipeline, not a claim that no such code or documentation exists anywhere in the repository. The next examination should search for the actual FEM domain model and solver execution paths, then determine whether any are represented in AE-32A/AE-32B/AE-32C.

A graph that accurately maps Python imports and calls can help locate the scientific implementation, its tests and its configuration. It cannot infer scientific validity from those edges. Scientific claims need domain-specific propositions, assumptions, evidence and independent numerical/reference checks.

## 7. Recommended next engineering sequence

### M7.5.42 — Pipeline ownership and source-of-truth contract

Before changing runtime code, define the roles of the three paths:
- AE-32A/32B/32C operational repository investigation;
- legacy `runner.py` / `SemanticGraphBuilder`;
- M7.5.12+ epistemic extractor and typed-evidence qualification.

Acceptance:
- one documented owner for each source inventory, extraction result, graph projection and finding type;
- no ambiguous claim that the legacy graph and AE-32B graph are interchangeable;
- explicit source snapshot identity and provenance linkage across any composed artifacts;
- explicit account of which existing consumers/workflows use each path.

### M7.5.43 — Source-to-graph semantic fixture campaign

Add small repository fixtures with known positive and negative relationships. At minimum:
- direct local function call;
- nested function and class method call;
- imported function alias;
- relative import;
- module alias and imported module attribute;
- ambiguous duplicate symbol;
- dynamic dispatch/reflection/instance-attribute call that must remain unresolved;
- conditional and `TYPE_CHECKING` imports;
- test imports versus textual-only references;
- workflow script/module invocation;
- malformed Python and unsupported source encodings.

For each fixture, assert both:
- expected graph nodes/edges and their exact source evidence;
- expected absent edges and unresolved/ambiguous classifications.

A test that only asserts a query returns a path is insufficient if the fixture does not establish whether the underlying edge should exist.

### M7.5.44 — Connect typed extractor evidence to graph evidence, if justified

Do not blindly duplicate AE-32B's parser. First decide whether M7.5.13's typed extractor outcomes should:
- supply the canonical extraction records used by graph construction; or
- remain a parallel qualification layer that references the graph's source-bound observations.

Whichever option is selected, require common source snapshot identity, extractor/version identity, exact source digest, line/AST anchor, and explicit relation between a typed observation and a graph node/edge. A structural observation must not automatically become a semantically accepted proposition.

### M7.5.45 — FEM scientific-domain model and verification path

After the source-to-graph contract is clear, map the actual FEM pipeline:
- physical problem statement and assumptions;
- input geometry/material/units;
- governing equations and weak form;
- discretization/element/mesh;
- assembly and boundary conditions;
- solver and convergence;
- computed fields/derived quantities;
- verification and validation cases.

For each stage, identify source symbols, data structures, tests and numerical evidence. Then build domain-specific graph relationships and correctness obligations. Start with one bounded scientific case and an independently checkable reference, not a broad claim of whole-repository scientific correctness.

## 8. Acceptance and epistemic rules

The following distinctions must remain explicit in future reports:

- A source file being inventoried is not the same as it being successfully parsed.
- An extractor candidate is not an executed extractor.
- An AST call expression is not necessarily a resolved call edge.
- A resolved static call edge is not proof of runtime execution.
- A graph path is not proof of causal influence.
- A graph query succeeding is not proof the graph is complete.
- A test passing is evidence for its tested contract, not for untested scientific assumptions.
- Solver convergence is not proof of physical/model correctness.
- A model explanation is not source evidence unless independently checked.
- Missing evidence is unknown, not a negative result.

Remediation and self-improvement must follow Notes 004 and 006: finite typed candidate changes, explicit hard constraints, measured post-change outcomes, protected baselines, and separate statuses for budget stop, failure, fixed point, cycle and quality improvement. Solver choice must remain problem-matched rather than a performance contest, consistent with Note 005.

## 9. Evidence inspected

Source:
- `audit_engine/semantic_audit/ae32a/audit.py`
- `audit_engine/semantic_audit/ae32b/evidence_tools.py`
- `audit_engine/semantic_audit/ae32c/investigator.py`
- `audit_engine/semantic_audit/ae32c/graph_pilot.py`
- `audit_engine/semantic_audit/ae32c/graph_utilization.py`
- `audit_engine/semantic_audit/epistemic/source_inventory.py`
- `audit_engine/semantic_audit/epistemic/extractor_execution.py`
- `audit_engine/semantic_audit/epistemic/typed_evidence.py`
- `audit_engine/semantic_audit/epistemic/semantic_qualification.py`
- `audit_engine/semantic_audit/epistemic/qualification_reconciliation.py`
- `audit_engine/semantic_audit/runner.py`
- `audit_engine/semantic_audit/extractors/ast_extractor.py`
- `audit_engine/semantic_audit/graph/builder.py`
- `audit_engine/semantic_audit/core/semantic_graph.py`

Tests:
- `tests/semantic_graph/test_e88_networkx_repository_backend.py`
- `tests/semantic_graph/test_ae32c_graph_snapshot.py`
- `tests/semantic_graph/test_e83_multi_backend_traversal.py`
- `tests/semantic_graph/test_e85_native_backend_conformance.py`
- `tests/semantic_graph/test_m7512_source_inventory.py`
- `tests/semantic_graph/test_m7513_extractor_execution.py`
- `tests/semantic_graph/test_m7514_execution_obligation_reconciliation.py`
- `tests/semantic_graph/test_m7515_typed_evidence.py`
- `tests/semantic_graph/test_m7516_semantic_qualification.py`
- `tests/semantic_graph/test_m7517_qualification_reconciliation.py`

## 10. Review limitations and repository state

- Review type: source and test-definition inspection through the GitHub repository interface.
- Python test execution: not performed in this review.
- Native optional-library imports in real binary environments: not performed in this review.
- Runtime behavior of the complete FEM application: not executed in this review.
- No application runtime code was modified by this report.
- Implementation branch: `stage1/section-uuids`.
- `main` remains outside the scope of this work.
