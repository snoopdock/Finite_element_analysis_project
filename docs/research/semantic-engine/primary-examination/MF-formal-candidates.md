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

## S03-I/I1-LR1 — progressive candidate extraction (2026-12-09)

**Revision 5:** 30 previous atomic records retained verbatim; eight additions MF-A-0031..0038, 38 total, all PENDING. [I1-LR1](../S03-I-I1-LR1-implication-and-consequence.md) records exact source scope, LS2/4/5/8/9, provisional relation matrix, twenty bounded fixtures and replay code. These are standard/scoped reconstructions or formalization problems, not claims of author theorem attribution or novelty. All new records v1, reviewer unassigned, work QUEUED, engineering admission NONE. MF-A-0001 remains core model-set consequence candidate; MF-A-0018 whole-argument renaming, MF-A-0019 grouped positive closure, MF-A-0023/25/28 epistemic and completeness obligations remain pending. New entries atomize targeted legacy groups rather than requalify them; no proof of actual repository behavior. I2 and I3 pending.

## MF-A-0031 — Material conditional truth is insufficient for all-model entailment

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S03-I / S03. **Parents:** MF-01-01, MF-01-04, MF-16-02. **Provenance:** I1-R01 §§1–4, pp59–64; our finite propositional reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed finite classical language with independent p,q; V full set of valuations, v actual valuation. Material implication evaluated at v, semantic implication over V.

**Statement/problem:** For v(p)=v(q)=0, v⊨p→q yet p⊭_V q (w(p)=1,w(q)=0). Moreover (p→q)∨(p→¬q) is tautological but neither p⊨_V q nor p⊨_V ¬q. Same fixed-model material value does not determine entailment.

**Argument/evidence:** Truth table and admissible countervaluations (for ¬q choose p=q=1). F01/F06 test single-valuation agreement and explicit model count; disjunction identity analytic, not separate executed fixture. This atomizes earlier grouped result, not novel independent discovery.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0012, MF-A-0009.

**Limits and next qualification/correspondence task:** No conclusion about Goldbach or author's broader consequence notion; fixed background/class may settle propositions. Preserve relation kind and model family; do not turn material truth into rule or inference receipt.

## MF-A-0032 — Undischarged premise sufficiency for transfer of a checked deduction

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03-I / S03 / S08. **Parents:** MF-01-05, MF-04-04, MF-16-09. **Provenance:** I1-R01 §4 p64 and §5 p65; I1-R03 definitions; our scoped proof-transfer proposition. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Same classical model class K, aligned language/binding; a checked sound derivation with actual undischarged hypotheses Π and conclusion c establishes Π⊨_K c. Advertised base Γ; checkable certificate for Γ⊨_K each member of Π.

**Statement/problem:** If Γ⊨_K Π then Γ⊨_K c. Π⊆Γ is sufficient but not necessary. A receipt with actual premise set Π cannot be accepted for Γ solely from its conclusion or proof-validity flag.

**Argument/evidence:** Any M∈K satisfying Γ satisfies Π and hence c. Counterexample {p,p→q}⊨q, p⊭q. F03/F09/F12 examine exact header guard and semantic support; actual discharge verification not exercised.

**Proposed relations:** REQUIRES MF-A-0001 (proposed); RELATED_TO MF-A-0019, MF-A-0025.

**Limits and next qualification/correspondence task:** Premise entailment is a sufficient transfer test, not necessary for conclusion independently following from Γ. Discharged local assumptions not counted as remaining premises. Exact-header check is deliberately stricter and not a proof verifier. Later qualify calculus, scope and explicit premise transport.

## MF-A-0033 — Scoped cut and common-model restriction

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03-I / S03 / S07. **Parents:** MF-01-11, MF-16-04. **Provenance:** I1-R01 §§5,7; I1-R03 definitions; legacy cross-scope reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** K,L subsets of one common universe of aligned classical interpretations; same meanings and binding. Γ1∪{a}⊨_K b and Γ2∪{b}⊨_L c.

**Statement/problem:** Γ1∪Γ2∪{a}⊨_(K∩L) c. For K=L recover ordinary context-union cut. Cannot generally replace intersection with union; empty intersection yields vacuity not factual evidence.

**Argument/evidence:** Model in intersection satisfying combined premises satisfies b by first, c by second. F20 K={110,111}, L={100,111} on p,q,r (s=false), p⊨_K q, q⊨_L r; overlap 111, union includes 100 countermodel to p⊨r. F10 mixed relation not licensed by cut.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0012, MF-A-0024.

**Limits and next qualification/correspondence task:** No automatic cross-profile transport without correspondence of signature/interpretation; do not conflate context conjunction with union of model classes. No mixed evidence/causal/provenance composition theorem. Nonvacuous admission separate.

## MF-A-0034 — Consequence preservation equals truth preservation at every admissible model

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03-I / S03 / S04. **Parents:** MF-04-01, MF-04-02, MF-04-03, MF-04-04. **Provenance:** I1-R03 complete abstract, p1; I1-R01 §§1–4; finite reconstruction plus model-class statement. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed nonempty model class K; family D of allowed deductions (Π_d,c_d). TP_M(D) means every deduction with true premises in M has true conclusion there; CP_K means all Π_d⊨_K c_d. Contextual preservation quantifies all Γ in same language.

**Statement/problem:** CP_K(D) iff ∀M∈K TP_M(D), iff ∀Γ,d (Γ⊨_K Π_d⇒Γ⊨_K c_d). Therefore CP implies TP at a member of K, but TP at one M need not imply CP_K.

**Argument/evidence:** Swap universal quantification over d and M; contextual equivalence by cut and Γ=Π_d. F18 (p→p)/q true-preserving at q=true but not CP, eight countervaluations in four-variable V. F18 also executes finite successor counterstructure for reconstructed induction example.

**Proposed relations:** REQUIRES MF-A-0001, MF-A-0032 (proposed); RELATED_TO MF-A-0033.

**Limits and next qualification/correspondence task:** No contradiction with ordinary all-model soundness. A finite sample of deductions does not prove preservation of infinite rule schema. Domain-specific rules may be legitimate given explicit theory; no claim PA induction unsound. Later qualify rule schema, theory dependence and instantiation side conditions.

## MF-A-0035 — Counterargument relation as witness-restricted form equivalence

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03-I / S06 / S07. **Parents:** MF-18-01, MF-18-03, MF-18-11. **Provenance:** I1-R02 pp1–4; our relational atomization. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** A set of interpreted arguments A, form equivalence F preserving validity under declared profile, W⊆A the actual true-premises/false-conclusion witnesses. C={(u,v):u∈W and u F v}.

**Statement/problem:** C is transitive, C∘C=C, self loops and domain exactly W, range F-saturation of W; for C(u,v), reverse C(v,u) iff v∈W. Every target of C is invalid under the declared form-preserving profile.

**Argument/evidence:** Transitivity from F; C(u,u) for u∈W gives factorization of every edge; range and reversal immediate. F20 evaluates source Argument3/4 propositional abstraction and mismatched form refusal; not exhaustive relation algebra. Earlier PE-18 finite profiles retained, not repeated.

**Proposed relations:** RELATED_TO MF-A-0018, MF-A-0009, MF-A-0034.

**Limits and next qualification/correspondence task:** F must actually preserve validity; arbitrary graph similarity insufficient. A witness candidate is not checked truth or correspondence. Do not equate counterargument with counterexample to a sentence or mere denial. Proof of laws and correspondence qualification pending.

## MF-A-0036 — Countermodel and quantified-object witness have different verification obligations

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03-I / S04 / S06. **Parents:** MF-18-06, MF-18-08, MF-18-11, MF-19-05. **Provenance:** I1-R02 pp3–5; finite scoped classical formulation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Declared nonempty model class K, argument Γ⊨_K ∀x(S(x)→P(x)); classical satisfaction. Counterexample element a in admissible M; S(a) true and P(a) false.

**Statement/problem:** If M⊨Γ as well, (M,a) refutes advertised entailment. Without premise satisfaction, a only refutes universal sentence in M, not argument. Checking a proper subset of subject extension with no counterexample cannot in general establish universal truth.

**Argument/evidence:** Quantifier semantics and model-set inclusion. F07/F19 check premise obligation and two-element incomplete coverage example; source's universal/existential claims qualified to nonexhaustive examples. Complete finite domain enumeration can establish universal truth or existential falsity.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0011, MF-A-0028, MF-A-0035.

**Limits and next qualification/correspondence task:** Require valid model/domain/bindings and checked premise receipts; source distinguishes literal counterexample definition for universal affirmatives and virtual rephrasing for negatives. No arbitrary quantified solver or general finite-model property claimed.

## MF-A-0037 — Greatest sufficient background extension and nonvacuity

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03-I / S06. **Parents:** MF-01-08, MF-16-06, MF-16-07. **Provenance:** I1-R01 §§4–6; our set-based contextual recovery formulation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed finite K and premise family Γ, query b. A=Mod_K(Γ), B=Mod_K(b), candidate background represented by extension C⊆K; not all subsets need be expressible in selected grammar.

**Statement/problem:** Γ with C entails b iff C⊆K∖(A∖B). Greatest sufficient unrestricted extension C*=K∖(A∖B), represented by (∧Γ)→b in finite propositional logic. Nonvacuity additionally requires A∩C≠∅; exists some nonvacuous sufficient C iff A∩B≠∅.

**Argument/evidence:** A∩C⊆B iff C excludes A∖B. C* contains A∩B, so nonvacuity equivalence. F12 checks trivial b supplement and inconsistent background; greatest extension proof analytic, not separately enumerated. Existing MF-16-06/07 extended only by active atomization.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0032, MF-A-0028.

**Limits and next qualification/correspondence task:** This does not identify intended omitted context, causal explanation or true background. If grammar restricts extensions, greatest expressible solution may not exist; keep candidate, origin, authority, nontriviality and scope separate. Broader discovery reserved S06; no optimization now.

## MF-A-0038 — Conditional validity and factual admission are independent obligations

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S03-I / S08 / S11. **Parents:** MF-01-06, MF-01-07, MF-04-05, MF-23-02. **Provenance:** I1-R01 §§5–6,8; I1-R03 final paragraph; S08-LR1/B1. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed scoped claim relation with premise set Γ and background C; semantic validity, nonempty admissible model family satisfying Γ∪C, checked premise evidence, independent authority and receipt status tracked separately. Model truth not identical to evidence.

**Statement/problem:** Specify a conservative admission predicate that requires appropriate relation validity, nonvacuity, verified current premise/background eligibility and authority for intended use; preserve conditional status when factual premises unestablished. Never infer actual truth from proof header or evidence bits alone.

**Argument/evidence:** F05/F11/F16 evaluate stipulated gate, F08/F09 distinguish absent/cutoff and wrong claim. If actual intended M∈K satisfies Γ∪C and consequence holds, c true in M by definition; actual grounding of those premises remains unresolved MF-A-0014.

**Proposed relations:** RELATED_TO MF-A-0012, MF-A-0014, MF-A-0023, MF-A-0025, MF-A-0032.

**Limits and next qualification/correspondence task:** Not a universal necessary condition for all factual truth, nor a proof that eligibility guarantees truth. Gate is proposed research policy, not production admission authority. Reconcile B1 conflict quarantine; require actual proof/coverage/grounding in I2/I3 before engineering application.

## S03/I2-LR1 — progressive candidate extraction (2026-12-09)

**Revision 6:** 38 prior atomic records preserved, eight additions MF-A-0039..0046, 46 total, all PENDING. [S03/I2 report](../S03-I2-LR1-finite-positive-inference.md) supplies source scope, LS2/4/5/8/9, one scoped finite positive ground profile, 64 graph cases plus 12 controls and reproducible reference code. These are standard/scoped reconstructions, not claims of mathematical novelty or independently qualified proofs. All new entries v1, reviewer unassigned, work QUEUED, engineering admission NONE. MF-A-0002 is selected as a central proof obligation and given a complete elementary argument sketch in the report; no duplicate closure record or promotion. MF-A-0008/0019 remain broader carrier correspondence obligations. MF-A-0023..0030 and MF-A-0032/0034/0038 retain signed evidence, receipt and authority boundaries. MF-A-0045 is a regime-specific application of earlier model-family results; consider consolidation in formal qualification. MF-A-0046 is a limited analytic extension, not adoption of recursive SHACL or additional test suite. I3 remains pending.

## MF-A-0039 — Finite function-free typed grounding bound

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S04. **Parents:** MF-06-09, MF-22-09, MF-19-08. **Provenance:** S03-R01 Appendix A finite closure (different, RDF-specific scope); our finite rule fragment. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite nonempty typed constant domains D_t, fixed finite predicate signatures of arity k_i with argument sorts t_ij, no term-generating functions, no existential heads; finite rules with typed variables, every head variable occurs in body, all constants admitted. Treat symbolic ground atoms as distinct tokens, not an assumption of real referent identity.

**Statement/problem:** Number N of well-typed ground atoms is at most sum_i product_j |D_tij| (nullary empty product 1); a rule with variables of sorts t_1..t_m has at most product_j |D_tj| ground instances. Ground closure stays in finite universe. For fixed signatures and bounded variable count this is a finite polynomial bound in domain sizes, not a practical resource guarantee.

**Argument/evidence:** Count Cartesian products, rule substitutions and finite unions. Reachability experiment uses 18 atom tokens (two binary predicates on three constants), nine base and 27 transitivity instances; no generic grounding compiler or arbitrary typing checker executed. F08 checks explicit ground inventory boundary. See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** RELATED_TO MF-A-0002, MF-A-0015, MF-A-0019.

**Limits and next qualification/correspondence task:** No RDF/RDFS completeness, no closed-world claim for actual entities or arbitrary FOL Herbrand adequacy; semantic profile here explicit ground propositional. Side conditions, equality and typed substitution require later verification. Finite may still be expensive; bound is not measured performance.

## MF-A-0040 — Ground Horn closure equals positive atomic consequence in its exact propositional profile

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S08-B. **Parents:** MF-06-09, MF-22-09, MF-30-07. **Provenance:** S03-R01 §§3,9 and App A; S03-R02 §§3–4; standard finite Horn reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite ground atoms V, admitted seed S0 and finite positive definite ground rules P→h, all within V; each rule interpreted as classical implication of conjunction of P; model family all subsets of V satisfying facts and rules. No negation, constraints, equality theory or extra axioms.

**Statement/problem:** Let L=lfp of inflationary F from S0. For a∈V, T=S0∪R entails a iff a∈L. L is the least model, so lack of membership establishes nonentailment in this exact profile, not entailment of negation.

**Argument/evidence:** Every model contains S0 and is closed under R, hence contains L by induction. L satisfies all facts/rules and is itself a model. MF-A-0002 already gives termination and least closure; no duplicate record for iteration theorem. All 64 reach profiles compare with paths and validate receipts, not an exhaustive independent classical-model enumeration. See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0001 (proposed); RELATED_TO MF-A-0027.

**Limits and next qualification/correspondence task:** Atomic queries only, no additional model-class constraints or actual-world truth; absence of proof in cutoff not nonentailment. Soundness of admitted domain rules to source world remains MF-A-0014/0034. Proof sketch pending independent qualification.

## MF-A-0041 — Grounded finite proof sequences characterize positive least closure

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S08-B maintenance. **Parents:** MF-04-04, MF-09-04, MF-22-09, MF-30-07. **Provenance:** S03-R02 §4 self-recursion and §5 level assignments; our fixed positive ground specialization. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Same profile as MF-A-0040. A sequence of distinct newly derived atoms with each step tied to admitted rule whose full premises are in seeds or earlier steps. Seed membership or empty-premise rule is base. Define rank 0 for seeds, rank 1+max predecessor rank for a chosen nonseed rule (empty max 0).

**Statement/problem:** a∈L iff a is a seed or has a finite checked grounded proof sequence. Equivalent existence of finite selected support DAG with strict increasing rank on chosen body-to-head dependencies and leaves licensed by seeds/empty rules. Supported cyclic sets alone are insufficient.

**Argument/evidence:** Soundness by induction on proof steps. Completeness choose first synchronous derivation round for each nonseed a, premises earlier; sort selected closure atoms by round, select witnessing rules. Positive self p→p without seed and mutual cycle p→q,q→p cannot derive either. F02/F03/F06/F09 and all 64 receipt replays. Rank not required for every possible alternative edge, only selected proof. See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0019, MF-A-0032 (proposed); RELATED_TO MF-A-0040.

**Limits and next qualification/correspondence task:** No general stable-model/well-founded SHACL equivalence, no signed default calculus, no unique proof. Domain validity separate, actual DAG graph representation and receipt identity need later correspondence. Empty-body step rank convention fixed.

## MF-A-0042 — Derivability plus closure is an exact finite saturation certificate

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S05. **Parents:** MF-19-07, MF-19-08, MF-22-09, MF-30-07. **Provenance:** S03-R01 App A exhaustion; S03-R02 §3; our finite certificate. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed finite V,S0,R as above. Candidate X⊆V containing S0. Independently validate a grounded sequence deriving exactly X from S0; additionally check every rule with P⊆X has h∈X.

**Statement/problem:** Both checks hold iff X=L (for existence of a suitable certificate). For an individual provided certificate, sound valid trace plus closed X suffices. Sound partial trace alone implies X⊆L, closure alone implies L⊆X, neither alone ensures equality.

**Argument/evidence:** Combine both inclusions by MF-A-0002/0041. F07 checked partial cap not closed; F12 closed unsupported superset cannot pass trace; all 64 cases replay sequence and check every rule. Rechecking false COMPLETE flag independently refused. Certificate checker not producer; written by same analyst, not third-party independent verification. See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0041; RELATED_TO MF-A-0025, MF-A-0038.

**Limits and next qualification/correspondence task:** No claim engine search exhaustive for ungrounded schema without complete grounding inventory. Execution stop distinct from verified saturation; if cap yields fully checked closed set, mathematical completeness may be established, but operational policy may retain HOLD. Our pilot only labels COMPLETE on completed scan. No automatic negative observation.

## MF-A-0043 — Productive rule scheduling invariance and finite progress bound

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S08-B. **Parents:** MF-06-09, MF-30-07, MF-30-08. **Provenance:** S03-R01 App A exhaustion; S03-R02 §3 monotone operators; our asynchronous finite Horn result. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed finite V,S0,R. Each productive step adds a previously absent h with P⊆current S; no deletion, context/eligibility or rule change. Schedule stops only when all rules closed, or records cutoff. Full-scan scheduler examines every rule once per pass in fixed order.

**Statement/problem:** At most |V∖S0| productive additions. Any completed closed productive schedule returns L, regardless of rule order. A full-scan scheduler with change detection needs at most |V∖S0|+1 scans, including final no-change scan. Alternate schedules may retain different valid proof traces.

**Argument/evidence:** Every productive addition is in L by induction; closure implies superset L. Each changing full scan adds at least one atom. All 64 profiles forward/reverse order compare and verify, F11 different witness IDs with same closure. Infinite idle/unfair schedule not covered. See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0042; RELATED_TO MF-A-0025.

**Limits and next qualification/correspondence task:** No bound on agenda attempts, wall time or memory beyond fixed full-scan model; full scans cost rule/premise checks. Revisions and retractions not monotone; no convergence guarantee under arbitrary nonmonotone semantics.

## MF-A-0044 — Positive-length reachability correspondence for a specific rule schema

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S05. **Parents:** MF-19-07, MF-22-08, MF-06-09. **Provenance:** S03-R02 §2 Table 1 path semantics; our explicit schema (positive-length not reflexive star). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite directed graph G=(C,E). Exact seeds EDGE(a,b) iff (a,b)∈E. Ground all EDGE(x,y)→REACH(x,y) and REACH(x,y)∧REACH(y,z)→REACH(x,z) over C. No other rules. Use nonempty walks, allow repeated vertices/edges.

**Statement/problem:** REACH(a,b)∈L iff a nonempty walk from a to b exists. If n=|C|≥1, shortest such walk has length ≤n (≤n−1 for distinct endpoints). Self reach needs a positive cycle or self-edge, not a reflexive zero-length convention.

**Argument/evidence:** Soundness by concatenation induction; completeness induction on walk length splitting final edge. Shortest walk removes repeated internal cycles; for equal endpoints retain a simple nonempty cycle. All 64 loop-free directed edge subsets on three nodes checked against explicit original-edge walk enumeration lengths 1..3, including cycles. No generic path→logical implication promotion. See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0040; RELATED_TO MF-A-0019, MF-A-0022.

**Limits and next qualification/correspondence task:** Only stipulated EDGE and REACH meaning/profile. RDFS subproperty/subclass includes declared reflexivity on categories; no claim all relation kinds transitive. Walk output may be infinite although endpoint pairs finite. Actual graph query backend correspondence not tested.

## MF-A-0045 — Semantic regime strengthening and entailment direction

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S04. **Parents:** MF-01-02, MF-16-04, MF-04-02. **Provenance:** S03-R01 §3, §§8.1/9.2, RDFS semantic conditions; our general model-family reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Aligned satisfaction relation for common admissible syntax, K_strong⊆K_weak, same recognized datatype profile if RDF example. Both model families restricted to same premise/query language.

**Statement/problem:** Γ⊨_weak b implies Γ⊨_strong b; converse can fail. Every weak entailment survives restriction of models, but additional strong entailments need not hold in weaker regime.

**Argument/evidence:** Universal quantification over subset. RDF 1.1 §9.2 explanatory sentence reverses direction, inconsistent with its definitions and next example (rdfs:Resource). Retain as source discrepancy, use mathematical direction; no new enumeration beyond 76 cap. Existing MF-A-0012 covers nonempty refinement; this record is scoped entailment-regime application rather than a new independent general theorem. See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0012, MF-A-0034.

**Limits and next qualification/correspondence task:** Syntax incompatibilities, altered denotations, cross-profile maps and empty class require explicit handling. No automatic full RDF adoption. Later consolidate with MF-A-0012 if redundant during qualification; no source correction committed outside report.

## MF-A-0046 — Exact interval semantics for finite cardinality thresholds

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S03 / S04 / S08. **Parents:** MF-19-05, MF-17-05, MF-07-11. **Provenance:** S03-R02 §4 Table 3; our finite independent-completion reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite set B of distinct fixed successors; L⊆U⊆B lower/upper possible membership sets for one shape, all completions X with L⊆X⊆U admissible; threshold integer n≥1.

**Statement/problem:** At-least-n test is definitely true iff |L|≥n, definitely false iff |U|<n, unknown otherwise. This three-state interval decision is exact over independent completions and precision-monotone. On exact interval L=U agrees with two-valued cardinality.

**Argument/evidence:** Extremal completions L and U attain min/max; narrowing raises lower count or lowers upper count. Extracted Table 3 false branch counts values ≤_t u (f or u) under f≤u≤t, not possible-true u or t. Witness B one false successor, n=1: extracted formula gives unknown rather than false; exactness fails on diagonal. Screenshots unavailable; extraction seen in arXiv and author copy search, not confirmed typography. Proposed corrected comparison ≥_t u; analytical only (not additional fixture). See S03/I2-LR1 for scope and replay. Not independent proof qualification.

**Proposed relations:** RELATED_TO MF-A-0012, MF-A-0023, MF-A-0028.

**Limits and next qualification/correspondence task:** This is a three-valued consistent interval, not B1 four-sign ledger. With constrained completions, bounds can be sound but not exact unless extrema feasible. No general AFT theorem proof or SHACL implementation; preserve anomaly for S04 if cardinality selected. No automatic cardinality inference from incomplete graph.

## S04-LR1 — progressive candidate extraction (2026-12-09)

**Revision 7:** 46 prior atomic records preserved; eight new records MF-A-0047..0054, 54 total, all PENDING. [S04-LR1](../S04-LR1-ontology-constraints-and-schemata.md) records source scopes, five LS modes, two tiny vocabulary pilots and 16 replayable fixtures. New records v1, reviewer unassigned, work QUEUED, engineering admission NONE. MF-A-0046 retained and illustrated by F16, no duplicate interval theorem or claim of corrected SHACL standard. MF-A-0028 remains essential for source correspondence. All mathematical formulations are scoped reconstructions or witnesses, not independently qualified proofs or novel author-attributed results.

## MF-A-0047 — Schema instance membership under shared substitution and side conditions

**Version/date:** 1 / 2026-12-09. **Type:** Definition. **Unit:** S04 / S07. **Parents:** MF-03-01, MF-03-02, MF-03-03, MF-03-07. **Provenance:** S04-R01 §§1–2; finite syntactic reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed target grammar L, template T with finitely many typed metavariables H, admissibility predicate A on substitutions θ:H→syntactic objects; θ applied uniformly, binder-sensitive conditions where needed.

**Statement/problem:** Inst_L(T,A)={Tθ: A(θ) and Tθ∈L}. A template is not its instances. Changing A can change Inst with identical T; matching occurrences independently can admit noninstances.

**Argument/evidence:** By definition; F01–F03 verify small modus ponens slot example and differing admissibility. For repeated A in A,A→B/B require identical syntactic substitution; independent substitutions p,r→q/q fail. Different template/condition pairs can denote same instance set. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0018; SPECIALIZES MF-03-01.

**Limits and next qualification/correspondence task:** No claim arbitrary schema matching decidable or unique; membership not rule soundness or evidence; general capture-aware matching and source correspondence remain separate.

## MF-A-0048 — Capture avoidance is necessary for the usual substitution lemma

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S04 / S07. **Parents:** MF-03-04, MF-13-07. **Provenance:** S04-R01 §2 free-for condition; finite FOL witness. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** D={0,1}, binary R interpreted as equality, φ=∀y R(x,y), replacement term y for free x; assignment g(y)=0. Standard first-order semantics.

**Statement/problem:** Naive textual φ[x:=y]=∀y R(y,y) is true but φ evaluated with x assigned g(y) is false. Renaming bound y to fresh z before substitution yields ∀z R(y,z), false, as required.

**Argument/evidence:** Evaluate over two objects, F04. This is a counterexample to unconditional substitution lemma for naive textual replacement, not a proof of full capture-avoiding lemma. MF-A-0011 free-variable locality retained. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** RELATED_TO MF-A-0011, MF-A-0018, MF-A-0047.

**Limits and next qualification/correspondence task:** Freshness, binding and free occurrences must be tracked; scope graph/AST correspondence later. No full higher-order substitution or production parser tested.

## MF-A-0049 — Existential entailment does not select a named witness

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S04 / S11. **Parents:** MF-19-05, MF-17-10, MF-13-15. **Provenance:** S04-R02 §2.2.3 Table4, §2.5; our owner witness. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Classical ontology T={Artifact(a), Artifact⊑∃ownedBy.Owner, Owner(b)}. No domain-closure axiom, no named-witness assertion. Names a,b denote 0,1 in D={0,1,2}; Owner={1,2}.

**Statement/problem:** T entails ∃y(ownedBy(a,y)∧Owner(y)), but does not entail ownedBy(a,b). Model with ownedBy={(0,2)} satisfies T and refutes named edge. A universal restriction alone does not entail existence.

**Argument/evidence:** Definition of existential class membership plus countermodel; F05/F06 enumerate nonempty subsets of {1,2}; F07 empty successor universal. Finite witness disproves named entailment in unrestricted semantics; finite search alone not proof of existential, which follows analytically. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0014, MF-A-0029, MF-A-0036.

**Limits and next qualification/correspondence task:** No evidence that a specific real-world owner exists; source authority separate. Symbolic model witness cannot be inserted as named observed evidence; no existential generator selected.

## MF-A-0050 — Ontology domain and range implications are not data-shape requirements

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S04 / S03. **Parents:** MF-13-15, MF-17-01, MF-22-08. **Provenance:** S04-R02 §2.3.2 Table6; S04-R03 §§1.5,4.1.1; restricted reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Binary R and unary A,B; theory T contains ∀xy(R(x,y)→A(x)∧B(y)) and R(a,b). Graph G records R(a,b) but lacks explicit type assertions. Compare explicit type-presence check, no enrichment.

**Statement/problem:** T entails A(a), B(b); G may fail explicit type-presence checks without T being inconsistent. With disjoint A,B and same individual asserted in both, classical model family empty; this differs from missing type.

**Argument/evidence:** Universal instantiation/MP; interpret A={a},B={b} with distinct denotations for consistent example. F08 checks explicit type absence and records stipulated inference; F09 disjoint assertion witness. Not a complete OWL reasoner or actual sh:class evaluation. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** RELATED_TO MF-A-0040, MF-A-0038, MF-A-0023.

**Limits and next qualification/correspondence task:** SHACL class uses defined instance relation including subclass traversal, not necessarily direct type triple. Explicit type presence is our local constraint; if enrichment selected, bind profile and provenance. Never infer defect solely from missing type.

## MF-A-0051 — Object denotation cardinality versus identifier and occurrence cardinality

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S04 / S07. **Parents:** MF-14-10, MF-13-02, MF-15-03. **Provenance:** S04-R02 §2.2.3 Table4, §2.3.2 functionality; S04-R03 §§3.7,4.2; our finite witness. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite edge occurrences O at fixed focus/predicate, target term map t:O→N and denotation d:N→D. No unique-name assumption. Counts are |O|, |t(O)|, |d(t(O))|.

**Statement/problem:** |d(t(O))|≤|t(O)|≤|O|; equality requires corresponding maps injective on relevant images. Two distinct named values may denote same object; two parallel occurrences may target same value. A functional property can satisfy two name assertions if denotations coincide; explicit distinctness makes such a case inconsistent.

**Argument/evidence:** Image cardinalities; F10 two name maps same/distinct, F11 duplicate occurrences. OWL functionality equality follows directly from Table6; no general OWL constraint engine tested. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0016, MF-A-0021, MF-A-0046.

**Limits and next qualification/correspondence task:** Counts depend on identity profile, not graph degree alone; SHACL value nodes are RDF terms, our toy IDs approximate this for declared fragment. No sameAs merging or identity resolution adopted.

## MF-A-0052 — Graph-local conformance and actual-domain constraint correspondence

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S04 / S11 / S08. **Parents:** MF-19-05, MF-19-07, MF-13-15. **Provenance:** S04-R03 §§3.4–3.7,4.2; S04-R02 §2.5; MF-A-0028. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed snapshot, focus population, source query actual extension P, represented extension A, declared interpretation/identity and constraint C. Shape graph fixed and supported; separate evidence completeness, currentness and authority.

**Statement/problem:** For a fixed domain/identity correspondence with A=P, evaluation of any extensional predicate C(A) equals C(P). With sound A⊆P only, min-count success transfers for distinct preserved objects, but min-count failure need not; max-count violation transfers, max-count success need not. Specify complete certificate and domain authority before promoting a data violation.

**Argument/evidence:** Set inclusion/cardinality argument and missing-owner example. F05/F12 test local graph violation vs stipulated source gate, F10/F11 show identity necessity. No actual extraction correspondence verified. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** REQUIRES MF-A-0028 (proposed); RELATED_TO MF-A-0014, MF-A-0038, MF-A-0051.

**Limits and next qualification/correspondence task:** Need exact focus, identity, scope, profile, source and supported operations; no global CWA or blanket requirement of full coverage for all one-sided witnesses. Gate conservatively holds; domain check is candidate, not finding.

## MF-A-0053 — Constraint-preserving migration requires a commuting evaluation map

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S04 / S05 / S07. **Parents:** MF-03-02, MF-13-06, MF-15-05. **Provenance:** S04-R01 §1 language/side conditions; S04-R03 validation profile; our versioned reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Two versioned data/constraint profiles (X,C), (Y,C'), migration m:X→Y, C and C' total Boolean predicates on declared admissible inputs. Preserve semantic focus/value identity by separate correspondence.

**Statement/problem:** Exact preservation of validation under m is equivalent to C=C'∘m; necessary fiber condition m(x)=m(y)⇒C(x)=C(y). A lossless representation migration alone cannot establish compatibility when constraint semantics changes.

**Argument/evidence:** Pointwise equality and MF-A-0009 factorization; F14 same stored data min/max exactly1 vs exactly2, rejects stale version. Example not actual migration; not all schema edits break compatibility. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0013, MF-A-0015.

**Limits and next qualification/correspondence task:** If partial/unsupported results, require typed partial or multi-status relation instead. Equivalence of one constraint not all queries or source truth. Full migrations deferred until selected.

## MF-A-0054 — Conformance and entailment do not determine external truth

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S04 / S11. **Parents:** MF-02-11, MF-05-09, MF-13-15. **Provenance:** S04-R01 §2 T-schema context, S04-R02 §2.5, S04-R03 abstract and §3; cross-source reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed graph G of an equation occurrence e and theory reference t with syntactically valid relation interpretedIn(e,t). Local constraint requires one theory ID; no checked binding/solution evidence. Query 2u=2 under u=0 versus u=1.

**Statement/problem:** Identical G and conforming validation result compatible with different truth values of equation query in two assignments. Thus conformance alone cannot recover equation satisfaction or certify scientific truth.

**Argument/evidence:** Evaluate 2·0≠2 and 2·1=2, F15. This is a deliberately missing-binding representation, not a result about all graph encodings. Fixed graph can also encode false assertions without shape violation. See S04-LR1 §6 for replay and limitations.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0011, MF-A-0014, MF-A-0038.

**Limits and next qualification/correspondence task:** No claim that equations are inherently truth-valued without interpretation. Later require bindings, units, solver residual and domain-specific receipts. No scientific verifier implemented.

## S07-LR1 — progressive candidate extraction (2026-12-09)

**Revision 8:** 54 prior atomic records retained; eight additions MF-A-0055..0062, 62 total, all PENDING. [S07-LR1](../S07-LR1-identity-equivalence-and-context.md) records LS2/4/5/8/9, identity lanes, explicit congruence/partial-definedness, 18 bounded fixtures and handoff to B2. New entries v1, reviewer unassigned, work QUEUED, engineering admission NONE. MF-A-0004 selected and developed, MF-A-0022 adverse quotient witness reused, MF-A-0009 and MF-A-0015 retained. New candidates are standard/scoped reconstructions, not independent mathematical qualification or author theorem attribution. No repository serializer or identity migration validated.

## MF-A-0055 — Exact partial quotient operation requires domain saturation and output congruence

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S07 / S05. **Parents:** MF-15-05, MF-15-03. **Provenance:** S07-R01 pp246–248,260; MF-A-0004 partial extension; our reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Nonempty D, equivalence E, q:D→D/E, finite arity k≥1, partial F:D^k⇀D. Exact preservation means definedness reflected and preserved at every input and q(F(x))=Fbar(q^k(x)) when defined.

**Statement/problem:** Unique exact partial Fbar exists iff dom F is union of coordinatewise E-classes and defined E-equivalent inputs have E-equivalent outputs. Total case MF-A-0004 remains unchanged.

**Argument/evidence:** Necessity by equal quotient tuples; sufficiency choose representative, saturation determines domain, congruence determines output, surjectivity uniqueness. F11–F13 check unary finite cases and distinct failure modes. See S07-LR1 §6 for replay and limits.

**Proposed relations:** REQUIRES MF-A-0004 (proposed extension); RELATED_TO MF-A-0009, MF-A-0053.

**Limits and next qualification/correspondence task:** No automatic merge; partial errors/unknown may require richer codomain than undefined. Must qualify actual operation family, source/target profiles, authority and version; no general graph adapter tested.

## MF-A-0056 — Exact Boolean relational quotient requires saturation on every coordinate

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S07 / S05. **Parents:** MF-15-07, MF-15-05, MF-13-06. **Provenance:** S07-R02 §§2–5; S07-R03 §§2.2,2.3.6; our relational reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** D,E,q as MF-A-0055; R⊆D^k, existential image Rbar={q^k(x):x∈R}.

**Statement/problem:** For all x, R(x) iff Rbar(q^k(x)) exactly when R is union of coordinatewise E-classes. Forward preservation always holds; reverse reflection need not.

**Argument/evidence:** Image preimage is saturation; equality iff saturated. F14 checks finite binary example and all 16 input pairs. MF-A-0022 remains adverse path witness. See S07-LR1 §6 for replay and limits.

**Proposed relations:** RELATED_TO MF-A-0004, MF-A-0009, MF-A-0022, MF-A-0055.

**Limits and next qualification/correspondence task:** Only Boolean relation membership, not bag counts, provenance, path witness or entailment in arbitrary language. Equality of graph IDs not necessarily OWL denotation.

## MF-A-0057 — Local outgoing lifting criterion for quotient walks

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S07 / S05. **Parents:** MF-15-07, MF-19-07. **Provenance:** S07-R01 p260 distinguished structure; S07-R02 §§4–5; our directed path criterion. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Directed graph (D,R), equivalence E and existential quotient adjacency Rbar. Fix path as finite walk, start representative x. Condition Forth: whenever Rbar(q(x),B), exists y with R(x,y) and q(y)=B.

**Statement/problem:** Forth iff every finite quotient walk lifts from every representative of its initial class (end only required in final class). Full coordinate saturation suffices but is not necessary.

**Argument/evidence:** Length-one necessity; induction extends lift one step. F14 goodE satisfies Forth but lacks saturation; F15 badE produces spurious quotient path, F16 checks selected lifts. Endpoint-specific concrete identity not guaranteed. See S07-LR1 §6 for replay and limits.

**Proposed relations:** REQUIRES MF-A-0056 only for saturation-sufficiency part (proposed); RELATED_TO MF-A-0022, MF-A-0044.

**Limits and next qualification/correspondence task:** No unique lift, exact terminal representative, labelled path, simple path or multiplicity preservation; if needed require stronger contract. Not a general graph quotient implementation.

## MF-A-0058 — Metric tolerance is not a generally substitutive equivalence

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S07 / S06. **Parents:** MF-15-08, MF-15-02. **Provenance:** S07-R02 §§2,4.3–4.5; our finite metric witness. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** D={0,1,2} with usual distance, tolerance ε=1; relation x~y iff |x-y|≤ε.

**Statement/problem:** 0~1 and 1~2 but not 0~2. Equivalence closure would identify endpoints outside tolerance. For fixed ε>0 a finite chain can accumulate larger deviation.

**Argument/evidence:** Direct arithmetic, F08. Triangle inequality gives bound kε for k links, not ε; general bound analytic. See S07-LR1 §6 for replay and limits.

**Proposed relations:** RELATED_TO MF-A-0055, MF-A-0056.

**Limits and next qualification/correspondence task:** No probability or similarity model chosen. Do not silently promote approximate equality to true identity. Domain-specific exact equality/unit transformations need declared semantics.

## MF-A-0059 — Pure equality and disequality consistency and exact scoped identity queries

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S07 / S08-B. **Parents:** MF-15-10, MF-15-11, MF-15-01. **Provenance:** S07-R03 §2.3.6 Table10; finite pure identity fragment. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite nonempty name set N, positive equalities E0 and explicit inequalities D0; only these assertions; unrestricted nonempty domain with enough objects, no other axioms. Let ~ be equivalence closure of E0.

**Statement/problem:** Consistent iff no inequality connects same ~ class. In consistent theory a=b entailed iff same class; a≠b entailed iff some D0 pair joins their classes. Otherwise equality and inequality both unentailed.

**Argument/evidence:** Class quotient gives satisfying distinct-denotation model and refutes unentailed equality. For nonentailed inequality between distinct classes not linked by D0, merge exactly these classes, giving countermodel. F09/F10 enumerate 27 assignments over 3 names and 3 objects in four examples; general proof sketch pending. See S07-LR1 §6 for replay and limits.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0023, MF-A-0051.

**Limits and next qualification/correspondence task:** No broader OWL keys/functionality/other constraints, no external identity validation. Inconsistent model class distinct from BOTH evidence; block factual promotion. Preserve positive/negative receipts and scope.

## MF-A-0060 — Common operation-relative observational equivalence

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S07 / S05. **Parents:** MF-15-03, MF-15-04, MF-13-15. **Provenance:** S07-R01 pp246–248,260; S07-R02 §§4–5; our operation-family reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed D and family of scoped observations f_i:D⇀Y_i, treat undefined as fresh distinct symbol ⊥ per codomain. Define x~_F y iff all totalized outputs agree.

**Statement/problem:** ~_F is equivalence, intersection of kernels. Adding observations refines it. It licenses replacement only for listed observations and their definedness, not arbitrary future operations or entity identity.

**Argument/evidence:** Equality of output vectors gives reflexivity/symmetry/transitivity, intersection inclusion. F06/F07 distinguish alias gate by context/version/operation; F04/F05 counterexamples to using magnitude/print key alone. Algebraic claim analytic, not exhaustive family test. See S07-LR1 §6 for replay and limits.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0011, MF-A-0012, MF-A-0055.

**Limits and next qualification/correspondence task:** Operations with multiple arguments require congruence per coordinate or full contextual family. Partial status and actual authority need independently checked mapping; no assumption observed equivalence implies strict identity.

## MF-A-0061 — Current logical equivalence does not ensure revision equivalence

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S07 / S08-B maintenance / revision. **Parents:** MF-14-06, MF-14-10, MF-25-04, MF-25-13. **Provenance:** S07-R01 p260 type/token distinction; S07-R02 §4.2 claims; previous S08/B1 and MF-A-0030; our finite witness. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Two identified support inventories B1={(r,p),(s,p)}, B2={(r,p)} with distinct origins r,s. Same fixed positive fact-only logic; forget origins by projection to asserted claim set. Delete all receipts with origin r.

**Statement/problem:** Both project to {p}, hence identical current classical consequences, but after deletion projections are {p} versus ∅. No deterministic origin-withdrawal operation on current claim-set projection alone can recover both.

**Argument/evidence:** F17 explicitly computes both. Instance of MF-A-0009 and shared-support survival MF-A-0030; distinct origin IDs not independence. See S07-LR1 §6 for replay and limits.

**Proposed relations:** RELATED_TO MF-A-0003, MF-A-0009, MF-A-0024, MF-A-0030.

**Limits and next qualification/correspondence task:** Not AGM counterexample to extensional contraction on deductively closed belief sets: operation is origin-specific withdrawal. B2/B3 assess selected support/revision semantics. No destructive merging or actual update engine.

## MF-A-0062 — Version-bound round trip is an operation-specific identity obligation

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S07 / S05 / S12. **Parents:** MF-14-06, MF-14-10, MF-15-05. **Provenance:** S07-R01 pp259–260; S07-R02 §4.2; repository OI-09/13/14; own correspondence problem. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Versioned typed occurrence records X_v, encoder e_v, supported decoder d_w, explicit compatibility/migration m_vw if versions differ. Preserve lane keys, origin, occurrence, claim, context and operation fields; unsupported inputs refuse.

**Statement/problem:** For same-version exact representation require d_v(e_v(x))=x on declared profile. Cross-version require d_w(e_v(x))=m_vw(x) only if compatibility declared and proved. Content equality/codec equality does not authorize identity, transfer or receipt validity.

**Argument/evidence:** F03/F18 check two duplicate-payload distinct-ID records and malformed refusal in a fixed string-field JSON grammar; F06/F07 check version/operation gating. MF-A-0015 remains structural round trip theorem; this is scoped actual-code correspondence obligation, not duplicate general theorem. See S07-LR1 §6 for replay and limits.

**Proposed relations:** REQUIRES MF-A-0015, MF-A-0053 (proposed); RELATED_TO MF-A-0014, MF-A-0024, MF-A-0060.

**Limits and next qualification/correspondence task:** Toy JSON reader not actual repo serializer/import or historical reader. Legacy wire formats, mutation/ownership, canonicalization, collision and import behavior unverified; preserve OI-09/13/14 obligations and existing IDs. No production change.

## S08-B/B2-LR1 — progressive candidate extraction (2026-12-09)

**Revision 9:** 62 prior atomic records preserved; eight additions MF-A-0063..0070, 70 total, all PENDING. [B2-LR1](../S08-B-B2-LR1-truth-maintenance.md) records three core source reviews, one finite positive signed maintenance candidate, one four-change sequence with 16 environments at each of five versions, independent subset oracle and clean-rebuild comparison. Eight existing B1 lineage cases reused, not counted as eight new fixtures. MF-A-0002/0003 and MF-A-0030/0042/0061 developed or reused. New entries v1, reviewer unassigned, work QUEUED, engineering admission NONE. No independent proof qualification, production maintenance or preference policy.

## MF-A-0063 — Raw support antichain propagation and least fixed point

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B maintenance / S03. **Parents:** MF-09-10, MF-09-11, MF-30-05, MF-30-07. **Provenance:** B2-R02 §§4.3,4.7; scoped reconstruction retaining raw labels. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite fixed V,A,P0,R positive ground; assumption tokens distinct, bottom special atom; raw label U_n=min⊆{E⊆A:n∈C_R(P0∪E)} (includes inconsistent contexts). Seed labels {∅} for background facts, singleton for assumption seeds, empty otherwise.

**Statement/problem:** Represent upward-closed support sets by their minimal antichains. Alternative reasons combine by min of union; conjunctive reasons by min of all unions of one member per premise. Inflationary fair propagation from seed labels yields unique raw U, finite progress ≤ |V|2^|A| strict environment-membership additions. Empty body product {∅}; empty alternative family ∅.

**Argument/evidence:** Each rule product expresses simultaneous availability in one environment; upward-closure representation unique. Per-environment projection commutes with rule application; induction and leastness as MF-A-0002/0040/0041. Executed one sequence with 16 environments at each of five states and independent subset oracle; no duplicate full PE-30 sweep. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0041 (proposed); RELATED_TO MF-A-0003, MF-A-0019, MF-A-0042.

**Limits and next qualification/correspondence task:** Raw support is not admitted truth. Bound on strict memberships, not arbitrary scheduler calls or complexity guarantee. Only fixed positive finite inventory; actual proof traces and domain receipts require separate verification.

## MF-A-0064 — Exact consistency projection and minimal nogood restoration

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B maintenance. **Parents:** MF-09-07, MF-09-08, MF-09-09, MF-30-02, MF-30-03. **Provenance:** B2-R02 §§4.3,4.9; MF-A-0003 developed. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Same raw U as MF-A-0063; N=U_bottom, good E iff no n∈N subset E. L_x={u∈U_x:no n∈N subset u}.

**Statement/problem:** For each good E, x∈C_R(E) iff some l∈L_x subset E. L_x is unique minimal consistent support antichain; N exact minimal forbidden antichain. Empty nogood means no good context, not acceptance by vacuity. Raw supports kept separately, so when N changes recompute projection rather than infer restoration from old L alone.

**Argument/evidence:** Downward closure of good sets implies any raw minimal subset of a good supporting context is good; every good minimum is raw minimum. At s0 L_h={{r,b}}, raw also {r,a}; remove X restores {r,a}. s3 N={{r,a,b},{r,b,c}}, s4 smaller nogood {r,a} subsumes first. All snapshots compared with direct enumeration. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** REQUIRES MF-A-0003, MF-A-0063 (proposed); RELATED_TO MF-A-0023, MF-A-0030.

**Limits and next qualification/correspondence task:** Known inconsistency relative to fixed admitted contradiction rules, not external invalidity; no claims about contradictions not encoded. Completeness only after full scoped saturation. Bottom projection empty by definition; nogood list separate.

## MF-A-0065 — Raw-label reuse for insertion and context selection

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B maintenance. **Parents:** MF-09-15, MF-30-08, MF-30-10. **Provenance:** B2-R02 §§4.2,4.7,4.9; scoped add-only argument. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Same A,V,P0, scoped semantics, R⊆R' and complete raw U_R. Context selection E⊆A changes neither R nor raw labels.

**Statement/problem:** Saturating R' from U_R returns U_R'. Raw derivability grows monotonically; good contexts can shrink and filtered labels need not grow. Changing selected E requires only a current label/nogood lookup, not rule recomputation.

**Argument/evidence:** Every old derivation remains valid, hence U_R≤U_R' in upward-closure order. Monotone inflationary saturation remains bounded by new least closure and contains all seed consequences, giving equality. s3/s4 reuse old raw state; all environments compared. Scope query guard checked at each snapshot. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** REQUIRES MF-A-0063, MF-A-0064 (proposed); RELATED_TO MF-A-0024, MF-A-0043.

**Limits and next qualification/correspondence task:** No reuse across changed root meaning, assumption inventory, semantic profile or unverified authority. Context selection is not AGM revision. Adding constraints may invalidate old eligible supports; preserve history, recompute filtered views.

## MF-A-0066 — Dependency-frontier reset and clean-rebuild equivalence for raw positive labels

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B maintenance / S05. **Parents:** MF-28-05, MF-09-06, MF-09-15, MF-30-10. **Provenance:** B2-R01 §§1,2; B2-R02 §4.9; finite positive reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed finite A,V,P0; R' obtained by deleting admitted rules from R, complete raw U_R. F contains heads of removed rules and all descendants in complete premise-to-head dependency projection of R (union R∪R' also sufficient).

**Statement/problem:** Raw labels outside F unchanged. Reset every label in F to seed-only, keep outside raw labels and saturate R'. Result equals clean raw U_R'. Reproject consistency globally if bottom changes. Affected frontier is conservative, not exact set of changed conclusions.

**Argument/evidence:** No removed rule or incoming dependency from F can affect outside heads; derivation induction gives equal outside closures for every E. Retained outside labels and reseeded inside labels sound under R'; saturation recovers seed closure and stays inside it. s1 resets bottom, s2 resets h,+p (bottom disconnected at s2); independent 16-subset oracle and clean rebuild at all snapshots. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** REQUIRES MF-A-0063, MF-A-0064, MF-A-0042 (proposed); RELATED_TO MF-A-0065, MF-A-0061.

**Limits and next qualification/correspondence task:** Requires full dependency inventory including grouped premises and cycles; cannot use only selected proof edges. For unknown dependencies, rule/seed changes not covered, or partial prior state, conservative full recomputation. No negative/default/aggregate or arbitrary deletion maintenance claimed.

## MF-A-0067 — Consistency-pruned caches are insufficient for destructive rule retraction

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S08-B maintenance. **Parents:** MF-09-15, MF-30-10. **Provenance:** B2-R02 §4.9; sequence witness. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed A={r,a,b,c}, rules RA:r∧a→h, RB:r∧b→h, HP:h→+p, PH:+p→h, AN:a→-p, CN:c→-p, X:+p∧-p→bottom. Raw and filtered antichains separate.

**Statement/problem:** Initial N={{r,a},{r,b,c}}, L_h={{r,b}}. Remove X: N=∅, L_h={{r,a},{r,b}}. The pruned cache of h alone cannot supply removed {r,a}. After removing RA then restoring X, N={{r,a,b},{r,b,c}}; restoring RA reintroduces smaller {r,a}, subsumes {r,a,b}. Old minimal nogoods alone cannot recover more-specific discarded nogoods.

**Argument/evidence:** Five executed states, direct subset oracle and full clean rebuild. More general nonidentification: compare inventory with RA versus without RA under X; L_h identical but after X deletion differs. This additional comparison analytic, not extra sequence. Full justification inventory or recoverable raw provenance necessary, not merely current label. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** RELATED_TO MF-A-0061, MF-A-0063, MF-A-0064, MF-A-0066.

**Limits and next qualification/correspondence task:** Not claim all raw labels suffice to recover arbitrary rule deletions without rule inventory. Restoring same mathematical content does not restore old version or receipt authority. Guarded assumptions/epoch disable distinct from deletion as if rule never existed; defer general maintenance.

## MF-A-0068 — Context-specific signed support and explicit conflict quarantine

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B maintenance / S08. **Parents:** MF-09-17, MF-09-21, MF-30-09, MF-30-16. **Provenance:** B2-R01 p233; B2-R03 pp51–52; B1 qualitative ledger specialization. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed current scope/profile, two distinct tokens +p,-p and explicit rule deriving bottom if both present in same environment (chosen policy for pilot). Retain raw signs and separate N, L.

**Statement/problem:** Existence of +p in one good environment and -p in another does not entail a conflict in either environment. If both raw signs coexist under one E, that E is nogood; quarantine rather than promote either sign. Absence of +p support in good E does not imply -p. Overlapping environments need not be disjoint or exhaustive decisions.

**Argument/evidence:** At s0 E={r,b} supports +p, E={a} supports -p, E={r,a,b} nogood. All 16 masks queried per snapshot, scope mismatch refused. With conflict rule removed at s1 both signs may coexist; B1 admission still quarantines BOTH; rule-removal experiment not policy authorization. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** REQUIRES MF-A-0023, MF-A-0024, MF-A-0064 (proposed); RELATED_TO MF-A-0038.

**Limits and next qualification/correspondence task:** No object-level paraconsistent calculus, no negation-as-failure, no global consistency claim. Conflict-rule change is mathematical sensitivity test only. Quarantine policy external to truth maintenance, B3 owns choice; no automatic deletion of evidence.

## MF-A-0069 — Partial label coverage and version-bound restoration receipts

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S08-B maintenance / S11. **Parents:** MF-30-08, MF-30-12, MF-30-16, MF-29-05. **Provenance:** B2-R02 §§4.7–4.9,6; S03/I2 and S07 identity; operational contract. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed A,V,R and eligible root receipts; bounded propagation may have checked partial raw supports. Scope/version/rule inventory, completion, coverage and current authority separate. A complete raw label has support soundness and exhaustive coverage relative to inventory; good-context claims additionally need exact nogoods.

**Statement/problem:** Require explicit checked support receipt(s), exact inventory binding, verified saturation and consistency projection before complete membership/absence. Partial sound positives may remain as conditional evidence but unresolved nogoods can invalidate admissibility; no negative conclusion from omitted supports. Old version results held even if restored content identical.

**Argument/evidence:** s1 h labels {ra,rb}; partial {ra} misses E=rb. All snapshot scope/version and cutoff controls refuse. Candidate raw proof/closure certification should extend MF-A-0042 to lifted universe of (node,environment) memberships or independently verified antichain equivalence. General certificate not implemented here. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** REQUIRES MF-A-0042, MF-A-0062, MF-A-0063, MF-A-0064 (proposed); RELATED_TO MF-A-0025, MF-A-0030.

**Limits and next qualification/correspondence task:** No production receipt checker, no complete inventory/source certification, no partial consistent-label guarantee. With four assumptions at most 16 environments; antichain bound binom(4,2)=6 per node (Sperner, qualification pending); exponential families deferred MRB-006. Completion not real truth.

## MF-A-0070 — Maintenance and preference selection are distinct functions

**Version/date:** 1 / 2026-12-09. **Type:** Definition. **Unit:** S08-B maintenance / revision. **Parents:** MF-09-01, MF-09-14, MF-28-08, MF-30-16. **Provenance:** B2-R01 §§4–5; B2-R02 §§4.2,5; B2-R03 Fig2; B3 handoff. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed scoped justification inventory and raw/consistent labels; possible environments G. Maintenance M maps inventory to checked consequence/support/nogood structure; selection P takes G plus authorized preferences/protected constraints and returns allowed commitment(s) or HOLD.

**Statement/problem:** M does not determine unique selected context or optimal repair. Multiple maximal good environments may exist; choice requires external policy. Preserve origin-specific history, exact currentness and explicit unknown. Selection cannot override verified nogoods or transform hypothesis into factual evidence without authority.

**Argument/evidence:** For s0 nogoods ra,rbc, maximal good environments {a,b,c},{r,b},{r,c}; all consistent under encoded rules, none chosen by M. This maximality enumeration analytic from N; no preference-policy experiment. B1 lineage and S07 origin-specific witness carried forward. See B2-LR1 for reproducible finite reference and limits.

**Proposed relations:** RELATED_TO MF-A-0030, MF-A-0038, MF-A-0061, MF-A-0064, MF-A-0068.

**Limits and next qualification/correspondence task:** Do not conflate context feasibility with truth or preference, and no AGM postulates claimed. B3 compares only authorized bounded policies on four fixed conflicts; full default reasoning, optimal diagnosis and iterated revision deferred.


## S08-B/B3 literature-review delta (2026-12-09)

**Revision 10:** 70 prior atomic records preserved; ten additions MF-A-0071..0080, 80 total, all PENDING. [B3-LR1](../S08-B-B3-LR1-belief-revision.md) retains R5 two-policy four-conflict cap, reuses B2 inventory and prior candidates. No independent proof qualification or engineering admission.

## MF-A-0071 — Explicit base expansion and derived closure

**Version/date:** 1 / 2026-12-09. **Type:** Definition. **Unit:** S08-B revision. **Parents:** MF-08-01, MF-08-05. **Provenance:** B3-R01 §1; B3-R02 §1. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** Finite positive fixed R and token B, x in A. Explicit expansion B union {x}; derived state C(B union {x}); these are different sorts.

**Argument/evidence:** F1–F4 expansions derive bottom; monotonicity gives C(B) subset C(B union {x}). See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0002; RELATED_TO MF-A-0023, MF-A-0063 (pending review).

**Limits and next qualification/correspondence task:** No automatic source admission; distinguish theory expansion from token operation.

## MF-A-0072 — Entailment-target contraction versus deletion

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B revision. **Parents:** MF-08-03, MF-08-11, MF-24-12. **Provenance:** B3-R01 §1; B3-R02 §2; B3 §3. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** For finite B and fixed monotone C, successful contraction E subset B requires t not in C(E), when avoidable; deleting one support token need not eliminate t.

**Argument/evidence:** At B=A, +p kernels ra,rb. Deleting a leaves rb; deleting r hits both. Replay derives kernels. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0030, MF-A-0063 (pending review).

**Limits and next qualification/correspondence task:** Target derivability not truth or logical negation. Empty kernel impossible to remove; general C unqualified.

## MF-A-0073 — Maximal target-avoiding remainders

**Version/date:** 1 / 2026-12-09. **Type:** Definition. **Unit:** S08-B revision. **Parents:** MF-08-03, MF-08-21. **Provenance:** B3-R01 §1; B3-R02 §2; B3 §3. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** R(B,t) = inclusion-maximal E subset B with t absent from C(E); finite nonempty eligible family has maximal elements.

**Argument/evidence:** Finite extension by strict inclusion terminates; for bottom and B=A, R={rb,rc,abc}. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0002; RELATED_TO MF-A-0064, MF-A-0072 (pending review).

**Limits and next qualification/correspondence task:** Maximal is not maximum cardinality. No arbitrary infinite extension or actual inventory claim.

## MF-A-0074 — Intersection of selected remainders and meet collapse

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S08-B revision. **Parents:** MF-08-04, MF-08-06. **Provenance:** B3-R01 §2; B3-R02 §2. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** For nonempty selected family of target-avoiding remainders, intersection also avoids t by monotonicity. It need not retain a maximal amount.

**Argument/evidence:** R={rb,rc,abc}; intersection empty, while abc is feasible with one withdrawal. Seven nonempty selections replayed. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0073; RELATED_TO MF-A-0072 (pending review).

**Limits and next qualification/correspondence task:** No selection rationality theorem for B2, no automatic full meet recommendation.

## MF-A-0075 — Raw derivation kernels characterize support

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B revision. **Parents:** MF-08-23, MF-24-12. **Provenance:** B3 §3; B2 raw-label contract. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** K_t = minimal subsets of B deriving t. For E subset B, t in C(E) iff some k subset E in K_t under finite monotone C.

**Argument/evidence:** Finite descent and monotonicity. All 16 environments; raw kernels bottom ra,rbc; +p ra,rb; -p a,c. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0063; RELATED_TO MF-A-0003, MF-A-0064 (pending review).

**Limits and next qualification/correspondence task:** Need complete raw labels, not only consistent labels; no nonmonotone transfer.

## MF-A-0076 — Kernel incision and maximal remainder duality

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B revision. **Parents:** MF-08-23, MF-24-12. **Provenance:** B3 §3 reconstruction; B2 MF-A-0070 handoff. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** For complete K_t, D subset B eliminates t iff D hits all kernels. Complement maps inclusion-minimal hits bijectively to maximal avoiding sets; protected P forbids D intersect P.

**Argument/evidence:** By MF-A-0075 and complement order reversal; direct enumeration vs hits matches four fixtures. Empty kernel and empty family distinguished. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0073, MF-A-0075; RELATED_TO MF-A-0030 (pending review).

**Limits and next qualification/correspondence task:** Coverage must be exact; not a cardinality optimum, no general solver or proof checker.

## MF-A-0077 — Classical Levi identity transfer obligation

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S08-B revision. **Parents:** MF-08-05, MF-08-12, MF-08-14. **Provenance:** B3-R01 §1; B3-R02 §§1–3. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** Classical Cn and theory K: Levi revision = Cn((K contracted by not-x) union {x}). Need declared negation, consequence, representation and postulates before identifying a token policy with this operator.

**Argument/evidence:** B2 signed literals are separate atoms; contraction of +p does not entail -p. B3 uses protected consolidation, not asserted Levi equivalence. See B3-LR1 for replay and scope.

**Proposed relations:** RELATED_TO MF-A-0023, MF-A-0071, MF-A-0072 (pending review).

**Limits and next qualification/correspondence task:** Source theorem not independently proved; no classical explosion/disjunction/negation transfer.

## MF-A-0078 — Consolidation under protected commitments

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S08-B revision. **Parents:** MF-08-23, MF-08-24. **Provenance:** B3 §3–5; B2 nogoods. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** For finite fixed monotone C, P subset B, exists consistent E with P subset E subset B iff bottom absent from C(P). Such E extends to maximal feasible E.

**Argument/evidence:** Forward by monotonicity; reverse choose P and extend finitely. F4 protected rbc yields bottom; no candidate. F1/F2 unique policy selections, F3 tie. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0073, MF-A-0076; RELATED_TO MF-A-0068 (pending review).

**Limits and next qualification/correspondence task:** Only encoded feasibility. Missing scope or authority still HOLD.

## MF-A-0079 — Unique authorized choice or explicit suspension

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S08-B revision. **Parents:** MF-08-15, MF-08-22, MF-08-24. **Provenance:** B3 §4–5; extends MF-A-0070 without duplicating maintenance separation. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** Given exact eligible family, protected constraints, authorized membership priority, accept unique top as candidate; tie/empty/stale/incomplete/unauthorized gives HOLD. Alternative suspend preserves old scoped context and alternatives.

**Argument/evidence:** Four conflicts, two policies and forty controls replayed. No hidden ID tie-break. F2 preference chosen rc over bc under declared priority. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0069, MF-A-0070, MF-A-0078; RELATED_TO MF-A-0038 (pending review).

**Limits and next qualification/correspondence task:** Policy fixture only, no preference validity or real authorization; independent application gate required.

## MF-A-0080 — Recovery versus provenance-preserving historical restoration

**Version/date:** 1 / 2026-12-09. **Type:** Formalization problem. **Unit:** S08-B revision. **Parents:** MF-08-09, MF-08-10, MF-08-11, MF-08-24. **Provenance:** B3-R01 §1; B3-R02 §2; B3 §3–5. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions and statement/problem:** Classical logical recovery differs from reconstituting exact explicit base, evidence occurrences, rule inventory, context version and authorization. Define history-bound transition receipts, not an inverse inferred from equal closure.

**Argument/evidence:** Classical bases {p,q} and {p,p AND q} equal closure, distinct contraction of p; readding p to empty contracted second fails q recovery. Reuse MF-A-0061 and MF-A-0062; fixture preserves prior snapshot. See B3-LR1 for replay and scope.

**Proposed relations:** REQUIRES MF-A-0061, MF-A-0062, MF-A-0069; RELATED_TO MF-A-0077, MF-A-0079 (pending review).

**Limits and next qualification/correspondence task:** No inverse or real receipt verified. Actual origin/source history correspondence remains required.


## SKG16 supplemental reconciliation (2026-12-09)

**Revision 11:** [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md) maps 21 paper-local candidates, adds eleven distinct scoped records MF-A-0081..0091 (91 total, all PENDING), and links nine local keys to existing candidate records; MF05/MF13 consolidated. Previous 80 records and historical 452 groups preserved. Refinement references to existing records in reconciliation §5 are append-only and do not change disposition. No engineering admission or S06 closure.

## MF-A-0081 — Binary document incidence and Gram witness counts

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02 / S06. **Parents/related historical groups:** MF-14-04, MF-14-06. **Provenance:** SKG16-MF02; P1 §3.1, §7 W01; source III.B–C pp.3–4, Fig.2; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite tagged nodes V, document occurrences B, fixed binary incidence M over B; W(u,v)=P(u)∩P(v)∩B.

**Statement/problem and argument/evidence:** |W(u,v)|=(MM^T)uv; witness relation symmetric; exact full incidence needed to recover document IDs. Sum binary indicator products over B. Pair reference 256 configurations; matrix identity algebraic, not independent implementation. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** RELATED_TO MF-A-0015, MF-A-0016, MF-A-0021 (pending review).

**Limits and next qualification/correspondence task:** No raw source fidelity or higher-order recovery from counts. Require aligned IDs, field/analyzer and exact incidence.

## MF-A-0082 — Conjunctive path-prefix and overlapping-window identity

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S02. **Parents/related historical groups:** MF-15-07, MF-19-07. **Provenance:** SKG16-MF04 and P2 refinement; P1 §3.3, P2 §1.2; source III.D p.4; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed B and postings, F_i=F_(i−1)∩P(v_i), F_0=B; L≥3.

**Statement/problem and argument/evidence:** F_i=B∩⋂_(j≤i)P(v_j), F_i⊆F_(i−1). For L≥4, triple windows i=1..L−3 cover prefix 1..L−1; idempotence gives equal intersection. L=3 uses pair branch. P2 37376 replay cases. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** RELATED_TO MF-A-0044, MF-A-0057, MF-A-0060 (pending review).

**Limits and next qualification/correspondence task:** Corrected notation reconstruction only; not historical code. Final extent order-invariant for fixed conjuncts, not ordered state/selection or strict termination.

## MF-A-0083 — Weighted pairwise projection fails to determine joint witnesses

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S02 / S06 / S05. **Parents/related historical groups:** MF-20-06, MF-14-02, MF-15-03. **Provenance:** SKG16-MF05/13; P1 W05, P2 §1.3; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Three distinct terms a,b,c; four documents each, binary incidence. X=(abc,a,b,c), Y=(ab,ac,bc,empty).

**Statement/problem and argument/evidence:** Same N=4 and Gram diagonal 2/offdiagonal 1; triple witness count X=1, Y=0. Thus no deterministic recovery of triple count from all pair counts. P1 simpler pairwise-clique witness and P2 exact Gram check. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0081; RELATED_TO MF-A-0009, MF-A-0017, MF-A-0022 (pending review).

**Limits and next qualification/correspondence task:** Retain full grouped occurrence/witness relation. No claim loss in exact original incidence or every graph encoding.

## MF-A-0084 — Feasible count bounds depend on nested versus separate scopes

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S08. **Parents/related historical groups:** MF-10-02, MF-11-10. **Provenance:** SKG16-MF06 + P2 refinement; P1 §3.4, P2 §1.1; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite D, F,B⊆D, posting P; n=|F|,N=|B|,y=|F∩P|,K=|B∩P|.

**Statement/problem and argument/evidence:** When F⊆B, feasible integer y for fixed N,n,K iff max(0,n+K−N)≤y≤min(n,K), given 0≤n,K≤N; four cells nonnegative, converse partition B. For separate F,B only independent bounds always hold; F={1,2}, B={3,4}, P={1,2,3} violates y≤K. P1 1296 nested and P2 4096 general configurations. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** RELATED_TO MF-A-0005, MF-A-0024, MF-A-0081 (pending review).

**Limits and next qualification/correspondence task:** No claim independent bounds alone suffice for fixed finite overlapping F,B with additional overlap constraints. Need domain and actual counts; no sampling assumption.

## MF-A-0085 — Raw standardized-count score is directional and partial

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S06 / S08. **Parents/related historical groups:** MF-10-23, MF-11-10. **Provenance:** SKG16-MF07; P1 W01/W02, P2 §1.4; source III.D p.4; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Valid count profile, p=K/N, n,N>0 and 0<K<N, z=(y−np)/sqrt(np(1−p)).

**Statement/problem and argument/evidence:** Symmetric overlap does not determine symmetric z: P1 W01 values 1.732051 and 1.5. Zero overlap can have negative z but no materialized edge. Empty or endpoint baseline undefined in formula. Preserve typed statuses and raw counts. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0084; RELATED_TO MF-A-0023, MF-A-0024 (pending review).

**Limits and next qualification/correspondence task:** No exact historic sigmoid/fallback, probability, p-value or negative epistemic sign. Validate actual scorer separately.

## MF-A-0086 — Uniform duplication changes standardized count but not empirical rates

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S08 / S11. **Parents/related historical groups:** MF-14-10, MF-10-23. **Provenance:** SKG16-MF10; P1 W03; P3 duplicate control; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Nondegenerate raw z, m positive integer; each document occurrence copied m times into distinct IDs preserving incidence.

**Statement/problem and argument/evidence:** N,n,K,y scale by m, p and y/n invariant; z'=sqrt(m)z by substitution. P1 m=4 doubles z. P3 duplicate commentary changes score, not semantic predicate. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0085; RELATED_TO MF-A-0021, MF-A-0061 (pending review).

**Limits and next qualification/correspondence task:** No assertion repeated real observations are always duplicates; declare counting and dependence semantics.

## MF-A-0087 — Strict monotone normalization preserves rank but not common fixed threshold

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S08. **Parents/related historical groups:** MF-10-21, MF-11-26. **Provenance:** SKG16-MF14; P2 §1.4; source III.D p.4; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite defined raw scores and strictly increasing real transform h; no clipping/rounding.

**Statement/problem and argument/evidence:** z1<z2 iff h(z1)<h(z2); fixed numeric normalized threshold across different h need not select same set. tanh(2/2)>.5, tanh(2/10)<.5. Threshold corresponds to inverse image under declared transform. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0085; RELATED_TO MF-A-0060 (pending review).

**Limits and next qualification/correspondence task:** No normalization selected or historical formula verified; rounding/ties/filter sentinels need distinct contract.

## MF-A-0088 — Association confidence needs the full antecedent denominator

**Version/date:** 1 / 2026-12-09. **Type:** Definition. **Unit:** S06 / S08. **Parents/related historical groups:** MF-10-10, MF-11-10. **Provenance:** SKG16-MF08 and P2 refinement; P1 §3.5, P2 §1.5; source V.B pp.7–8 Fig.5; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Common finite nonempty B, A,C,W⊆B, nonempty antecedent for confidence.

**Statement/problem and argument/evidence:** Support |A∩C|/|B|, confidence |A∩C|/|A|; extension uses A∩W in both numerator and denominator. For B={1,2,3,4}, A={1,2}, C={1,3}, W={1}, extended confidence 1, prior-denominator ratio 1/2, support 1/4. Printed Fig.5 support and confidence not reconciled by common-denominator first branch. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0084; RELATED_TO MF-A-0031, MF-A-0038 (pending review).

**Limits and next qualification/correspondence task:** Historical discrepancy unresolved, not code bug established; conditional empirical frequency not logical entailment/prospective accuracy.

## MF-A-0089 — Finite-population count moments under uniform subset sampling

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S08. **Parents/related historical groups:** MF-10-02, MF-11-10. **Provenance:** SKG16-MF09 and P2 refinement; P1 §3.4, P2 §2.1, §8; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** N>1 fixed distinct occurrences B, K event matches, uniform n-subset without replacement, 0≤n,K≤N.

**Statement/problem and argument/evidence:** Y hypergeometric PMF choose(K,j)choose(N−K,n−j)/choose(N,n). E=np, Var=np(1−p)(N−n)/(N−1). Sum exchangeable sampled match indicators, pair covariance −p(1−p)/(N−1); count favorable subsets for PMF. P2 exact 814 parameter cases N=2..12. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0084; RELATED_TO MF-A-0085 (pending review).

**Limits and next qualification/correspondence task:** Uniform subset null only, not actual query selection, clustered/duplicate docs or independent calibration; no p-value adoption.

## MF-A-0090 — Context aggregation can reverse association direction

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S06 / S08 / S11. **Parents/related historical groups:** MF-11-01, MF-10-02. **Provenance:** SKG16-MF15; P2 §2.2; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Two strata with foreground and complement, nonempty denominators.

**Statement/problem and argument/evidence:** Stratum 1 F 81/90 vs complement 10/10; stratum 2 F 0/10 vs complement 9/90. F lower in each, pooled F 81/100 vs complement 19/100. For nested background, comparison to complement has same sign as comparison to pooled stratum background if both groups nonempty. Exact arithmetic replay. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0084; RELATED_TO MF-A-0024, MF-A-0085 (pending review).

**Limits and next qualification/correspondence task:** Synthetic counterexample, no causal estimate, not claim all aggregation invalid. Preserve stratification and domain.

## MF-A-0091 — Disjoint aligned shard counts add but nonlinear scores do not average

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S02 / S05 / S06 / S11. **Parents/related historical groups:** MF-10-02, MF-14-10. **Provenance:** SKG16-MF16; P2 §2.3; [SKG16 reconciliation](../S06-S11-SKG16-supplement-reconciliation.md). **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Disjoint document partitions, same analyzer, scope predicates and count unit; each shard carries raw n,N,y,K.

**Statement/problem and argument/evidence:** Componentwise sums recover global counts by disjoint union. Nonlinear z pooled generally differs from unweighted average local z: P2 pooled 0.3984095364 vs average 0.5486832981. Recompute from merged counts under declared profile. See reconciliation §4 and original reports for reference replay and scope.

**Proposed relations:** REQUIRES MF-A-0084, MF-A-0085; RELATED_TO MF-A-0021, MF-A-0062 (pending review).

**Limits and next qualification/correspondence task:** No historical distributed Solr implementation claim; overlapping shards/dedup/partial counts and provenance require actual verification.


## S05 literature-review delta (2026-12-09)

**Revision 12:** [S05-LR1](../S05-LR1-structural-operational-denotational-correspondence.md) adds four PENDING candidates MF-A-0092..0095 (95 total), preserves previous 91 and historical 452 groups. LS2/4/5/8/9, two programs, ten traces and ten controls. No engineering admission or independent qualification.

## MF-A-0092 — Bounded labelled transition and denotation correspondence

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S05 / S11. **Parents:** MF-15-05, MF-32-15. **Provenance:** S05-R01 targeted pp.5–6; S05-LR1 §§3–4. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Two fixed A/B integer programs, D={−2,…,2}, v1 complete deterministic step relation with explicit guard/call/return labels and 3-step termination.

**Statement/problem and argument/evidence:** A's unique terminating output x²+1; B's is −x for x<0, x+1 otherwise. By cases through the rules, each trace matches direct expected states and labels; 10/10 full traces passed. See [S05-LR1](../S05-LR1-structural-operational-denotational-correspondence.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0004, MF-A-0008, MF-A-0009, MF-A-0060 (pending review).

**Limits and next qualification/correspondence task:** Not actual interpreter/compiler correctness, arbitrary programs or external factual observation; prove chosen source-to-model and execution receipts.

## MF-A-0093 — May and must event sets under trace-family inclusion

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S05 / S11. **Parents:** MF-19-05, MF-19-07, MF-19-08. **Provenance:** S05-R01 behavior distinction; S05-LR1 §3–4. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Nonempty finite concrete trace family T and containing family U with same event signature; E(t) event set, may union, must intersection.

**Statement/problem and argument/evidence:** T⊆U implies May(T)⊆May(U) and Must(U)⊆Must(T) directly from ∃/∀. B complete family may inc and negate, must neither; restricted negative-input family has must negate. 10 traces and C09. Empty/incomplete universal use held. See [S05-LR1](../S05-LR1-structural-operational-denotational-correspondence.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0025, MF-A-0028, MF-A-0038, MF-A-0069 (pending review).

**Limits and next qualification/correspondence task:** Sound abstract universal statement needs trace coverage and event meaning; existential abstract event not necessarily concrete; no vacuous must admission.

## MF-A-0094 — Inductive reachable-state overapproximation

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S05 / S11. **Parents:** MF-19-07, MF-19-08, MF-32-15. **Provenance:** S05-R02 author summary §§4–9; S05-LR1 §3 reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed transition system (S,→), I⊆S, candidate A⊆S; Init included and post(A)⊆A.

**Statement/problem and argument/evidence:** Then Reach(I)⊆A by induction on finite trace length, irrespective of termination. No converse: larger closed sets can include unreachable states. For abstract states require γ(a) and sound transfer to establish these inclusions. See [S05-LR1](../S05-LR1-structural-operational-denotational-correspondence.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0042, MF-A-0025, MF-A-0057 (pending review).

**Limits and next qualification/correspondence task:** Analytic sketch, no independent general proof; actual extraction, initial/transition coverage, concrete/abstract mapping and fixpoint algorithm remain obligations.

## MF-A-0095 — Nonrelational interval abstraction loses repeated-operand correlation

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S05 / S11. **Parents:** MF-32-06, MF-32-15, MF-15-03. **Provenance:** S05-R02 sign-abstraction motivation; S05-LR1 §§3–4 C10. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** D={−2,…,2}; A(x)=x²+1. Nonrelational interval multiplication treats the two x operands as independently varying over [-2,2].

**Statement/problem and argument/evidence:** Interval result [-3,5] encloses actual {1,2,5} but includes -3, impossible for A. Branch-insensitive B [-2,3] versus refined [1,3]. Exact arithmetic, all ten outputs checked. See [S05-LR1](../S05-LR1-structural-operational-denotational-correspondence.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0060, MF-A-0093, MF-A-0094 (pending review).

**Limits and next qualification/correspondence task:** Not an error if declared overapproximation; no may-to-existence inference from abstract membership. No selected production abstract domain.


## S06 literature-review delta (2026-12-09)

**Revision 13:** [S06-LR1](../S06-LR1-information-recovery-abduction-discovery.md) adds five PENDING candidates MF-A-0096..0100 (100 total), preserving preceding 95 and all 452 historical groups. Three R5 sources, five templates, two synthetic graphs, two rounds/graph and twelve named controls. SKG16 supplemental; no independent qualification or engineering admission.

## MF-A-0096 — Exact finite Boolean recovery interval

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S09. **Parents:** MF-20-01, MF-20-02. **Provenance:** S06-R01 §§1–2; S06-LR1 §3.1. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite common universe Ω and truth sets P⊆C; S a subset of Ω.

**Statement/problem and argument/evidence:** C∩S=P iff P⊆S⊆P∪(Ω∖C), by intersection and exclusion of C∖P. Unrestricted Boolean solutions count 2^|Ω∖C|; 16 sets checked, four solutions in the example. See [S06-LR1](../S06-LR1-information-recovery-abduction-discovery.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0009, MF-A-0037 (pending review).

**Limits and next qualification/correspondence task:** No original-source identity recovery, arbitrary syntactic expressivity or provenance. Independent proof and actual interpretation remain pending.

## MF-A-0097 — Restricted grammar and independence qualify recovery feasibility

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S09. **Parents:** MF-20-03, MF-20-07. **Provenance:** S06-R01 §2; S06-LR1 §3.1. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Same exact recovery profile; allowed grammar G⊆powerset Ω; independence neither S⊆C nor C⊆S.

**Statement/problem and argument/evidence:** Feasible independent S belongs to G∩[P,P∪(Ω∖C)] and satisfies incomparability. If P=C none is independent. For P=p∧q,C=p, q and C→P qualify but grammar {C,true} has no solution. Finite tests replayed. See [S06-LR1](../S06-LR1-information-recovery-abduction-discovery.md) for scope and replay.

**Proposed relations:** REQUIRES MF-A-0096; RELATED_TO MF-A-0009, MF-A-0025 (pending review).

**Limits and next qualification/correspondence task:** Do not transfer restricted failure to unrestricted unsatisfiability, or logical independence to probability. Actual grammar coverage and interpretation unqualified.

## MF-A-0098 — Sufficient competing explanations need not identify a unique cause

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S06 / S09. **Parents:** MF-21-07, MF-21-08, MF-21-09. **Provenance:** S06-R01 recovery contrast; S06-LR1 §3.2. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Declared toy Boolean background O=a∨b, two hypotheses a and b, neither exclusivity nor occurrence assumed.

**Statement/problem and argument/evidence:** Each hypothesis is nonempty and entails O; O entails neither. Observing a=true does not settle b; joint (a,b) distinguishes all three O-worlds. Exact truth-set checks. See [S06-LR1](../S06-LR1-information-recovery-abduction-discovery.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0037, MF-A-0038, MF-A-0070 (pending review).

**Limits and next qualification/correspondence task:** Not a real causal model; independent actual observation, background adequacy and authorization required. No forced unique explanation.

## MF-A-0099 — Projected observed head fraction is a conditional finite lower bound

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S06 / S09. **Parents:** MF-20-06, MF-19-05. **Provenance:** S06-R02 rule support/confidence; S06-LR1 §§3.3–4. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Fixed exact nonempty projected signed head set D_r, sound training labels T⊆V true extension, shared scope.

**Statement/problem and argument/evidence:** |D_r∩T|/|D_r|≤|D_r∩V|/|D_r| by inclusion. Full body groundings may share a head; software R2 two body substitutions one head. R5 denominator empty yields undefined. Tested both graphs. See [S06-LR1](../S06-LR1-information-recovery-abduction-discovery.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0021, MF-A-0025, MF-A-0028, MF-A-0084, MF-A-0088 (pending review).

**Limits and next qualification/correspondence task:** Not sampled estimator bound, calibration, logical rule validity or truth authority. Require exact denominator and sound label scope; preserve unknown.

## MF-A-0100 — Sparse filtered ranking can reverse complete-label preference

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S06 / S09. **Parents:** MF-19-05, MF-19-08. **Provenance:** S06-R03 §§2–4; S06-LR1 §4.2. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** One restricted query universe {C,D,G}, known positive C, full positives C,D, negative G; filtered rank removes other known positives.

**Statement/problem and argument/evidence:** Rank A=(D,C,G), B=(C,G,D). Sparse MRR A=1/2,B=1; full MRR A=1,B=3/4. Exact finite check. Evaluation preference reverses. See [S06-LR1](../S06-LR1-information-recovery-abduction-discovery.md) for scope and replay.

**Proposed relations:** RELATED_TO MF-A-0025, MF-A-0028, MF-A-0087, MF-A-0099 (pending review).

**Limits and next qualification/correspondence task:** Deterministic example, not general stochastic theorem or benchmark result. Need declared label coverage, filtering, scoring, independent evaluation and consumer correspondence.


## S09 literature-review delta (2026-12-09)

**Revision 14:** [S09-LR1](../S09-LR1-llm-grounding-and-constrained-inference.md) adds four PENDING candidates MF-A-0101..0104 (104 total), preceding 100 and historical 452 groups preserved. Three R5 sources, 24 prompts/48 deterministic mock calls, no live calls or independent qualification. No engineering admission.

## MF-A-0101 — Completed trie words characterize a fixed finite path language

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S09 / S11. **Parents:** MF-19-07, MF-19-08, MF-31-02. **Provenance:** S09-R03 p.3 Fig.2 and definition; S09-LR1 §3.1. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite exact path serialization language L, prefix trie terminal markers, EOS only at terminal, transitions exact.

**Statement/problem and argument/evidence:** Every reachable prefix lies in Pref(L) by induction; accepted complete word iff in L. Counterexample proper prefix of e1,e2 rejected at EOS; reversed word rejected. Replay exact edge-ID surrogate. See [S09-LR1](../S09-LR1-llm-grounding-and-constrained-inference.md) for evidence and limits.

**Proposed relations:** RELATED_TO MF-A-0015, MF-A-0025, MF-A-0057, MF-A-0062 (pending review).

**Limits and next qualification/correspondence task:** No termination, completeness, actual tokenizer/index mapping or graph truth guarantee. Qualify source/snapshot and serialization.

## MF-A-0102 — Graph-grounded path can fail typed target-relation support

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S09 / S11. **Parents:** MF-22-08, MF-31-02, MF-17-02. **Provenance:** S09-R02 §§3–4.1; S09-R03 p.3; S09-LR1 §3.1/X03. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Declared import(A,B), import(B,C), rule imports chain entails dep(A,C); calls distinct predicate. Exact path language contains the import word.

**Statement/problem and argument/evidence:** Model setting calls(A,C) false satisfies premises and rule, so path membership does not entail calls. X03 passes word guard, fails witness target check. X04 absent checked premise fails readiness. See [S09-LR1](../S09-LR1-llm-grounding-and-constrained-inference.md) for evidence and limits.

**Proposed relations:** RELATED_TO MF-A-0008, MF-A-0014, MF-A-0019, MF-A-0038, MF-A-0101 (pending review).

**Limits and next qualification/correspondence task:** Specific witness, not a rejection of graph-constrained decoding. Source domain and rule validity independently required.

## MF-A-0103 — Token normalization and semantic answer event are distinct quantities

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S09 / S11. **Parents:** MF-31-05, MF-31-08. **Provenance:** S09-R01 §§4–5; historical MF-31-05; S09-LR1 §3.2. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Stipulated finite exclusive output partition True .3, False .2, Yes .4, Other .1; T/Yes affirmative; recognized set T/F/Yes.

**Statement/problem and argument/evidence:** T/F normalization .6, affirmative total .7, recognized conditional 7/9, distinct by arithmetic. Full event aggregation requires declared semantic mapping and decoding policy. See [S09-LR1](../S09-LR1-llm-grounding-and-constrained-inference.md) for evidence and limits.

**Proposed relations:** RELATED_TO MF-A-0005, MF-A-0006, MF-A-0084, MF-A-0088 (pending review).

**Limits and next qualification/correspondence task:** No internal credence interpretation, calibration or numerical policy adopted. Analytic witness, not empirical token measurement.

## MF-A-0104 — Observational accuracy does not identify causal representation use

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S09 / S11. **Parents:** MF-31-02, MF-31-11, MF-31-13. **Provenance:** S09-R01 §4.1 Fig.1, §5.4; S09-LR1 §3.3. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Binary input t, activation h=t; decoder d(h)=h; structural models A output h, B output t. Intervention changes h with t fixed.

**Statement/problem and argument/evidence:** Normal input-output and decoder accuracy identical for both t values. Under do(h=1-t), A changes output, B does not. Thus ordinary observations and decodability alone do not identify use. See [S09-LR1](../S09-LR1-llm-grounding-and-constrained-inference.md) for evidence and limits.

**Proposed relations:** RELATED_TO MF-A-0009, MF-A-0014, MF-A-0060, MF-A-0098 (pending review).

**Limits and next qualification/correspondence task:** Toy structural model; no actual hidden-state access or causal identification for LLM. MRB-007 deferred; external adjudication unaffected.


## S11 / I3 literature-review delta (2026-12-09)

**Revision 15:** [S11/I3-LR1](../S11-I3-LR1-software-scientific-correspondence.md) adds three PENDING candidates MF-A-0105..0107 (107 total), preserves previous 104 and 452 historical groups. Three R5 sources, 16 shared code/science fixtures and reused S09 mock evidence, no independent qualification or engineering admission.

## MF-A-0105 — Guarded two-by-two solver formula and exact residual certificate

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S11 / S03-I/I3. **Parents:** MF-17-07, MF-15-05, MF-32-15. **Provenance:** S11-LR1 §3.1, C04–C06; algebraic reconstruction, not source theorem. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Field Q or R; K=[[a,b],[c,d]], f=(p,q), D=ad−bc≠0, n=(dp−bq,aq−cp); exact arithmetic.

**Statement/problem and argument/evidence:** Kn=Df by expansion; n/D solves. Any two solutions differ by ker K={0}, so unique. Base K=[[2,1],[1,3]], f=(4,7), n=(5,10), D=5; independent elimination agrees, swapped u=(2,1) has r=(1,−2). Zero exact residual means solution even if K singular, not uniqueness. Replay C04–C06. See [S11/I3-LR1](../S11-I3-LR1-software-scientific-correspondence.md) for evidence and scope.

**Proposed relations:** RELATED_TO MF-A-0013, MF-A-0032, MF-A-0055, MF-A-0092 (pending review).

**Limits and next qualification/correspondence task:** No general floating point correctness, conditioning guarantee or actual FEM model adequacy. Actual encoding, units, implementation and source evidence required.

## MF-A-0106 — Consistent singular system has a nonunique affine solution family

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S11 / S03-I/I3. **Parents:** MF-17-07, MF-01-05, MF-15-05. **Provenance:** S11-LR1 §3.2/S07; I3 hidden premise countermodel. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Linear map K over Q or R, particular u0 with Ku0=f; square singular case nontrivial kernel.

**Statement/problem and argument/evidence:** All solutions exactly u0+ker K by subtraction/addition. Singular K=[[1,1],[1,1]], f=(2,2), solutions (0,2),(1,1) have exact zero residual. det zero does not establish inconsistency; inverse-based routine SINGULAR. Nontrivial kernel implies nonunique consistent solutions. See [S11/I3-LR1](../S11-I3-LR1-software-scientific-correspondence.md) for evidence and scope.

**Proposed relations:** RELATED_TO MF-A-0031, MF-A-0032, MF-A-0038, MF-A-0055, MF-A-0105 (pending review).

**Limits and next qualification/correspondence task:** No general singular-system algorithm or claim every singular RHS is consistent; actual assumptions and consistency evidence needed.

## MF-A-0107 — Invertible linear unit-coordinate transport preserves linear-system satisfaction

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S11 / S03-I/I3. **Parents:** MF-02-06, MF-14-08, MF-17-07. **Provenance:** S11-R02 §§2–3 motivates symbol/unit correspondence; S11-LR1 §3.3/S03; own reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Declared vector coordinate roles, compatible homogeneous units and invertible diagonal conversion maps D_u,D_f, u=D_u u', f=D_f f'.

**Statement/problem and argument/evidence:** Ku=f iff D_f^−1 K D_u u'=f' by substitution and invertibility. For mm inputs (1000,2000), D_u=I/1000,D_f=I, exact check K u'−1000 f=0; ignoring scale fails. Dimensions alone not sufficient. See [S11/I3-LR1](../S11-I3-LR1-software-scientific-correspondence.md) for evidence and scope.

**Proposed relations:** RELATED_TO MF-A-0013, MF-A-0053, MF-A-0054, MF-A-0055, MF-A-0105 (pending review).

**Limits and next qualification/correspondence task:** No affine/mixed rotational DOF conversions, general unit ontology, numerical stability or scientific validity. Actual theory, binding, conversion and source correspondence remain necessary.


## S10 literature-review delta (2026-12-09)

**Revision 16:** [S10-LR1](../S10-LR1-neurosymbolic-integration.md) adds three PENDING candidates MF-A-0108..0110 (110 total), preserves previous 107 and 452 historical groups. Three R5 sources, 12 base + 12 perturbations, 22 deterministic mock proposals, one executed configuration and one paper-only probabilistic comparison. No independent qualification or engineering admission.

## MF-A-0108 — Strict finite asynchronous ascent terminates in changes but may be locally suboptimal

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S10. **Parents:** MF-32-04, MF-32-06, MF-32-15. **Provenance:** S10-R01 constraint relaxation, footnote 2 and goodness discussion; S10-LR1 §3.1. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite binary x, fixed pair potential G=sum i<j w_ij x_i x_j+sum b_i x_i, single-coordinate strictly improving moves, ties held; complete sweeps for termination criterion.

**Statement/problem and argument/evidence:** Strict increase forbids revisits, at most 2^n−1 changes. No improving coordinate at completed sweep implies coordinate-local optimum, not global. G=3xy−x−y has local 00 score0 and global 11 score1; replayed four states. See [S10-LR1](../S10-LR1-neurosymbolic-integration.md) for evidence and scope.

**Proposed relations:** RELATED_TO MF-A-0007, MF-A-0043, MF-A-0094 (pending review).

**Limits and next qualification/correspondence task:** Not continuous/asymmetric/changing-input or runtime theorem, not global penalty guarantee or hard permission. Actual ranker/solver correspondence unqualified.

## MF-A-0109 — Overlapping proof events require joint-model aggregation

**Version/date:** 1 / 2026-12-09. **Type:** Proposition. **Unit:** S10. **Parents:** MF-32-11, MF-27-13, MF-31-08. **Provenance:** S10-R03 §3 p.3; S10-LR1 §3.3 paper-only reconstruction. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite probability space; event H=A∨B from deterministic positive clauses, A,B each event, marginals 4/5,3/5; independence only if stipulated.

**Statement/problem and argument/evidence:** P(H)=P(A)+P(B)−P(A∩B); independent case 23/25, naive sum 7/5 double counts 12/25. Without independence joint bounds [2/5,3/5] give union [4/5,1]. Categorical mutually exclusive choice events are not independent in general. Exact arithmetic on paper, no solver run. See [S10-LR1](../S10-LR1-neurosymbolic-integration.md) for evidence and scope.

**Proposed relations:** RELATED_TO MF-A-0005, MF-A-0006, MF-A-0021, MF-A-0088, MF-A-0103 (pending review).

**Limits and next qualification/correspondence task:** Do not use proof multiplicity as independent evidence, or normalization as calibration. Actual probabilistic choice/event/closure mapping unqualified.

## MF-A-0110 — Probability one need not imply validity over all admissible worlds

**Version/date:** 1 / 2026-12-09. **Type:** Counterexample. **Unit:** S10. **Parents:** MF-31-08, MF-27-13, MF-17-02. **Provenance:** S10-R03 §3 success probability; S10-LR1 §3.3 scope comparison. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Finite admissible model set {w0,w1}, normalized masses (1,0); event H={w0}.

**Statement/problem and argument/evidence:** P(H)=1 but H false in admissible w1, so not universally valid. Finite full-support measure restores equivalence with truth in every world by positive mass of each countermodel. Analytical witness only. See [S10-LR1](../S10-LR1-neurosymbolic-integration.md) for evidence and scope.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0005, MF-A-0031, MF-A-0038, MF-A-0109 (pending review).

**Limits and next qualification/correspondence task:** Probability domain may exclude logical/actual states; no truth, calibration or authority inference even with full support on wrong domain.


## Revision 17 — SG01 representation foundations (2026-12-10)
One new PENDING candidate, MF-A-0111; 111 active records total. Prior 110 unchanged. [SG01-LR1](../SG01-LR1-representation-foundations.md) provides source locators, scoped reconstruction and 12/12 named fixture replay. Existing MF-A-0009,0013,0014,0015,0016,0017,0024,0038,0048,0049,0050,0051,0054,0055,0060,0062,0102 reused/refined by report, not reallocated or qualified. No engineering admission.

## MF-A-0111 — Computable canonical form and decidability of equivalence

**Version/date:** 1 / 2026-12-10. **Type:** Proposition. **Unit:** SG01 / SG08. **Provenance:** new R6 source SG-R01 Woods BBN 3072 (1975) §III.2 printed pp.16–20, PDF pp.20–24; [SG01-LR1 §5](../SG01-LR1-representation-foundations.md); our computability reconstruction, not quoted source theorem. **Parents:** no new historical PE group; related prior atomic candidates below. **Disposition:** PENDING; reviewer unassigned; work QUEUED; engineering admission NONE.

**Setting/assumptions:** Nonempty effectively enumerable language L of finite strings with decidable syntactic equality, fixed total enumeration in the sense that all members are eventually enumerated (finite enumeration may halt; repetitions allowed), equivalence relation E⊆L×L. All algorithms are on promised inputs in L, not a recognizer for arbitrary strings. A canonicalizer is total computable c:L→L such that c(x) E x and c(x)=c(y) iff x E y.

**Statement:** Such c exists iff E is decidable on promised pairs in L. Necessity: compute and compare c(x),c(y). Sufficiency: enumerate L from the beginning and return first element z with z E x, using decision procedure; termination because x eventually appears. Equivalent inputs have same set of equivalent elements and same earliest enumeration index. If c(x)=c(y), transitivity/symmetry and representative property give x E y. No polynomial-time claim.

**Argument/evidence:** Elementary analytic reconstruction; F12 separately demonstrates fixed two-variable Boolean truth-vector equality versus directional entailment, not a test of the general computability theorem. Woods discusses nonexistence of effective canonical form for certain formal systems; English paraphrase undecidability not established here. Sowa §5.2 p222 explains logical translation need not preserve syntactic details. No independent proof review.

**Proposed relations:** RELATED_TO MF-A-0009 (fiber criterion), MF-A-0004, MF-A-0055, MF-A-0060, MF-A-0062; no asserted REQUIRES edge among active records, external computability definitions and enumeration/equality hypotheses must be reviewed.

**Limits and next qualification/correspondence task:** No global semantic canonicalizer or identity merge. Qualify proof, choose exact equivalence domain, decide whether needed operation is equality, directional entailment, record normalization, or occurrence-aware correspondence. Establish actual computability/termination separately for selected implementation. Broader equivalence and canonicalization MRB-010/MRB-001, not silently admitted.


# R6-SG reconciliation — 2026-12-11 (append-only)

**Revision delta:** 111 prior atomic records preserved; 18 new PENDING scoped candidates MF-A-0112–0129 (14 SG02/SG-R03, four Alpha), 129 active atomic records. All 452 historical PE groups unchanged. All 21 book and 21 Alpha local keys routed, not renumbered one-for-one. [Crosswalk](../R6-SG-pre-SG04-reconciliation.md). Proposed relations not qualified premises; no independent qualification or engineering admission.

## MF-A-0112 — Finite conjunctive-type antichain order and compatible meet

**Version/date:** 1 / 2026-12-11. **Type:** Proposition. **Unit:** SG02/05. **Provenance:** SG-R03 Ch.3 Defs.3.1–3.5, Props.3.1–3.3; SG02-P2-C5 (LR2 §3.1), SG-R03 P1 §3.4. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite primitive type poset with greatest T; nonempty antichains A,B encode conjunctions; Up(A)={t:∃a∈A,a≤t}; A≤B iff Up(B)⊆Up(A). Bans form downward-closed set; marker compatibility separate.

**Statement/problem:** Before bans meet=min(A∪B), join=min(Up(A)∩Up(B)); both nonempty since T common. In admitted subposet meet exists when allowed; if banned no allowed lower bound. Pairwise compatibility need not imply joint compatibility.

**Argument/evidence:** Finite upward sets have unique minimal generators; reverse inclusion gives union/intersection as meet/join. SG02 LR2 triple ban and P1 conjunctive-label fixtures. Common primitive subtype need not denote intersection.

**Proposed relations:** RELATED_TO MF-A-0004, MF-A-0055, MF-A-0050, MF-A-0051.

**Limits and next qualification/correspondence task:** Review bans/marker order, empty cases, actual label normalization. Syntactic incompatibility is not logical disjointness.

## MF-A-0113 — Coreference class maps correspond to normalized BG homomorphisms

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (source theorem candidate). **Unit:** SG02/04/05. **Provenance:** SG-R03 Defs.3.19–3.21, Props.3.5–3.8, Thm.3.1, Prop.4.1; SG02-P1-C2, SG-R03 P1 §3.4. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Admissible finite SGs, same vocabulary, compatible concept partitions and GLB class labels, same named marker must share class; relation occurrences/numbered incidences retained.

**Statement/problem:** Coref-homomorphisms G→H (class and relation maps) biject with ordinary homomorphisms norm(G)→norm(H). Fixed-model entity-oriented satisfaction assignments factor through class quotient. Not a bijection of arbitrary occurrence maps.

**Argument/evidence:** Identify normal concepts with classes; GLB order gives label check; relation incidences descend/ascend. P1 nonnormal target and conjunctive types, SG02 F07. Preserve occurrence map; distinct classes do not imply different denotations.

**Proposed relations:** REQUIRES MF-A-0112 for conjunctive type labels; RELATED_TO MF-A-0015, MF-A-0004, MF-A-0055, MF-A-0056, MF-A-0060, MF-A-0062.

**Limits and next qualification/correspondence task:** Recheck Prop.4.1, marker semantics, arbitrary arities and exact witness lift. No generic quotient path reflection or UNA.

## MF-A-0114 — Canonical-model entailment and countermodel duality for positive SGs

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (source theorem candidate). **Unit:** SG02/05. **Provenance:** SG-R03 Defs.4.1,4.5–4.7, Lemmas4.1–4.2, Thms.4.1–4.3; SG02-P1-C3, SG-R03 P1 §3.5. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Same admissible vocabulary, positive existential conjunctive function-free Φ semantics with order implications, normal target, no extra UNA/disjointness/universal-top axioms, negation or rules. Canonical domain C_H∪{z}, absent markers at z, type and relation interpretations upward-closed under vocabulary.

**Statement/problem:** Coref-hom(Q,H) exists iff H entails Q in specified SG semantics; equivalently hom(Q,norm(H)). If no map exists canonical model of norm(H) satisfies H and fails Q. Mapping Q→H, entailment H⊨Q.

**Argument/evidence:** Assignment composition proves soundness; evaluate Q in canonical model and lift relation occurrences for completeness. P1 22,801 graph pairs, 410 finite interpretations, 7,756 checked positive and 15,045 countermodel checks. Φ distinct from alternative Ψ in Thm.4.5.

**Proposed relations:** REQUIRES MF-A-0113 for nontrivial coref; RELATED_TO MF-A-0001, MF-A-0034, MF-A-0036, MF-A-0049, MF-A-0050, MF-A-0051, MF-A-0059.

**Limits and next qualification/correspondence task:** Check dummy/empty graph, unused markers, top and bans. Nonentailment not ¬Q or factual absence; bounded search not countermodel.

## MF-A-0115 — Finite BG irredundant representatives and retraction

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (source theorem with reconstruction). **Unit:** SG02/07/08. **Provenance:** SG-R03 Thm.2.1, Props.2.8–2.10, §8.1; SG02-P2-C6, SG-R03 P1/P2. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite raw BGs with typed ordered incidence; hom-equivalence by both directions; minimal equivalent subBG as irredundant representative.

**Statement/problem:** Each finite BG has irredundant representative unique up to isomorphism. If π:G→G' maps onto such subBG, α=π|G' automorphism and ρ=α^{-1}∘π fixes G'. Hom-equivalent cores not necessarily equal as occurrence records.

**Argument/evidence:** Finite minimization; noninjective endomorphism gives smaller equivalent image; finite injective endomorphism automorphic under label/slot preservation. Mutual core maps yield automorphic composites. Inverse folding correction; P3 explicit fold, no general core finder.

**Proposed relations:** RELATED_TO MF-A-0111, MF-A-0060, MF-A-0061, MF-A-0062, MF-A-0056, MF-A-0057.

**Limits and next qualification/correspondence task:** Review subBG and label definitions and proof; no efficient canonicalizer, unique original IDs, or deletion of provenance inferred.

## MF-A-0116 — Independent relation-occurrence witness fibers give weighted homomorphism counts

**Version/date:** 1 / 2026-12-11. **Type:** Proposition. **Unit:** SG02/08. **Provenance:** SG-R03 §5.1.1, §5.4.3, Thms.5.1/5.4/5.6, Prop.7.5; SG02-P1-C1, LR2 §4.6; SG-R03 P2 §2.1. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite normal BG query and target, label-compatible concept assignments f, ordered repeated slots, no injectivity/cross-relation choice constraints. W_r(f) compatible target relation occurrence images; isolated domains retained.

**Statement/problem:** N_BG=Σ_f ∏_{r∈R_Q}|W_r(f)|. BH counts f with every fiber nonempty; projected distinct answers may collapse f further. Empty product one; empty query one empty witness.

**Argument/evidence:** Partition full maps by concept f; extensions Cartesian product of independent W_r(f). SG02 F04/F10: four maps vs one projected answer; P2 two repeated source relations and three target duplicates yield nine maps. Exact set comparisons.

**Proposed relations:** SPECIALIZES MF-A-0021 to independent-product profile; RELATED_TO MF-A-0020, MF-A-0015, MF-A-0009.

**Limits and next qualification/correspondence task:** No independent-evidence count. Preserve domains, Boolean heads, assignment/occurrence/projection modes; extra constraints can destroy factorization.

## MF-A-0117 — Finite extensional filtering preserves solutions and exhaustive branching completes search

**Version/date:** 1 / 2026-12-11. **Type:** Proposition. **Unit:** SG02/08. **Provenance:** SG-R03 Defs.6.1–6.7, Props.6.1–6.7; SG02-P1-C4, LR3 §3; SG-R03 P2 §2.2. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Fixed finite domains D_i and extensional tuple tables, repeated variables unified; remove rows violating domains and values unsupported by each required table; complete search branches every remaining value.

**Statement/problem:** Pruning preserves solutions. Effective deletion decreases Σ|D_i|+Σ|T_r|, terminates. Empty required domain/table proves nonexistence; nonempty local fixed point generally insufficient. Exhaustive sound-pruning branch search complete.

**Argument/evidence:** Induct on deletions (solution supplies own support) and branches (partition remaining assignments); triangle→loop-free K2 has local support/no global map. SG02 LR3 345 checks; P2 exact set comparison 22,801 pairs and 300 seeded cases.

**Proposed relations:** RELATED_TO MF-A-0025, MF-A-0043, MF-A-0036, MF-A-0116.

**Limits and next qualification/correspondence task:** Negative replay, time/memory limits, input validation, zero-variable/empty cases, actual translation domain guards pending. Cutoff unknown.

## MF-A-0118 — Validated join-forest separator recurrence gives exact weighted counts

**Version/date:** 1 / 2026-12-11. **Type:** Proposition. **Unit:** SG02/05/08. **Provenance:** SG-R03 Def.7.2, Props.7.5,7.7–7.10; SG-R03 P2 §2.3/§5.3. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite extensional tuple tables, complete variable scopes, compatible domains; constraint forest satisfies running intersection. Isolated domains separate; row weights 1 for concept assignments or witness fiber sizes for BG.

**Statement/problem:** Child message m_j(s)=Σ_{t row of j, projection s} w_j(t)∏_{children k}m_k(t|S_jk). Sum root rows, multiply components and isolated-domain sizes. Exact counts and nonzero iff solution exists.

**Argument/evidence:** Running intersection ensures compatible conditional independent subtree choices; induct on tree. P2 22,801 acyclic small pairs, 200 generated acyclic cases; 100 cyclic refused. 64-relation chain 2^65 vs 2^129.

**Proposed relations:** REQUIRES MF-A-0116 for occurrence-weight interpretation; RELATED_TO MF-A-0117, MF-A-0021, MF-A-0025.

**Limits and next qualification/correspondence task:** Validate running intersection and all separator tuples, not just spanning tree/unary support. No general cyclic/width or distinct projected-count result; big-integer cost and output size separate.

## MF-A-0119 — Finite weak product realizes least common generalization of raw BGs

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (our reconstruction). **Unit:** SG02/07/08. **Provenance:** SG-R03 Prop.2.10, Def.8.2, Props.8.1–8.3; SG-R03 P2 §5.1. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Raw finite BGs same base vocabulary, finite type posets, marker pair has unique minimal common upper marker (equal named marker or generic); relation arity fixed; all minimal common upper labels admitted. Not normality/signature/consistency-restricted.

**Statement/problem:** P has concept for each input pair and minimal common upper label; relation for each equal-arity input pair, each minimal common upper relation label, and all ordered product-concept choices in corresponding fibers. K→P iff K→G and K→H. Weak product (existence only) gives least generalization on hom-equivalence classes. Disjoint sum dual greatest specialization; cores represent classes.

**Argument/evidence:** Coordinate projections preserve labels/slots. Given maps f,g, choose minimum upper labels below source labels, ordered argument choices supply relation images. Multiple incomparable minima need cross-fiber tuples even when pair repeats. 411 probes. Top plus binary meets alone insufficient in arbitrary infinite poset.

**Proposed relations:** REQUIRES MF-A-0115 for core corollary; RELATED_TO MF-A-0001, MF-A-0112, MF-A-0111.

**Limits and next qualification/correspondence task:** Proof raw BG only; no unique categorical factorization, silent upper-label choice, polynomial growth guarantee or extension to signature/normal SG.

## MF-A-0120 — Compatible partition alone does not certify a specified target mapping

**Version/date:** 1 / 2026-12-11. **Type:** Counterexample / source observation. **Unit:** SG02/07. **Provenance:** SG-R03 Thm.8.1(2) p.225, Prop.8.9 p.229; SG-R03 P2 §5.2. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Same BG vocabulary A<T; source one generic A, target one generic T, unique π. Alternatively source r(x,y), target r(y,x) with fixed node map and identical types.

**Statement/problem:** Induced singleton partition compatible yet π invalid: wrong label specialization or ordered incidence. Literal converse of Thm.8.1(2) needs conditions; compatibility certifies existence of suitable quotient map, not all specified maps.

**Argument/evidence:** Explicit two checked witnesses; corrected factorization needs chosen quotient labels consistent with actual image and verified injective labeled incidence map to H. Prop.8.9 converse proof also needs relation-label restriction.

**Proposed relations:** RELATED_TO MF-A-0015, MF-A-0020, MF-A-0055, MF-A-0056; REFUTES literal unrestricted source converse under stated definitions (not an existing canonical MF).

**Limits and next qualification/correspondence task:** Confirm intended theorem/errata before source correction. No claim partition theory fails or actual repository defect.

## MF-A-0121 — Nested graph homomorphism retains description owner and local assertion context

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (source theorem candidate). **Unit:** SG04/08. **Provenance:** SG-R03 Def.9.12, Thm.9.1 pp.264–265; SG-R03 P3 §2, §9. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Admissible NTGs with normal boxes, shared vocabulary and compatible cross-box coref; root-preserving tree and local maps, graph-type order and parent ownership. Φ_N predicates carry box argument; descr(parent,entity,child). Extended homomorphism internal-root match separate.

**Statement/problem:** Under source assumptions NTG hom(Q,H) iff Φ_N(V),Φ_N(H)⊨Φ_N(Q). Flattening contexts not exact: P(x,b1),Q(x,b0) with b1≠b0 need not imply P(x,b0); owner maps through parent-box local map.

**Argument/evidence:** Source theorem reported; three P3 context/ownership tests, not full NTG proof. Apparent pi_K/pi_J index slip retained.

**Proposed relations:** REQUIRES MF-A-0113 for applicable local coref representation; RELATED_TO MF-A-0017, MF-A-0024, MF-A-0062, MF-A-0114.

**Limits and next qualification/correspondence task:** No cross-context fact transfer by identity; verify actual box scope. Not Alpha cuts, modal logic or full Beta calculus.

## MF-A-0122 — Frontier-preserving existential rule step has a scoped derivation obligation

**Version/date:** 1 / 2026-12-11. **Type:** Proposition / formalization candidate. **Unit:** SG05. **Provenance:** SG-R03 Defs.10.6–10.7, Thms.10.1–10.2; SG-R03 P3 §3. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Rule ∀x,y(H(x,y)→∃z C(x,z)), frontier x; normalized positive facts. Body hom, exact frontier binding, fresh syntactic witnesses z, head and normalization maps. Fresh IDs do not assert semantic inequality.

**Statement/problem:** Add precisely conclusion glued on frontier, introducing only justified existential terms. Valid body match and rule imply existential closure of derived graph under facts+rule; compose finite steps. Forward completeness source-reported under normality; backward piece resolution separate.

**Argument/evidence:** In arbitrary model compose body assignment, choose existential values, extend assignment, normalize by coref. P3 512 transitivity instances vs Warshall, replay/idempotence. Ground empty substitution truthiness bug corrected. Not general existential checker.

**Proposed relations:** REQUIRES MF-A-0114 for selected matching/semantic correspondence; RELATED_TO MF-A-0019, MF-A-0041, MF-A-0042, MF-A-0048, MF-A-0049.

**Limits and next qualification/correspondence task:** Verify actual freshness, frontier, full head, normalization and trace; no actual source evidence fabrication or saturation from trace.

## MF-A-0123 — Finite expansion gives full-graph deduction and consistency only under declared profile

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (source theorem candidate). **Unit:** SG05/08. **Provenance:** SG-R03 Def.10.12, Props.10.5–10.10, Prop.11.9, Thm.11.8; SG-R03 P3 §4–5. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite positive BG facts/rule set; source full/irredundant construction. Finite expansion set means every F finite R-derivation reaches full irredundant F_R; FRC consistency by R-restorability.

**Statement/problem:** If finite expansion and justified F_R obtained, FR deduction reduces to query hom into F_R; FRC consistency iff (F_R,C) consistent under Prop.11.9. Sufficient not necessary for decidability. Runtime cutoff, finite proof and finite closure differ.

**Argument/evidence:** Source-reported result; P3 existential chain A(x)→∃y(s(x,y)∧A(y)) active trigger at each tested depth through 16; ground transitivity closure separate. SCC condition on query-relevant rule dependencies not import graph.

**Proposed relations:** RELATED_TO MF-A-0002, MF-A-0025, MF-A-0039, MF-A-0042, MF-A-0043, MF-A-0117, MF-A-0122.

**Limits and next qualification/correspondence task:** Verify chase variant, fullness/core, fairness, dependency edges and general undecidability; no universal termination detector, need budget/unknown and closure receipt.

## MF-A-0124 — Quantified positive constraints require core semantics, not raw occurrence obligations

**Version/date:** 1 / 2026-12-11. **Type:** Proposition / counterexample. **Unit:** SG05. **Provenance:** SG-R03 Defs.11.1,11.3, Prop.11.9; SG-R03 P3 §5. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite BG F, positive constraint trigger T⊆W, core(F) irredundant view, extensions agree on whole trigger. Negative constraints use whole forbidden pattern. Source occurrence obligations separate.

**Statement/problem:** Positive satisfaction iff every h:T→core(F) extends to W→core(F); negative satisfaction iff no W→F. Raw check may differ: F={A(a),B(b),r(a,b),A(c)} generic c foldable to a; raw trigger c lacks extension, core satisfies. Negative match existence invariant under mutual hom.

**Argument/evidence:** Explicit folding and trigger checks; negative transfer by composition. P3 256 sets and 512 quantified comparisons; no general core finder. Empty added interdiction still prohibits trigger.

**Proposed relations:** REQUIRES MF-A-0115 for core view; RELATED_TO MF-A-0050, MF-A-0052, MF-A-0053, MF-A-0054, MF-A-0123.

**Limits and next qualification/correspondence task:** Named distinct components cannot be silently merged; positive violation only in admitted complete view, not general classical negation; rule restoration/evolution separate.

## MF-A-0125 — Polarized classical deduction can lack one explicit homomorphism witness

**Version/date:** 1 / 2026-12-11. **Type:** Proposition / counterexample (source theorem candidate). **Unit:** SG05/08. **Provenance:** SG-R03 Defs.12.5–12.9, Thms.12.2,12.3,12.7; SG-R03 P3 §5, §9. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Consistent normalized PG, source vocabulary/polarity order (+r≤+s when r≤s, −s≤−r), admissible completions under exact profile. Direct witness vs completion-dependent existential witnesses.

**Statement/problem:** Classical PG deduction equivalent to hom into every completion (source Thm.12.2). r(a,b),r(b,c),P(a),¬P(c) entail ∃x,y(r(x,y)∧P(x)∧¬P(y)) by cases on P(b), but partial graph has no direct witness. Direct hom source-reported intuitionistic correspondence Thm.12.7.

**Argument/evidence:** Excluded middle on P(b) gives (b,c) or (a,b). P3 1,008 bounded fixed-domain cases completing unary p, positive r kept minimal, 628 checked countercompletions. Negative order reverses by contraposition; not missing-to-negative.

**Proposed relations:** RELATED_TO MF-A-0023, MF-A-0026, MF-A-0028, MF-A-0029, MF-A-0034, MF-A-0036, MF-A-0045, MF-A-0049, MF-A-0114.

**Limits and next qualification/correspondence task:** Recheck consistency, empty/unused markers, implicit difference/UNA and arbitrary-arity negative encodings. Pi2P source result not re-proven. No general FOL solver.

## MF-A-0126 — Alpha containment evaluation and context polarity

**Version/date:** 1 / 2026-12-11. **Type:** Proposition. **Unit:** SG03/04. **Provenance:** SG-R04 Peirce CP4.555–4.567 transcription, SEP §2.2; SG03 P1 §5/P2 §4; SG-R05 indexed extracts only. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite rooted single-parent area/cut tree, atom occurrences, fixed bivalent valuation; same-area juxtaposition conjunctive, cut negates interior, empty conjunction true; fixed context with one replacement.

**Statement/problem:** F_v(A)=∧atoms v(label)∧∧children ¬F_v(B). If U entails V locally, even depth preserves entailment U-context→V-context, odd reverses. Uninterrupted double cut preserves value; even erasure/odd insertion follow.

**Argument/evidence:** Structural induction: conjunction monotone, negation antitone. P1 218 assertions incl 192 valuation cases; P2 depth contexts and 488 checks.

**Proposed relations:** RELATED_TO MF-A-0013, MF-A-0034, MF-A-0045, MF-A-0060; RELATED_TO but not equivalent to MF-A-0121.

**Limits and next qualification/correspondence task:** Local classical propositional only, not Beta/modal/quantifier transport; exact rule profile and SG-R05 full proof review pending.

## MF-A-0127 — Endpoint entailment does not certify claimed Alpha transformation

**Version/date:** 1 / 2026-12-11. **Type:** Counterexample / formalization candidate. **Unit:** SG03/07. **Provenance:** SG03 P1 fixture12, P2 local profile SG03-ALPHA-P2-v0; Peirce CP4.565–4.567, SG-R05 §3.4.4 indexed only. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Local profile: erase even, insert odd, uninterrupted double cut, iterate same/descendant area outside copied occurrence interior; deiterate with surviving witness. Exact IDs, areas, labels and multiset signature; [A] cut.

**Statement/problem:** [P][Q]→[P][P Q] entails validly and is admissible odd insertion but not iteration using P from sibling. Endpoint entailment/truth-equivalence cannot validate named rule, exact edit frame, continuity or original goal identity.

**Argument/evidence:** ¬P∧¬Q entails ¬P∧¬(P∧Q). P1/P2 sibling-copy and wrong-shape controls; P2 two hand-built proofs and forged/spliced traces; P3 restricted separate checker.

**Proposed relations:** REQUIRES MF-A-0126 for Boolean semantics; RELATED_TO MF-A-0032, MF-A-0034, MF-A-0060, MF-A-0062, MF-A-0111, MF-A-0120.

**Limits and next qualification/correspondence task:** Verify published rule-profile correspondence, global ID lifecycle, independent checking, macros and resource limits; no full Peirce calculus claim.

## MF-A-0128 — Clause-wise native Alpha constructor proves tautological CNF endpoints

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (our construction). **Unit:** SG03/08. **Provenance:** SG03 P3 §3/§5; SG-R04 historical permissions; SG-R05 abstract/excerpts, not published proof reproduction. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite classical CNF of literal occurrences; empty conjunction true, empty clause false. Local Alpha profile MF-A-0127. Disjunction encoded by cut enclosing negated literals.

**Statement/problem:** CNF taut iff each clause contains complementary pair. For each clause construct double cut on empty group, insert one atom in odd area, iterate into inner cut, insert negated representations of remaining literals in odd area. Concatenate clauses on sheet. S=Σ_j(r_j+1) primitive steps; empty CNF zero. Ends at CNF, not original graph.

**Argument/evidence:** Noncomplementary clause admits false valuation; complementary pair tautological. Primitive construction/replay; P3 49 main + five scaling native endpoints accepted by P2 and restricted checker; bridge independently evaluated in bounded inputs.

**Proposed relations:** REQUIRES MF-A-0126, MF-A-0127; RELATED_TO MF-A-0018, MF-A-0032, MF-A-0034, MF-A-0025.

**Limits and next qualification/correspondence task:** Native back-translation and variable mappings remain open; not published CNF/Kalmár proof, minimum proof length or general efficiency.

## MF-A-0129 — Finite valuation partition certificates cover all total extensions

**Version/date:** 1 / 2026-12-11. **Type:** Proposition (our construction). **Unit:** SG03/08. **Provenance:** SG03 P3 §4/§6, valuation split experiment; SG-R05 completeness discussion contextual. [Crosswalk and exact evidence manifest](../R6-SG-pre-SG04-reconciliation.md). **Parents:** no new historical PE group; prior atomic relationships below. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Fixed finite Boolean atoms, decision tree splits only on unassigned variables and contains both branches. Leaf cylinders represent total valuations extending assignment. Independently verify leaf claims over all extensions or separately certified partial evaluator.

**Statement/problem:** Leaf cylinders partition valuations. All true leaves prove tautology; verified false total valuation refutes it. Missing branch/unjustified leaf invalid; budget exhaustion unknown. Compact certificate need not imply cheap verification.

**Argument/evidence:** Induct on splits preserving disjoint cover. P3 72 cases (49 tautologies/23 countermodels), 11 scaling runs; T_k three split nodes while exhaustive verifier checks 2^(2k+1). Deliberately raw CNF family not general superiority or native Kalmár derivation.

**Proposed relations:** RELATED_TO MF-A-0001, MF-A-0025, MF-A-0029, MF-A-0036, MF-A-0126, MF-A-0128.

**Limits and next qualification/correspondence task:** Independent coverage/partial evaluator, actual goal binding, certificate bytes/time/memory and full published construction pending.


# SG04 Beta three-pass reconciliation — 2026-12-12 (append-only)

**Revision delta:** 129 prior records preserved; seven scoped PENDING candidates MF-A-0130–0136; 136 active atomic records, 452 historical groups unchanged. [SG04 reconciliation](../SG04-three-pass-reconciliation.md). Four provisional B groups split by distinct claims, not quota. No independent qualification or engineering admission.

## MF-A-0130 — Scoped Beta compositional satisfaction and interface-preserving replacement

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (our reconstruction). **Unit:** SG04/SG08. **Provenance:** SG04 P1 LS8 A,C–E; P2 §§3–4,6; P3 §5; SG-R04 pp.530–536; SG-R06 §§4–6 (notation context, not attribution of theorem). [Crosswalk](../SG04-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite rooted area tree, pairwise fresh segment IDs X_a, ordered local predicates P_a, local joins J_a, immediate-parent crossings C_a, children b. Classical nonempty D, actual equality, function-free relational signature, no constants; root no incoming crossings. Parent environment e assigns referenced parent segments. No raw geometry claim.

**Statement/problem:** F_a=∃X_a(∧P_a∧∧J_a∧∧C_a∧∧_b ¬F_b). Direct recursive satisfaction equals FOL satisfaction for every admissible boundary assignment. Pointwise interface equivalence permits capture-free replacement in fixed enclosing contexts. Pointwise implication propagates forward at even cut depth and reverses at odd depth, for unchanged interfaces and surrounding binders. Adding a local conjunct strengthens the local formula. Consistent fresh renaming and same-block permutation preserve satisfaction.

**Argument/evidence:** Induct on area height: existential assignments and local ordered atoms/equalities coincide, then children coincide by induction. Contextual transport follows from monotonicity of existential closure and conjunction and antitonicity of negation. P1 11,386 graph/model evaluations, 27,108 checks; P2 4,802 open-boundary cases; P3 historical trace. Shared validator and semantics, not mechanized proof. Retain P1 shared/separate/distinct witness, mixed quantifier and four-scope countermodels.

**Proposed relations:** RELATED_TO MF-A-0011, MF-A-0013, MF-A-0015, MF-A-0048, MF-A-0062, MF-A-0126, MF-A-0121. Extends Alpha polarity argument with explicit binding, not equivalence to positive NTG.

**Limits and next qualification/correspondence task:** Check grammar, interface and capture transport for actual adapters. Open-interface equivalence stronger than agreement in one closed context. No full native topology, modal/province semantics, general validity decision or complete calculus.

## MF-A-0131 — Area-local equality components admit anchor-preserving elimination

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (our reconstruction). **Unit:** SG04/SG08. **Provenance:** SG04 P1 LS8 B, P2 §§4–5; SG-R04 pp.530–531; SG-R06 §4/note13 contextual. [Crosswalk](../SG04-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** MF-A-0130 grammar. For fixed e, partition X_a by local equality joins. A_K is set of distinct original parent segment IDs attached to component K. Choose local retained existential representative r_K when A_K empty; otherwise choose r_K in A_K. Transport descendant references capture-free; do not impose new parent equality.

**Statement/problem:** Substitute component representatives, eliminate redundant binders/joins/crossings, retain anchored component guard ∧_{x∈A_K\{r_K}}(r_K=x) inside area a. Reduced open formula pointwise equivalent; for fixed e, local satisfying assignments biject to satisfying assignments of retained unanchored representatives, conditional on residual guards. Not an occurrence bijection. Dropping or hoisting multi-anchor guard is unsound.

**Argument/evidence:** Chains force common value; zero anchors retain choice, one fixes value, many require agreement. Restrict/extend assignments by representative; recurse on child interfaces. Countermodel D={0,1},P={0},Q={1}: ∃x,y(P(x)∧Q(y)∧¬∃u,v(u=x∧v=y∧u=v)) true, global x=y merge false. P2 4,802 cases checked generated AST; P1/P2 equality fixtures.

**Proposed relations:** REQUIRES MF-A-0130; RELATED_TO MF-A-0051, MF-A-0055, MF-A-0056, MF-A-0059, MF-A-0113. QUALIFIES transfer of positive quotient to negative contexts, not refutation of MF-A-0113.

**Limits and next qualification/correspondence task:** Preserve original graph and class/anchor/guard/binding receipt. Independent receipt checker, generalized boundary grammar, arbitrary inputs and backend correspondence pending. Distinct handles not inequality.

## MF-A-0132 — Single-anchor intermediate area permits capture-free double-cut promotion

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (sufficient rule, our reconstruction). **Unit:** SG04/SG07. **Provenance:** SG-R04 p.538; SG04 P2 §5, P3 §§4–5 Fig.20→21. [Crosswalk](../SG04-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Parent p has cut child m with exactly one child i; m has no spots. Each m local component has exactly one distinct original parent anchor. MF-A-0130 grammar, fresh surviving/promoted IDs and capture-free transport; preserve unrelated parent conjuncts and descendants.

**Statement/problem:** Eliminate intermediate components, convert inner crossings to local equalities with transported anchors, promote inner binders/spots/joins into p and reparent descendants with correct bindings. Pointwise equivalence in both even and odd enclosing contexts. Conditions sufficient, not necessary.

**Argument/evidence:** MF-A-0131 reduces T_m(e) to ¬T_i under uniquely fixed middle values; no residual guards. Double negation cancels; fresh inner binders absent from other conjuncts permit A∧∃y B ≡ ∃y(A∧B). Unanchored middle yields ¬∃u¬P(u)=∀u P(u), not ∃u P(u); multi-anchor yields ¬∃u(u=x∧u=y∧¬H(u)) ≡ x≠y∨H(x). P2 five admitted/five refused; P3 historical collapse and wrong-peg rejection.

**Proposed relations:** REQUIRES MF-A-0130, MF-A-0131; RELATED_TO MF-A-0048, MF-A-0126, MF-A-0127, MF-A-0062.

**Limits and next qualification/correspondence task:** Not full native permission, inverse constructor or necessary condition. Refusing an equivalent unsupported edit does not disprove semantics. Exact geometry and independent checker pending.

## MF-A-0133 — Closed-cut iteration preserves Beta semantics with fresh exact copy

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (sufficient rule, our reconstruction). **Unit:** SG04/SG07. **Provenance:** SG-R04 p.536, Figs.15–16 pp.542–544; SG04 P3 §§4–5 iterate_closed_cut. [Crosswalk](../SG04-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** MF-A-0130 grammar. Cut s denotes conjunct B=¬F_s in containing area a; s subtree has no incoming free crossing, B closed. Target t is a or descendant outside s subtree. Complete injective fresh row copy preserves pegs, internal equality and containment; original survives, unrelated frame unchanged.

**Statement/problem:** Adding copied cut to t preserves pointwise satisfaction of a and hence root. Shape/label matching alone is insufficient for exact copy authority.

**Argument/evidence:** B false makes a body false regardless of edit; B true makes inserted conjunct neutral for every assignment in t. Context congruence by MF-A-0130. P3 Fig.15→16, 4,680 forward and reverse checks for step; invalid self-interior, incomplete map and altered predicate rejected.

**Proposed relations:** REQUIRES MF-A-0130; RELATED_TO MF-A-0011, MF-A-0015, MF-A-0047, MF-A-0062, MF-A-0127.

**Limits and next qualification/correspondence task:** General open-subgraph copying and native ligature topology unestablished. Fresh exact map is chosen sufficient receipt condition.

## MF-A-0134 — Peg-preserving deiteration under ancestor-chain equality guards

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (sufficient rule, our reconstruction). **Unit:** SG04/SG07. **Provenance:** SG-R04 p.536, Figs.19–20 pp.542–544; SG04 P3 §5 deiterate_spot; P1 LS8 C/D, P2 §6. [Crosswalk](../SG04-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** MF-A-0130 grammar. Surviving source spot P(x_1,…,x_k) in same/ancestor area of target P(y_1,…,y_k), distinct occurrences, same symbol/arity. Each corresponding ordered peg pair connected by local equality and parent-child crossing conjuncts along that single ancestor chain. Delete target only; keep all binders, guard witnesses and other rows. No sibling guard imports.

**Statement/problem:** Deiteration preserves pointwise source-area satisfaction and enclosing contexts. Same label or unordered argument set alone insufficient.

**Argument/evidence:** For assignments with surviving source predicate false, source body already false. For source predicate true, descend chain: any false surviving equality guard makes its area's conjunctive body false independently of the edit; when all guards hold, paired peg values coincide and target predicate is true. Induct back through existential closures and cuts. Same-area case conjunction redundancy. P3 Fig.19→20, 4,680 forward/reverse evaluations; wrong binding, reverse scope and binary peg reversal refused. Binary fixture structural only.

**Proposed relations:** REQUIRES MF-A-0130; RELATED_TO MF-A-0015, MF-A-0047, MF-A-0059, MF-A-0127, MF-A-0131.

**Limits and next qualification/correspondence task:** No unconditional global equality, arbitrary open-graph deiteration or complete native calculus. Independently qualify guard-path proof and actual source/target binding witness.

## MF-A-0135 — Exact scoped proof receipts require frame, history and obligation binding

**Version/date:** 1 / 2026-12-12. **Type:** Formalization problem / conditional proposition. **Unit:** SG04/SG07/SG08. **Provenance:** SG04 P3 §§3–6, §8 B4; SG-R04 pp.535–544 historical context; our receipt policy. [Crosswalk](../SG04-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Fixed versioned typed row grammar and restricted R. State ID→row map (storage order irrelevant). Receipt pins G0,Gn and ordered (pre,rule,witness,post); exact permitted delta, well-formed states, unchanged frame and continuity. New IDs have not appeared earlier in trace under chosen history policy. Step budget separate.

**Statement/problem:** Accepted iff all declared steps reconstruct exact post with valid side conditions, chain matches both endpoints and history policy. Conditional on soundness of admitted rules, acceptance implies G0⊨Gn by transitivity. Converse not asserted. Step-local validity does not imply history policy or obligation match. Cutoff UNKNOWN_BUDGET, not refutation. Global freshness/exact endpoint policies not logically necessary for every sound calculus.

**Argument/evidence:** P3 7 exact steps, 7 storage-order checks, 30 adversarial rejections, 5 trace checks, 3 history checks, 7 cutoff checks. Semantically equivalent wrong peg rejected; otherwise valid step reusing deleted ID rejected at trace level. Historical seven-step reconstruction: strict direction countermodels steps 2,4,7. Reuse 0032 for more general justified premise transport.

**Proposed relations:** RELATED_TO MF-A-0032, MF-A-0034, MF-A-0047, MF-A-0060, MF-A-0062, MF-A-0127, MF-A-0025, MF-A-0036, MF-A-0092; conditional on soundness of selected rules, MF-A-0130–0134 for this trace.

**Limits and next qualification/correspondence task:** Independent expected-delta checker, serialization, receipt integrity, arbitrary inputs, resource/time/memory, actual proof obligation binding pending. No search completeness or production admission.

## MF-A-0136 — Positive root-only Beta quotient satisfaction equals relational model homomorphism

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (restricted bridge, our reconstruction). **Unit:** SG02/SG04/SG08. **Provenance:** SG04 P2 §6; SG-R03 Ch.3–4 related positive SG results only; P1 shared witness and ordered incidence fixtures. [Crosswalk](../SG04-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** One affirmative root with no children/cuts, existential segments X, local equality joins and ordered unary/binary predicate occurrences. Complete classical relational M over nonempty D, no constants or extra vocabulary axioms. Q carrier every local equality class including isolates, relation sets ordered quotient tuples; allow empty query and empty map.

**Statement/problem:** M satisfies graph iff relation-preserving map Q→M exists; fixed-model satisfying segment assignments biject to such maps. Duplicate atom occurrences may collapse in relation sets, no occurrence-witness count claim. Distinct from graph-to-graph entailment.

**Argument/evidence:** MF-A-0131 with no anchors reduces assignments to maps on classes. Tuple predicate truth equals relational preservation; isolated classes retain existential obligation, empty conjunction/map explicit. P1/P2 support constituent semantics; no separate general cross-compiler experiment in reconciliation.

**Proposed relations:** REQUIRES MF-A-0131; RELATED_TO MF-A-0113, MF-A-0114, MF-A-0116, MF-A-0015, MF-A-0125.

**Limits and next qualification/correspondence task:** Typed BG vocabulary/markers/coref and actual adapter transport remain MRB-010/CRB-002/004. Not complete model of extracted inventory, cuts, inequality, alternation or all-model entailment.


# SG05 and related SG-R05 reconciliation — 2026-12-12 (append-only)

**Revision delta:** 136 prior atomic records preserved; five SG05 scoped additions MF-A-0137–0141 and three separate SG-R05 source-audit additions MF-A-0142–0144; 144 active atomic candidates, 452 historical groups unchanged. [Reconciliation](../SG05-three-pass-reconciliation.md). All PENDING; no engineering admission or independent qualification. No resumed SG-R05 pass or SG06.

## MF-A-0137 — Fixed-trigger restorability is decided at the least named relational closure

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (restricted specialization). **Unit:** SG05/SG08. **Provenance:** SG-R07 §§6–7, Prop.8/11; SG-R03 Def.11.3, Prop.11.9; SG05 P1 §§5–6, P2 §4 restoration, P3 §4. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite complete declared atom universe U on fixed named individuals, additive positive range-restricted rules R, positive constraints T⇒∃z O with all trigger bindings preserved and extension values in D, negative forbidden positive conjunctions. No deletion, identity change or core folding. For G R-reachable from F, v is a specific triggered violation in G, not just a constraint ID.

**Statement/problem:** L_R(G)=L_R(F) since F⊆G⊆L_R(F). Each fixed positive trigger violation v at G is R-restorable iff the same binding has an extension in L_R(F). A negative match persists under all additions, so is never R-restorable. Every violation in every reachable state restorable iff the exact least closure satisfies all constraints. Along additive paths, final satisfaction of negative constraints implies satisfaction at every earlier state; not so for positive constraints.

**Argument/evidence:** Monotonicity and idempotence give closure invariance; fixed positive extension witnesses persist, and L is finitely reachable. If L violates a constraint, that violation cannot be restored from L; if L satisfies all, every reachable violation is restored there. Counterexample F={A(a)}, R:A→B, C:A requires B and B requires C; initial violation repaired but closure violates second. P2 1,920 restoration configurations, quantified relational and negative persistence checks. P3 initial inconsistency separate.

**Proposed relations:** SPECIALIZES MF-A-0123 within fixed named semantics; REQUIRES MF-A-0002, MF-A-0042; RELATED_TO MF-A-0043, MF-A-0052, MF-A-0124.

**Limits and next qualification/correspondence task:** No general graph-core or existential chase correspondence; closure absence not external factual absence. Constraint violation never licenses new facts. Verify exact domain, grounding, trigger extension, complete closure and separate source/consumer qualification.

## MF-A-0138 — Range-restricted positive constraint satisfaction via diagnostic closure equality

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (our restricted reconstruction). **Unit:** SG05. **Provenance:** SG05 P2 §4 diagnostic closure comparison; P3 F07; SG-R07 constraint/restoration discussion and SG-R03 Ch.11 contextual. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Same finite positive fixed U/R profile. Positive constraints K: T⇒O with Var(O)⊆Var(T), all grounded heads in U. Interpret K as grouped rules only in an explicitly non-authoritative diagnostic copy. X=L_R(F), Z=L_{R∪K}(F).

**Statement/problem:** X satisfies every constraint K iff X=Z. The difference Z\X is a diagnostic consequence of the expanded theory, not evidence that these atoms follow from R or must all be directly inserted.

**Argument/evidence:** If X satisfies K, X is closed under R∪K, so Z⊆X. Rule inclusion gives X⊆Z. Conversely equality implies K-closure. P2 1,152 F07 checks; P3 192 F07 checks. Existential extension-variable constraint A(x)⇒∃y R(x,y) cannot be compiled as universal head grounding for every y.

**Proposed relations:** REQUIRES MF-A-0042; RELATED_TO MF-A-0052, MF-A-0054, MF-A-0071, MF-A-0124, MF-A-0137.

**Limits and next qualification/correspondence task:** No negative or fresh existential-head constraints in this equivalence; no repair minimality, source fact authority, actual SHACL/SG core or automatic remediation adoption.

## MF-A-0139 — Head splitting preserves positive closure but can destroy gated evolution reachability

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample / proposition. **Unit:** SG05/SG07. **Provenance:** SG-R07 §7 range-restricted rules discussion; SG05 P1 grouped-rule discriminator, P2 §4 grouped/split and boundary, P3 F05/F12. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Fixed finite U, positive grouped rule b→h with h a finite set. Compare replacing it by rules b→{a} for each a∈h. In inference, all rules can fire additively without interim constraint gate. In evolution, each grouped action is indivisible and every admitted world is checked; distinguish raw SEC-style gate from R-saturated SREC-style gate.

**Statement/problem:** Splitting head preserves T_R and least inference closure but need not preserve admissible evolution reachability. F={C(a)}, grouped C(x)→A(x)∧B(x); C constraints A⇒B and B⇒A. Grouped action reaches valid F∪{A(a),B(a)}; either split action yields invalid intermediate state. With separate authorized inference A→B and saturated gate, evolution C→A may succeed; that is a different declared transition profile.

**Argument/evidence:** Ground union of enabled head atoms is the same before/after splitting, so fixed points coincide. Explicit two split successors each violate a constraint and grouped successor satisfies both. P1 two vs one reachable states; P2/P3 grouped/raw/saturated checks. Negative endpoint persistence separately MF-A-0137.

**Proposed relations:** RELATED_TO MF-A-0019, MF-A-0043, MF-A-0092, MF-A-0122, MF-A-0124, MF-A-0137, MF-A-0135.

**Limits and next qualification/correspondence task:** No arbitrary rule decomposition for constraint-sensitive paths, atomic database transaction guarantee, deletion or costs. Preserve action identity, complete head, constraint gate and authority. Not a confirmed repo remediation defect.

## MF-A-0140 — Saturated-state quotient preserves admissible positive RE reachability

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (our restricted reconstruction). **Unit:** SG05/SG08. **Provenance:** SG-R03 Def.11.5 p326, Props.11.9–11.10; SG-R07 §6 SREC; SG05 P2 quotient theorem, P3 §§3–4. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Fixed finite named U, fixed positive additive R and E with complete grouped head instances, closure L=L_R, constraints checked on L at initial world and every evolution boundary; inference prefixes need not each satisfy C. Raw macro F⇒_R*P⇒_E G with admitted L(F),L(G). Goal depends only on closure, not history/cost. Every finite least closure derivable.

**Statement/problem:** F~G iff L(F)=L(G). On saturated consistent X define X→Y iff enabled grounded E b⊆X, Y=L(X∪h), C(Y). For consistent L(F0), Reach_norm(L(F0))={L(G):G reachable by raw macros from F0}. Inference-only steps remain in the same class. Closure-stutters may be dropped for state reachability.

**Argument/evidence:** Forward: P⊆L(F)=X; enabled body in P enabled in X. For any H, L(P∪H)=L(L(P)∪H), by monotonicity/idempotence and closure containing P. Thus same successor closure and C. Reverse: derive X from F by finite R-prefix then apply same grounded E action. Induct along paths. P2 compares exact reachable closure-image sets across 7,680 configurations; P3 verdict agreement on same product. No arbitrary raw-state validation correspondence.

**Proposed relations:** REQUIRES MF-A-0002, MF-A-0042, MF-A-0137 for declared consistency profile; RELATED_TO MF-A-0004, MF-A-0057, MF-A-0060, MF-A-0092, MF-A-0123, MF-A-0139.

**Limits and next qualification/correspondence task:** No cost/trace/provenance/count preservation, negative bodies, history guards, deletion or varying rule set. Initial inconsistent state distinct; actual raw graph and generic core/source correspondence pending. Quotient does not grant authorization.

## MF-A-0141 — Exact positive paths and goal-free covers characterize finite saturated evolution decisions

**Version/date:** 1 / 2026-12-12. **Type:** Proposition / certificate specialization. **Unit:** SG05/SG07/SG08. **Provenance:** SG05 P3 §§4–7; MF-A-0094 general inductive cover; SG-R03 Def.11.5 and SG-R07 SREC semantics; Padon et al. (2016) DOI 10.1145/2837614.2837640 contextual only. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** MF-A-0140 fixed profile with admitted consistent X0=L(F0), positive existential conjunctive goal q on closed states, complete finite template grounding; V set of C-consistent saturated subsets of U. External obligation pins domain, signatures, F0,R,E,C,q and profile. Exact closure receipts MF-A-0042.

**Statement/problem:** Reachability iff a finite exact path receipt exists (zero steps permitted), with exact initial closure, each enabled shared binding, entire productive head delta, exact successor saturation, C at every boundary, final goal witness. Nonreachability iff there exists K⊆V containing X0, excluding q on every member, and closed under ALL admitted normalized successors (including self-loops). A cover need not equal Reach; initial inconsistency is separate. Receipt rejection or cutoff is not a reachability decision.

**Argument/evidence:** Path soundness by replay and induction; existence by choosing finite productive R traces and dropping closure stutters. Cover induction by MF-A-0094; completeness choose finite exact reachable set if goal unreachable. P3 8,361 receipts, 7,680 reference comparisons (3,128 reachable,1,384 unreachable,3,168 initially inconsistent), 39 named mutations, largest cover 64. Strict cover example extra unreachable B(b) allowed. Six independent actions yield 2^6 states, any explicit cover includes all reachable states; no symbolic-language lower bound. Digest is exact input binding, not authenticated source evidence.

**Proposed relations:** SPECIALIZES MF-A-0094 to normalized transition/profile and adds finite witness existence; REQUIRES MF-A-0042, MF-A-0140; RELATED_TO MF-A-0025, MF-A-0032, MF-A-0036, MF-A-0062, MF-A-0129, MF-A-0135.

**Limits and next qualification/correspondence task:** Do not conflate state cover with exact enumeration, optimum/cost or arbitrary FOL negation. Independently enumerate grounding and check inadmissible successors; proof of checker correctness, serialized decoder, external instance authority, full resource accounting and compact symbolic invariant language pending. Counts not independent statistical observations.

## MF-A-0142 — Cuts-only forest pruning preserves value and reversible reduction reaches Boolean normal forms

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source-based reconstruction). **Unit:** SG03/SG08; SG-R05 separate. **Provenance:** SG-R05 pp.6–9, Lemma 1, Procedure 1, Thm.1; P1 §4A/§6; SG03 MF-A-0126. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite ordered forest of nonintersecting Alpha cuts with implicit sheet conjunction, no atoms. Each node value l=1−product(child labels); leaf 0. Preterminal has at least one leaf child. Native reversible calling/deiteration of duplicate empty cuts and uninterrupted double-cut crossing allowed in all areas with exact scope.

**Statement/problem:** Pruning any preterminal subtree removes a true conjunct, preserves forest truth and surviving ancestor labels, and strictly reduces cut count. All maximal pruning orders have same terminal Boolean value (not necessarily identical forest). Separately, bottom-up reversible normalization reduces each forest to blank e if true or one empty cut c if false; each primitive step decreases cuts.

**Argument/evidence:** Recurrence: leaf child makes parent true; neutral conjunct deletion preserves surrounding value. Terminal forest has only leaves (or none). Bottom-up normalize each interior to e or c, delete duplicate leaf siblings by calling, remove a double cut with exactly one empty-cut child by crossing; normalize outer forest likewise. 2,056 ordered forests ≤8 cuts, 8,828 reversible steps, 25,883 total SG-R05 checks across obligations. Pruning itself need not be a single primitive transformation.

**Proposed relations:** REQUIRES MF-A-0126 for semantics; RELATED_TO MF-A-0127, MF-A-0111, MF-A-0135.

**Limits and next qualification/correspondence task:** Do not infer identical occurrence records or general Alpha proof search. p15 leaf label 1 contradicts recurrence; source observation, not confirmed erratum. Primitive replay independence, general macro proof and geometric correspondence remain pending.

## MF-A-0143 — Cuts-only directed entailment completeness requires a false-premise branch

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source-proof repair). **Unit:** SG03; SG-R05 separate. **Provenance:** SG-R05 Thm.2 p10; P1 §4B, §6; source theorem conclusion retained, reconstructed proof. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite cuts-only Alpha forests G,H, semantic entailment V(G)=1⇒V(H)=1; MF-A-0142 reversible normal forms, Write Odd (WO) and Double Cut removal (DC−). No variables.

**Statement/problem:** If G⊨H then G⊢H. If G true, H true and reversible reductions through e suffice. If G false, reduce G reversibly to c=[]; insert [H] into odd interior via WO to obtain [[H]], then DC− yields H. Reversible-only proof via e does not handle false G (e.g. []⊨e).

**Argument/evidence:** Truth-valued normal forms by MF-A-0142 and explicit two-step false-premise derivation, verified for every tested target forest in 2,056-forest suite. Distinguish source statement from reconstructed correction; no independent qualification.

**Proposed relations:** REQUIRES MF-A-0142; RELATED_TO MF-A-0001, MF-A-0034, MF-A-0126, MF-A-0127.

**Limits and next qualification/correspondence task:** No complete variable-bearing CNF or Kalmár constructor. Source proof gap is not a refutation of theorem statement or author-confirmed erratum. Actual primitive profile and native diagram correspondence pending.

## MF-A-0144 — Canonical alternating-path witness need not survive admissible Alpha erasure

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample / source observation. **Unit:** SG03/SG07; SG-R05 separate. **Provenance:** SG-R05 Thm.4 pp13–14, Lemma3 p11; SG-R05 P1 §4C and targeted fixture. [Crosswalk](../SG05-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Cuts-only single ordered tree root r depth1; two chains r→a→b→c and r→d→e→f. Leaves c,f depth4 label0, b,e label1, a,d label0, r label1. Canonical path shortest then leftmost alternating sequence. Erase Even allows deleting subtree e at depth3 within area d depth2.

**Statement/problem:** Initially canonical path r,a,b,c. After admissible deletion of e and f, d becomes leaf, r remains true, and canonical path becomes r,d, neither original nor its prefix. Thus even after correcting source initial V(G*)=0 to 1, strengthened canonical-path preservation claim fails. Semantic soundness of Erase Even does not fail.

**Argument/evidence:** Compute recurrence before/after and compare ordered path lengths. Source's sign and canonical-witness assertions separated; P1 targeted counterexample. General parity proof of soundness remains MF-A-0126.

**Proposed relations:** RELATED_TO MF-A-0126, MF-A-0127, MF-A-0142; REFUTES only the literal strengthened source canonical-path claim under stated definitions.

**Limits and next qualification/correspondence task:** Independent review of source definitions/errata and exact occurrence witness transport pending. Do not equate value preservation with stability of a chosen canonical witness, or treat as repository defect.


# SG06 term graphs three-pass reconciliation — 2026-12-12 (append-only)

**Revision delta:** 144 prior records preserved; twelve scoped PENDING candidates MF-A-0145–0156; 156 active atomic records, 452 historical groups unchanged. [SG06 reconciliation](../SG06-three-pass-reconciliation.md). Reuse existing general receipt, quotient, guard, closure and coverage records rather than duplicate. No independent qualification or engineering admission.

## MF-A-0145 — Ordered access-word labels and sharing kernels characterize rooted term-graph isomorphism

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (our reconstruction). **Unit:** SG06/SG07/SG08. **Provenance:** SG-R08 Def.3.1/3.5, Lemma3.6; SG06 P1 §§3.1,3.5, P2 §2, P3 §4. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite rooted reachable acyclic ordered first-order graph, one defining operator per vertex, fixed arity, nullary variables distinguished by their declared labels. Access word p is valid sequence of argument slots, including empty root path. K_G(p,q) iff follow_G(p)=follow_G(q).

**Statement/problem:** Root-preserving label/slot graph isomorphism iff equal access-word domains, equal labels at corresponding words and equal K kernels. Equal labels alone characterize unfolding, not structure. Multiplicity of a vertex is number of paths reaching it, not indegree. Unfolded size N(v)=1+sum_i N(child_i), counting repeated slots. n-vertex shared binary doubling chain has 2^n−1 occurrences.

**Argument/evidence:** Map vertex reached by p to vertex reached by p in H; kernel equality gives well-defined bijection, path extension gives ordered edges, root reachability covers all nodes. Converse by following slots. Size recurrence by tree recursion. P1 8,788 DAGs and 20 symbolic levels (20 vertices -> 1,048,575 occurrences); P3 wrong-sharing rejection and 1,002 main receipts using occurrence view.

**Proposed relations:** RELATED_TO MF-A-0015, MF-A-0009, MF-A-0060, MF-A-0062, MF-A-0116, MF-A-0135.

**Limits and next qualification/correspondence task:** Isomorphism ignores permitted storage renaming; not identity of source occurrences, types/contexts or denotations. No cyclic or multi-root theorem. Explicit path views may expand exponentially; compact certificates and actual adapter correspondence pending.

## MF-A-0146 — Admissible access-word congruences form the complete sharing lattice

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source theorem with reconstruction). **Unit:** SG06/SG08. **Provenance:** SG-R08 Def.3.5, Lemmas3.8–9, Thm.3.11; SG06 P1 §3.2, P2 §2, P3 §4. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Fixed finite first-order term t. E equivalence on positions P(t), p E q implies identical subterms and pi E qi for each child slot. Quotient on E classes with induced head and ordered child tuple.

**Statement/problem:** Admissible E correspond bijectively up to rooted ordered graph isomorphism to sharing variants of t. Root-slot collapse morphism G→H exists iff K_G⊆K_H and is then unique. For inclusion order meet is intersection, join equivalence closure of union; discrete and equal-subterm partitions are extremes. Plump's collapse order reverses inclusion (tree greatest). Copy inverse of proper collapse. Proper collapse factors into finitely many pair-generated congruence merges.

**Argument/evidence:** Representative independent labels and child tuples; proper subterm size strictly decreases, ensuring acyclicity. All graph vertices reachable; MF-A-0145 identifies quotient. Intersections retain constraints; equivalence chains lift along each slot, so joins retain constraints. Empty family uses extreme. Pair merges inside target kernel until reached. P2 eight lattices, 44 variants, 476 ordered pairs and 1,428 bound checks; P3 154 administrative receipts.

**Proposed relations:** REQUIRES MF-A-0145; RELATED_TO MF-A-0004, MF-A-0009, MF-A-0111, MF-A-0115, MF-A-0120.

**Limits and next qualification/correspondence task:** Not the BG hom-equivalence lattice or a quotient by algebraic equality. No claim collapse preserves arbitrary transformation behavior. Verify exact map, properness, occurrence provenance and actual graph backend; no arbitrary cyclic graph extension.

## MF-A-0147 — Pure strict partial evaluation commutes with unfolding and guarded context replacement

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (restricted reconstruction). **Unit:** SG06/SG08. **Provenance:** SG06 P1 §§3.3–3.4, P3 §4; SG-R08 total-algebra setting contextual only; R5 S07 and S11. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** MF-A-0145 carrier with fixed pure deterministic strict partial algebra, single environment rho, totalized values D∪{undefined}; all operators strict in undefined. Guard is a declared subset of environments, not a sampled success flag.

**Statement/problem:** Memoized graph evaluation at v equals recursive evaluation of U_G(v), including definedness. If l,r agree as lifted denotations for every rho in guard D, simultaneous replacement of corresponding nonoverlapping occurrences preserves lifted root value in those environments under the same interpretation. In strict rational profile 0+x→x unconditional, 0*x→0 iff x defined, x/x→1 iff x defined and nonzero (for equality of lifted values). Structural match remains separate.

**Argument/evidence:** Induct on height; equal ordered lifted child values feed identical operator. Context replacement by same induction; guard algebra direct. At x=0, x/x and 0*(1/x) undefined while proposed constants defined. P1 79,092 valuation cases and 25,580 accepted applications; P3 777 arithmetic receipts and changed-valuation rebind rejection. Memoization visits each vertex once, not constant bit cost.

**Proposed relations:** SPECIALIZES MF-A-0013; RELATED_TO MF-A-0034, MF-A-0038, MF-A-0055, MF-A-0060, MF-A-0105, MF-A-0107, MF-A-0145.

**Limits and next qualification/correspondence task:** No impure, nondeterministic, floating-point, binder, units or nonstrict profile transfer. Finite valuation checks not universal guard proofs. Cache keys need interpretation/environment/context; actual scientific codec and formal proof pending.

## MF-A-0148 — One proper shared redex rewrite projects to a nonempty disjoint-occurrence term derivation

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source-based reconstruction). **Unit:** SG06/SG07. **Provenance:** SG-R08 Def.4.3–4.5, Thm.4.6 pp19–20; SG06 P1 §3.4, P2 §3, P3 §4. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Fixed finite acyclic rooted first-order ordered term graph and TRS, lhs nonvariable, rhs variables from lhs; native pattern shares repeated lhs variables (same vertex), distinct pattern variables may identify. Proper step redirects all incoming slots and root, fresh RHS operator occurrences except reused variable subgraphs, GC removes only unreachable vertices. Local arithmetic replacement may intentionally reuse zero under distinct pinned profile.

**Statement/problem:** At matched vertex v, root-access fiber P_G(v) is nonempty and prefix-free. Proper graph rewrite unfolds to simultaneous replacements at precisely P_G(v), serializable into |P_G(v)| ordinary term steps, even if endpoints equal. Exact structural receipt additionally checks post-labels and sharing kernel: all copies of the rewritten redex share the same fresh tag family, and surviving/reused vertex identity classes retained. Equal unfolding alone insufficient.

**Argument/evidence:** Prefix overlap would imply nonempty return path to v; disjoint tree replacements commute. Induct above redex positions; fresh RHS and reused bound nodes induce expected tags, GC does not change reachable unfolding. P1 25,580 parallel checks, P2 167 proper step cases, P3 1,002 main receipts including 777 arithmetic and 71 symbolic. Wrong sharing f(a)→g(a,a) rejected despite same unfolding.

**Proposed relations:** REQUIRES MF-A-0145; RELATED_TO MF-A-0047, MF-A-0057, MF-A-0092, MF-A-0127, MF-A-0135, MF-A-0139.

**Limits and next qualification/correspondence task:** Native match need not be injective; do not transfer to injective DPO without proof. One occurrence edit requires path isolation or different semantics. Exact ID/provenance frame not proved by up-to-iso receipt. General hypergraph gluing and independent mechanized verifier pending.

## MF-A-0149 — Directed term reachability corresponds to graph rewriting with both administrative directions

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source theorem with reconstruction). **Unit:** SG06/SG07/SG08. **Provenance:** SG-R08 Lemma5.1, Thm.5.2, Cor.5.3 pp25–27; SG06 P2 §3, P1 §3. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** T ordinary first-order term rewriting, P proper graph rewriting per MF-A-0148, C proper collapse, K inverse proper copy, PC=P∪C, PK=P∪K, PB=P∪C∪K; Q on unfolding-equivalence classes uses one P between representatives. Finite acyclic graph carriers, no guards.

**Statement/problem:** U(G) T* U(H) iff G PB* H, equivalently [G] Q* [H]. C/K preserve unfolding, not positive term steps. Symmetric convertibility corresponds under PC or PK individually, not general directed reachability. Native repeated variable matching may fail on unshared eq(a,a); shared duplication f(x)→g(x,x), a→b may prevent independent g(a,b) target under P.

**Argument/evidence:** Copy to tree; collapse only repeated lhs variable roots/descendants within selected term redex, no outside merges, redex one path. P then projects to single T step; copy to tree and collapse to desired target sharing. Compose. Reverse by MF-A-0148 and invariant unfolding. Symmetric closure permits both administrative directions. P2 38 term steps, 241 representative-start cases, not separately executed copy engines for each.

**Proposed relations:** REQUIRES MF-A-0146, MF-A-0148; RELATED_TO MF-A-0057, MF-A-0092, MF-A-0120, MF-A-0139, MF-A-0140.

**Limits and next qualification/correspondence task:** No arbitrary scheduler completeness, cost, step count or history correspondence; weak/strong graph-reducibility and orthogonality/linearity hypotheses source-specific. Copy/collapse loops possible. Guarded, cyclic and general DPO profiles not covered.

## MF-A-0150 — Rewrite termination transfer depends on proper and administrative relation modes

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source theorem with reconstruction). **Unit:** SG06/SG07/SG08. **Provenance:** SG-R08 Thm.6.1–6.2, Cor.6.3/6.6, §§6.2–6.3; SG06 P2 §4; Plump 1997 DOI 10.1007/BFb0029989. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Relations MF-A-0149, proper C strictly shrinks vertex count and K strictly increases it at fixed unfolded term; Q steps require one proper P. T terminates on admitted first-order terms, not just selected ground sample.

**Statement/problem:** T termination implies P, PC, PK and Q termination, not PB. PB permits alternating collapse/copy on g(a,a) even without T rules. For right-linear TRS, PC termination implies T termination. Acyclicity of each state is not termination of transition relation.

**Argument/evidence:** If infinite P-bearing steps, project to infinite positive T sequence. Otherwise C-only or K-only tail impossible by strict count decrease or increase bounded by fixed unfolded size. Right-linear tree simulation leaves tree after proper step because pre-collapse repeated variable sharing disappears or has one RHS use; infinite T lifts to PC+. RPO ground-instance test must establish groundability (1997 source assumes a constant); h(x)→h(h(x)) in signature without constants illustrates vacuity; well-precedence/wqo and exact modularity premises retained as source qualifications.

**Proposed relations:** REQUIRES MF-A-0149; RELATED_TO MF-A-0025, MF-A-0043, MF-A-0094, MF-A-0108, MF-A-0123.

**Limits and next qualification/correspondence task:** No general termination decision, arbitrary ground sampling proof, universal RPO solver or arbitrary module combination. Groundability observation not author-confirmed erratum. Finite-state closed coverage and rank proof are separate; keep UNKNOWN on incomplete resource coverage.

## MF-A-0151 — Sharing-sensitive ranks can terminate graph rewriting while term rewriting loops

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample / proposition (two specified systems). **Unit:** SG06/SG07. **Provenance:** SG-R08 Ex.6.1 p30–31 and Ex.7.3 p41; SG06 P2 §§4.2,5. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Two separate signatures and ordinary native P/PC rules, no guards or extra rules: A: F(a,b,x)→F(x,x,x), a→b. B: f(x)→g(x,x), a→b, g(a,b)→f(a). Finite acyclic graphs, standard fresh RHS/GC.

**Statement/problem:** T nonterminating in each, PC terminating. A rank tau=m+n+p (#F nodes with distinct first two children, #a, #vertices). B rank W=sum of per-vertex weights a=2, b/variable=1, f=4, g shared child=3, g distinct children=7. All admitted P/C steps strictly decrease their corresponding natural rank.

**Argument/evidence:** A term loop F(a,b,a)→F(a,a,a)→F(a,b,a); F rewrite strictly lowers m, a→b lowers n, collapse lowers p, no other component increases. B term loop f(a)→g(a,a)→g(a,b)→f(a); graph f→g 4→3, a→b 2→1, g(a,b)→f(a) 7→at most 6 including fresh a. Other parents cannot become less shared; GC only lowers rank. Collapse merges equal labels, can only lower weights of parents. P2 960 proper/408 collapse tests on 980 A DAGs; A selected 12-state/21-edge graph; B 4-state/4-edge closure, new B rank analytic, not 1,368 tests for B.

**Proposed relations:** RELATED_TO MF-A-0108, MF-A-0148, MF-A-0150, MF-A-0092.

**Limits and next qualification/correspondence task:** Specific counterexamples, not general rank synthesis or cost claims. P2 template inventory expands cumulative corpus; supplemental source experiments do not authorize deployment. Check general proof independently and actual transition implementation.

## MF-A-0152 — Collapse-enabled normal forms and relation-qualified confluence correspondence

**Version/date:** 1 / 2026-12-12. **Type:** Proposition / counterexample (source-based reconstruction). **Unit:** SG06/SG07/SG08. **Provenance:** SG-R08 Thm.7.1, Lemma7.2, Thm.7.3, Cor.7.4, Ex.7.5, Thm.7.12; SG06 P2 §5. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Relations and carrier MF-A-0149. Normalizing means every state has some normal form. Unique normal forms means convertible normal forms identical (up to graph iso or term equality respectively).

**Statement/problem:** NF_PC(G) iff fully collapsed G and NF_T(U(G)). PC unique normal forms iff T unique normal forms. PC confluent implies T confluent; if PC normalizing, converse holds. T convergent implies PC convergent. PB confluence iff Q confluence iff T confluence. Plain P strict confluence can fail even for convergent T: f(x)→g(x,x), f(a)→g(a,a) produce different shared/unshared irreducible graphs from f(a).

**Argument/evidence:** Fully collapsed makes repeated equal subterms same vertex so any T redex matches; converse by proper simulation. Convertible normal forms correspond via symmetric reachability and unique full collapse. Church–Rosser via conversion proves PC→T; normalizing plus uniqueness joins both branches; PB/Q by directed correspondence. Counterexample term interpretation I(a)=1,I(g(s,t))=I(s)+I(t)+1,I(f(s))=2I(s)+2 decreases; unique recursive f-free NF map. Both P endpoints irreducible yet C joins. P2 tested fork and join; general critical-pair results source-reported.

**Proposed relations:** REQUIRES MF-A-0146, MF-A-0149, MF-A-0150; RELATED_TO MF-A-0060, MF-A-0120, MF-A-0139.

**Limits and next qualification/correspondence task:** Strict graph and modulo-bisimilarity confluence distinct. Unique NF without normalization insufficient. Newman requires termination. Finite TRS with PC termination admits source critical-pair decision, not unrestricted terminating graph transformation; exact overlap/modularity proof pending, no SG07 claim.

## MF-A-0153 — Simultaneous graph substitution commutes with finite unfolding without fixing sharing

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source-based reconstruction). **Unit:** SG06/SG08. **Provenance:** SG-R08 Def.8.1 p46; SG06 P3 §2. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite first-order acyclic graph G; simultaneous graph substitution alpha replaces each source variable vertex by separate copy of its range graph, identified at that vertex. A shared variable vertex receives one copy, distinct vertices with same variable name receive separate copies. Unmapped variable unchanged; finite acyclic ranges; no recursive application inside image.

**Statement/problem:** U(G alpha)=U(G) alpha_term. Distinct graph substitutions with same unfolded term substitution can yield different sharing; substitution composition induces ordinary term substitution composition in application order, not necessarily identical graph records.

**Argument/evidence:** Induct on source vertex height: variable case unfolds to assigned range term; compound by ordered child induction. Simultaneous application and renaming preserve scope for binder-free language. P3 selected singleton substitutions, tree-valued ranges and composed two-step example; full graph range generality source-defined, not tested.

**Proposed relations:** REQUIRES MF-A-0145; RELATED_TO MF-A-0047, MF-A-0048, MF-A-0018, MF-A-0062, MF-A-0146.

**Limits and next qualification/correspondence task:** Source excludes identity substitution pairs, not every self-containing image; finite-term unification occurs check is separate. No binders, capture or arbitrary multi-node substitution codec, complete history/freshness or provenance verification.

## MF-A-0154 — Finite syntactic unification requires factorization, not merely equality after substitution

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (standard theorem reconstruction). **Unit:** SG06/SG08. **Provenance:** SG-R08 Def.8.2 and Thm.8.3 context; SG06 P3 §2 and F05/F06. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite free first-order terms over fixed arities, finite equation set, simultaneous substitutions; relevant variables V. MGU sigma means unifier and every unifier tau factors as sigma rho on V.

**Statement/problem:** Equation deletion, equal-head decomposition, unequal-head rejection, and variable elimination x=t with x not in t preserve unifier factorization through accumulated substitution. Occurs equation x=f(...x...) has no finite syntactic unifier. Solved form provides MGU; two-way factorization of a submitted unifier and reference MGU establishes equal generality on V. Ground instance unifier can be strictly less general.

**Argument/evidence:** Decomposition equivalent by free constructor equality; every unifier of x=t factors through binding, remaining equations transformed; orient variables and eliminate, lexicographic unsolved-variable count then equation constructor size decreases (orientation handled once per equation). Occurs failure by strict finite size. P3 144 ordered pairs, 60 unifiable, 4,113 bounded ground factor checks; reference algorithm shared with checker, no second independent unifier. g(x,x)=g(y,z) ground all=a not MGU.

**Proposed relations:** RELATED_TO MF-A-0047, MF-A-0048, MF-A-0117, MF-A-0153.

**Limits and next qualification/correspondence task:** Standard syntactic theorem, not new discovery or arbitrary equational unification. Bounded factor checks do not prove completeness. No rational-tree/cyclic, typed, AC, binder or arbitrary guard unification. Independent solver and formal checker pending.

## MF-A-0155 — Successful finite term-graph narrowing establishes an equational solution by composed substitution

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source soundness reconstruction). **Unit:** SG06/SG08. **Provenance:** SG-R08 Def.8.2/Thm.8.3, Fig21; SG06 P3 §2; Habel–Plump 1999 companion DOI 10.1007/3-540-48483-3_11. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite first-order unguarded TRS with fresh rule variants, distinguished outer equality-test eq and true (not elsewhere ordinary rules). Source narrowing chooses nonvariable redex set U, graph substitution induces MGU of its unfolded subterms and lhs; collapse redex preimage exactly transported U; proper rewrite. Prototype singleton U, finite tree ranges.

**Statement/problem:** For each step G→H with induced alpha, U(G) alpha T+ U(H). Along finite successful path to true, compose substitutions in application order and restrict to original goal variables, obtaining sides convertible under R. Does not imply uniqueness, completeness or interpreted truth absent sound equational rules.

**Argument/evidence:** Use MF-A-0153, collapse invariance and MF-A-0148; ordinary unguarded rewriting stable under subsequent substitutions, so lift earlier steps through later substitutions. Distinguished equality rule implies instantiated sides joinable. P3 selected direct and two-step successful narrowing, explicit fresh variant rename and composed solution; checks whole singleton preimage and MGU. Source Figure21 six steps source-reported, not executed.

**Proposed relations:** REQUIRES MF-A-0146, MF-A-0148, MF-A-0153, MF-A-0154; RELATED_TO MF-A-0032, MF-A-0047, MF-A-0135.

**Limits and next qualification/correspondence task:** General lifting/completeness not reconstructed; multiple U, shared ranges, history freshness, full serialized composed trace and independent verification pending. No general arithmetic/conditional equation solver. Guard transport through substitutions separate.

## MF-A-0156 — Forced maximal collapsing can defeat narrowing completeness despite normalization and confluence

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample / source qualification. **Unit:** SG06/SG08. **Provenance:** SG-R08 Ex.8.4 Fig24, Thms.8.3/8.6/8.8; SG06 P3 §3; Habel–Plump 1999 §§4–7. [Crosswalk](../SG06-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Base signature g binary, a,b constants, variables, rules g(x,y)→g(a,a), a→b, g(a,b)→b; ordinary equality goal, fresh RHS constants distinct before collapse. Maximal collapse before every proper rewrite; compare unrestricted PC.

**Statement/problem:** Unrestricted PC normalizing/confluent in base profile, yet maximal strategy cannot solve ground g(a,a)=?b. Source sufficient completeness: unrestricted/minimal narrowing with PC normalization+confluence; maximal with PC termination+confluence. Generality of solution modulo R, not merely syntactic factorization. Basic strategy tracks allowed descendants, not simply innermost matching; companion gives qualified stronger conditions.

**Argument/evidence:** Unrestricted rewrite one a then g(a,b)→b. Forced collapse merges the a nodes before rewrite, so both change to b, reset creates a copies collapsed again; no g(a,b). For normalization choose reset with distinct fresh a then one rewrite; variables unchanged, a→b. N(g(s,t))=b,N(a)=N(b)=b,N(x)=x; every rule preserves N, normal forms fix N, unique fully collapsed representative yields PC confluence. Analytic counterexample only, no executable inventory added. Source basic/minimal-basic completeness under innermost normalization+confluence, right-linear tree-start variant, maximal-basic under termination+confluence remain source-reported.

**Proposed relations:** REQUIRES MF-A-0149, MF-A-0152, MF-A-0155; RELATED_TO MF-A-0057, MF-A-0060, MF-A-0139, MF-A-0150.

**Limits and next qualification/correspondence task:** Sufficient not necessary strategy conditions. No arbitrary maximal sharing optimization, minimal cost guarantee, lifting/strategy completeness proof, basic-node tracker or complete search. Companion visual collation incomplete; no author-confirmed erratum to survey.


# SG07 graph transformation three-pass reconciliation — 2026-12-12 (append-only)

**Revision delta:** 156 prior atomic records preserved, twelve scoped PENDING candidates MF-A-0157–0168, 168 total; 452 historical groups unchanged. [SG07 reconciliation](../SG07-three-pass-reconciliation.md). Existing occurrence, quotient, proof-receipt, coverage and authorization records reused. No independent qualification or engineering admission.

## MF-A-0157 — Sorted interface quotient realizes the graph pushout

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source-based reconstruction). **Unit:** SG07/SG08. **Provenance:** SG-R09 Defs.1–3 pp85–87, Prop.2 p99; SG07 P1 §2.1, P3 §2. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite directed edge-labelled multigraphs G=(V,E,s,t,l), separate vertex and edge carriers; total morphisms preserve incidence and labels. For a span K→A,K→B, not necessarily monic, tag copies by sort and side.

**Statement/problem:** Disjoint union of A and B modulo the least sorted equivalences generated by corresponding K images yields a well-defined graph P with commuting canonical maps. Every compatible cocone to T factors through a unique graph morphism P→T. For a given commuting candidate cocone, it is a pushout iff the induced map from this quotient is bijective in each sort. Commutation alone is insufficient.

**Argument/evidence:** A generating edge identification entails both corresponding endpoint identifications and equal labels; these persist along equivalence chains. Define factor on class representatives using compatible cocone; well-definedness, morphism property and uniqueness follow. P1 independently checks two quotient squares on 5,493 admitted applications; also 256 selected compatible cocones in a nonmonic gluing case. Extra isolated vertex or gratuitous identifications violate exact quotient coverage. P1 edge occurrence identity and monicity route existing records, not new carrier theorem.

**Proposed relations:** RELATED_TO MF-A-0004, MF-A-0009, MF-A-0015, MF-A-0016, MF-A-0020, MF-A-0119, MF-A-0120.

**Limits and next qualification/correspondence task:** Pushout is unique up to canonical iso, not persistent ID equality. No arbitrary nonmonic pushout complement, attributed category or semantic inference. Qualify construction independently and actual adapter morphism correspondence.

## MF-A-0158 — Monic fixed-match DPO has exact deletion context and interface-preserving replacement

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source specialization). **Unit:** SG07/SG08. **Provenance:** SG-R09 Defs.4–5 p88, Prop.1 pp89–90, Figs.1–3; SG07 P1 §§2.2–2.3, P3 §2. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite labelled directed multigraph as MF-A-0157, rule span with both legs injective renamed to inclusions K⊆L,R, injective match m:L→G. D_V=m(V_L\V_K), D_E=m(E_L\E_K).

**Statement/problem:** Complement exists iff every edge incident to D_V is in D_E. Context C=G\D (sorted); left pushout is union of m(L) and C with intersection m(K). Right pushout attaches a disjoint fresh R\K to C at the interface, retaining every context edge row. Fixed match determines complement/result up to iso over the context. Count deltas are necessary, not sufficient. Reverse span with co-match permits structural recovery up to iso, not historical restoration. General noninjective match requires each fiber containing an obsolete element to be singleton; monic profile satisfies this automatically.

**Argument/evidence:** Necessity by incidence closure of context; sufficiency by exact union/intersection, MF-A-0157. Monic left and match force precisely retained elements and no other identifications. Right monic leg preserves C. P1 7,184 match instances, 5,493 admitted/1,691 dangling refusals and 5,493 checks per square; P3 independently reconstructs 5,493 single receipts for four fixed templates. Inverse span analytic only; source Fig3 nonmonic left leg allows different contexts.

**Proposed relations:** REQUIRES MF-A-0157; RELATED_TO MF-A-0015, MF-A-0020, MF-A-0062, MF-A-0080, MF-A-0120, MF-A-0135, MF-A-0148.

**Limits and next qualification/correspondence task:** No deterministic choice of rule/match, arbitrary nonmonic complement, SPO cascade, attribute relabeling or authorized remediation. Current-state fresh is weaker than history fresh; graph context not logical scope; actual DPO-to-repository correspondence unqualified.

## MF-A-0159 — Evaluated RHS attributes must be constant on co-match fibers

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (source specialization). **Unit:** SG07/SG08. **Provenance:** SG-R09 Defs.7–11 pp91–94, Fig.5 p94; SG07 P1 §2.4. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Source lightweight edge-attributed directed graph model, many-sorted total algebra, distinct single-variable L-edge attribute terms, RHS/guard variables occurring on L. Valid structural DPO and induced assignment h on matched variables. Label-preserving co-match n:R→H; sort-compatible output values.

**Statement/problem:** With source RHS precedence on output edges in image n, well-defined output attribute assignment on image n exists iff for each pair e1,e2 with n(e1)=n(e2), evaluated RHS values h(att_R(e1)),h(att_R(e2)) agree. Extend with retained attributes outside co-match image. Guard truth is separate. If evaluation is partial, require defined RHS and guard and explicit domain conditions; not source total-algebra theorem without extension.

**Argument/evidence:** Factorization through co-match edge image (MF-A-0009). Necessity and sufficiency by unique values on fibers; retained edges outside image carry inherited values. Fig5 nonmonic example x=y=1 induces sum 2 vs product 1 on one output edge, invalid despite guard. Analytic source examination only; no attributed executable rule.

**Proposed relations:** SPECIALIZES MF-A-0004 and MF-A-0009; RELATED_TO MF-A-0013, MF-A-0038, MF-A-0055, MF-A-0147, MF-A-0158.

**Limits and next qualification/correspondence task:** Do not conflate guard truth, consistent attribute assignment, scientific validity, or source authority. Arbitrary attribute/algebra morphisms, partial evaluation, typing and guards require qualification; no new executable template.

## MF-A-0160 — A vertex bound alone does not bound a multigraph transformation state space

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample / scoped finiteness proposition. **Unit:** SG07/SG08. **Provenance:** SG-R09 pp95–98 Fig.6; SG07 P1 §2.6, P2 §4, P3 §4. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite directed edge-labelled multigraph states, at least one A-edge with distinct endpoints; extend rule retains A and adds fresh parallel B. Unrestricted structural steps, no multiplicity guard. For sufficiency consider fixed finite vertex/edge counts and finite label and attribute domains, up to structural iso.

**Statement/problem:** Even two fixed vertices admit infinitely many pairwise nonisomorphic reachable graphs because repeated extend increases edge count. Uniform finite bounds on vertices and edges and finite structural label/attribute domains give finitely many graph iso classes. Persistent IDs and histories can still give infinitely many concrete states; any quotient must preserve the property at issue. A bounded experiment is not a proof of termination or complete reachability.

**Argument/evidence:** Repeated extend preserves A and grows |E| by one indefinitely; graphs of different edge count cannot be iso. Finite carrier sizes yield finite choices of endpoints and labels/attributes on numbered representatives. P1 eight steps on two vertices, not whole leader-election execution. Source p96 acknowledges unbounded messages; p98 fixed-process finiteness statement needs extra conditions because Fig6 creates fresh message loops. No claim about actual GROOVE grammar. AG¬twoLeaders safety, AG EF hasLeader potential, GF hasLeader recurrent liveness, not termination; eventual and recurrent election coincide on infinite paths only with persistent leader and appropriate semantics.

**Proposed relations:** RELATED_TO MF-A-0025, MF-A-0057, MF-A-0093, MF-A-0094, MF-A-0141, MF-A-0150, MF-A-0158.

**Limits and next qualification/correspondence task:** Source observation not confirmed erratum. No actual protocol replay, fairness or temporal verification, bounded quotient proof, finite-ID/history abstraction or total resource bound. Need explicit edge/attribute caps and coverage before mathematical negative verdict.

## MF-A-0161 — Mutual deletion-match disjointness yields a context-preserving DPO diamond

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (restricted Church–Rosser reconstruction). **Unit:** SG07/SG08. **Provenance:** SG07 P2 §§2–3, P3 §3; SG-R09 Prop.1 and §8 context; Söldner–Plump 2024 §4 Def4.1, DOI 10.46298/lmcs-20(4:3)2024. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Two admitted coinitial monic steps a,b on complete G as MF-A-0158, immutable labels, no attributes/NACs or resource gate. M_i=m_i(L_i), D_i=m_i(L_i\K_i), per-sort; choose mutually fresh RHS identities.

**Statement/problem:** Parallel independence iff D_a∩M_b=D_b∩M_a=∅, equivalently both matches factor through other's context. Shared preserved items allowed. The same residual matches remain applicable, and both orders yield G\(D_a∪D_b) plus the two disjoint RHS fresh fragments, up to iso fixing all original surviving vertex AND edge IDs. With disjoint event-local reservations outside prior ledger the resulting labelled ID records, final ledger and event set are literally equal; not ordered history equality. Finite pairwise-independent family extends by induction under same assumptions.

**Argument/evidence:** Disjointness preserves matches; each new edge attaches to fresh vertices or preserved K images, none in other D, so no new dangling obstruction. Both orders attach same fragments; converse requires survival through context rather than rematching. P2 23,862 pairs, 18,159 independent fixed-context diamonds, 5,703 conflicts. P3 36,318 forward/reverse two-step histories and 18,159 separately checked event-reserved diamonds. Repeated extend events at same match distinct and independent; family extension analytic only.

**Proposed relations:** REQUIRES MF-A-0158; RELATED_TO MF-A-0092, MF-A-0135, MF-A-0139, MF-A-0140, MF-A-0148.

**Limits and next qualification/correspondence task:** No concurrent threads, concurrency theorem for arbitrary rule legs, guard/semantic commutation, cost equality, transactional authority, or proof of historical ledger authenticity. Bounds may block a structurally admissible step.

## MF-A-0162 — Sequential independence requires transport in both preserved contexts

**Version/date:** 1 / 2026-12-12. **Type:** Proposition / counterexample (source-based condition). **Unit:** SG07/SG08. **Provenance:** SG07 P2 §3; Söldner–Plump 2024 §4 Def4.2, DOI 10.46298/lmcs-20(4:3)2024. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Two successive admitted monic steps G→H→J with first RHS co-match n_a:R_a→H, second match m_b:L_b→H and context inclusions C_a→H,C_b→H. Same unguarded structural profile as MF-A-0158.

**Statement/problem:** Sequential independence in this profile requires m_b to factor through first C_a→H and n_a to factor through second C_b→H. In set images, second match uses no newly introduced first-step object, and second deletion removes none of first RHS image. Failure of first is produce–use dependence; failure of second prevents transport of the first result. Distinguish from two coinitial applications and from existence of some alternative sequence.

**Argument/evidence:** Monic context maps give factorization iff image containment, including incidence. Explicit witness: subdivide A(u,v) creates A(u,w), A(w,v); replace on a new A-edge has no original match factoring through C_a. P2 targeted produce-use check; no general sequential/concurrent rule synthesizer.

**Proposed relations:** REQUIRES MF-A-0158; RELATED_TO MF-A-0092, MF-A-0139, MF-A-0161.

**Limits and next qualification/correspondence task:** Conditions for this DPO variant; do not infer general dependency from rule names, or nonexistence of every reordered path from a failed residual. Actual concurrent/transactional execution and guard transport pending.

## MF-A-0163 — Jointly covered conflict witnesses and complete fixed-snapshot pair census

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (restricted reconstruction). **Unit:** SG07/SG08. **Provenance:** SG07 P2 §4, P3 §4; SG-R09 §8 only contextual; Plump 2005/2010 strong critical pairs contextual. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Admitted coinitial monic unguarded events and fixed four templates replace, delete_source, extend, subdivide, each with L one nonloop A-edge. Complete snapshot; distinct rule-and-match keys in unordered pair census, repeated same-key event handled separately.

**Statement/problem:** Any conflicting pair restricts to O=M_a∪M_b retaining both matches, dangling admissibility and deleted-required intersection. Embedding O into larger host represents same conflict only if matches remain admitted there. For fixed four templates, distinct matched edges are independent; same matched edge gives six unordered distinct-rule conflict types. Exact snapshot census lists all admitted (rule,edge ID) keys, all distinct-key pairs and four sorted directed intersections; equality with independent census certifies coverage at this snapshot, not state-space closure or all event multiplicities.

**Argument/evidence:** O is a subgraph; removing other edges cannot worsen dangling. With distinct edges, any delete_source interference at its deleted vertex would already make that deletion inadmissible; other deletions are edge-local. All four L share the same matched edge in same-edge distinct-rule pairs, at least one removes it. P2 separately enumerated overlap forms; P3 86 numbered candidates reduce to six types, 771 serialized complete censuses, 23,862 pair classifications, 5,703 conflicts; rejects omitted/duplicate keys and false witnesses.

**Proposed relations:** REQUIRES MF-A-0158, MF-A-0161; RELATED_TO MF-A-0025, MF-A-0092, MF-A-0094, MF-A-0135, MF-A-0141.

**Limits and next qualification/correspondence task:** No general critical-pair or strong-joinability algorithm, guarded overlap completeness, all future snapshots, unbounded event multiplicities or confluence conclusion. Redundant identical deleting rule-match forks excluded from six-type count; same extend event pair tested separately. Budget cutoff UNKNOWN.

## MF-A-0164 — The fixed four-template DPO system admits a nonjoinable terminal fork

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample. **Unit:** SG07/SG08. **Provenance:** SG07 P2 §4, P3 §4. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Exactly the four unguarded structural rules from SG07 P1 §3, all L one nonloop A-edge. Host one A(u,v), u≠v, no other vertices/edges.

**Statement/problem:** Replace gives B(u,v) on two vertices; delete_source gives isolated v. Both are irreducible under full inventory and nonisomorphic. Therefore system is nonconfluent, not merely conflicting. It is also nonterminating by MF-A-0160.

**Argument/evidence:** No A-edge at either endpoint, so no rule can match; vertex counts differ. P2 and P3 executed and independently enumerated no successor keys. No need for finite-search exhaustion or global termination proof.

**Proposed relations:** REQUIRES MF-A-0158; RELATED_TO MF-A-0094, MF-A-0150, MF-A-0152, MF-A-0160, MF-A-0163.

**Limits and next qualification/correspondence task:** Specific witness, not general confluence decision. Newman requires actual termination; strong joinability of all critical pairs suffices under specialist hypotheses, not necessary in general. No general term graph theorem transfer.

## MF-A-0165 — Ordinary graph joinability can fail strong joinability through loss of persistent nodes

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample / path invariant (our reconstruction). **Unit:** SG07/SG08. **Provenance:** SG07 P3 §4; Plump 2010 Def.6/Thm.2, DOI 10.14279/tuj.eceasst.26.367. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Same four rules, initial lone A(u,v) with distinct vertices. Fork replace vs subdivide; both u,v persist immediately. Strong joining requires both persistent original nodes survive in each branch and compatible final iso tracks.

**Statement/problem:** Ordinary join exists: replace gives irreducible B(u,v); subdivide gives path u→w→v; delete_source on A(u,w) removes u; replace remaining A(w,v) gives B(w,v)≅B(u,v). No strong join exists under this inventory.

**Argument/evidence:** On subdivision branch preserving u,v, maintain simple directed u→v path length ≥2. Replace retains endpoints, extend retains path, subdivide lengthens path if used on it. Deletion of internal path node impossible because at least two distinct incident path edges would violate dangling; endpoints protected. Every persistent reduct has ≥3 vertices, cannot join irreducible two-vertex branch. Ordinary witness executed P3; impossibility is analytic invariant proof, not failed bounded search.

**Proposed relations:** REQUIRES MF-A-0158; RELATED_TO MF-A-0080, MF-A-0092, MF-A-0094, MF-A-0152, MF-A-0163, MF-A-0164.

**Limits and next qualification/correspondence task:** Strong joinability literature concerns persistent nodes; exact occurrence-edge tracking is additional policy. Failure of strong join alone does not prove nonconfluence. Coverability and confluence up to garbage are distinct sufficient/decision results with exact hypotheses; no general solver or mechanized proof.

## MF-A-0166 — Exact match-relative postcondition for surviving A-edge existence

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (restricted precondition). **Unit:** SG07/SG08. **Provenance:** SG07 P2 §5, P3 §§2–3; Habel–Pennemann 2009 §7 Def.10/Thm.9, DOI 10.1017/S0960129508007202. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Monic DPO step with exact edge frame, immutable labels; P(H) iff some edge has label A. Fixed admitted match, deleted D_E and fresh F_E. Rule-level one-step result relation S_r includes all admitted matches and outputs.

**Statement/problem:** P(H) iff (exists A in E_G\D_E) or (exists A in F_E). This is exact and weakest on admitted fixed-match domain for this postcondition. Rule-level liberal precondition WLP_r(P)(G) iff every S_r successor satisfies P; existential nonvacuity adds at least one successor for the source's nonliberal one-step WP. Existence of one safe successor alone does not establish WLP. Empty successor set satisfies WLP vacuously.

**Argument/evidence:** Edge union and unchanged label rows give equivalence. WLP/WP definitions by quantification over successor set. P2 checks 5,493 admitted applications; P3 checks 5,493 semantic admissions. No general nested graph condition construction.

**Proposed relations:** REQUIRES MF-A-0158; RELATED_TO MF-A-0032, MF-A-0034, MF-A-0037, MF-A-0038, MF-A-0052, MF-A-0053, MF-A-0147.

**Limits and next qualification/correspondence task:** One-step result/existence semantics only; not a total-correctness theorem for nondeterministic programs or arbitrary guards. Semantic evidence must match actual intended predicate; no universal preservation proof from finite valuation.

## MF-A-0167 — Structurally independent individually safe actions need not preserve an invariant in combination

**Version/date:** 1 / 2026-12-12. **Type:** Counterexample / composition qualification. **Unit:** SG07/SG08. **Provenance:** SG07 P2 §5, P3 §§2–3. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Same four-rule profile, invariant P = at least one A-edge exists. Host has two distinct parallel A edges u→v. Two coinitial replace actions on different IDs.

**Statement/problem:** Each preserves P individually from G and both structurally commute, yet the combined endpoint has only B edges and violates P. Thus P(G)∧P(a(G))∧P(b(G)) does not entail P(combined(G)). By contrast universally P-preserving admitted steps compose by induction. A negative guard on extend forbidding parallel B also destroys residual applicability, analytically, without adding a rule template.

**Argument/evidence:** Two separate deleted-required intersections empty; survivor counts 1,1 then 0, by MF-A-0166. P2 executed counterexample; P3 accepts single receipts and rejects joint trace under gate at initial and each actual boundary. For atomic batch require declared combined postcondition and separate authority; not proof of any unobserved intermediate boundary.

**Proposed relations:** REQUIRES MF-A-0161, MF-A-0166; RELATED_TO MF-A-0006, MF-A-0034, MF-A-0038, MF-A-0053, MF-A-0137, MF-A-0139, MF-A-0140, MF-A-0141.

**Limits and next qualification/correspondence task:** No arbitrary guarded/attributed independence, quantitative repair optimality, transaction semantics or permission. Explicitly distinguish structural diamond from policy-admitted diamond and local from universal invariant checks.

## MF-A-0168 — Historical no-reuse makes composed DPO tracks exact persistent-identity witnesses

**Version/date:** 1 / 2026-12-12. **Type:** Proposition (chosen receipt specialization). **Unit:** SG07/SG08. **Provenance:** SG07 P1 §2.3, P3 §§2–3,6; SG-R09 Def.5 contextual; Plump 2010 track morphism contextual. [Crosswalk](../SG07-three-pass-reconciliation.md). **Parents:** no new historical PE group. **Disposition:** PENDING; reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite sequence of exact monic steps MF-A-0158 using persistent per-sort IDs, unchanged frame rows, externally supplied prior ledger U_i including every live ID and all historical allocations. Fresh F_i disjoint U_i; U_(i+1)=U_i∪F_i. Track of direct step is partial identity on context.

**Statement/problem:** Composed tracks from G0 to Gn have domain exactly initial IDs surviving every step; under complete no-reuse ledger this equals initial IDs still present at endpoint, and tracked records unchanged. Current-state freshness alone insufficient to infer historical survival. Event reservations and valid replay do not authenticate ledger or establish target completion. TRACE contract pins profile/snapshot/ledger/gate/inventory, not separate requested goal/action plan; empty admitted trace valid.

**Argument/evidence:** Induct on steps, composition of partial identities restricts to intersection of contexts; no-reuse excludes resurrection of deleted ID. P3 rejects historical vertex/edge reuse, reordering/splicing and wrong frame; 25 named adversarial checks total across receipt contracts, 18,159 survivor-frame checks. Reuse general receipt policy MF-A-0135; new proposition is DPO track characterization, not independent hash theorem.

**Proposed relations:** REQUIRES MF-A-0158; SPECIALIZES MF-A-0135 for exact structural track; RELATED_TO MF-A-0062, MF-A-0080, MF-A-0092, MF-A-0161, MF-A-0165.

**Limits and next qualification/correspondence task:** Ledger authenticity, cross-trace event uniqueness, external occurrence correspondence, full parser/resource assurance and target binding remain separate; no restoration of original deleted objects from inverse span. No actual concurrency, history migration or production authority.

## MF-A-0169 — Exact role-labelled incidence transport of monic DPO applicability and frame

**Version/date:** 1 / 2026-12-12. **Type:** Proposition candidate (our restricted synthesis specialization). **Unit:** SG08 / SG07. **Provenance:** SG08 P1 §6.2, [SG08 P2 §§2.2–3](../supplemental-research/R6-SG/SG08/R6-SG_SG08_Pass2.md); SG-R09 Defs.1–5, Prop.1 pp85–90 as source foundations, not source-reported encoding theorem. **Parents:** no new historical PE group. **Disposition:** PENDING; independent reviewer unassigned; work QUEUED for bounded qualification; engineering admission NONE.

**Setting/assumptions:** Finite directed labelled multigraphs with separate vertex/edge IDs and immutable compatible labels/declared metadata. Exact B incidence image replaces each A edge occurrence e:u→v by tagged record r:e with ordered roles 0→t:u, 1→t:v; all term vertices including isolates retained, no extra arcs, disjoint sorts, unique slots. A monic L←K→R and monic match m; lifted B morphisms preserve sorts, labels/metadata and role numbers; coordinated fresh allocations. Rename injections to inclusions over fixed match/context. No nonmonic split/merge, arbitrary attribute update, NAC, SPO or independent extra metadata graph.

**Statement:** A monic match and its exact-image B lift correspond bijectively; a monic typed B match between exact images decodes uniquely. Dangling applicability equivalent. For admitted match, deleting direct obsolete elements and their encoded rows yields exact corresponding context; both pushout squares of the lift are exact union/intersection and result is B(H) with coordinated allocation (otherwise iso over unchanged context). Co-match/frame preserved under same maps. Converse by decoding match and context characterization; no generic category-wide preservation or arbitrary graph match claim.

**Argument/evidence:** Numbered slot uniqueness enforces incidence and determines lift and inverse. Deleted B record removes its two slots; deleted term has dangling slot iff retained A edge incident to deleted vertex. Monicity removes identification obstruction. K subgraph contains endpoints of retained edges. Exact retained union/intersection realizes left square; fresh RHS term/record/slot rows attach at same K endpoints, realizing right square by 0157/0158. P1 1032 cases, P2 same 1032 per script, 782 admitted/250 refused; P2 3378 + 4942 dependent F10 assertions including malformed frame and wrong rule/version/host controls. P2 supplemental direct producer and incidence-square checker share fixed rule inventory; not independent universal proof or generic morphism implementation.

**Proposed relations:** REQUIRES MF-A-0015, MF-A-0016, MF-A-0157, MF-A-0158; RELATED_TO MF-A-0020, MF-A-0053, MF-A-0060, MF-A-0062, MF-A-0135, MF-A-0161, MF-A-0167, MF-A-0168.

**Limits and next qualification/correspondence task:** Independently formalize the sorted category, role/metadata match policy, both square universality and exact-image inverse; qualify source/adapter mapping, full raw grammar, identity allocation and co-match/track receipts. No logical validity, guard preservation, history authenticity, concurrency, source mutation, authority, arbitrary attributes or resource guarantee. Outside proposed first S12 read-only path scope; defer unless transformation selected.
