# G02.3b — Executed independent strict-dangling projected reference

2026-12-14 | Separate GROOVE research on main, MDP-HOLD-001 unchanged. Predecessor [G02.3a](GROOVE-G02.3a-projected-invariants-and-finiteness.md), commit e1e62a3abcc695abe0efc70104bee1673bd060b8. Status PASS_CONDITIONAL_PROJECTED_REFERENCE. Not native GTS qualification or MDP resumption.

## Method and evidence

Executed the exact runReference function subsequently serialized to [historical-strict-dangling-reference.js](historical-strict-dangling-reference.js) in the V8 tool runtime. The Node.js entrypoint wraps that function for reproducibility: node historical-strict-dangling-reference.js output.json (or without argument to print summary). Node wrapper was not separately executed. Source-derived projected relation and assumptions H1–H3 of G02.3a unchanged. Grammar pin a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71, original stable 5.7.0 configured DEFAULT algebra and strict dangling profile. No new grammar archive execution. Previous 1020/1080 G01 models preserved.

Two separately encoded transition mechanisms: (1) immutable compact state [phase,o1,o2,o3,o4] and specialized transitions, BFS with bounded queue; (2) typed directed attributed graph oracle enumerating rule incidences and integer guards, explicit integer-value nodes/attribute edges, global message NAC, erase-node incident-edge difference before applying transformation. Decoder checks actual graph population, integer values, uniqueness, one owner, numeric owner bound, flag and relation carrier, rejects unexpected edges, duplicate semantic edges and extraneous values. Oracle comparison covers every product-carrier state, also after reversing enumeration and renaming all graph node IDs. This is independence of implementation/representation, not of source assumptions: both derive from the same declared relation; decoder reconstructs expected graph via shared graph constructor. No native parser, full GROOVE matcher/algebra interpreter, general graph-isomorphism checker, or independent formal proof kernel. Simple attributed carrier is a deliberate restricted profile, not a general hypergraph model. Integer value nodes 1–4 canonicalized by construction; native extraneous values/identity must be investigated, not silently mapped away.

## Executed results

240 states, 806 distinct labelled projected transformer arcs (source, rule, message, target), zero remaining BFS frontier; bounds 1000 states/10000 arcs, not exceeded. Complete product carrier and attributed oracle agree exactly on full arc sets, including renamed carriers. Eight named test groups, 5036 successful assertions (repeated per-state/per-step checks, not independent scenarios).

| Rule | Before election | After election | Total |
|---|---:|---:|---:|
| create-msg |154|154|308|
| forward |172|172|344|
| discard |130|0|130|
| leader |24|0|24|
| Total |480|326|806|

120 states each phase. Property observations (Boolean only): hasLeader true on 120, hasMsg true on 238, twoLeaders true on 0. Single transformer deadlock at key 1,4,4,4,4 (all messages held at P4 after election). Do not equate this with native deadlock, due to property loops/control. 720 raw del-proc candidates rejected in oracle (480 pre-election, 240 post-election); all have unmatched nr; these are source-derived reference counts, not native observations. Synthetic discard2 fixture restores incoming edge to leader, is rejected by carrier validator, and has one blocked candidate with nr. Synthetic host not reachable. No admitted discard2 in projected carrier. All 240 constructive paths and all 240 BFS-parent paths recorded, max lengths 15; 1800 constructive step assertions. Earlier four-action leader-free cycle replayed in projected model only. No temporal-property qualification.

## Adversarial checks

Seven malformed compact states and six malformed typed graphs rejected (ownership, duplicate edges, missing nr, flags, unexpected relation and value carrier). Four deliberate rule mutants generated invalid graphs: ignoring numeric NAC (surrogate negative control, explicitly NOT TERM interpreter), owner-local NAC after forwarding, implicit dangling-edge deletion, forbidden wrap of M2 to P1. Additional synthetic discard2 mutant admits erase if dangling is ignored. A fifth relation-level mutation changes a rule label while preserving total arc count and is rejected by exact labelled set comparison. No statistical mutation coverage claim.

## Durable records and readback

Implementation/evidence commit 2fbbbd33f9a46f0fa774c72a1ef2fde0d5011379, exactly four added files:
- [source](historical-strict-dangling-reference.js) blob efc0f84102b79e3228ed8d692c1d1acc080c8f3a
- [summary](historical-strict-dangling-reference-summary.json) blob 747342f10c0ed338e64269c20cef3a6a765cb50a
- [full relation](historical-strict-dangling-reference-relation.json) blob 502296b81330c12f25c8f73930865018dbff3468
- [witnesses](historical-strict-dangling-reference-witnesses.json) blob ccf0b69f6ae266b4e8d951f3f5d495c548caeeeb

Retrieved all four from immutable commit and parsed JSON. Separately replayed all 480 committed paths against committed labelled relation, verifying continuity, exact target, uniqueness of witness targets and carrier coverage. Readback 240 distinct state keys/806 distinct arcs. No full independent re-execution of Node entrypoint. Stage1 observed unchanged 2430cb31e9a94a99ab61e9986f99a3019b62242a across this step; no source grammar/binary changes, no MDP candidate changes.

## Next gate G02.3c

Native bounded GTS exploration using original pinned grammar/binary and Java 8. Require actual configured-algebra hosts, native IDs, control/prime values and full typed raw graph evidence, rule-labelled native transitions/match evidence and observations separately. Compare against frozen G02.3b relation, per state and per projection, report additional/missing arcs and nontrivial fibres, retain native multiplicity and property loops. Do not stop because 240 states or 806 transformer arcs reached; require exhaustive frontier and explicit cap/timeout unknown. If native counts differ investigate rather than change reference. Exact native closure and temporal verification remain pending. No new workflow implemented or dispatched in this step.
