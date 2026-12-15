# G05.3 — Finite reference exploration and independent closure verification

2026-12-15 | Supplemental research on main | Stage1 read-only | MDP-HOLD-001 unchanged.

## 1. Scope and implementation
Baseline 0c377ecfc7a6eb85190f1fd66b3e6ab40f4acda0, stage1 88bbb34508afb201f8fde833d2161620d8e5da65. 13 pinned files retrieved as bytes and Git blob identities recomputed using G05.2 hash functions; full SHA256 and lengths in receipt. G05.2 actual exported load/makeRequest/admit/buildSnapshot/sealEvidence/inspectEvidence functions executed, with exact prior historical and modern request/snapshot digests matched. To access private canonical/byte helpers in V8 and runner, a local module wrapper appends exports to the pinned source in memory; no prior source changed. Pin checked by connector before loading hash helper, all bytes checked afterward; Node wrapper checks with crypto before loading. No native JVM, production execution or original archive replay.

Producer performs bounded BFS directly on compact coordinate successors from pinned G04.4, not a slice of a precomputed full exploration. At boundary k expand rank < k and stop without inspecting frontier successors. No expected counts, frozen edge list or reference answer used by producer; request and snapshot identity passed separately. Checker uses G04.3 graph incidence candidates and rewrite witnesses to reconstruct targets by graph projection, separately from coordinate successors. Historical deletion explicitly blocked by unmatched nr value edge under inherited historical strict dangling semantics; modern structural dangling uses scoped G04.3 candidate semantics. Checker validates reconstructed target graph against compact target graph invariant. These are separate algorithms on shared scoped grammar assumptions, not independent compilation or native certification. Historical witness reconstruction only supports scoped compact occurrence projection, not historical native direct/quotient witness extraction.

## 2. Certificate contract
Separate computation envelope binds exact G05.2 request and snapshot digests, fixture attempt and expansion bound, root, discovered and expanded states, full binding rows, shortest ranks and parent occurrences, local valuations, artificial completion and claimed status. G05.2 input evidence remains NOT_RUN; new computation receipt is separate. Checker verifies all recorded state reachability, exact expansion boundary, full outgoing occurrence multiset for expanded states, unique rows, parent/rank evidence, local truth, completion only at expanded states with no transformer successors; closed iff no frontier. Only after these checks compare with frozen reference projection. Verify all recorded local valuations; absent evaluation does not become false. Closure of transformation relation and completeness of valuation evidence distinct. No producer invocation in checker. The checker caches graph-derived results within one trusted test exercise, not a cross-run cache authority. It computes graph oracle results for all discovered states, including frontier states, but does not count the latter as expanded or use their unreported successors to assert closure. Trusted fixture/request/attempt supplied by harness; no authenticated execution provenance, hostile input security or runtime freshness claim.

## 3. Executed finite reference campaign
20 bounded executions (17 modern boundaries 0–16 and historical 0,15,16). 1321 distinct model-scoped state graphs examined by checker. Exact historical closed 240 states/806 occurrences/1 transformer deadlock; modern 1081/3816/33. Two full closures agree with frozen exact state and action sets. All bounded certificates independently checked against graph-incidence successors for expanded states and scoped valuations.

| Modern boundary | Discovered | Expanded | Occurrences | Frontier | Leader exists | No twoLeaders |
|---:|---:|---:|---:|---:|---|---|
| 0 | 1 | 0 | 0 | 1 | UNKNOWN | UNKNOWN |
| 1 | 9 | 1 | 8 | 8 | UNKNOWN | UNKNOWN |
| 2 | 36 | 9 | 60 | 27 | UNKNOWN | UNKNOWN |
| 3 | 90 | 36 | 201 | 54 | UNKNOWN | UNKNOWN |
| 4 | 170 | 90 | 442 | 80 | UNKNOWN | UNKNOWN |
| 5 | 281 | 170 | 790 | 111 | TRUE | UNKNOWN |
| 6 | 409 | 281 | 1254 | 128 | TRUE | UNKNOWN |
| 7 | 547 | 409 | 1760 | 138 | TRUE | UNKNOWN |
| 8 | 684 | 547 | 2281 | 137 | TRUE | UNKNOWN |
| 9 | 807 | 684 | 2751 | 123 | TRUE | UNKNOWN |
| 10 | 913 | 807 | 3145 | 106 | TRUE | UNKNOWN |
| 11 | 989 | 913 | 3433 | 76 | TRUE | UNKNOWN |
| 12 | 1041 | 989 | 3628 | 52 | TRUE | UNKNOWN |
| 13 | 1069 | 1041 | 3745 | 28 | TRUE | UNKNOWN |
| 14 | 1079 | 1069 | 3798 | 10 | TRUE | UNKNOWN |
| 15 | 1081 | 1079 | 3813 | 2 | TRUE | UNKNOWN |
| 16 | 1081 | 1081 | 3816 | 0 | TRUE | TRUE |

Missing occurrences at depth 15 all target existing states:
- 234|1|4444 | del-proc | 2,3,4 | 24|1|4444
- 1234|1|4444 | del-proc | 1,2,3 | 134|1|4444
- 1234|1|4444 | del-proc | 2,3,4 | 124|1|4444

No twoLeaders remains UNKNOWN at depth 15, TRUE at closed depth 16 with complete valuations. Missing one local valuation on closed relation gives UNKNOWN. Leader existence UNKNOWN at boundary 4 and TRUE at boundary 5 via verified positive reachable state. No blanket temporal inference. 17 negative controls rejected exactly; 5 positive discriminators passed. Source/payload detachment tested by serializing before caller mutation; no runtime concurrency or atomic capture. Repeat deterministic same fixture attempt, not freshness or authenticated replay.

## 4. Research-local findings
G05.3-L01: complete discovery and closure can diverge in actual bounded exploration, not merely in a truncated completed dataset. Evidence for every expanded state's outgoing occurrences is required, including edges to already discovered states.
G05.3-L02: the mathematical checker can reconstruct graph effects and independently project them to semantic targets rather than consulting the producer's compact successor enumeration. Shared carrier/grammar assumptions remain a common dependency; conditional correctness does not qualify generic rewrite or native morphism extraction.
G05.3-L03: request/snapshot digest equality and attempt identifier are consistency obligations, not execution authentication. This vertical slice uses synthetic fixture attempts and a trusted harness. Closure and local truth coverage remain orthogonal.

## 5. Limits and disposition
A05–A06 PASS_SCOPED_REFERENCE; A04 remains detachment-only. No CTL computation yet (G05.4), no runtime timeout/cancellation/freshness testing (G05.5). V8 actually executed function bodies; standalone Node runner and separately serialized producer/checker module files not executed as Node processes. Producer/checker source functions exactly serialized from executed functions; new source files not independently byte-hashed after commit. Initial authority comparison failed because canonical JSON reordered object keys; corrected field-value equality, no writes before failure. The evidence receipt retains that failure. No stage1, production, workflow, timeout or official OI change. Existing readiness blockers retained. Research authority only.

[Producer](g053-reference-producer.js), [checker](g053-independent-closure-checker.js), [runner](g053-closure-vertical-slice.js), [receipt](g053-closure-vertical-slice-receipt.json).

Disposition PASS_SCOPED_FINITE_REFERENCE_CLOSURE_VERTICAL_SLICE. Next G05.4 scoped CTL operation and independent exact set verification.
