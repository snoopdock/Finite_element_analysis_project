# Formal mathematical candidate register — starter extraction

**Revision 1 | 2026-12-09 | PENDING.** Eight scoped initial records, not independently verified theorems. Parent groups unchanged; ancillary claims not yet atomized. Proof sketches are reconstructions, not independent review or novel discovery. All records v1, independent reviewer unassigned, mathematical status PENDING, work QUEUED for relevant unit, engineering admission NONE. No executable evidence replayed. Read sources and PE when activating; parent links via [routing index](MF-routing-index.md). Follow [record standard](MF-record-standard.md).

## MF-A-0001 — Model-set characterization of consequence

**Type:** Proposition. **Unit:** S01 / S03-I. **Parents:** MF-01-02, MF-17-03. **Proposed REQUIRES:** None among starter records; external elementary definitions/theorems subject to review. **Disposition:** PENDING.

Fixed language L, admissible model class K, common satisfaction relation; Γ,Δ sets of sentences. Define Mod_K(Γ)={m∈K:m satisfies Γ}; Γ⊨_KΔ means all models of Γ satisfy Δ. **Statement:** Γ⊨_KΔ iff Mod_K(Γ)⊆Mod_K(Δ). **Argument:** expand the definition. Empty model sets yield vacuous consequence. Factual use needs independent evidence. Review PE-01 §2 and MF-17-03 in same interpretation; no actual proof receipt or intensional identity claim.

## MF-A-0002 — Finite positive Horn closure

**Type:** Proposition. **Unit:** S03. **Parents:** MF-06-09, MF-22-09. **Proposed REQUIRES:** None among starter records; external elementary definitions/theorems subject to review. **Disposition:** PENDING.

Finite atom set V, seed S0⊆V, fixed finite positive ground rule set R with (P,h), P⊆V,h∈V. Define F(S)=S∪{h:(P,h)∈R,P⊆S}. Empty premises allowed. **Statement:** iterating F from S0 reaches the least R-closed superset in at most |V∖S0| strict growth rounds (plus fixed-point detection). **Argument:** inflationary monotone F; every strict growth adds an atom; every closed superset contains all iterates by induction. Bound not agenda operations/runtime. PE-22 reports 512 profiles, shared with MF-22-08; no replay here. Independently check proof and rule/seed admission; not arbitrary logic, negation, or external truth.

## MF-A-0003 — Minimal-support membership in consistent assumption environments

**Type:** Proposition. **Unit:** S08-B maintenance. **Parents:** MF-09-07, MF-09-08, MF-09-09, MF-30-02, MF-30-03. **Proposed REQUIRES:** MF-A-0002. **Disposition:** PENDING.

Finite A⊆V, fixed background seed P0⊆V, positive ground R, distinguished ⊥∈V. C(E) least closure from P0∪E for E⊆A. G={E:⊥∉C(E)}, L(n)=min⊆{E∈G:n∈C(E)}. **Statement:** for E∈G, n∈C(E) iff some l∈L(n) satisfies l⊆E. **Argument:** C monotone in E by induction, G downward closed. Finite descent from supporting E yields globally minimal supporting subset; reverse by monotonicity. PE-09 §6 and PE-30 §3; label uniqueness, pruning, nogood completeness and propagation separate obligations. Empty label not false; {∅} unconditional support only in consistent scope. No completeness beyond admitted rules. Replay oracle if required.

## MF-A-0004 — Congruence criterion for a quotient operation

**Type:** Proposition. **Unit:** S07 / S05. **Parents:** MF-15-05. **Proposed REQUIRES:** None among starter records; external elementary definitions/theorems subject to review. **Disposition:** PENDING.

Nonempty D, equivalence E on D, quotient q:D→D/E, total F:D^k→D (fixed finite arity k≥1). **Statement:** unique total Fbar:(D/E)^k→D/E commuting with q exists iff coordinatewise E-equivalent inputs give E-equivalent outputs. **Argument:** necessity by equal quotient inputs; sufficiency define via representatives, compatibility makes well-defined, surjectivity gives uniqueness. PE-15 §5. Partial functions require domain saturation; relational path lifting different obligation. No conflation of value/object/occurrence identity. Independently review and later verify actual mapping.

## MF-A-0005 — Finite probability feasibility as a convex hull

**Type:** Proposition. **Unit:** S08 / S09. **Parents:** MF-10-22, MF-31-08. **Proposed REQUIRES:** None among starter records; external elementary definitions/theorems subject to review. **Disposition:** PENDING.

Nonempty finite Ω, events E1,…,Em⊆Ω, indicator vector v(w) with v_i(w)=1 iff w∈Ei, real score vector c∈R^m. **Statement:** c is realizable as event probabilities iff c∈conv{v(w):w∈Ω}. **Argument:** world masses form convex coefficients; conversely use convex coefficients as masses (aggregate duplicates if needed). PE-31 §5; MF-10-22 threshold constraints extend setting, not equivalent whole group. Nonuniqueness and choice of Ω separate. Feasibility not calibration, truth or actual internal belief. Review if quantitative representation selected.

## MF-A-0006 — Pairwise feasibility need not imply joint probability feasibility

**Type:** Counterexample. **Unit:** S08 / S09. **Parents:** MF-31-08, MF-31-09. **Proposed REQUIRES:** None among starter records; external elementary definitions/theorems subject to review. **Disposition:** PENDING.

**Target:** unrestricted assertion that pairwise Fréchet-feasible marginals and pair intersections always admit a joint distribution on three events. **Witness:** P(A)=P(B)=P(C)=1/2, each pair intersection has probability zero. Every pair bound holds, but triple intersection must have probability zero and inclusion-exclusion gives union probability 3/2, contradiction. PE-31 §5 reports 15,625 denominator-four profiles and 88 pairwise-only feasible. Witness directly checkable, reported enumeration not general proof and not replayed. Keep target and scope distinct from other feasibility claims.

## MF-A-0007 — Finite global penalty bound

**Type:** Proposition. **Unit:** S10. **Parents:** MF-32-08. **Proposed REQUIRES:** None among starter records; external elementary definitions/theorems subject to review. **Disposition:** PENDING.

Finite nonempty X, nonempty admissible F⊆X, real f:X→R, violation function v:X→R with v=0 on F and v≥1 off F. **Statement:** M>max_X f−min_X f implies every global maximizer of f−Mv lies in F. **Argument:** for infeasible x and feasible y, f(x)−Mv(x)≤max f−M<min f≤f(y). Finite X guarantees maximum. PE-32 §5 reports 3,773 profiles, not replayed. Not local optimization guarantee, continuous result or permission to replace hard admission by score. No weight policy selected.

## MF-A-0008 — Preservation of grouped inference by a graph carrier

**Type:** Formalization problem. **Unit:** S02 / S03 / S05. **Parents:** MF-01-12, MF-03-09, MF-22-08. **Proposed REQUIRES:** None among starter records; external elementary definitions/theorems subject to review. **Disposition:** PENDING.

Define an encoding and decoding between a chosen typed inference structure with jointly sufficient premise groups and a neutral graph carrier; formulate preservation/reflection of incidence, identity, scope and licensed inference. Select semantic profile and exact carrier operations during S02/S03 before claiming a theorem. Flattened edges from a and b to h can falsely suggest either suffices when only a∧b→h licensed. Parent witnesses and PE reports provide leads, not proof. Independent check requires precise maps and assumptions. No implementation authorized.

## Seed relationship ledger

| From | Relation | To | Status/scope |
|---|---|---|---|
| MF-A-0003 | REQUIRES | MF-A-0002 | Proposed finite positive closure prerequisite |
| MF-A-0006 | RELATED_TO | MF-A-0005 | Local/global feasibility boundary, not refutation of convex-hull theorem |
| MF-06-09 | Candidate common core | MF-A-0002 | Source-specific ancillary obligations retained |
| MF-22-09 | Candidate common core | MF-A-0002 | Same positive closure statement; oracle evidence retained |
| MF-09-11 | RELATED_TO | MF-30-07 | Proposed common raw antichain convergence result; not merged here |
| MF-09-10 | RELATED_TO | MF-30-05 | Proposed common algebra with consistency qualification |
| MF-10-04 | RELATED_TO | MF-11-11 | Forward dominance and converse; not duplicate proof claims |
| MF-24-11 | RELATED_TO | MF-24-12 | Finite support and retraction, distinct assumptions |
| MF-15-07 | RELATED_TO | MF-32-06 | Lossy projections, not identical propositions |

Only first edge is proposed proof prerequisite between starters. Others are leads/provenance, not accepted equivalences. No exhaustive proof graph attempted.
## S01-LR1 — progressive candidate extraction (2026-12-09)

**Revision 2:** eight prior starter records retained; six additional records below, 14 total, all PENDING. No independent proof reviewer assigned or engineering admission. [S01-LR1 source and check ledger](../S01-LR1-foundations-of-meaning.md) contains exact evidence scope, LS2/4/5/8/9 and replayable 12-fixture JavaScript. Standard/reconstructed propositions, no mathematical novelty claim. All new records v1, work QUEUED for later formal qualification as selected. Original MF groups preserved. MF-A-0001 clarification: Tarski §§4/11/12 motivates fixed language/interpretation and truth/consequence separation; S01 F06 confirms one non-entailment example; no change to statement/status, no duplicate. Other dependencies remain provisional.

## MF-A-0009 — Resolved target factors through a representation exactly when fibers agree

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S01 / S02 / S07 / S09. **Parents:** MF-02-02, MF-15-03, MF-31-11. **Provenance:** S01-R01 pp73,78,87; S01-R03 §3.1–3.2; our scoped reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Nonempty finite X of resolved cases, total r:X→R, total m:X→M; consider r(X).

**Statement/problem:** Unique d:r(X)→M satisfying m=d∘r exists iff ∀x,y∈X, r(x)=r(y)⇒m(x)=m(y).

**Argument/evidence:** Necessity by function equality; define d on representatives, consistency gives well-definedness, surjectivity onto image gives uniqueness. F01,F02,F10 illustrate collisions. See S01-LR1 §6 for executed examples and replay code. Not independent proof qualification.

**Proposed relations:** RELATED_TO MF-A-0004; SPECIALIZES MF-15-03 by explicit semantic targets (proposed).

**Limits and next qualification/correspondence task:** Unresolved/ambiguous m needs partial or relational semantics; no universal meaning/category identification. Qualify proof; check context sufficiency and source/version mapping.

## MF-A-0010 — Truth-label existence and uniqueness on a named sentence domain

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S01 / S03-I. **Parents:** MF-05-02, MF-05-09, MF-26-07. **Provenance:** S01-R02 §§4,12 pp343–345,353–354; finite reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite nonempty S of sentences with total truth valuation v:S→{0,1} in one specified interpretation, naming map n:S→N; only n(S).

**Statement/problem:** Total t:n(S)→{0,1} with t(n(s))=v(s) for all s exists iff n's fibers have constant v; if it exists it is unique on n(S).

**Argument/evidence:** Apply factorization; unequal values with colliding names impossible. F07,F08 illustrate. No constraint outside named image. See S01-LR1 §6 for executed examples and replay code. Not independent proof qualification.

**Proposed relations:** REQUIRES MF-A-0009 (proposed); RELATED_TO MF-A-0001.

**Limits and next qualification/correspondence task:** External valuation and names, not object-language truth definability, sentence identity or empirical verification. Need name correspondence and independent semantic authority.

## MF-A-0011 — Free-variable locality of satisfaction

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S01 / S04. **Parents:** MF-03-04, MF-05-03, MF-13-07. **Provenance:** S01-R02 §11 pp352–353; standard FOL reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed nonempty model M with total term functions/predicates, finite first-order formula φ with variables, terms, equality, ¬,∧,∨,∀,∃; classical satisfaction. Assignments g,h agree on FV(φ).

**Statement/problem:** M,g⊨φ iff M,h⊨φ. In particular sentence truth assignment independent.

**Argument/evidence:** Structural induction sketch: terms depend only on term variables; atomic formulas follow; connectives preserve equivalence; for each d, g[x↦d],h[x↦d] agree on FV(body), so quantifiers coincide. F09 tests one atomic instance only. See S01-LR1 §6 for executed examples and replay code. Not independent proof qualification.

**Proposed relations:** RELATED_TO MF-A-0001.

**Limits and next qualification/correspondence task:** Capture-safe substitution and alpha-equivalence separate. Partial functions, modalities, quotation and unknown assignments not covered. Review proof and binding/context preservation.

## MF-A-0012 — Resolved truth status is preserved under consistent model-family refinement

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S01 / S08. **Parents:** MF-02-04, MF-19-04, MF-21-02. **Provenance:** S01-R02 §§4,11–12 with PE-21 evidence refinement; model-set reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed language and interpreted query p across common model universe K0. Nonempty K'⊆K⊆K0. SUPPORTED if all models satisfy p, REFUTED if none, UNKNOWN otherwise; empty family separate INCONSISTENT.

**Statement/problem:** If status_K(p) is SUPPORTED or REFUTED then status_K'(p) is the same. UNKNOWN may stay unknown or become either; empty refinement is not a successful factual classification.

**Argument/evidence:** Universal quantifier restriction, nonempty makes statuses exclusive. F06,F12 witness unknown/narrowing and empty guard. See S01-LR1 §6 for executed examples and replay code. Not independent proof qualification.

**Proposed relations:** REQUIRES MF-A-0001 (proposed); RELATED_TO MF-A-0009.

**Limits and next qualification/correspondence task:** No monotonicity for retraction, changed interpretation or source revision. Model-relative not actual evidence admission or selected paraconsistent logic. Need authorized refinement, query/model correspondence, coverage and stop separation.

## MF-A-0013 — Compositional evaluation preservation under primitive and operator correspondence

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S01 / S05 / S11. **Parents:** MF-13-10, MF-25-06, MF-32-02. **Provenance:** S01-R03 §§3–4 grounding/composition; S01-R02 §11 recursion; algebraic reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite well-founded term grammar with fixed arities (single sorted). Algebras A,B with total operators f_A,f_B and d:A→B. Constants/variables have paired valuations d(a)=b; d(f_A(a1,…,ak))=f_B(d(a1),…,d(ak)) for every operator and tuple.

**Statement/problem:** For every finite term t, d(eval_A(t))=eval_B(t).

**Argument/evidence:** Induct on term formation; primitives by paired valuations, compound by commuting operator and induction hypotheses. F11 tests two Boolean conjunction inputs only. See S01-LR1 §6 for executed examples and replay code. Not independent proof qualification.

**Proposed relations:** RELATED_TO MF-A-0004 and MF-A-0008.

**Limits and next qualification/correspondence task:** Does not establish correct primitive grounding, truth of assertions, quantifier semantics, partial operations or semantic completeness. Review proof and adapt typed/partial profile only when needed.

## MF-A-0014 — Evidence-grounding correspondence for source-linked interpreted claims

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S01 / S02 / S08 / S11. **Parents:** MF-02-11, MF-14-06, MF-31-02. **Provenance:** S01-R01 §§1,6–9; S01-R03 §2.3 and concluding formal/behavioral distinction; S01-LR1 §5. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Proposed occurrence/source snapshot, typed context and claim signature; witness w and separately declared correspondence relation/checker. No checker/profile selected.

**Statement/problem:** Specify when source-linked witness supports a particular interpreted claim in declared scope, and which transforms preserve correspondence. Distinguish pointer existence from valid witness and observed text from interpreted fact.

**Argument/evidence:** F03–F06 illustrate differences, not proof. Software call vs lexical occurrence and scientific equation vs solver evidence are candidate adverse cases. See S01-LR1 §6 for executed examples and replay code. Not independent proof qualification.

**Proposed relations:** RELATED_TO MF-A-0008, MF-A-0009, MF-A-0013.

**Limits and next qualification/correspondence task:** Do not conflate intrinsic cognitive grounding with engineering evidence correspondence. Later select restricted domains, formulate soundness and possibly completeness conditions, preserve history/version and independently check actual behavior.

## S02-LR1 — progressive candidate extraction (2026-12-09)

**Revision 3:** fourteen prior atomic records preserved; eight new records MF-A-0015..0022, 22 total, all PENDING. [S02-LR1](../S02-LR1-graph-representations-of-meaning.md) contains source scope, two encodings, 16 replayable fixtures and limits. Standard/scoped reconstructions, not claimed author theorems or independent mathematical qualification. MF-A-0008 remains PENDING; MF-A-0015/0019 address only finite role-incidence and positive-rule subproblems, not full semantic preservation. MF-A-0009 applies to lossy views; MF-A-0014 remains open for external source authority. All new records v1, reviewer unassigned, work QUEUED, engineering admission NONE. No source-specific group reclassification.

## MF-A-0015 — Lossless role-labelled incidence encoding of finite records

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02 / S07. **Parents:** MF-13-02, MF-14-04, MF-14-06. **Provenance:** S02-R01 pp246–251; S02-R02 §§2.1.3,3.3.2–3.3.3; S02-R03 §2; finite reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite typed term table T and finite record table R; IDs unique within sorts; every record has nonempty ordered target list in T, metadata and arity; roles determined by kind/slot (rule's last slot head). Disjoint tagged term/record vertices; one indexed incidence edge per slot; preserve full metadata. Equality ignores collection order but not target order.

**Statement/problem:** Define E as above and D on exact image by reading term/record vertices, ordering slots, checking cardinality, referential integrity and metadata, and recovering tables. D(E(X))=X (up to table order), so E is injective on the declared profile.

**Argument/evidence:** Each input term/record has a distinct typed vertex; every target recovered from unique numbered slot and tagged term identifier. Complete metadata and arity retain context, polarity, act, origin and occurrence. F01–F13 exercise scoped profile and malformed refusal. General proof and actual graph-library realization pending.

**Proposed relations:** SPECIALIZES MF-A-0009; RELATED_TO MF-A-0008 (representation part), MF-A-0004.

**Limits and next qualification/correspondence task:** No world truth, valid inference, arbitrary RDF equivalence or source completeness. Nested record references, binding graphs, partial values, arbitrary metadata outside toy grammar. Later verify actual canonical carrier/transforms; reject graphs outside supported image.

## MF-A-0016 — Direct-edge representation reversible on declared binary fragment

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02. **Parents:** MF-13-02, MF-14-06, MF-14-10. **Provenance:** S02-R02 §§2.1.3,3.3.3; S02-R03 Def2.3; restricted view. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Restrict MF-A-0015 input to binary relation records only; full occurrence IDs, endpoint order, metadata and isolated term table preserved in attributed multigraph; edge IDs distinct. No grouped rules or arity≠2.

**Statement/problem:** Map each record to one directed attributed edge; inverse reads ID/metadata and endpoints. D_B(B(X))=X on this fragment.

**Argument/evidence:** Read metadata and endpoints exactly; unique edge ID restores occurrence. A and B have equivalent round trips on fragment via D then B or BI then E. F01–F03,F09–F12; F04,F06,F08 refusal outside domain.

**Proposed relations:** RELATED_TO MF-A-0015, MF-A-0009.

**Limits and next qualification/correspondence task:** No claim impossibility of encoding arbitrary tuples with more attributes or nodes; defined B is intentionally restricted. No blanket equivalence between property graphs and logical models, no assertion by presence of edge. Later verify adapter preserves parallel IDs and typed values.

## MF-A-0017 — Independent qualifier projections do not preserve joint occurrence assignment

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S02 / S08. **Parents:** MF-14-06, MF-14-10, MF-32-11. **Provenance:** S02-R02 §3.3.3 pp21–22, Fig19; discrete witness. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Two binary records with identical predicate/endpoints; two distinct contexts c1,c2 and origins s1,s2. Projection forgets pairing and retains separate multisets of context and origin.

**Statement/problem:** D1={(c1,s1),(c2,s2)} and D2={(c1,s2),(c2,s1)} have identical marginals, but different answer to joint query (c1,s1). No deterministic recovery of that query from projection.

**Argument/evidence:** F03 builds both, confirms collision and different lossless encodings. Related source example uses start/end times; ours uses context/origin.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0015.

**Limits and next qualification/correspondence task:** Do not infer co-occurrence, independence or source authority from separate attribute collections. Retain grouping/occurrence or declare lossy view. Later verify join keys and context projection operations.

## MF-A-0018 — Whole-argument validity invariant under transported symbol renaming

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02 / S03-I / S07. **Parents:** MF-13-09, MF-13-10, MF-13-11. **Provenance:** S02-R01 pp246–249,251; standard propositional reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite propositional signature A, bijection σ:A→A', extended recursively to formulas fixing connectives, Γ finite premise set and φ conclusion; classical all-valuations semantics. No untransported background axioms.

**Statement/problem:** Γ⊨φ iff σΓ⊨σφ. A canonicalizer using independent per-formula renaming need not preserve validity (p⊨p versus p⊭q).

**Argument/evidence:** Transport valuation v' via v'(σ(a))=v(a); induction on formula gives truth preservation; valuation bijection gives both directions. F16 checks four one-atom premise/conclusion cases only. Legacy MF-13-11 witness retained.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0009; SPECIALIZES MF-13-10.

**Limits and next qualification/correspondence task:** Finite propositional fragment, not fixed-world factual equality, arbitrary first-order binding, proof equivariance or graph isomorphism. Later qualify proof and define lossless whole-argument canonical key with shared roles.

## MF-A-0019 — Grouped positive rule decoding preserves closure when inventory fixed

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02 / S03 / S08-B maintenance. **Parents:** MF-22-08, MF-06-09, MF-09-11. **Provenance:** S02-R01 pp248–249; S02-R02 §3.3.2; rule specialization. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite positive ground rules with stable IDs, premise set P and head h over finite proposition set V, one context/profile, admitted rule inventory fixed, seed S0. Encode each rule with ordered list of premises and final head slot; repeated premises ignored for set firing; no sign/default semantics.

**Statement/problem:** For each S⊆V, F_R(S)=F_{D(E(R))}(S); hence all iterations and least closure coincide. Flattened premise→head edges alone cannot recover closure for all inventories: {p,q}→h vs {p}→h,{q}→h.

**Argument/evidence:** Round trip gives same grouped premises and heads; firing iff P⊆S; induction on closure rounds. F06–F08 test 4 seed subsets for two toy inventories and empty premise. MF-A-0008 remains open beyond this fragment.

**Proposed relations:** REQUIRES MF-A-0015, MF-A-0002 (proposed); SPECIALIZES MF-A-0008.

**Limits and next qualification/correspondence task:** Rule records are candidate syntax; rule validity/admission and seed correctness separate. Not complete reason maintenance, nonmonotone revision or signed inference. Later compare actual rule decoding/firing to independent oracle and check per-rule identity.

## MF-A-0020 — Restriction of graph pattern matches by explicit injectivity policy

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02 / S03. **Parents:** MF-13-16, MF-15-05, MF-14-04. **Provenance:** S02-R03 §3.1 Def3.5 and Ex3.6; sorted match-set formulation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed finite typed pattern/data and base matches H satisfying constants, vertex membership, edge incidence and declared attribute tests. For a requested set I of variable sorts, H_I restricts matches to injective on distinct variables within each sort.

**Statement/problem:** For I⊆J, H_J⊆H_I⊆H. Node and edge injectivity are not generally equivalent.

**Argument/evidence:** Conjunctive restriction. Ex3.6 ordered 2-edge choices among 3 gives H=9, node-distinct=4, edge-distinct=6, all-variable distinct=2 for this pattern. F14 checks counts and edge-distinct/node-coincident witness; opposite-direction witness (not executed) two distinct edge variables over same pattern endpoints x,y match one data edge with distinct nodes x,y.

**Proposed relations:** RELATED_TO MF-A-0015, MF-A-0016.

**Limits and next qualification/correspondence task:** Explicit variable sorts, equality and distinctness. No universal default, complexity or current language conformance. Later independently qualify both witnesses; declare adapter matching and output policies.

## MF-A-0021 — Bag projection counts full matches, not independent evidence

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02 / S08. **Parents:** MF-14-10, MF-02-05. **Provenance:** S02-R02 §2.2.2; S02-R03 output and set/bag discussion, tables I–II; finite counting formulation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite set H of full query matches; deterministic projection π:H→Y. Bag output multiplicity b(y)=|{h∈H:π(h)=y}|; set output support supp(b).

**Statement/problem:** Sum over y∈π(H) b(y)=|H|. Projection to distinct results preserves existence but cannot generally recover counts or witness identity.

**Argument/evidence:** Fibers partition H. F02 and F14 illustrate multiple occurrences/matches; direct mathematical argument, no full query interpreter tested. One vs two identical endpoint occurrences yields same set row but different multiplicity.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0016, MF-A-0020.

**Limits and next qualification/correspondence task:** No claim all query languages use this multiplicity convention; joins/bag input, optional and path counting need declared semantics. Multiplicity alone is not independence. Preserve witnesses/origin if needed; later qualify and check projection behavior.

## MF-A-0022 — Existential quotient adjacency can introduce a nonliftable path

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S02 / S05 / S07. **Parents:** MF-15-07, MF-32-06. **Provenance:** S02-R01 pp259–260 (distinguished structure); S02-R03 §4.1 (navigational semantics); legacy witness atomization. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Four distinct nodes a,b,c,d with edges a→b and c→d only. Equivalence merges b,c; other classes singleton; quotient edge iff some representative edge exists.

**Statement/problem:** Quotient has [a]→[b,c]→[d]; no a→d walk in original. Therefore quotient path does not imply concrete path lifting.

**Argument/evidence:** F15 evaluates length-two witness; original a has only successor b, with no outgoing edge. Same fixture checks repeated loop walks of lengths 1..4; illustrates finite endpoint vs path output, not proof of all RPQ properties.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0004, MF-A-0015.

**Limits and next qualification/correspondence task:** Not ban on quotient graphs; verified true identity differs from arbitrary merging. No claim unrestricted query equivalence or all walks enumerated. Later formalize sufficient path-lifting conditions only for selected abstraction.

## S08-LR1/B1 — progressive candidate extraction (2026-12-09)

**Revision 4:** 22 previous atomic records preserved, eight additions MF-A-0023..0030, 30 total, all PENDING. [S08-LR1/B1](../S08-LR1-epistemic-representation.md) contains source scope, LS2/4/5/8/9, qualitative research contract, 16 status cases and 8 shared lineage deletion cases. Standard/scoped reconstructions, not claimed author theorems or independent mathematical qualification. All additions v1, reviewer unassigned, work QUEUED, engineering admission NONE. MF-25-01/04 retain factive knowledge/attitude and history distinction; MF-A-0012 remains model-relative (empty model family distinct from BOTH evidence), MF-A-0014 remains open external evidence correspondence; MF-A-0005/6 remain pending quantitative candidates, no numerical policy selected. No duplicate formal record for the existing factivity partition. MF-A-0002/0019 closure candidates remain pending; B2/B3 not activated.

## MF-A-0023 — Scoped two-sign evidence projection and information order

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08 / S03. **Parents:** MF-07-11, MF-23-02, MF-25-01. **Provenance:** S08-R01 preprint pp3–5,34–36; S08-R02 pp233–234; our ledger specialization. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** For fixed exact scope k and query p, eligible checked evidence sets E+, E−. Let s(E)=(1[E+≠∅],1[E−≠∅]). Fix eligibility and scope while extending E. Attitude and truth are separate fields.

**Statement/problem:** There are four evidence states. E⊆E' componentwise implies s(E)≤s(E') coordinatewise. Union of two same-scope eligible inventories maps to coordinatewise max. Neither and both distinct; no implication from s=(0,0) to negative support.

**Argument/evidence:** Existence indicators monotone and commute with union; F01–F04 illustrate all four. This is projection of evidence sets, not Belnap object-language truth functions or complete inference.

**Proposed relations:** RELATED_TO MF-A-0012, MF-A-0014; SPECIALIZES MF-07-11, MF-23-02 at ledger level.

**Limits and next qualification/correspondence task:** No monotonicity under revoked eligibility, changed scope or nonmonotone policy. No object-level explosion rule. No claim a support bit means truth or belief. Later prove ledger operations and nonleakage with selected rule semantics.

## MF-A-0024 — Scope-local evidence selection and nonidentification by unscoped aggregation

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08 / S07. **Parents:** MF-25-02, MF-25-04, MF-14-10, MF-23-01. **Provenance:** S08-R01 pp3–5,34–36; S08-R02 pp237–239; scoped reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Immutable identified evidence history H; key k=(holder,context,version,profile,claim); eligibility predicate fixed for query/snapshot. Selection H_k={e∈H:key(e)=k and eligible(e)}. No cross-key transfer rule.

**Statement/problem:** Adding records whose keys differ from k leaves H_k and both support bits unchanged. Forgetting holder/context can introduce apparent conflict: positive at A, negative at B aggregates to both even though no same-holder conflict. Currentness changes may alter H_k while H retained.

**Argument/evidence:** Filter identity; F13–F16 verify each key dimension and F08 stale history. F10 same evidence state with different recorded attitude demonstrates that evidence status does not identify commitment. No independent proof or history-system test.

**Proposed relations:** REQUIRES MF-A-0023 (proposed); RELATED_TO MF-A-0009, MF-A-0015, MF-A-0017.

**Limits and next qualification/correspondence task:** Key equality is a research stipulation, not real identity proof; explicit authorized cross-context mappings need separate semantics. Attitude events not inferred from absence. Revocation and version correspondence must be verified; no universal ontology of persons or machine belief.

## MF-A-0025 — Bounded checked results are not complete consequence sets

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08 / S03. **Parents:** MF-07-10, MF-07-17, MF-06-09. **Provenance:** S08-R02 p233 and p239; our operational formulation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed admitted base B, rule inventory R, declared derivability relation Der_R(B). Sound checker accepts only valid derivations under this fixed scope; A_b is set of conclusions with checked receipts obtained by budget b.

**Statement/problem:** A_b⊆Der_R(B). If a run retains previously checked receipts and extends the same search, A_b⊆A_b' for later budget b'≥b. Absence of p from A_b does not imply p∉Der_R(B) or negative support. Completeness requires separate proof/certificate for query class and scope.

**Argument/evidence:** Soundness of each accepted witness gives inclusion; persistence gives second inclusion. Counterexample B={p}, R={p→q}, a run stops before firing rule: q derivable but not returned. F05/F06 test failure and cutoff gating only, not a proof engine.

**Proposed relations:** RELATED_TO MF-A-0002, MF-A-0019, MF-A-0023.

**Limits and next qualification/correspondence task:** Independent runs need not be nested; budget alone not monotonic. Soundness relative to admitted profile, not external facts. A weaker specified logic is different from arbitrary truncated stronger prover. Later qualify checker and finite stop/coverage; do not infer negation from timeout.

## MF-A-0026 — Finite classical CWA consistency criterion by intersection model

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08 / S03-I. **Parents:** MF-07-10, MF-23-05, MF-06-09. **Provenance:** S08-R03 §§3,5, printed pp7,14–16; finite semantic reconstruction of source observation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite propositional atom set V; consistent classical theory T over V; nonempty family K={v⊆V:v⊨T}; L=∩K. Assume proof/entailment alignment for Reiter's proof formulation. CWA completion T*=T∪{¬a:a∈V∖L}.

**Statement/problem:** Mod(T*) equals {L} if L∈K, else ∅. Thus consistency of T* iff L is a model of T.

**Argument/evidence:** Every original model contains L; added negatives exclude all atoms outside L. Only L can satisfy completion. F11 shows p∨q, K={ {p},{q},{p,q} }, L=∅, inconsistent completion; F12 consistent Horn example. Source theorem general first-order scope not proved here.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0012, MF-A-0025.

**Limits and next qualification/correspondence task:** Classical finite atom fragment, no equality/domain-closure/general query theorem. Completion consistent does not establish factual completeness or justify CWA for repository. Need separate source coverage/authority. General theorem proof pending.

## MF-A-0027 — Consistent finite ground Horn theory admits a least-model CWA completion

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08 / S03. **Parents:** MF-06-09, MF-22-09, MF-23-05. **Provenance:** S08-R03 Theorem5.1–5.3, p15; finite restriction and reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite V; theory T comprises definite rules P→h (including facts) and negative constraints P→⊥. Classical valuations as subsets of V; T consistent. Define L by definite-rule least closure from ∅.

**Statement/problem:** L models T and is its least model. CWA completion from MF-A-0026 consistent. Dropping purely negative constraints preserves least model and completed valuation for a consistent T, not constraint-checking authority.

**Argument/evidence:** All T models contain L by closure leastness. If a negative constraint fired on L, it would fire in every T model, contradict consistency. L satisfies all definite rules by closure; hence intersection of models equals L. F12 checks one Horn implication, not exhaustive validation. Source says proofs omitted; this is our finite proof sketch.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0026 (proposed); RELATED_TO MF-A-0019.

**Limits and next qualification/correspondence task:** Only finite ground Horn and consistent T; constraints must still be checked before using result, cannot discard conflicting constraints or unverified external facts. No automatic global CWA or full Reiter query-equivalence theorem. Later qualify proof and supported fragment.

## MF-A-0028 — Local absence-to-negation requires exact positive coverage in a fixed scope

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08 / S04 / S11. **Parents:** MF-19-05, MF-19-07, MF-23-12, MF-02-11. **Provenance:** S08-R03 §§1,3 pp1,5–7; our extensional certificate formulation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite declared query universe U, actual positive extension P⊆U under fixed intended snapshot/profile, retrieved set A⊆U. Certificate asserts soundness A⊆P and completeness P⊆A; independent authorization and current scope required for engineering use.

**Statement/problem:** If A=P then U∖A=U∖P. If only A⊆P, then U∖P⊆U∖A and inclusion can be strict. Missing a∈P∖A is a false negative if treated as false.

**Argument/evidence:** Set complement reverses inclusion; one missing true element witnesses failure. F11–F12 exercise certificate guard (incomplete/outside/stale/positive queries refused) using stipulated coverage, not real verification of certificate truth.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0014, MF-A-0025, MF-A-0026.

**Limits and next qualification/correspondence task:** Separate enumeration/algorithm completion from actual domain completeness. No global domain-closure claim, no negation from absent graph edge or timeout. Later define and independently check certificate and validity of exact scope. Closure-derived negative receipt must retain derivation/authority type, not masquerade as explicit observation.

## MF-A-0029 — Indefinite disjunctive information not recoverable from individual resolved statuses

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S08 / S03-I. **Parents:** MF-24-08, MF-23-02, MF-13-02. **Provenance:** S08-R03 §2 Example2.1 (numbering scan appears unclear) and §4 Example4.1; finite propositional reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** V={p,q}; K1 models p∨q, K2 all valuations; nonempty model families. For each atom use MF-A-0012 unanimous positive/negative/unknown classification.

**Statement/problem:** Both atom status vectors are (UNKNOWN,UNKNOWN) for K1 and K2, but p∨q is supported in K1 and unknown in K2. Thus atom-status projection alone cannot recover compound consequence.

**Argument/evidence:** F11 enumerates K1 nonzero valuations, p∨q true in all, neither atom unanimous. K2 includes valuation 0, so disjunction not unanimous. K2 comparison is analytic, not separately executed. Reiter indefinite answers motivate grouped alternatives, not each disjunct accepted.

**Proposed relations:** RELATED_TO MF-A-0012, MF-A-0009, MF-A-0019.

**Limits and next qualification/correspondence task:** Open-world disjunctive constraint distinct from OR of alternative proofs; maintain compound/alternative record and exact query profile. No complete classical or modal inference engine selected. Later qualify operation preservation.

## MF-A-0030 — Fixed Boolean lineage survival and minimal deletion cuts

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08 / S08-B maintenance. **Parents:** MF-09-10, MF-09-14, MF-24-12. **Provenance:** Retained S08 packet lineage obligation and PE-09/24; S08-R01 pp34–36 motivates history distinction; own finite specialization, not source theorem. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Three distinct root tokens r,a,b, fixed exhaustive support family {{r,a},{r,b}}, no other positive support, no negative support; retained roots R⊆{r,a,b}. No rule/context/authority change other than root withdrawal.

**Statement/problem:** Positive support survives iff r∈R and (a∈R or b∈R). Inclusion-minimal deletion cuts are {r} and {a,b}. For all eight deletion subsets, no surviving support means NEITHER, not NEG_ONLY, under open-world ledger.

**Argument/evidence:** Equivalence to retaining at least one complete support; deleting r hits both, otherwise must delete both a,b. Eight executed cases compare formula with complete support-list oracle, three survive/five do not. Roots are not probabilistically independent by virtue of distinct IDs.

**Proposed relations:** REQUIRES MF-A-0023 (proposed); RELATED_TO MF-A-0003, MF-A-0019.

**Limits and next qualification/correspondence task:** This is a stipulated complete small lineage, not truth-maintenance implementation, general minimal-support enumeration, causal or statistical independence or repair optimum. B2 reuses these eight results, not adds new scope. Later qualify proof and complete lineage/eligibility conditions.
