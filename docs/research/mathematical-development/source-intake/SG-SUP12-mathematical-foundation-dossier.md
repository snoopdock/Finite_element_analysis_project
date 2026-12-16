# SUP12 synthesis C — Mathematical foundation dossier and residual proof register

2026-12-16. Consolidates the completed literature investigations, does not certify unresolved theorems or supersede their source records. Companion [contextual preservation](SG-SUP12-contextual-preservation-framework.md) and [semantic evaluation and profile contracts](SG-SUP12-semantic-evaluation-and-profile-contracts.md). Main-only supplemental research. Stage1, implementation, canonical MF numbering, official OI dispositions, MDP-M1d frozen counts and GROOVE hold unchanged. The owner accepted a provisional combined architecture as a basis, not as the final architecture.

## 1. Evidence policy and scope

The unit of adoption is a mathematical claim with its assumptions and justified consequence for a named operation, not a publication as a whole. Separate source statements, independently established restricted results, counterexamples to literal wording, possible corrections, hypotheses and engineering proposals. A counterexample to a proof step does not automatically refute its intended theorem; a finite test does not prove a universal claim. Report negative and null results. Exact editions, page/lemma references, source-specific evidence, tests and original issue IDs remain in linked source records. All open issues in this sequence are retained either explicitly below or by reference to their full authoritative register; no claim of a fresh examination of every page or of all historical MDP candidate rows. The current synthesis rechecked the repository source reviews and source hashes for locally available Habel 2005 and Kosiol 2022 PDFs against prior records; other earlier conclusions are inherited with their original qualifications, not independently recertified.

## 2. Core SG corpus and representation boundaries

Authoritative historical overview: [R6-SG overall review](../../semantic-engine/R6-SG-overall-review.md); [source register](../../semantic-engine/Source-register.md). The eight units SG01–SG08 investigated nine core sources. Retain all REV01–05 residuals and source-specific issues in those records.

| Source/unit | Candidate contribution | Unresolved boundary / restriction |
|---|---|---|
| R01 Woods 1975, R02 Handbook (SG01) | Explicit identity, relation arity, roles, carrier vs interpretation | Codec, round-trip fidelity, raw archive and identity-lane tests; graph proximity is not logical relation or equality; no general representational equivalence |
| R03 Chein–Mugnier 2009, R02 (SG02) | Conceptual graph projection, restricted finite homomorphism reasoning | Matching class, typing and relation encoding qualifications; proof for broader types and supported translations; graph homomorphism not automatically monic DPO match |
| R04 Peirce 1906, R05 Caterina–Gangle–Tohmé (SG03) | Alpha reasoning and diagrammatic logical representation | Deferred CNF argument and R05 P2/P3; syntax/semantics and diagrams not interchangeable |
| R04, R06 Bellucci–Pietarinen (SG04) | Beta scope, identity and diagrammatic semantics | Scope/binding rules and modern visual formalism qualification; do not infer graph equivalence from layout |
| R07 Baget–Mugnier 2002, R03 (SG05) | Range-restricted named closure and transition separation | Arbitrary chase termination, unrestricted expressive/admission assumptions, hardness and missing visual evidence; prior corrupted/uploaded image-only source fidelity remains a documentary issue unless specifically verified |
| R08 Plump 1999 (SG06) | Term graph sharing, rewriting and selective operation correspondence | Exact sharing versus unfolding, 9 vs 6 template deviation, source-specific S01–S09 and dependency routes (section 3) |
| R09 König–Nolte–Padberg–Rensink 2018 (SG07) | Monic DPO operational profile, graph transformation verification | Native implementation limits, profile eligibility, gluing and track requirements, restricted model-checking guarantees (section 4) |
| SG08 cross-source synthesis | 13-operation E/P/U representation matrix, SGFS and receipt proposals | Operation-qualified equivalence only; no universal canonical representation, S12 adoption or policy authority; outstanding conformance and identity/translation obligations |

Core source versions/fidelity and REV residuals should be handled by the original source records. Final Plump edition subsequently recovered, resolving acquisition only, not the proof. Keep distinct the mathematical truth of a constraint and the truth of a scientific claim represented by extracted evidence.

## 3. Term graphs: unresolved exact factorization and collapse

[SG-R08 final-edition supplement](SG-R08-final-edition-supplement.md) controls status. Retain source issue labels S01–S09 and dependencies D1,D2,D3,D4,D6,D7 and dissertation route; no change in classification. Dossier emphasizes:
- S02-C01 / Habel–Plump 1996 Lemma 6.6: exact substitution factorization under graph equality/sharing. Term unfolding equivalence is weaker; related Lemma 6.1 and S01 Lemma 15 need exact lifting under the specified sharing convention. No established counterexample to solution completeness.
- S05: revised 1995 narrowing explicitly including collapse; separate exact copy/sharing equality, collapse and represented term equality. Need correspondences before adopting.
- S06: strong joinability not a necessary condition in general; undecidability for general terminating hypergraphs limits confluence claims. No generic confluent repair promise.
- S07: modularity requires crosswise disjointness and applicable hypotheses.
- S08: garbage, roots and pointed correspondence must be explicit, not quotient away evidence or provenance.
- S09: confluence decision requires termination and special profile.
- Retain all remaining steps and documentary obligations in supplement; exact edition collation and dissertation dependency remain deferred.
These are related to CP correspondence but not instances of the monic DPO proofs without additional interpretation and lifting.

## 4. Supplemental graph conditions / verification literature

[Graph conditions and verification bounded source intake](SG-SUP-2026-12-14-graph-conditions-and-verification.md) contains exact references, statuses and due qualifications for SUP10–SUP17; no promotion here.

| Intake | Reusable idea | Residual proof / limitation |
|---|---|---|
| SUP10 Rensink | Graph formulation of first-order logic | Noninjective FOL interpretation vs monic match; no supplied flat direct evaluation proof; require translation and domain qualification |
| SUP11 Andries et al. | General graph transformation, units, context | Operation direction, inverse validity, transactional scope; not a universal inverse |
| SUP12 Habel–Pennemann 2005 | Nested conditions and shifts | Object/match aggregation, Lemma 1 scope and substitution, context lifting, formal source corrections still open |
| SUP13 attributed abstraction | Abstraction/simulation | Concrete-to-abstract soundness, refinements and spurious witnesses; separate model profiles |
| SUP14 NAC confluence | Negative application conditions | context restrictions, conflict/dependency coverage, strong joining not necessary in general |
| SUP15 Pennemann 2008 | Resolution and condition reasoning | Soundness vs completeness, resource-bound UNKNOWN; no generalized decision oracle |
| SUP16 modal abstraction | Bounded modal verification | Lifting and representation limits; bounded model satisfaction not unbounded reachability |
| SUP17 incremental RETE | Shared incremental matching | Negative/global dependencies and invalidation, exact incremental vs batch equivalence; no complexity cure |

GROOVE remains paused per [GROOVE-HOLD-001](../../semantic-engine/supplemental-research/R6-SG/SG-R09/groove/GROOVE-HOLD-001-decision-rationale-and-literature-pause.md). Partial A04/A08/A09/A11 and unresolved L01/L02 remain as recorded. Do not equate research demonstrations with graph engine integration; do not reopen platform-specific work.

## 5. Detailed SUP12 follow-up reconciliation (source-local IDs)

| Source record | Preserved finding / remaining obligation | Synthesis routing |
|---|---|---|
| [Habel–Pennemann Lemma 1](SG-SUP12-B-substitution.md) | Object equivalence does not imply match-point equivalence; ordered pair/loop counterexample. Converse also requires explicit object aggregation. Qualify revised statement by reachable points, same binder and mode; source interpretation not closed by structural induction on a restricted modern profile. | CP1, SE scope/binding |
| [KSTZ 2020/2022](SG-SUP12-KSTZ-reconciliation.md) | 2020 normalized index is not 2022 absolute count; avoid transfer of invariant across denominator changes. 2022 Lemma 5 structural replacement need not satisfy suffix; preserve exact semantic witness. Re-evaluate proof dependencies and source conclusions. | CP2/CP3, PSP metrics |
| [KSTZ 2022 Proposition 4 and constraint classes](SG-SUP12-Proposition-4-and-constraint-categories.md) | Minimal overlap can omit blocker from real host. Direct sustaining requires actual scoped truth and survival; distinguish sufficient conservative guard vs necessary-and-sufficient actual check. Validate overlap completeness, all quantifiers and track map; replacement with actual valid witness. | CP2/CP3, SE |
| [Lauer master's thesis](SG-SUP12-Lauer-2023-master-thesis.md) T01 | Eq. 3.1 context-sensitive partial satisfaction / construction weakness; qualify actual host and scope. | CP1–3, PSP |
| T02 | Eq. 3.3/3.4 literal index-bound issue; example kmax 1 to -1. Establish boundary conventions and valid indices before adoption. | PSP |
| T03 | Algorithm 2 terminal invalid branch, worklist direction slips; finite worklist does not prove repair termination. | search/certificates |
| T04 | Separate partial metric and full decision, architecture provisional. Exponential growth to be recorded. | SE/PSP |
| [Lauer et al. Empowering model repair](SG-SUP12-Lauer-empowering-model-repair.md) L01 | Literal IG(P,G) vs IG(P,Q) problem; retain counterexample and intended domain as open, not silently correct publication. | CP2 |
| L02 | Conservative conflict direction; possible vs confirmed conflict vs unresolved; reset flag and soundness of dependency analysis. | guard and search |
| L03 | Strict progress not guaranteed by nonincrease; macro endpoint and intermediate safety distinguished; need well-founded rank and scope. | CP3/CP4 |
| L04 | Prototype, experimental scope, rule generation and search limitations, applicability not universal. | engineering qualification |
| [Fritsche et al. 2026](SG-SUP12-Fritsche-2026-weakest-application-conditions.md) F01 | Printed Left duplicates first disjunct; corrected candidate must include appropriate remaining cases, exact transport proof and source confirmation. | CP1/CP4 |
| F02 | Source p vs result p' and notation/argument/sign inconsistencies in direct improvement; re-derive from actual occurrence differences rather than silently choose a sign. | CP4 |
| F03 | Overlap multiplicity, automorphisms, representation-dependent counts: occurrence keys and correspondence / multiplicity theorem needed. | CP4/PSP |
| F04 | Forbidden-pattern simplification not general nested-condition semantics; qualify hard-constraint integration and full context. | SE/guard |
| F05 | Greedy ranking not complete repair search; cyclic conflicts, stopping and strictly decreasing score assumptions require proof. | search |
| Fritsche evaluation | Hand-built conditions and chosen metric; no general performance/semantic guarantee or transferable ranking optimum. | empirical qualification |

Further article-specific details, counterexamples, verified finite tests and page references are retained in each linked report; no reduction of their limits or change in their status. The four mathematical problems are not unified by assuming all notions of substitution identical. Rather, CP1–CP4 give an operation-relative framework with typed scope, match class, observation, correspondence, preservation/reflection direction and explicit missing hypotheses.

## 6. Consolidated proof workload (local dossier labels, not canonical IDs)

These are proof requirements, not additional OI allocations. Map to the existing A–H grouping in the KSTZ review (all original 21 proposals remain linked there).

| Group | Proof or qualification required | Dependencies / acceptance |
|---|---|---|
| A progress | Actual semantic deficit preservation and strict progress under a defined rank; show earlier prefixes preserved and stable occurrence identity; distinct global-vs-local and macro-vs-step properties | CP3/CP4; nonincrease insufficient; bounded test variants incl. newly added obligations and churn |
| B substitution | Match-point congruence, mode/base compatibility, forward witness transport and universal backward coverage; distinguish object equivalence, structural eligibility and suffix satisfaction | CP1/CP2; proof by structural induction for admitted syntax; original HP/KSTZ source reconciliation still open |
| C derivation | Exact shifts, Left/weakest preconditions, rule application, gluing and transport; completeness of overlap compilation, all rule-induced new/deleted/changed observations | CP4; follow HP2009. Need full source-to-target correspondence for each supported rule/profile and domain |
| D evidence | Complete semantic observation vs evidence completeness; proof/counterexample verification, negative/positive/global dependencies, concrete-to-abstract lifting, exact source versions | SE01–10, integration criteria; unknown/unsupported not failure of constraint |
| E guard trust | Classify hard invariant, precondition, soft target, repair effect, advisory score and contextual assumptions separately; distinguish proof of no side effect, actual side effect, possible conflict and unknown | Qualify conservative static analyses, actual host checks and full context; trust/authority explicit |
| F finding identity | Occurrence key stability, automorphisms, overlap deduplication, track correspondence, churn; where source occurrence identity is unavailable declare incomparability | CP4/PSP01–10; distinguish sets from multisets and normalized vs absolute scores |
| G policy | Semantic status and partial profile provide evidence, not policy decision. Incomparable/incomplete metrics and unresolved proof cannot silently authorize edits. | Existing authority holds, graph library choice according to relevance; no policy adopted |
| H stopping | Termination under explicit well-founded order, bounded exploration, cycles and fixed points, failure vs exhaustion vs unknown, macro intermediate constraints | No universal termination/completeness/optimality claim; separate search completeness and repair proof |

Cross-cutting source obligations: SG representation round-trip and semantic preservation; nonmonic and attributed profiles; open-world/completion consistency; term graph exact sharing/collapse; abstraction and incremental dependency completeness; proof checking and source authenticity. Keep these out of the monic finite theorem until their independent prerequisites pass.

## 7. Contract and testing deliverables

[CP framework](SG-SUP12-contextual-preservation-framework.md) gives restricted arguments for CP1 (context congruence), CP2 (valid witnesses and back/forth relation), CP3 (scoped deficit), CP4 (occurrence correspondence and delta). General source theorem corrections and lifting across carriers remain open. [Contracts](SG-SUP12-semantic-evaluation-and-profile-contracts.md) defines semantic status, epistemic limitations, optional PSP observations, shared computational substrate, cost/budgets, admission and 26 proposed acceptance criteria (SE01–10, PSP01–10, IN01–06); these are specification acceptance requirements, not completed implementation tests. For exact finite admitted constraints decisive truth certificates are allowed without exhaustive enumeration; partial score may need more enumeration, not less. Growth of nonempty subsets 2^n-1 and overlap/match spaces is explicitly recorded. Resource exhaustion cannot become logical falsity. Demand cold/batch vs incremental equivalence, negative dependency invalidation, identity and scope testing, and instrumentation verifying nonduplicated work.

Executed bounded checks underlying companion docs: 2728 context aggregations, 31 loop-host fixtures (22 counterexamples in designated object-equivalence construction), 4 replacement cases (2 valid, 1 witness loss under structural replacement), 64 prefix/success-set pairs (27 sustaining, 19 strict), 625 ledger pairs (32 zero-net churn), 72 three-valued partial fixtures (48 definitive sound, 24 unknown incl. 3 logically decisive but unresolved). These counts are fixtures and sanity checks, not independent samples or proof. Context aggregation checks are deliberately limited sanity comparisons, not general syntax verification. No CI or production engine tests performed in this research step.

## 8. Relationship to frozen project development and open issues

The [MDP-M1d-B15 suspension/resumption record](../MDP-M1d-B15-suspension-and-resumption.md), source census, source-lineage/ OI mapping and qualification protocol remain authoritative for historical inventory and routing. Frozen inventory: 474 provisional groups, 408 queued and 66 deferred, 169 existing atomic and 452 historical groups as separately counted in original inventory; these are not additive. 60 unread semantic texts / 51 deferred linked evidence in that record; next M1d-B16 SG-P08 five items only after owner authorizes. Existing official OIs, historical groups and canonical IDs remain unmodified. Link this dossier as supplemental evidence when each relevant unit is resumed; reconcile ID-based source evidence without creating duplicates. No closure implied by recording a candidate sufficient condition. No reopening GROOVE.

## 9. Next source and bounded admission

Recommend Annegret Habel and Karl-Heinz Pennemann (2009), *Correctness of high-level transformation systems relative to nested conditions*, Mathematical Structures in Computer Science 19, 245–296, DOI [10.1017/S0960129508007202](https://doi.org/10.1017/S0960129508007202); [author-hosted full text](https://uol.de/f/2/dept/informatik/ag/fs/fs-pub/mscs-HP09.pdf). Distinct from 2005 paper already reviewed. Target sections 3–7 (nested conditions, A/Shift, Left, gluing, transformation equivalences, pre/postcondition constructions) and relevant limits in section 8; check exact theorem hypotheses, object vs match semantics, preservation of truth under rewriting and the exact domain of weakest liberal precondition versus termination-sensitive guarantees. Prioritize whether its formal transformations discharge CP1/CP4 and guard obligations and where counterexamples persist. Do not start a new broad tool/platform campaign. After this targeted intake, decide whether to resume the frozen mathematical roadmap rather than extending literature indefinitely. No article examined or theorem accepted merely because recommended.

## 10. Decision discipline

Retain the architecture as a working basis only, with semantic evaluation and partial profiling sharing qualified primitive operations but distinct meaning and authority. Adoption gated by source-proof reconciliation, bounded profile and acceptance criteria, traceable limitations, then implementation qualification later. No changes to engine behavior or official acceptance made in this synthesis.
