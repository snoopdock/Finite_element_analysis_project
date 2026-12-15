# G05.4 — Scoped CTL vertical slice and independent certificates

2026-12-15 | Supplemental research on main | Stage1 read-only | MDP-HOLD-001 unchanged.

## 1. Scope and input chain
Baseline 27fd62af584c5f650fe1587399b2aaae3f545aa6; committed code checkpoint 38d0754975ae471081d27fd13e332e38ba80544c; stage1 commencement 1d901d468da03c3b1a74b9729bc2dc4df8cb3ca6. Only modern CTL-03/T, AF hasLeader, reference route and no fairness restriction. All 18 prior source inputs plus the new committed CTL module retrieved as bytes, Git blob SHA1 recomputed and SHA256 recorded. Reuse actual pinned G05.2 request admission and detached snapshots and G05.3 closure producer/checker. Recomputed the full modern closure at expansion boundary 16 and independently verified it against graph-incidence witnesses; exact certificate digest agrees with G05.3. No new native runs, binary validation or production dispatcher.

Request e24faf225d74d04b78c4ce3eddf92015bdeab059641a16632f23bfca316d431d; snapshot 886d5560453aa84f3d7c1b57ca1f2c25612917f35cdcc369cc9c0abc886fabe7; closure request edccd515261cd1fa3e05b3e3d51880eeaffeed1f81b07f9da345446de04cd39b; closure certificate 9804f96f3ed616d8f86fec2382636f7211168d706446daab3fdc1f9d6268c980. Separate closure and CTL attempt IDs; fixture identifiers, not authenticated runtime provenance. Input preparation rejects an open frontier, missing valuations, invalid completion and cross-model snapshot mismatch. Scope is trusted admitted fixture and harness; the prepared input is detached and recursively frozen. Producer and checker consume only the verified T relation; no observation loops. T consists of 3816 actual transformer rows and 33 artificial deadlock completion rows; 3837 distinct endpoint support pairs. Completion is not native execution.

## 2. Mathematical certificate
For total finite relation R and goal set G, AF G is the least fixed point of X -> G union {s: every R successor belongs to X}. Producer performs synchronous rounds from G, without access to expected answer. Rank 0 means goal; for every other included state, rank equals 1 + max rank of all successors (each successor must be included and strictly lower). This ensures every path reaches G within the rank bound. For each excluded state, submit one exact admissible occurrence leading to another excluded state. All excluded states are non-goal and the partition covers the complete carrier. In a finite total relation, iterating the selected successor gives a non-goal infinite path, hence AF is false there. Exact occurrence identity and role are checked, including synthetic completion. The checker verifies both certificate halves and independently recomputes AF via reverse predecessor worklist with counters for distinct successors. This establishes exact set identity, not merely cardinality. The independent fixed point and certificate checks use the same verified relation and valuation assumptions; not independent grammar compilation. Result reconciled against pinned G03.4b reference set S03 and G03.4e manifest after computation.

## 3. Executed results
| Quantity | Value |
|---|---:|
| States | 1081 |
| Goal states | 540 |
| Satisfaction set | 544 |
| Excluded set | 537 |
| Rank 0 | 540 |
| Rank 1 | 4 |
| Initial AF verdict | FALSE |
| Exact rank obligations | 544 |
| Exact complement witnesses | 537 |
| Rejected negative controls | 21 |
| Positive discriminators | 7 |

The four rank-one states: 1|0|1000, 2|0|0200, 3|0|0030, 4|0|0004.
Initial-state lasso, extracted by following checked complement witnesses (not optimized for shortest witness):
Prefix:
- 1234|0|0000 | create-msg | 1 | 1234|0|1000 | TRANSFORM
- 1234|0|1000 | create-msg | 2 | 1234|0|1200 | TRANSFORM
- 1234|0|1200 | create-msg | 3 | 1234|0|1230 | TRANSFORM
- 1234|0|1230 | create-msg | 4 | 1234|0|1234 | TRANSFORM
- 1234|0|1234 | forward | 1,1,2 | 1234|0|2234 | TRANSFORM
- 1234|0|2234 | del-proc | 4,1,2 | 234|0|2234 | TRANSFORM
Cycle:
- 234|0|2234 | forward | 2,1,3 | 234|0|3234 | TRANSFORM
- 234|0|3234 | forward | 3,1,4 | 234|0|4234 | TRANSFORM
- 234|0|4234 | forward | 4,1,2 | 234|0|2234 | TRANSFORM
Every recurrent state has no leader. No fairness assumption; no general LTL/product or native counterexample claim.

## 4. Controls and findings
- open closure despite full discovered carrier: insufficient closure
- closed relation missing valuation: insufficient valuations
- corrupt completion before CTL: completion evidence
- wrong model snapshot: closure model binding
- closure operation used as CTL: CTL scope
- wrong request digest: result binding
- wrong closure digest: result binding
- wrong closure attempt: result binding
- wrong temporal attempt: result binding
- wrong profile: result binding
- different formula: result scope
- partial execution: result scope
- native claim: result authority
- duplicate satisfaction member: set identity
- same-size substituted set: rank set correspondence
- incorrect rank on goal: goal rank
- nonminimal positive rank: decreasing rank
- missing complement record: partition coverage
- invalid complement binding: complement successor
- completion role substitution: complement successor
- wrong initial verdict: initial verdict
G05.4-L01: complete state discovery or a closed transformer relation without complete valuations is insufficient for this exact AF set contract. Do not silently substitute property-observation edges or infer deadlock completion from unexpanded states.
G05.4-L02: universal eventuality requires a two-sided certificate for exact set verification. Decreasing ranks prove membership; a non-goal successor-closed complement with exact occurrences proves nonmembership. Correct cardinality, verdict or self-reported completion is insufficient.
G05.4-L03: same-snapshot computations have different operation and attempt identities; temporal results must bind the closure evidence, not merely the graph digest. Fixture equality is not authenticated execution or freshness.
A07 PASS_SCOPED_REFERENCE; A08 PASS_SCOPED_SYNTHETIC_PROVENANCE_AND_BINDING_ONLY. A09/A10 runtime isolation, cancellation, stale evidence and repeatability under distinct attempts remain G05.5 obligations. No automatic fallback or production effect.

## 5. Reproducibility and limitations
[Certificate module](g054-scoped-ctl-certificate.js), [runner](g054-ctl-vertical-slice.js), [receipt](g054-ctl-vertical-slice-receipt.json). Actual V8 replay of committed module and pinned dependencies; standalone Node runner not executed. The runner pins its prior inputs, not its own new module; the replay receipt independently pins that module. The committed receipt includes full satisfaction set, ranks, complement witnesses and result digest 38da15cc4c2aa712cfaa8097a7edc3c5a9e85e7d12910eef8b8c86a90a194999. Initial test correctly rejected corruption but reported decreasing rank before goal rank. Reordered checks to validate goal ranks first, reran. Publication call limit interrupted after two source commits; separate readback and replay recovered evidence before publication. No prior inputs modified. Prepared-input verifier expects trusted admitted request/fixture, graph modules, cache and attempt selection; no hostile-input security or process isolation claim. This is a finite reference implementation of one formula/profile, not general CTL, LTL, fairness, native provenance, or production verification. No stage1 writes, official OI changes, runtime budget changes or MDP resumption.

Disposition PASS_SCOPED_CTL_REFERENCE_VERTICAL_SLICE. Next G05.5: runtime failure semantics, stale evidence and execution isolation.
