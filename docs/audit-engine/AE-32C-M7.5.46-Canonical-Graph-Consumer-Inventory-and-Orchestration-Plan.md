# M7.5.46 — Canonical graph consumer inventory and orchestration plan

**Branch:** `stage1/section-uuids`  
**Status:** source inventory and two-phase orchestration passed exact-source CI; 7 orchestration/end-to-end tests passed  
**Scope:** software/execution graph semantics only

## 1. Purpose

M7.5.42u/v and M7.5.43 provide typed-observation projection, independent delta verification, v2 child snapshot identity and finding-ledger rebinding. M7.5.44 adds an opt-in AE-32B installation boundary. M7.5.45 carries v2 lineage through the AE-32C investigator.

Before declaring graph unification complete, the remaining runtime graph consumers and the orchestration boundary must be explicit. This is a bounded source-level inventory, not a proof against dynamic imports or reflection.

## 2. Canonical graph substrate

- In-memory graph model: `audit_engine/semantic_audit/core/semantic_graph.py` (`SemanticGraph`, typed nodes and edges).
- Canonical graph serialization: `audit_engine/semantic_audit/ae32c/graph_canonicalization.py`.
- Graph service facade: `audit_engine/semantic_audit/graph/service.py`.
- Query/traversal engine and backend adapters: `audit_engine/semantic_audit/graph/analysis/`.
- Graph fingerprint implementation: `audit_engine/semantic_audit/graph/analysis/identity.py`.

No second graph data model was introduced by M7.5.42u/v or M7.5.43.

## 3. Consumer classification

| Component | Current role | Classification |
|---|---|---|
| `ae32b/evidence_tools.py` | Builds the operational `SemanticGraph`, computes fingerprint, constructs `SemanticGraphAnalysisService`, exposes graph tools | Primary runtime graph producer and query surface |
| `ae32c/investigator.py` | Calls evidence tools, verifies source/graph/v2 provenance, records graph-to-source follow-through | Downstream graph-tool consumer |
| `ae32c/typed_observation_projection.py` | Creates detached typed-observation additions | Projection producer |
| `ae32c/typed_observation_projection_verifier.py` | Independently reconstructs and verifies graph delta | Projection verifier |
| `ae32c/graph_snapshot_v2.py` | Builds v2 child identity and rebinds findings | Snapshot/ledger producer |
| `ae32c/graph_snapshot_v2_verifier.py` | Independently verifies v2 manifest and ledger lineage | Snapshot/ledger verifier |
| `ae32c/rule_contracts.py`, `publication.py`, `trusted_artifact.py` | Bind rule, publication and trust records to graph snapshot IDs | Snapshot identity consumers; not graph traversal clients |
| `ae32a/audit.py` | Static source/workflow architecture scanner | Static auditor; not an operational graph-service client in the inspected stage1 source |
| `graph/analysis/*` | Implements generic query, traversal, path, impact and structural operations | Canonical graph service internals |

The current source inventory identifies AE-32B as the primary runtime graph construction/query surface. AE-32C is the typed-evidence projection and snapshot-assurance layer. The AE-32C investigator is a downstream consumer; it does not construct a second graph.

## 4. Operational status

- Default AE-32B construction still uses the original `_build_graph()` path and initializes the graph service without M7.5 projection.
- Verified v2 installation is explicit and opt-in. It requires deferred service initialization and a complete set of source-bound projection/snapshot inputs.
- The integration point verifies before graph replacement, fingerprinting and service construction.
- The investigator can query a projected `EvidenceObservation`, follow the surfaced source path with a hash-checked read, and retain v2 lineage in the final report.
- No v1 snapshot or finding ledger is mutated.
- No default activation, persistence, publication, repair or semantic acceptance is enabled.

## 5. Remaining orchestration gap

The current installation method is deliberately low-level. A caller must still assemble the v1 base manifest, assurance claim, rule-coverage plan, coverage assessments, extractor inventory, execution report, typed-observation bundle, envelope, projection and v2 manifest.

The two-phase adapter is now implemented in `audit_engine/semantic_audit/ae32c/ae32b_projection_orchestrator.py`. Its preparation phase binds the claim/rule selection to the exact deferred AE-32B graph; its installation phase requires an explicit coverage manifest before deriving typed evidence, projecting, verifying and installing. The sequence is:

1. require an already deferred AE-32B `RepositoryEvidenceTools` instance;
2. accept the immutable source manifest and Git-object source reader;
3. accept an explicit assurance claim and explicit rule IDs;
4. accept explicit scope exclusions and complete obligation assessments (no inferred acceptance);
5. build and verify the v1 base graph snapshot against the exact AE-32B graph and report;
6. derive extractor inventory and execution report from the immutable source reader;
7. derive the typed-observation bundle and projection-input envelope;
8. project and independently verify the graph delta;
9. build the v2 child snapshot and rebound finding ledger;
10. call the AE-32B verified installation boundary, which re-verifies before publishing the graph service.

The adapter must not choose claims/rules, silently resolve unknown obligations, invent scope exclusions, or mutate the source denominator. It must return a deterministic installation dossier linking source, v1 parent, projection, verifier, v2 child, ledger rebind and final graph fingerprint. Exact-source CI passed in [run 46357303941](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/46357303941), on commit `e04ad8b86c27733f6a417b5cbe707e19ae6b79e4`; the 7-test suite includes an end-to-end orchestrator-to-investigator graph query and source-read follow-through. See `AE-32C-M7.5.46-Validation-Record-46357303941.md`.

## 6. Required orchestration tests

- rejects non-deferred or already initialized AE-32B instances;
- rejects missing/invalid source reader, claim, rule IDs, exclusions or obligation assessments;
- proves v1 base manifest binds to the exact AE-32B graph;
- proves source reader, inventory and execution report bind to the same immutable source snapshot;
- proves the complete pipeline is deterministic;
- proves failed projection or v2 verification leaves AE-32B base graph and service state untouched;
- proves successful installation exposes typed nodes through graph queries and hash-checked source follow-through;
- proves the returned dossier matches AE-32B provenance and investigator report;
- preserves v1 construction and default behavior;
- introduces no source writes or repository code execution.

## 7. Backend selection

Graph libraries remain alternative computation backends selected by relevance to the audit/query problem. They are not performance competitors. The canonical graph model and backend-neutral query contract remain stable; backend parity is a separate requirement from graph substrate unification.

## 8. Scientific and authority boundary

This inventory/orchestration plan concerns repository software and execution semantics only. It does not validate FEM equations, physical assumptions, discretization, numerical convergence, solver correctness, or literature claims. Structural observations do not establish proposition truth or semantic acceptance.
