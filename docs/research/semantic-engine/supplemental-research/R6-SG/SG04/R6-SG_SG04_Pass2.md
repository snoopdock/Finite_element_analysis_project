# R6-SG | SG04 — Existential Graphs Beta | Pass 2

**Date:** 2026-12-12. **Disposition:** COMPLETE_WITHIN_SCOPE, SG04 OPEN. Research only. No independent qualification, engineering admission, full historical Beta proof reconstruction or SG03 source closure. Pass 1 baseline commit `94ad791612b6177292147b578dfeffa606e2152c`. No new core sources or named fixture families. Pass 3 not initiated.

## 1. Source and method ledger

- SG-R04: C. S. Peirce (1906), *Prolegomena to an Apology for Pragmaticism*, The Monist 16(4), 492–546, DOI [10.5840/monist190616436](https://doi.org/10.5840/monist190616436). Reopened actual 55-page supplied original, SHA256 `156fa0b61765524374f4998088c7729199e49a224f54024253c6f638424c100c`; matches Pass 1/source intake. PDF page = printed page minus 491. Re-examined Conventions 3–5 (pp.528–532), rules (535–538), selective interpretation (539–542), syllogism (542–544), using original text and rendered figures. Fig.9–11 on p.538 illustrates copying a predicate with its corresponding identity attachment and then erasure; Figs.15–22 establish a sequence of seven transformations, not just endpoint entailment. Source interpretation includes provinces/tinctures, expressly excluded here. Fig.13 has modal coloring: our classical equality tests do not reconstruct its full modality.
- SG-R06: F. Bellucci and A.-V. Pietarinen (2021), *An analysis of Existential Graphs–part 2: Beta*, Synthese 199, 7705–7726, DOI [10.1007/s11229-021-03134-3](https://doi.org/10.1007/s11229-021-03134-3). Reopened [publisher HTML](https://link.springer.com/article/10.1007/s11229-021-03134-3), especially §§4–6 and notes 4, 13. Modern PDF repository URL inaccessible on renewed attempt; exact modern figure collation and raw-file hash remain deferred. Do not equate figure-associated textual commentary with image inspection.
- ScholarGPT exact DOI lookups after independent mathematical reconstruction and initial experiment: OpenAlex W2090696193 and W3158995209, title/year/volume/pages/authors matched. Modern abstract confirms nonlinearity/occurrence reference and same-area permutations; original record had no abstract. No broad search/new lineage: the existing R6 core source boundary retained. Metadata is not a proof review. Source text and our own mathematical arguments independently examined by the assistant, not a separate human reviewer. LS2/4/5/8/9 below.

## 2. LS2 — critical questions

1. Can an identity component be contracted without examining boundary attachments? No: components with zero, one or several enclosing anchors have different residual semantics. Equality on distinct enclosing variables must remain a condition in the inner region. Counterexample in §4.
2. Are predicate-free intermediate areas automatically empty for double-cut elimination? No: independent existential binders or multiple anchors may change quantification or impose equality. Pass 2 specifies a sufficient subset, not an iff characterization of all valid collapses.
3. Do equivalent formulas or equal model results certify a particular native rule? No: exact edit frame, scope, occurrence transport and source-rule correspondence remain additional obligations. F09 deliberately refuses a redundant intervening spot even when truth-equivalent in the particular context. The source's alternative permissions (pp.536–538), first permission and corresponding peg requirement cannot be replaced by one undifferentiated graph edit.

## 3. LS4 and LS5 — formal grammar, interfaces and dependencies

Use unchanged Pass 1 graph dataclass G=(areas,segments,spots,joins,crossings). One rooted tree, unique IDs, every spot's numbered arguments local, every join within one area, each crossing from immediate parent segment to inner segment; repeated arguments allowed. All segment IDs globally fresh. Inherited source-local bounds: domain size 1–4, depth ≤3, at most eight areas, eight segments, eight spots, ten total connectors, P,Q unary and R binary. Classical nonempty single-sorted structures with actual equality; no constants, modalities, functions, raw graphical parser, arbitrary input or resource-hardening claim. This is a Beta-inspired research profile, not a full native topological syntax. Segment branching macro not identical to a Peirce teridentity drawing.

An area is an open predicate of its incoming interface (parent variables), even though the entire root is closed. Define local segment set X, local predicate conjunction A, equality joins J, incoming crossings C, children b. For an enclosing assignment e, S_a(e) iff there exists t:X→D satisfying A,J,C and all negated child satisfactions. Translation T_a(e)=∃X(A∧J∧C∧∧_b ¬T_b). Structural induction: leaves are direct existential assignments; each child equivalence under the extended environment transports through negation and conjunction; the existential block preserves pointwise equivalence. This works over arbitrary nonempty domains for the defined finite grammar, not just tested domains. The executable evaluators are bounded finite only. Parent attachment and inherited representative must be carried through recursion rather than recomputing global connectivity.

Dependency: area-tree grammar and ordered incidence (SG01/P1) → local join-component decomposition → boundary anchor set → representative selection + residual guard + binder map → recursive formula normalization → scope-preserving semantic correspondence → conservative double-cut promotion → future exact native proof-step replay. The actual dependency is on ancestry and referenced variable, not raw graph depth alone; sibling areas are not one quantification block. Graph type, source instance, formula equivalence and exact transform receipts remain distinct.

## 4. LS8 — scoped equality elimination theorem (our reconstruction)

Given any region with local equality graph on X, take each connected component K of local joins. Let B_K be the set of parent variables attached to members of K by incoming equality crossings. Recursively use inherited representatives, preserving fresh names. Then:

| Anchor set | Representative | Remaining quantifier/condition |
|---|---|---|
| Empty | One fresh local member r_K | Bind existentially; no boundary equality |
| Singleton {x} | x | No new binding; substitute x for members of K |
| Several {x1,…,xk} | x1 | No new binding; retain guard ∧_{i=2..k} x1=xi in this area |

Substitute representatives in ordered spot arguments and in all dependent inner connections. The proof is assignment-based: any satisfying local valuation is constant on K; for anchored components it equals the value of every anchor, hence satisfies guards; for unanchored components its one value provides the reduced witness. Conversely, assign all members of K the representative's value; the guards ensure all original crossings and local joins hold. Extend/restrict child environments by this correspondence. Induct on child areas to preserve all nested negations. This is a bijection of local satisfying assignments conditional on fixed boundary valuation and chosen unanchored representatives, not a bijection of graphical occurrences, formula syntax or projected answers. Redundant edges and multiplicity cannot be recovered from normalized syntax alone. Retain the source graph and per-area classes, anchors, representative, residual guards and bindings as a receipt. The implementation uses locally computed undirected components and recursive AST generation; not global union-find. No claim that normalizer outputs unique formulas under arbitrary isomorphism or logical equivalence.

Example: ∃u v w(u=v ∧ u=x ∧ v=y ∧ R(v,w)) ⇔ x=y ∧ ∃w R(x,w). In a cut, ¬∃u v(u=x∧v=y∧u=v) ⇔ x≠y. In root context P(x)∧Q(y), joining x and y globally changes ∃x y(P(x)∧Q(y)∧x≠y) into an inconsistent formula. D={0,1}, P={0},Q={1} gives true vs false. This disproves global coalescence under scoped equality, not positive BG normalization under its own assumptions (MF-A-0113).

Further source-critical issue: Peirce p.530 explicitly permits disconnected lines to co-denote; a separate component is not an inequality constraint. Source p.531 distinguishes bridge from actual junction and requires outer-first selective interpretation. Modern article §4 explains occurrence reference and §5 scope dependence; note 13 makes branching an explicit consideration. The historical claim of graphical analysis is not a proof of this algorithm or the graph-to-AST translation. We distinguish source claim from reconstruction.

## 5. LS8 — double-cut sufficient conditions and exact transport

Consider a parent area p with outer cut area m and its sole child i. Assume (i) no predicate spots in m, (ii) exactly one child i, (iii) every local join component of m has exactly one distinct **original parent segment** as anchor, (iv) admitted grammar and fresh segment/occurrence IDs. Conditions intentionally conservative, allowing no unanchored components or multi-anchor guards even if redundant. Local joins and duplicate attachments to the same parent may be normalized. Require source-native diagram correspondence separately; e.g. our sufficient subset may include local connector structure not literally a historical pass-through drawing. No claim every semantic collapse is a native rule.

By §4, T_m(e)=¬T_i(e transported) because all middle variables are uniquely determined and all local equality constraints are tautologically satisfied after substitution. Therefore ¬T_m = T_i. In the parent, promote inner witnesses into its existential block. They are fresh and absent from other parent conjuncts, including its other children, so ∃x(A∧∃y B)⇔∃x y(A∧B). The promotion preserves descendants and ordered incidences. Holds in both even and odd outer contexts by equivalence congruence, not simply by parity of the root. The constructor removes the two area IDs and the intermediate bindings/connectors, converts crossings from middle to inner into local joins at parent using transport, moves inner segments/spots/local joins and immediate child-parent references, and validates result. All unrelated occurrences retained. No inverse insertion constructor or adversarial receipt verifier in this pass.

Two counterexamples to deleting apparently blank cuts:

1. Middle witness u with no outer anchor, inner v tied to u and P(v). Outer fragment ¬∃u¬∃v(v=u∧P(v)) ⇔ ∀u P(u). Naive collapse to ∃v P(v) changes truth for D={0,1}, P={0}. This is not a counterexample to Peirce's stated third permission (middle witness is not a purely passing ligature).
2. Middle u attached to outer x,y. Then ¬∃u(u=x∧u=y∧¬H(u)) ⇔ x≠y ∨ H(x). Omitting the guard or moving it to the outer positive block is not generally equivalent. Concrete fixture P(x),Q(y) outer, P(v) inner with v=u. Original holds whenever P,Q nonempty, since P(x) already true; wrong collapse imposing x=y requires P∩Q≠∅. Same two-element countermodel as §4 but distinct transformation obligation. A guard may be conditionally redundant in some contexts; this does not justify unconditional merge.

Source p.538 allows through-going ligatures between consecutive cuts with otherwise empty region; pp.541–542 discuss selective-based and alternative-iteration justification. Our theorem supplies a mathematically transparent sufficient condition for the selected segment grammar. F09 includes blank/through-only, two independent anchors, odd parent and retained inner descendant. Five invalid cases refused (unbound middle, multi-anchor middle, two extra predicate fixtures, extra child). Even the redundant predicate fixture is refused. Figs.15–22 syllogism inspected as source, not replayed; that and peg-preserving iteration are Pass 3 tasks.

## 6. Other mathematical boundaries

Local identity joining adds a conjunct, so implies pre-join body; existential quantification is monotone and outer cuts reverse polarity. Thus even erasure/sever and odd insertion/join are entailment directions when grammar, bindings and edit frame stay fixed. For scope-changing edits the simple argument is insufficient. Iteration with corresponding peg references requires exact interface mapping; copying a label or shape while changing a referenced witness is not the same rule (Peirce p.536). Full rule admission/replay pending.

Fresh renaming and permutation of same-area existential block preserve semantics by bijection of assignments. Capture-avoiding replacement retains all free boundary variables; nested scopes not merged just for matching names. Occurrence-reference does not imply semantic canonicality (Bellucci/Pietarinen note 4 explicitly acknowledges double-negation redundancy). In a positive root-only fragment, local equality classes and ordered predicate tuples form a relational query; truth in a complete finite interpretation iff a homomorphism of its quotient variables into the model exists. This follows directly by assignment↔map, including isolated variables and empty conjunction. It is not a general homomorphism procedure for negative regions or alternation, and not a claim of truth of facts in incomplete evidence. No UNA. Distinct predicate argument positions must not be identified by unordered edge storage.

## 7. LS9 — assumptions and limitations

- Classical bivalence, ordinary identity, fixed nonempty universe, function-free ordered signature. No modal/province semantics, intensional claims, causal interpretation or complete observed-inventory assumption.
- Pointwise equivalence at interface is stronger than agreement after closing in a particular root context. No reliance on closed-endpoint agreement alone. Finite tests bounded and reuse models and original graph validator; shared P1 evaluator/translation, independently implemented normalizer and explicit set/equality checks do not constitute an external reviewer or formal verification of Python. The proof argument covers the abstract grammar, not its malformed serialized inputs.
- Scope topology/geometry decoder, raw stroke junctions and historical teridentity, constants, empty-domain profile, multi-universe semantics, resource/cancellation and certificate parser not implemented. Fixed sufficient double-cut profile is not maximal, not complete native calculus and not a general validity decision method. No claim of independent verification of every published theorem.
- Chosen receipt format and anchoring condition are our local experimental design decisions. Boundaries retained exactly; new variants within F01–F12, not new named families. Do not treat 35,065 dependent checks as independent observations. Original fixture F12 proposition 4 remains Boolean composition in P1, not native graph here.

## 8. Executed experiment and reproducibility

Run beside archived P1: `python SG04_P2_normalization.py SG04_P2_results.json`. P1 is rerun in-process with stdout suppressed and argv restored; no P1 files altered. P1 exact SHA256 `3545cdb8baf73673e1c61c1204f0d91308025293feb36044ae0d0b485c3685cb`. Python 3.13.5. Final two full executions produced identical JSON. Script SHA256 `c2f874121fc5805c76293917062d532413b3fb4ca34ac081c28e6695ae8aa37f`, JSON SHA256 `ec3b3e44b676f1c4fb3e6a54946bc7e1f1dfff1e9eb4effa015aa0476af18c81`; git blob IDs `d04a044f7aa668eccfb9fc980b3337bc2f20e063`, `886282bc6c5fc0a5303fe8ef6cb54e47043d8912`.

| Family | Pass 2 assertion count |
|---|---:|
| F01 shared/separate | 1702 |
| F02 ordered roles | 1570 |
| F03 repeated pegs / inequality | 4307 |
| F04 existential negation | 2724 |
| F05 universal conditional | 681 |
| F06 dependent quantification | 2154 |
| F07 scoped equality and interface | 7187 |
| F08 sibling scope | 1362 |
| F09 double cuts and transport | 6232 |
| F10 equality polarity | 2042 |
| F11 freshness/order | 1963 |
| F12 four quantifier forms | 3140 |
| Cross-family witness coverage | 1 |
| Total | 35065 |

13,358 graph/model or collapse/model cases (not unique cases), plus other comparisons and structural checks. 4,802 open-boundary assignment cases compare direct exhaustive u,v,w assignments, reduced formula and actual generated normalized child AST under x,y. This count includes all boundary pairs across 538 binary models (530 exhaustive size 1–3 + eight selected size 4). All 340 unary pairs and 392 mixed models reused as in Pass 1. Three recorded countermodel keys (two share a model); five admitted collapse variants and five rejected. P1 regression 27,108 additional assertions; cumulative P1/P2 counts 62,173, not independent samples. No unexpected failed test; final strengthening of the boundary experiment additionally evaluated actual generated AST, results unchanged. No production tests.

## 9. Provisional candidate records and OI routing

No canonical numbers allocated; retain existing 129 atomic/452 historical baseline subject to later live reconciliation. The local findings below extend Pass 1, not seven independent novel discoveries.

| Local key | Candidate / residual | Existing routes |
|---|---|---|
| SG04-P2-MF01 | Open-area pointwise compositional translation, interface assignment transport | MF-A-0015/0048/0062/0126; P1-MF01/02 |
| SG04-P2-MF02 | Local equality-class elimination with zero/one/multiple anchor cases | MF-A-0055/0056/0113; P1-MF03 |
| SG04-P2-MF03 | Scoped residual guards, global-merge and polarity counterexamples | MF-A-0034/0051/0059/0126; P1-MF03/05 |
| SG04-P2-MF04 | Sufficient double-cut promotion and exact binder transport | MF-A-0032/0062/0126/0127; P1-MF05/06 |
| SG04-P2-MF05 | Freshness, local-block permutation, interface equality vs closure equivalence | MF-A-0018/0048/0060/0111/0127; P1-MF06 |
| SG04-P2-MF06 | Positive root-only quotient assignment ↔ model homomorphism; non-generalization to negation | MF-A-0113/0114/0125; P1-MF04 |
| SG04-P2-MF07 | Semantic normalization vs exact rule admission and finite checking vs proof | MF-A-0025/0036/0062/0127/0129; P1-MF07 |

OI groups (research only; no official OI allocation or closure):

- SG04-P2-OI01: full modern SG-R06 figure comparison/raw source access remains (MRB-010).
- SG04-P2-OI02: native topological-to-segment encoding, bridges/branches, all boundary crossing patterns, exact proof of grammar correspondence (MRB-010, CRB-002).
- SG04-P2-OI03: independent checker of component/anchor/guard and binder-map receipt, malformed inputs and provenance (MRB-010, OI-09/13/14 family).
- SG04-P2-OI04: general double-cut rules and inverse construction, peg-preserving iteration, exact trace frame and seven-step syllogism (MRB-010, OI-09/13/14 family).
- SG04-P2-OI05: finite-domain and budget/negative-certificate boundaries, independent full interpreter (MRB-001/010; OI-02/03/06/08/11).
- SG04-P2-OI06: positive BG/Beta homomorphism correspondence with admissible type/coref and identity profiles; actual adapters not examined (MRB-010, CRB-002/004).
- SG04-P2-OI07: constants, empty domains, modal/tincture semantics excluded; reconcile P1/P2/P3 local keys only after remaining examination; SG03 full proof separately paused (MRB-001/010, CRB-001/004/007).

## 10. Disposition and next pass

P1-OI02/03/04 advanced through scoped interface theorem, guard preservation and conservative collapse; not closed. P1-OI01/05/06/07 remain outstanding or partly clarified. Native Beta proof-checker correspondence not established. Pass 3 should focus on a versioned subset of exact before/after transformations, copying with verified peg bindings and independent replay, preferably Peirce's seven-step syllogism if every step is supported by admitted representation. Do not silently relax the grammar or claim successful historical replay from equivalent endpoints. No SG05, production architecture, engineering branch, QF/S00 or official OI work. 
