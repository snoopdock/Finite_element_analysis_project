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
