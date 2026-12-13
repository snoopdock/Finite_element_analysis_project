# MDP-M1c-B01 — Logic-bug discovery, Reviews I–III and shared foundations

2026-12-13 | Mathematical intake only; M1c IN_PROGRESS. Parent e53d0c6ef100b9eb993ff054f2125cf1197aaf65; B06 verified at 5afe005ce391f4c649728ffd8b2e0a3e7216eb28. Main research documentation; stage1 read-only. MDP-M1a preservation rule controls.

## 1. Source and reading envelope

[M1A-E-0374, exact OI-15 lines 701–779](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L701-L779), Git blob `b1500732e3f81b0293f42b03a0c934bad6d4d539`, retrieved directly at frozen stage1 ref `9bd319c3a9942327378735d5f1177d678539ba70`. Five disjoint lineage sections GLB-COMMON-1, GLB-I, GLB-II, GLB-III, GLB-COMMON-2, 79 line positions. One shared composite source record partially examined for mathematical intake, not five independent documents or complete OI reading. M1b coverage ledger retained unchanged as historical checkpoint; this batch appends reading state. Reviews IV–XI and other OI ranges explicitly retained in JSON. Existing 239 deferred graph records and 106 provisional cross-stream routes are not closed or recategorized by this intake.

The source's eleven planned stages, revision-3 mechanisms R3.01–R3.10, and GLB-OI-01–17 all remain open; no finding, engineering acceptance or OI closure. Earlier Review I reports research leads on query partitioning, metamorphic relations, injective/surjective transformations and cutting; Review II links dynamic invariant checking, CPG and graph generating dependency mining; Review III reports selected Cousot, Sagiv/Reps/Wilhelm and Clarke et al. sections. These are **historical source-report claims**, not new primary-source inspections. Original references and limitations (including failed screenshot retrieval for two PDFs) retained in OI-15; no replication or fresh literature review. The equations and tiny examples below are our scoped intake reconstructions unless explicitly described otherwise. They are not new independently qualified proofs or attributed author theorems.

## 2. Local mathematical intake

### MDP-L-B01-01 — Authorized semantic violation versus anomaly

**Type:** Definition / correspondence. **Source:** [GLB-COMMON-1 706–708](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L706-L708); [GLB-COMMON-1 716–717](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L716-L717); [GLB-COMMON-1 722](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L722); [GLB-II 735](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L735).

For authoritative domain X, applicability A(x) and justified obligation P(x), the candidate violation set is {x∈X | A(x) ∧ ¬P(x)}. Admission also requires authority and checked source realization. An unusual represented pattern is not sufficient.

**Limits:** This is a proposed scoped definition, not a universal definition of all defects or evidence that a deployed bug exists.

**Provisional routes:** MF-A-0038, MF-A-0052; MDP-G-B02-08, MDP-G-B02-09. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-02 — Four semantic views and adequacy of observation

**Type:** Representation / correspondence. **Source:** [GLB-COMMON-1 706–708](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L706-L708); [GLB-COMMON-1 721](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L721); [GLB-II 735](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L735); [GLB-COMMON-2 746](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L746).

Intended, implemented, represented and observed semantics need separate domains and versioned relations. For a resolved target P and representation r, exact recovery of P requires constancy on fibers of r. A failed correspondence may be a representation fault rather than a source violation.

**Limits:** Do not presume total maps, equal authority, or global recoverability. Fault domains are not proven mutually exclusive.

**Provisional routes:** MF-A-0009, MF-A-0014, MF-A-0052; MDP-G-B02-06, MDP-G-B02-19. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-03 — Empirical invariance does not imply normative validity

**Type:** Hypothesis / counterexample. **Source:** [GLB-COMMON-1 708](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L708); [GLB-COMMON-1 722–723](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L722-L723); [GLB-II 735](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L735); [GLB-COMMON-2 758](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L758); [GLB-COMMON-2 760](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L760); [GLB-COMMON-2 764](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L764); [GLB-COMMON-2 766](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L766).

For observed T⊂D, ∀x∈T P(x) does not in general imply ∀x∈D P(x), and even the latter cannot supply authorization. Illustration: D={0,1}, T={0}, P(x)=(x=0). A systematic incorrect behavior can satisfy a mined descriptive predicate.

**Limits:** Illustrative reconstruction; no empirical estimates or assertion that authorization is a logical theorem. Keep discovery, verification, applicability and authority separate.

**Provisional routes:** MF-A-0034, MF-A-0036, MF-A-0038; MDP-G-B04-06, MDP-G-B02-09. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-04 — Finite hypothesis grammar and excluded properties

**Type:** Enumeration / bound. **Source:** [GLB-COMMON-1 717](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L717); [GLB-COMMON-1 723](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L723); [GLB-II 735](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L735); [GLB-COMMON-2 759](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L759); [GLB-COMMON-2 765](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L765).

For m finite primitive tokens and strings of length at most k, the syntactic candidate count is at most Σ_{i=0}^k m^i before well-formedness filtering. A finite grammar alone may generate infinitely many strings without length/depth and parameter bounds. Exhaustion of a grammar is not exhaustion of all properties.

**Limits:** Illustrative finite-token profile; semantic parameter domains, candidate enumeration completeness, equivalence and resource cost need separate definition. Rare obligations not excluded by frequency.

**Provisional routes:** MF-A-0039, MF-A-0097, MF-A-0160; MDP-G-B06-13. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-05 — Conditional truth and applicable population

**Type:** Logic / nonvacuity. **Source:** [GLB-COMMON-1 717](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L717); [GLB-COMMON-1 722–723](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L722-L723); [GLB-COMMON-2 749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L749); [GLB-COMMON-2 760](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L760).

For fixed finite D and A,P, the universal A⇒P holds if the violating set is empty, including when A has empty extension. Report |{x:A(x)}| separately; an unknown applicable population cannot be equated with zero. A zero denominator gives no empirical satisfaction rate.

**Limits:** Classical illustrative profile, not an argument that vacuous propositions are false. Applicability and coverage may themselves be unresolved.

**Provisional routes:** MF-A-0037, MF-A-0038, MF-A-0088; MDP-G-B03-17. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-06 — Metamorphic relations constrain paired observations

**Type:** Testing / correspondence. **Source:** [GLB-COMMON-1 718–720](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L718-L720); [GLB-I 733](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L733); [GLB-COMMON-2 762](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L762).

For operation F, admissible source x, transformation T and declared relation R, a metamorphic obligation is R(F(x),F(T(x))) under its preconditions. Failure falsifies that obligation for the measured pair if both executions and oracle are faithful. Passing does not prove F correct.

**Limits:** Do not transfer database-specific transformation theorems to repository operations. Review V will examine specific relation classes; all B05 profiles retained.

**Provisional routes:** MF-A-0060, MF-A-0092; MDP-G-B05-11, MDP-G-B05-12, MDP-G-B05-13, MDP-G-B05-14, MDP-G-B05-15, MDP-G-B05-16, MDP-G-B05-17, MDP-G-B05-18. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-07 — Backend agreement and common-mode error

**Type:** Testing / counterexample. **Source:** [GLB-COMMON-1 708](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L708); [GLB-COMMON-1 719](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L719); [GLB-I 733](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L733); [GLB-COMMON-2 762](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L762).

Agreement f(x)=g(x) on shared scope does not imply either equals intended F(x); e.g. both constant 0 while F(x)=1. Adapter receipts also do not establish actual native execution. Independent expected values and witnessed mutation activation address distinct obligations.

**Limits:** Independence is scoped, not guaranteed by different libraries or languages. No performance comparison, measured fault or new experiment.

**Provisional routes:** MF-A-0092, MF-A-0135; MDP-G-B04-05, MDP-G-B04-06, MDP-G-B05-09, MDP-G-B05-20. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-08 — Operation-specific slicing and graph cutting

**Type:** Representation / preservation. **Source:** [GLB-COMMON-1 720](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L720); [GLB-I 733](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L733); [GLB-COMMON-2 757](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L757); [GLB-COMMON-2 769](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L769).

For slice S(G) and observation W(G), exact recovery requires W factor through S on stated scope. An induced subgraph can lose a path through an omitted intermediate node; boundary summaries may suffice only for a defined operation and proof.

**Limits:** Illustrative path example a→b→c, omit b; no general graph-cutting oracle or new literature theorem asserted. Specific Review V cutting obligations deferred to B02.

**Provisional routes:** MF-A-0009, MF-A-0022, MF-A-0060; MDP-G-B03-09, MDP-G-B03-14. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-09 — Typed relation composition is not arbitrary transitivity

**Type:** Logic / composition. **Source:** [GLB-COMMON-1 716](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L716); [GLB-COMMON-1 721](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L721); [GLB-II 735](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L735); [GLB-COMMON-2 761](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L761).

A path of relations R:A→B and S:B→C supports membership in S∘R when shared witness is valid. Deriving a named target T requires S∘R⊆T under admitted semantics; path existence alone cannot establish that rule.

**Limits:** Set-relational illustrative profile, not a claim all graph edges are composable or transitive. Preserve identity, direction, type and witness scope.

**Provisional routes:** MF-A-0013, MF-A-0102; MDP-G-B02-01, MDP-G-B02-19. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-10 — Exact, over-, under- and unqualified representation

**Type:** Abstraction / definition. **Source:** [GLB-COMMON-1 721](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L721); [GLB-III 738](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L738); [GLB-COMMON-2 746](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L746); [GLB-COMMON-2 769](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L769).

For fixed concrete target set R and concretized abstract result C, exact means C=R, overapproximation R⊆C, underapproximation C⊆R; neither inclusion follows from an unqualified label. With R⊆C, C∩B=∅ suffices for safety; with C⊆R a member of C∩B supplies a model-level bad state.

**Limits:** Set-based reconstruction for common universe and fixed bad-state predicate. Source correspondence and witness/trace realization remain obligations; no blanket polarity across all queries.

**Provisional routes:** MF-A-0028, MF-A-0052, MF-A-0094; MDP-G-B06-02. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-11 — Inductive reachable-state cover

**Type:** Abstraction / invariant. **Source:** [GLB-III 738](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L738); [GLB-COMMON-2 746](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L746); [GLB-COMMON-2 749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L749); [GLB-COMMON-2 769](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L769).

For transition relation → and initial set I, I⊆A and post(A)⊆A imply Reach(I)⊆A. If A∩B=∅, no reachable state lies in B. Abstract transfer needs appropriate concretization, initial inclusion and post simulation.

**Limits:** Direct reuse candidate for MF-A-0094 and related finite cover certificate MF-A-0141; no independent proof or new fixed-point algorithm claimed.

**Provisional routes:** MF-A-0094, MF-A-0141; MDP-G-B03-14. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-12 — Finite-height ascent and widening are different obligations

**Type:** Abstraction / termination. **Source:** [GLB-III 738](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L738); [GLB-COMMON-2 746](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L746); [GLB-COMMON-2 749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L749); [GLB-COMMON-2 772](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L772).

In finite-height partially ordered domain with bottom and monotone self-map F, iterating from bottom yields an ascending chain and eventually a fixed point if each evaluation terminates. An arbitrary initial element or widening needs its own conditions; a checked sound inductive cover need not be a least fixed point.

**Limits:** Do not transfer semantic convergence to wall-clock stopping. Retain widening design and precision/termination qualifications for later M2–M4.

**Provisional routes:** MF-A-0043, MF-A-0094, MF-A-0108; MDP-G-B04-16. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-13 — Finite graph carrier need not bound concrete state space

**Type:** Counterexample / state space. **Source:** [GLB-III 738](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L738); [GLB-COMMON-2 746](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L746); [GLB-COMMON-2 765](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L765).

A one-vertex control graph with self-loop labeled x:=x+1 and unbounded integer x initially 0 can represent infinitely many distinct reachable concrete states (v,n), n≥0.

**Limits:** Illustrative transition system distinct from edge-multiplicity growth MF-A-0160; finite carrier, bounded grammar, finite concrete state and terminating execution are not interchangeable.

**Provisional routes:** MF-A-0092, MF-A-0160. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-14 — Definite versus indefinite semantics

**Type:** Logic / information order. **Source:** [GLB-III 739](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L739); [GLB-COMMON-2 747](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L747); [GLB-COMMON-2 770](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L770).

For nonempty represented concrete model family K and a fixed Boolean query, all true gives T, all false F, otherwise U. In the information order U≤T and U≤F (T,F incomparable), restricting to nonempty K'⊆K preserves definite values.

**Limits:** Illustrative model-family formulation, not an asserted equivalence to every three-valued shape logic theorem or arbitrary abstract evaluation. Empty family, conflict, timeout and authority separately.

**Provisional routes:** MF-A-0012, MF-A-0023, MF-A-0093. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-15 — Truth indeterminacy and computational/evidential status

**Type:** Logic / missingness. **Source:** [GLB-COMMON-1 722](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L722); [GLB-III 739](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L739); [GLB-COMMON-2 747](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L747); [GLB-COMMON-2 768–770](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L768-L770).

A semantic valuation in {T,F,U}, coverage state, execution state, conflict state and authority are distinct coordinates. A projection onto a single UNKNOWN label may lose distinctions needed by later decisions.

**Limits:** Proposed typed product representation; not every Cartesian tuple is admissible, nor a chosen production truth algebra. Absence requires certified applicable scope.

**Provisional routes:** MF-A-0010, MF-A-0023, MF-A-0028, MF-A-0038; MDP-G-B03-19, MDP-G-B03-20, MDP-G-B04-16. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-16 — May and must require a common identity and trace family

**Type:** Abstraction / quantifiers. **Source:** [GLB-III 739](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L739); [GLB-COMMON-2 747](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L747); [GLB-COMMON-2 771](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L771).

For nonempty concrete family K with common event domain, May(K)=⋃E(k), Must(K)=⋂E(k). If K⊆K' then May(K)⊆May(K') and Must(K')⊆Must(K). Must over an empty family is not evidence of concrete existence.

**Limits:** Mappings and entity quantifiers must be declared; summary-node must claims are not automatically shared concrete identity. Scope and actual trace evidence distinct.

**Provisional routes:** MF-A-0051, MF-A-0093; MDP-G-B02-02, MDP-G-B02-03. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-17 — Edgewise possibility is not whole-path feasibility

**Type:** Counterexample / correlation. **Source:** [GLB-III 739–740](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L739-L740); [GLB-COMMON-2 747](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L747); [GLB-COMMON-2 749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L749); [GLB-COMMON-2 763](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L763); [GLB-COMMON-2 771](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L771).

Illustration: on unchanged Boolean b, edge s→u requires b and u→t requires ¬b. Both edges are individually feasible for some initial choice, but the joined path has no feasible valuation. A summary quotient may also join incompatible concrete representatives.

**Limits:** Requires preserved b across steps. Distinguish correlation loss from invalid source, genuine bypass and general nonliftable quotient path.

**Provisional routes:** MF-A-0017, MF-A-0022, MF-A-0057, MF-A-0095; MDP-G-B03-08. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-18 — Concrete counterexample requires a checked whole trace

**Type:** Witness / correspondence. **Source:** [GLB-III 740](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L740); [GLB-COMMON-2 748–749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L748-L749); [GLB-COMMON-2 763](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L763); [GLB-COMMON-2 775](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L775).

For proposed trace s0,…,sn, require s0∈I, each (si,si+1)∈→, and sn∈B. Abstract path realization additionally requires every concrete state match its abstract position and faithful pinned source realization.

**Limits:** Reconstruction for state safety and finite path; temporal liveness, fairness and input semantics separate. A valid counterexample to a model does not authorize a finding about a different artifact.

**Provisional routes:** MF-A-0036, MF-A-0092, MF-A-0135, MF-A-0141; MDP-G-B05-08. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-19 — Spurious path, genuine witness and unknown are distinct

**Type:** Abstraction / refinement. **Source:** [GLB-III 740](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L740); [GLB-COMMON-2 748](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L748); [GLB-COMMON-2 763](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L763); [GLB-COMMON-2 772](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L772).

Let Φπ encode initial conditions, every correlated transition, abstract-position mapping and target violation for path π. A checked satisfying model gives a feasible concrete path relative to faithful encoding; checked unsatisfiability excludes that path in scope. UNKNOWN gives neither.

**Limits:** Unsatisfiability of an encoding is not path infeasibility if correspondence is unsound. No automatic deletion of edges or source edits; no solver implementation.

**Provisional routes:** MF-A-0036, MF-A-0092, MF-A-0135, MF-A-0141; MDP-G-B04-16. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-20 — Sound abstraction refinement and progress

**Type:** Abstraction / refinement. **Source:** [GLB-III 740](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L740); [GLB-COMMON-2 746–749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L746-L749); [GLB-COMMON-2 772](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L772).

For refinements expressed in a common concrete universe, a sharper overapproximation C' with R⊆C'⊆C preserves sound coverage; excluding an identified spurious path requires path-level, not merely state-set, conditions. Refinement must preserve initial and concrete transitions under the new abstraction.

**Limits:** Set inclusion is not a complete CEGAR progress theorem. Defer predicate splitting, shortest infeasible prefix, transfer design and completeness conditions to Review VIII intake and M2–M4.

**Provisional routes:** MF-A-0012, MF-A-0094, MF-A-0141. DEFERRED_RESEARCH_PROFILE; PENDING. When later GLB review resolves scope, or M1e/M2 requires this family; preserve full original source.

### MDP-L-B01-21 — Budgeted CEGAR stop is not a proof

**Type:** Search / decision. **Source:** [GLB-COMMON-1 723](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L723); [GLB-COMMON-1 727](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L727); [GLB-III 738](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L738); [GLB-III 740](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L740); [GLB-COMMON-2 748–749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L748-L749); [GLB-COMMON-2 772](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L772).

For a bounded loop, distinguish checked safety, checked concrete violation, no admissible refinement, budget exhaustion and error. Finite successful refinements alone do not bound all computations or justify either truth verdict. Proof of completeness requires separate finite domain and progress/coverage conditions.

**Limits:** Retain operational resource/cancellation as separate policy obligations; no unbounded-program decision claim. More detailed synthesis and realizability in Review VIII.

**Provisional routes:** MF-A-0025, MF-A-0141, MF-A-0160; MDP-G-B04-16, MDP-G-B05-19, MDP-G-B06-13. RELATED_SCOPE_EXTENSION; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-22 — Abstraction version and evidence reuse

**Type:** Evidence / invalidation. **Source:** [GLB-COMMON-2 746](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L746); [GLB-COMMON-2 748–749](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L748-L749); [GLB-COMMON-2 768](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L768); [GLB-COMMON-2 773](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L773).

For fixed observation W and computation F, a reuse equivalence on versioned inputs must refine ker(W∘F); new abstraction may change both query semantics and feasible witness checking. Version equality alone is not a proof of correspondence.

**Limits:** Bind source, abstraction, mapping, initial coverage, encoding and checked witness. Invalidation is not falsification; no cache implementation proposed.

**Provisional routes:** MF-A-0060, MF-A-0061, MF-A-0135; MDP-G-B03-11, MDP-G-B03-16, MDP-G-B06-07. REUSE_CANDIDATE; PENDING. M1e reconciliation and selected M2; compare candidate bodies and qualify independently.

### MDP-L-B01-23 — Discovery quality, rarity and evaluation independence

**Type:** Evaluation / open problem. **Source:** [GLB-COMMON-1 725](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L725); [GLB-II 735](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L735); [GLB-COMMON-2 762](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L762); [GLB-COMMON-2 766](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L766); [GLB-COMMON-2 775](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L775).

A discovery evaluation requires declared population, applicability, independent labels, per-class confusion counts and cost/coverage. Frequency of observations cannot alone determine criticality or obligation authority; protected evaluation must be separated from adaptation.

**Limits:** Deferred mathematical profile: define estimands, sampling assumptions, zero denominators, uncertainty and protected holdout before comparison. No numerical efficacy, calibration or sample-size claim.

**Provisional routes:** MF-A-0088, MF-A-0089, MF-A-0099, MF-A-0104; MDP-G-B03-23, MDP-G-B06-14. DEFERRED_RESEARCH_PROFILE; PENDING. When later GLB review resolves scope, or M1e/M2 requires this family; preserve full original source.

## 3. Cross-stream reconciliation obligations

Candidate body checks identify particularly close existing records MF-A-0009 (fiber criterion), 0022 (nonliftable quotient), 0028 (absence coverage), 0036 (witness obligations), 0037/0038 (nonvacuity/admission), 0060 (observation equivalence), 0093 (may/must), 0094 (inductive cover), 0095 (correlation), 0102 (typed target), 0135 (receipt binding), and 0141 (finite exact paths/covers). Links are provisional RELATED_TO or candidate reuse, not duplicate confirmation or proof dependency. Compare full settings and conclusion before merging at M1e. In particular state-set cover versus path-language refinement, classical family status versus abstract three-valued logic, and graph-relative versus authoritative source semantics must remain distinguishable. Metamorphic group reuses B05 scoped relations rather than restating them as distinct theorems.

## 4. Coverage and finite disposition

- 23 local pending groups: 21 queued, 2 explicitly deferred with reason and trigger. 35 distinct provisional canonical links, no canonical ID allocation or promotion.
- 129 G + 23 L = 152 local intake groups, **not distinct theorems**. 169 canonical candidates and 452 historical groups preserved.
- 45 previously examined G source-record IDs plus one new shared OI record: 46 distinct manifest IDs with some intake reading (39 read for intake, 7 partial, based on prior ledger). Section counts are separate. No edits to frozen 1,012-record inventory or B06 coverage ledger.
- Next bounded M1c-B02: Review IV and V, split if needed; subsequent VI–XI, cross-stream screening and M1e. Reopen originals before proof qualification where needed. Deferred refinement and evaluation profiles stay recoverable. No implementation, workflow launch, independent proof, fresh experiment, primary literature examination, SGFS/S12 change, OI closure or engineering branch modification.

Machine-readable companion: [M1c-B01-logic-items.json](M1c-B01-logic-items.json). All routes are candidate classifications; no relevance verdict on unread material.
