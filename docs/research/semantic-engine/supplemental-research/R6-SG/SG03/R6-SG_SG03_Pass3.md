# R6-SG | SG03 — Existential Graphs (Alpha) | Pass 3

Date: 2026-12-10. Disposition: **Pass 3 bounded research complete; SG03 OPEN / PAUSED at the user's explicit boundary.** No SG04 initiation, no further passes until user supplies the PDF, no repository writes, no production implementation or architecture selection.

## 1. Continuity and research question

Recovered `R6-SG_SG03_Pass1.md`, `R6-SG_SG03_Pass2.md`, and both experiment scripts from the working directory. Re-ran the unchanged P1 (218/218) and P2 (488/488) scripts. Preserve all prior candidate MF IDs and deferred issues; no canonical register reconciliation. LS2/4/5/8/9 unchanged. This pass asks: can a bounded constructor produce checkable evidence for propositional theoremhood, and which proof obligations remain when it uses a normal form or a valuation partition?

We distinguish (a) the published native completeness constructions, (b) our own unoptimized distributive-CNF constructor, (c) our own partial-valuation certificate generator, and (d) checking a native trace for a normalized goal plus a semantic bridge to the actual input. (b)–(d) are local research choices; they are not reproductions of the paper's algorithms or a claim that the paper uses these particular data structures. The requested three later passes are reserved for the supplied document.

## 2. Source ledger and research limits

ScholarGPT/OpenAlex known-ID lookups on 2026-12-10 confirmed the following records. No broad systematic search or new publication count claimed. Public text/abstract verification was performed separately. The 2022 PDF was not reopened or analyzed in full; archive listing direct retrieval failed, and abstract/indexed record excerpts were available. The user will supply it later. Earlier pass source-access limits continue to apply.

A. Peirce, C. S. (1906). *Prolegomena to an Apology for Pragmaticism*. DOI 10.5840/monist190616436. Historical transcription reread, CP 4.565–4.567: https://www.jfsowa.com/exgraphs/peirceoneg/prolegomena.htm . Rules permit deletion/insertion in polarity-appropriate areas, iteration/deiteration in included areas, and paired cuts without intervening content (Alpha restriction here; text also treats identity lines and alternate historical permissions). Do not silently import Beta rules.

B. Caterina, G., Gangle, R., & Tohmé, F. (2022). *Native diagrammatic soundness and completeness proofs for Peirce’s Existential Graphs (Alpha)*. Synthese 200, 471. DOI 10.1007/s11229-022-03903-8; OpenAlex W4308531516. Archive abstract/indexed listing https://philsci-archive-dev.library.pitt.edu/21196/ ; indexed manuscript mirror https://www.academia.edu/178526021/Native_diagrammatic_soundness_and_completeness_proofs_for_Peirce_s_Existential_Graphs_Alpha_ . Abstract reports a syntactic soundness proof and two constructive completeness proofs from the empty sheet. Pass 2 identifies CNF and Kalmár-style constructions from indexed excerpts; their complete derivations and diagrams are unverified here. The indexed September manuscript is not necessarily identical to the published version. No claim to implement either proof as written.

C. Francès de Mas, J., & Bowles, J. (2025). *A Novel Framework for Systematic Propositional Formula Simplification Based on Existential Graphs*. Theory and Practice of Logic Programming 25(3), 374–393. DOI 10.1017/S1471068424000140; OpenAlex W4399116287. Publisher HTML §3.2 Theorems 1–2 and §4 opening reexamined: https://www.cambridge.org/core/journals/theory-and-practice-of-logic-programming/article/novel-framework-for-systematic-propositional-formula-simplification-based-on-existential-graphs/40C60F438D91B660283ABA7C85359C65 . The authors report reversible rules and nonincrease of variables, clauses and literals, and distinguish EPR substitution and preservation of equivalence-class information. Their TWSR construction uses reversible primitive rules under conditions; we neither implement TWSR nor evaluate its comparative performance.

D. Stanford Encyclopedia of Philosophy, *Peirce’s Deductive Logic*, §2.2, https://plato.stanford.edu/entries/peirce-logic/ . Corroborates classical propositional Alpha and its syntax. P2's exact rule profile remains the local contract, not an assertion of equivalence to every historical formalization.

## 3. LS critical reading matrix (same five codes)

| Mode | A — Peirce | B — Caterina et al. | C — Francès de Mas & Bowles |
|---|---|---|---|
| LS2 Critical inquiry | Are individual edits legal? Can the blank-sheet derivation preserve independent earlier clauses? Which historical variants alter proof length? | Does the constructor reach the exact target graph, not merely a normal form? How are valuation branches discharged syntactically? What are proof-size and replay bounds? | Can preprocessing avoid avoidable distribution? Are reversible macros independently expandable? Can representative substitution discard evidence needed for original-variable equivalence? |
| LS4 Key concept clarity | Empty sheet, double cut, odd insertion, scoped iteration, occurrence vs type. | Tautology, soundness, constructive completeness, proof search, proof construction and checking; separate semantic partition from native derivation. | Equivalence preservation vs equisatisfiability, contextual reduction, implication graph, substitution map and termination. |
| LS5 Structure mapping | Blank -> paired empty cuts -> insert atom in odd area -> iterate into even area -> add other complemented literals; repeat per clause. This is our construction. | Reported native soundness and two constructive routes; local CNF route requires normalization, clause proof, bridge; local valuation route requires exhaustive branch coverage, verified leaves. Published detailed structure awaits PDF. | Contextual implication data -> match rule hypotheses -> reversible transformations -> retained equivalence classes -> simplify; source-reported sequence, not replicated. |
| LS8 Fact checking | CP 4.565–567 licenses the restricted Alpha primitives used here under the P2 profile; replay and truth checks test their local realization. | Abstract confirms two constructive proofs; local construction establishes only our specified endpoint. Raw CNF expansion and valuation branching measured separately, not authors' complexities. | §3.2 Theorems 1 and 2 report equivalence and size nonincrease. Nonincrease alone is not a universal strict termination measure; no inference that the authors' concrete algorithm fails to terminate. |
| LS9 Assumption identification | Finite containment, classical bivalence, stable atom types, distinct occurrences, no ligatures. | Finite formula and valuations, exact target translation, chosen calculus, faithful checker, explicit resource ceilings. Full-text theorem hypotheses remain to be extracted. | Valid contextual implications, retained equivalence-class data, admissible match and scope, correctly managed worklist. Simplification does not become an authority simply because it is smaller. |

## 4. Mathematical reconstruction — local construction

### 4.1 Equivalent CNF route

For signed literal l=(p,s), s=true denotes p, s=false denotes not-p. CNF is a sequence of clauses (disjunctions of signed literals). The empty conjunction is true; a CNF containing an empty clause is false. Use no fresh propositional variables. Preserve literal and clause multiplicity deliberately to expose raw distribution growth. For a finite Alpha area, recursively translate its positive content by conjunction (concatenate CNFs) and its negation by disjunction (Cartesian product and concatenation of clauses); each cut reverses polarity. Structural induction over the area tree, De Morgan laws and distributivity give pointwise equivalence on original valuations. The prototype independently evaluates input, CNF and re-encoded Alpha on every original valuation within the bound. This is not a native normalization certificate: it verifies a semantic bridge.

A finite CNF is a tautology iff each clause contains a complementary pair. Sufficiency: one of p and not-p is true under any valuation. Necessity: if a clause has no pair, assign every positive literal false and every negative literal true to its atom (consistent due to no pair), falsifying that entire clause and CNF. Empty CNF vacuously qualifies; empty clause fails. This elementary mathematical argument is independent of test counts.

With [X] denoting a cut, derive each tautological clause from blank with the following primitive trace, appended at root without disturbing earlier clauses:

1. Introduce double cut around an empty selection: `[[]]`.
2. Insert p in outer odd area: `[p []]`.
3. Iterate p into the inner cut: `[p [p]]`, the clause p OR not-p.
4. Add complements of remaining clause literals in the odd area: atom q for negative literal not-q, cut `[q]` for positive literal q. Each added conjunct weakens the outer negation, maintaining theoremhood. Preserve duplicates as distinct fresh occurrence IDs.

For m clauses of lengths r_j >= 2, this particular generator produces S = sum_j(r_j + 1) primitive steps. The empty CNF has zero steps. This is an upper/construction count for the specified method, not minimum proof length and not a bound for the published proof.

**Critical endpoint distinction:** The primitive native trace proves the *Alpha encoding of the CNF*, not necessarily the exact original Alpha graph. The additional pointwise equivalence bridge permits a mixed semantic/syntactic theoremhood certificate, not a fully native proof of the original syntax. Producing a legal native equivalence derivation back to the original graph remains an open obligation. A solver proof or semantic certificate likewise is not automatically a native Alpha derivation.

### 4.2 Valuation-partition route

Let V be the finite set of atom types. Use partial assignments u: subset(V) -> {0,1}. Evaluate the nested graph with Strong Kleene partial logic; a definite true/false result is sound for every total extension (structural induction). A definite node yields a leaf; an unknown node branches into u[p=false] and u[p=true] on the first unassigned atom in lexical order. The children partition the parent's extensions disjointly and exhaustively. On every path no variable repeats, so there are at most |V| splits; worst-case full tree size 2^(|V|+1)-1. Under a smaller operational node bound the generator raises Limit, not a false claim of non-theoremhood.

The independent leaf checker enumerates every extension using a separate Boolean evaluator, checks the asserted truth value, verifies exactly two branches with a fresh variable at each internal node, and requires exactly 2^|V| valuation checks. A false leaf supplies a checked countermodel; all true leaves certify theoremhood. Compact certificates can still be expensive to check under this deliberately exhaustive oracle. This is a semantic certificate tree, NOT the Kalmár-style native derivation from B. Converting branch assumptions and discharge into native diagrammatic steps is deferred.

### 4.3 Trust and verification boundary

The CNF constructor produces fresh occurrence IDs, explicit before/after states, rule identifiers and witnesses. Two native checkers examine traces: unchanged Pass 2 checker, and a separate restricted checker with independently implemented containment decoding, row-set frame preservation, source-scope checks and target structural signatures. The latter covers only root empty-wrap, literal insertion in odd areas and atom iteration, not the general Alpha calculus. It shares the row format and conceptual contract, and runs in the same process, so not an independently developed formal assurance system. Generator's atom/cut tuples and the Boolean oracle are independent of P2 parsing; shared input convention and authored fixtures remain common-mode risks.

The experimental pipeline distinguishes verified native endpoint, verified semantic bridge, checked countermodel, rejected certificate and resource limit. No generic denial follows from failure to construct a proof. `None` from CNF native construction means not all clauses meet the complementary-pair criterion; `Limit` denotes operational exhaustion. The benchmark independently checks actual countermodels and equivalences. No native trace is generated for non-tautologies. These are local research states, not final repository audit verdicts.

## 5. Experimental methods and results

Artifacts: `SG03_P3_construct.py`, `SG03_P3_results.json`. Python standard library plus unchanged companion `SG03_P2_replay.py` in the same directory. Run `python SG03_P3_construct.py`; it emits summary and regenerates the JSON. Fixed random seed 3103. Main suite: 12 hand-designed cases + 60 bounded random/tautology-wrapper cases; repeated or structurally related formulas possible; no statistical generalization or held-out accuracy claim. Separately 6 non-tautological scaling formulas and 5 tautological scaling formulas. Assertions are not independent trials.

| Assertion class | Passed |
|---|---:|
| CNF equivalence (all valuations, main suite) | 358 |
| Alpha re-encoding bridge (all valuations, main suite) | 358 |
| Split coverage | 72 |
| Split verdict | 72 |
| Native applicability | 72 |
| Independent restricted native replay | 49 |
| Pass 2 cross-replay | 49 |
| Checked main-suite countermodel | 23 |
| Native budget exhaustion | 48 |
| Tampered certificates | 7 |
| Other budget tests | 7 |
| Non-tautology scaling | 12 |
| Tautology scaling | 25 |
| **Total** | **1152/1152** |

Main suite: 49 tautologies, including blank sheet, 23 non-tautologies. 49 normalized native endpoints checked by both checkers, 1129 elementary steps total, 48 nonempty traces. Tautological scaling adds 5 traces, 444 steps. Across both groups 54 verified normalized endpoints (53 nonempty), 1573 primitive steps. Across both scaling and main cases 83 valuation-certificate tests. Seven tamper assertions reject false leaf, missing branch, repeated variable, forged occurrence source, wrong goal, missing step and wrong endpoint. Tests are authored, not adversarial fuzz certification.

Configured limits: 12 atom types, 512 input occurrences, cut depth 32, 4096 CNF clauses, 65536 CNF literals, 20000 native steps, 8191 valuation nodes. Limits are explicit local research choices. Input depth and size verified before construction; distributive products checked before materialization, step and tree counts bounded. The code is not a hardened untrusted-input service: it retains full before/after snapshots per step, potentially quadratic space, does not impose process time/memory limits, does not cap total serialized bytes or validate arbitrary JSON before allocation, and P2 replay is not resource-hardened. In particular a 20000-step limit is not a guarantee of affordable memory. No production claim.

## 6. Comparative scaling experiment

Use distinct variables x_i,y_i and D_k = OR_i(x_i AND y_i). Raw distributive CNF has 2^k clauses and k*2^k literal occurrences, each clause choosing one literal from each pair. The formula is not a tautology. This is a count for unsimplified local distribution, not a lower bound for all representations or for the cited authors' method. A second family T_k = (A OR not-A) OR D_k is a tautology. Raw CNF has 2^k clauses, each with k+2 literal occurrences including A and not-A; our native trace takes (k+3)*2^k steps. A first branch on A suffices for the Strong Kleene tree to conclude true on both children. The checker still exhaustively checks all 2^(2k+1) total valuations.

| k | D_k clauses | D_k split nodes | D_k valuations checked | T_k clauses | T_k native steps | T_k split nodes | T_k valuations checked |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 5 | 4 | 2 | 8 | 3 | 8 |
| 2 | 4 | 19 | 16 | 4 | 20 | 3 | 32 |
| 3 | 8 | 65 | 64 | 8 | 48 | 3 | 128 |
| 4 | 16 | 211 | 256 | 16 | 112 | 3 | 512 |
| 5 | 32 | 665 | 1024 | 32 | 256 | 3 | 2048 |
| 6 | 64 | 2059 | 4096 | not run (13 atoms exceed cap) | — | — | — |

Interpretation: the representation and branching policy influence generated evidence size; checking cost is a distinct metric. This is deliberately favorable to early branching on A and deliberately unfavorable to raw CNF (no tautology simplification). It demonstrates a functional tradeoff and the value of equivalence-preserving preprocessing, NOT a fair solver speed contest or general superiority of valuation-based methods. T_k can trivially simplify to true, which is exactly why a certified reduction option is worth examining. No wall-time comparison. No performance conclusions about the two published methods.

## 7. MF register delta (provisional; no canonical promotion)

| Candidate | Relation to prior findings | Evidence / discriminator |
|---|---|---|
| SG03-P3-MF01 — Normal-form endpoint and original goal are distinct proof obligations. | P2-MF01/04/05 | 54 CNF endpoints plus independently evaluated bridges; original-syntax native bridge not constructed. |
| SG03-P3-MF02 — Clause-wise complementary-pair constructor. | P2-MF05/06 | Mathematical iff criterion and explicit primitive proof with S=sum(r+1), plus empty case. |
| SG03-P3-MF03 — Valuation partition and coverage certificate. | P2-MF05/06 | Structural induction, disjoint exhaustive branches, verified false leaves, malformed tree rejections. |
| SG03-P3-MF04 — Independent checking layers and typed certificate authority. | P2-MF03/04/05 | Separate restricted parser/checker and P2 replay; semantic and native endpoints not interchangeable. |
| SG03-P3-MF05 — Certificate size, checking cost and proof-generation cost are distinct. | P2-MF06/07 | T_k: 3 nodes vs exponentially many oracle checks; deliberately raw CNF expands. |
| SG03-P3-MF06 — Resource-bounded execution is separate from logical completeness. | P2-MF06/07 | Limit tests; explicit UNKNOWN_BUDGET for verifier; still lacking global resource controls. |
| SG03-P3-MF07 — Provenance-preserving equivalence reduction as candidate preprocessor. | P2-MF07 | Source C §3.2, T_k discriminator, original-variable semantics retained; no EPR/TWSR implementation. |

Seven local refinements, not necessarily seven distinct canonical additions. No production use or closure implied. Preserve all P1/P2 candidates.

## 8. Open investigations (local OI delta)

1. Native back-translation: provide rule-by-rule normalization equivalence trace from CNF to original Alpha graph, including identity/occurrence correspondence. P1-D01/D05 and P2 macro/proof-generation issues advanced, not closed.
2. Published Kalmár construction: review actual deduction/discharge and branch merging from supplied PDF; semantic split tree is not a substitute. Retain the published theorem scope and exact rule profile.
3. Checker assurance: generalize beyond the restricted three-rule subset only after profile reconciliation; mechanized correctness and independent implementations, malformed serialization and mutation/fuzz tests remain open. No claim that all P2 bugs can be caught by P3.
4. Resource governance: time, memory, byte limits, proof compression, replay streaming, recursion, deterministic fuel and unknown status propagation; avoid quadratic retained snapshots where possible. Current test inputs and local caps are insufficient for hostile data.
5. Normalization choices: distinguish exact logical equivalence from equisatisfiability with auxiliary variables; certificate mappings and retained provenance; investigate C's simplifications rather than treating raw distribution as required.
6. Experimental design: independent generated/held-out fixtures, adversarial goal/atom mapping changes, variable-order sensitivity, certificate bytes and checking metrics. Compare methods according to functionality, not backend competition.
7. Canonical integration: reconcile all local MF and OI records, source-access levels and SG03 rule version. P1-D06 (Beta) remains deferred. No existing backlog entry overwritten or marked closed.

## 9. Halt / resumption boundary

Pass 3 bounded experiment complete. Literature proof audit remains partial. SG03 stays OPEN and PAUSED. No Pass 4, SG04 or further work initiated. On user-provided 2022 PDF and a subsequent user request, reserve three more document-grounded passes (provisional sequence P4–P6, not yet executed). Candidate review focus: exact syntax and native soundness; CNF constructive completeness and normalization; Kalmár construction and cross-reconciliation with P1–P3. Reconcile this proposed division with the actual document rather than assume its structure. The supplied PDF's version, pages, figures, proof statements and derivations will be the basis. No claim to have pre-read that document in full.
