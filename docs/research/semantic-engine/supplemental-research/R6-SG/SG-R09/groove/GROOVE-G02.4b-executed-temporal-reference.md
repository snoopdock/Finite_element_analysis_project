# G02.4b — Executed independent finite temporal reference

2026-12-14 | Separate GROOVE research on main. MDP-HOLD-001 remains suspended. Status PASS_SCOPED_TEMPORAL_REFERENCE. Native CTL/LTL qualification pending.

## Evidence and executable scope

Predecessor [G02.4a contract](g024a-temporal-contract.json), immutable blob 7f8df272b92968d193741980376c969277aab207 at b9a1f22e06af406f6d2c8d7039123eae54650c19; qualified [G02.3e result](GROOVE-G02.3e-hosted-closure-result.md) at 14a84ad5096ac5bd9f4a35cf7a0d24631ebdc576; reference relation blob 502296b81330c12f25c8f73930865018dbff3468 at 2fbbbd33f9a46f0fa774c72a1ef2fde0d5011379. Both immutable inputs reopened and Git blob identities checked before computation. No grammar or native binary execution in this step. The native property-loop relation is reconstructed from the verified Boolean observations and G02.3e exact loop census, not from a fresh native run.

Executed exact temporal() function in V8; serialized as g024b-temporal-reference.js. Node entrypoint checks both file Git blob hashes including blob header, then calls the same function. Reproduction from this directory: node g024b-temporal-reference.js result.json (omit output path to print summary). Standalone Node wrapper not separately executed. No dependencies beyond Node stdlib for wrapper. The function reconstructs exact product carrier and transformer arcs and requires equality with frozen reference; verifies all state property/outdegree receipts and totality and reachability of N/T. N=240 states/1164 edges; T=240/807, synthetic completion at (1,4,4,4,4) only. No fairness applied unless explicitly selected.

CTL: parser and state-set evaluator for declared Boolean operators, EX/AX, EU/AU, EF/AF, EG/AG. Least and greatest fixed points with bounded monotone convergence; full satisfaction sets and per-iteration sets recorded. Independent cross-check EF H by BFS, EG !H by SCC/cycle reachability, AF H by complement, for both profiles. Six synthetic three-state tests discriminate until, next and eventuality/globally. Twelve standard Boolean truth-table cases (including reverse implication) plus six frozen controls, independent of historical source-predicted faulty semantics. No native defect confirmation here. Parser is a restricted reference syntax implementation, not general GROOVE grammar/parameter parser.

LTL: six exact declared formulas only, using property-specific reachable violation, edge, suffix-cycle/SCC or post-leader reachability checks; no general LTL parser, Büchi translation or model checker claim. F H and GF H fair variants use SCC justice tests over exact action-instance enabled/taken conditions. An SCC admits a fair infinite walk if it is cyclic, reachable under the formula restriction, and for each fairness obligation contains either a state disabling the action or an internal edge taking it; finite strong connectivity permits a repeated walk visiting all witnesses. Exact selected lasso validated against labelled relation, cycle closure, formula violation, and fairness when applicable. All positive LTL results preserve the corresponding checked graph certificates. Derived deadlock atoms retain pre-completion meaning. Native IDs absent because reference semantic keys are used; native witness identity will be mapped in G02.4c/d.

## Results

32/32 frozen property/profile verdicts agree, 3180 successful assertions including repeated per-state, SCC, path and fixed-point checks, not 3180 independent tests. Complete CTL markings:

| ID | N initial | N satisfying | T initial | T satisfying |
|---|---|---:|---|---:|
| CTL-01 | true | 240 | true | 240 |
| CTL-02 | true | 240 | true | 240 |
| CTL-03 | false | 120 | false | 120 |
| CTL-04 | true | 120 | true | 120 |
| CTL-05 | true | 240 | true | 240 |
| CTL-06 | false | 119 | true | 240 |
| CTL-07 | true | 240 | true | 240 |
| CTL-08 | true | 240 | true | 240 |

CTL-06 discriminator: in N all 120 pre-election states can reach the elected empty state, plus that empty state itself violates AX hasMsg via hasLeader loop. Other 119 post-election states cannot return to empty because message number/owner progression after election never consumes messages. In T the empty elected state's only outgoing transformer transitions create messages; at transformer deadlock completion hasMsg remains true. Exact 119 vs 240 marking, not just initial verdict. CTL-07/08 remain reference-only.

| ID | N | T | WF1-N | WF1-T |
|---|---|---|---|---|
| LTL-01 | true | true | not evaluated | not evaluated |
| LTL-02 | false | false | true | true |
| LTL-03 | false | false | true | true |
| LTL-04 | true | true | not evaluated | not evaluated |
| LTL-05 | false | true | not evaluated | not evaluated |
| LTL-06 | false | false | not evaluated | not evaluated |

All 480 recoverability paths from each semantic state in both profiles (zero-length allowed when leader already present) retained. Witness records include CTL-03/04 leader-free lassos, CTL-06 offending-edge lasso, CTL-07 deadlock path, false LTL witnesses and fair nonvacuity paths. A four-edge genuine-transformer M2 cycle replayed separately in each profile, unfair by message-1 action justice but satisfies weak fairness of transformer rule names. LTL-06 reachable deadlock extended to an infinite path. No probabilistic interpretation.

## Fairness structural result

In each profile the induced !hasLeader subgraph has exactly five maximal cyclic SCCs, each 24 states, distinguished by owner of message 1 (0,1,2,3,4). The other three messages contribute 4*3*2=24 configurations per stage. All SCCs reachable. Within each SCC the corresponding next M1 progress action (create, forward from P1, forward from P2, forward from P3, elect) is enabled at every state and no internal edge takes it. Therefore none admits a weakly fair infinite walk under specified action-instance fairness. Condensation DAG verified acyclic on readback. This is a more informative certificate than a verdict alone: remaining indefinitely within any pre-election SCC violates its specific justice obligation. All fair paths eventually elect and remain elected, hence F H and GF H true. Nonvacuous fair infinite paths explicitly constructed in both profiles. Fairness is a restriction on traces, not a native scheduler guarantee; no generic fair CTL or other fair LTL properties evaluated.

## Adversarial controls and readback

Unknown atom, invalid syntax, unsupported LTL ID, missing deadlock completion, accidental property loop in T, incomplete native relation, extra global stutter rejected. Reverse edge enumeration yields unchanged full CTL markings. Standard Boolean truth tables pass, source-derived predicted defective operators kept as separate diagnostic expectations. Tests are targeted, not comprehensive mutation coverage. No path-ID renaming mutation executed in this reference computation; previous G02.3d/e established run-local ID dependence. No standalone independently implemented general certificate checker.

Implementation/evidence commit 94561d574572649fb9f6ade2dffbe92dd2a70445, four files:
- g024b-temporal-reference.js eae564e78477709daeee12fd7e4f7194e1947a6e
- g024b-temporal-summary.json 7204faf46624af6c0723572d2bfab79eb4ed43c8
- g024b-temporal-certificates.json a33635615f95fd853f50b7ea0e41409914c9783f
- g024b-temporal-witnesses.json 399ccdad3ea773829b3a7585b1447846cdc091e6

Retrieved all four from immutable commit and checked structured evidence in separate V8 readback. Replayed 480 recoverability paths, 16 lasso records (some intentionally duplicate witnesses for logically related formulas), and two deadlock paths, 858 edge checks; checked 16 CTL sets against summary counts and initial membership. Rechecked SCC partition coverage, owner-stage homogeneity, corresponding action enabled at every member but absent from internal edges, and acyclic condensation in each profile. This independently supports fairness obstruction; not a second full evaluator execution. Readback script not preserved as standalone implementation. Source and receipt blobs are recorded. Stage1 observed d8cc4f001b2dfe5dfc65e3382a285f42586a5d33 at start and after implementation; independent advance since earlier campaigns not caused by these changes.

## G02.4c gate

Use historical stable 5.7.0 pinned archive/grammar and Java8, complete BFS profile (independent closure verified before check), explicit transition EdgeRole/atom census and native CTL formula parser. Test raw implication, reverse implication, equivalence full truth tables and safe equivalent formulas; separate defect receipt from main suite. Use CTLMarker per-state evaluation against exact N satisfying sets for six native-routable CTL formulas; CLI initial verdict separately if supported. Check source predictions with actual binary, retain mismatch, no patch/silent substitution or weakened gate. T profile is mathematical comparator, not presumed native CTL. G02.4d uses native LTLStrategy/CycleAcceptor and explicit witness/exhaustion verification against T, CLI -ltl diagnostic separately. Fairness overlay remains reference-only unless explicitly qualified. No new workflow implemented or dispatched in G02.4b. G02.4a-L01–L04 remain pending native investigation. No stage1, historical grammar/binary, frozen reference or MDP allocation change.
