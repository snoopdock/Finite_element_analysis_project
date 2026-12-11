# R6-SG | SG03 — Existential Graphs (Alpha) | Pass 2

Date: 2026-12-10. Status: bounded research and replay experiment complete; SG03 remains open. No repository write or architectural adoption.

## 1. Continuity and scope

Baseline: `R6-SG_SG03_Pass1.md`, inspected in full, and `SG03_P1_discriminators.py`, rerun successfully (218/218). Preserve all seven P1 MF candidates and all six deferred groups. Continue with LS2, LS4, LS5, LS8, LS9, within classical propositional Alpha only. The new goal is a rule-specific replay contract, not a universal graph representation, not a production proof kernel and not a general theorem prover. SG04 (Beta) and the remaining R6-SG studies are unchanged.

## 2. Source ledger and retrieval protocol

ScholarGPT/OpenAlex search on 2026-12-10: `existential graphs diagrammatic proof calculus`, first 25 records of 531 reported matches. Selected the existing 2022 anchor plus the relevant 2025 simplification article. Other results (including Roberts, Bellucci/Pietarinen, Dau and alternative calculi) were discovery leads, not reviewed works. The prior 1906 anchor and corroborating SEP entry were reopened. This is a targeted continuation, not a systematic review. Evidence levels differ by source.

* A. Peirce, C. S. (1906). *Prolegomena to an Apology for Pragmaticism*. https://doi.org/10.5840/monist190616436. Reopened historical transcription https://www.jfsowa.com/exgraphs/peirceoneg/prolegomena.htm ; CP 4.565–4.567 and 4.571–572. Text includes identity lines and alternate permissions; these are not silently imported into Alpha.
* B. Caterina, G., Gangle, R., & Tohmé, F. (2022). *Native diagrammatic soundness and completeness proofs for Peirce’s Existential Graphs (Alpha)*. Synthese 200, 471. https://doi.org/10.1007/s11229-022-03903-8 ; ScholarGPT record W4308531516. Inspected indexed excerpts of September 20 manuscript, including introduction, §§3–4, §4.3 Theorem 8 and Lemma 6, and the conclusion. Manuscript listing https://philsci-archive-dev.library.pitt.edu/21196/ ; indexed p.22 https://philsci-archive.pitt.edu/21196/1/NativeAlphaFinal.pdf#page=22 ; mirrored excerpts https://www.academia.edu/108324025/Native_diagrammatic_soundness_and_completeness_proofs_for_Peirce_s_Existential_Graphs_Alpha_. Direct PDF blocked on both archive hosts; mirror page retrieval also failed. The complete proof text and diagrams have not been independently checked; PDF page images were unavailable. Do not equate manuscript extracts with the final publication.
* C. Francès de Mas, J., & Bowles, J. (2025). *A Novel Framework for Systematic Propositional Formula Simplification Based on Existential Graphs*. Theory and Practice of Logic Programming 25(3), 374–393. https://doi.org/10.1017/S1471068424000140 ; ScholarGPT W4399116287. Publisher HTML inspected: abstract, §3.2 Theorem 1 and TWSR proof skeleton, reduction properties and §4 discussion excerpts. https://www.cambridge.org/core/journals/theory-and-practice-of-logic-programming/article/novel-framework-for-systematic-propositional-formula-simplification-based-on-existential-graphs/40C60F438D91B660283ABA7C85359C65 . Not a reproduction of their algorithms or complexity analysis. Their theorem is a source-reported result; omitted detailed diagrams/proofs not reconstructed.
* D. Stanford Encyclopedia of Philosophy, *Peirce’s Deductive Logic*, §2.2, reformulated transformation rules. https://plato.stanford.edu/entries/peirce-logic/ . Reopened direct HTML. Its RR1/RR2 formulation uses same or immediately outer area in certain copying operations; do not identify it with our arbitrary-descendant iteration as a single-step rule. This is a corroborating reference.

## 3. Five LS modes, applied to each core source

| Mode | A — Peirce (1906) | B — Caterina et al. (2022) | C — Francès de Mas & Bowles (2025) |
|---|---|---|---|
| LS2 Critical inquiry | (1) Which permissions are Alpha-only versus reliant on ligatures? (2) Does a named operation suffice without location witnesses? (3) Can a derived macro conceal invalid intermediate steps? | (1) Does the soundness argument cover the selected implementation profile? (2) What proof-size blowup occurs in CNF versus assignment branching? (3) Can every constructed trace be checked without trusting its generator? | (1) Which contextual hypotheses license a reduction? (2) How is literal-equivalence substitution information retained? (3) Does nonincrease of size establish termination for neutral steps? |
| LS4 Key concept clarity | Recto/verso, graph instance, inclusion, double cut and illative transformation; distinguish placement from identity. | Cuts-only graphs, tree labeling, interpretation by empty sheet/cut, soundness, constructive completeness, deduction theorem and proof construction. | Simplification vs inference, reversible transformations, EPR (equivalence propagation rule), TWSR (two-way subsumption rule), implication relations and nested formula scope; verify any macro's actual preconditions. |
| LS5 Structure mapping | CP 4.565 deletion/insertion → 4.566 iteration/deiteration → 4.567 double cut → 4.571–572 argument as transformation process. Historical text also offers alternate permissions. | Cuts-only soundness → lift through valuation substitutions → CNF constructive completeness and Kalmár-style constructive completeness (§4.3). The detailed derivations are still open. | Nested propositional representation → implication information → reduction rules → §3.2 reversibility argument → complexity/future extensions. Source outlines use of EPR and TWSR; no reproduction of their procedure. |
| LS8 Fact checking | CP 4.565–567 supports parity, inclusion and uninterrupted double-cut requirements; Beta-related qualifications excluded. SEP's narrower local copying form is a distinct rule profile. | Indexed extracts confirm two proof routes, not merely a generic completeness statement. §4.3 identifies signed variables/graphs under a valuation and a deduction theorem. No full theorem audit or algorithm reproduction. | Publisher abstract and Theorem 1 report equivalence preservation for the listed rules. §3.2 distinguishes reduction rules and non-reductive substitution; the monotone-size language must not be read as strict progress on every allowed step. |
| LS9 Assumption identification | Classical propositional reading, no identity lines or extra modalities, valid nested nonintersecting cuts, fixed atom identity. | Finite syntax, bivalence, faithful interpretation, valid proof calculus, finite constructions under theoretical assumptions; neither proof implies practical bounded-search success. | Correct implication structure, scope and match conditions; representative/equivalence information, precise reduction measure, deterministic worklist and termination control require independent specification. |

## 4. Mathematical reconstruction — local profile `SG03-ALPHA-P2-v0`

Not a claim of exact identity with every cited calculus. A graph state is a finite collection of occurrences, each with a unique ID, parent area, kind (atom or cut), and atom label if applicable. Root is a distinguished implicit area. Each cut owns one interior area; child containment is a rooted tree, though propositions may repeat. The prototype collapses cut ID and its interior-area handle; this is a local encoding decision, not a general ontology commitment. Reject disconnected parents, cycles, atoms as parents, duplicate IDs and invalid kinds/labels. Parent scope is not a generic reachability query on an arbitrary repository graph.

Three equivalence notions: (i) exact occurrence-state equality (same IDs, labels, parents; serialization order immaterial); (ii) structural equivalence of subgraphs ignoring IDs, retaining labels, containment and multiplicity; (iii) Boolean semantic equivalence under all valuations. The first implies the second (at matched roots), and the second implies the third; converses fail. E.g. P and P P are semantically equivalent but not structurally identical. Two independent tokens of P have equal structural signatures without equal IDs. A fourth, independent relation is *admissibility of a specific named transition with a witness*.

Use [X] for a cut, juxtaposition for conjunction, and empty sheet for true. If F_v(A) evaluates the conjunction of atom values and negated child-area evaluations, an area context at depth d is monotone in its content when d is even, antitone when d is odd. This follows by composing conjunction with fixed siblings (monotone) and negation (order reversal) along the unique parent path.

### 4.1 Rules and proof sketches

| Rule | Structural witness | Semantic contract |
|---|---|---|
| Erase | Target occurrence in even-depth parent; remove exactly its subtree. | Entailment: deleting a conjunct weakens local content in monotone context. |
| Insert | Fresh subtree at odd-depth parent; preserve all existing occurrences. | Entailment: adding conjunct strengthens local content in antitone context, weakening whole expression. |
| Wrap | Two fresh nested cuts around a selected multiset of siblings in one area (empty selection allowed). | Equivalence: double negation. |
| Unwrap | Outer interior contains exactly one inner cut; relocate its children to outer parent and remove both cuts. | Equivalence: inverse of wrap. |
| Iterate | Source occurrence in same or ancestor area of target; target is not inside source cut; structural copy uses fresh IDs. | Equivalence: at fixed valuation, if source evaluates false its containing area remains false with or without the copy; if true the copied conjunct contributes true in target area. Thus value of source area and all ancestors remains unchanged. |
| Deiterate | Retained structural-match source in valid scope, distinct from target and outside removed subtree; remove exactly target subtree. | Equivalence: inverse of an admitted iteration. |

These are paper-and-pencil arguments for the declared local rules, not a mechanized proof about the Python checker. Scope prevents modifying the original occurrence through self-copy. Check the actual complete after-state against a reconstructed edit: rejecting a forged rule does not establish that its endpoints lack semantic consequence. Multiple valid rules can yield the same endpoint; a repair may propose a different rule explicitly, never silently relabel a failed claim.

### 4.2 Trace obligations

A candidate certificate consists of ordered states, named rule and local occurrence witnesses per transition, and intended endpoints. Replay requires exact continuity of each state and exact endpoint equality. For theorem evidence the initial state is blank; for consequence evidence the initial state encodes premises. A well-formed graph or semantic proof is not evidence that any claimed particular trace is genuine. Production design would additionally bind a versioned rule profile, input snapshot, graph/atom mapping, immutable record hashes, resource policy and checker version; none is fully implemented here. Distinguish invalid certificate, checked certificate, and unchecked remainder after a budget stop. A trace-step budget does not bound parsing, recursion, oracle enumeration, input size or wall time. It is not a comprehensive execution safety guarantee.

## 5. Bounded replay experiment

Artifacts: `SG03_P2_replay.py`, `SG03_P2_results.json`. Execute `python SG03_P2_replay.py > SG03_P2_results.json` with Python 3 and standard library only (normal interpreter, not `-O`, since assertions are used). Replayer reconstructs the expected transition and compares the entire occurrence map. A separate Boolean AST translation/evaluator tests all valuations of the union of atoms in each selected source/target pair. It shares the graph parser and specification with the replayer, so it is an independent evaluation path, not an independently developed formal oracle. Cases use source context depths 0–5, wrapping extends to depth 7, and at most four distinct atom types per comparison. No exhaustive enumeration of all diagrams or traces. Same shape with four different labels is deliberate metamorphic coverage, not four independent scientific observations.

| Assertion class | Pass/total |
|---|---:|
| Rule admission, positive and negative | 194/194 |
| Forward semantic consequence (including countermodels) | 170/170 |
| Reverse entailment for admitted reversible rules | 109/109 |
| Malformed containment/schema rejection | 8/8 |
| Trace status, continuity, endpoint and budget | 7/7 |
| Total | 488/488 |

Counts are assertions, not unique cases or a count of individual valuations. Pass 1 rerun separately: 218/218. Do not aggregate into an evidence strength score.

Adversarial discriminators: wrong parity, outward or sibling iteration, copy into own interior, self-witness deiteration, structural mismatch despite semantic equality, forged nested-copy label, interstitial content in double cut, extraneous edits, duplicate IDs, missing parents, cycles, atom-as-parent, trace splice, wrong endpoint, forged rule and exhausted budget. Context wrapping includes multiple siblings and a cut; copy includes an entire nested subtree; order-independent serialization tested.

Correction during experimental work: initial fixture predicted a countermodel for [P] → [P [P]]. Evaluation showed none; the after-state is a tautology. Corrected the semantic expectation to true and retained structural rejection of iteration into its own source. This distinguishes test-oracle calibration from a defect in the replay algorithm. No claim of pre-registered independent tests.

Verified trace 1: blank → [[]] (wrap empty group) → [P []] (odd insertion) → [P [P]] (iteration), representing P→P. All steps are sound and the final formula is tautological.

Verified trace 2: P [P [Q]] → P [[Q]] (deiterate using root P) → P Q (unwrap) → Q (even erase). First two steps preserve equivalence; final step preserves only entailment. Reverse countermodel P=false, Q=true. Trace certificate can certify a consequence without asserting truth of premises.

Discriminator: [P][Q] → [P][P Q] is admitted as odd insertion, not as iteration with P in a sibling area. P→P P is semantically equivalent; a copy of [[P]] in place of P fails structural match. Same endpoint meaning is insufficient for provenance.

## 6. Constructive completeness and simplification — separate research directions

2022 study identifies two algorithmic proof constructions: CNF route and Kalmár route. CNF can expand exponentially if full distribution is used, and a Tseitin-style equisatisfiable encoding with auxiliary atoms is not interchangeable with equivalence on original valuations without stating projection/extension semantics. A valuation-branching method can require 2^n assignments for n distinct atoms; that is a generic bound for exhaustive valuation enumeration, not a measured cost or precise bound of either paper's algorithm. A solver proof can be useful but is not an Alpha proof trace unless translated and checked. Completeness of a calculus does not imply a practical proof-length limit or a bounded search that always succeeds.

2025 study provides a second use case: reversible simplification on nested formulas under specific hypotheses. Do not conflate simplifying a formula with weakening it by an ordinary inference. A simplification macro must carry its version, scope and either a verified elementary expansion or a separate verified equivalence certificate. A non-increasing size measure alone is not a strict termination ranking; neutral substitution or rewriting must be otherwise bounded. This is a cross-study engineering inference, not a criticism of a theorem which does not make that inference.

## 7. Provisional MF register delta / refinements

IDs are local; no canonical register has been accessed. Preserve P1 and reconcile before promoting any record. These are proposed refinements or new distinctions, not automatically seven new unique global findings.

| ID | Candidate | P1 link | Evidence and discriminator |
|---|---|---|---|
| SG03-P2-MF01 | Exact occurrence state, structural multiset signature and Boolean equivalence form different relations. | MF01, MF05 | Local formal definition; duplicate and composite-copy tests. |
| SG03-P2-MF02 | Polarity is an invariant of the full containment path; replay needs pre-state scope. | MF03 | Monotonicity induction; six depth contexts. |
| SG03-P2-MF03 | Iteration/deiteration require surviving occurrence witnesses and no self-containment; semantic equality cannot replace structural match. | MF05, MF06 | Scoped copy argument; sibling, self-copy and wrong-shape negative cases. |
| SG03-P2-MF04 | Exact edit frame and trace continuity are separate obligations from local logical soundness. | MF06 | State reconstruction; forged context/trace, splice, endpoint tests. |
| SG03-P2-MF05 | Directed entailment, reversible simplification and theoremhood have distinct certificates. | MF04, MF06, MF07 | Modus ponens, reflexivity, source C §3.2. |
| SG03-P2-MF06 | Constructive calculus completeness and operational proof construction/replay budgets are distinct. | MF07 | Source B excerpt; explicit UNKNOWN_BUDGET behavior. |
| SG03-P2-MF07 | Equivalent preprocessing requires tracking scope and any variable mapping; non-increasing size alone is insufficient to prove termination. | MF07, project Note 006 boundary | Source C, separate local analysis; no implementation of EPR/TWSR. |

## 8. Deferred ledger and open issues (OI candidates, local only)

P1-D01: PARTIAL — both construction routes identified, but complete final proof text unavailable. P1-D02: PARTIAL — A/D compared with locally versioned deep rule profile; broader Roberts/Shin/Dau reconciliation remains. P1-D03: PARTIAL — basic validation and scoped structural equality tested; persistent UUIDs, provenance across edits, stable identity under serialization/migration and canonical format not solved. P1-D04: ADVANCED — explicit exact replay, negative fixtures and separate AST evaluator; mechanization, independent checker, broader property generation, malformed serialization and exhaustive cases open. P1-D05: PARTIAL — two verified traces and step exhaustion; no general proof generator or global budget enforcement. P1-D06: DEFERRED — Beta not examined.

Additional candidate OI records, not committed to repository: (a) Source and rule-profile mismatch: theorem scope may not match chosen operational syntax. Require exact rule inventory and independent checking. (b) Local ID reuse and provenance: current checker ensures fresh IDs relative to immediately preceding state, not globally throughout history. Require versioned occurrence lifecycle if needed. (c) Resource safety: recursion depth, size, atom count, parsing time and memory limits not implemented; trace budget alone insufficient. (d) Test oracle coupling: shared parser may hide common-mode errors; independent encoder/checker and mutation coverage required. (e) Semantics of macros and preprocessing variable mappings, including reversible simplification and projection, remain open. (f) Malformed arbitrary Python objects are outside the harness input contract; robust deserialization/schema validation and explicit error taxonomy needed. (g) No independently generated full proof suite; both example traces constructed by hand. No existing backlog entry overwritten or marked closed.

## 9. Disposition

Research PASS for the stated experiment, partial for literature proof audit. No canonical MF/OI integration, no repository commit or production implementation, no selection of a universal Semantic Graph architecture. The next pass should examine constructive proof generation (CNF versus valuation-based) with explicit size/resource bounds and a separate replay oracle; obtain the full 2022 source before claiming its proof details are verified. Preserve the same LS codes and SG04–SG08 order. SG03 stays OPEN.
