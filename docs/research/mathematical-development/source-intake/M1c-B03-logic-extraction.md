# MDP-M1c-B03 — Temporal behavioral verification and bounded symbolic induction

2026-12-13 | Mathematical intake only; M1c IN_PROGRESS. Parent fcad81a82cedc65d7afc3b88c177644a223d76c3; prior B02 b116d641b81d2961e81dd78ad79c811abcb80904. Research on main, stage1 read-only. M1a preservation rule controls.

## 1. Source envelope and evidence

[M1A-E-0374 Review VI](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L890-L947) and [Review VII](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L948-L1006), blob `b1500732e3f81b0293f42b03a0c934bad6d4d539` at frozen ref `9bd319c3a9942327378735d5f1177d678539ba70`. Two sections,117 line positions, same previously partially examined composite OI source. F2k.6D.2 note at line1004 retained as context, not mathematical extraction. No new manifest source ID.

VI reports selected Alpern/Schneider, Dwyer/Avrunin/Corbett and Bauer/Leucker/Schallhart sources; Dwyer screenshot available historically, other screenshots failed, Bauer preliminary manuscript. VII reports selected Cropper/Morel Popper, Lemieux/Park/Beschastnikh Texada and Kang/Lo DICE sources; Popper HTML accessible historically, Texada/DICE PDF screenshots failed. Preserve citations, sample limitations, complexity and reported empirical metrics in pinned source; none independently verified now. Two historical executed synthetic experiments (BFS and conjunction enumeration) are not rerun or represented as actual repository defects. All GLB-OI-33–51 stay open. No fresh literature search, proof qualification, execution or implementation. Equations are scoped intake reconstructions except explicitly historical statements.

## 2. Local mathematical intake

### MDP-L-B03-01 — Safety and liveness in prefix topology

**Type:** Topology / definition. **Source:** [GLB-VI 896](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L896); [GLB-VI 905](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L905); [GLB-VI 932](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L932).

For infinite trace universe Σ^ω, safety P means each trace outside P has a finite prefix with no extension in P. Liveness means each finite prefix admits at least one extension in P. With prefix-cylinder topology these correspond to closed and dense sets respectively.

**Limits:** Historical Alpern–Schneider account; specify trace alphabet and whether universe is restricted to system-realizable executions. Terminated-run stuttering is a modeling choice.

**Provisional routes:** MF-A-0092, MF-A-0094; MDP-L-B01-18. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-02 — Safety–liveness decomposition

**Type:** Topology / candidate identity. **Source:** [GLB-VI 896](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L896); [GLB-VI 905](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L905).

For property P and closure C=cl(P), define L=P∪(Σ^ω\C). Then P=C∩L; L is dense in the prefix topology because any nonempty open cylinder disjoint from P lies outside C, and any cylinder meeting P meets L.

**Limits:** Historical theorem reported in Review VI, not independently qualified here. Does not supply an effective or useful decomposition for arbitrary representations.

**Provisional routes:** MF-A-0001, MF-A-0092, MF-A-0094; MDP-L-B01-11. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-03 — Finite-prefix verdicts and extension persistence

**Type:** Logic / information order. **Source:** [GLB-VI 898](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L898); [GLB-VI 909](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L909); [GLB-VI 932](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L932).

For finite word u with nonempty infinite extension set Ext(u), define T if Ext(u)⊆P, F if Ext(u)∩P=∅, U otherwise. For extension uv, Ext(uv)⊆Ext(u), so definite verdicts persist under the same interpretation.

**Limits:** Closed finite words have separate semantics; unknown observation completeness or resource failure not a temporal truth value. Relative feasible extension sets require nonemptiness.

**Provisional routes:** MF-A-0012, MF-A-0023, MF-A-0093; MDP-L-B01-14, MDP-L-B01-15. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-04 — Monitorability versus inevitable decision

**Type:** Logic / quantification. **Source:** [GLB-VI 898](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L898); [GLB-VI 905](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L905); [GLB-VI 932](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L932).

Monitorability in the reported prefix sense requires ∀u∃v such that uv is a good or bad prefix. This differs from every infinite execution eventually encountering a decisive prefix. F q has good prefixes after q, while an execution never seeing q can remain inconclusive indefinitely.

**Limits:** Unrestricted alphabet and usual infinite LTL interpretation. Global recurring response G(p⇒F q) is nonmonitorable in unrestricted traces; restrict system/clock assumptions before transferring.

**Provisional routes:** MF-A-0025, MF-A-0092, MF-A-0093; MDP-L-B01-21. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-05 — Scope boundaries and activation

**Type:** Definition / nonvacuity. **Source:** [GLB-VI 897](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L897); [GLB-VI 906](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L906); [GLB-VI 933](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L933); [GLB-VI 943](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L943).

Parameterize scope by activation and end events, endpoint inclusion, nested/repeated activation and behavior on missing delimiters. Universal obligations over no applicable occurrences are vacuous; report activation separately.

**Limits:** Between and after-until are different policies. State and event scope semantics differ. Do not treat missing event inventory as empty scope.

**Provisional routes:** MF-A-0037, MF-A-0038, MF-A-0088; MDP-L-B01-05. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-06 — Correlated response and occurrence matching

**Type:** Relation / cardinality. **Source:** [GLB-VI 897](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L897); [GLB-VI 906–907](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L906-L907); [GLB-VI 934](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L934).

For trigger occurrences T and response occurrences R, define allowed relation E⊆T×R using identity, scope and order. ∀t∈T∃r∈R E(t,r) does not imply existence of an injective matching covering T; two triggers may share one response.

**Limits:** If one-to-one response required, declare separate matching obligation; strict precedence, simultaneous response, retries and multiplicities are distinct.

**Provisional routes:** MF-A-0017, MF-A-0021, MF-A-0051, MF-A-0083; MDP-L-B02-01. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-07 — Deadline response as safety under clock assumptions

**Type:** Temporal / witness. **Source:** [GLB-VI 896](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L896); [GLB-VI 906–907](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L906-L907); [GLB-VI 939](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L939).

For trigger at τ, deadline τ+Δ and required response within declared interval, a complete observation through a trustworthy time beyond expiry with no matching response can be finite violation evidence.

**Limits:** Clock progress, boundary inclusion, effective deadline and observation completeness required. No claim that wall-clock waiting alone proves absence or child termination.

**Provisional routes:** MF-A-0028, MF-A-0036, MF-A-0092; MDP-L-B02-04. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-08 — Event observation and causal adequacy

**Type:** Correspondence / partial order. **Source:** [GLB-VI 904](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L904); [GLB-VI 907–908](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L907-L908); [GLB-VI 935](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L935).

For observation map O from executions to event records, exact temporal verdict recovery for property W requires W constant on fibers of O within scope. Causal precedence is not inferred merely from wall-clock timestamps or equal payloads.

**Limits:** Separate static dependency, model transition, causal event and proof graphs. Observer transparency and relevant completeness need independent evidence.

**Provisional routes:** MF-A-0009, MF-A-0014, MF-A-0060, MF-A-0092; MDP-L-B01-02. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-09 — Monitor retention and typed terminal verdicts

**Type:** State / evidence. **Source:** [GLB-VI 909](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L909); [GLB-VI 940](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L940); [GLB-VI 943](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L943).

If monitor state retains unresolved obligations P(u), discarding a pending item without an equivalent preserved summary can merge prefixes with different future verdicts. Require future-observation equivalence for such compression.

**Limits:** Retention budget, restart and authenticated close remain independent. No silent eviction, no Boolean collapse of incomplete/resource statuses.

**Provisional routes:** MF-A-0009, MF-A-0055, MF-A-0060, MF-A-0135; MDP-L-B01-15. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-10 — Finite-state reachability and shortest bad prefix

**Type:** Graph / verification. **Source:** [GLB-VI 900](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L900); [GLB-VI 910](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L910); [GLB-VI 936–937](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L936-L937).

For finite transition graph with initial set I and bad set B, safety within the model holds iff Reach(I)∩B=∅. BFS in a unit-transition explicit graph finds minimum transition-count bad prefix. An incomplete search is not a complete certificate.

**Limits:** Reachability model correspondence, feasible replay, exhaustive successor inventory and resources separate. Historical BFS experiment preserved in next item.

**Provisional routes:** MF-A-0044, MF-A-0092, MF-A-0094, MF-A-0141; MDP-L-B01-11, MDP-L-B01-18. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-11 — Cancellation/publication fencing

**Type:** Historical counterexample / transition guard. **Source:** [GLB-VI 900](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L900); [GLB-VI 911](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L911); [GLB-VI 937](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L937); [GLB-VI 943](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L943).

Historical state (checked,cancelled,published), initial 000. Check only at 000; cancel if not cancelled/published; publish if checked and not published. BFS reported 6 states/5 transitions and bad trace check,cancel,publish (111). Adding ¬cancelled to atomic publish guard reports 5 states/4 transitions and no bad state.

**Limits:** Executed synthetic BFS reported 2026-12-06, not rerun. Atomic modeled guard is not actual transactional or concurrent proof. Effective cancellation ordering, generation/ABA, current policy, evidence and uniqueness remain obligations.

**Provisional routes:** MF-A-0092, MF-A-0094, MF-A-0141, MF-A-0167; MDP-L-B01-18, MDP-L-B02-23. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-12 — Büchi product and accepting cycles

**Type:** Automata / graph. **Source:** [GLB-VI 910](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L910); [GLB-VI 936](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L936); [GLB-VI 943](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L943).

For finite transition model and Büchi automaton recognizing violating traces, a counterexample exists in the faithful product iff a reachable accepting state lies on a nonempty directed cycle (ordinary single Büchi acceptance, infinite path semantics). Witness consists of reachable prefix and repeatable loop.

**Limits:** Singleton SCC without self-loop insufficient. Generalized acceptance, fairness, terminal stuttering and abstract path correspondence separately qualify. No new automata construction.

**Provisional routes:** MF-A-0044, MF-A-0092, MF-A-0141; MDP-L-B01-18, MDP-L-B02-08. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-13 — Bounded counterexample exclusion

**Type:** Logic / completeness. **Source:** [GLB-VI 910](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L910); [GLB-VI 936](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L936).

If a faithful encoding of bad traces of length ≤k is unsatisfiable, it excludes those traces only. A complete finite reachability diameter bound, induction or other completeness certificate is needed for global safety.

**Limits:** SAT result needs replay; UNSAT proof/encoding qualification and solver UNKNOWN separate. Infinite LTL lasso bound is different from state-safety bound.

**Provisional routes:** MF-A-0025, MF-A-0036, MF-A-0094, MF-A-0141; MDP-L-B01-19. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-14 — Termination, fairness and ranking

**Type:** Order / progress. **Source:** [GLB-VI 912](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L912); [GLB-VI 938](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L938); [GLB-VI 943](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L943).

A strict descent in a well-founded order at every nonterminal step precludes infinite execution. Finite states alone do not ensure this: a reachable nonterminal self-loop permits an infinite run. Fairness can exclude specified schedules only when explicitly assumed.

**Limits:** Neutral transitions, blocking, retry, cleanup and wall-clock bounds separately prove. Safety of always-refuse does not imply admissible service.

**Provisional routes:** MF-A-0043, MF-A-0108, MF-A-0150, MF-A-0151; MDP-L-B01-12, MDP-L-B01-21. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-15 — Stutter and causal trace transformations

**Type:** Correspondence / counterexample. **Source:** [GLB-VI 913](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L913); [GLB-VI 941](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L941); [GLB-VI 943](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L943).

For a declared observation property W, admissible trace transformation T must satisfy W(T(t))=W(t) to preserve verdict. Inserting duplicate states may alter next-sensitive X p: word with first state ¬p, second p becomes ¬p,¬p,p.

**Limits:** Stutter equivalence for specific LTL fragments, causal reorder and irrelevant event projection require separately scoped proofs; preserve identities and fairness.

**Provisional routes:** MF-A-0009, MF-A-0060, MF-A-0092; MDP-L-B02-20. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-16 — Relational temporal properties

**Type:** Open research profile. **Source:** [GLB-VI 913](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L913); [GLB-VI 941](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L941).

Noninterference and related cross-run properties quantify over pairs or families of traces, not merely one observed word. Preserve common input/output projection, admissible pairs and comparison regime for later formalization.

**Limits:** Hyperproperty formalism, quantifier structure and monitorability not qualified; defer richer formalisms.

**Provisional routes:** MF-A-0009, MF-A-0060, MF-A-0092, MF-A-0104; MDP-L-B01-02. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen sources and qualify profile at M1e or selected M2–M4.

### MDP-L-B03-17 — Learning targets and label authority

**Type:** Logic / definition. **Source:** [GLB-VII 954](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L954); [GLB-VII 962–963](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L962-L963); [GLB-VII 989](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L989).

For target kind τ, background B and labeled examples E+,E−, a definite-program candidate H is consistent with the learning task if B∪H entails each positive and does not entail each negative. This non-entailment is not explicit logical negation.

**Limits:** Observed and authorized normative labels are distinct targets. Unknown, conflict, infeasibility and unsupported inputs do not become negatives. Historical Popper assumes independent background and no noisy labels.

**Provisional routes:** MF-A-0001, MF-A-0028, MF-A-0038, MF-A-0054; MDP-L-B02-06. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-18 — Finite hypothesis bias and objective relativity

**Type:** Enumeration / optimization. **Source:** [GLB-VII 954](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L954); [GLB-VII 964](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L964); [GLB-VII 990](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L990).

For finite grammar-generated hypothesis set H and objective c, optimum over consistent candidates minimizes c on that set only. Minimal total literals does not establish semantic uniqueness, intent or safety. Finiteness needs finite symbol/parameter domains and syntactic bounds.

**Limits:** Predicate invention, recursion and unbounded synthesis separate profiles. Grammar exhaustion is not proof of no intended specification.

**Provisional routes:** MF-A-0039, MF-A-0097, MF-A-0098, MF-A-0160; MDP-L-B01-04. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-19 — Entailment-ordered pruning

**Type:** Order / logic. **Source:** [GLB-VII 954](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L954); [GLB-VII 965](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L965); [GLB-VII 991](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L991); [GLB-VII 999](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L999).

For fixed B and positive semantics define H1≼H2 if consequences of B∪H1 are included in consequences of B∪H2 on target examples. If H2 misses reliable positive e then every H1≼H2 misses e; if H1 entails reliable negative e then every H2 above H1 entails e.

**Limits:** Require exact consequence order and unchanged background/examples; UNKNOWN not failure. No blanket transfer to negation/aggregates or arbitrary syntax inclusion.

**Provisional routes:** MF-A-0001, MF-A-0034, MF-A-0045, MF-A-0061; MDP-L-B02-06. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-20 — Nonseparable components and recursive pruning

**Type:** Counterexample / deferred profile. **Source:** [GLB-VII 954](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L954); [GLB-VII 965](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L965); [GLB-VII 991](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L991); [GLB-VII 999](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L999).

Example with background edge(a,b), edge(b,c): recursive clause reach(x,z)←edge(x,y),reach(y,z) derives no reach facts alone, but together with base reach(x,y)←edge(x,y) derives reach(a,c). Isolated failure need not justify elimination.

**Limits:** Illustrative reconstruction; Popper separability/optimality theorem conditions require primary-source qualification. Defer full safe pruning characterization.

**Provisional routes:** MF-A-0002, MF-A-0040, MF-A-0041, MF-A-0063; MDP-L-B02-07. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen sources and qualify profile at M1e or selected M2–M4.

### MDP-L-B03-21 — Version space and distinguishing input

**Type:** Set / identifiability. **Source:** [GLB-VII 958](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L958); [GLB-VII 966](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L966); [GLB-VII 990–992](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L990-L992).

For H finite, V(E)={h∈H: h agrees with all reliable labels in E}. Adding a consistent reliable label filters V; disagreement set for h,g is {x:h(x)≠g(x)}. Distinction requires feasible x and reliable target-specific label.

**Limits:** Unknown probe does not filter. Candidate frequencies are not calibrated probabilities; equivalence on feasible scope may prevent distinction.

**Provisional routes:** MF-A-0097, MF-A-0098, MF-A-0104, MF-A-0111; MDP-L-B01-03. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-22 — Observed versus normative hypothesis conflict

**Type:** Historical enumeration / counterexample. **Source:** [GLB-VII 958](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L958); [GLB-VII 963](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L963); [GLB-VII 966](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L966); [GLB-VII 989–990](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L989-L990).

Historical Boolean conjunction grammar over C,F,A has 8 subsets. Training 111→T,011→F,101→F retains C∧F and C∧F∧A. Probe 110 unknown retains both; observed T selects first, normative F selects second; mixing conflicting labels in one deterministic target leaves zero.

**Limits:** Executed synthetic enumeration reported 2026-12-06, not rerun. No actual repository publication rule, nor global optimality or intent inferred. Distinguishing input feasibility and independent authority remain required.

**Provisional routes:** MF-A-0038, MF-A-0097, MF-A-0098, MF-A-0104; MDP-L-B01-03, MDP-L-B02-05. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-23 — Temporal binding and strict response

**Type:** Logic / counting. **Source:** [GLB-VII 955](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L955); [GLB-VII 967](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L967); [GLB-VII 993](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L993); [GLB-VII 999](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L999).

Template with m event variables over n admissible labels has at most n^m assignments before restrictions when repeated bindings allowed. G(a⇒F a) is tautological under ordinary inclusive F; G(a⇒X F a) requires a strictly later a.

**Limits:** Finite closed log, terminal extension and open-prefix semantics distinct; bounded grammar does not bound actual evaluation cost.

**Provisional routes:** MF-A-0039, MF-A-0088, MF-A-0092; MDP-L-B01-04. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-24 — Support denominators and syntactic interestingness

**Type:** Statistics / scope. **Source:** [GLB-VII 955](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L955); [GLB-VII 967](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L967); [GLB-VII 993](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L993).

For supported simple template and eligible opportunities O, report satisfied count s, violations v, unknown u, and exclusions separately; if O≠∅, empirical s/|O| is not calibrated correctness or authority. No eligible opportunities yields no empirical rate.

**Limits:** Historical Texada zero-support convention confidence=1 not adopted. Arbitrary-formula interestingness approximate and may differ for equivalent syntax. No aggregation across incompatible scopes.

**Provisional routes:** MF-A-0088, MF-A-0090, MF-A-0091, MF-A-0099; MDP-L-B01-05, MDP-L-B01-23. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-25 — Directed counterexamples and adjudication

**Type:** Witness / logic. **Source:** [GLB-VII 956](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L956); [GLB-VII 968](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L968); [GLB-VII 994](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L994).

A checked feasible example contradicting universal descriptive h refutes h in scope. If the same checked behavior violates an independently authorized applicable obligation, preserve the obligation and investigate the behavior instead. Invalid oracle and spurious abstraction require different repairs.

**Limits:** No automatic constraint deletion, policy change or source repair. Directed generation only under isolation; historical DICE efficacy not transferred.

**Provisional routes:** MF-A-0036, MF-A-0038, MF-A-0052, MF-A-0092; MDP-L-B01-19. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-26 — Learned state merging and continuation equivalence

**Type:** Automata / representation. **Source:** [GLB-VII 956](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L956); [GLB-VII 969](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L969); [GLB-VII 995](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L995); [GLB-VII 999](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L999).

For histories u,v, merging them for future behavior W is exact only when W(uw)=W(vw) for every common admissible continuation w and admissibility agrees. Finite observed trace agreement does not establish this.

**Limits:** Finite-state learning and regular-language assumptions deferred; distinguish observed/generalized edges, preserve exceptions and history-dependent guards. No conformance claim from DICE.

**Provisional routes:** MF-A-0009, MF-A-0055, MF-A-0060, MF-A-0092, MF-A-0111; MDP-L-B01-17, MDP-L-B02-23. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

### MDP-L-B03-27 — Evaluation leakage and noncompensatory objectives

**Type:** Evaluation / deferred profile. **Source:** [GLB-VII 956](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L956); [GLB-VII 970](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L970); [GLB-VII 996](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L996).

Empirical F1=2TP/(2TP+FP+FN) when denominator positive; high aggregate F1 can coexist with failure on rare critical class. Protected hard requirements cannot be replaced by a scalar score unless explicitly justified.

**Limits:** Historical DICE scores retained in source; no new estimates. Split by lineage/family/seed/version; label leakage and observer purity independent. Defer estimands and statistical design.

**Provisional routes:** MF-A-0088, MF-A-0089, MF-A-0099, MF-A-0104; MDP-L-B01-23. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen sources and qualify profile at M1e or selected M2–M4.

### MDP-L-B03-28 — Version-bound pruning and termination

**Type:** Evidence / resource. **Source:** [GLB-VII 955](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L955); [GLB-VII 965](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L965); [GLB-VII 971](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L971); [GLB-VII 997](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L997).

For cache key equivalence ∼, reuse of prune decision Q requires x∼y⇒Q(x)=Q(y), including background, grammar, labels, scope and evaluator. Finite H bounds distinct enumerated candidates only if each enumeration/evaluation terminates and search progress is enforced.

**Limits:** Time limits, cancellation, unsupported and incomplete search are not no-solution. Preserve stale pruning and memoization invalidation; no autonomous work.

**Provisional routes:** MF-A-0025, MF-A-0043, MF-A-0060, MF-A-0061, MF-A-0160; MDP-L-B01-21, MDP-L-B01-22. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected candidates at M2–M4.

## 3. Reconciliation and disposition

All MF and prior L identifiers checked for existence only; no equivalence or proved dependency. Reconcile temporal prefix information order with B01-14/15, finite state safety with B01-11/18/19, signed SCCs with B02-08 (Büchi acceptance is different), correlation with B01-17/B02-01, reuse with B01-22/B02-23. Graph B03 evolution/invalidation and B06 integrity/transport remain related families to reconcile. Preserve safety/liveness vs service, closed trace vs prefix vs observer completeness, finite states vs termination, and descriptive versus normative labels. Historical experiments demonstrate only their stipulated tiny models. Deferred cross-run temporal semantics, nonseparable pruning and statistical evaluation retained with triggers; automata, time/fairness and learned-model claims require profile-specific later proof. No new canonical ID, OI closure, engineering or SGFS/S12 change.

## 4. Coverage

28 local PENDING groups (25 queued, 3 deferred), 47 distinct provisional MF links. Cumulative G129 + L75 = 204 before deduplication. Existing 169 canonical and 452 historical records preserved. Nine of thirteen GLB sections, 306 line positions, 46 distinct source IDs with some reading (39 read for intake, seven partial), unchanged source count. Remaining VI/VII alternatives and unread VIII–XI plus other OI ranges and previous G/S residuals retained. Next B04 VIII–IX, then X–XI subject to density. Original frozen manifests and B06 checkpoint unchanged.

Machine-readable companion: [M1c-B03-logic-items.json](M1c-B03-logic-items.json).
