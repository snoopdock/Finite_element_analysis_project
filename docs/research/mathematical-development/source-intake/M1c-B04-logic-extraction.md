# MDP-M1c-B04 — Synthesis, abstraction refinement, argumentation and epistemic evidence

2026-12-13 | Mathematical intake only; M1c IN_PROGRESS. Parent 1713f04861a85a57e01d73a13470acc3433da8a8. Initial extraction baseline c7e57aea4c7109118076c8ba3cf032cd5ca222c5; concurrent Graphify-only update preserved during publication. Research on main, stage1 read-only; M1a preservation rule controls.

## 1. Source and evidence envelope

[M1A-E-0374 Review VIII](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1007-L1064), [Review IX](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1065-L1124), blob `b1500732e3f81b0293f42b03a0c934bad6d4d539` at frozen ref `9bd319c3a9942327378735d5f1177d678539ba70`. Two sections, 118 line positions of same previously partially examined source. Interleaved 6D.2 note at line1062 retained as context. No new manifest ID. VIII reports selected Alur et al. SyGuS, Garg et al. ICE and Hu et al. unrealizability primary sections; ICE screenshot accessible historically, SyGuS screenshot failed, alternate text, Hu publisher HTML. IX reports selected Dung, Green/Karvounarakis/Tannen and Necula primary text and screenshots. Original citations, empirical metrics, limitations and soundness direction preserved, not independently verified here. Four historical finite enumerations (32-state-subset,16 observation-subset,512 attack-graph,8 failure-set) retained as reported executions, not rerun or actual repository defects. GLB-OI-52–69 remain open. No new experiments, primary-source reading, independent proof, engineering or authorization. New scoped reconstructions explicitly distinguished from author claims.

## 2. Local mathematical intake

### MDP-L-B04-01 — Grammar-relative synthesis and fixed obligations

**Type:** Logic / definition. **Source:** [GLB-VIII 1013](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1013); [GLB-VIII 1021–1022](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1021-L1022); [GLB-VIII 1048](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1048).

For admitted domain D, theory T, grammar language H and fixed specification Φ, synthesis seeks h∈H with ∀x∈D Φ(h,x). Changing D, T, H or Φ changes the problem; an empty D makes universal satisfaction vacuous.

**Limits:** Separate discovery, CEGIS, ICE, CEGAR and remediation; grammar membership and source realization do not follow from solver satisfaction. Historical SyGuS profile only.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0037, MF-A-0038, MF-A-0039, MF-A-0097; MDP-L-B03-17, MDP-L-B03-18. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-02 — CEGIS version-space descent

**Type:** Order / termination. **Source:** [GLB-VIII 1013](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1013); [GLB-VIII 1023](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1023); [GLB-VIII 1049](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1049).

For fixed finite H and accumulated validated counterexamples E, let V(E)={h∈H:∀x∈E Φ(h,x)}. A genuine counterexample to current h∈V(E) yields V(E∪{x})⊊V(E). At most |H| distinct candidates can be rejected before exhaustion.

**Limits:** Requires sound evaluation, preserved constraints, complete candidate enumeration for no-solution, and terminating solver calls for algorithmic termination; finite candidate count is not a time bound.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0025, MF-A-0043, MF-A-0097, MF-A-0160; MDP-L-B03-21, MDP-L-B03-28. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-03 — Sample equivalence versus contextual equivalence

**Type:** Equivalence / refinement. **Source:** [GLB-VIII 1013](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1013); [GLB-VIII 1028](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1028); [GLB-VIII 1053](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1053).

Define h∼E g iff evaluations agree for every x∈E under fixed semantics. E⊆E' implies ∼E'⊆∼E. Equal sample behavior need not imply global contextual equivalence; pruning one representative may be unsound after adding examples unless alternatives are recoverable.

**Limits:** Require type, evaluation order, error and arithmetic profile; preserve enumeration restart/reopening. Permanent pruning needs a different proof.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0009, MF-A-0055, MF-A-0060, MF-A-0061, MF-A-0111; MDP-L-B03-21, MDP-L-B03-28. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-04 — Initiation, consecution and safety sufficiency

**Type:** Logic / inductive invariant. **Source:** [GLB-VIII 1014](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1014); [GLB-VIII 1024](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1024); [GLB-VIII 1050](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1050).

For initial I, transition R, bad B and candidate H⊆S, require I⊆H, R[H]⊆H, H∩B=∅. These imply Reach(I)⊆H and safety in the declared transition model.

**Limits:** Model correspondence remains separate; safety can hold even if a particular candidate is not inductive. No new proof qualification.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0092, MF-A-0094, MF-A-0141; MDP-L-B01-11, MDP-L-B03-10. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-05 — ICE feedback is a relational constraint

**Type:** Logic / counterexample. **Source:** [GLB-VIII 1014](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1014); [GLB-VIII 1024](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1024); [GLB-VIII 1050](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1050); [GLB-VIII 1058](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1058).

Initiation failure at s requires H(s); safety-sufficiency failure at s requires ¬H(s); failed consecution at (s,t) requires H(s)⇒H(t). The last permits excluding s or including t; neither endpoint is arbitrarily forced by the implication alone.

**Limits:** Proof-state labels are not actual reachability labels; teacher honesty and transition correspondence are required. Multi-premise/multi-location extensions not reduced to binary edges without qualification.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0036, MF-A-0038, MF-A-0094, MF-A-0141; MDP-L-B03-17, MDP-L-B03-25. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-06 — Least solution of finite ICE implication constraints

**Type:** Graph / closure. **Source:** [GLB-VIII 1024](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1024); [GLB-VIII 1050](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1050).

For finite S, required positives P, forbidden negatives N and implication edges E, let C=Reach_E(P) including P. A satisfying set H must contain C and avoid N. Such H exists iff C∩N=∅; C is then least by inclusion.

**Limits:** Unrestricted subsets, positive unary implications only. Restricted grammar may fail to express C or any satisfying H; multi-premise Horn closure is a different profile.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0002, MF-A-0040, MF-A-0041, MF-A-0044, MF-A-0094; MDP-L-B02-07, MDP-L-B03-10. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-07 — Five-state invariant enumeration

**Type:** Historical experiment / counting. **Source:** [GLB-VIII 1017](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1017); [GLB-VIII 1024](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1024); [GLB-VIII 1050](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1050); [GLB-VIII 1058](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1058).

Source reports S={start,ready,optional,successor,bad}, I={start}, B={bad}, edges start→ready, ready→ready, optional→successor, successor→successor, bad→bad. Of 32 subsets, 8 meet initiation/safety, 6 also satisfy optional→successor, and 3 also satisfy start→ready. Exactly three fully inductive safe sets: {start,ready}, {start,ready,successor}, {start,ready,optional,successor}.

**Limits:** Historical executed synthetic enumeration 2026-12-06, not rerun. Optional region unreachable; count is not actual repository or solver performance.

**Formulation:** Source-reported historical executed experiment; not rerun.

**Provisional routes:** MF-A-0094, MF-A-0141; MDP-L-B03-10. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-08 — Observation-constrained invariant expressibility

**Type:** Historical experiment / representation. **Source:** [GLB-VIII 1017](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1017); [GLB-VIII 1026](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1026); [GLB-VIII 1052](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1052); [GLB-VIII 1058](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1058).

For observation map o:S→O, predicates of form o⁻¹(Q) are constant on fibers. In the five-state model o(start)=0,o(ready)=o(bad)=1,o(optional)=2,o(successor)=3. Initiation and consecution force ready into H; fiber saturation forces bad into H, contradicting safety. Source reports 0 of 16 observation subsets feasible although concrete safety holds.

**Limits:** Historical enumeration not rerun. Splitting ready/bad restores an expressible invariant in this model, not a guarantee for arbitrary refinement or grammars.

**Formulation:** Source-reported historical executed experiment; not rerun.

**Provisional routes:** MF-A-0009, MF-A-0055, MF-A-0056, MF-A-0094, MF-A-0095; MDP-L-B01-10, MDP-L-B01-20. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-09 — Least closure with forced observation fibers

**Type:** Graph / candidate extension. **Source:** [GLB-VIII 1024](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1024); [GLB-VIII 1026](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1026); [GLB-VIII 1052](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1052).

For unrestricted observation-subset predicates and unary implications, augment E by both directions between states in each observation fiber. Then reachable closure of required positives under augmented E is least saturated inductive set; feasibility iff it avoids forbidden negatives.

**Limits:** Scoped reconstruction extending the source's fiber collision example, not author theorem attribution. Finite state, fixed observation, unrestricted subset grammar and exact edges required; efficient quotient construction and proof deferred to M2–M4.

**Formulation:** Scoped intake reconstruction extending source; not independent proof or author attribution.

**Provisional routes:** MF-A-0009, MF-A-0044, MF-A-0055, MF-A-0057, MF-A-0094; MDP-L-B01-20, MDP-L-B03-10. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-10 — Finite-sample unrealizability certificate

**Type:** Logic / quantifiers. **Source:** [GLB-VIII 1015](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1015); [GLB-VIII 1025](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1025); [GLB-VIII 1051](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1051); [GLB-VIII 1058](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1058).

If some finite E⊆D has ∀h∈H ∃x∈E ¬Φ(h,x), then ∀h∈H ∃x∈D ¬Φ(h,x). Converse can fail for infinite H: integer constant c required greater than every integer x; each finite E admits a c but the whole D does not.

**Limits:** Historical Hu et al. result; complete candidate exclusion and faithful encoding needed. For finite H with each h refutable a finite witness set exists, but obtaining it is not guaranteed.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0001, MF-A-0025, MF-A-0036, MF-A-0097; MDP-L-B03-13, MDP-L-B03-18. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-11 — Synchronized grammar evaluation and negative certificate encoding

**Type:** Open research profile. **Source:** [GLB-VIII 1015](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1015); [GLB-VIII 1025](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1025); [GLB-VIII 1051](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1051).

Represent a single grammar expression evaluated across all sample inputs; independent per-input expression choices change the quantifier order. Historical Hu et al. reduction encodes shared expression evaluation as nondeterministic recursive program reachability.

**Limits:** Full encoding theorem, recursion, soundness direction and solver capabilities require primary-text qualification. Preserve nope reported 59/132 restricted LIA variants; no performance transfer or general decidability claim.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0013, MF-A-0036, MF-A-0092, MF-A-0141; MDP-L-B02-14, MDP-L-B03-13. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen primary sources and qualify profile at M1e or selected M2–M4.

### MDP-L-B04-12 — Coupled refinement without weakening specification

**Type:** Abstraction / correspondence. **Source:** [GLB-VIII 1022](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1022); [GLB-VIII 1026](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1026); [GLB-VIII 1052](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1052).

For reachable behavior R and overapproximations C,C', a sound sharpening obeys R⊆C'⊆C in a common concrete universe. A refined observation partition may enlarge the expressible predicate family via finer fibers, while the fixed authoritative specification remains unchanged.

**Limits:** State inclusion alone not path-level CEGAR proof. Separate abstraction changes, grammar enlargement, source repair and true counterexample. Nested budgets and termination separately required.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0009, MF-A-0012, MF-A-0094, MF-A-0095; MDP-L-B01-20, MDP-L-B03-13. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-13 — Synthesized oracle validity versus discrimination

**Type:** Logic / testing. **Source:** [GLB-VIII 1027](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1027); [GLB-VIII 1054](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1054).

An always-true relation satisfies every observed pair but cannot detect any violation. Synthesis of a relation R requires both validity on intended transformations and a separately declared discrimination objective/known-answer controls.

**Limits:** No automatic approval of boundary summaries or repair proposals. Independent source realization, admissibility and nonvacuity required.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0037, MF-A-0038, MF-A-0060, MF-A-0092; MDP-L-B02-15, MDP-L-B02-24. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-14 — Feasibility before optimality

**Type:** Optimization / certificate. **Source:** [GLB-VIII 1015](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1015); [GLB-VIII 1029](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1029); [GLB-VIII 1055](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1055).

For feasible set F={h∈H:∀x∈D Φ(h,x)} and declared cost c, h* is optimal iff h*∈F and no g∈F has c(g)<c(h*). Feasible best-so-far is not an optimality certificate.

**Limits:** Preserve ties/Pareto alternatives and hard noncompensatory requirements. No scalar score overrides safety, authority or coverage; no library performance competition.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0007, MF-A-0079, MF-A-0098, MF-A-0108; MDP-L-B03-18, MDP-L-B03-27. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-15 — Synthesis witness binding and independent checker

**Type:** Correspondence / evidence. **Source:** [GLB-VIII 1021](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1021); [GLB-VIII 1023](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1023); [GLB-VIII 1030](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1030); [GLB-VIII 1056](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1056).

A SAT witness must satisfy the actual encoded violation predicate under declared theory and map to the claimed domain. UNSAT certificate concerns its bound formula; it does not alone show encoding fidelity. Grammar and specification version bind every feedback decision.

**Limits:** Shared encoding faults can defeat both candidate and verifier; preserve checked status versus reported result, malformed/unknown/late outcomes. No arbitrary executable candidates.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0013, MF-A-0036, MF-A-0052, MF-A-0135; MDP-L-B02-14, MDP-L-B03-13. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-16 — Conjunctive inference and alternative proof structure

**Type:** Logic / hypergraph. **Source:** [GLB-IX 1071](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1071); [GLB-IX 1083–1084](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1083-L1084); [GLB-IX 1110](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1110).

For rule application with premise set P and conclusion c, derivability requires every premise in P, not one path into c. Alternative applications may each suffice. Reified application vertex or typed hyperedge must preserve premises, substitutions and scope.

**Limits:** Grounded roots and valid inference rules separate; cyclic derivation relation not proof by itself. Invalid proof does not refute conclusion.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0008, MF-A-0015, MF-A-0019, MF-A-0032, MF-A-0041; MDP-L-B02-07, MDP-L-B02-11. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-17 — Defense operator and extension definitions

**Type:** Argumentation / definition. **Source:** [GLB-IX 1071](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1071); [GLB-IX 1077](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1077); [GLB-IX 1087](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1087).

For finite argument graph (A,R), D(S)={a:∀b(bRa⇒∃c∈S cRb)}. Conflict-free: no internal attack. Admissible: conflict-free and S⊆D(S). Complete: admissible and S=D(S). Preferred: inclusion-maximal admissible. Stable: conflict-free and attacks every outsider.

**Limits:** Historical Dung semantics; graph-relative argument acceptance not premise truth or authority. Attacks must be independently scoped; incomplete objections limit conclusions.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0002, MF-A-0043, MF-A-0079; MDP-L-B02-07. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-18 — Grounded defense iteration and least complete extension

**Type:** Fixed point / argumentation. **Source:** [GLB-IX 1071](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1071); [GLB-IX 1077](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1077); [GLB-IX 1087](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1087); [GLB-IX 1114](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1114).

D is monotone under subset order: any defender in S remains in supersets. On finite A, iteration from ∅ ascends and stabilizes. Historical Dung result identifies grounded extension as least complete extension, hence intersection of complete extensions.

**Limits:** Monotone iteration fixed graph only; identification with complete extensions needs admissibility proof, not monotonicity alone. No independent theorem qualification.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0002, MF-A-0042, MF-A-0043; MDP-L-B01-12, MDP-L-B02-07. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-19 — Grounded versus skeptical preferred acceptance

**Type:** Historical experiment / counterexample. **Source:** [GLB-IX 1077](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1077); [GLB-IX 1087](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1087); [GLB-IX 1114](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1114); [GLB-IX 1120](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1120).

Source reports enumeration of 512 labeled three-node digraphs with loops, all 8 subsets per graph: 0 grounded/intersection-complete mismatches; 123 grounded/intersection-preferred differences; 282 graphs lack stable extensions. Example edges 1→2,2→1,2→2, isolated 0 gives grounded {0}, complete {0},{0,1}, unique preferred/stable {0,1}.

**Limits:** Historical synthetic exhaustive enumeration not rerun; not distribution of project disputes or proof of general theorem. Algorithms share defense definition; independent known answers needed.

**Formulation:** Source-reported historical executed experiment; not rerun.

**Provisional routes:** MF-A-0043, MF-A-0079, MF-A-0098; MDP-L-B02-07. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-20 — Extension quantifiers and nonexistence

**Type:** Logic / nonvacuity. **Source:** [GLB-IX 1071](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1071); [GLB-IX 1077](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1077); [GLB-IX 1087](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1087); [GLB-IX 1114](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1114).

For nonempty family Ext of selected extensions, credulous acceptance is membership in ⋃Ext and skeptical acceptance in ⋂Ext. Empty Ext makes a universal condition vacuous, not affirmative assurance. A self-attacking singleton has no stable extension.

**Limits:** Explicit regime and completeness required; grounded empty is distinct from no stable extension. No epistemic or normative truth inferred.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0037, MF-A-0079, MF-A-0093; MDP-L-B01-16, MDP-L-B03-05. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-21 — Nonmonotone revision across attack graphs

**Type:** Graph / evolution. **Source:** [GLB-IX 1077](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1077); [GLB-IX 1088](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1088); [GLB-IX 1115](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1115).

Grounded acceptance is not monotone under graph extension: isolated A gives {A}; add B→A gives {B}; add C→B gives {A,C}. Fixed-graph monotonicity of D does not imply monotonicity across versions.

**Limits:** Historical example; preserve original and current dispositions separately, revalidate after evidence/attack changes. No generic incremental algorithm claim.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0061, MF-A-0070, MF-A-0080; MDP-L-B01-22, MDP-L-B02-23. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-22 — Positive provenance semiring operations

**Type:** Algebra / representation. **Source:** [GLB-IX 1072](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1072); [GLB-IX 1085](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1085); [GLB-IX 1111](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1111).

For positive relational algebra with annotations in commutative semiring K, alternative derivations combine by + and joint inputs by ×; N[X] retains polynomial multiplicity. Boolean availability is a different projection; e.g. x+x≠x in N[X] but equal under Boolean idempotent addition.

**Limits:** Historical Green et al. profile; token identity, multiplicity and supported fragment needed. Semiring values not probability or independence without extra assumptions.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0015, MF-A-0030, MF-A-0063, MF-A-0116; MDP-L-B02-11. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-23 — Recursive provenance and potentially infinite proof multiplicity

**Type:** Open research profile. **Source:** [GLB-IX 1072](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1072); [GLB-IX 1085](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1085); [GLB-IX 1111](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1111).

With positive rules a←base and a←a, a can have finite grounded truth while infinitely many derivation trees arise by repeated application. Finite polynomial representation need not retain all multiplicities.

**Limits:** Historical formal-power-series/omega-continuity result requires later examination. Negation, aggregates, absence and defeasible provenance separately qualify; no naive path counting.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0002, MF-A-0041, MF-A-0063, MF-A-0160; MDP-L-B02-07, MDP-L-B03-20. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen primary sources and qualify profile at M1e or selected M2–M4.

### MDP-L-B04-24 — Shared-root support and minimal disabling sets

**Type:** Historical experiment / Boolean lineage. **Source:** [GLB-IX 1079](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1079); [GLB-IX 1085–1086](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1085-L1086); [GLB-IX 1112](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1112).

For P=(r∧a)∨(r∧b)=r∧(a∨b), source reports all 8 failure subsets tested: support survives ∅,{a},{b}; fails {r},{a,b},{r,a},{r,b},{r,a,b}. Inclusion-minimal disabling sets {r} and {a,b}.

**Limits:** Historical executed synthetic experiment not rerun. Boolean availability not truth probability, independence or actual common-mode fault; completeness of root inventory critical.

**Formulation:** Source-reported historical executed experiment; not rerun.

**Provisional routes:** MF-A-0030, MF-A-0063, MF-A-0075, MF-A-0076, MF-A-0109; MDP-L-B02-11. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-25 — Minimal disabling sets as hitting sets

**Type:** Combinatorics / candidate extension. **Source:** [GLB-IX 1086](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1086); [GLB-IX 1112](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1112).

For finite nonempty complete family S of positive conjunctive supports, loss set D disables all supports iff ∀s∈S D∩s≠∅. Inclusion-minimal disabling sets are minimal hitting sets of S. An empty support cannot be disabled by root deletion.

**Limits:** Scoped reconstruction; distinguish inclusion-minimal from minimum-cardinality and graph vertex cuts. Unknown roots and nonmonotone dependencies invalidate transfer.

**Formulation:** Scoped intake reconstruction extending source; not independent proof or author attribution.

**Provisional routes:** MF-A-0030, MF-A-0075, MF-A-0076; MDP-L-B02-11, MDP-L-B03-18. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-26 — Proof-carrying evidence and statement binding

**Type:** Correspondence / trust boundary. **Source:** [GLB-IX 1073](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1073); [GLB-IX 1089–1090](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1089-L1090); [GLB-IX 1116](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1116); [GLB-IX 1118](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1118).

A certificate checker verifies a proof against a particular formula, assumptions and theory. Transfer to repository claim requires an independently justified mapping from pinned source/semantic obligation to that formula, plus binding of artifact and verifier identities. Proof of a different formula cannot substitute.

**Limits:** Historical PCC analogy, not implementation. Signature/hash authenticates identity/integrity under trust assumptions, not truth. No blanket cheap proof checking claim.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0013, MF-A-0032, MF-A-0036, MF-A-0052, MF-A-0135; MDP-L-B02-14, MDP-L-B03-13. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

### MDP-L-B04-27 — Epistemic status product and conflict diagnosis

**Type:** Logic / open research. **Source:** [GLB-IX 1083](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1083); [GLB-IX 1087](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1087); [GLB-IX 1090–1091](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1090-L1091); [GLB-IX 1113](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1113); [GLB-IX 1117](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1117).

Represent verification status, support coverage, argumentation label, authority, freshness and execution status as distinct typed coordinates. Checked contrary claims under common semantics trigger diagnosis; missing support is not negation.

**Limits:** Paraconsistent/modal/epistemic calculi deferred; no general truth algebra selected, no explosion from conflicting evidence and no arbitrary priority. Scope mismatch may not be contradiction.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0010, MF-A-0023, MF-A-0038, MF-A-0054, MF-A-0068; MDP-L-B01-15, MDP-L-B03-17. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen primary sources and qualify profile at M1e or selected M2–M4.

### MDP-L-B04-28 — Proof slicing and lineage completeness

**Type:** Representation / preservation. **Source:** [GLB-IX 1084–1085](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1084-L1085); [GLB-IX 1092](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1092); [GLB-IX 1110](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1110); [GLB-IX 1118](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1118); [GLB-IX 1120](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L1120).

A slice certifying one derivation must retain every conjunctive premise, admissible root, rule application and scope mapping for that derivation. It need not retain all alternative derivations; thus proof sufficiency differs from complete lineage or all disabling cuts.

**Limits:** Bounded acyclic certificate profile; recursive proof/circuit semantics, explanation optimality and resource bounds separate. No heuristic acceptance or auto-authorization.

**Formulation:** Source-derived obligation or scoped reconstruction; not independently qualified.

**Provisional routes:** MF-A-0008, MF-A-0009, MF-A-0030, MF-A-0041, MF-A-0135; MDP-L-B01-08, MDP-L-B02-21. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize selected mathematics at M2–M4.

## 3. Reconciliation obligations

All canonical and prior L IDs checked for existence, not mathematical equivalence. Reconcile ICE closure and observation saturation with MF-A-0009/0044/0055/0094, B01 abstraction/inductive cover and B03 finite verification; CEGIS descent with B03 version space; finite-sample unrealizability with bounded exclusion but distinguish quantifier directions. Grounded defense iteration and positive Horn closure both use monotone operators but differ in semantic domain and obligations. Reconcile positive lineage and hitting sets with MF-A-0030/0063/0075/0076 and B02 support retraction. Proof slice sufficiency is not complete provenance or evidential independence. Retain alternative recursive/epistemic semantics, finite-sample recursive encoding and all other unresolved profiles for primary-source qualification; no claims of new theorems. The two scoped extensions (fiber-saturated closure and hitting sets) are pending reconstructions, not proof promotion. No OI closure, engineering, SGFS/S12 or canonical allocation.

## 4. Coverage

28 new PENDING local groups (25 queued, 3 deferred), 50 provisional canonical references. Cumulative G129 + L103 = 232 local groups before deduplication; 169 canonical candidates and 452 historical grouped records preserved. Eleven of thirteen GLB lineage sections, 424 line positions; 46 distinct source IDs with reading (39 read for intake,7 partial) unchanged. Remaining X–XI and other OI ranges plus prior G/S residuals explicitly retained. B05 X–XI planned; XI is longer and may require separate finite sub-batch. Frozen manifests and B06 coverage checkpoint unchanged.

Machine-readable companion: [M1c-B04-logic-items.json](M1c-B04-logic-items.json).
