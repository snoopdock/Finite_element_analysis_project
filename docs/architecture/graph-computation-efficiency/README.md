# Graph Computation Efficiency programme

GCE studies how much work one graph operation causes across consumers, storage, verification and native libraries. The goal is to make local work scale with the information requested while preserving graph identity, evidence and publication rules.

**Assessment closed.** [Decision and C09 handoff](../../audit-engine/AE-46-S1.74-GCE-Assessment-Closure.md). Retain ordinary production routes. [Public boundary](boundary-protocol.md), [lifecycle and costs](lifecycle-protocol.md), [consumers and worker recovery](consumer-protocol.md). No activation.

- [GCE.1 findings and evidence boundaries](../../audit-engine/AE-46-S1.63-GCE1-Cross-Engine-Census.md)
- [Literature, design choices and limitations](literature.md)
- [Reproducible protocol and executable probe](protocol.md)
- [Machine-readable local measurements and lineage](../../audit-engine/AE-46-S1.63-GCE1-Cross-Engine-Census.json)

## Scope and ownership

The neutral Graph Engine owns representation invariants and computational primitives. Consumers own domain meaning, acceptable evidence, invalidation policy and publication decisions. Backends own representation-specific translation. Preserve the existing public service interface while assessing changes. Select libraries by operation and evidence requirements. No global performance ranking is implied.

Reuse the [graph evolution foundation](../G3.2.0_graph_evolution_foundation.md) and [incremental re-verification design](../G3.2.1_incremental_reverification_architecture.md). Existing audit snapshots, dependency profiles and invalidation records remain audit-owned. Before extracting anything, compare their contracts to the neutral graph model. A sorted historical snapshot, a live mutable graph and an ordered traversal witness serve different purposes.

## Seven finite milestones

| Stage | Work and deliverable | Exit evidence |
|---|---|---|
| GCE.1 | Inventory static candidates, profile construction, setup and public queries, distinguish direct measurements from projected risks. | Reconcile the pinned Python population, repeated route probes and manual validation. Publish all exclusions and record unresolved costs. |
| GCE.2 | Prototype ID and bidirectional occurrence indexes on an isolated representation. Retain ordered records. | Differential construction, retrieval, traversal and evidence tests. Reject duplicates and missing endpoints. Count lookup work and storage across increasing graph sizes. |
| GCE.3 | Reconcile ownership with existing snapshots. Specify immutable inputs, alias handling, version lifetime and safe fallback. | Prove separation with nested mutations, Boolean versus integer values, signed zero, ordering, unvisited edits and failed construction. Test version retention and cleanup. |
| GCE.4 | Bind multiple walks to one protected session. Reuse verified indexes and independent reference products where justified. | Compare single and multiple seeds, individual paths, evidence order, shared budgets, truncation, exceptions and publication. Measure session construction separately. |
| GCE.5 | Qualify NetworkX, SciPy, igraph, graph-tool and SNAP independently. | Actual native calls, projection equivalence and corruption controls per adapter. Record worker restarts, messages, bytes and memory. No simulated credit. |
| GCE.6 | Evaluate version deltas and conservative invalidation against full reconstruction. | Compare insertions, deletions, metadata and relationship changes, dependency drift, stale versions and uncertain update history. Require safe rebuild on uncertainty. |
| GCE.7 | Repeat on independent runners and representative source graphs. Decide adoption per mechanism. | Reconcile correctness, operation counts, elapsed time, memory, fallbacks and rollback. Publish accept, defer or reject decisions with evidence. |

The experimental programme is complete. A failed gate returns to that stage for correction. No subsequent stage inherits performance credit from an earlier fixture. The existing 600-second campaign bound and separate 480-second robustness indicator remain unchanged.

## Principles for future experiments

1. Preserve exact semantic output, directional traversal, self-loops, parallel edge occurrences, deterministic evidence order, query rejection and source stability. Measure the cost of the independent reference path without removing it.
2. Require exclusive ownership or enforceable immutable state before reusing a verification decision. An identity, version counter or read-only facade over aliased mutable data is insufficient. Retain comprehensive checks for untrusted inputs, stale projections and uncertain mutation history.
3. Separate construction, projection, warm reuse, invalidation and publication. For a graph of content size S, K neighborhood reads and W walks, repeated linear verification can contribute order K × S or W × S. This model excludes sorting, native conversion, transport and output size. Constant guard counts can still mask expensive scans.
4. Validate alternative representations against a separately constructed oracle. Preserve the conservative route and a rollback path. Never convert an incomplete impact result into a completeness claim.

NX3 confirmed a candidate on a frozen workload. GCE does not authorize its adoption, reopen bounded P10 acceptance or close C09. Keep OI-10 and OI-12 visible until their own evidence is reconciled.
