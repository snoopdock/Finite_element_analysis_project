# G02.2 — Historical grammar admission: hosted qualification result

2026-12-14 | Separate GROOVE research on main; MDP-HOLD-001 unchanged, no canonical candidate qualification, production integration or stage1 write.

## Run and evidence

[Run 49197563747 / job 151347113276](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49197563747/job/151347113276), attempt 1, all ten reported job steps successful, native exit 0. Dispatched main head d7abebaf52244508124e0a18755515df196fc66b is one commit ahead of C04 b00102977cdffb0edac6a34afbabd127e7b8165a; comparison shows only 11 generated branch-graphify-results files changed. Exact dispatched HistoricalAdmission.java ff4188265ce8bc09a023ce3995c25272c77fa346, HistoricalNacDiagnostic.java 66ee2ccc8285fb75c4404ce367d4d2ea640e2ced and admit.py 149de2b439d7317461b5f5dde22b9d38d8d1b30e match C04 implementation. Complete job logs inspected, JSON receipt parsed, selected native lines preserved in sibling [receipt](GROOVE-G02.2-hosted-receipt.json). Artifact ID 16711495428, 25606 bytes, SHA-256 7c3a22cc4dddc2b57384cc602288d18c9dd1df318d5136acfbb6e28a18d724d4 reported by GitHub API and upload log. Artifact ZIP bytes not independently downloaded/rehashed.

GROOVE 5.7.0 / Java 1.8.0_514, ubuntu24 image 20261129.29.1. Exact pinned binary (32988998 bytes) downloaded successfully from first SourceForge endpoint, original grammar (8139 bytes) from pinned upstream raw GitHub URL. Both fingerprints accepted. Eight C01 offline tests passed (0.002s). Runtime requalification, Java compilation, original grammar parsing and before/after grammar integrity passed. Final receipt PASS_SCOPED_HISTORICAL_ADMISSION, profile original-grammar-configured-algebra-strict-dangling-C04, stage COMPLETE, checks 696, applications 65/200, initial GTS matches 4. Check counter includes repeated value-algebra assertions, not 696 independent scenarios. Native budget 180s and 1024 MiB heap unchanged.

## Algebra-boundary resolution

| Path on graph holding message 2 | Admitted creation deltas |
|---|---|
| reused symbolic direct | P1:M1, P2:M2, P3:M3, P4:M4 |
| fresh symbolic direct | same four |
| direct on GTS host | P1:M1, P3:M3, P4:M4 |
| native GTS | same three |
| converted original symbolic held graph | same three |
| configured-algebra direct | same three |

C03 negative controls reproduced, C04_ALGEBRA_BOUNDARY_PASS observed. Original resource TERM, effective DEFAULT, conversion via clone(family), fixed graph, value-family checks nonvacuous. Same held graph before and after conversion has identical semantic projection but different admissible matches. Original resource snapshot preserved. Supports C04 explanation: our earlier direct-rule probe omitted executable algebra preparation. The original NAC was not absent and tested native GTS did not admit duplicates. Not a proof of universal uniqueness or an upstream engine defect. Forwarding message 2 to process 3 still excludes creation at P2 (three matches), evidence for global rather than owner-local negative condition. Full guard semantics and closure remain future obligations.

## Native dangling and behavior

| Scenario | Raw | Admitted | Obstruction |
|---|---:|---:|---|
| initial del-proc | 4 | 0 | nr per candidate |
| held message del-proc | 4 | 0 | nr; holder additionally has |
| synthetic two-process del-proc | 2 | 0 | nr; same preserved predecessor/successor |
| synthetic discard2 | 1 | 0 | nr of erased Msg |

All on configured algebra (jint in actual obstruction logs), all native Rule.isValidPatternMap rejected. Synthetic fixtures NOT reachable-state claims. Raw alias accepted at match level, denied at transformation level. Four initial GTS matches all create-msg with different process numbers, exact projected outcomes agree with direct rule census.

Positive direct traces on configured host: create2 → forward to3 → forward to4 → discard at successor1 restores initial projected graph; create1 → forward to2 → to3 → to4 → leader at1 yields P1 leader, removes M1 and incoming next P4→P1, hasLeader=1/twoLeaders=0/hasMsg=0. These are native direct-rule traces and projected equality, not full GTS cycle or temporal verdict. Synthetic discard2 prepared by adding incoming edge to leader in fresh fixture, actual rule application prohibited. Original hosts preserved as checked by probe. No JUnit added; no missing class failure in this scoped run.

## Disposition and next gate

G02.2 achieved within original scoped protocol as corrected by C01–C04. Retain all failed-run evidence and G01 1020/1080 conditional reference models. No exact native equivalence for those models; both allowed process deletion. No historical development-build identity, exhaustive reachability, full dependency closure, graph identity/provenance equivalence, or CTL/LTL qualification. The successful run covers stable 5.7.0 only, not originating 5.7.0+ or 8.0.0. No official MF/OI allocation; this is research-local evidence.

G02.3 preparation: derive and test a new attributed strict-dangling reference profile rather than edit G01. Candidate finite-carrier invariant: exactly four fixed Proc IDs with nr, fixed counter=4, at most one Msg per nr in 1..4 and one owner per message, each process has one of two flags, next edges are subset of four original ring edges. Justify inductively over actual active transformers, including disabled add-proc, first-proc counter guard, blocked del-proc/discard2, global creation NAC, forwarding and leader effects. If established, coarse projected carrier bound 2^4 * 2^4 * 5^4 = 160000 (not predicted reachable count); native control/stack, value nodes, isomorphism quotient and transition multiplicity require separate mapping and verification. Do not equate bound with proof of native closure. GTS getMatches also exposes hasMsg in held-message state (observed C03 and C04); query observations/self-loop semantics must be classified, not silently counted as transformers or discarded. Next campaign should use bounded native GTS exploration, explicit frontier/closure receipt, rule-labelled transitions with source/target and independent projection including multiset checks, configured-algebra assertion, graph/property invariants and fail closed at budget. No temporal conclusions on incomplete frontier. G02.3 not implemented/dispatched in this review. MDP remains suspended.
