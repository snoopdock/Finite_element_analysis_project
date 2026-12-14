# G02.4e — Consolidated historical temporal correspondence and qualification boundary

2026-12-14 | Separate GROOVE supplemental investigation on main. MDP-HOLD-001 remains suspended. Disposition PASS_SCOPED_TEMPORAL_CORRESPONDENCE. G02.4 complete within its declared historical scope; G02 historical campaign qualified with explicit restrictions, not a production or general GROOVE qualification. G03 modern investigation remains a separate future gate.

## 1. Purpose, evidence and frozen denominator

Consolidate, not expand, the G02.4a contract, G02.4b reference, G02.4c native CTL results and G02.4d native LTL results, including the preserved C01 failure/correction. No new native JVM campaign and no retrospective modification of prior evidence. Source records re-opened at ae281abab4c124e3a6015f815d32f6688cc9f271; all eleven exact input blobs reverified at publication parent ec21583f89a211c3e0276ba8576a7b269bde3fa9. The separate G02.3e historical BFS closure receipt 09801f617bf48917288090446e31a59ac2bc4653 was also reopened for provenance, not added to the temporal computation denominator. Qualification carries forward the exact prior downloaded-artifact reviews, not a new raw archive replay. Relevant reports: [CTL hosted result](GROOVE-G02.4c-hosted-qualification-result.md), [LTL hosted result](GROOVE-G02.4d-hosted-qualification-result.md), [C01 original failure](GROOVE-G02.4d-C01-expansion-multiplicity-investigation.md), [temporal contract](GROOVE-G02.4a-temporal-semantics-and-property-contract.md).

- Exact original distribution GROOVE 5.7.0, SHA256 c8f879793d0936543963bb849ffc82109cfc6c796c115a42f79db4c50a50bd93; pinned historical source ef6db92181efb45a4a482c78668d147cf62fc002; Java 1.8.0_514. Exact grammar SHA256 a2a1f146c3d689001d96f02acd9fa468658520a2a6ca57e754bd331b3ec5ce71, start-4, effective DEFAULT algebra, strict dangling, isomorphism/collapse, prequalified closed GTS. No claim for modified grammar, arbitrary hosts, other runtimes or versions.
- Exact frozen relation 502296b81330c12f25c8f73930865018dbff3468; 240 semantic states, 806 labelled transformer arcs; one transformer deadlock (1,4,4,4,4). 120 hasLeader, 238 hasMsg, zero twoLeaders. All states reachable, no native deadlock because property loops remain.
- CTL run [49277251712](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49277251712), exact hosted receipt 30f56919bcd395e25c3775e37aa8445c66fef906. LTL corrected run [49294865192](https://github.com/snoopdock/Finite_element_analysis_project/actions/runs/49294865192), exact hosted receipt 7b072829e1ca75e527774ec8b96a41026e8fdd79. The failed run 49284271350 remains failed; no replacement or hidden normalization.
- Frozen denominator: 32 formula/profile cells (16 CTL, 12 ordinary LTL, 4 weak-fairness LTL). Native evidence covers 11 of those cells (six CTL/N and five LTL/T); 21 remain mathematical reference only, including the four fairness cells. Extra native LTL diagnostic G !hasLeader is not frozen LTL-06. Single successful CTL CLI control is diagnostic only and does not create another frozen cell. No new canonical MF identifiers or official MDP OI dispositions.

## 2. Mathematical correspondence

Let V be the exact projected carrier; A the labelled transformer relation; H, M, U the three state propositions. Let Q consist of a property self-loop at each state for each true native observation. Let d be the unique transformer deadlock. The two relations are:

    N = A union Q           (806 + 358 = 1164)
    T = A union {(d, @completion, d)}  (806 + 1 = 807)

Both are total and all states reachable. State valuations agree. N retains property self-loops as temporal steps; T excludes FLAG progression but retains observation truth and adds completion solely at d. The historical CTLMarker custom live Model facade was qualified on N; native LTLStrategy and CycleAcceptor on T, starting with closed GTS. Not a qualification of arbitrary private GTSModel/CLI CTL behavior, arbitrary LTL translation or on-the-fly grammar exploration. No blanket stuttering-equivalence claim: property loops can create divergent paths; next operators distinguish even the one-step behavior.

The independently recomputed formula/profile table follows. Parenthesized numbers are complete CTL satisfaction-set cardinalities. All other entries are initial-state verdicts. Native coverage is cell-specific, not formula-family-wide.

| Property ID | Formula | N | T | WF1_N | WF1_T | Native qualification |
|---|---|---|---|---|---|---|
| CTL-01 | AG !twoLeaders | true (240) | true (240) | — | — | N only |
| CTL-02 | AG EF hasLeader | true (240) | true (240) | — | — | N only |
| CTL-03 | AF hasLeader | false (120) | false (120) | — | — | N only |
| CTL-04 | EG !hasLeader | true (120) | true (120) | — | — | N only |
| CTL-05 | AG (!hasLeader \| AG hasLeader) | true (240) | true (240) | — | — | N only |
| CTL-06 | AG (!hasLeader \| hasMsg \| AX hasMsg) | false (119) | true (240) | — | — | N only |
| CTL-07 | EF transformerDeadlock | true (240) | true (240) | — | — | Reference only |
| CTL-08 | AG !nativeDeadlock | true (240) | true (240) | — | — | Reference only |
| LTL-01 | G !twoLeaders | true | true | — | — | T only |
| LTL-02 | F hasLeader | false | false | true | true | T only |
| LTL-03 | GF hasLeader | false | false | true | true | T only |
| LTL-04 | G (!hasLeader \| G hasLeader) | true | true | — | — | T only |
| LTL-05 | G (!hasLeader \| hasMsg \| X hasMsg) | false | true | — | — | T only |
| LTL-06 | G !transformerDeadlock | false | false | — | — | Reference only |

CTL-06 and LTL-05 are decisive profile discriminators. At e=(1,0,0,0,0), H true and M false. N has a hasLeader property loop at e, so AX hasMsg is false there; T has four create-msg successors, all satisfying hasMsg. All 120 pre-election states can reach e, and e itself violates the N global guarantee. The other 119 post-election states cannot reach an empty message state; N has 119 satisfying states and T 240. The initial N verdict is false; initial T verdict true. Native LTL does not magically repair CTL; they quantify different paths.

The six native CTL satisfaction sets and three native atomic sets were compared by exact semantic key, not count. All 16 mathematical CTL sets independently recomputed by monotone least fixed points (EF/AF and dual AG/EG), matched frozen certificates. Ordinary LTL cells recomputed by qualified relation invariants, reachable leader-free cyclic SCCs and offending edges, not a generic LTL parser. All 32 reference verdicts checked against exact contract and summary. Native LTL positive evidence requires exact complete product support, zero open, no native result and no accepting cycle; negative evidence requires an actual native result plus a reachable accepting lasso independently checked against semantic relation and property. The correspondence checker replays all three recorded negative native lassos, continuity of system/product/Buchi identities, acceptance at a cycle location and formula violation; product-edge membership and guards rely additionally on the already executed exact G02.4d artifact verifier, not newly exported product files in this step.

## 3. Fairness is a separate mathematical overlay

WF1_N and WF1_T restrict infinite paths by weak fairness for five **individual** progress actions of message 1 before election: creation at owner 0, forwarding at owners 1,2,3, election at owner 4. For each action a:

    FG enabled(a) implies GF taken(a)
    equivalently GF not-enabled(a) or GF taken(a).

Enabled means existence of an actual transformer edge of that action at the source, not a property label or selected event. A pre-election message-1 owner never moves backward or disappears; only its own next progress action changes that owner. The reference check independently computes SCCs by mutual reachability on each induced leader-free relation. There are exactly five cyclic SCCs of 24 states each, one for each owner 0–4. In each, the corresponding next progress action is enabled at every state and no internal edge takes that action. The component fails precisely that justice condition. Any infinite leader-free path eventually remains in a reachable recurrent component; no such component admits the required justice. Hence F hasLeader and GF hasLeader hold under both exact WF1 overlays. For GF, irreversibility of H makes eventual persistent H equivalent here. This is not a general equivalence of F and GF.

Nonvacuity checked by replaying the recorded election prefix and a post-election cycle: N prefix 5, cycle 1; T prefix 15, cycle 1. After election all five pre-election actions are disabled. The leader-free four-edge message-2 cycle is a valid unfair counterexample in both profiles, yet satisfies weak fairness for transformer rule names and contains infinitely many transformations. Thus rule-name justice or a rule that requires continual progress does not imply the individually identified justice. No native fair solver run, arbitrary fairness scheduler, strong fairness or fair CTL qualification. Fair results are reference-only. Do not silently add fairness to a user query.

## 4. Historical defects and operational restrictions

| Research-local ID | Finding | Disposition | Evidence/use boundary |
|---|---|---|---|
| G02.4a-L01 | CTL/LTL path semantics | Confirmed scoped | Require explicit N/T; no solver-name-only routing. |
| G02.4a-L02 | Raw CTL Boolean operators | Confirmed historical binary live/replay | -> and <- act as OR, <-> always true on tested truth tables. Six incorrect out of 12, 12 explicit safe forms correct. Reject unqualified raw operators; do not silently rewrite and report original conformance. |
| G02.4a-L03 | Historical LTL CLI | Confirmed historical defect | -ltl F hasLeader exits 1 with CTL parser error; -ltl false exits 0 but omitted. Unqualified ModelChecker.jar -ltl. |
| G02.4a-L04 | Raw counterexample representation | Confirmed scoped insufficiency | Raw result list lacks explicit acceptance certificate; diagnostic completion absent from RT. Reconstructed lasso from actual product, separately labelled. |
| G02.4d-L01 | ProductTransition.equals | Source-only, effect unestablished | Reflexivity/type mismatch; no demonstrated causal relationship to repeated storage. |
| G02.4d-L02 | Repeated native product-edge storage | Confirmed native behavior | 73 repeated open expansions, 292 excess occurrences in corrected run, all explained by 949 STEP and 3490 APPEND records. Preserve both semantic support and occurrence multiset. No incorrect verdict or generalized performance claim. |
| G02.3e-L01 | Native ID dependence | Confirmed | Require run-qualified identity and semantic key; product IDs additionally formula/run-qualified. |
| G02.3d-L01 | Separate morphism components | Open | Direct/derived/quotient/composite separation remains unresolved. |
| G02.3d-L02 | Property proof census | Open | General enumeration semantics unresolved. |

The CTL CLI has one successful control, not blanket qualification. Generator LTL route not separately tested. Historical LTL API negative results: prefixes/cycles 6/2, 2/2, 20/1. Additional diagnostic G !hasLeader violates after election and has actual null-transition completion at d. Raw RT lacks completion; do not mislabel reconstructed witness as engine-emitted lasso. All 4560 observed native guards and expansion ledgers were already verified by hosted and local artifact review. The current checker reconciles preserved receipts, not an independent new native product execution. Original repeated counts (300 excess/75 sources) and corrected counts (292/73) are preserved separately; no inference that the scheduler alone caused the difference.

## 5. Executable correspondence and capability boundary

New g024e-correspondence-check.js contains the exact function executed in V8 on the eleven pinned source records, plus 12 in-memory mutation controls. 410 assertions, 32/32 frozen cells, 16/16 full CTL satisfaction sets, six native CTL and five native LTL cells plus diagnostic, both weak-fairness SCC obstruction certificates and nonvacuity witnesses, all three native lasso summaries, Boolean/CLI diagnostics and expansion-receipt agreement. All 12 targeted corruptions rejected; missing frozen cell currently rejects via missing-field exception rather than a structured diagnostic. Assertion count is not count of independent tests. Source pins verified using GitHub blob metadata before computation; Node CLI wrapper hashes original file bytes with Git blob SHA1 and rejects mismatch before parsing. Wrapper not separately executed in local Node; exact calculation and mutation functions executed in V8. Result JSON preserved with input pin manifest. No new GitHub workflow required for this research consolidation.

New g024e-capability-boundary.json is a machine-readable research evidence manifest. It records exact input/runtime/model scope, distinct profiles, exact formula/profile cells and qualification types, extra diagnostic separate from frozen LTL-06, all research-local findings and required evidence. New g024e-evidence-classifier.js is a **research-only exact evidence classifier**; it does not dispatch, run or authorize a solver or enforce a production policy. For every request it returns authorizes_new_execution=false. Route, formula text, logic, ID, profile and full pinned scope must match exactly. No logical-equivalence normalization, arbitrary formula inference or promotion from reference evidence to native. Runtime identity conservatively required even for reference lookup; this is a deliberate classifier constraint, not a mathematical dependence of reference computation on Java. Tested 89 cases in V8: 32 reference lookups, 11 native scoped cells, 21 rejected native promotions, 2 diagnostic-only routes, 19 out-of-scope requests and 4 confirmed-defect routes. Node wrapper not separately run. No manifest mutation resistance claim; classifier assumes trusted versioned manifest, and is not an authorization/security boundary.

Reproduction from this directory using Node standard library:

    node g024e-correspondence-check.js > correspondence-replay.json
    node g024e-evidence-classifier.js > classifier-replay.json

The executed evidence records are g024e-correspondence-result.json and g024e-classifier-tests.json. This step does not implement any production adapter, routing policy, solver portfolio integration or MDP issue management. Historical research qualification should be cited as exact evidence, not used as permission to run arbitrary queries.

## 6. Closure and G03 handoff

G02.4a–e complete in their scoped research sense. G02.1–G02.3 prior historical runtime/grammar/closure and structural qualification remain preserved; historical missing JUnit packaging entry, morphism components and property proof enumeration limitations remain open. No universal correctness claim, no production capability admission. No MDP resumption, no official OI allocation, no frozen denominator modification. Stage1 observed 905c52a8c1b38b4612b911d793e6c0f3bda23360 before publication; only main targeted.

G03 should be a fresh modern compatibility and qualification campaign, using the already acquired exact modern 8.0.0 distribution and Java21. Proposed order (not started): G03.1 pin and source/runtime delta reconciliation; G03.2 unchanged grammar admission versus explicit migration (separate hashes if needed); G03.3 native relation/structural/closure comparison; G03.4 CTL/LTL profile, operator, CLI, product-storage and witness regressions with separate modern findings; G03.5 historical-modern correspondence and capability boundary. Do not assume compatibility, fixed defects, equal product cardinalities, source-level equivalence or performance improvements. Use the same frozen historical reference only when input semantics are demonstrated equal, otherwise preserve explicitly distinct modern relation and denominators. No engineering integration until independently scoped evidence supports it.

## Exact new file identities

- g024e-correspondence-check.js 9375d8d19bccab9518168548cef91eb04e0a9845
- g024e-correspondence-result.json c28831289d9d19962e37c6dc807496cf67f786b7
- g024e-capability-boundary.json d8467411939e297d3ebbc0a7f68e5829686af09d
- g024e-evidence-classifier.js aefd4ebab712e4900f281c630800c843a31d6df8
- g024e-classifier-tests.json c3e2815af0ee151754a13d407fd2bfba40ca5be7
