# MDP-M1e-B10 — Temporal semantics, reachable-state certificates and publication boundaries

2026-12-17 | **BOUNDED_RECONCILIATION_COMPLETE; all mathematical dispositions PENDING.** Research-only successor to B9. Baseline main `a80c8649996e5527f84e426b9dd6e902bd68bf3b`, tree `20919df021c867a5d62d9d7ee32ffa35c6f82c79`; stage1 read-only `e031c57f409aed4b214a9e7086587a4445aa16b6`. Frozen main 2c308643cd677ac554170c102f4c5d2613e09b21 and stage1 9bd319c3a9942327378735d5f1177d678539ba70 preserved.

## 1. Scope and accounting

Select 26 previously unselected groups: G7/L13/S6; 23 queued, 3 deferred with original reasons/triggers. Four component equivalences, eight scoped specializations, eleven related, three deferred-related. Do not equate any entire candidate or admit REQUIRES edges. 334 prior disjoint selections, cumulative 360/660; 300 remain. Original 660 PENDING G129/L129/S397/X5, 577 queued/83 deferred, 169 canonical and 452 historical groups unchanged. Nine targeted passages from eight previously examined sources reopened; overlay 231, residual metadata-only 290; frozen 1012 source rows untouched. No new literature or primary-source pass. Original item statements, limits, statuses, source locators, and reactivation conditions retained in [machine reconciliation](M1e-B10-selected-reconciliation.json).

## 2. Component comparisons

| Local ID | Anchor | Relation | Exact boundary | Next obligation |
|---|---|---|---|---|
| MDP-G-B01-18 | MF-A-0092 | RELATED_TO | Trace observation equivalence at selected boundaries requires event-order and exception preservation, not only end outputs. | Declare simulation relation, silent steps, divergence and effect observability. |
| MDP-G-B03-01 | MF-A-0062 | RELATED_TO | Snapshot version/content/lineage binding supports history-specific output; fingerprint not identity axiom. | Pin exact content profile, ordered endpoints and observation. |
| MDP-G-B03-22 | MF-A-0135 | RELATED_TO | A missing prior transition is not an exact checked equality receipt. | Distinguish unavailable, unknown, zero delta, and actual impact. |
| MDP-G-B05-04 | MF-A-0094 | SPECIALIZES_UNDER | Latched fault and atomic publish guard yield a candidate inductive invariant for the modeled attempt. | Establish mediation, attempt binding and guard atomicity; test real interleavings only later. |
| MDP-G-B05-05 | MF-A-0025 | RELATED_TO | Attempt-count partition is scope accounting, not completeness of checked results. | Specify exhaustive mutually exclusive states, cancellation and stable boundary. |
| MDP-G-B05-06 | MF-A-0094 | DEFERRED_RELATED | Inductive safety does not ensure eventual terminal state. | Retain controller/scheduler, bounded retries and enforceable resource obligations. |
| MDP-G-B05-22 | MF-A-0135 | DEFERRED_RELATED | Exact evidence receipt does not establish durable atomic publication or late-result fencing. | Qualify transaction and failure/restart model only on selected dependency. |
| MDP-L-B01-11 | MF-A-0094 | EQUIVALENT_UNDER_COMPONENT | Initial inclusion and successor closure imply reachable-state containment exactly in fixed transition system. | Retain complete relation and concretization obligations. |
| MDP-L-B01-16 | MF-A-0093 | EQUIVALENT_UNDER_COMPONENT | May and must are union/intersection over same nonempty trace family. | Declare event identity, coverage and common scope. |
| MDP-L-B03-01 | MF-A-0094 | RELATED_TO | Prefix safety and dense liveness are topological properties; invariant reachability is only one safety method. | Pin infinite trace universe, feasible continuations and deadlock policy. |
| MDP-L-B03-02 | MF-A-0001 | RELATED_TO | Intersection construction resembles model-set conjunction; topological closure and density are additional. | Prove decomposition under exact topology; no effective algorithm inferred. |
| MDP-L-B03-03 | MF-A-0012 | SPECIALIZES_UNDER | Prefix extension narrows nonempty completion family in one fixed interpretation. | Preserve unknown and separate empty feasible family/refused trace. |
| MDP-L-B03-04 | MF-A-0025 | RELATED_TO | Possible decisive continuation differs from universal eventual decision; bounded search adds separate coverage. | Require monitorability definition, actual alphabet/system and termination semantics. |
| MDP-L-B03-05 | MF-A-0038 | RELATED_TO | Vacuous universal response in inactive scope does not admit real obligations. | Explicit activation, endpoint, repeated trigger and missing delimiters. |
| MDP-L-B03-07 | MF-A-0028 | SPECIALIZES_UNDER | Deadline absence is exact positive coverage in a declared clock interval only. | Independent clock progress, complete observation, matching response and endpoint inclusion. |
| MDP-L-B03-09 | MF-A-0009 | SPECIALIZES_UNDER | Compression requires future-verdict constancy on state equivalence fibers; one current observation insufficient. | Formalize continuation domain and pending obligations; protect restart state. |
| MDP-L-B03-11 | MF-A-0094 | SPECIALIZES_UNDER | Atomic cancellation guard rules out bad state in tiny model, not actual implementation. | Bind generation, mediation, commit linearization and scheduler. |
| MDP-L-B03-15 | MF-A-0060 | SPECIALIZES_UNDER | Observation-preserving transformation is operation-relative; X distinguishes repeated states. | Prove allowed stuttering/reordering for exact formula and fairness. |
| MDP-L-B03-16 | MF-A-0104 | DEFERRED_RELATED | Single traces cannot establish relational noninterference; observation family and intervention scope additional. | Retain cross-run quantifier and common input mapping trigger. |
| MDP-L-B03-23 | MF-A-0039 | RELATED_TO | Finite template grounding bound is shared counting component; inclusive versus strict temporal response differs. | Pin bindings, finite-log convention, opportunity denominator and budget. |
| MDP-S-B12-10 | MF-A-0141 | EQUIVALENT_UNDER_COMPONENT | Exact admissible positive path and initial consistency match canonical certificate component. | Independently verify entire delta and each closure; no execution authority. |
| MDP-S-B12-11 | MF-A-0141 | EQUIVALENT_UNDER_COMPONENT | Goal-free closed cover matches canonical negative certificate; exact census needs member reachability too. | Check all admitted successors, initial membership and scope. |
| MDP-S-B12-12 | MF-A-0141 | SPECIALIZES_UNDER | One-instance omission gives a concrete counterexample to consecution coverage. | Independently enumerate each grounded binding plus refusals; no historical defect assertion. |
| MDP-S-B15-09 | MF-A-0166 | SPECIALIZES_UNDER | Complete one-step WLP/WP/E truth table plus incomplete sound witness boundary. | Separate empty complete census from resource cutoff; prove only dependent directions. |
| MDP-S-B15-12 | MF-A-0057 | RELATED_TO | Same outgoing quotient class sets and fiber-constant observations yield path lifting, stricter than mere mapping. | Check representative-level transitions, raw deadlock convention, labels/fairness/history separately. |
| MDP-S-B26-02 | MF-A-0042 | RELATED_TO | Local signed activation/temporary NIL is not grounded final closure or publication verdict. | Preserve final scope, proof/version change and bounded expansion; no global UNSAT from local failure. |

## 3. Mathematical distinctions

### 3.1 Safety, liveness and finite-prefix semantics
For infinite words over a specified alphabet, property P is safe if every violating infinite trace has a finite irremediable bad prefix; live if every finite prefix has a satisfying infinite extension. Prefix-cylinder topology gives closed and dense subsets respectively. Take C=closure(P) and L=P union complement(C); C intersect L=P. Each nonempty cylinder either meets P or is outside C, so L dense. This is a mathematical decomposition, not an algorithm, tractable representation, proof that every continuation is system-realizable, or universal progress guarantee. If using a restricted feasible-trace universe, state relative closure, admissible prefixes and nonempty completion families. End of real execution, deadlock totalization and open-prefix semantics are different.

Let E(u) be nonempty allowed infinite continuations of a finite prefix u, with fixed interpretation. Verdict T iff E(u) subset P, F iff E(u) disjoint P, otherwise U. Extending u restricts E, preserving definite verdicts **only** if same profile and remaining feasible family nonempty. An inadmissible prefix or empty family must not be both success and failure. This is a specialization of nonempty model-family refinement MF-A-0012, not general temporal model checking. Monitorability (every prefix admits some decisive continuation) does not imply every actual infinite execution inevitably gets a definite verdict: F q can stay U forever along a trace never satisfying q. On unrestricted traces recurring response G(p ⇒ F q) has neither finite universally good nor finite irremediably bad prefixes (assuming independent p/q and no constraints); no conclusions about a finite system without fixing semantics.

Deadline response becomes a finite violation only under a defined clock/time interval, trigger identity, trustworthy progress and complete matching-event observation. In the discrete closed interval [t,t+Δ], when the complete log includes all observations through t+Δ, no matching response in that interval violates the response obligation. If using an open interval or a clock sample not proving complete observation through the deadline the boundary changes; no wall-clock-only absence claim. Multiple triggers and responses require explicit correlation, occurrence multiplicity and activation/end delimiters. G(a ⇒ F a) holds trivially with inclusive F, while G(a ⇒ X F a) requires later occurrence; no confidence on zero opportunities.

### 3.2 Reachability, exact census and successor admission
Fixed system (S,R), I subset S; K is a cover if I subset K and post_R(K) subset K. By induction on finite paths, Reach(I) subset K. If K avoids Bad, safety holds. K may include unreachable states: with initial a, edge a→b, isolated c, K={a,b,c} is closed but exact reachable set is {a,b}; exact census needs valid path to every claimed member and complete successor verification. For a finite admitted system no path to goal iff some goal-free cover exists, because the exact reachable set serves as such a cover when goal unreachable. Not a claim of efficient certificate or correct extraction of actual system.

With finite positive saturation-gated SG05, verify initial consistency even for zero steps; each transition requires grouped shared binding, entire delta, exact saturation and C at boundary. One valid path is existence only, not permission to enact it or proof optimal. Check every admitted ground instance, not one action per template. E.g. A(a),A(b), rule A(x)→B(x), goal B(b): a cover built checking only x=a misses x=b. Rejected receipt, timeout, malformed profile and initial inconsistency require separate outcomes, not negative reachability.

For complete admitted successor set S and safe predicate P, E=exists safe, WLP=all safe, WP=WLP and S nonempty in the source's one-step convention. Empty complete gives NO/YES/NO; safe-only YES/YES/YES, unsafe-only NO/NO/NO, mixed YES/NO/NO. Partial verified safe witness implies E YES; verified unsafe implies WLP and WP NO. Otherwise unknown unless appropriate different proof, especially empty incomplete listing not vacuity. Not an arbitrary program total-correctness theorem.

### 3.3 Abstraction, trace transport and raw deadlocks
On fixed finite S, surjection q:S→A, existential quotient adjacency; if every representative s has outgoing quotient-class set exactly Out(q(s)), then every abstract finite walk lifts starting at every concrete representative by repeated choice. Fiber-constant observations yield correspondence for selected unlabelled observation semantics; deadlock iff no outgoing class, and under this strong hypothesis adding artificial stutter at raw deadlocks is compatible with quotient. A quotient built only from existential union need not reflect representative transitions. If two states in one class differ in outgoing class availability, the abstract edge may not lift from one representative. Forward simulation supports only suitably preserved universal safety; an abstract counterexample requires concrete witness/lifting or refinement.

Do not infer arbitrary CTL/LTL, action-label, fairness, history, causal or persistence correspondence; qualify each property/profile. For complete finite raw transition graphs, unrestricted universal termination iff no reachable directed cycle (including actual self-loops). A stutter loop added for temporal totalization is not a raw computation and cannot witness raw nontermination. AG EF q (every reachable state can reach some q state) differs from AF q (all paths eventually q) and universal GF q (all paths infinitely often q). A state with loop and edge to persistent goal can satisfy AG EF while looping forever violates AF and GF. State-level equal observations at reached endpoints are not enough for next-sensitive formula X, exception/event-order or effect preservation. Stutter transformation must respect declared formula and execution observations; a deferred effect can alter a fault or observable order. May/must trace sets require a nonempty common scoped trace family and occurrence semantics; no inference from empty/incomplete trace family.

### 3.4 Publication, identity and cancellation
For an identified attempt, f initially false and f'=f OR detected_fault, with publish allowed only f=false, the invariant f implies no later success publication follows by iteration provided complete mediation and unresettable flag. Does not detect an unmediated fault; new attempt has its own identity. Distinguish read-only snapshot/digest integrity from actual source truth. Zero report for no prior transition does not establish a checked equality of distinct snapshots.

Tiny abstract state (checked,cancelled,published): cached check then cancellation then publish admits bad state 111. If atomic publish tests checked and not cancelled, no such state is reachable in that model. Atomic check/write assumption is a mathematical premise; split check/write can reintroduce race. Verify actual linearization, generation identity/ABA, commit failure, reader visibility, retry and late-result fencing only under selected engineering gate. An attempt population equation A=R+I, I=P+C+F requires mutually exclusive exhaustive categories at declared stable boundary; adding cancelled/retry states changes equation. Safety invariant does not imply liveness, operational autonomy or eventual authorized terminal state. Clock/callback/resource bounds, durable state, retry journal and crash recovery separately deferred. Internal NIL and partial local justification not final truth or publication status; preserve version and changed proof even when label stays same.

### 3.5 Open investigation leads
- B10-LEAD-01: Actual source/controller may omit transitions, conflate refusal/cutoff and deadlock, or hide effects at selected observer boundary. Verify actual approved extraction and observer contract before any official OI change.
- B10-LEAD-02: An exact safety cover, exact census, temporal verdict and path receipt have distinct check obligations. Require complete grounding and independently pinned expected inventory, including rejection reason and artificial totalization.
- B10-LEAD-03: Atomic cancellation/fault publication and durable retries are open engineering applicability problems; current finite model not evidence of installed behavior.
- B10-LEAD-04: Hyperproperty and advanced scheduler/fairness semantics, full controller liveness and durable transaction models remain deferred under original conditions; retain these in M1e/M2–M5, do not introduce new official OI IDs.

## 4. Pinned source reopens

Targeted repository research passages; not fresh primary-source examination. Historical evidence and discrepancies remain unchanged.

| Source ID | Path | Lines | Verified blob |
|---|---|---|---|
| M1A-E-0448 | docs/audit-engine/AE-46-S1.20-F2k.1-Traversal-Computational-Boundary.md | 135–173 | `66974134fd42ac107b5522844c7230500217c9b0` |
| M1A-E-0099 | docs/architecture/GE-03_native_dependency_propagation.md | 1–37 | `34f0ee5af3312e49e189748e4ff4d93602d9457a` |
| M1A-E-0440 | docs/audit-engine/AE-46-S1.20-F2g.4-Integration-Adjudication.md | 1–89 | `a8dc445675b31bae5b941c4f38d4153f06a24dbd` |
| M1A-E-0374 | docs/audit-engine/AE-46-Operational-Improvement-Backlog.md | 890–947 | `b1500732e3f81b0293f42b03a0c934bad6d4d539` |
| M1A-M-0174 | docs/research/semantic-engine/supplemental-research/R6-SG/SG05/R6-SG_SG05_Pass3.md | 20–84 | `2e13427542e236f77671ffa2da7279b124f82cbf` |
| M1A-M-0148 | docs/research/semantic-engine/supplemental-research/R6-SG/SG-R09/SG-R09_Pass3.md | 5–46 | `0ac7b07cabfa1f0cb41ca07c55b2a89e9d3e1827` |
| M1A-M-0125 | docs/research/semantic-engine/primary-examination/PE-29-U28-a-truth-maintenance-system.md | 9–44 | `edb17ded2e2bdf2634c41253dc5bf6d221f46278` |
| M1A-E-0374 | docs/audit-engine/AE-46-Operational-Improvement-Backlog.md | 948–1006 | `b1500732e3f81b0293f42b03a0c934bad6d4d539` |
| M1A-M-0145 | docs/research/semantic-engine/supplemental-research/R6-SG/SG-R09/SG-R09-three-pass-reconciliation.md | 55–75 | `4d5bfde1144ad3d917422e2a12cdc937a4058665` |

## 5. Executed finite investigation

Run `node M1e-B10-finite-discriminators.js`. Detached V8, 59025 assertions passed; correlated finite comparisons, not independent samples or formal general proofs.

| Family | Assertions | Bound and reference |
|---|---:|---|
| Prefix | 7902 | Every property of eight length-three binary words; all nonempty prefix completion families; finite-depth analogue only |
| Reachability/cover | 25344 | 512 three-vertex directed graphs with loops, eight initial subsets; transitive closure vs iterative post, closed covers and disjoint bad sets |
| Quotient | 992 | Same graphs and partition {0,1},{2}; representative successor sets vs liftability of walks through length two; raw deadlock agreement |
| Successor | 337 | All actual/observed-subset/safe sets over three states; witness conclusions vs actual complete sets |
| Publication fence | 2 | Exhaustive tiny cached-check and atomic-guard graphs; exact state/edge counts and bad-state existence |
| Deadline | 24448 | Discrete bounded t,Δ,end and all 256 event inventories; observation-through-deadline witness against full inventory |

11 structural checks passed: unique 660 provisional, pending, unique 169 atomic, unique 452 historical, 334 earlier IDs, disjoint 26 IDs, matching input blobs, retained work/status, canonical related IDs resolve, all source blobs verified, global deferred 83. No new source or canonical inventory changes, production verification, GROOVE activation or FOL trigger modification. Local executor unavailable; detached checks and GitHub read/write did not require it. Historical native, grammar-admission and proof/correspondence limitations remain.

## 6. Handoff

M1e-B/M1 remain open. Next proposed B11: metamorphic relations, oracle applicability and experimental discrimination, selecting a disjoint bounded slice from 300 remaining groups. M2–M5, A/C and engineering authorization distinct. No mathematical candidate qualified by this batch.
