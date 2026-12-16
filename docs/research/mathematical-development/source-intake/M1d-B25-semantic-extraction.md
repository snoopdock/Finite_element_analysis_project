# MDP-M1d-B25 — S-RES-04 primary-examination residuals (part 1)

2026-12-16 · Research-only intake · PENDING / targeted partial reading

## Scope and reproducibility

Frozen source ref `2c308643cd677ac554170c102f4c5d2613e09b21`; parent main `947f77d2f3bbae11e998336ff3b9c650b61ee388`; stage1 read-only snapshot `9da000cd1ee3e7ec7e21ff0fa4abd0d720a246ee`. Five PE records retrieved, selected passages/excerpts, headings and historical anomaly/evidence ledgers screened. **All five READ_PARTIAL**; not exhaustive source or proof-body reading, primary PDF reread or evidence replay. All 68 historical route-index rows retained exactly once. Canonical matching is candidate relatedness, not exact equivalence or completed M1e deduplication. No change to prior batches. Canonical candidate register source blob `41ca05c7a142d17480a1e364ac36058201551842`.

| Source | Frozen blob | State |
|---|---|---|
| M1A-M-0119 [PE-23-U20-disbelief-logic-complements-belief-logic.md](../../semantic-engine/primary-examination/PE-23-U20-disbelief-logic-complements-belief-logic.md) | `8de6bb3bed3fcaefbc165beaa41370e216a91a57` | READ_PARTIAL |
| M1A-M-0120 [PE-24-U18-an-essay-on-knowledge-and-belief.md](../../semantic-engine/primary-examination/PE-24-U18-an-essay-on-knowledge-and-belief.md) | `d89e59ee77eb31e50630eed2de82451ff891560e` | READ_PARTIAL |
| M1A-M-0121 [PE-25-U19-investigating-knowledge-and-opinion.md](../../semantic-engine/primary-examination/PE-25-U19-investigating-knowledge-and-opinion.md) | `a4f5b9644599770a1d7e66e6b1d42694b2fa0e96` | READ_PARTIAL |
| M1A-M-0123 [PE-27-U26-imprecision-and-representation-of-belief.md](../../semantic-engine/primary-examination/PE-27-U26-imprecision-and-representation-of-belief.md) | `74135d726c81ff70851ec13872174a7d9523efcc` | READ_PARTIAL |
| M1A-M-0124 [PE-28-U27-a-glimpse-of-truth-maintenance.md](../../semantic-engine/primary-examination/PE-28-U27-a-glimpse-of-truth-maintenance.md) | `61d55534a1d90502a9a0f5e994044905b2570425` | READ_PARTIAL |

## Cross-source contract leads

A classical bivalent truth value, a checked positive/negative evidence pair, a holder's belief/disbelief, a current justification label, a credal distribution or set, and an authorized decision are separate mathematical carriers. A full semantic evaluation under a declared model/profile checks truth or consequence; a partial profile may report bounded evidence, support coverage or uncertainty without repeating full evaluation. Neither evidence bits nor numerical confidence imply factual truth. For mixed signed constraints, nonempty B=(intersection positive truth sets) minus (union negative truth sets) supports all-model truth/falsity/open classification; B empty is inconsistent, not a certificate. In the fixed scoped positive support model, support-maintenance and decision authority remain separate: a valid counterexample or nogood can exclude a context, not select a unique repair. Nonmonotone defaults require explicit negative tests and grounded candidate semantics; no inference from failed computation.

### PE27 guard against implementing incorrect mathematics

For finite gamble constraints E_p[X_j]≥l(X_j), feasible credal set C_G≠∅, the lower natural extension is min_{p∈C_G} E_p[X]. The corrected dual seeks sup α subject to X−α≥Σ_j λ_j(X_j−l(X_j)), λ_j≥0. Printed Eq18 reverses the summand. With complementary indicators A,A^c, l(A)=l(A^c)=0, X=0 and λ_j=t, printed RHS=−t, so α=t feasible for arbitrarily large t; impossible for coherent l(0)=0. This historical correction is a qualification gate, not a solver implementation. Positive homogeneity applies only for λ≥0; negative scaling exchanges lower and upper. Preserve entire joint constraint set, strict boundaries, existence/tightness and finite LP assumptions. Neither correct natural extension nor maximality forces factual admission. Quantitative policies remain conditional; no implicit thresholds or utility selection.

## Provisional grouped routes

### MDP-S-B25-01 — Polarity, attitude and signed evidence

Distinguish belief/disbelief, absence of attitude, assertion/denial and two independently admitted support bits under exact scope.

**Limits:** Four evidence statuses are not four classical truth values; conflict across holders/context not necessarily within one scope; no negative support from absence.

**Provenance:** M1A-M-0119, selected lines 11–13; historical parent metadata MF-23-01, MF-23-02. **Related existing:** MF-A-0014, MF-A-0023, MF-A-0024, MF-A-0068. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-02 — Contrequence, falsity preservation and dual closure

In classical bivalent K, Γ⊨⁻c iff negated premises entail ¬c iff T(c)⊆∪T(Γ); countermodel all premises false and conclusion true; extensive monotone idempotent dual closure.

**Limits:** Singleton reversal only; multi-premise union not conjunction; require joint falsifiability for nonvacuous use. Historical 4,096 event cases, no replay.

**Provenance:** M1A-M-0119, selected lines 17–31; historical parent metadata MF-23-03, MF-23-04, MF-23-05, MF-23-06. **Related existing:** MF-A-0001, MF-A-0031, MF-A-0034, MF-A-0036, MF-A-0038. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-03 — Mixed-sign contexts and nonvacuous classification

B=(∩T(Γ+))\(∪T(Γ−)); classify positive/negative/open over nonempty B; empty B inconsistent. Mixed signs can justify results unavailable in either isolated polarity.

**Limits:** Not an assertion of actual truth without model authority; 434 mixed-positive and 434 mixed-negative instances historically not captured by isolated tests, not replayed.

**Provenance:** M1A-M-0119, selected lines 35–37; historical parent metadata MF-23-07, MF-23-08. **Related existing:** MF-A-0012, MF-A-0023, MF-A-0024, MF-A-0033, MF-A-0038, MF-A-0064, MF-A-0068. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-04 — Dual calculus transport and signed grounded inference

Sound/complete ordinary calculus can transport via explicit contradictory negations with signed correspondence; grouped signed rule receipts and polarity-specific countermodels.

**Limits:** Source abstract does not supply Sanz rules/proof or existential-import profile. Contraries not contradictory opposites, empty subject matters. Conditional transport not historical reconstruction; FOL OQ11 trigger unchanged.

**Provenance:** M1A-M-0119, selected lines 41–49,57–65; historical parent metadata MF-23-09, MF-23-10, MF-23-11, MF-23-12. **Related existing:** MF-A-0008, MF-A-0019, MF-A-0032, MF-A-0034, MF-A-0040, MF-A-0041, MF-A-0135. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-05 — Cognition, factivity, confidence and bounded capability

Separate truth, understanding, sufficient evidence, reasoning, judgment, evidence adequacy and confidence/report; product order not faithfully representable by one scalar if incomparable.

**Limits:** Philosophical factive definition not operational truth oracle; subjective certainty analogy not probability. Measurement impossibility overbroad; no universal scalar or psychological claim.

**Provenance:** M1A-M-0120, selected lines 23–29; historical parent metadata MF-24-01, MF-24-02, MF-24-03. **Related existing:** MF-A-0014, MF-A-0038, MF-A-0060, MF-A-0079, MF-A-0087. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-06 — Sound premises, mathematical example scope and attainability

Valid derivation can have false premise and true conclusion without explosion; distinguish actual falsity, inconsistency, proof validity and attainability of settlement.

**Limits:** PE24 pen/car inference needs linking premise; PE25 corrected example. Geometry rearrangement and arithmetic domain qualified; unproved not unattainable.

**Provenance:** M1A-M-0120, selected lines 33–37; historical parent metadata MF-24-04, MF-24-05, MF-24-06. **Related existing:** MF-A-0025, MF-A-0031, MF-A-0032, MF-A-0034, MF-A-0038. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-07 — Metaknowledge, quantifier scope and bounded self-audit

Reflexivity supports factivity, not positive introspection; transitivity sufficient for normal Kp→KKp. Existential unknown truth need not have fixed known witness.

**Limits:** Recall requirement and regress philosophical, not logical impossibility; typed limited epistemic example not unrestricted self-reference; conditional advanced modality qualification.

**Provenance:** M1A-M-0120, selected lines 41–43; historical parent metadata MF-24-07, MF-24-08. **Related existing:** MF-A-0011, MF-A-0025, MF-A-0038, MF-A-0049, MF-A-0060. **DEFERRED_WITH_TRIGGER**; PENDING.

### MDP-S-B25-08 — Provenance, dated judgment and controlled revision

Track distinct evidence origin, acquisition method, assertion event, holder/time and active policy; revisions produce new scoped judgment records.

**Limits:** Testimony neither automatically invalid nor independently corroborated; count duplication not independence. Historical achievement not current evidence authority.

**Provenance:** M1A-M-0120, selected lines 47,57–65; historical parent metadata MF-24-09, MF-24-10, MF-24-13, MF-24-14. **Related existing:** MF-A-0014, MF-A-0021, MF-A-0024, MF-A-0061, MF-A-0062, MF-A-0070, MF-A-0080, MF-A-0109. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-09 — Nonvacuous minimal support and retraction

For finite inventory, S sufficient iff nonempty compatible family entails target; for consistent active S sufficiency iff some minimal sufficient subset contained; withdrawal preserves if one such support survives.

**Limits:** Monotonic under expansion only while consistent; complete kernels required for exact absence/retraction; exponential family size possible. Historical 524,288 subset profiles, no replay.

**Provenance:** M1A-M-0120, selected lines 51–53; historical parent metadata MF-24-11, MF-24-12. **Related existing:** MF-A-0003, MF-A-0030, MF-A-0038, MF-A-0063, MF-A-0064, MF-A-0069, MF-A-0075, MF-A-0076. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-10 — Holder/time/criterion knowledge partition and consensus

For factive K⊆B∩T, opinion O=B\K; nested grade monotonicity only under declared criterion; aggregate K and O may overlap across holders. Consensus distinct from truth.

**Limits:** PE25 conflicting credence/result partitions require explicit normalization; p32 malformed subset relation correct K*⊆T. Nonempty agent scope; factive classification not observable oracle.

**Provenance:** M1A-M-0121, selected lines 18–22,46–48; historical parent metadata MF-25-01, MF-25-02, MF-25-03, MF-25-10. **Related existing:** MF-A-0012, MF-A-0023, MF-A-0024, MF-A-0038, MF-A-0060, MF-A-0098. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-11 — Episode identity, bounded expertise and certainty trajectory

Separate historical episode, current eligibility, capability domain and limitation, assessed adequacy and signed confidence; define invariance under declared symmetry if using objectivity classification.

**Limits:** PE24 related lineage not independent corroboration. Expertise no truth guarantee, symmetry profile-relative, no statistical independence assumption.

**Provenance:** M1A-M-0121, selected lines 26–36; historical parent metadata MF-25-04, MF-25-05, MF-25-06, MF-25-07. **Related existing:** MF-A-0014, MF-A-0024, MF-A-0038, MF-A-0060, MF-A-0062, MF-A-0079. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-12 — Compositional understanding and cross-grade factivity

Preserve operators, arity, binding and semantic profile. Under nested reflexive normal modalities strict-knows-weak p entails strict p via inner factivity.

**Limits:** Same operands/order insufficient for semantic function; source personal knowledge not identical to modal profile. Nonfactive inner operator invalidates transfer.

**Provenance:** M1A-M-0121, selected lines 40–42; historical parent metadata MF-25-08, MF-25-09. **Related existing:** MF-A-0009, MF-A-0011, MF-A-0013, MF-A-0015, MF-A-0034, MF-A-0060. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-13 — Corrected premise example and scoped justification transmission

PE25 pen example corrects PE24 car wording: new pen entails pen, false premise can give true valid conclusion. Provenance and transmission of justification independently qualified.

**Limits:** Falsity-permitting justification alone doesn't guarantee transmission or universal counterexample to knowledge theory. No automatic factual admission or normative revision policy.

**Provenance:** M1A-M-0121, selected lines 52–54,62–70; historical parent metadata MF-25-11, MF-25-12, MF-25-13. **Related existing:** MF-A-0014, MF-A-0032, MF-A-0034, MF-A-0038, MF-A-0061, MF-A-0070. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-14 — Accuracy scoring, finite domain and precise witness limits

Use declared finite world and complement-closed event domain, joint probability feasibility, positive rewards/costs, score menu and exact weak/strong dominance definitions. Full-support expected optimum excludes weak dominance; zero mass may hide it.

**Limits:** No factive truth or authority from accuracy witness; complement closure not algebra; local thresholds only under declared score/menu. Source finite draft, advanced quantitative profile conditional.

**Provenance:** M1A-M-0123, selected lines 11–19; historical parent metadata MF-27-01, MF-27-02, MF-27-03, MF-27-04, MF-27-05. **Related existing:** MF-A-0005, MF-A-0006, MF-A-0038, MF-A-0087, MF-A-0109, MF-A-0110. **DEFERRED_WITH_TRIGGER**; PENDING.

### MDP-S-B25-15 — Credal bounds, corrected natural extension and information loss

Nonempty compact convex probability set, lower/upper expectations; positive homogeneity for λ≥0, conjugate bounds for λ<0. Correct Eq18 sign and preserve full joint constraints: event intervals alone do not determine gamble bounds.

**Limits:** Eq18 printed sign can yield +∞ for zero gamble; infeasible evidence not vacuous. Eq14 missing nonnegative restriction; vacuous endpoints ∅/Ω exact; finite LP qualification, no numerical engine adopted.

**Provenance:** M1A-M-0123, selected lines 23,35–37; historical parent metadata MF-27-06, MF-27-07, MF-27-11, MF-27-12, MF-27-13. **Related existing:** MF-A-0005, MF-A-0006, MF-A-0009, MF-A-0055, MF-A-0060, MF-A-0095, MF-A-0109. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-16 — Global maximality and alternative choice rule qualification

Statewise undominated plus upper difference ≥0 against every competitor; ∀competitor∃probability witness differs from ∃probability∀competitors. Fixed credal model local thresholds not sufficient. Compare E-admissibility, Γ-maximin, interval criteria.

**Limits:** A.4 lower/upper typo; Γ-maximin can retain dominated option even with some full-support probability; source existential theorem not fixed-model converse. Defer decision-rule adoption.

**Provenance:** M1A-M-0123, selected lines 27–31,41–45; historical parent metadata MF-27-08, MF-27-09, MF-27-10, MF-27-14, MF-27-15. **Related existing:** MF-A-0005, MF-A-0038, MF-A-0070, MF-A-0079, MF-A-0087, MF-A-0098. **DEFERRED_WITH_TRIGGER**; PENDING.

### MDP-S-B25-17 — Prior predictive equivalence and strict constraints

Observation equivalence not update equivalence: same predictive probability can hide latent prior. Strict comparison not captured by closing open credal set if uniform margin zero.

**Limits:** Urn posterior 1/6 needs specified sampling/prior assumptions; lower envelope may lose strictness. No universal Bayesian evidence policy.

**Provenance:** M1A-M-0123, selected lines 49; historical parent metadata MF-27-16, MF-27-17. **Related existing:** MF-A-0009, MF-A-0055, MF-A-0060, MF-A-0061, MF-A-0087, MF-A-0109. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-18 — Justification labels and grounded signed candidates

IN/OUT distinct from truth/falsity, independent supports, signed grouped body. For restricted SL-only candidate B, remove rules blocked by B, erase negative tests, require B equal least positive closure of reduct.

**Limits:** Modern reconstruction not Doyle algorithm. Supported self-cycle insufficient; a←not a no candidate; mutual default two candidates and synchronous oscillation. Distinguish no model, multiple, conflict, cutoff.

**Provenance:** M1A-M-0124, selected lines 11–15; historical parent metadata MF-28-01, MF-28-02, MF-28-03, MF-28-04. **Related existing:** MF-A-0008, MF-A-0023, MF-A-0040, MF-A-0041, MF-A-0042, MF-A-0063, MF-A-0068, MF-A-0070. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-19 — Affected frontier and residual scoped proof dependencies

Fixed positive retraction: clear affected descendants of removed roots using complete rule inventory; clean rebuild equivalence. Conditional proof discharges only authorized occurrence hypotheses, retaining residual dependencies.

**Limits:** No blanket transfer to negative/default/CP rule updates. Historical 13,824 graph/update profiles not replayed; full CP calculus pending U28.

**Provenance:** M1A-M-0124, selected lines 19–23; historical parent metadata MF-28-05, MF-28-06. **Related existing:** MF-A-0032, MF-A-0042, MF-A-0061, MF-A-0063, MF-A-0066, MF-A-0067, MF-A-0069, MF-A-0135. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-20 — Default alternatives, designated contradictions and front-line frontier

Fixed/extensible default activation conditional on blockers and alternatives; assumptions maximal in selected well-founded proof order form antichain. External contradiction designation and choice authority.

**Limits:** Alternate support can retain default; no exactly-one guarantee or global consistency; proof-relative frontier not minimal conflict, no minimum-cost claim.

**Provenance:** M1A-M-0124, selected lines 27–31; historical parent metadata MF-28-07, MF-28-08. **Related existing:** MF-A-0064, MF-A-0068, MF-A-0070, MF-A-0076, MF-A-0078, MF-A-0079. **QUEUED_FOR_M1E_M2**; PENDING.

### MDP-S-B25-21 — Conditional nogoods, repair survival and bounded revision

Learned exclusion requires checked scoped conditional proof, retained residual authorization/dependency; blocker disables selected reason, not necessarily proposition. Recheck after change and retain nonchronological proof history.

**Limits:** Scheduling historical five-stage replay with CP manually reduced, not Doyle runtime; N2 only excludes time1000. Removal of original contradiction rule invalidates dependent nogood; no termination/optimality claim; bounded escalation.

**Provenance:** M1A-M-0124, selected lines 33–45,53–57; historical parent metadata MF-28-09, MF-28-10, MF-28-11, MF-28-12. **Related existing:** MF-A-0030, MF-A-0032, MF-A-0061, MF-A-0064, MF-A-0066, MF-A-0067, MF-A-0069, MF-A-0070, MF-A-0076, MF-A-0079, MF-A-0080, MF-A-0135. **QUEUED_FOR_M1E_M2**; PENDING.

## Source corrections and qualification boundaries

- PE23: abstract gives no historical aduction rules/completeness proof; contradictory negation, empty subject, mixed signed nonvacuity, polarity-specific countermodels retained. No psychological or logical complement of belief absence assumed.
- PE24: pen/car missing premise corrected in PE25, source-relative certitude measurement claim overbroad, geometry/attainability/metaknowledge qualifications, cognitive definition not empirical truth oracle.
- PE25: shared lineage with PE24 not independent support; groundless TRUE credence conflicts universal result/credence dichotomy unless scoped; malformed p32 subset relation corrected to K*⊆T; justification transmission, graded factivity and consensus boundaries. Explicit author differences retained.
- PE27 2022 draft: Eq14 λ≥0 missing; vacuous event endpoints ∅/Ω not [0,1]; A.4 condition(ii) must use upper not lower; Eq18 sign defect yields +∞ on zero gamble; local thresholds necessary not sufficient for fixed credal set; Γ-maximin dominated counterexample, prior and strictness caveats. Source claims and historical extensions not independently replayed.
- PE28: no substantive literal arithmetic/formal error identified by historical review, but local support not foundedness, default alternatives and nogood scope, no global consistency/termination or optimality theorem; scheduling replay manual CP compilation, not source algorithm. U28 same research lineage.

Historical exact countermodels retained: (i) self-supported a←a admits supported {a} but no rooted derivation; default a←not a admits no grounded candidate while a←not b,b←not a admits two. (ii) three-world credal sets conv{(1,3,6),(6,1,3),(3,6,1)}/10 and conv{(1,6,3),(3,1,6),(6,3,1)}/10 agree on every event bound but differ on gamble (0,1,2), giving [.7,1.5] and [.5,1.3]. (iii) two-dimensional confidence/evidence profiles can be incomparable, so no scalar total order reflects all such comparisons. Historical checks not rerun. No theorem status is promoted.

## Accounting and next gate

- 21 provisional groups (18 queued, 3 deferred); 49 candidate related canonical routes, 68 historical parent rows preserved exactly once. 169 canonical / 452 historical unchanged.
- G129 + L129 + S376 = 634 provisional groups (553 queued / 81 deferred).
- 163 distinct IDs with reading (80 full, 83 partial). Semantic manifest 177: 41 full, 76 partial, 9 unread texts, 51 linked evidence deferred. Remaining semantic queued texts S-RES-04 4, S-RES-05 5. Cross-stream residual 106, graph residual 239 unchanged.
- M1e deduplication follows remaining intake; M2 formalizes selected families. OQ11/HP09-07 FOL reconstruction conditional on dependent scope; GROOVE suspended. No engine changes; no workflow dispatch.
- Next **MDP-M1d-B26 — S-RES-04 Part 2**, PE-29–32 (PE-26 previously routed).

[Machine ledger](M1d-B25-semantic-items.json) preserves exact historical row titles/tags/routes/starters and source fingerprints.
