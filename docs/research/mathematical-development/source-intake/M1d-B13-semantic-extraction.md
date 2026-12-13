# MDP-M1d-B13 — Term graph mathematics, sharing, unfolding and rewriting

2026-12-13 | Research only | Parent 5a9bca9ad059c19d3acd0db952db0157bfd2432c | Frozen main 2c308643cd677ac554170c102f4c5d2613e09b21. Stage1 read-only. No qualification, official OI or production change.

## Evidence

- M1A-M-0083: [SG06-three-pass-reconciliation.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/SG06-three-pass-reconciliation.md), 1–116 full substantive reconciliation, blob 627818cb9034d91b796a14f725f4610bff849686
- M1A-M-0181: [R6-SG_SG06_Pass1.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/supplemental-research/R6-SG/SG06/R6-SG_SG06_Pass1.md), 25–82 selected mathematical sections and experiments, blob 9f174079d5b5977cd6dd56bafdf75542fa986588
- M1A-M-0182: [R6-SG_SG06_Pass2.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/supplemental-research/R6-SG/SG06/R6-SG_SG06_Pass2.md), 5–70 selected mathematical sections; experiment summary from reconciliation, blob 8e0eeea1876c4e52a61f83dcc61e980dc12a66c4
- M1A-M-0183: [R6-SG_SG06_Pass3.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/supplemental-research/R6-SG/SG06/R6-SG_SG06_Pass3.md), 5–68 selected narrowing, receipt, codec and experimental sections, blob eb3d3582352a70ac11a5d7b6eebe21167610f344
- M1A-M-0092: [MF-formal-candidates.md](https://github.com/snoopdock/Finite_element_analysis_project/blob/2c308643cd677ac554170c102f4c5d2613e09b21/docs/research/semantic-engine/primary-examination/MF-formal-candidates.md), MF-A-0145–0156 setting, statement, relations, limits; other links existence only, blob 41ca05c7a142d17480a1e364ac36058201551842

Historical SG06 P1/P2/P3 360,438/4,216/32,453 assertions (397,107 dependent checks). P1 8,788 numbered DAGs,79,092 valuation cases,25,580 arithmetic rewrites; P2 eight lattices/44 variants/476 ordered pairs,38 term steps/241 representative-start cases,1,368 Ex6.1 rank tests, separate four-state Ex7.3 closure. P3 340 numbered DAGs,1,002 main serialized receipts (777 arithmetic,154 administrative,71 symbolic),144 unification pairs/60 unifiable/4,113 finite factor checks,22 named adversarial mutations,350 codec checks plus two valuation bindings. No fresh replay or primary reread. Numbered configurations not unique isomorphism classes; dependent counts not independent observations. Original twelve fixtures, ≤20 vertices, ≤6 rewrite templates, acyclic/pure/definedness profile. Historical P2 expanded union to nine templates; three extra treated as supplemental deviation, not approved combined TRS. No new execution or scope waiver. All21 MF and21 OI routes checked for unique keys and canonical ID existence, not qualification.

## Reuse

- MF-A-0145 — Ordered access-word labels and sharing kernels characterize rooted term-graph isomorphism: PENDING.
- MF-A-0146 — Admissible access-word congruences form the complete sharing lattice: PENDING.
- MF-A-0147 — Pure strict partial evaluation commutes with unfolding and guarded context replacement: PENDING.
- MF-A-0148 — One proper shared redex rewrite projects to a nonempty disjoint-occurrence term derivation: PENDING.
- MF-A-0149 — Directed term reachability corresponds to graph rewriting with both administrative directions: PENDING.
- MF-A-0150 — Rewrite termination transfer depends on proper and administrative relation modes: PENDING.
- MF-A-0151 — Sharing-sensitive ranks can terminate graph rewriting while term rewriting loops: PENDING.
- MF-A-0152 — Collapse-enabled normal forms and relation-qualified confluence correspondence: PENDING.
- MF-A-0153 — Simultaneous graph substitution commutes with finite unfolding without fixing sharing: PENDING.
- MF-A-0154 — Finite syntactic unification requires factorization, not merely equality after substitution: PENDING.
- MF-A-0155 — Successful finite term-graph narrowing establishes an equational solution by composed substitution: PENDING.
- MF-A-0156 — Forced maximal collapsing can defeat narrowing completeness despite normalization and confluence: PENDING.

No duplicate canonical allocation. Existing links outside 0145–0156 existence-only. Native P/C/K and strict rational guarded evaluation separate; explicit paths may be exponential despite compact graph.

## Local intake

### MDP-S-B13-01 — Access-path multiplicity by topological recurrence

Source M1A-M-0181, lines 27–29,45–47.

For a finite rooted reachable ordered DAG, set m(root)=1 and propagate m(w)+=m(v) for every ordered slot v→w in root-to-leaf topological order. Then m(w) counts root access words, by partition on the last slot. Sum_v m(v)=N(root), where N(v)=1+sum_slots N(child). Parallel slots are counted separately. A binary shared chain with n vertices realizes 2^n−1 occurrences. If max arity d≥2, every path length≤n−1 and N(root)≤(d^n−1)/(d−1), attained by the fully shared d-ary chain.

Limits: Scoped counting reconstruction. Arbitrary precision counts, not constant-time arithmetic or materialized paths. d=1 bound n; nullary-only root size1. No cyclic/multi-root extension.

Related: MF-A-0145, MF-A-0116. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-02 — Compact exact rooted ordered graph isomorphism

Source M1A-M-0183, lines 31–35.

Instead of expanding access words, start paired root traversal; maintain partial maps f and inverse g. Require equal labels and arities, enqueue corresponding ordered child slots, reject if either previously mapped node disagrees. Process each newly bound pair once. If traversal completes, reachable carriers ensure a total bijection preserving root, labels and slots; conversely an isomorphism passes. Linear number of pair/slot visits in carrier size with constant-cost map operations, not an exponential unfolding view.

Limits: New compact structural discriminator, not implementation or receipt proof for an arbitrary rewrite. Exact source occurrence IDs and context not preserved by isomorphism. Runtime depends on map and label costs.

Related: MF-A-0145, MF-A-0135, MF-A-0062. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-03 — Exact sharing lattice and independent leaf partitions

Source M1A-M-0182, lines 34–38.

For t=g(f(a),f(a)), admissible sharing partitions are discrete, merge only a leaves, or merge both f roots and therefore their a children: three. For t=h(a,...,a) with k argument slots and unique root distinct from leaves, all partitions of k leaf occurrences admissible, giving Bell number B_k. This latter family is scoped extension; in contrast arbitrary partitions of all term positions can violate downward congruence.

Limits: Fixed finite first-order term, ordered slots, no algebraic equivalence or source provenance. Bell example needs arity k in declared signature. No general lattice census claim.

Related: MF-A-0146, MF-A-0145. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-04 — Pure evaluation and context-indexed memoization

Source M1A-M-0181, lines 35–39.

For strict deterministic evaluation, memoized DAG equals unfolded recursive lifted denotation at one environment. A cache key consisting solely of node ID is not sound across environments: same variable node x evaluates differently at rho(x)=0 and rho'(x)=1. Cache validity must be restricted to one fixed semantic context or include all evaluation dependencies. Number of distinct node visits does not bound integer/rational bit complexity.

Limits: Reuse 0147. No purity assumption for arbitrary scientific operation, unit/binder, random or floating-point transfer. No actual cache implementation inspection.

Related: MF-A-0147, MF-A-0013, MF-A-0060. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-05 — Guarded rewrite local necessity versus context masking

Source M1A-M-0181, lines 35–39.

In strict lifted rational semantics 0*x→0 has equal local denotations iff x defined, x/x→1 iff x defined and nonzero. Yet root equivalence in one enclosing context does not establish local equivalence: C[t]=t/0 is undefined for every t; replacing undefined x/x at x=0 by 1 preserves this root's undefined value despite violating local guard. Universal local equality is sufficient for all admitted contexts, not necessary for every fixed context.

Limits: Scoped counterexample; do not waive declared rewrite guard on observed endpoint equality. Per-environment tests not universal guard proof.

Related: MF-A-0147, MF-A-0034, MF-A-0055, MF-A-0127. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-06 — Shared redex scope and occurrence isolation

Source M1A-M-0181, lines 41–43.

Acyclicity makes every root-access fiber prefix-free; one proper rewrite at shared node acts at all of its access words. In g(a,a) represented by one a node, a→b gives g(b,b), not g(a,b). Isolate one incoming slot by explicit copying before rewrite to obtain the latter; if the parent itself is shared, isolate the full selected access path as needed. A valid output unfolding alone does not certify exact shared redirection.

Limits: Reuse 0148/0149; exact copying profile and source occurrence receipt separate. No transfer to arbitrary injective DPO matches or edge edits.

Related: MF-A-0148, MF-A-0149, MF-A-0135. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-07 — Administrative collapse bound and copying cycles

Source M1A-M-0182, lines 40–48.

At a fixed unfolded term of N positions, every sharing representation has between 1 and N vertices. A proper collapse-only segment from n vertices has ≤n−1 moves; a copy-only segment ≤N−n moves. Both directions together admit arbitrarily long alternating paths for any term with a proper sharing pair, even with empty TRS. Quotient Q requires one proper step, including steps with equal unfolded endpoints; do not drop such steps when reasoning about termination.

Limits: Scoped finite bounds, no overall cost/step bound when proper rewriting changes N. Both directions needed for general directed simulation, not automatic termination.

Related: MF-A-0149, MF-A-0150, MF-A-0146. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-08 — Term-level versus graph-level rank witnesses

Source M1A-M-0182, lines 50–52,68.

Retain separate ranks for source Ex6.1 and Ex7.3. Ex6.1 tau=m+n+p, where m counts F nodes with unequal first two child pointers, n counts a nodes, p vertices. Ex7.3 W weights a=2,b/variables=1,f=4,g shared=3,g distinct=7. For each admitted proper/collapse step strict natural decrease implies path length at most initial rank. This proof applies only to the specified independent systems, not their union, or both-direction administrative mode.

Limits: Reuse 0151. Ex6.1 had 1368 rank tests; Ex7.3 global rank analytic, separate four-state start closure. Preserve nine-template cumulative exception; no new execution.

Related: MF-A-0151, MF-A-0150, MF-A-0108. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-09 — Ground-instance orientation and vacuous checking

Source M1A-M-0182, lines 54–58.

With signature {h:1} and no constants, there are no finite ground terms, so a condition quantified only over ground instances is vacuous. Open rule h(x)→h(h(x)) admits infinite rewriting. To transfer a ground orientation to open graphs, require a valid grounding argument and groundable signature or restrict admitted states to ground graphs. Well-quasi-order and well-founded strict part not generally identical.

Limits: Historical analytical qualification, not an extra executed rule or author-confirmed erratum. Defer exact RPO, modularity and final-edition proof review.

Related: MF-A-0150, MF-A-0151, MF-A-0123. DEFERRED_WITH_TRIGGER; PENDING.

### MDP-S-B13-10 — Strict graph confluence versus unfolding confluence

Source M1A-M-0182, lines 60–70.

For f(x)→g(x,x) and f(a)→g(a,a), from f(a) native fresh RHS gives shared versus unshared a children; both proper-normal, unequal graphs, same unfolding. Adding collapse joins that fork. Strict P confluence not implied by term confluence; PC normal form requires full collapse and term normal form. Unique convertible normal forms imply confluence only with normalization. Do not conflate P,PC,PK,PB,Q.

Limits: Reuse 0152; this fork alone does not prove global PC confluence. No general critical-pair or DPO confluence decision.

Related: MF-A-0152, MF-A-0149, MF-A-0146. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-11 — Simultaneous substitution versus recursive substitution and copying

Source M1A-M-0183, lines 13–17.

For simultaneous term substitution sigma={x↦f(x)}, applying once to x yields f(x), not an infinite expansion; applying sigma again gives f(f(x)). Finite substitution itself allows self-containing image, while solving x=f(x) by finite syntactic unification fails by size. For graph substitution, one shared x vertex gets one range copy; distinct x vertices get separate copies, so same term substitution need not preserve sharing.

Limits: Reuse 0153/0154; source excludes identity pairs, not all self-containing images. No rational trees, binders or arbitrary cyclic range.

Related: MF-A-0153, MF-A-0154. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-12 — Most-general unifier versus particular ground solution

Source M1A-M-0183, lines 17–19.

For equation f(x)=f(y), sigma={x↦y} is a unifier through which every finite syntactic solution factors on x,y. tau={x↦a,y↦a} is a unifier and factors through sigma, but sigma cannot factor through tau because a is a fixed constant. Thus equality after substitution alone is insufficient to certify most-generality. Check factorization on original relevant variables, not arbitrary introduced names.

Limits: Scoped example, free finite constructors, no unification modulo R or typed/AC/binder theory. Historical bounded factoring not independent complete oracle.

Related: MF-A-0154, MF-A-0153, MF-A-0047. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-13 — Narrowing success and composed substitution authority

Source M1A-M-0183, lines 15–29.

Composition in application order is necessary: alpha={x↦y}, beta={y↦a} yields x↦a under alpha then beta; reversal yields x↦y for x. Successful symbolic narrowing must lift earlier term steps under later substitutions, check fresh variants, exact collapse preimage and proper step, then restrict composed solution to original variables. A true endpoint does not prove unique solution, strategy completeness or interpreted equality without sound theory.

Limits: Reuse 0155; defer multi-node U, shared ranges, full serialized chain, guard stability and basic tracking. Historical singleton in-process tests only.

Related: MF-A-0155, MF-A-0153, MF-A-0154, MF-A-0135. DEFERRED_WITH_TRIGGER; PENDING.

### MDP-S-B13-14 — Forced maximal sharing and strategy completeness

Source M1A-M-0183, lines 23–29.

In source g(x,y)→g(a,a), a→b, g(a,b)→b, unrestricted PC can keep two fresh a vertices and rewrite second only, then reduce g(a,b). Forced maximal collapse before every proper step identifies the a vertices, so rewriting a changes both, and g(a,b) is inaccessible under that policy. Normalization is existence of a normalizing path, not every strategy's completeness. Retain distinction minimal enabling collapse vs minimum cost; maximal completeness requires stronger source hypotheses.

Limits: Reuse 0156. Analytic source example, not newly executed. General lifting, basic tracking and exact source companion proof remain deferred.

Related: MF-A-0156, MF-A-0152, MF-A-0155. QUEUED_FOR_M1E_M2; PENDING.

### MDP-S-B13-15 — Scientific object codec and binding-context dependence

Source M1A-M-0183, lines 41–47.

An OMR-like copy of syntax with a free X can denote different values under distinct binder environments; sharing identical XML reference IDs is not semantic identity. In selected binder-free fixed interpretation profile, ordered term graph round trip up to iso does not recover XML lexical IDs, byte serialization, source occurrences, unit/theory assumptions or proof authority. Scientific equation Ku=f yields inverse formula only under invertibility; otherwise existence iff f in image(K), uniqueness given existence iff ker(K) trivial.

Limits: Deferred typed/binder/units/multi-root codec, source occurrence sidecar and full OpenMath/OMDoc conformance. No new S11 review or FEM solve; source path-filter miss not proof of absence.

Related: MF-A-0147, MF-A-0153, MF-A-0062, MF-A-0106, MF-A-0107. DEFERRED_WITH_TRIGGER; PENDING.

### MDP-S-B13-16 — Bounded structural receipts and resource authority

Source M1A-M-0183, lines 31–39,49–67.

Expected post-state comparison must include label view and sharing kernel, reuse variable-node tags and one fresh RHS tag family per rewritten graph redex. An unfolding-only checker would accept shared/unshared outputs incorrectly. Digest binds declared input only, not authentication. Finite path-view cap may reject/return UNKNOWN for an otherwise valid compact graph; compact iso test above is not yet a replacement for full transformation receipt proof.

Limits: Defer independent compact exact transformation verifier and resource protocol, arbitrary serialized narrowing and actual backend correspondence. Historical recursion failure REJECTED is not mathematically false; no new execution.

Related: MF-A-0145, MF-A-0148, MF-A-0135, MF-A-0025. DEFERRED_WITH_TRIGGER; PENDING.

## Residuals

- M1A-M-0083 21,68–78,99,106: Exact registered SG-R08 1998 CSI-R9822 technical report, not verified identical to final 1999 chapter. Groundability/wqo caveat and companion 1999 visual/lifting gaps remain. Nine distinct executable templates vs cumulative cap six; per-pass interpretation not explicitly authorized. P2 extra three supplemental, not new approved combined TRS; no cap-compliant subset recount or retroactive waiver.
- M1A-M-0083 21,71: Historical P1 360438, P2 4216, P3 32453 dependent assertions. Ex6.1 rank tests 960 proper+408 collapse; Ex7.3 analytical rank plus four-state closure, not same rank test population.
- M1A-M-0182 54–70: Source RPO constant premise and wqo qualifications, critical-pair and modularity proofs not independently qualified; no author-confirmed erratum.
- M1A-M-0183 19–29,35–47: Source Fig21 six narrowing steps versus distinct local two-step fixture; singleton in-process verifier, no complete lifting/serialized chain, guard proof or standards-wide codec. Historical path-filter miss of S11 not evidence of absence. Full resource accounting and original occurrence identity pending.
- M1A-M-0083 108–112: SG-R09 source readiness historical only, SG07 next bounded intake; term-graph noninjective match/GC not injective DPO admission.

## Coverage

16 provisional groups,12 queued,4 deferred; G129+L129+S185=443. 103 source IDs with reading (52 full for intake,51 partial),69 unread semantic texts,51 linked evidence deferred. 106 cross-routed and239 graph residuals unchanged. SG-P05 zero unread queued texts, not exhaustive closure. All169 atomic/452 historical unchanged. Next B14 SG-P06. [Ledger](M1d-B13-semantic-items.json).
