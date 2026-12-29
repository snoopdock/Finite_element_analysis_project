# Research basis and decision record

This targeted review informs design and measurement. ScholarGPT discovery was followed by checks against the original publications. The scope covers read stability, representation reuse, adjacency access and experimental design. This is a selective review. No external timing is a target for this implementation.

## Principles adopted for investigation

### R1 — Aspen and persistent graph snapshots

Laxman Dhulipala, Guy E. Blelloch and Julian Shun (2019). [Low-Latency Graph Streaming Using Compressed Purely-Functional Trees](https://doi.org/10.1145/3314221.3314598), PLDI. [Author manuscript](https://arxiv.org/abs/1904.08380).

Aspen uses persistent trees to support stable snapshots while graph updates proceed. GCE.3 adopts stable reader views as a design requirement. GCE.6 will test whether unchanged regions can be shared safely. A candidate fails if a subsequent write changes results visible through an older view. Measure retained memory and reclamation cost. Adopting compressed trees or assuming Python objects have persistent semantics would require separate evidence.

### R2 — LLAMA and multiversioned adjacency

Peter Macko, Virendra J. Marathe, Daniel W. Margo and Margo I. Seltzer (2015). [LLAMA: Efficient Graph Analytics Using Large Multiversioned Arrays](https://doi.org/10.1109/ICDE.2015.7113298), ICDE. [Paper](https://www.seltzer.com/assets/publications/LLAMA.pdf).

LLAMA combines compact adjacency with multiversioned array snapshots. GCE.2 will assess compact incoming and outgoing indexes. GCE.6 will compare a validated base plus updates against a complete rebuild. Count update amplification, reads across versions, retained bytes and consolidation cost. A sparse matrix alone cannot recover the payloads and occurrence identities of parallel semantic edges.

### R3 — LiveGraph and the cost of neighborhood reads

Xiaowei Zhu, Guanyu Feng, Marco Serafini, Xiaosong Ma, Jiping Yu, Lei Xie, Ashraf Aboulnaga and Wenguang Chen (2020). [LiveGraph: A Transactional Graph Storage System with Purely Sequential Adjacency List Scans](https://doi.org/10.14778/3384345.3384351), PVLDB 13(7). [Paper](https://www.vldb.org/pvldb/vol13/p1020-zhu.pdf).

LiveGraph studies consistent analytical reads with transactional updates and sequential adjacency access. GCE.1 separates local lookups from whole-graph materialization. GCE.4–5 will measure those costs under stable read sessions. The current synchronous candidate establishes no general concurrent-write guarantee. A multi-version transaction manager is outside the present decision.

### R4 — Experimental variation

Tomas Kalibera and Richard Jones (2013). [Rigorous Benchmarking in Reasonable Time](https://doi.org/10.1145/2464157.2464160), ISMM. [Publication record](https://kar.kent.ac.uk/33611/).

Their methodology distinguishes sources of variation across repetition levels. GCE.1 separates call profiling from elapsed-time trials and retains each sample. Three trials in one process are pilot measurements. Before an adoption claim, estimate within-process and between-runner variation, predeclare the relevant effect size, balance execution order and plan independent repetitions and uncertainty intervals. Two NX3 runs support the specified deadline on those runs only.

## Repository-specific recommendations

The following proposals are engineering judgments derived from repository behaviour. The papers do not prescribe these interfaces, thresholds or acceptance rules.

| Component | Existing mechanism and primary reference | Proposed experiment and safeguard |
|---|---|---|
| Neutral model | [SemanticGraph](../../../graph_engine/model/semantic_graph.py) uses ordered lists. | Compare a validated ID index with the linear oracle. Retain duplicate rejection, order and invalidation on mutation. |
| Audit snapshots | [Snapshot capture](../../../audit_engine/semantic_audit/evolution/snapshots.py) sorts records. [Freeze](../../../audit_engine/semantic_audit/evolution/_freeze.py) normalizes mapping keys and containers. | Check differences from [ordered witnesses](../../../graph_engine/model/snapshot_integrity.py) before reuse. Audit snapshots cannot silently replace ordered integrity witnesses. |
| NetworkX | [MultiDiGraph](https://networkx.org/documentation/stable/reference/classes/multidigraph.html) and [freeze](https://networkx.org/documentation/stable/reference/generated/networkx.classes.function.freeze.html) | Preserve keyed local access. Protect nested attributes separately. Keep the NX2 candidate isolated until ownership and publication tests pass. |
| SciPy | [CSR](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csr_matrix.html) and [CSC](https://docs.scipy.org/doc/scipy/reference/generated/scipy.sparse.csc_matrix.html) | Test validating both orientations at projection construction, then reusing protected arrays and occurrence tables. Reject changes through writable aliases. |
| igraph | [Incident edges](https://python.igraph.org/en/latest/analysis.html) | Measure native incident IDs and Python payload copies. Check mappings after vertex or edge renumbering. |
| graph-tool | [Graph edge access](https://graph-tool.skewed.de/static/docs/stable/autosummary/graph_tool.Graph.html) | Compare iterators and bulk arrays with occurrence property maps. Invalidate shared views after mutation. |
| SNAP | [SNAP graph classes](https://snap.stanford.edu/snappy/doc/reference/graphs.html) and [worker](../../../tools/snap_worker.py) | Separate worker and in-process routes. Measure paged audits, local edge-ID retrieval, bytes and restart handling. Never trust a worker version identifier alone. |

Preserve the current [artifact dependency index](../../../audit_engine/semantic_audit/evolution/impact.py) for audit invalidation. It relates audit artifacts and has a different identity domain from a vertex adjacency index. Evaluate multi-source traversal only after independently reproducing per-seed paths, budgets and evidence.
