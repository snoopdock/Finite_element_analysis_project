# R6-SG | SG03 — Existential Graphs (Alpha) | Pass 1

Date: 2026-12-10. Status: first-pass research completed within the stated evidence and experiment limits; not a production implementation or a closure of SG03.

## 1. Scope and protocol

Continue SG01 foundations and SG02 Conceptual Graphs. This is the R6-SG Alpha study, not S03-I (implication and consequence). Assess a functionality-dependent semantic representation for classical propositional reasoning, not a universal graph model. Preserve LS2 (critical inquiry), LS4 (key concept clarity), LS5 (structure mapping), LS8 (fact checking), LS9 (assumption identification). Two core publications; one secondary corroborating reference. Maximum four propositional variables, cut nesting depth three, twelve fixture families. No repository code changes.

## 2. Source ledger and evidence grades

- A: Peirce, C. S. (1906). *Prolegomena to an Apology for Pragmaticism*. The Monist. DOI https://doi.org/10.5840/monist190616436. ScholarGPT OpenAlex W2090696193; inspected historical text transcription, especially CP 4.555–4.567 and permissions: https://www.jfsowa.com/exgraphs/peirceoneg/prolegomena.htm. This historical text addresses more than Alpha; extract only relevant propositional content.
- B: Caterina, G., Gangle, R., & Tohmé, F. (2022). *Native diagrammatic soundness and completeness proofs for Peirce’s Existential Graphs (Alpha)*. Synthese 200(6), article 471. DOI https://doi.org/10.1007/s11229-022-03903-8; ScholarGPT W4308531516. Inspected abstract and indexed manuscript extracts (including section 3.4.4); direct publisher and repository PDF access failed. https://philsci-archive-dev.library.pitt.edu/21196/ ; https://www.academia.edu/108324025/Native_diagrammatic_soundness_and_completeness_proofs_for_Peirce_s_Existential_Graphs_Alpha_. Do not count as fully reviewed. Full theorem derivations remain deferred.
- C: *Peirce’s Deductive Logic*, Stanford Encyclopedia of Philosophy, section 2.2. https://plato.stanford.edu/entries/peirce-logic/ . Inspected direct semantics and historical/reformulated permissions; corroborating reference, not third core publication.

Discovery: ScholarGPT title OR search (existential graphs; Prolegomena to an apology for pragmaticism), 25 returned of 163 reported hits; selected Peirce from the first page. Targeted DOI retrieval for B, followed by public text/source checks. This is a deliberately bounded review, not a systematic or exhaustive search. No citation counts used as correctness evidence.

## 3. LS assessment — A (Peirce)

- LS2: (1) Does containment alone convey every required proposition-level relation, or only Boolean scope? (2) Which historical permissions apply to Alpha and which presuppose identity lines or tinctures? (3) What does structural rearrangement preserve, and which permitted changes establish consequence only rather than equivalence?
- LS4: Distinguish the sheet (root area), areas, cut boundaries, enclosures (boundary plus interior), and proposition occurrences. Juxtaposition within an area expresses conjunction. Cuts negate their enclosed content. Nested cut depth determines polarity for rule admission, not a standalone truth value.
- LS5: assertion sheet → juxtaposition → enclosure/negation → nested areas → permitted transformations → derivation. CP 4.555–558 defines areas/enclosures; 4.564 identifies compositional conjunction; subsequent permissions describe insertion/erasure, iteration/deiteration, double cut. Historical ligature and modality details are outside this pass.
- LS8: The inspected transcription supports conjunction and negation, nesting, and transformations; SEP section 2.2 independently corroborates the modern direct Boolean interpretation. Do not equate every historical permission formulation with a single modern rule variant.
- LS9: Assume classical bivalent propositional logic, fixed atom interpretation, well-formed nonintersecting nested enclosures, and no identity lines or tinctures. Spatial placement is immaterial only within the same area, excluding containment changes. No claim that spatial proximity implies inference.

## 4. LS assessment — B (Caterina et al.)

- LS2: (1) What structural invariants are needed by the native proof? (2) Can the constructive algorithms produce independently replayable traces within a finite operational budget? (3) Does a semantically sound output establish the legality of the specific rule claimed? The answer to (3) is no; see fixture 12. (1) and (2) need full-text proof review.
- LS4: Soundness is derivability implying semantic consequence; completeness is the reverse for the calculus under its formal semantics. Native diagrammatic proof need not translate to a linear formula language. Distinguish mathematical completeness from finite-budget proof search, and occurrence-sensitive transformation from semantic equivalence.
- LS5: abstract: native soundness/consistency, two constructive completeness proofs; indexed section 3: cuts-only simplification and tree labeling; section 3.4.4: iteration/deiteration with restricted copying scope. Full proof dependency structure is not verified in this pass.
- LS8: Bibliographic identity verified by ScholarGPT. Abstract reports a syntactic soundness proof and two constructive completeness arguments. Indexed extracts support NAND-like cut evaluation and a tree-based copying restriction. Full proofs not independently inspected. The bounded experiment below tests a locally defined classical Alpha interpretation, not the paper's theorem proofs or implementation.
- LS9: Classical two-valued atom semantics, admissible diagrams and specified transformation system; formal proof construction differs from efficient automated search. Whether extensions to repository epistemic status preserve results requires separate evidence.

## 5. Mathematical reconstruction (project proposal)

Let an area A be a finite multiset of proposition occurrences and enclosed child areas, with a distinguished root. Every nonroot area has exactly one enclosing cut and parent area. Occurrences have distinct identities even when atom types or structurally equivalent subgraphs coincide. The containment projection is a rooted tree; an implementation may use a graph with typed edges but other relationships must not participate in this containment recursion.

For fixed v: Atoms → {0,1}, define F_v(A)=∧_{o in atoms(A)}v(type(o)) ∧ ∧_{B in children(A)}¬F_v(B). Empty conjunction = 1. Therefore an empty sheet is true and an empty cut is false. Let [A] denote a cut and juxtaposition denote conjunction. [P [Q]] represents P→Q; [[P][Q]] represents P∨Q; [[P]] ≡ P. Depth is the number of enclosing cuts; parity determines whether strengthening local content strengthens or weakens the complete expression. For a fixed unchanged context, even polarity is monotone and odd polarity antitone, by induction on cut depth.

Direction: A entails B iff no classical valuation makes A true and B false. An admitted inference need not be reversible. Rule profile (modern Alpha variant, with copy outside its own interior): erase a subgraph at even depth; insert a subgraph at odd depth; insert/remove two immediately nested cuts with no intervening content; iterate a subgraph in its area or a descendant of that area, not inside the copied occurrence itself; deiterate by inverse witness. Check exact source and target occurrences, scope, rule and edit delta. A trace from the blank sheet is theorem evidence under this profile only if every step is admitted and endpoints match. The truth-table oracle checks semantic entailment, not claimed rule syntax.

## 6. Bounded discriminators (executed)

Run `python SG03_P1_discriminators.py` (standard library only). Area tuples are immutable experimental data, not a production representation choice. Independent Boolean expectations are specified explicitly for semantic examples; selected structural predicates are checked separately. Sixteen valuations of P,Q,R,S per family; all examples cut depth ≤3. No exhaustive enumeration of all graphs or all edits.

| Fixture | Focus | Passed/total |
|---|---|---:|
| 01 | blank / empty cut | 17/17 |
| 02 | joint negation versus separate negations | 17/17 |
| 03 | implication | 17/17 |
| 04 | disjunction | 17/17 |
| 05 | even erasure at depth 2; 4 variables, depth 3 | 19/19 |
| 06 | odd insertion | 19/19 |
| 07 | double cut equivalence (both directions) | 17/17 |
| 08 | inward iteration; reject outward/self-interior scope | 20/20 |
| 09 | deiteration with matching witness | 20/20 |
| 10 | forbidden even insertion | 18/18 |
| 11 | forbidden odd erasure | 18/18 |
| 12 | sibling copy not iteration, but legal odd insertion | 19/19 |

218/218 assertions: 192 valuation-level cases, 12 nesting-bound checks, 14 selected structural checks. This is fixture-level evidence only. The harness is intentionally not a general proof-step checker. Some assertions are simple checks of fixture construction; no independent production implementation compared.

Countermodels for 10 and 11: P=true, Q=false, R=false, S=false. Fixture 12: [P][Q] → [P][P Q] is a sound odd insertion but not iteration using P from the sibling area. Thus an entailment oracle cannot validate the declared operation. The same semantics can have distinct derivation provenance; do not silently relabel a failed rule.

## 7. MF candidate delta (provisional local identifiers)

| Local ID | Candidate mathematical finding | Evidence | Candidate requirement / discriminator |
|---|---|---|---|
| SG03-P1-MF01 | Containment is rooted, acyclic, and single-parent; distinguish area, cut, occurrence, and atom type. | A CP 4.555–558; proposed structural encoding | Reject cycles/multiple parents; preserve occurrence identity. Full malformed-input tests deferred. |
| SG03-P1-MF02 | Same-area composition is conjunction; a cut negates entire interior, not each item separately; blank = true. | A; C; fixtures 01–04 | Test recursive scope semantics, including empty area. |
| SG03-P1-MF03 | Cut-depth parity gives local polarity; valid erasure at even and insertion at odd depth. | A/C + local polarity derivation; fixtures 05–06,10–11 | Enforce parity and preserve countermodels. |
| SG03-P1-MF04 | Uninterrupted double cut is an equivalence; directed inference and equivalence distinct. | A/C; fixture 07 | Match exact nested shape and unchanged context; nonempty interstitial negative fixture deferred. |
| SG03-P1-MF05 | Iteration is scoped occurrence duplication, deiteration its inverse with witness. | B indexed section 3.4.4; fixtures 08–09,12 | Do not permit sibling/outward/self-interior copying as iteration. Distinguish structural match from equality of truth functions. |
| SG03-P1-MF06 | Semantic consequence and rule-step admission are independent obligations; validate trace, not just endpoint. | Derived; fixture 12 | Rule identifier, occurrence witness, before/after state and unchanged context; reject wrong rule even if entailment holds. |
| SG03-P1-MF07 | Classical Alpha is functionally adequate for Boolean expressions, not repository epistemic or relational semantics. Completeness of a calculus is not bounded search completeness. | C; B abstract; project boundary | Keep Beta/quantification and epistemic statuses separate; resource exhaustion must report partial/unknown. |

Local identifiers are provisional because the canonical cumulative MF register and numbering were not available in this chat. No existing records renamed, deduplicated, or claimed updated. Reconcile this delta against the existing register before merge.

## 8. Functional applicability and deferred backlog

Candidate utility: Boolean policy clauses over explicitly defined propositions, implication/countermodel analysis, proof-trace certificates, and deterministic reasoning on a selected proposition layer. Not a substitute for dependency, provenance, relation-argument, scientific entity, or belief/uncertainty graphs. Preserve prior SG01/SG02 backlog without alteration. New deferred work (local IDs):

- SG03-P1-D01: read the complete 2022 paper, including both constructive completeness algorithms and proof preconditions; distinguish preprint vs published version.
- D02: compare historical Peirce, modern formalizations (Roberts, Shin, Dau), and alternative rule profiles; choose/version one precisely.
- D03: malformed containment, stable occurrence IDs, multiset canonicalization, alpha graph equivalence vs graph isomorphism, duplicate occurrences and provenance.
- D04: exact single-step replay, edits under deep contexts, nonempty interstitial double-cut rejection, forged witness and changed-context rejection; independently implemented oracle.
- D05: proof construction limits, resource exhaustion, partial result semantics, and proof certificates. No completeness or termination claim for bounded search.
- D06: SG04 Beta: relations, identity/ligatures, quantification and scope; defer cross-boundary semantics until that study. Preserve SG05–SG08 order.

## 9. Disposition

PASS for the bounded first-pass experiment; provisional research findings only. SG03 not closed; no production implementation, adapter selection, GitHub commit, or canonical MF update asserted. Next pass should prioritize full-text source reconciliation and general structural proof-step discriminators, without preselecting a universal semantic graph.
