# MDP-M1c-B02 — Graph logic, constraints, entailment and transformation correctness

2026-12-13 | Mathematical intake only; M1c IN_PROGRESS. Parent 6a390d27ef72f33da3337c5e536f9aaaea34d273. Prior B01 recorded at b43b2f25a2de73e74fe80a8219919de127ba0967. Main research documentation; stage1 read-only. MDP-M1a preservation rule controls.

## 1. Source and reading envelope

[M1A-E-0374 Review IV](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L780-L834), [Review V](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L835-L889); blob `b1500732e3f81b0293f42b03a0c934bad6d4d539` at frozen stage1 ref `9bd319c3a9942327378735d5f1177d678539ba70`. Two lineage sections, 110 line positions of the same already partially examined composite OI source (interleaved F2k.6D.1 note at line832 retained, not counted as a GLB mathematical result). No new manifest ID examined. Original manifests and B06 coverage checkpoint unchanged.

Review IV reports selected Fan/Wu/Xu GFD, Bogaerts/Jakubowski recursive SHACL, and Oudshoorn/Ortiz/Šimkus ontology validation primary-text examinations; screenshot retrieval limitations and W3C recursion scope preserved. Review V reports selected Gamera and GraphGenie texts and GSlicer abstract/artifact README only, not full GSlicer text. All source citations remain in the pinned sections; reported complexity and bug detection counts are historical claims, not fresh verification or predictions. The prior synthetic simple-path counterexample is preserved as historical executed evidence. No new experiments or primary-source examinations. Equations and examples below are scoped intake reconstructions unless explicitly described otherwise; no qualification promotion. GLB-OI-18–32 remain open and no production authorization follows.

## 2. Local mathematical intake

### MDP-L-B02-01 — Match profile and cardinality

**Type:** Definition / enumeration. **Source:** [GLB-IV 786](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L786); [GLB-IV 793](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L793); [GLB-IV 819](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L819); [GLB-IV 827](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L827).

For pattern Q, injective matches form a subset of homomorphic matches under the same remaining constraints; adding inducedness restricts a common match universe. Vertex maps, edge-occurrence maps and projected endpoint counts are distinct observables.

**Limits:** One-vertex loop vs two distinct pattern vertices; parallel occurrences may share endpoints. No blanket equivalence between GFD, RDF and native multigraph matching.

**Provisional routes:** MF-A-0020, MF-A-0021, MF-A-0051, MF-A-0116; MDP-L-B01-09. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-02 — GFD satisfaction, missing attributes and vacuity

**Type:** Logic / applicability. **Source:** [GLB-IV 786](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L786); [GLB-IV 794](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L794); [GLB-IV 820](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L820); [GLB-IV 827](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L827).

Historical GFD profile: for each Q-match, satisfaction of antecedent attribute equalities implies consequent equalities, with absent antecedent attributes masking the implication and missing applicable consequent attributes failing it. Empty match set satisfies the universal condition; the reported special satisfiability notion additionally requires each rule pattern to match.

**Limits:** Historical report of Fan et al.; not arbitrary open-world semantics. Missing extraction evidence is not a closed-world absent attribute.

**Provisional routes:** MF-A-0028, MF-A-0037, MF-A-0038, MF-A-0052; MDP-L-B01-05. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-03 — Equality, existence and denial obligations

**Type:** Definition / quantification. **Source:** [GLB-IV 786](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L786); [GLB-IV 794](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L794); [GLB-IV 819–821](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L819-L821).

Distinguish ∀m(A(m)⇒Eq(m)), ∀m(A(m)⇒∃w R(m,w)), and ¬∃m B(m). Witness obligations differ, even for a common pattern match universe.

**Limits:** A GFD on existing matches need not create an existential witness; absence of a required relationship needs closure or independent negation evidence.

**Provisional routes:** MF-A-0036, MF-A-0049, MF-A-0122, MF-A-0124, MF-A-0138; MDP-L-B01-01. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-04 — Local closed-world certificate

**Type:** Correspondence / negative evidence. **Source:** [GLB-IV 794–795](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L794-L795); [GLB-IV 820](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L820); [GLB-IV 827](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L827).

For a fixed predicate p and authorized universe U, if the extracted extension E equals the authoritative extension of p on U, then x∈U and x∉E imply ¬p(x) in that scope. Under incomplete extraction this inference is not licensed.

**Limits:** Scope, supported constructs, version and enrichment must bind certificate. Non-entailment is not falsity; operational evidence hold not necessarily violation.

**Provisional routes:** MF-A-0026, MF-A-0027, MF-A-0028, MF-A-0052; MDP-L-B01-15. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-05 — Rule-set satisfiability and overlap

**Type:** Logic / countermodel. **Source:** [GLB-IV 786](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L786); [GLB-IV 796](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L796); [GLB-IV 811](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L811); [GLB-IV 821](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L821); [GLB-IV 827](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L827).

Under fixed domain assumptions Γ, obligations A⇒P and B⇒¬P conflict at any common applicable object satisfying A∧B. Satisfiability of the rule set alone need not establish existence of that overlap or any applicable object.

**Limits:** Different subjects/quantifiers or incompatible applicability can remove conflict; distinguish contradiction in theory from observed violation. Require meaningful nonempty target populations separately.

**Provisional routes:** MF-A-0001, MF-A-0036, MF-A-0037, MF-A-0038; MDP-L-B01-05. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-06 — Entailment and authority-preserving redundancy

**Type:** Logic / consequence. **Source:** [GLB-IV 796](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L796); [GLB-IV 821](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L821).

For a consistent model family Mod(Γ), Γ entails φ exactly when every model satisfies φ; a countermodel is a model of Γ∧¬φ. Logical redundancy of φ in Γ∪{φ} does not identify its authorizing evidence.

**Limits:** Classical entailment can be vacuous for inconsistent Γ; do not treat it as admission. Preserve original rule and provenance.

**Provisional routes:** MF-A-0001, MF-A-0031, MF-A-0034, MF-A-0036, MF-A-0054; MDP-L-B01-01. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-07 — Grounded positive least closure versus self-support

**Type:** Fixed point / counterexample. **Source:** [GLB-IV 787](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L787); [GLB-IV 797](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L797); [GLB-IV 822](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L822); [GLB-IV 827](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L827).

For finite ground positive rules, T(S)=S∪B∪{h: body(h)⊆S}. Iterate from ∅. Example a←b,b←a with B=∅ gives ∅, although {a,b} is also a fixed point; adding a seed yields both. A cycle alone is not a violation.

**Limits:** Finite positive profile only; unsupported membership under chosen grounded semantics differs from supported semantics. No claim about all recursive SHACL regimes.

**Provisional routes:** MF-A-0002, MF-A-0040, MF-A-0041, MF-A-0042, MF-A-0043; MDP-L-B01-11, MDP-L-B01-12. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-08 — Signed dependency stratification

**Type:** Graph / order. **Source:** [GLB-IV 787](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L787); [GLB-IV 797](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L797); [GLB-IV 822](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L822); [GLB-IV 827](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L827).

In a finite signed dependency graph (body→head), seek integer levels with ℓ(h)≥ℓ(b) for positive and ℓ(h)>ℓ(b) for negative edges. A negative edge within an SCC makes these inequalities infeasible; conversely a condensation DAG admits levels respecting inter-SCC strict edges.

**Limits:** Scoped candidate characterization: reject negative SCC only for initial stratified profile, not proof of invalidity under all nonmonotone semantics. Aggregates and existential recursion deferred.

**Provisional routes:** MF-A-0043, MF-A-0045, MF-A-0094; MDP-L-B01-12. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-09 — Definite and possible cardinality under partial information

**Type:** Logic / bound. **Source:** [GLB-IV 787](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L787); [GLB-IV 801](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L801); [GLB-IV 822](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L822).

Given a fixed finite carrier and sets D⊆P of definitely and possibly satisfying objects, any admissible actual extension A with D⊆A⊆P obeys |D|≤|A|≤|P|. A lower threshold k is definitely true when |D|≥k and definitely false when |P|<k.

**Limits:** Bounds may not be attainable under correlations. Three-valued shape truth is distinct from incomplete source extraction or timeout.

**Provisional routes:** MF-A-0012, MF-A-0046, MF-A-0051, MF-A-0093; MDP-L-B01-14, MDP-L-B01-16. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-10 — Alternative recursive semantics and approximation

**Type:** Open research profile. **Source:** [GLB-IV 787](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L787); [GLB-IV 797](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L797); [GLB-IV 822](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L822).

Retain supported, stable, Kripke–Kleene and well-founded semantics as different semantic choices, including their potential disagreement on one recursive rule system. Define operator, precision order, fixed-point selection and counting before making transfer claims.

**Limits:** Prior review reports selected AFT results; no new primary-paper reading. Fixed base graph vs incomplete source and nonstratified recursion remain separate.

**Provisional routes:** MF-A-0012, MF-A-0045, MF-A-0094; MDP-L-B01-14. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen primary sources and resolve profile at M1e or selected M2–M4; retain original claims.

### MDP-L-B02-11 — Alternative proof support and retraction

**Type:** Lineage / invalidation. **Source:** [GLB-IV 798](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L798); [GLB-IV 823](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L823); [GLB-IV 827](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L827).

For fixed complete positive support family S of a conclusion, deletion set D leaves support when some s∈S has s∩D=∅. Removing one support need not remove its conclusion; a self-supporting cycle is not base evidence.

**Limits:** Completeness and version of support inventory critical; recursive, aggregate and negative dependencies require separate invalidation. Rebuild equivalence is a distinct obligation.

**Provisional routes:** MF-A-0030, MF-A-0063, MF-A-0066, MF-A-0067, MF-A-0075; MDP-L-B01-22. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-12 — Existential entailment versus named source witness

**Type:** Logic / countermodel. **Source:** [GLB-IV 788](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L788); [GLB-IV 808](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L808); [GLB-IV 824](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L824).

Even if Γ⊨∃x R(x), this does not generally entail R(c) for any specified named c. An anonymous model witness is not a source occurrence, evidence artifact, accountable owner or authorization.

**Limits:** Retain distinction between source assertion and derivation. No assumption of unique names or closed-world coverage.

**Provisional routes:** MF-A-0049, MF-A-0050, MF-A-0051, MF-A-0054; MDP-L-B01-02. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-13 — Ontology validation and model-choice dependence

**Type:** Open research profile. **Source:** [GLB-IV 788](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L788); [GLB-IV 799](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L799); [GLB-IV 824–825](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L824-L825).

Retain the reported austere core universal-model validation for consistent normalized Horn-ALCHIQ and a restricted SHACL rewriting profile. A chosen model's nonmonotone shape evaluation need not equal all-model entailment; infinite canonical models may not reduce to finite enriched ABox alone.

**Limits:** Historical complexity claims ExpTime combined/PTime data only in studied profile, no unrestricted guarantee. Retain consistency, normalization, transitivity, counting, negation and richer path limitations for primary-source qualification.

**Provisional routes:** MF-A-0001, MF-A-0045, MF-A-0050, MF-A-0054, MF-A-0123; MDP-L-B01-10. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen primary sources and resolve profile at M1e or selected M2–M4; retain original claims.

### MDP-L-B02-14 — Translation correspondence and profile-relative complexity

**Type:** Correspondence / scope. **Source:** [GLB-IV 786](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L786); [GLB-IV 788](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L788); [GLB-IV 793](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L793); [GLB-IV 800](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L800); [GLB-IV 825](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L825).

For source semantics F and compilation C into backend H, with compatible result map W, require W(H(C(x)))=F(x) on the admitted domain; a correct H alone is insufficient. Preserve reported GFD satisfiability coNP-complete, implication NP-complete and validation coNP-complete as historical claims within that paper's definitions.

**Limits:** Complexity claims await independent literature qualification, not estimates for fixed small patterns or production. Explicit unsupported/refused/error outcomes.

**Provisional routes:** MF-A-0013, MF-A-0015, MF-A-0053, MF-A-0060, MF-A-0092; MDP-L-B01-07. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-15 — Metamorphic applicability and oracle weakness

**Type:** Testing / counterexample. **Source:** [GLB-V 841](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L841); [GLB-V 849–850](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L849-L850); [GLB-V 876](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L876).

For admissible x and T(x), a valid relation R(F(x),F(T(x))) may also hold for an incorrect implementation g; constant empty output satisfies equality relations. Qualification of R, realized transformation and execution correspondence are separate.

**Limits:** Relation failure identifies discrepancy; not necessarily the faulty run or layer. Historical Gamera yield not expected GLB yield.

**Provisional routes:** MF-A-0038, MF-A-0060, MF-A-0092, MF-A-0135; MDP-L-B01-06, MDP-L-B01-07. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-16 — Simple-path concatenation compatibility

**Type:** Historical counterexample / counting. **Source:** [GLB-V 841](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L841); [GLB-V 845](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L845); [GLB-V 851](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L851); [GLB-V 876–877](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L876-L877); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

For distinct A,B,C, vertex-simple A→C paths through B decompose into pairs p:A→B,q:B→C with V(p)∩V(q)={B}. Count = Σ_{p,q} 1[V(p)∩V(q)={B}]; unrestricted product valid only if every pair compatible. Historical DFS on edges A→X,X→B,B→X,X→C found segment product 1 and actual through-B count 0.

**Limits:** Executed synthetic enumeration reported on 2026-12-06, not rerun here. Does not establish failure of Gamera implementation or its actual dialect/generator constraints. Parallel edges require occurrence-aware path definition.

**Provisional routes:** MF-A-0017, MF-A-0022, MF-A-0082, MF-A-0095; MDP-L-B01-17. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-17 — Walk, trail and simple-path counting

**Type:** Definition / bound. **Source:** [GLB-V 845](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L845); [GLB-V 851](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L851); [GLB-V 877](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L877); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

For fixed endpoints and consistent occurrence identity, vertex-simple paths with distinct endpoints are edge-simple trails, which are walks. Reusable cycles on a source-to-target route can produce infinitely many walks without a length bound; finite graph alone does not bound walk count.

**Limits:** Endpoint conventions matter for closed paths, empty walks and multigraphs; no transfer of one path-count relation across path kinds.

**Provisional routes:** MF-A-0021, MF-A-0044, MF-A-0051, MF-A-0160; MDP-L-B01-13. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-18 — Conjunctive restriction under fixed projected distinct answers

**Type:** Logic / counting. **Source:** [GLB-V 842](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L842); [GLB-V 852](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L852); [GLB-V 878](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L878); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

If Q' adds a positive conjunct to Q and preserves shared variables, every match of Q' restricts to a Q-match. Under compatible fixed distinct projection π, Ansπ(Q')⊆Ansπ(Q). Counting complete assignments may increase with new variables: one A→B and two B-successors yields one original match and two extensions.

**Limits:** No general monotonicity for bags, aggregates, negation, top-k or changed projection. GraphGenie historical profile has query and return restrictions.

**Provisional routes:** MF-A-0020, MF-A-0021, MF-A-0055, MF-A-0116; MDP-L-B01-09. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-19 — Capture-avoiding renaming and identity transport

**Type:** Correspondence / equivalence. **Source:** [GLB-V 842](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L842); [GLB-V 852](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L852); [GLB-V 878](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L878); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

Consistent bijective variable renaming of a positive query, preserving scopes, constants and projection mapping, transports matches and results. Noninjective renaming or variable capture can change the constraints.

**Limits:** Not graph vertex relabeling with inconsistent identity transport. Ordering, output names and evidence occurrence maps need their own contract.

**Provisional routes:** MF-A-0018, MF-A-0047, MF-A-0048, MF-A-0060; MDP-L-B01-09. REUSE_CANDIDATE; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-20 — Composition of metamorphic relations

**Type:** Relation algebra. **Source:** [GLB-V 842](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L842); [GLB-V 853](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L853); [GLB-V 879](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L879); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

With compatible domains and observations, equality and same-direction inclusions compose; e.g. A⊆B⊆C⇒A⊆C. A⊆B and C⊆B do not imply inclusion between A,C (take A={1}, C={2}, B={1,2}).

**Limits:** Intermediate applicability and realized transformations required. Mixed inequalities may support weaker derived bounds only with extra assumptions.

**Provisional routes:** MF-A-0013, MF-A-0033, MF-A-0060; MDP-L-B01-06, MDP-L-B01-09. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-21 — Subgraph reachability and shortest-path bounds

**Type:** Graph / optimization. **Source:** [GLB-V 843](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L843); [GLB-V 854](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L854); [GLB-V 880](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L880); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

For subgraph H⊆G and retained endpoints, every H-path is a G-path. With unchanged weights and well-defined attained minima (∞ if unreachable), dG≤dH. Equality for finite dG if H retains an optimum of G; exact boundary reconstruction is a separate alternative.

**Limits:** Arbitrary induced slice can remove a bridge; negative source conclusions need closure. Not a theorem attributed to GSlicer; full text unavailable in historical review.

**Provisional routes:** MF-A-0009, MF-A-0022, MF-A-0060, MF-A-0092; MDP-L-B01-08. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-22 — Incident closure and global graph observations

**Type:** Graph / counterexample. **Source:** [GLB-V 843](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L843); [GLB-V 854](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L854); [GLB-V 880](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L880); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

For retained v, preserving all incident counted edge occurrences and degree convention suffices to preserve its local degree. Retaining only induced vertices can lose incident occurrences. Global normalized measures may change on disconnected additions even with local incidence unchanged.

**Limits:** Define directed in/out, loop and occurrence counting; global centrality and boundary summaries each require operation-specific theorem. Full GSlicer method deferred.

**Provisional routes:** MF-A-0009, MF-A-0051, MF-A-0060; MDP-L-B01-08. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-23 — Source transformation and incremental correspondence

**Type:** Commuting diagram / evolution. **Source:** [GLB-V 855–856](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L855-L856); [GLB-V 881](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L881); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

For source extraction E, authoritative transformation Ts and graph transform Tg, require E(Ts(s))≈Tg(E(s)) under declared observation/equivalence before treating graph-only mutation as source evidence. Incremental update U must agree with independent clean rebuild under intended result contract; round trip of observation W need not restore history.

**Limits:** Graph-only synthetic tests do not establish source repairs. Cancellation, stale receipts, scope and mutation atomicity separately retained.

**Provisional routes:** MF-A-0013, MF-A-0053, MF-A-0060, MF-A-0061, MF-A-0062, MF-A-0135; MDP-L-B01-22. RELATED_SCOPE_EXTENSION; PENDING. Compare full candidate bodies at M1e; formalize and qualify selected mathematics at M2–M4.

### MDP-L-B02-24 — Oracle discrimination and witness-preserving minimization

**Type:** Evaluation / open research. **Source:** [GLB-V 857–858](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L857-L858); [GLB-V 882–883](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L882-L883); [GLB-V 885](https://github.com/snoopdock/Finite_element_analysis_project/blob/9bd319c3a9942327378735d5f1177d678539ba70/docs/audit-engine/AE-46-Operational-Improvement-Backlog.md#L885).

For admissible failing pair x,y with qualified R, reduction must preserve applicability, transformation realization, intended failure ¬R, version/identity mapping and required witness class. Distinguish failure predicate from graph-size objective and count eligible, executed, checked, refused and inconclusive populations separately.

**Limits:** A smaller discrepancy can change cause; no global minimality or independence from raw test count. Numerical tolerances, allowed nondeterministic results, ties and protected evaluation are separate deferred profiles.

**Provisional routes:** MF-A-0036, MF-A-0058, MF-A-0088, MF-A-0092, MF-A-0104, MF-A-0135; MDP-L-B01-23. DEFERRED_RESEARCH_PROFILE; PENDING. Reopen primary sources and resolve profile at M1e or selected M2–M4; retain original claims.

## 3. Reconciliation and disposition

Canonical IDs and prior local IDs checked for existence, not full candidate-body equivalence. All links provisional; no dependency or deduplication certified. Particular overlap: MF-A-0020/0021 match and projection semantics, 0028 closure, 0040–0043 grounded closure, 0046 cardinality, 0049 existential witness, 0060 observation equivalence, 0030/0066 support/retraction. B01 path feasibility, metamorphic relations and scope requirements reused; B05 graph metamorphic intake and B06 identity/verification need comparison at M1e. Keep historical Gamera simple-path counterexample separate from new proof, implementation fault and published semantics; preserve original independent enumeration claim and transfer caveat. Full GSlicer paper, richer recursive semantics, ontology rewriting, numerical and nondeterministic result contracts and independent evaluation remain deferred with triggers. Retain all source-reported alternatives, fixture catalogues, and OIs.

## 4. Coverage

24 new local PENDING groups (21 queued, 3 deferred), 59 distinct provisional MF links. Cumulative L=47, G=129, combined=176, not distinct theorems. Existing 169 canonical candidates and 452 historical groups unchanged. Seven of thirteen GLB lineage segments (five B01 + two B02), 189 line positions; six reviews VI–XI and other OI ranges retained, plus prior G/S residuals. 46 distinct source IDs with some reading (39 read for intake, seven partial) unchanged. No fresh proof, new experiment, OI closure, implementation, canonical allocation or engineering change. Next B03 Reviews VI–VII; preserve finite scope.

Machine-readable companion: [M1c-B02-logic-items.json](M1c-B02-logic-items.json).
