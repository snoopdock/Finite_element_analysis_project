# AE-32C M7.5.40 — Initial Structural Examination of the Graph Backend Layer

## Status and scope

This is a source-level examination of the graph backend layer on `stage1/section-uuids`. It is not a completed native-library compatibility audit and does not claim that all optional libraries were executed in their real binary environments.

The review focuses on whether the declared adapter contract, concrete adapters, backend selection, and query execution path agree structurally.

## Current execution architecture observed

The inspected path is:

1. `SemanticGraph` is the canonical in-memory graph.
2. `BackendCapabilityRegistry` advertises backend availability and capability metadata.
3. `BackendSelectionPolicy` selects a backend satisfying requested capability values.
4. `BackendFactory` lazily imports and constructs the selected adapter.
5. `BackendPipeline` wraps the adapter in a `BackendExecutionResult` with provenance and a loss assessment.
6. `NativeAdapterGraphTraversalEngine` constructs a native projection and uses the selected backend's adjacency operation for query-time traversal, with optional per-query parity comparison against `GraphTraversalEngine`.

Relevant source:
- `audit_engine/semantic_audit/graph/backend/adapter_interface.py`
- `audit_engine/semantic_audit/graph/backend/capability_registry.py`
- `audit_engine/semantic_audit/graph/backend/backend_selector.py`
- `audit_engine/semantic_audit/graph/backend/backend_factory.py`
- `audit_engine/semantic_audit/graph/backend/backend_pipeline.py`
- `audit_engine/semantic_audit/graph/backend/adapter_traversal.py`
- `audit_engine/semantic_audit/graph/backend/optional_backend_support.py`

## Finding 1 — Two adapter protocols currently coexist

The abstract `SemanticGraphAdapter` declares:
- `iter_native_nodes() -> NativeNodeRecord`
- `iter_native_edge_occurrences() -> NativeEdgeOccurrence`
- `iter_adjacent_edge_occurrences(node_id, direction) -> NativeEdgeOccurrence`

However, the non-NetworkX traversal engine currently consumes:
- `iter_native_nodes()` returning dictionaries;
- `iter_native_edges()` returning dictionaries;
- `iter_adjacent_edge_occurrences()` returning typed `NativeEdgeOccurrence` records.

The concrete SciPy, igraph, graph-tool, and SNAP implementations expose the dictionary-shaped full-projection methods under the older `iter_native_edges` name. The traversal engine calls that older method directly. The newer abstract interface's `iter_native_edge_occurrences` method is not the full-projection method used by that engine.

This is API drift, not by itself proof that the current traversal path fails. The current engine and adapters agree with each other through the older dictionary protocol, while the abstract interface describes a newer typed protocol. The repository therefore has two competing descriptions of the adapter contract.

**Consequence:** a new adapter author can satisfy the abstract interface and still fail when passed to `NativeAdapterGraphTraversalEngine`, or implement the older engine protocol while appearing incomplete under the abstract interface. This makes backend conformance harder to reason about and weakens substitutability.

**Recommended correction:** select one full-projection contract and migrate the interface, all adapters, traversal engine, and tests together. Prefer typed records consistently, or explicitly version and name separate projection-audit and query-adjacency protocols. Do not silently support both indefinitely.

## Finding 2 — Capability metadata is not conformance evidence

The registry explicitly separates:
- implementation presence;
- module discoverability;
- API compatibility;
- structural conformance;
- native adjacency conformance;
- repository conformance;
- production approval.

For the built-in registry, several states are initialized as `not_run`, and the registry comments correctly state that capability declarations are not acceptance evidence.

This is a good architectural distinction. The next step is to ensure selection policy does not interpret a claimed capability as proof of tested behavior. The selection layer should distinguish a backend that is technically available from one whose required operation has passed the relevant conformance suite.

## Finding 3 — Native query behavior is meaningfully tested, but test evidence has different strengths

Existing suites include:
- `tests/semantic_graph/test_e83_multi_backend_traversal.py`
- `tests/semantic_graph/test_e85_native_backend_conformance.py`
- `tests/semantic_graph/test_gb01_optional_native_backends.py`
- `tests/semantic_graph/test_m1_adapter_protocol_networkx.py`
- `tests/semantic_graph/test_snap_worker_adapter.py`

The E.8.3 suite builds fake igraph, graph-tool, and SNAP modules and exercises the selected query path, parallel edges, self-loops, directionality, and parity with the Python reference traversal. It also contains conditional real-library repository-conformance tests for installed graph-tool and igraph environments.

The GB.01 suite uses fake native objects to test projection construction, identity mapping, metadata, loss reporting, optional import behavior, and error paths.

These are valuable tests of adapter logic and the engine's use of native APIs. They must not be conflated with binary/API compatibility of the actual installed library. The test module itself states that fake native modules do not certify binary compatibility.

The next conformance layer should report per backend:
- fake-object contract tests;
- real import/version/API smoke;
- real native projection round-trip;
- real native adjacency query;
- parity against the canonical Python traversal;
- repository-fixture follow-through;
- unsupported features and data-loss boundaries.

A backend should be marked as validated only for the layers actually exercised.

## Finding 4 — The backends are computation alternatives, not a ranking contest

The current architecture allows explicit backend selection and capability-based selection. Future work should preserve the project's intended semantics: NetworkX, SciPy, igraph, graph-tool, and SNAP are options for different computational needs. The engine should select a backend because the problem's required operations and data model fit it, not because a generic benchmark declares one library the winner.

Performance may be recorded as an operational characteristic, but it must not determine scientific suitability or replace capability and correctness checks.

## Finding 5 — The current backend layer validates graph projection, not scientific correctness

The native traversal engine compares backend traversal results with the canonical Python traversal. This establishes parity for the declared graph-query semantics and the exercised inputs.

It does not establish that:
- the canonical graph accurately represents the source repository;
- extracted call/dependency/data-flow edges are true;
- the graph contains all relevant relationships;
- a graph finding is behaviorally true at runtime;
- a scientific or numerical implementation satisfies its governing equations or physical assumptions.

These are separate validation layers. Backend parity is necessary for substitutable computation, but it is not evidence that the underlying repository model is scientifically correct.

## Immediate next work

1. Reconcile the adapter protocol drift before adding more backends or backend features.
2. Trace the graph construction path from repository source files to canonical `SemanticGraph` nodes and edges.
3. Identify the extractor(s), relation taxonomy, and evidence attached to each edge.
4. Determine which graph relations are AST-derived, import-derived, statically inferred, dynamically observed, manually supplied, or unknown.
5. Trace a representative source-code relation end-to-end: source location → extraction → graph record → query → finding/evidence.
6. Extend tests from backend parity to source-to-graph semantic validity and known-positive/known-negative repository fixtures.

## Acceptance criteria for protocol reconciliation

- One documented full-projection protocol is used consistently.
- Every supported adapter implements the same required methods and record types.
- Tests fail when an adapter omits a required method or returns the wrong record type.
- Parallel edges, self-loops, directionality, isolated nodes, attributes, and metadata remain preserved or explicitly reported as transformed/lost.
- Native adjacency counters demonstrate that the selected backend operation is actually called.
- The canonical Python traversal remains the reference oracle for graph traversal semantics.
- Real-library validation is reported separately from fake-object tests.

## Evidence limitations

This review inspected source files and test definitions through the GitHub repository interface. It did not execute Python tests or install/import the optional native libraries in this session. No claim is made here that the identified protocol drift causes a currently failing test or that any particular optional backend fails at runtime.

## Repository state

- Branch: `stage1/section-uuids`.
- This report is an analysis artifact; no graph-engine runtime behavior was changed.
- The repository-local development checkpoint remains at `audit_engine/decision_ledger/checkpoints/000001.json`.
- `main` is not a target of this work.
